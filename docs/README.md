# Índice de Documentación Técnica 📚

Bienvenido al centro de documentación del **Data Analytics & Machine Learning Lab**. Aquí se consolidan las especificaciones arquitectónicas, hojas de ruta de implementación y recursos técnicos de referencia del repositorio.

---

## 🏛️ Arquitectura y Especificaciones

*   [**Especificación Técnica del Laboratorio**](architecture/lab-specification.md):
    *   Visión y filosofía *Engineering-First*.
    *   Pipeline del *Content Engine* (código, CMS, artículos madre, micro-contenido y monetización).
    *   Matriz de proyectos por dominio (*Fintech*, *Crypto*, *Crowdfunding*, *EdTech*).
    *   Estándares de calidad de software, reproducibilidad y privacidad de datos.
    *   Convenciones de carpetas del Monorepo.

---

## 🗺️ Roadmap y Planes de Ejecución

Documentos técnicos de planificación numerados (*RFC / Execution Plans*):

*   [**`001 - Git Workflow, Convención de Ramas, CI y Kickoff del Proyecto 01`**](roadmap/001-git-workflow-and-proj01-plan.md):
    *   Estrategia de commits atómicos iniciales.
    *   Modelo de branching (`main`, `development`, `feat/proj-<id>-<slug>`).
    *   Disparadores de CI en GitHub Actions.
    *   Diseño del generador de datos y pipeline DuckDB para el Proyecto 01 (Conciliación Financiera).
*   [**`002 - Modelo de Auditoría y Automatización en Excel`**](roadmap/002-excel-audit-model-plan.md):
    *   Automatización del modelo financiero interactivo en Excel (`openpyxl` + `polars`).
    *   Fórmulas dinámicas (`COUNTA`, `COUNTIF`, `SUMIF`, `IF` anidado), tarjetas KPI y formato condicional.
*   [**`003 - Motor de Conciliación en SQL Analítico con DuckDB`**](roadmap/003-duckdb-sql-reconciliation-engine.md):
    *   Procesamiento OLAP in-memory con DuckDB sobre Parquet.
    *   CTEs modulares, normalización multi-proveedor, full outer join y window functions analíticas (`SUM() OVER`, `DENSE_RANK() OVER`).
*   [**`004 - Corrección de Signos, Formato Condicional y Guía Documental en Excel`**](roadmap/004-excel-audit-model-guide-and-fixes.md):
    *   Resolución del desbalance de signos en transferencias de Wise.
    *   Formato condicional semafórico para valores monetarios negativos (egresos de fondos).
    *   Publicación de la guía exhaustiva de auditoría e interfaz en Excel.
*   [**`005 - Pirámide de Testing, BDD con Gherkin y Estrategia de Mutation Testing`**](roadmap/005-test-pyramid-bdd-and-mutation-strategy.md):
    *   Arquitectura de testing por capas con markers (`unit`, `integration`, `bdd`).
    *   Especificación de anomalías en lenguaje ubicuo BDD con `pytest-bdd`.
    *   Reportero visual human-friendly en terminal con `rich`.
    *   Estrategia de Mutation Testing en 2 niveles (acotada en `development` vs exhaustiva en `main`).
*   [**`006 - Dashboard Interactivo de Análisis de Causa Raíz (RCA) en Marimo y DuckDB`**](roadmap/006-interactive-root-cause-analysis-dashboard.md):
    *   Notebook/dashboard interactivo reactivo con Marimo y DuckDB sobre Parquet.
    *   Módulos de desagregación profunda de fugas (FX Slippage, Fee Drift, Orphan Webhooks y Settlement Lag).
    *   Controles reactivos y exportación de evidencias para auditoría.
*   [**`007 - Sistema de Monitoreo FinOps y Alertas Automáticas de Umbrales`**](roadmap/007-finops-threshold-monitoring-and-alerting.md):
    *   Observabilidad financiera con SLAs y guardrails automatizados en DuckDB/Polars.
    *   Despachador multi-canal (Rich terminal banners y payloads de Slack Block Kit / Teams).
    *   Integración de controles en CI/CD.
*   [**`008 - Refactorización Clean/Hexagonal Architecture, CLI Unificada (Typer + bin/) y Makefile Agnóstico`**](roadmap/008-clean-hexagonal-architecture-cli-and-dx-makefile.md):
    *   Separación en 4 anillos concéntricos (`domain`, `application`, `infrastructure`, `interfaces/cli`) dentro de `src/reconciliation/`.
    *   Inyección de dependencias, ejecutables en `bin/` y contrato DX agnóstico puro `make stack/{stage}` (`stack/all` y `stack/<stage>/help`).
*   [**`012 - Refactorización a Vertical Slice Architecture en src/reconciliation`**](roadmap/012-src-vertical-slices-modularization.md):
    *   Modularización por capacidad de negocio (`shared_kernel`, `reconciliation_engine`, `finops_monitoring`, `audit_reporting`, `rca_analytics`).
*   [**`013 - Modularización de Tests por Vertical Slices en la Pirámide de Calidad`**](roadmap/013-tests-vertical-slices-modularization.md):
    *   Reorganización bajo el patrón "Pyramid Outer, Vertical Slice Inner" (`unit/`, `integration/`, `acceptance/step_defs/`, `e2e/`).
    *   Desacoplamiento de BDD en 4 step definitions independientes y test de integración para RCA DuckDB (41 tests).
*   [**`014 - Elevación a Grado de Producción (Product-Grade: FastAPI, Pydantic v2, PostgreSQL, Floci y Docker Compose)`**](roadmap/014-product-grade-evolution-fastapi-floci.md):
    *   Contratos de datos con Pydantic v2 en bordes externos (Hexagonal puro).
    *   Web Control Plane & API RESTful de ingesta en tiempo real con FastAPI (`/run`, `/summary`, `/rankings`, `/guardrails`, `/reports/*`, `/webhooks/*`).
    *   Persistencia transaccional de auditoría inmutable en PostgreSQL (`audit_runs`) con firma digital SHA-256 y fallback automático a Parquet.
    *   Emulación cloud local de Azure Blob Storage y Key Vault con Floci (`floci/floci-az:latest` en :4577).
    *   Contenerización declarativa moderna con `compose.yml`, imágenes `python:3.11-alpine` y prefijo `fintech-recon-*` (63 tests automatizados).
*   [**`015 - Refactorización Agnóstica de Docker Compose & Profiles`**](roadmap/015-docker-compose-refactor-agnostic-profiles.md):
    *   Namespace de proyecto con `name: fintech-recon`.
    *   Servicios y contenedores agnósticos (`db`, `floci`, `api`).
    *   Soporte de perfiles operativos `profiles: ["infra", "full"]` y targets DX de Makefile (`make stack/docker/infra`).
*   [**`016 - Auditoría del Directorio Shared, Blueprint Canónico y Autonomía de Proyectos`**](roadmap/016-shared-directory-audit-and-proj01-autonomy.md):
    *   Erradicación de carpetas fantasma y código muerto en `shared/` (`db/`, `utils/`, `docker/`, `generators/`, `tests/`).
    *   Consolidación del generador sintético y de tests dentro de `proj-01-reconciliation`, garantizando 100% de autonomía.
    *   Establecimiento del blueprint arquitectónico canónico y principios de gobernanza en `shared/README.md` (Rule of Three, YAGNI, Zero Domain Leakage) con catálogo para `proj-02`.

---

## 🚀 Guías de Ejecución (Walkthroughs / Golden Paths)

Recorridos secuenciales paso a paso para ejecutar, probar y auditar los data products del laboratorio:

*   [**`Proyecto 01: Conciliación Financiera (Golden Path en 14 Pasos)`**](../projects/proj-01-reconciliation/docs/001-walkthrough.md):
    *   Guía de inicio a fin desde `make stack/setup`, generación sintética con Minor Units (`make stack/ingest`), ejecución del motor DuckDB (`make stack/transform`), consultas ad-hoc CLI, inspección del modelo Excel (`make stack/export`), Dashboard RCA interactivo en Marimo (`make stack/serve`), pirámide de 18 tests (`make stack/check`) y motor de monitoreo FinOps (`make stack/monitor`).
*   [**`Proyecto 01: Guía del Modelo de Auditoría Financiera en Excel`**](../projects/proj-01-reconciliation/docs/002-excel-audit-guide.md):
    *   Manual de interfaz, convención contable internacional (GAAP/IFRS), fórmulas dinámicas y matriz de resolución de anomalías.
*   [**`Proyecto 01: Preguntas de Negocio e Insights para el CFO`**](../projects/proj-01-reconciliation/docs/003-cfo-business-questions-and-insights.md):
    *   Respuestas directas a las 5 preguntas estratégicas del CFO: tasa STP del 61%, $96.8K de varianza neta, 95.9% de fuga en FX Slippage y playbook con SLAs.
*   [**`Proyecto 01: Guía de Uso del Dashboard RCA Interactivo (Marimo)`**](../projects/proj-01-reconciliation/docs/004-rca-dashboard-usage-guide.md):
    *   Manual de ejecución interactiva y exportación estática (`rca_dashboard.html`) de los 4 módulos analíticos en Altair.
*   [**`Proyecto 01: Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes`**](../projects/proj-01-reconciliation/docs/005-finops-incident-response-and-guardrails.md):
    *   Matriz de los 4 SLA Gates, payloads para Slack Block Kit / Teams Adaptive Cards / WhatsApp y protocolo de escalamiento operativo.
*   [**`Proyecto 01: Arquitectura de Sistemas, Bounded Contexts y Blueprint de Solución`**](../projects/proj-01-reconciliation/docs/006-architecture-and-solution-design.md):
    *   Bounded Context formal `Financial Reconciliation & Settlement Audit`, diagramas C4 y Data Flow, Blueprint animado para frontend CMS y especificación DX.
*   [**`Proyecto 01: Centro de Documentación`**](../projects/proj-01-reconciliation/docs/README.md):
    *   Índice estructurado y orden de lectura recomendado para el Proyecto 01.

---

## 📝 Cheatsheets y Guías de Referencia

*   **SQL Analítico:** Patrones avanzados de CTEs y Window Functions *(Próximamente)*
*   **Polars vs Pandas:** Guía de optimización y manipulación vectorizada *(Próximamente)*
*   **Excel para Analistas:** Modelos de auditoría financiera con fórmulas modernas *(Próximamente)*
*   **Power BI & DAX:** Modificadores de contexto y modelado dimensional *(Próximamente)*
