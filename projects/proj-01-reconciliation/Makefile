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
PORT         ?= 2718
FORMAT       ?= all
STRICT       ?= false

STRICT_FLAG  := $(if $(filter true 1 yes,$(STRICT)),--fail-on-warning,)

.PHONY: help \
	stack/clean stack/clean/raw stack/clean/processed stack/clean/deliverables \
	stack/ingest \
	stack/transform stack/transform/summary \
	stack/export stack/export/excel stack/export/html \
	stack/serve \
	stack/monitor

help:
	@echo "Proyecto 01 (reconciliation) — Targets Encapsulados:"
	@echo "  stack/clean                  Limpia artefactos raw, processed y deliverables"
	@echo "  stack/ingest                 Genera datasets sintéticos deterministas (SEED=$(SEED), TXS=$(TXS))"
	@echo "  stack/transform              Ejecuta motor analítico SQL DuckDB + validación Ground Truth"
	@echo "  stack/transform/summary      Muestra tabla ejecutiva de conciliación por estado"
	@echo "  stack/export                 Exporta entregables showcase (FORMAT=$(FORMAT): all|excel|html)"
	@echo "  stack/export/excel           Exporta únicamente Fintech_Reconciliation_Audit_Model.xlsx"
	@echo "  stack/export/html            Exporta únicamente rca_dashboard.html"
	@echo "  stack/serve                  Inicia servidor interactivo Marimo RCA en http://localhost:$(PORT)"
	@echo "  stack/monitor                Ejecuta evaluación FinOps SLA Guardrails + Webhooks"

stack/clean: stack/clean/raw stack/clean/processed stack/clean/deliverables
	@echo "🧹 [proj-01] Limpieza integral de artefactos completada."

stack/clean/raw:
	rm -f "$(PROJ_DIR)/data/raw/"*.csv "$(PROJ_DIR)/data/raw/"*.parquet

stack/clean/processed:
	rm -f "$(PROJ_DIR)/data/processed/"*.parquet "$(PROJ_DIR)/data/processed/"*.json

stack/clean/deliverables:
	rm -f "$(PROJ_DIR)/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx" \
	      "$(PROJ_DIR)/deliverables/showcase/rca_dashboard.html"

stack/ingest:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/ingest" \
		--output-dir "$(PROJ_DIR)/data/raw" \
		--seed $(SEED) \
		--transactions $(TXS) \
		--clean

stack/transform:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/transform" \
		--base-dir "$(PROJ_DIR)" \
		--validate \
		--clean

stack/transform/summary:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/reconcile-cli" summary \
		--base-dir "$(PROJ_DIR)"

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

stack/serve:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/serve" \
		--base-dir "$(PROJ_DIR)" \
		--port $(PORT)

stack/monitor:
	cd "$(REPO_ROOT)" && $(UV) run python "$(PROJ_DIR)/bin/monitor" \
		--base-dir "$(PROJ_DIR)" $(STRICT_FLAG)

