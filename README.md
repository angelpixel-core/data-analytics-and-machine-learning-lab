# Data Analytics & Machine Learning Lab 🧪📊

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![DuckDB](https://img.shields.io/badge/DuckDB-1.1+-FFF000?style=flat&logo=duckdb&logoColor=black)](https://duckdb.org/)
[![dbt](https://img.shields.io/badge/dbt-Core-FF694B?style=flat&logo=dbt&logoColor=white)](https://www.getdbt.com/)
[![Polars](https://img.shields.io/badge/Polars-1.10+-CD792C?style=flat&logo=polars&logoColor=white)](https://pola.rs/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Ruff](https://img.shields.io/badge/Linter-Ruff-261230?style=flat&logo=ruff&logoColor=white)](https://docs.astral.sh/ruff/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Engineering-First Applied Analytics & Machine Learning.**
> Documentando la transición profesional de **Senior Software & Backend Engineer** hacia **Data Analytics**, **Analytics Engineering** y **Machine Learning Aplicado**.

---

## 🧭 Visión y Filosofía

A diferencia de los enfoques puramente teóricos o basados en datasets académicos simplificados (Kaggle/Iris), este laboratorio aplica estándares rigurosos de **ingeniería de software de producción** a la disciplina de datos:

- **Rigor de Software Aplicado a Datos:** Testing automatizado, modularidad, control de versiones semántico y type-safety.
- **Pipelines Idempotentes & Deterministas:** Procesamiento independiente de entornos locales heterogéneos y datos sintéticos con semillas fijas.
- **Full Data Products:** Cada proyecto se diseña y ejecuta de punta a punta: desde la ingestión y modelado relacional/OLAP hasta la capa de visualización, auditoría y distribución de contenido.

---

## 🏗️ Matriz de Proyectos (Full Data Products)

| Proyecto | Dominio de Negocio | Contexto de Referencia | Stack Técnico Principal | Estado |
| :--- | :--- | :--- | :--- | :---: |
| [**`01. Conciliación Financiera`**](projects/proj-01-reconciliation/) ([*Walkthrough*](projects/proj-01-reconciliation/docs/001-walkthrough.md)) | Fintech / Cross-border payments | *Nubi* (PayPal / Wise) | `DuckDB`, `SQL CTEs`, `Marimo RCA`, `Excel Audit`, `FinOps Guardrails` | 🟢 *Completed* |
| [**`02. Anomalías y Trading`**](projects/proj-02-trading-anomaly/) | Crypto Exchange / Order Books | *Bitex* | `Time-Series SQL`, `Isolation Forest`, `XGBoost` | ⚪ *Planned* |
| [**`03. Credit Risk Scoring`**](projects/proj-03-credit-scoring/) | Crowdfunding / Alt. Investments | *SeSocio* | `Polars`, `LightGBM`, `PR-AUC`, `SHAP` | ⚪ *Planned* |
| [**`04. Messaging & Delivery BI`**](projects/proj-04-messaging-bi/) | EdTech / High-Volume Comms | *SchoolStatus* (Twilio) | `Star Schema`, `DAX`, `Power BI / Evidence` | ⚪ *Planned* |

Para el detalle exhaustivo de la especificación técnica de cada proyecto, consulta la [**Especificación Técnica del Laboratorio**](docs/architecture/lab-specification.md).

---

## 🔄 Content Engine Pipeline

Cada desarrollo técnico se transforma en un activo público y reutilizable a través de un pipeline modular:

```mermaid
flowchart LR
    A["1. Core / Lab Code<br/>(Source of Truth)"] --> B["2. Demo Showcase<br/>(Portfolio CMS)"]
    B --> C["3. Artículo Madre<br/>(Technical Blog)"]
    C --> D["4. Micro-contenido<br/>(LinkedIn / X)"]
    D --> E["5. Productos Digitales<br/>(Templates & Guides)"]
```

Cada carpeta de proyecto cuenta con subcarpetas en `docs/` (`docs/showcase/` y `docs/publications/`) que garantizan la generación de:
- `docs/showcase/`: Modelos interactivos (Excel, dashboards HTML) y fichas técnicas de portfolio.
- `docs/publications/article.md`: Publicación técnica profunda detallando trade-offs de arquitectura y lecciones de negocio.
- `docs/publications/social-drafts/`: Snippets comentados, carruseles y guiones de video (*LinkedIn*, *X*).

---

## 📂 Arquitectura del Repositorio

El laboratorio está configurado como un **Monorepo analítico**:

```text
├── docs/                        # Documentación técnica y cheatsheets
│   ├── architecture/            # Especificaciones completas y RFCs
│   └── cheatsheets/             # Guías rápidas (SQL, Polars, Excel, DAX)
├── shared/                      # Módulos compartidos reutilizables
│   ├── generators/              # Generadores de datos sintéticos reproducibles
│   ├── db/                      # Conectores y helpers para DuckDB y Postgres
│   └── utils/                   # Utilidades comunes de validación y métricas
├── projects/                    # Data Products individuales
│   ├── proj-01-reconciliation/  # Motor de conciliación multi-fuente
│   ├── proj-02-trading-anomaly/ # Detección de anomalías en order books
│   ├── proj-03-credit-scoring/  # Modelado de riesgo crediticio
│   └── proj-04-messaging-bi/    # BI dimensional de mensajería masiva
├── docker-compose.yml           # Base de datos local PostgreSQL OLTP
└── pyproject.toml               # Dependencias unificadas gestionadas con uv
```

---

## 🚀 Inicio Rápido

### Prerrequisitos
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recomendado) o `pip` / `poetry`
- Docker (opcional, para servicios auxiliares como Postgres)

### Instalación de Dependencias

```bash
# Clonar el repositorio
git clone <url-del-repositorio>
cd data-analytics-and-machine-learning-lab

# Instalar dependencias con uv en un entorno virtual aislado
uv sync

# Activar el entorno virtual
source .venv/bin/activate
```

### Servicios Auxiliares (PostgreSQL OLTP local)

```bash
docker compose up -d
```

### ⚡ Ejecución Rápida del Proyecto 01 (`make stack/...` — Contrato DX Agnóstico)

El repositorio incluye un `Makefile` raíz con un mapa mental agnóstico de la tecnología (`make stack/{stage}`) que delega la implementación en cada proyecto (`PROJECT=proj-01-reconciliation` por defecto):

```bash
# Ejecutar el ciclo de vida completo de punta a punta (clean -> ingest -> transform -> export -> monitor -> check)
make stack/all

# O ejecutar cada etapa canónica de manera individual (usa 'make stack/<stage>/help' para ver detalles):
make stack/setup              # [sync]       Sincroniza uv sync y activa .githooks
make stack/clean              # [clean]      Limpia artefactos previos (sub-targets: /raw, /processed, /deliverables)
make stack/ingest             # [generate]   Genera los datos sintéticos (1,500 transacciones, SEED=42)
make stack/transform          # [reconcile]  Ejecuta el motor analítico DuckDB + validación Ground Truth (sub: /summary)
make stack/export             # [excel|html] Exporta el modelo Excel (.xlsx) y el reporte RCA (.html) (sub: /excel, /html)
make stack/serve              # [rca]        Levanta el servidor interactivo Marimo RCA en http://localhost:2718
make stack/monitor            # [guardrails] Ejecuta FinOps SLA Guardrails + payloads Slack/Teams/WhatsApp
make stack/check              # [test|lint]  Ejecuta Ruff Linter, Ruff Formatter y la pirámide de 18 pruebas Pytest
```

> 📖 Para una guía interactiva paso a paso de 14 etapas con explicaciones bajo el capó y 22 capturas reales de evidencia, consulta el [**Walkthrough / Golden Path del Proyecto 01**](projects/proj-01-reconciliation/docs/001-walkthrough.md) y la [**Guía de Arquitectura de Sistemas, Bounded Contexts y Blueprint de Solución**](projects/proj-01-reconciliation/docs/006-architecture-and-solution-design.md).

---

## 🛡️ Estándares de Calidad y Ética de Datos

1. **Privacidad Absoluta:** Queda terminantemente prohibido el uso de credenciales, tokens o datos reales de clientes de empresas pasadas. Se opera al 100% con datasets sintéticos deterministas o datos públicos anonimizados.
2. **Determinismo:** Todas las rutinas de generación sintética fijan semillas numéricas explícitas (`seed=42`).
3. **Formateo y Linting:** Todo el código Python se valida contra `ruff` y se implementan *type hints* estrictos.

---

## 📚 Documentación Adicional

- [Especificación Técnica Completa](docs/architecture/lab-specification.md)
- [Cheatsheet de SQL Analítico](docs/cheatsheets/sql-analytics.md) *(Próximamente)*
- [Cheatsheet de Excel para Analistas](docs/cheatsheets/excel-for-analytics.md) *(Próximamente)*
