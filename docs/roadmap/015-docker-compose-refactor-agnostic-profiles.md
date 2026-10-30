# Roadmap 015: Refactorización Agnóstica de Docker Compose & Profiles 🐳

**Proyecto 01: Multi-Source Financial Reconciliation Engine**

---

## 1. Contexto y Objetivos

- **Meta:** Refactorizar la configuración de Docker Compose en `projects/proj-01-reconciliation/compose.yml` para adoptar las mejores prácticas del estándar moderno de la **Compose Specification**:
  - Declarar el namespace del proyecto a nivel superior con `name: fintech-recon`.
  - Definir claves de servicios y nombres de contenedores agnósticos (`db`, `floci`, `api`).
  - Implementar la propiedad `profiles` para segregar entornos de ejecución (`infra`, `api`, `full`).
  - Habilitar flujos DX híbridos mediante Makefiles (`PROFILE ?= full`, `make stack/docker/infra`).
  - Mantener redes (`net` $\rightarrow$ `fintech-recon-net`) y volúmenes (`pgdata`, `flocidata`) desacoplados con resolución DNS interna agnóstica (`db:5432`, `floci:4577`).

---

## 2. Checklist de Fases

- [x] **Fase 1: Refactorización de `compose.yml` (Claves Agnósticas y Profiles)**
  - [x] Agregar la clave raíz `name: fintech-recon`.
  - [x] Renombrar el servicio `fintech-recon-db` a `db` con `container_name: db` y `profiles: ["infra", "full"]`.
  - [x] Renombrar el servicio `fintech-recon-floci` a `floci` con `container_name: floci` y `profiles: ["infra", "full"]`.
  - [x] Renombrar el servicio `fintech-recon-api` a `api` con `container_name: api` y `profiles: ["api", "full"]`.
  - [x] Actualizar la resolución DNS en `api`:
    - `DATABASE_URL: postgresql://recon_user:recon_pass@db:5432/recon_audit`
    - `AZURE_STORAGE_EMULATOR_URL: http://floci:4577`
  - [x] Actualizar dependencias internas (`depends_on` hacia `db` y `floci`).
  - [x] Renombrar redes (`net` con `name: fintech-recon-net`) y volúmenes (`pgdata`, `flocidata`).
  - [x] Validar sintaxis con `docker compose -f projects/proj-01-reconciliation/compose.yml config`.

- [x] **Fase 2: Soporte de Perfiles en Makefiles (`Makefile` y `projects/proj-01-reconciliation/Makefile`)**
  - [x] Incorporar variable `PROFILE ?= full` en ambos Makefiles.
  - [x] Actualizar targets `stack/docker/up`, `stack/docker/build`, `stack/docker/logs` para aceptar `--profile $(PROFILE)`.
  - [x] Crear targets específicos `stack/docker/dev`, `stack/docker/test` y `stack/docker/infra` para arrancar únicamente `db` y `floci` para desarrollo local en el host o CI.
  - [x] Actualizar target `stack/docker/down` y `stack/docker/ps` para operar de forma transparente con `--profile full`.
  - [x] Actualizar la documentación interactiva en `make stack/docker/help`.

- [x] **Fase 3: Actualización Documental y Diagramas C4**
  - [x] Actualizar [`projects/proj-01-reconciliation/README.md`](../../projects/proj-01-reconciliation/README.md) con la nueva convención de perfiles y servicios.
  - [x] Actualizar [`projects/proj-01-reconciliation/docs/001-walkthrough.md`](../../projects/proj-01-reconciliation/docs/001-walkthrough.md) (Paso 16: Comandos por perfil `dev`, `test`, `infra` y `full`).
  - [x] Actualizar [`projects/proj-01-reconciliation/docs/006-architecture-and-solution-design.md`](../../projects/proj-01-reconciliation/docs/006-architecture-and-solution-design.md) (Diagrama C4 de la Sección 7 con DNS `db`, `floci`, `api`).
  - [x] Registrar este roadmap en [`docs/README.md`](../README.md).

- [x] **Fase 4: Verificación Integral, Quality Gate y Sincronización Git**
  - [x] Validar resolución de perfiles con `docker compose ... --profile dev config --services`, `--profile test config --services`, `--profile infra config --services` y `--profile full config --services`.
  - [x] Ejecutar el Quality Gate completo con `make stack/check` (Ruff linter + formatter + 63 tests).
  - [x] Regenerar `TREE.txt` local y general si hubiera cambios estructurales.
  - [x] Commit atómico y push sincronizado a `origin/feat/proj-01-reconciliation-engine`.

