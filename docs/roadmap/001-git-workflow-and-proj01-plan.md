# 001 - Git Workflow, Convención de Ramas, CI y Kickoff del Proyecto 01

---

## 1. Visión y Objetivos

El objetivo de este plan es:
1. **Consolidar y versionar el trabajo fundacional** mediante commits estructurados y atómicos bajo la convención *Conventional Commits*.
2. **Definir la estrategia de ramas (Branching Strategy)** estableciendo la rama `development` como rama única de integración y una nomenclatura estandarizada para ramas de trabajo.
3. **Actualizar el pipeline de CI (`.github/workflows/ci.yml`)** para que reconozca la convención de ramas y se ejecute tanto en `main`, `development` como en ramas de características (`feat/**`, `feature/**`, `fix/**`).
4. **Kickoff técnico del Proyecto 01 (`proj-01-reconciliation`)**: Creación de la rama `feat/proj-01-reconciliation-engine` a partir de `development`, diseño del generador determinista de datos sintéticos multi-fuente (*Core Ledger* vs *Wise* / *PayPal*) y motor analítico con DuckDB.

---

## 2. Estrategia de Ramas y Commits

### 2.1 Jerarquía de Ramas

| Tipo | Patrón | Propósito | Ejemplo |
| :--- | :--- | :--- | :--- |
| **Producción / Trunk** | `main` | Código listo para producción, portfolio y demos finales | `main` |
| **Integración** | `development` | Rama de consolidación activa antes de merge a `main` | `development` |
| **Features / Proyectos** | `feat/proj-<id>-<slug>` | Desarrollo de componentes de un Data Product específico | `feat/proj-01-reconciliation-engine` |
| **Shared / Tooling** | `feat/shared-<slug>` | Nuevos módulos o conectores en `shared/` | `feat/shared-duckdb-connector` |
| **Fixes** | `fix/<slug>` | Corrección de bugs o ajustes de pipeline | `fix/ci-uv-cache` |
| **Documentación** | `docs/<slug>` | Cheatsheets, artículos o guías técnicas | `docs/excel-cheatsheet` |

> **Nota:** La única rama de integración es `development`. No se utiliza `develop`.

### 2.2 Estructura de Commits Atómicos Iniciales
*   **Commit 1 (Scaffolding, Docs & Workspace):**
    ```bash
    git add .gitignore .tool-versions compose.yml pyproject.toml uv.lock README.md TREE.txt docs/ shared/ projects/
    git commit -m "chore: initial repository scaffolding, architecture spec, and workspace config"
    ```
*   **Commit 2 (CI & Tests):**
    ```bash
    git add .github/ shared/tests/ projects/proj-01-reconciliation/tests/
    git commit -m "feat(ci): configure github actions pipeline and smoke tests"
    ```

---

## 3. Configuración del Pipeline de CI (`.github/workflows/ci.yml`)

Los eventos de activación (*triggers*) del CI deben escuchar los cambios en `main`, `development` y ramas de desarrollo:

```yaml
on:
  push:
    branches:
      - main
      - development
      - "feat/**"
      - "feature/**"
      - "fix/**"
  pull_request:
    branches:
      - main
      - development
```

---

## 4. Kickoff del Proyecto 01 (Fintech Reconciliation)

```mermaid
flowchart TD
    subgraph Generador Determinista [shared/generators/fintech.py]
        Seed["Semilla fija (seed=42)"] --> Ledger["Core Ledger (Interno)<br/>- tx_id, amount, currency, status, timestamp"]
        Seed --> Wise["Extracto Wise (Externo)<br/>- Desfase horario (24-72h)<br/>- Comisiones variables"]
        Seed --> PayPal["Extracto PayPal (Externo)<br/>- FX slippage<br/>- Fee fijo + %"]
    end

    subgraph Motor de Conciliación [projects/proj-01-reconciliation]
        Ledger --> Reconciler["DuckDB SQL Engine<br/>- Full Outer Joins<br/>- Window Functions<br/>- Clasificación de discrepancias"]
        Wise --> Reconciler
        PayPal --> Reconciler
        Reconciler --> Matched["Transacciones Pareadas OK"]
        Reconciler --> FeeDiscrepancy["Discrepancia de Comisiones"]
        Reconciler --> TimingLag["En tránsito / Unsettled"]
        Reconciler --> Orphans["Huérfanas / Fantasmas"]
    end

    subgraph Deliverables
        Matched --> ExcelReport["Excel Audit Model (XLOOKUP / Pivot)"]
        FeeDiscrepancy --> ExcelReport
        TimingLag --> ExcelReport
        Orphans --> ExcelReport
        Reconciler --> CMSArticle["Artículo Técnico (article.md)"]
    end
```

### Componentes Técnicos a Desarrollar:
1. `shared/generators/fintech_reconciliation.py`: Generador determinista con `polars`/`pydantic` para simular Core Ledger y extractos de Wise/PayPal con ruido e inconsistencias controladas.
2. `projects/proj-01-reconciliation/src/generate_data.py`: CLI para persistir datasets en `projects/proj-01-reconciliation/data/raw/`.
3. `projects/proj-01-reconciliation/sql/01_reconciliation_duckdb.sql`: Consultas SQL estructuradas con CTEs modulares.
4. `projects/proj-01-reconciliation/src/reconciler.py`: Pipeline que ejecuta DuckDB y clasifica estados de conciliación.
5. `projects/proj-01-reconciliation/tests/test_reconciliation.py`: Asertos de balance contable cero y tests unitarios.

---

## 5. Plan de Verificación

1. **Ramas y Estado:**
   ```bash
   git checkout -b development
   git checkout -b feat/proj-01-reconciliation-engine
   git branch -a
   ```
2. **Validación de Código y Calidad:**
   ```bash
   uv run ruff check .
   uv run ruff format --check .
   uv run pytest
   ```
