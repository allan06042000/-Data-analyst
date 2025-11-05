"""Streamlit demo para el proyecto Retail Sales Analysis.

Ejecuta `streamlit run streamlit_app.py` para abrir el dashboard interactivo.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


DATA_PATH = Path(__file__).resolve().parent / "data" / "raw" / "train.csv"


@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    """Carga y normaliza el dataset raw en memoria."""
    df = pd.read_csv(DATA_PATH)
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%d/%m/%Y", errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%d/%m/%Y", errors="coerce")
    df["ship_lag_days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    return df.dropna(subset=["Order Date", "Ship Date", "Sales", "Segment", "Region"])


def render_header(df: pd.DataFrame) -> None:
    st.title("Retail Sales Analysis · Demo interactiva")
    st.markdown(
        """
        Exploración rápida para stakeholders comerciales y operativos.
        Consulta el notebook para ver la metodología completa y las validaciones estadísticas.
        """
    )

    total_sales = df["Sales"].sum()
    avg_ticket = df["Sales"].mean()
    total_orders = len(df)
    avg_ship_lag = df["ship_lag_days"].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ingresos analizados", f"${total_sales:,.0f}")
    col2.metric("Ticket promedio", f"${avg_ticket:,.0f}")
    col3.metric("Pedidos", f"{total_orders:,}")
    col4.metric("Ship lag promedio", f"{avg_ship_lag:.1f} días")


def render_sales_by_region(df: pd.DataFrame) -> None:
    st.subheader("Ventas por región")
    region_sales = (
        df.groupby("Region", as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
    )
    fig = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        text_auto=".2s",
        color="Region",
        title="Participación de ventas por región",
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


def render_segment_shipmode(df: pd.DataFrame) -> None:
    st.subheader("Mix de clientes y desempeño logístico")
    segment_sales = df.groupby("Segment", as_index=False)["Sales"].sum()
    fig_segment = px.pie(
        segment_sales,
        names="Segment",
        values="Sales",
        title="Distribución de ventas por segmento",
        hole=0.35,
    )

    shipmode_lag = (
        df.groupby("Ship Mode", as_index=False)["ship_lag_days"].mean().round(2)
    )
    fig_ship = px.bar(
        shipmode_lag,
        x="Ship Mode",
        y="ship_lag_days",
        text="ship_lag_days",
        title="Tiempo promedio de envío por modo",
        labels={"ship_lag_days": "Ship lag (días)"},
    )
    fig_ship.update_layout(showlegend=False)

    col1, col2 = st.columns(2)
    col1.plotly_chart(fig_segment, use_container_width=True)
    col2.plotly_chart(fig_ship, use_container_width=True)


def render_product_insights(df: pd.DataFrame) -> None:
    st.subheader("Top subcategorías por ingresos")
    top_n = st.slider("Selecciona N", min_value=5, max_value=20, value=10, step=5)
    subcat_sales = (
        df.groupby("Sub-Category", as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
        .head(top_n)
    )
    fig = px.bar(
        subcat_sales,
        x="Sales",
        y="Sub-Category",
        orientation="h",
        text_auto=".2s",
        title=f"Top {top_n} subcategorías por ventas",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)


def render_downloads(df: pd.DataFrame) -> None:
    st.subheader("Descargas")
    st.download_button(
        "Dataset limpio (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="train_clean_streamlit.csv",
        mime="text/csv",
    )
    st.markdown(
        "- Consulta el informe ejecutivo en `reports/executive_summary.md`.\n"
        "- Ejecuta las validaciones automáticas con `pytest` para revisar supuestos clave."
    )


def main() -> None:
    df = load_data()
    render_header(df)
    render_sales_by_region(df)
    render_segment_shipmode(df)
    render_product_insights(df)
    render_downloads(df)


if __name__ == "__main__":
    main()
