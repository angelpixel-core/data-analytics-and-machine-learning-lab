# Roadmap 014: Elevación a Grado de Producción (Product-Grade) 🚀

**Proyecto 01: Multi-Source Financial Reconciliation Engine**

---

## 1. Contexto y Objetivos

- **Meta:** Elevar la solución local hacia un **Data Product de grado de producción (Production-Grade)** listo para operar 24/7.
- **Pila Tecnológica Acordada en `/grill-me`:**
  - **Pydantic v2:** Validación estricta en Rust de contratos de datos y payloads externos de pasarelas (PayPal/Wise) en los bordes de la arquitectura (Opción A: Hexagonal / DDD pura).
  - **FastAPI:** Control plane HTTP/REST unificado para ejecución de lotes, consultas analíticas y recepción de webhooks de eventos en tiempo real con documentación OpenAPI/Swagger interactiva.
  - **PostgreSQL:** Persistencia transaccional de auditoría inmutable (`audit_runs`, `webhook_events`) para cumplimiento y compliance financiero.
  - **Floci Azure Emulator (<https://floci.io/az/>):** Emulación cloud local de Azure Blob Storage y Key Vault con `floci/floci-az:latest`.
  - **Docker Compose (`compose.yml`):** Contenerización declarativa con imágenes Alpine Linux (`postgres:16-alpine`, `floci/floci-az:latest`, `Dockerfile` multi-stage `python:3.11-alpine`) y prefijo de producto `fintech-recon-*`.

---

## 2. Checklist de Fases

- [x] **Fase 1: Contratos de Ingesta y DTOs con Pydantic v2 (Bordes Externos)**
  - [x] Crear estructura de directorios: `src/reconciliation/interfaces/api/dtos/`.
  - [x] Implementar DTOs de entrada validados en Pydantic v2:
    - `PayPalWebhookPayloadDTO`
    - `WiseWebhookPayloadDTO`
    - `LedgerMovementDTO`
  - [x] Implementar DTOs de respuesta y consulta:
    - `ReconciliationRunResponseDTO`
    - `ReconciliationSummaryResponseDTO`
    - `FinOpsGuardrailsResponseDTO`
  - [x] Añadir validadores de céntimos enteros, divisas canónicas (USD, EUR, GBP) y formato ISO de fechas.
  - [x] Implementar suite de tests unitarios de DTOs en `tests/unit/api/test_pydantic_dtos.py`.
  - [x] Verificar validación y rechazo estricto (HTTP 422) con `make stack/test/unit`.

- [x] **Fase 2: Capa Web Operativa con FastAPI (Control Plane + Webhooks)**
  - [x] Agregar dependencias `fastapi>=0.115.0` y `uvicorn[standard]>=0.30.0` a `pyproject.toml` (o `dev`/`dependencies`).
  - [x] Implementar la aplicación FastAPI en `src/reconciliation/interfaces/api/app.py`:
    - Metadata OpenAPI institucional, tags, descripciones y lifespan.
  - [x] Implementar routers modulares en `src/reconciliation/interfaces/api/routers/`:
    - `reconciliation.py`: `POST /api/v1/reconciliation/run`, `GET /summary`, `GET /rankings`.
    - `finops.py`: `GET /api/v1/finops/guardrails`.
    - `reports.py`: `GET /api/v1/reports/excel`, `GET /api/v1/reports/rca-html`.
    - `webhooks.py`: `POST /api/v1/webhooks/{provider}` para ingesta de eventos PayPal, Wise y Ledger.
  - [x] Crear entrypoint ejecutable `bin/api` y target `make stack/serve/api`.
  - [x] Implementar suite de tests de integración de API con `fastapi.testclient.TestClient` en `tests/integration/api/test_fastapi_endpoints.py`.
  - [x] Verificar que todos los endpoints pasen y respondan correctamente con `make stack/test/integration`.

- [x] **Fase 3: Persistencia Transaccional de Auditoría (PostgreSQL)**
  - [x] Crear esquema SQL y adaptador `postgres_audit_adapter.py` para tabla `audit_runs`.
  - [x] Registrar cada corrida con `run_id UUID`, timestamp, STP rate, balances, conteos por estado y firma SHA256.
  - [x] Implementar fallback transparente a archivo Parquet si PostgreSQL no está conectado.
  - [x] Implementar test de persistencia en `tests/integration/persistence/test_postgres_audit.py`.

- [x] **Fase 4: Contenerización Docker Compose Alpine Multi-Stage con Floci**
  - [x] Crear `Dockerfile` multi-stage optimizado para `python:3.11-alpine`:
    - Stage 1 (builder con dependencias de compilación para musl y uv).
    - Stage 2 (runtime Alpine ultra-liviano no-root).
  - [x] Crear `compose.yml` con prefijo `fintech-recon-*`:
    - `fintech-recon-db` (`postgres:16-alpine`).
    - `fintech-recon-floci` (`floci/floci-az:latest`).
    - `fintech-recon-api` (`Dockerfile` Alpine).
  - [x] Agregar targets en `Makefile`: `stack/docker/up`, `stack/docker/build`, `stack/docker/down`, `stack/docker/logs`, `stack/docker/ps`.

- [x] **Fase 5: Verificación Integral, Quality Gate, Documentación y Commit**
  - [x] Ejecutar suite completa con `make stack/check` (Ruff linter + formatter + pytest: 63 tests).
  - [x] Actualizar `TREE.txt` local y del monorepo.
  - [x] Actualizar documentación en `docs/README.md`, `projects/proj-01-reconciliation/README.md`, `001-walkthrough.md`, `006-architecture-and-solution-design.md` y `article.md`.
  - [x] Commit y push sincronizado a git.
