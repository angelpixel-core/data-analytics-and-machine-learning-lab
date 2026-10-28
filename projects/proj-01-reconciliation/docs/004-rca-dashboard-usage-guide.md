# 004 — Guía de Uso: Dashboard Interactivo RCA (Root Cause Analysis)

> **Archivo fuente:** `projects/proj-01-reconciliation/notebooks/reconciliation_rca.py`
> **Exportación HTML:** `projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html`
> **Roadmap de referencia:** [`docs/roadmap/006-interactive-root-cause-analysis-dashboard.md`](../../../docs/roadmap/006-interactive-root-cause-analysis-dashboard.md)

---

## 1. Requisitos Previos

| Dependencia | Versión Mínima | Instalación |
| :--- | :--- | :--- |
| Python | 3.12+ | Sistema / pyenv |
| uv | 0.4+ | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| marimo | 0.9.0+ | Incluido en `pyproject.toml` |
| duckdb | 1.1.0+ | Incluido en `pyproject.toml` |
| altair | 5.0+ | Incluido en `pyproject.toml` |
| polars | 1.10.0+ | Incluido en `pyproject.toml` |

**Dataset requerido:** `projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet`

> Si el archivo no existe, el notebook ejecuta automáticamente `run_sql_reconciliation.py` para generarlo desde los CSVs fuente.

---

## 2. Ejecución Local (Modo Interactivo)

```bash
# Desde la raíz del proyecto
cd data-analytics-and-machine-learning-lab/

# Modo edición (desarrollo / exploración)
uv run marimo edit projects/proj-01-reconciliation/notebooks/reconciliation_rca.py

# Modo ejecución (solo lectura, ideal para demos)
uv run marimo run projects/proj-01-reconciliation/notebooks/reconciliation_rca.py
```

Marimo abrirá automáticamente el navegador en `http://localhost:2718`.

---

## 3. Exportación a HTML Estático

```bash
uv run python -m marimo export html \
  projects/proj-01-reconciliation/notebooks/reconciliation_rca.py \
  -o projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html \
  --no-include-code -f
```

El HTML generado es **autocontenido** (~3MB) e incluye todas las visualizaciones Altair interactivas embebidas como Vega-Lite specs.

---

## 4. Estructura del Dashboard

El notebook está organizado en **20 celdas reactivas** de Marimo:

### 4.1 Carga y Conexión
- **Celda de Imports:** `altair`, `duckdb`, `polars`, `marimo`
- **Celda de Datos:** Carga `reconciled_movements.parquet` en DuckDB in-memory

### 4.2 Filtros Reactivos
| Control | Tipo | Opciones |
| :--- | :--- | :--- |
| Proveedor de Pago | Dropdown | `ALL`, `PAYPAL`, `WISE` |
| Divisa Operativa | Dropdown | `ALL`, `USD`, `EUR`, `GBP`, `ARS` |
| Estado de Auditoría | Dropdown | `ALL`, `EXACT_MATCH`, `FX_SLIPPAGE`, etc. |
| Varianza Mínima | Slider | $0 — $5,000 USD |

### 4.3 KPIs Reactivos (6 tarjetas)
1. **Registros Seleccionados** — Total en filtro activo
2. **Tasa STP Reactiva** — % de transacciones cuadradas
3. **Anomalías / Discrepancias** — Excepciones de auditoría
4. **Varianza Neta Filtrada** — Exposición agregada
5. **Máx. Exposición Individual** — Mayor varianza absoluta
6. **Anomalía Dominante** — Tipo más frecuente

### 4.4 Módulos Analíticos de Causa Raíz

| Módulo | Tipo de Gráfico | Métricas |
| :--- | :--- | :--- |
| 🔀 **FX Slippage** | Scatter plot interactivo | Tasa implícita vs varianza, bubble size por magnitud |
| 💸 **Fee Drift** | Histograma + regla umbral 5% | Distribución de comisiones, conteo sobre/bajo threshold |
| ⏱️ **Settlement Lag** | Histograma + regla SLA 72h | Distribución horaria, detección fin de semana |
| 👻 **Orphan Diagnostics** | Serie temporal + donut chart | Eventos huérfanos por fecha, split por proveedor |

### 4.5 Exportación
- **Tabla de Anomalías:** Multi-selección, 15 registros/página, 200 máximo
- **Botón CSV:** Descarga las anomalías del filtro activo para compliance

---

## 5. Flujo de Investigación Recomendado

```
1. Seleccionar proveedor → PAYPAL o WISE
2. Filtrar por estado → FX_SLIPPAGE, FEE_DRIFT, etc.
3. Ajustar slider de varianza mínima → Focalizar en outliers
4. Analizar módulo específico → Identificar patrones
5. Exportar evidencias → CSV para auditoría interna
```

---

## 6. Troubleshooting

| Problema | Solución |
| :--- | :--- |
| `FileNotFoundError` en parquet | Ejecutar `uv run python run_sql_reconciliation.py` desde la raíz |
| Charts vacíos | Verificar que los filtros no excluyan todas las anomalías |
| Puerto 2718 ocupado | Usar `uv run marimo edit --port 8080 ...` |
| Error de exportación HTML | Verificar `uv run ruff check` primero |

---

## 7. Documentos Relacionados

- [001 — Walkthrough del Pipeline](001-walkthrough.md)
- [002 — Guía de Auditoría Excel](002-excel-audit-guide.md)
- [003 — Preguntas de Negocio CFO](003-cfo-business-questions-and-insights.md)
