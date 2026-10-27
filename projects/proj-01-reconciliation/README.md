# Proyecto 01: Conciliación Financiera y Detección de Discrepancias

**Dominio:** Fintech & Cross-border Payments  
**Contexto de Referencia:** Nubi (*PayPal, Wise, adquirentes locales*)  
**Stack Principal:** DuckDB, PostgreSQL, Python (Polars/Pandas), Excel Avanzado

---

## 🎯 Objetivo de Negocio

Construir un motor de conciliación automatizado para parear transacciones multi-fuente heterogéneas contra el libro mayor contable (*Core Ledger*), detectando y categorizando automáticamente:
1. **Comisiones implícitas / discrepancias de fees:** Diferencias entre el monto esperado y el liquidado por el proveedor.
2. **Fluctuación cambiaria (FX spread / slippage):** Diferencias en el tipo de cambio aplicado en transacciones cross-border vs tipo de cambio de referencia.
3. **Desfases temporales (Timing lag / Unsettled funds):** Operaciones registradas en el ledger cuya confirmación bancaria ocurre con 24-72h de retraso.
4. **Fantasmas y duplicados (Orphan records):** Transacciones presentes en extractos de pasarelas sin asiento contable correspondiente y viceversa.

---

## 📦 Entregables del Data Product

- [x] **Generador de Datos Sintéticos:** Generador determinista reproducible con Minor Currency Units (céntimos enteros) y tabla de auditoría Ground Truth (`shared/generators/reconciliation_generator.py`).
- [x] **SQL Reconciliation Engine:** Modelos analíticos (CTEs y Window Functions) implementados sobre DuckDB con 100% de coincidencia exacta vs Ground Truth (`sql/reconcile_movements.sql`, `src/run_sql_reconciliation.py`).
- [x] **Excel Audit Model:** Modelo interactivo con `COUNTA`, `COUNTIF`, `SUMIF`, `IF` anidado, tarjetas KPI y reglas de formato condicional de auditoría (`deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`).
- [x] **Deliverables & Content Engine:**
  - [x] `deliverables/article.md`: Post técnico pilar de arquitectura de conciliación financiera (CMS-ready).
  - [x] `deliverables/showcase/`: Libro interactivo de auditoría en Excel y resumen técnico para CMS.
  - [x] `deliverables/social-drafts/`: Lecciones aprendidas, carruseles, video scripts y prompts visuales (LinkedIn, X, TikTok).

---

## 📂 Estructura del Proyecto

```text
proj-01-reconciliation/
├── src/
│   ├── generate_excel_audit.py     # Generador de modelo interactivo en Excel
│   └── run_sql_reconciliation.py   # Runner DuckDB con validación vs Ground Truth
├── sql/
│   └── reconcile_movements.sql      # Pipeline analítico OLAP (CTEs + Window Functions)
├── tests/
│   ├── test_excel_audit.py         # Validación de fórmulas vivas y celdas KPI
│   ├── test_reconciliation_smoke.py# Smoke test de estructura
│   └── test_sql_reconciliation.py  # Test de precisión (100% vs Ground Truth)
├── notebooks/                       # Exploración y prototipado ad-hoc
├── data/
│   ├── raw/                        # Extractos sintéticos CSV/Parquet y Ground Truth
│   └── processed/                  # Dataset conciliado (reconciled_movements.parquet)
└── deliverables/
    ├── article.md                  # Artículo técnico pilar (~9 min) para CMS
    ├── showcase/
    │   ├── Fintech_Reconciliation_Audit_Model.xlsx # Modelo descargable
    │   └── portfolio-showcase.md   # Ficha técnica y métricas para CMS
    └── social-drafts/              # Micro-contenido listo para publicar
        ├── 01-linkedin/            # Post + Visual Prompt
        ├── 02-x-carousel/          # Hilo de X + Slides + Visual Prompt
        └── 03-short-video/         # Script de video 50s + Visual Prompt
```
