# 006 - Dashboard Interactivo de Análisis de Causa Raíz (RCA) en Marimo y DuckDB 📊

---

## 1. Visión y Objetivos

Este roadmap formaliza el diseño e implementación de una aplicación analítica interactiva y reproducible para el **Análisis de Causa Raíz (Root Cause Analysis - RCA)** sobre el dataset conciliado del **Proyecto 01**:

1. **Exploración Reactiva sin Servidores Pesados:** Implementar un notebook/dashboard interactivo reactivo con **Marimo** (`projects/proj-01-reconciliation/notebooks/reconciliation_rca.py`) ejecutando consultas SQL OLAP en memoria con **DuckDB** sobre `data/processed/reconciled_movements.parquet`.
2. **Desagregación Profunda de Fugas de Capital:**
   - **Módulo FX Slippage:** Desglose multidivisa por par cambiario (EUR/USD, GBP/USD), dispersión de tasas y correlación con volatilidad horaria.
   - **Módulo Fee Drift:** Distribución de tarifas reales cobradas vs umbral contractual (5.0%) y ranking de impacto económico por pasarela (PayPal vs Wise).
   - **Módulo Orphan & Latency:** Agrupamiento temporal de eventos huérfanos para identificar ventanas de mantenimiento o caídas de webhooks.
3. **Controles Interactivos para Analistas:** Sliders de umbrales de varianza, filtros reactivos de proveedor, fecha y divisa, y botón de exportación de anomalías filtradas a CSV/Excel para el equipo de auditoría.
4. **Exportación y Presentación en Portafolio:** Capacidad de exportar el notebook como aplicación web estática o WASM reproducible para showcase en el portafolio web.

---

## 2. Matriz de Decisiones Técnicas

| Dimensión | Decisión Acordada | Justificación |
| :--- | :--- | :--- |
| **Framework de Dashboard** | **Marimo Notebooks** (`marimo`) | Reactivo, basado en Python puro (.py), compatible con git, reproducible y exportable a WASM/HTML estático. |
| **Motor de Consulta** | **DuckDB** in-memory sobre Parquet | Latencia sub-segundo en agregaciones y filtros analíticos sin necesidad de bases de datos externas. |
| **Librería de Gráficos** | **Altair / Plotly / Seaborn** (declarativo) | Gráficos reactivos interactivos con soporte nativo de zoom, tooltips y selección cruzada. |
| **Dataset Fuente** | `data/processed/reconciled_movements.parquet` | Dataset canónico de 1.500+ registros enriquecidos con Window Functions y clasificación de auditoría. |
| **Ubicación de Archivos** | `projects/proj-01-reconciliation/notebooks/` | Centraliza los activos exploratorios y notebooks reactivos del proyecto. |

---

## 3. Checklist de Implementación Paso a Paso

### 3.1 Infraestructura y Preparación del Entorno
- [ ] **Verificar dependencias reactivas:** Confirmar presencia de `marimo>=0.9.0`, `duckdb>=1.1.0`, `altair` o `plotly` en `pyproject.toml`.
- [ ] **Crear directorio de notebooks:** `projects/proj-01-reconciliation/notebooks/` (si no existe con archivos activos).
- [ ] **Configurar punto de entrada:** Script ejecutor `uv run marimo edit projects/proj-01-reconciliation/notebooks/reconciliation_rca.py`.

### 3.2 Componentes de Interfaz y Filtros Reactivos
- [ ] **Filtro de Proveedor de Pago:** Dropdown reactivo multi-selección (`ALL`, `PAYPAL`, `WISE`).
- [ ] **Filtro de Divisas:** Dropdown reactivo (`ALL`, `USD`, `EUR`, `GBP`).
- [ ] **Slider de Tolerancia de Varianza:** Control deslizante de $0.00 a $50.00 USD para modelar escenarios "What-if".
- [ ] **Filtro de Rango Temporal:** Selector de fechas de creación y liquidación.

### 3.3 Módulos Analíticos de Causa Raíz
- [ ] **Módulo 1: Desglose de Fuga por Deslizamiento Cambiario (`FX_SLIPPAGE`)**
  - Gráfico de dispersión de `fx_applied_rate` vs tasa media por par de divisas.
  - Cálculo de la fuga agregada por proveedor y divisa.
- [ ] **Módulo 2: Auditoría de Tarifas de Pasarelas (`FEE_DRIFT`)**
  - Histograma de comisiones relativas (`fee_percentage`).
  - Detección de transacciones que exceden el tier del 5.0% contractual.
- [ ] **Módulo 3: Cuello de Botella Operativo (`SETTLEMENT_LAG`)**
  - Histograma de horas de retraso (`lag_hours`).
  - Detección de patrones de fin de semana y feriados bancarios.
- [ ] **Módulo 4: Diagnóstico de Pérdida de Eventos (`ORPHAN_LEDGER`)**
  - Serie temporal de transacciones huérfanas por fecha/hora.
  - Tabla de detalle de movimientos no confirmados con IDs de referencia.

### 3.4 Exportación y Resumen Ejecutivo
- [ ] **Tabla Dinámica Filtrable:** Tabla interactiva con paginación de registros atípicos.
- [ ] **Exportador de Evidencias:** Botón interactivo para descargar la selección activa en formato CSV para compliance.
- [ ] **KPI Cards Reactivas:** Tarjetas de impacto financiero que se recalculan en tiempo real al mover los filtros.

### 3.5 Validación, Documentación y Sincronización
- [ ] **Verificar ejecución sin errores:** Ejecutar `uv run python -m marimo export html projects/proj-01-reconciliation/notebooks/reconciliation_rca.py` para validar reproducibilidad.
- [ ] **Documentar guía de uso:** Agregar sección en `projects/proj-01-reconciliation/docs/` explicando cómo correr el dashboard localmente.
- [ ] **Actualizar `TREE.txt` y `docs/README.md`**.

---

## 4. Entregables Asociados

1. Roadmap Técnico: [`docs/roadmap/006-interactive-root-cause-analysis-dashboard.md`](006-interactive-root-cause-analysis-dashboard.md)
2. Notebook Reactivo: `projects/proj-01-reconciliation/notebooks/reconciliation_rca.py`
3. Exportación HTML / Reporte Estático: `projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html`
