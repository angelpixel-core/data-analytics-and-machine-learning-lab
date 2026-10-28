# ==============================================================================
# Proyecto 01: Conciliación Financiera — Makefile Encapsulado de Proyecto
# ==============================================================================
# Este Makefile implementa el contrato agnóstico `stack/*` para proj-01,
# delegando cada etapa del ciclo de vida en los entrypoints de `bin/`.
# ==============================================================================

REPO_ROOT    ?= $(abspath ../..)
PROJ_DIR     ?= $(REPO_ROOT)/projects/proj-01-reconciliation
UV           ?= uv
SEED         ?= 42
TXS          ?= 1500
SAMPLE_SIZE  ?= 100
TOP_N        ?= 2
LIMIT        ?= 8
PORT         ?= 2718
FORMAT       ?= all
STRICT       ?= false

STRICT_FLAG  := $(if $(filter true 1 yes,$(STRICT)),--fail-on-warning,)

.PHONY: help \
	stack/clean stack/clean/raw stack/clean/processed stack/clean/deliverables stack/clean/help \
	stack/ingest stack/ingest/help \
	stack/transform stack/transform/summary stack/transform/ranking stack/transform/help \
	stack/export stack/export/excel stack/export/html stack/export/help \
	stack/serve stack/serve/help \
	stack/monitor stack/monitor/help \
	stack/all stack/all/help

help:
	@echo "Proyecto 01 (reconciliation) — Targets Encapsulados:"
	@echo "  stack/clean              [clean]       Cleans raw, processed, and showcase deliverable artifacts"
	@echo "  stack/ingest             [generate]    Generates (generate) and ingests deterministic synthetic datasets (SEED=$(SEED), TXS=$(TXS))"
	@echo "  stack/transform          [reconcile]   Reconciles (reconcile) movements in DuckDB OLAP + validates Ground Truth"
	@echo "  stack/transform/summary  [summary]     Displays executive reconciliation summary table by status"
	@echo "  stack/transform/ranking  [ranking]     Displays Window Functions top variances by currency (TOP_N=$(TOP_N), LIMIT=$(LIMIT))"
	@echo "  stack/export             [excel|html]  Exports (excel & html) showcase deliverables (FORMAT=$(FORMAT): all|excel|html)"
	@echo "  stack/export/excel       [excel]       Exports Fintech_Reconciliation_Audit_Model.xlsx"
	@echo "  stack/export/html        [html]        Exports static rca_dashboard.html"
	@echo "  stack/serve              [rca]         Serves interactive Root Cause Analysis (rca) Marimo app on http://localhost:$(PORT)"
	@echo "  stack/monitor            [guardrails]  Evaluates FinOps SLA guardrails + multi-channel webhooks (STRICT=$(STRICT))"
	@echo "  stack/all                [golden-path] Runs project pipeline (clean -> ingest -> transform -> export -> monitor)"

stack/clean: stack/clean/raw stack/clean/processed stack/clean/deliverables
	@echo "🧹 [proj-01] Limpieza integral de artefactos completada."

stack/clean/raw:
	rm -f "$(PROJ_DIR)/data/raw/"*.csv "$(PROJ_DIR)/data/raw/"*.parquet

stack/clean/processed:
	rm -f "$(PROJ_DIR)/data/processed/"*.parquet "$(PROJ_DIR)/data/processed/"*.json

stack/clean/deliverables:
	rm -f "$(PROJ_DIR)/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx" \
	      "$(PROJ_DIR)/deliverables/showcase/rca_dashboard.html"

stack/clean/help:
	@echo "🧹 [proj-01 stack/clean] Cleans (clean) raw, processed, and showcase artifacts."

stack/ingest:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/ingest" \
		--output-dir "$(PROJ_DIR)/data/raw" \
		--seed $(SEED) \
		--transactions $(TXS) \
		--clean

stack/ingest/help:
	@echo "📥 [proj-01 stack/ingest] Generates (generate) synthetic PayPal, Wise, Ledger & Ground Truth datasets."

stack/transform:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/transform" \
		--base-dir "$(PROJ_DIR)" \
		--validate \
		--clean

stack/transform/summary:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/reconcile-cli" summary \
		--base-dir "$(PROJ_DIR)"

stack/transform/ranking:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/reconcile-cli" ranking \
		--base-dir "$(PROJ_DIR)" \
		--top-n $(TOP_N) \
		--limit $(LIMIT)

stack/transform/help:
	@echo "⚙️  [proj-01 stack/transform] Reconciles (reconcile) movements via DuckDB SQL engine and validates Ground Truth (sub: /summary, /ranking)."

stack/export:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/export" \
		--base-dir "$(PROJ_DIR)" \
		--format $(FORMAT) \
		--sample-size $(SAMPLE_SIZE)

stack/export/excel:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/export" \
		--base-dir "$(PROJ_DIR)" \
		--format excel \
		--sample-size $(SAMPLE_SIZE)

stack/export/html:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/export" \
		--base-dir "$(PROJ_DIR)" \
		--format html

stack/export/help:
	@echo "📊 [proj-01 stack/export] Exports (excel .xlsx audit workbook & html report) showcase deliverables."

stack/serve:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/serve" \
		--base-dir "$(PROJ_DIR)" \
		--port $(PORT)

stack/serve/help:
	@echo "🔍 [proj-01 stack/serve] Serves interactive Root Cause Analysis (rca) Marimo dashboard on port $(PORT)."

stack/monitor:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/monitor" \
		--base-dir "$(PROJ_DIR)" $(STRICT_FLAG)

stack/monitor/help:
	@echo "🛡️  [proj-01 stack/monitor] Evaluates FinOps SLA guardrails (guardrails) and dispatches webhooks."

stack/all: stack/clean stack/ingest stack/transform stack/transform/summary stack/export stack/monitor
	@echo "🏆 [proj-01 stack/all] Pipeline completo del proyecto ejecutado exitosamente."

stack/all/help:
	@echo "🏆 [proj-01 stack/all] Runs complete project lifecycle (golden-path): clean -> ingest -> transform -> export -> monitor."
