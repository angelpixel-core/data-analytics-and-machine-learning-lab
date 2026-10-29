# 010 - Refactorización de Directorios: Estructura Canónica y Limpieza del Root 🏛️📂

---

## 1. Visión y Objetivos

Este roadmap formaliza la reorganización estructural del **Proyecto 01 (`projects/proj-01-reconciliation`)** para consolidar un repositorio de nivel de producción que cumpla con los estándares más estrictos de **Clean Architecture / Hexagonal Architecture** y **Data Engineering / Analytics**:
1. **Unificación de Código en `src/reconciliation/`:**
   - La lógica analítica de transformación SQL (`reconcile_movements.sql`) se integra en `infrastructure/persistence/sql/` como recurso directo del adaptador de persistencia `DuckDBAdapter`.
   - La aplicación interactiva Marimo (`reconciliation_rca.py` y sus layouts) se integra en `interfaces/web/marimo/` como adaptador primario (Driving Adapter) de interfaz web.
2. **Consolidación de Entregables en `docs/`:**
   - Creación de `docs/showcase/` para artefactos interactivos finales (`Fintech_Reconciliation_Audit_Model.xlsx`, `rca_dashboard.html`, `portfolio-showcase.md`).
   - Creación de `docs/publications/` para material editorial (`article.md` y `social-drafts/` con LinkedIn, X y video).
3. **Persistencia de Datasets y Configuración en la Raíz:**
   - Conservar `data/` (`raw/` y `processed/`) como directorio de almacenamiento I/O local volátil.
   - Conservar `config/` (`finops_thresholds.json`) para la parametrización declarativa de SLAs.
4. **Árbol Local del Proyecto:**
   - Creación y mantenimiento de `projects/proj-01-reconciliation/TREE.txt` para documentar la estructura local del micro-repo.
5. **Raíz Canónica Limpia (Solo 7 elementos estándar):**
   - `bin/`, `config/`, `data/`, `docs/`, `src/`, `tests/`, `Makefile`, `README.md` y `TREE.txt`.

---

## 2. Matriz de Decisiones Técnicas

| Dimensión | Decisión Acordada | Justificación |
| :--- | :--- | :--- |
| **Ubicación de SQL** | `src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql` | Pertenece a la capa de infraestructura/persistencia de DuckDB. |
| **Ubicación de Marimo** | `src/reconciliation/interfaces/web/marimo/` | Es un adaptador de interfaz primaria (Driving/Inbound Adapter) web interactivo. |
| **Ubicación de Deliverables** | `docs/showcase/` (artefactos demostrativos) y `docs/publications/` (artículos y redes) | Agrupa todo el contenido de lectura y demostración bajo `docs/`. |
| **Datasets y Config** | `data/` y `config/` en el root del proyecto | Respeta el estándar canónico de data engineering para I/O local y configuraciones. |
| **Árbol Local** | `projects/proj-01-reconciliation/TREE.txt` | Facilita la auditoría estructural local del proyecto. |

---

## 3. Checklist de Implementación Paso a Paso

### 3.1 Fase 1 — Movimientos Físicos de Archivos y Carpetas
- [x] Mover `sql/reconcile_movements.sql` a `src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql`.
- [x] Eliminar carpeta vacía `sql/`.
- [x] Mover `notebooks/reconciliation_rca.py` y `notebooks/layouts/` a `src/reconciliation/interfaces/web/marimo/`.
- [x] Eliminar carpeta vacía `notebooks/`.
- [x] Crear `docs/showcase/` y mover el contenido de `deliverables/showcase/`.
- [x] Crear `docs/publications/` y mover `deliverables/article.md` y `deliverables/social-drafts/`.
- [x] Eliminar carpeta vacía `deliverables/`.

### 3.2 Fase 2 — Refactorización de Rutas en Código Fuente (`src/reconciliation/`)
- [x] Actualizar ruta por defecto de SQL en `application/commands/run_reconciliation.py`.
- [x] Actualizar ruta por defecto de Excel en `application/commands/export_excel_audit.py`.
- [x] Actualizar rutas en `interfaces/cli/app.py` (`cmd_export_html`, `cmd_serve_rca`, `cmd_export_excel`).
- [x] Ajustar rutas internas en `src/reconciliation/interfaces/web/marimo/reconciliation_rca.py`.

### 3.3 Fase 3 — Actualización de Automatización (`Makefile`) y Pruebas (`tests/`)
- [x] Actualizar targets en `projects/proj-01-reconciliation/Makefile` (`stack/export/*`, `stack/serve`, `stack/clean/*`).
- [x] Actualizar targets y comentarios en `Makefile` raíz.
- [x] Actualizar ruta de `reconcile_movements.sql` en `tests/test_bdd_anomalies.py`.
- [x] Actualizar tests en `tests/test_sql_reconciliation.py` y `tests/test_excel_audit.py`.
- [x] Actualizar comprobación de estructura hexagonal en `tests/test_reconciliation_smoke.py`.

### 3.4 Fase 4 — Documentación, Árboles Estructurales y Quality Gate
- [x] Generar `projects/proj-01-reconciliation/TREE.txt`.
- [x] Actualizar `TREE.txt` raíz.
- [x] Sincronizar enlaces y árboles en `projects/proj-01-reconciliation/README.md`.
- [x] Sincronizar enlaces en `docs/README.md`, `001-walkthrough.md`, `004-rca-dashboard-usage-guide.md` y `006-architecture-and-solution-design.md`.
- [x] Sincronizar enlaces en `README.md` raíz y `docs/README.md` raíz.
- [x] Ejecutar `make stack/check` (`ruff check`, `ruff format` y `pytest`) asegurando 100% verde.
