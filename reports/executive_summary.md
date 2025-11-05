# Informe Ejecutivo · Retail Sales Analysis

## Contexto de negocio
- **Industria**: retail de artículos para oficina y hogar con distribución nacional en EE. UU.
- **Objetivo**: identificar palancas de crecimiento comercial y eficiencias operativas a partir de 9 800 pedidos (enero 2017 – diciembre 2018).
- **Preguntas clave**:
  - ¿Qué segmentos, regiones y categorías mueven el volumen y la rentabilidad?
  - ¿Cómo inciden los tiempos logísticos en la satisfacción del cliente?
  - ¿Qué oportunidades de optimización inmediata podemos ejecutar?

## Indicadores clave
- **Ingresos totales analizados**: USD 2.26 M con ticket promedio **USD 231**.
- **Top regiones**: West concentra **31.4 %** del revenue; East y Central aportan 28 % y 23 %.
- **Segmentos prioritarios**: Consumer (52 % de pedidos) con crecimiento consistente; Home Office es el más chico pero con ticket promedio alto (+8 % vs. media).
- **Logística**: *ship lag* promedio 3.4 días; envíos Same Day mantienen <1 día, pero solo 5.5 % del volumen.
- **Drivers del modelo OLS**: variación explicada limitada (R² ajustado ≈ 0.05); `ship_lag_days`, `segment` y `category` impactan el ticket con magnitud moderada.

## Hallazgos y oportunidades
1. **West domina por volumen, pero presenta dispersión en margen**: enfocar campañas en subcategorías con desempeño bajo (p.ej. Furniture) para capturar share adicional sin canibalizar inventario.
2. **Segmento Home Office subatendido**: ticket +8 % y base pequeña → oportunidad para bundles premium y programas de fidelización específicos.
3. **Brecha logística en envíos estándar**: pedidos Standard Class tardan 3.8 días en promedio vs. 1.6 días en Same Day/First Class. Priorizar mejoras en fulfillment o incentivos para upgrading de envío.
4. **Estacionalidad marcada en noviembre**: demanda pico ligada a campañas; consolidar promociones Q4 y preparar inventario/last-mile con 6 semanas de anticipación.
5. **Validaciones de calidad**: datos sin duplicados ni ventas negativas; uso de `pandera` y pruebas unitarias asegura confiabilidad del pipeline.

## Recomendaciones accionables (próximos 30-60 días)
1. **Lanzar campaña dirigida a West y Home Office** con ofertas de líneas Technology de alta rotación y margen.
2. **Programa “Fast Ship Upgrade”**: descuenta envío rápido para pedidos >USD 200 para reducir *ship lag* y elevar satisfacción.
3. **Tablero operativo semanal**: monitorear _ship lag_, tasa de devoluciones y cumplimiento de SLA por modo de envío para iterar en logística.
4. **Prueba A/B en promociones Q4** aprovechando la estacionalidad de noviembre; medir lift en ticket y frecuencia.

## Roadmap recomendado
- **Fase 1 (Semana 1-2)**: implementar dashboard Streamlit (ver `streamlit_app.py`) y definir SLA logísticos con Ops.
- **Fase 2 (Semana 3-4)**: ejecutar campañas segmentadas y recoger feedback sobre upgrades de envío.
- **Fase 3 (Semana 5-8)**: enriquecer el dataset con costos/logística real para modelado de margen y lifetime value.

## Cómo utilizar este deliverable
1. Revisa el dashboard (`streamlit run streamlit_app.py`) para explorar KPIs interactivos.
2. Consulta `notebooks/retail_sales_analysis.ipynb` para ver cada paso técnico de limpieza, modelado y validaciones.
3. Usa esta síntesis para presentaciones comerciales, propuestas de consultoría o kickoff con stakeholders ejecutivos.

---
**Autor**: Allan · Analista de Datos (Freelance)  
**Licencia**: MIT – ver `LICENSE`
