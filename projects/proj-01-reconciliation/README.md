# Proyecto 01: Conciliación Financiera y Detección de Discrepancias

**Dominio:** Fintech & Cross-border Payments  
**Contexto de Referencia:** Nubi (*PayPal, Wise, adquirentes locales*)  
**Stack Principal:** DuckDB, PostgreSQL, Python (Polars/Pandas), Excel Avanzado  

> 🚀 **¿Quieres clonar, ejecutar y auditar este proyecto paso a paso?**  
> Consulta la [**Guía Completa de Ejecución (Walkthrough / Golden Path en 10 Pasos)**](docs/001-walkthrough.md) para un recorrido reproducible de punta a punta con placeholders para evidencias visuales.

---

## 🎯 Objetivo de Negocio

Construir un motor de conciliación automatizado para parear transacciones multi-fuente heterogéneas contra el libro mayor contable (*Core Ledger*), detectando y categorizando automáticamente:
1. **Comisiones implícitas / discrepancias de fees:** Diferencias entre el monto esperado y el liquidado por el proveedor.
2. **Fluctuación cambiaria (FX spread / slippage):** Diferencias en el tipo de cambio aplicado en transacciones cross-border vs tipo de cambio de referencia.
3. **Desfases temporales (Timing lag / Unsettled funds):** Operaciones registradas en el ledger cuya confirmación bancaria ocurre con 24-72h de retraso.
4. **Fantasmas y duplicados (Orphan records):** Transacciones presentes en extractos de pasarelas sin asiento contable correspondiente y viceversa.

---

## 🧠 Prerrequisitos Técnicos y de Dominio

Para comprender e interactuar a fondo con este proyecto, se recomienda familiaridad con:

* **Python 3.11+ & Gestor `uv`:** Uso de entornos virtuales aislados, lockfiles reproducibles y tipado estático con Data Classes.
* **SQL Analítico (OLAP):** Comprensión profunda de Common Table Expressions (CTEs), uniones externas bi-direccionales (`FULL OUTER JOIN`) y *Window Functions* (`SUM() OVER (PARTITION BY ... ORDER BY ...)`, `DENSE_RANK()`).
* **Ingeniería de Datos en FinTech:** Modelado en *Minor Currency Units* (importes en céntimos enteros `amount_cents: BIGINT` para erradicar errores de redondeo de coma flotante IEEE 754).
* **DuckDB:** Ejecución de consultas analíticas vectorizadas in-process directamente sobre archivos Parquet particionados sin sobrecarga de base de datos cliente-servidor.
* **Auditoría Financiera en Excel:** Fórmulas dinámicas (`COUNTA`, `COUNTIF`, `SUMIF`, `IF` multicondicional anidado) y reglas de formato condicional semafórico.

---

## 📦 Entregables del Data Product

- [x] **Generador de Datos Sintéticos:** Generador determinista reproducible con Minor Currency Units (céntimos enteros) y tabla de auditoría Ground Truth (`shared/generators/reconciliation_generator.py`).
- [x] **SQL Reconciliation Engine:** Modelos analíticos (CTEs y Window Functions) implementados sobre DuckDB con 100% de coincidencia exacta vs Ground Truth (`sql/reconcile_movements.sql`, `src/run_sql_reconciliation.py`).
- [x] **Excel Audit Model:** Modelo interactivo con `COUNTA`, `COUNTIF`, `SUMIF`, `IF` anidado, tarjetas KPI y reglas de formato condicional de auditoría (`deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`).
- [x] **Deliverables & Content Engine:**
  - [x] `deliverables/article.md`: Post técnico pilar de arquitectura de conciliación financiera (CMS-ready).
  - [x] `deliverables/showcase/`: Libro interactivo de auditoría en Excel y resumen técnico para CMS (`portfolio-showcase.md`).
  - [x] `deliverables/social-drafts/`: Lecciones aprendidas, carruseles, video scripts y prompts visuales (LinkedIn, X, TikTok).
- [x] **Documentación Técnica & Auditoría:**
  - [x] `docs/README.md`: Índice centralizado y orden de lectura de la documentación.
  - [x] `docs/001-walkthrough.md`: Guía de ejecución en 10 pasos con comandos y capturas de evidencia.
  - [x] `docs/002-excel-audit-guide.md`: Manual de interfaz de auditoría, signos contables y diccionario de columnas A–M.

---

## 💻 Cómo Probar y Explorar Interactivamente el Proyecto

El proyecto está diseñado bajo el principio *Engineering-First*, permitiendo interactuar con los datos en diferentes niveles:

### 1. Re-generación de Datasets Sintéticos (1,500 transacciones)
```bash
uv run python shared/generators/reconciliation_generator.py
```

### 2. Ejecución del Pipeline Analítico DuckDB y Validación vs Ground Truth
```bash
uv run python projects/proj-01-reconciliation/src/run_sql_reconciliation.py
# Salida esperada: Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)
```

### 3. Consultas Ad-Hoc Interactivas desde Terminal (DuckDB CLI)
Puedes explorar las discrepancias directamente sobre el archivo Parquet generado:
```bash
# Distribución de transacciones y varianza neta acumulada por estado:
uv run python -c "
import duckdb
duckdb.sql('''
SELECT
    audit_status,
    COUNT(*) AS total_transacciones,
    ROUND(SUM(gross_variance_cents)/100.0, 2) AS varianza_usd
FROM read_parquet('projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet')
GROUP BY audit_status
ORDER BY total_transacciones DESC
''').show()
"
```

> ℹ️ El paquete Python `duckdb` no incluye el ejecutable CLI, por eso se usa el módulo vía `uv run python -c`. Si prefieres el shell interactivo, instala el CLI aparte (`brew install duckdb`).

### 4. Generación y Apertura del Modelo de Excel Interactivo
```bash
uv run python projects/proj-01-reconciliation/src/generate_excel_audit.py
open projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx
```
> 📘 Consulta la [Guía del Modelo de Auditoría en Excel](docs/002-excel-audit-guide.md) para conocer en detalle las convenciones contables (signos, paréntesis), fórmulas vivas y el diccionario de columnas A–M.

### 5. Ejecución de la Suite de Pruebas Unitarias
```bash
uv run pytest projects/proj-01-reconciliation/tests/ -v
```

---

## 📂 Estructura del Proyecto

```text
proj-01-reconciliation/
├── docs/
│   ├── README.md                   # Índice central y orden de lectura de documentación
│   ├── 001-walkthrough.md          # Guía de ejecución paso a paso (Golden Path en 10 Pasos)
│   └── 002-excel-audit-guide.md    # Manual de interfaz contable, signos y columnas Excel
├── src/
│   ├── generate_excel_audit.py     # Generador de modelo interactivo en Excel
│   └── run_sql_reconciliation.py   # Runner DuckDB con validación vs Ground Truth
├── sql/
│   └── reconcile_movements.sql      # Pipeline analítico OLAP (CTEs + Window Functions)
├── tests/
│   ├── test_excel_audit.py         # Validación de fórmulas vivas y celdas KPI
│   ├── test_reconciliation_smoke.py# Smoke test de estructura
│   └── test_sql_reconciliation.py  # Test de precisión (100% vs Ground Truth)
├── notebooks/                       # Exploración y prototipado ad-hoc (.gitkeep)
├── data/
│   ├── raw/                        # Extractos sintéticos CSV/Parquet y Ground Truth
│   └── processed/                  # Dataset conciliado (reconciled_movements.parquet)
└── deliverables/
    ├── article.md                  # Artículo técnico pilar (~9 min) para CMS
    ├── showcase/
    │   ├── Fintech_Reconciliation_Audit_Model.xlsx # Modelo descargable
    │   └── portfolio-showcase.md   # Ficha técnica y métricas para CMS
    └── social-drafts/              # Micro-contenido listo para publicar
        ├── 01-linkedin/            # Post + Visual Assets (GIF/JPG/prompt.md)
        ├── 02-x-carousel/          # Hilo de X + Slides + Visual Assets (GIF/JPG/prompt.md)
        └── 03-short-video/         # Script de video 50s + Visual Assets (prompt.md)
```
