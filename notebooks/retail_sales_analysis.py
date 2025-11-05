# Compatibilidad con multimethod>=2
import multimethod

if not hasattr(multimethod, 'overload'):
    multimethod.overload = multimethod.multimethod

    def _safe_signature_le(self, other):
        if self.required > len(other):
            return False
        for candidate, expected in zip(other, self):
            try:
                if not issubclass(candidate, expected):
                    return False
            except TypeError:
                return False
        return True

    def _safe_signature_lt(self, other):
        return self != other and self <= other

    multimethod.signature.__le__ = _safe_signature_le
    multimethod.signature.__lt__ = _safe_signature_lt



import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
import pandera as pa
from pandera import Column, DataFrameSchema
import importlib
from pathlib import Path
from IPython.display import display, Markdown

try:
    from great_expectations.dataset import PandasDataset
except Exception:
    PandasDataset = None

plt.style.use("seaborn-v0_8")
sns.set_theme(style="whitegrid")
px.defaults.template = "plotly_white"

NOTEBOOK_DIR = Path.cwd() if "__file__" not in globals() else Path(__file__).resolve().parent
PROJECT_ROOT = NOTEBOOK_DIR if (NOTEBOOK_DIR / "data").exists() else NOTEBOOK_DIR.parent
DATA_PATH = (PROJECT_ROOT / "data" / "raw" / "train.csv").resolve()
FIGURES_DIR = (PROJECT_ROOT / "reports" / "figures").resolve()
PROCESSED_DIR = (PROJECT_ROOT / "data" / "processed").resolve()
FIGURES_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_PATH = PROCESSED_DIR / "train_clean.csv"

pd.options.display.float_format = "{:,.2f}".format
HAS_JINJA = importlib.util.find_spec("jinja2") is not None

def render_table(dataframe, formatters=None):
    if formatters and HAS_JINJA:
        display(dataframe.style.format(formatters))
    elif formatters:
        formatted = dataframe.copy()
        for column, fmt in formatters.items():
            if column in formatted.columns:
                formatted[column] = formatted[column].apply(lambda val: fmt(val) if pd.notnull(val) else val)
        display(formatted)
    else:
        display(dataframe)


df_raw = pd.read_csv(DATA_PATH)

before_metrics = {
    "rows": df_raw.shape[0],
    "columns": df_raw.shape[1],
    "missing_values": int(df_raw.isna().sum().sum()),
    "duplicates": int(df_raw.duplicated().sum()),
}

print("Vista previa de los datos originales:")
display(df_raw.head())

print("\nMétricas iniciales:")
render_table(pd.DataFrame([before_metrics], index=["antes"]))



df_clean = df_raw.copy()

df_clean.drop_duplicates(inplace=True)

sales_na_before = df_clean["sales"].isna().sum() if "sales" in df_clean.columns else 0

# Normalizar encabezados a snake_case
df_clean.columns = (
    df_clean.columns
    .str.strip()
    .str.lower()
    .str.replace('[^0-9a-z]+', '_', regex=True)
    .str.strip('_')
)

# Limpieza de texto
def title_cols(frame, cols):
    for col in cols:
        frame[col] = frame[col].astype(str).str.strip().str.title()

text_cols = [
    "customer_name", "segment", "country", "city", "state",
    "region", "ship_mode", "category", "sub_category"
]
title_cols(df_clean, [c for c in text_cols if c in df_clean.columns])

df_clean["product_name"] = df_clean["product_name"].astype(str).str.strip()

# Códigos postales
if "postal_code" in df_clean.columns:
    df_clean["postal_code"] = pd.to_numeric(df_clean["postal_code"], errors="coerce").astype("Int64")

# Fechas y métricas temporales
order_date = pd.to_datetime(df_clean["order_date"], format="%d/%m/%Y", errors="coerce")
ship_date = pd.to_datetime(df_clean["ship_date"], format="%d/%m/%Y", errors="coerce")
if order_date.isna().any() or ship_date.isna().any():
    order_date = pd.to_datetime(df_clean["order_date"], dayfirst=False, errors="coerce")
    ship_date = pd.to_datetime(df_clean["ship_date"], dayfirst=False, errors="coerce")

df_clean["order_date"] = order_date
df_clean["ship_date"] = ship_date

# Eliminar registros sin fechas válidas
df_clean.dropna(subset=["order_date", "ship_date"], inplace=True)

# Métricas derivadas
df_clean["ship_lag_days"] = (df_clean["ship_date"] - df_clean["order_date"]).dt.days

conversion_diff = 0
if "sales" in df_clean.columns:
    df_clean["sales"] = pd.to_numeric(df_clean["sales"], errors="coerce")
    sales_na_after = df_clean["sales"].isna().sum()
    conversion_diff = sales_na_after - sales_na_before
    if conversion_diff > 0:
        raise ValueError(f"Se detectaron {conversion_diff} valores de ventas no numéricos tras la conversión.")

# Variables temporales
df_clean["order_year"] = df_clean["order_date"].dt.year
df_clean["order_month"] = df_clean["order_date"].dt.to_period("M")
df_clean["order_quarter"] = df_clean["order_date"].dt.quarter
df_clean["order_weekday"] = df_clean["order_date"].dt.day_name()

after_metrics = {
    "rows": df_clean.shape[0],
    "columns": df_clean.shape[1],
    "missing_values": int(df_clean.isna().sum().sum()),
    "duplicates": int(df_clean.duplicated().sum()),
    "sales_conversion_alerts": int(conversion_diff),
}

df_clean.to_csv(PROCESSED_DATA_PATH, index=False)

print("Resumen post-limpieza:")
render_table(pd.DataFrame([before_metrics, after_metrics], index=["antes", "después"]))
print(f"Dataset limpio guardado en: {PROCESSED_DATA_PATH}")



region_summary = (
    df_clean.groupby("region", observed=False)
    .agg(orders=("order_id", "nunique"), total_sales=("sales", "sum"), avg_ticket=("sales", "mean"))
    .sort_values("total_sales", ascending=False)
)

segment_summary = (
    df_clean.groupby("segment", observed=False)
    .agg(orders=("order_id", "nunique"), total_sales=("sales", "sum"), avg_ticket=("sales", "mean"))
    .sort_values("total_sales", ascending=False)
)

category_summary = (
    df_clean.groupby("category", observed=False)
    .agg(orders=("order_id", "nunique"), total_sales=("sales", "sum"), avg_ticket=("sales", "mean"))
    .sort_values("total_sales", ascending=False)
)

shipmode_summary = (
    df_clean.groupby("ship_mode", observed=False)
    .agg(orders=("order_id", "nunique"), total_sales=("sales", "sum"), avg_ship_lag=("ship_lag_days", "mean"))
    .sort_values("total_sales", ascending=False)
)

print("Ventas por región:")
render_table(region_summary, {"total_sales": "{:,.2f}".format, "avg_ticket": "{:,.2f}".format})

print("\nVentas por segmento:")
render_table(segment_summary, {"total_sales": "{:,.2f}".format, "avg_ticket": "{:,.2f}".format})

print("\nVentas por categoría:")
render_table(category_summary, {"total_sales": "{:,.2f}".format, "avg_ticket": "{:,.2f}".format})

print("\nModo de envío:")
render_table(shipmode_summary, {"total_sales": "{:,.2f}".format, "avg_ship_lag": "{:,.2f}".format})

# Exportar visualizaciones
plt.figure(figsize=(8, 4))
fig = plt.gcf()
sns.barplot(data=region_summary.reset_index(), x="region", y="total_sales", palette="Blues_d")
plt.title("Ventas por región")
plt.ylabel("Ventas (USD)")
plt.tight_layout()
fig.savefig(FIGURES_DIR / "ventas_por_region.png", dpi=150, bbox_inches='tight')
plt.show()

plt.figure(figsize=(8, 4))
fig = plt.gcf()
sns.barplot(data=segment_summary.reset_index(), x="segment", y="avg_ticket", palette="Greens_d")
plt.title("Ticket promedio por segmento")
plt.ylabel("Ticket promedio (USD)")
plt.tight_layout()
fig.savefig(FIGURES_DIR / "ticket_por_segmento.png", dpi=150, bbox_inches='tight')
plt.show()



daily_sales = df_clean.groupby("order_date", observed=False)["sales"].sum().sort_index()
monthly_sales = df_clean.groupby(df_clean["order_date"].dt.to_period("M"), observed=False)["sales"].sum()
monthly_sales.index = monthly_sales.index.to_timestamp()
weekday_sales = df_clean.groupby("order_weekday", observed=False)["sales"].sum()
weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
weekday_sales = weekday_sales.reindex(weekday_order)

plt.figure(figsize=(10, 4))
fig = plt.gcf()
sns.lineplot(x=daily_sales.index, y=daily_sales.values, linewidth=1.5, marker='o')
plt.title("Ventas diarias")
plt.xlabel("Fecha")
plt.ylabel("Ventas (USD)")
plt.tight_layout()
fig.savefig(FIGURES_DIR / "ventas_diarias.png", dpi=150, bbox_inches='tight')
plt.show()

plt.figure(figsize=(8, 4))
fig = plt.gcf()
sns.lineplot(x=monthly_sales.index, y=monthly_sales.values, marker='o')
plt.title("Ventas mensuales")
plt.xlabel("Mes")
plt.ylabel("Ventas (USD)")
plt.tight_layout()
fig.savefig(FIGURES_DIR / "ventas_mensuales.png", dpi=150, bbox_inches='tight')
plt.show()

plt.figure(figsize=(6, 4))
fig = plt.gcf()
sns.barplot(x=weekday_sales.index, y=weekday_sales.values, palette="Purples")
plt.title("Ventas por día de la semana")
plt.ylabel("Ventas (USD)")
plt.tight_layout()
fig.savefig(FIGURES_DIR / "ventas_por_dia.png", dpi=150, bbox_inches='tight')
plt.show()

plt.figure(figsize=(6, 4))
fig = plt.gcf()
sns.boxplot(data=df_clean, x="ship_mode", y="ship_lag_days", palette="Oranges")
plt.title("Distribución de días de envío por modo")
plt.xlabel("Modo de envío")
plt.ylabel("Días entre orden y envío")
plt.tight_layout()
fig.savefig(FIGURES_DIR / "ship_lag_por_modo.png", dpi=150, bbox_inches='tight')
plt.show()



customer_summary = (
    df_clean.groupby("customer_name", observed=False)
    .agg(orders=("order_id", "nunique"), total_sales=("sales", "sum"), avg_ticket=("sales", "mean"))
    .sort_values("total_sales", ascending=False)
)

subcategory_summary = (
    df_clean.groupby("sub_category", observed=False)
    .agg(orders=("order_id", "nunique"), total_sales=("sales", "sum"), avg_ticket=("sales", "mean"))
    .sort_values("total_sales", ascending=False)
)

print("Top 10 clientes:")
render_table(customer_summary.head(10), {"total_sales": "{:,.2f}".format, "avg_ticket": "{:,.2f}".format})

print("\nSubcategorías líderes:")
render_table(subcategory_summary.head(10), {"total_sales": "{:,.2f}".format, "avg_ticket": "{:,.2f}".format})



segment_model = smf.ols('sales ~ C(segment)', data=df_clean).fit()
anova_segment = sm.stats.anova_lm(segment_model, typ=2)
print("ANOVA por segmento:")
render_table(anova_segment.round(4))

shiplag_model = smf.ols('ship_lag_days ~ C(ship_mode)', data=df_clean).fit()
anova_ship = sm.stats.anova_lm(shiplag_model, typ=2)
print("\nANOVA ship_lag por modo de envío:")
render_table(anova_ship.round(4))



model_sales = smf.ols('sales ~ ship_lag_days + C(segment) + C(category) + C(region)', data=df_clean).fit()
coef_table = (
    pd.DataFrame({
        'coef': model_sales.params,
        'std_err': model_sales.bse,
        't': model_sales.tvalues,
        'pvalue': model_sales.pvalues
    })
    .sort_values('coef', key=lambda s: s.abs(), ascending=False)
)
print(f"R² ajustado: {model_sales.rsquared_adj:.3f}")
render_table(coef_table.round(4))



daily_fig = px.line(daily_sales.reset_index(), x='order_date', y='sales', title='Ventas diarias (interactivo)', markers=True)
daily_fig.update_layout(yaxis_title='Ventas (USD)')
daily_fig.write_html(str(FIGURES_DIR / 'ventas_diarias_interactivo.html'))
daily_fig.show()

sunburst_fig = px.sunburst(df_clean, path=['region', 'category', 'sub_category'], values='sales', title='Composición de ventas por región > categoría > subcategoría')
sunburst_fig.write_html(str(FIGURES_DIR / 'ventas_sunburst.html'))
sunburst_fig.show()


total_sales = df_clean['sales'].sum()
avg_ticket = df_clean['sales'].mean()
region_share = (region_summary['total_sales'] / total_sales * 100).sort_values(ascending=False)
top_region = region_share.index[0]
top_region_share = region_share.iloc[0]
payment_insight = (
    f"Se observan diferencias significativas entre segmentos (p-value = {anova_segment.loc['C(segment)', 'PR(>F)']:.4f})."
    if anova_segment.loc['C(segment)', 'PR(>F)'] < 0.05 else
    f"No se detectaron diferencias significativas entre segmentos (p-value = {anova_segment.loc['C(segment)', 'PR(>F)']:.4f})."
)
ship_insight = (
    f"Los modos de envío difieren en días de despacho (p-value = {anova_ship.loc['C(ship_mode)', 'PR(>F)']:.4f})."
    if anova_ship.loc['C(ship_mode)', 'PR(>F)'] < 0.05 else
    f"Los modos de envío muestran tiempos comparables (p-value = {anova_ship.loc['C(ship_mode)', 'PR(>F)']:.4f})."
)
top_weekday = weekday_sales.idxmax()
top_month = monthly_sales.idxmax().strftime('%B %Y')
r2_adj = model_sales.rsquared_adj
summary_md = (
    "## 10. Conclusiones ejecutivas\n\n"
    f"- {df_clean.shape[0]:,} pedidos válidos; ticket medio ≈ USD {avg_ticket:,.2f}.\n"
    f"- {top_region} concentra {top_region_share:.1f}% de las ventas; {top_weekday} y {top_month} son los picos temporales.\n"
    f"- Dataset limpio disponible en `{PROCESSED_DATA_PATH}`.\n"
    f"- {payment_insight}\n"
    f"- {ship_insight}\n"
    f"- El modelo OLS alcanza R² ajustado = {r2_adj:.3f} con `ship_lag_days`, `segment` y `category` como impulsores clave.\n"
)
display(Markdown(summary_md))



quality_checks = {
    'sales_negativas': int((df_clean['sales'] < 0).sum()),
    'sales_nulos': int(df_clean['sales'].isna().sum()),
    'ship_lag_negativo': int((df_clean['ship_lag_days'] < 0).sum()),
    'orderdate_nulos': int(df_clean['order_date'].isna().sum()),
    'shipdate_nulos': int(df_clean['ship_date'].isna().sum())
}

print('Resumen de validaciones básicas:')
render_table(pd.Series(quality_checks, name='status'))

assert quality_checks['sales_negativas'] == 0, 'Se detectaron ventas negativas.'
assert quality_checks['sales_nulos'] == 0, 'Persisten ventas nulas tras la limpieza.'
assert quality_checks['ship_lag_negativo'] == 0, 'Existen órdenes con envío previo a la fecha de compra.'
assert quality_checks['orderdate_nulos'] == 0, 'Persisten fechas de orden nulas.'
assert quality_checks['shipdate_nulos'] == 0, 'Persisten fechas de envío nulas.'

schema = DataFrameSchema({
    'row_id': Column(int),
    'order_id': Column(str),
    'order_date': Column(pd.Timestamp),
    'ship_date': Column(pd.Timestamp),
    'ship_mode': Column(str),
    'customer_id': Column(str),
    'segment': Column(str),
    'country': Column(str),
    'region': Column(str),
    'category': Column(str),
    'sub_category': Column(str),
    'sales': Column(float, checks=pa.Check.gt(0)),
    'ship_lag_days': Column(int, checks=pa.Check.ge(0))
}, strict=False)

schema.validate(df_clean, lazy=True)

if PandasDataset is not None:
    ge_dataset = PandasDataset(df_clean)
    expectation_results = {
        'sales_positive': ge_dataset.expect_column_min_to_be_between('sales', 0, None)['success'],
        'sales_not_null': ge_dataset.expect_column_values_to_not_be_null('sales')['success'],
        'ship_lag_non_negative': ge_dataset.expect_column_min_to_be_between('ship_lag_days', 0, None)['success'],
        'order_date_not_null': ge_dataset.expect_column_values_to_not_be_null('order_date')['success']
    }
else:
    expectation_results = {
        'sales_positive': bool((df_clean['sales'] >= 0).all()),
        'sales_not_null': bool(df_clean['sales'].notna().all()),
        'ship_lag_non_negative': bool((df_clean['ship_lag_days'] >= 0).all()),
        'order_date_not_null': bool(df_clean['order_date'].notna().all()),
        'great_expectations_available': False
    }

print('\nPandera y Great Expectations:')
render_table(pd.Series(expectation_results, name='validación'))
