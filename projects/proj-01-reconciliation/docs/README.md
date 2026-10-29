# Documentación Técnica: Proyecto 01 - Conciliación Financiera Multi-Fuente 📚

Este directorio consolida las guías técnicas, manuales de auditoría y recorridos de ejecución paso a paso para el **Proyecto 01: Conciliación Financiera Multi-Fuente y Detección de Discrepancias**.

---

## 🗺️ Orden de Lectura Recomendado

Para una comprensión técnica y operativa progresiva del proyecto, se sugiere seguir el siguiente orden:

```text
reconciliation/docs/
├── README.md                           # [Tú estás aquí] Índice central de documentación
├── 001-walkthrough.md                  # Paso 1: Recorrido integral de punta a punta (Golden Path)
├── 002-excel-audit-guide.md            # Paso 2: Manual de interfaz contable y modelo en Excel
├── 003-cfo-business-questions-and-insights.md # Paso 3: Preguntas de negocio e insights para el CFO
├── 004-rca-dashboard-usage-guide.md           # Paso 4: Guía de uso del dashboard RCA interactivo (Marimo)
├── 005-finops-incident-response-and-guardrails.md # Paso 5: Monitoreo FinOps, Guardrails y Respuesta a Incidentes
├── 006-architecture-and-solution-design.md     # Paso 6: Arquitectura de Sistemas, Bounded Contexts y Blueprint
└── 007-testing-strategy-and-quality-pyramid.md # Paso 7: Estrategia de Testing y Pirámide de Calidad de 4 Niveles
```

### 1. [001 - Guía de Ejecución de Punta a Punta (Walkthrough / Golden Path en 14 Pasos)](001-walkthrough.md)

* **Audiencia:** Ingenieros de datos, analistas de software y evaluadores técnicos.
* **Propósito:** Proporcionar un camino dorado de **14 pasos secuenciales, idempotentes y reproducibles** para clonar el repositorio, instalar dependencias con `uv` (`make stack/setup`), limpiar artefactos de ciclos previos (`make stack/clean`), generar datasets sintéticos deterministas con Minor Currency Units (`make stack/ingest`), ejecutar el motor analítico DuckDB (`make stack/transform`), realizar consultas ad-hoc desde terminal, auditar el libro interactivo de Excel (`make stack/export`), explorar y exportar el **Dashboard RCA en Marimo (`make stack/serve`)**, validar la pirámide completa de 18 pruebas (`unit`, `integration`, `bdd`) con `pytest` y `Rich` (`make stack/check`), y ejecutar el **Motor de Monitoreo FinOps y Despacho de Alertas (`make stack/monitor`)**.
* **Elementos Clave:** Comandos reproducibles, explicaciones de bajo nivel ("Bajo el capó"), anexo de limpieza (`Clean Slate`) y **22 capturas de pantalla reales** embebidas desde `docs/assets/walkthrough/`.

### 2. [002 - Guía del Modelo de Auditoría Financiera en Excel](002-excel-audit-guide.md)

* **Audiencia:** Directores financieros (CFO), auditores internos, analistas de conciliación y tesorería.
* **Propósito:** Documentar la arquitectura contable, convenciones de signos, fórmulas dinámicas y matriz de resolución de anomalías del libro interactivo [`Fintech_Reconciliation_Audit_Model.xlsx`](../deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx).
* **Elementos Clave:**
  * **Convención Contable (GAAP/IFRS):** Formato `$#,##0.00;($#,##0.00);"-"`, significado de los paréntesis en valores negativos y flujo neto de caja (`Net Ledger Cash Movement`).
  * **Diccionario de Pestaña Executive Summary:** Tarjetas KPI (B4:F5) y tabla de auditoría con fórmulas vivas (`COUNTA`, `COUNTIF`, `SUMIF`).
  * **Diccionario de Pestaña Ledger Reconciliation:** Detalle exhaustivo de columnas de la **A** a la **M** (`Provider Net`, `Variance`, clasificación multicondicional de estado y acción requerida).
  * **Playbook Operativo de Anomalías:** Acciones ante `EXACT_MATCH`, `ORPHAN_LEDGER`, `FX_SLIPPAGE`, `FEE_DRIFT` y `SETTLEMENT_LAG`.

### 3. [003 - Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md)

* **Audiencia:** Chief Financial Officer (CFO), Head of Payments, FinOps y Líderes de Negocio.
* **Propósito:** Traducir los resultados cuantitativos del modelo de auditoría en respuestas directas a las 5 preguntas estratégicas de la alta dirección: eficiencia operativa (tasa STP del 61%), capital en riesgo ($96.8K de varianza neta), análisis de causa raíz (95.9% de fuga en FX Slippage), cumplimiento de contratos de pasarelas (Fee Drift) y resiliencia de webhooks (Orphan Ledger).
* **Elementos Clave:** Desglose analítico de la muestra real de 100 operaciones, diagnóstico de impacto de negocio y matriz de decisiones con SLAs por departamento.

### 4. [004 - Guía de Uso y Arquitectura Bloque a Bloque del Dashboard RCA Interactivo (`http://localhost:2718/`)](004-rca-dashboard-usage-guide.md)

* **Audiencia:** Analistas de auditoría, FinOps, tesorería y evaluadores técnicos.
* **Propósito:** Documentar bloque a bloque la aplicación reactiva `notebooks/reconciliation_rca.py` expuesta en `http://localhost:2718/` y exportada a `deliverables/showcase/rca_dashboard.html`, combinando para cada uno de sus **8 bloques funcionales**: (1) **Especificación Técnica** del grafo reactivo DAG (Marimo + DuckDB + Polars + Altair), (2) **Captura Visual Real** (`docs/assets/walkthrough/rca-marimo-edit-localhost-2718.png` y `docs/assets/walkthrough/rca-html-01..06.png`), y (3) **Lectura Canónica y Operativa de Negocio** traducida a lenguaje humano/financiero.
* **Elementos Clave:** Desglose de los 8 bloques interactivos, comandos `uv run marimo`, playbooks de investigación "What-If" y exportación de sub-tablas de evidencia a CSV.

### 5. [005 - Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes](005-finops-incident-response-and-guardrails.md)

* **Audiencia:** Ingenieros de Confiabilidad Financiera (FinOps), Tesorería, Plataforma y DevOps.
* **Propósito:** Documentar los 4 SLA Gates automatizados (`finops_thresholds.json`), el caso de uso `EvaluateFinOpsGuardrailsCommand`, el despachador de alertas multi-canal (Rich Console, Slack Block Kit, Teams Adaptive Cards y WhatsApp Cloud API) y el protocolo de escalamiento por severidad (`INFO`, `WARNING`, `CRITICAL`).

### 6. [006 - Arquitectura de Sistemas, Bounded Contexts y Blueprint de Solución](006-architecture-and-solution-design.md)

* **Audiencia:** Solutions Architects, Staff Engineers, Tech Leads, Desarrolladores Frontend/Fullstack y Evaluadores Técnicos.
* **Propósito:** Especificar el Bounded Context formal `Financial Reconciliation & Settlement Audit`, el Ubiquitous Language, la arquitectura hexagonal en 4 capas concéntricas con diagramas Mermaid (C4 Component y Data Flow Sequence), la especificación interactiva del Blueprint Animado fotograma por fotograma (para frontend SVG/Canvas/React) y el contrato DX desacoplado en `bin/` y `Makefile`.

### 7. [007 - Estrategia de Testing y Pirámide de Calidad de 4 Niveles](007-testing-strategy-and-quality-pyramid.md)

* **Audiencia:** QA Engineers, Data Engineers, FinOps Auditors, Tech Leads y Evaluadores Técnicos.
* **Propósito:** Documentar la pirámide de calidad de 4 niveles (`unit`, `integration`, `acceptance/bdd`, `e2e`), el contraste metodológico entre el testing tradicional de software y el testing en Data Analytics & ML, el benchmark de herramientas de calidad (Great Expectations, dbt tests, SodaCL, AWS Deequ, Evidently AI vs. DuckDB + Pytest-BDD), la especificación de los 4 features Gherkin como Living Documentation para auditoría externa y la guía operativa de comandos Makefile.

---

## 🔗 Relación con los Componentes del Proyecto

| Recurso | Ruta en el Repositorio | Descripción Técnica |
| :--- | :--- | :--- |
| **Paquete Vertical Slice** | [`../src/reconciliation/`](../src/reconciliation/) | 4 Slices (`reconciliation_engine`, `finops_monitoring`, `audit_reporting`, `rca_analytics`) y `shared_kernel`. |
| **Entrypoints CLI (`bin/`)** | [`../bin/`](../bin/) | Ejecutables `reconcile-cli`, `ingest`, `transform`, `export`, `serve` y `monitor`. |
| **Makefile de Proyecto** | [`../Makefile`](../Makefile) | Implementación encapsulada del contrato agnóstico `make stack/{stage}`. |
| **Pipeline SQL Analítico** | [`../src/reconciliation/reconciliation_engine/infrastructure/persistence/sql/reconcile_movements.sql`](../src/reconciliation/reconciliation_engine/infrastructure/persistence/sql/reconcile_movements.sql) | Motor de conciliación OLAP en DuckDB con CTEs y Window Functions. |
| **Adaptador DuckDB OLAP** | [`../src/reconciliation/reconciliation_engine/infrastructure/persistence/duckdb_adapter.py`](../src/reconciliation/reconciliation_engine/infrastructure/persistence/duckdb_adapter.py) | Ejecución in-memory de SQL, métricas SLA y consultas RCA sobre Parquet. |
| **Adaptador Excel (OpenPyXL)** | [`../src/reconciliation/audit_reporting/infrastructure/exporters/openpyxl_excel_adapter.py`](../src/reconciliation/audit_reporting/infrastructure/exporters/openpyxl_excel_adapter.py) | Generador programático del archivo `.xlsx` con fórmulas dinámicas y Polars. |
| **Modelo Excel Descargable** | [`showcase/Fintech_Reconciliation_Audit_Model.xlsx`](showcase/Fintech_Reconciliation_Audit_Model.xlsx) | Entregable interactivo de auditoría para showcase. |
| **Preguntas de Negocio (CFO)** | [`003-cfo-business-questions-and-insights.md`](003-cfo-business-questions-and-insights.md) | Análisis de impacto de negocio, causa raíz y playbook con SLAs para el CFO. |
| **Especificación BDD (Gherkin)** | [`../tests/acceptance/features/`](../tests/acceptance/features/) | 4 Features Gherkin como Living Documentation: Ingestión, 7 Anomalías, SLAs y Excel. |
| **Dashboard RCA (Marimo)** | [`../src/reconciliation/rca_analytics/interfaces/web/marimo/reconciliation_rca.py`](../src/reconciliation/rca_analytics/interfaces/web/marimo/reconciliation_rca.py) | Notebook reactivo con DuckDB y Altair para análisis de causa raíz. |
| **Reporte RCA Estático** | [`showcase/rca_dashboard.html`](showcase/rca_dashboard.html) | Exportación HTML del dashboard para showcase. |
| **Adaptador Webhooks FinOps** | [`../src/reconciliation/finops_monitoring/infrastructure/notifications/webhook_notifier_adapter.py`](../src/reconciliation/finops_monitoring/infrastructure/notifications/webhook_notifier_adapter.py) | Despachador multi-canal (Slack Block Kit, Teams Adaptive Cards y WhatsApp). |
| **Umbrales FinOps (SLAs)** | [`../config/finops_thresholds.json`](../config/finops_thresholds.json) | Configuración declarativa de umbrales de STP, varianza, huérfanos y fees. |
| **Guía de Incidentes FinOps** | [`005-finops-incident-response-and-guardrails.md`](005-finops-incident-response-and-guardrails.md) | Runbook operativo y protocolo de respuesta ante violaciones de SLA. |
| **Blueprint de Arquitectura** | [`006-architecture-and-solution-design.md`](006-architecture-and-solution-design.md) | Bounded Contexts, Diagramas C4/Data Flow, Blueprint Animado y DX. |
| **Estrategia y Pirámide de Testing** | [`007-testing-strategy-and-quality-pyramid.md`](007-testing-strategy-and-quality-pyramid.md) | Metodología de testing en datos, benchmark de herramientas y pirámide de 4 niveles. |
| **Suite de Pruebas Piramidal** | [`../tests/`](../tests/) | Pruebas organizadas por capas (`unit`, `integration`, `acceptance`, `e2e`) con reporter Rich. |
| **Artículo Técnico Madre** | [`publications/article.md`](publications/article.md) | Publicación técnica en profundidad (~9 min) para CMS y blog. |

---

## 📐 Convención de Nomenclatura del Directorio

* Todos los documentos técnicos de este directorio (a excepción del archivo central `README.md`) utilizan un **prefijo numérico de 3 dígitos** (`001-`, `002-`, etc.) que define su secuencia lógica de lectura y su nombre físico está formateado en **minúsculas y guiones** (kebab-case).
* Todos los enlaces entre documentos utilizan **rutas relativas estrictas** para garantizar la portabilidad del repositorio sin dependencias del sistema operativo o entornos locales.
