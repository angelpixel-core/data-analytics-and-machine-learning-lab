# Roadmap 016: Auditoría del Directorio Shared, Blueprint Canónico y Autonomía de Proyectos 🏛️

**Monorepo: Data Analytics & Machine Learning Lab**

---

## 1. Contexto y Objetivos

- **Meta:** Llevar a cabo una auditoría integral del directorio raíz `shared/` para erradicar directorios fantasma, eliminar modelos duplicados y garantizar que `projects/proj-01-reconciliation` sea un proyecto 100% autónomo y autocontenido.
- **Resultados esperados:**
  - `shared/` liberado de código de dominio particular (eliminación de extractos de PayPal, Wise y Core Ledger de la capa compartida).
  - Migración y consolidación del generador de datos sintéticos dentro de la infraestructura de `proj-01-reconciliation` (`reconciliation_engine/infrastructure/generators/synthetic_data_generator.py`).
  - Purga de carpetas fantasma vacías (`shared/db/`, `shared/utils/`, `shared/docker/`, `shared/generators/`, `shared/tests/`).
  - Adopción de una especificación canónica y principios de gobernanza en [`shared/README.md`](../../shared/README.md) basados en:
    - **Rule of Three:** No abstraer hasta que al menos 2-3 proyectos lo requieran de forma idéntica.
    - **YAGNI & Cero Carpetas Vacías:** Eliminar abstracciones prematuras y directorios sin uso real.
    - **Zero Domain Leakage:** Prohibido ubicar modelos de negocio específicos en `shared/`.
    - **Transparencia de Infraestructura:** `infrastructure/channels/` (Slack, Teams, etc.) e `infrastructure/persistence/` (SQL, Blob Storage vía Floci o Cloud) sin jerarquías intermedias artificiales.
  - Catálogo formal de candidatos a extracción identificados en `proj-01` (`Money`, `Currency`, `DuckDBAdapter`, `MultiChannelWebhookAdapter`, `RichConsoleAdapter`, firmas criptográficas SHA-256) listos para `proj-02`.

---

## 2. Checklist de Fases

- [x] **Fase 1: Consolidación del Generador Sintético en `proj-01`**
  - [x] Crear [`projects/proj-01-reconciliation/src/reconciliation/reconciliation_engine/infrastructure/generators/synthetic_data_generator.py`](../../projects/proj-01-reconciliation/src/reconciliation/reconciliation_engine/infrastructure/generators/synthetic_data_generator.py) conteniendo `ReconciliationDataGenerator` y `export_reconciliation_datasets`.
  - [x] Reutilizar las entidades de dominio de `reconciliation.reconciliation_engine.domain.entities` (`LedgerEntry`, `PayPalStatementRow`, `WiseStatementRow`, `ReconciliationGroundTruth`) eliminando duplicaciones.
  - [x] Actualizar `SyntheticDataGeneratorAdapter` para importar directamente del nuevo módulo interno.
  - [x] Actualizar `projects/proj-01-reconciliation/tests/conftest.py` para desacoplar el fixture de sesión de `shared/`.

- [x] **Fase 2: Reubicación de Tests & Desacoplamiento de Configuración**
  - [x] Mover los tests unitarios del generador a [`projects/proj-01-reconciliation/tests/unit/reconciliation_engine/test_synthetic_generator.py`](../../projects/proj-01-reconciliation/tests/unit/reconciliation_engine/test_synthetic_generator.py).
  - [x] Eliminar `shared/tests/test_shared_smoke.py` y `shared/tests/test_reconciliation_generator.py`.
  - [x] Actualizar `pyproject.toml` fijando `testpaths = ["projects"]`.
  - [x] Eliminar `COPY shared/ /app/shared/` en el `Dockerfile` de `proj-01-reconciliation`.

- [x] **Fase 3: Purga de Directorios Fantasma y Blueprint Canónico en `shared/`**
  - [x] Purgar carpetas vacías y código muerto: `shared/db/`, `shared/utils/`, `shared/docker/`, `shared/generators/`, `shared/tests/`.
  - [x] Crear [`shared/README.md`](../../shared/README.md) con la especificación de gobernanza, la taxonomía canónica de referencia y el catálogo de candidatos para `proj-02`.
  - [x] Configurar [`shared/__init__.py`](../../shared/__init__.py) con metadatos y docstring orientador.

- [x] **Fase 4: Verificación Integral, Quality Gate y Documentación**
  - [x] Actualizar referencias obsoletas en `projects/proj-01-reconciliation/README.md`, `docs/001-walkthrough.md`, `docs/showcase/portfolio-showcase.md`, `docs/publications/article.md`, `docs/007-testing-strategy-and-quality-pyramid.md` y `docs/006-architecture-and-solution-design.md`.
  - [x] Actualizar [`docs/README.md`](../README.md) registrando el Roadmap 016.
  - [x] Ejecutar Quality Gate con `ruff check`, `ruff format` y la suite completa de 62 tests automatizados pasando al 100%.
  - [x] Regenerar los mapas de árbol `TREE.txt`.

