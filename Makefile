# ==============================================================================
# Data Analytics & Machine Learning Lab — Root Agnostic DX Makefile
# ==============================================================================
# Mapa mental universal y agnóstico de la tecnología (`make stack/{stage}`).
# Cada proyecto (`PROJECT=proj-01-reconciliation`, etc.) encapsula su propia
# tecnología e implementación dentro de `projects/$(PROJECT)/Makefile`.
# ==============================================================================

PROJECT      ?= proj-01-reconciliation
PROJ_PATH    := projects/$(PROJECT)
UV           ?= uv
SEED         ?= 42
TXS          ?= 1500
SAMPLE_SIZE  ?= 100
TOP_N        ?= 2
LIMIT        ?= 8
PORT         ?= 2718
API_PORT     ?= 8000
FORMAT       ?= all
SCOPE        ?= all
STRICT       ?= false
PROFILE      ?= full

.DEFAULT_GOAL := help

.PHONY: help \
	stack/setup stack/setup/help \
	stack/clean stack/clean/raw stack/clean/processed stack/clean/deliverables stack/clean/help \
	stack/ingest stack/ingest/help \
	stack/transform stack/transform/summary stack/transform/ranking stack/transform/help \
	stack/export stack/export/excel stack/export/html stack/export/help \
	stack/serve stack/serve/api stack/serve/api/help stack/serve/help \
	stack/docker stack/docker/up stack/docker/dev stack/docker/test stack/docker/infra stack/docker/build stack/docker/down stack/docker/logs stack/docker/ps stack/docker/help \
	stack/monitor stack/monitor/help \
	stack/test stack/test/unit stack/test/integration stack/test/acceptance stack/test/e2e stack/test/help \
	stack/check stack/check/lint stack/check/format stack/check/test stack/check/unit stack/check/integration stack/check/bdd stack/check/acceptance stack/check/e2e stack/check/help \
	stack/all stack/all/help

help:
	@echo "=============================================================================="
	@echo "🛠️  Data Analytics & ML Lab — Contrato DX Agnóstico (PROJECT=$(PROJECT))"
	@echo "=============================================================================="
	@echo ""
	@echo "📦  TARGETS CANÓNICOS AGNÓSTICOS (Ciclo de Vida de Datos):"
	@echo "  make stack/setup       [sync]        Synchronizes (sync) environment dependencies with 'uv sync' and activates .githooks"
	@echo "  make stack/clean       [clean]       Cleans generated data and showcase artifacts (sub: /raw, /processed, /deliverables)"
	@echo "  make stack/ingest      [generate]    Generates (generate) and ingests deterministic synthetic datasets (SEED=$(SEED), TXS=$(TXS))"
	@echo "  make stack/transform   [reconcile]   Reconciles (reconcile) and transforms domain data in DuckDB OLAP (sub: /summary, /ranking)"
	@echo "  make stack/export      [excel|html]  Exports (excel .xlsx audit model & html report) showcase deliverables (sub: /excel, /html)"
	@echo "  make stack/serve       [rca]         Serves interactive Root Cause Analysis (rca) Marimo dashboard on http://localhost:$(PORT)"
	@echo "  make stack/monitor     [guardrails]  Evaluates FinOps SLA guardrails and dispatches multi-channel webhooks (STRICT=$(STRICT))"
	@echo "  make stack/test        [test]        Runs 4-tier testing pyramid (sub: /unit, /integration, /acceptance, /e2e)"
	@echo "  make stack/check       [lint|test]   Runs Quality Gate (lint, format) and automated tests (sub: /lint, /format, /test, /unit, /integration, /acceptance, /e2e)"
	@echo "  make stack/all         [golden-path] Executes the complete end-to-end lifecycle (clean -> ingest -> transform -> export -> monitor -> check)"
	@echo ""
	@echo "💡  AYUDA DETALLADA POR ETAPA:"
	@echo "  Ejecuta 'make stack/<stage>/help' (ej. 'make stack/setup/help', 'make stack/ingest/help') para ver opciones y semántica."
	@echo "=============================================================================="

# ------------------------------------------------------------------------------
# 1. TARGETS CANÓNICOS AGNÓSTICOS DEL CICLO DE VIDA + HELP POR TAREA
# ------------------------------------------------------------------------------

stack/setup:
	$(UV) sync --all-groups
	git config core.hooksPath .githooks
	@echo "✅ [stack/setup] Entorno uv sincronizado (sync) y .githooks activados."

stack/setup/help:
	@echo "🔧 [stack/setup] — Environment Synchronization (sync) & Git Hooks"
	@echo "  Descripción: Synchronizes (sync) project dependencies across workspace groups using 'uv sync --all-groups'"
	@echo "               and configures Git hooks ('core.hooksPath = .githooks')."
	@echo "  Uso:         make stack/setup"

stack/clean:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean

stack/clean/raw:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean/raw

stack/clean/processed:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean/processed

stack/clean/deliverables:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean/deliverables

stack/clean/help:
	@echo "🧹 [stack/clean] — Workspace & Artifact Sanitization (clean)"
	@echo "  Descripción: Cleans (clean) generated raw inputs, processed Parquet/JSON tables, and showcase deliverables."
	@echo "  Sub-targets: make stack/clean | make stack/clean/raw | make stack/clean/processed | make stack/clean/deliverables"

stack/ingest:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/ingest SEED=$(SEED) TXS=$(TXS)

stack/ingest/help:
	@echo "📥 [stack/ingest] — Data Ingestion & Synthetic Generation (generate)"
	@echo "  Descripción: Generates (generate) and ingests deterministic synthetic financial datasets (PayPal CSV, Wise CSV,"
	@echo "               Internal Ledger Parquet, and Ground Truth Parquet) with seeded anomalies."
	@echo "  Parámetros:  SEED=$(SEED) (semilla PRNG), TXS=$(TXS) (volumen de transacciones)"
	@echo "  Uso:         make stack/ingest SEED=42 TXS=1500"

stack/transform:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/transform

stack/transform/summary:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/transform/summary

stack/transform/ranking:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/transform/ranking TOP_N=$(TOP_N) LIMIT=$(LIMIT)

stack/transform/help:
	@echo "⚙️  [stack/transform] — Domain Analytical Engine & Reconciliation (reconcile)"
	@echo "  Descripción: Reconciles (reconcile) multi-currency movements in DuckDB OLAP using minor currency units (cents),"
	@echo "               classifies audit statuses, and validates 100% accuracy against Ground Truth."
	@echo "  Sub-targets: make stack/transform | make stack/transform/summary | make stack/transform/ranking TOP_N=$(TOP_N) LIMIT=$(LIMIT)"

stack/export:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/export FORMAT=$(FORMAT) SAMPLE_SIZE=$(SAMPLE_SIZE)

stack/export/excel:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/export/excel SAMPLE_SIZE=$(SAMPLE_SIZE)

stack/export/html:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/export/html

stack/export/help:
	@echo "📊 [stack/export] — Showcase Deliverable Exporter (excel & html)"
	@echo "  Descripción: Exports (excel & html) institutional deliverables: the 5-tab interactive Excel audit workbook"
	@echo "               (Fintech_Reconciliation_Audit_Model.xlsx) and static HTML Root Cause Analysis report."
	@echo "  Parámetros:  FORMAT=$(FORMAT) (all|excel|html), SAMPLE_SIZE=$(SAMPLE_SIZE)"
	@echo "  Sub-targets: make stack/export | make stack/export/excel | make stack/export/html"

stack/serve:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/serve PORT=$(PORT)

stack/serve/api:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/serve/api API_PORT=$(API_PORT)

stack/serve/api/help:
	@echo "🌐 [stack/serve/api] — FastAPI Control Plane & Webhook Ingestion API Server"
	@echo "  Descripción: Serves the FastAPI REST API Control Plane and real-time webhook endpoints on port $(API_PORT)."
	@echo "  Uso:         make stack/serve/api API_PORT=$(API_PORT)"

stack/serve/help:
	@echo "🔍 [stack/serve] — Interactive Root Cause Analysis Application Server (rca)"
	@echo "  Descripción: Serves (rca) the reactive Marimo Root Cause Analysis dashboard for interactive forensic"
	@echo "               investigation of FX Slippage, Fee Drift, Settlement Lag, and Orphan transactions."
	@echo "  Parámetros:  PORT=$(PORT) (http://localhost:$(PORT))"
	@echo "  Uso:         make stack/serve PORT=2718"

# ------------------------------------------------------------------------------
# DOCKER COMPOSE & CONTAINER MANAGEMENT
# ------------------------------------------------------------------------------

stack/docker: stack/docker/up

stack/docker/up:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/up PROFILE=$(PROFILE)

stack/docker/dev:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/dev

stack/docker/test:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/test

stack/docker/infra:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/infra

stack/docker/build:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/build PROFILE=$(PROFILE)

stack/docker/down:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/down

stack/docker/logs:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/logs PROFILE=$(PROFILE)

stack/docker/ps:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/docker/ps

stack/docker/help:
	@echo "🐳 [stack/docker] — Containerized Stack Management (Docker Compose Profiles)"
	@echo "  Descripción: Manages multi-container stack with SDLC persona profiles (dev, test, infra, full)."
	@echo "  Sub-targets: make stack/docker/up     [full]   Starts all services (PROFILE=$(PROFILE): dev|test|infra|full)"
	@echo "               make stack/docker/dev    [dev]    Starts backing dependencies (db, floci) for local host programming"
	@echo "               make stack/docker/test   [test]   Starts test backing services (db, floci) for CI/pytest"
	@echo "               make stack/docker/infra  [infra]  Starts platform infra services (db, floci)"
	@echo "               make stack/docker/down   [down]   Stops and removes all containers"
	@echo "               make stack/docker/logs   [logs]   Follows logs for active profile (PROFILE=$(PROFILE))"
	@echo "               make stack/docker/ps     [ps]     Displays status of project containers"

stack/monitor:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/monitor STRICT=$(STRICT)

stack/monitor/help:
	@echo "🛡️  [stack/monitor] — FinOps SLA Guardrails & Multi-Channel Alerting (guardrails)"
	@echo "  Descripción: Evaluates FinOps SLA guardrails (guardrails: STP rate, Net Variance, Orphan Surge, Fee Drift),"
	@echo "               renders Rich terminal telemetry, and dispatches Slack/Teams/WhatsApp webhook payloads."
	@echo "  Parámetros:  STRICT=$(STRICT) (true|false — exit code 2 on WARNING when true)"
	@echo "  Uso:         make stack/monitor STRICT=false"

# ------------------------------------------------------------------------------
# 2. QUALITY GATE & PIRÁMIDE DE TESTING (stack/test & stack/check)
# ------------------------------------------------------------------------------

stack/test:
	$(UV) run pytest -v

stack/test/unit:
	$(UV) run pytest -m unit -v

stack/test/integration:
	$(UV) run pytest -m integration -v

stack/test/acceptance:
	$(UV) run pytest -m bdd -v

stack/test/e2e:
	$(UV) run pytest -m e2e -v

stack/test/help:
	@echo "🧪 [stack/test] — 4-Tier Automated Testing Pyramid"
	@echo "  Descripción: Runs specific tiers of the automated quality pyramid:"
	@echo "               Unit (unit), Integration (integration), Acceptance/BDD (acceptance), or Subprocess CLI (e2e)."
	@echo "  Sub-targets: make stack/test | make stack/test/unit | make stack/test/integration | make stack/test/acceptance | make stack/test/e2e"

stack/check:
	@if [ "$(SCOPE)" = "all" ]; then \
		$(MAKE) --no-print-directory stack/check/lint && \
		$(MAKE) --no-print-directory stack/check/format && \
		$(MAKE) --no-print-directory stack/check/test; \
	elif [ "$(SCOPE)" = "lint" ]; then \
		$(MAKE) --no-print-directory stack/check/lint; \
	elif [ "$(SCOPE)" = "format" ]; then \
		$(MAKE) --no-print-directory stack/check/format; \
	elif [ "$(SCOPE)" = "test" ]; then \
		$(MAKE) --no-print-directory stack/check/test; \
	elif [ "$(SCOPE)" = "unit" ]; then \
		$(MAKE) --no-print-directory stack/check/unit; \
	elif [ "$(SCOPE)" = "integration" ]; then \
		$(MAKE) --no-print-directory stack/check/integration; \
	elif [ "$(SCOPE)" = "bdd" ] || [ "$(SCOPE)" = "acceptance" ]; then \
		$(MAKE) --no-print-directory stack/check/bdd; \
	elif [ "$(SCOPE)" = "e2e" ]; then \
		$(MAKE) --no-print-directory stack/check/e2e; \
	else \
		echo "❌ SCOPE desconocido: $(SCOPE)"; exit 1; \
	fi

stack/check/lint:
	$(UV) run ruff check .

stack/check/format:
	$(UV) run ruff format --check .

stack/check/test:
	$(UV) run pytest -v

stack/check/unit:
	$(UV) run pytest -m unit -v

stack/check/integration:
	$(UV) run pytest -m integration -v

stack/check/bdd:
	$(UV) run pytest -m bdd -v

stack/check/acceptance: stack/check/bdd

stack/check/e2e:
	$(UV) run pytest -m e2e -v

stack/check/help:
	@echo "✅ [stack/check] — Static Analysis & Automated Test Pyramid (test, lint, format)"
	@echo "  Descripción: Runs Ruff linter (lint), Ruff formatter verification (format), and the full pytest"
	@echo "               automated test pyramid (test: unit, integration, Gherkin bdd/acceptance, and e2e)."
	@echo "  Parámetros:  SCOPE=$(SCOPE) (all|lint|format|test|unit|integration|bdd|acceptance|e2e)"
	@echo "  Sub-targets: make stack/check | make stack/check/lint | make stack/check/format | make stack/check/test | make stack/check/unit | make stack/check/integration | make stack/check/acceptance | make stack/check/e2e"

# ------------------------------------------------------------------------------
# 3. ORQUESTACIÓN INTEGRAL END-TO-END (stack/all)
# ------------------------------------------------------------------------------

stack/all: stack/clean stack/ingest stack/transform stack/transform/summary stack/export stack/monitor stack/check
	@echo "🏆 [stack/all] Ejecución integral de punta a punta completada exitosamente."

stack/all/help:
	@echo "🏆 [stack/all] — Full End-to-End Lifecycle Orchestration (golden-path)"
	@echo "  Descripción: Executes all canonical lifecycle stages sequentially (golden-path):"
	@echo "               clean -> ingest (generate) -> transform (reconcile) -> export (excel/html) -> monitor (guardrails) -> check (lint/format/test)."
	@echo "  Uso:         make stack/all"
