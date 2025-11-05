# Retail Sales Analysis

Análisis exploratorio, descriptivo e inferencial sobre el archivo `train.csv` (Superstore). El objetivo es documentar un flujo profesional que cubra limpieza, métricas por segmentos, tiempos logísticos y contrastes estadísticos reproducibles.

## Caso de uso

- **Dolor del cliente**: una empresa de retail nacional necesita visibilidad de ventas y performance logístico para identificar oportunidades de crecimiento y mejoras operativas.
- **Preguntas respondidas**: ¿Qué segmentos y regiones aportan más ingresos?, ¿qué tan eficientes son los modos de envío?, ¿dónde concentrar campañas comerciales y ajustes de fulfillment?
- **Valor entregado**: diagnóstico integral con dashboard interactivo (`streamlit_app.py`), informe ejecutivo (`reports/executive_summary.md`) y pipeline reproducible que acelera la toma de decisiones.

## Servicios que ofrezco

- Auditoría de datos y construcción de pipelines reproducibles (pandas, pandera, pytest).
- Análisis exploratorio, storytelling ejecutivo y visualizaciones listas para stakeholders.
- Modelos estadísticos/causales ligeros para priorizar drivers de negocio.
- Implementación de dashboards interactivos (Streamlit) y handoff documentado.

## Estructura del proyecto

```
.
├── README.md
├── LICENSE
├── requirements.txt
├── data
│   └── raw
│       ├── train.csv
│       └── dataset_ventas_sucio.csv      # versión previa (referencia)
├── notebooks
│   └── retail_sales_analysis.ipynb
└── reports
    └── figures/        # generado al exportar gráficos (opcional)
```

- `data/raw/` contiene la fuente original (inmutable). Coloca archivos derivados en `data/processed/` si los generas.
- `notebooks/retail_sales_analysis.ipynb` describe el pipeline completo de limpieza, análisis y validación.
- `requirements.txt` lista las dependencias mínimas para reproducir el entorno base.

## Configuración rápida

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt  # opcional: entorno interactivo y utilidades de desarrollo
```

Dependencias clave incluidas (`requirements.txt`):

- **Base analítica**: `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`.
- **Estadística avanzada**: `scipy`, `statsmodels` para pruebas y modelos.
- **Calidad de datos**: `pandera`, `great_expectations` para validaciones declarativas.
- Las versiones están fijadas para mejorar la reproducibilidad del entorno.

Dependencias adicionales (`requirements-dev.txt`):

- **Entorno y notebooks**: `ipykernel`, `jupyterlab`, `nbstripout`.
- **Calidad de código y pruebas**: `pytest`, `black`, `ruff`.
- **Demo interactiva**: `streamlit`.

La libreta detecta automáticamente si `jinja2` está disponible para formatear tablas. Si deseas la experiencia estilizada, instala también `pip install jinja2`.

## Ejecución

1. Activa el entorno virtual.
2. Opcional: levanta la demo para stakeholders ejecutando:
   ```bash
   streamlit run streamlit_app.py
   ```
3. Inicia Jupyter Lab o Notebook desde la raíz del proyecto:
   ```bash
   jupyter lab
   ```
4. Abre `notebooks/retail_sales_analysis.ipynb` y ejecuta todas las celdas.
5. El pipeline exporta automáticamente la versión limpia en `data/processed/train_clean.csv`.

El notebook produce:
- Resumen de limpieza con métricas antes/después y campos derivados (`ship_lag_days`, periodos calendario).
- Tablas y visualizaciones (estáticas e interactivas) de desempeño por región, segmento, categoría y modo de envío.
- Análisis temporal con tendencias diarias/mensuales y distribución por día de la semana más métricas logísticas.
- Segmentación de clientes y subcategorías para priorizar acciones comerciales.
- Contrastes ANOVA y un modelo OLS que explica ventas en función de drivers operativos.
- Validaciones automáticas con `pandera` y, cuando está disponible, `great_expectations`.
- Exporta activos de portafolio en `reports/figures/` y el dataset depurado en `data/processed/train_clean.csv`.

### Resumen ejecutivo

- 9,800 pedidos válidos tras la limpieza con ticket promedio ≈ USD 231.
- La región West concentra ~31.4 % de las ventas; los sábados y noviembre 2018 son los momentos de mayor demanda.
- No se detectaron diferencias significativas de ticket entre segmentos (ANOVA p-value ≈ 0.56);
  los modos de envío sí muestran diferencias de tiempo de despacho (ANOVA ship lag p-value < 0.001).
- El modelo OLS alcanza R² ajustado ≈ 0.05, destacando `ship_lag_days`, `segment` y `category` como factores explicativos moderados.

Los gráficos exportados se almacenan en `reports/figures/` (`*.png` y versiones interactivas `.html`) y el resumen ejecutivo en `reports/executive_summary.md`, listos para compartir en tu portfolio.

## Buenas prácticas

- Limpia las salidas antes de versionar (`Kernel > Restart & Clear Output`).
- Usa `nbstripout` o `jupyter nbconvert --clear-output` si automatizas el proceso.
- Registra nuevos datasets en `data/` y documenta sus características en el README.
- Al generar scripts o reportes adicionales, colócalos en carpetas dedicadas (`src/`, `reports/`).
- Ejecuta `pytest` para validar supuestos críticos (por ejemplo, que `ship_lag_days` nunca sea negativo).

## Contribución

1. Crea un branch descriptivo (`git checkout -b feature/mi-mejora`).
2. Asegura que el notebook corre de inicio a fin sin errores.
3. Actualiza la documentación y añade pruebas/validaciones pertinentes.
4. Abre un Pull Request describiendo los cambios y resultados obtenidos.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta el archivo `LICENSE` para más detalles.
