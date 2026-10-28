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
PORT         ?= 2718
FORMAT       ?= all
SCOPE        ?= all
STRICT       ?= false

.DEFAULT_GOAL := help

.PHONY: help \
	stack/setup \
	stack/clean stack/clean/raw stack/clean/processed stack/clean/deliverables \
	stack/ingest \
	stack/transform stack/transform/summary \
	stack/export stack/export/excel stack/export/html \
	stack/serve \
	stack/monitor \
	stack/check stack/check/lint stack/check/format stack/check/test stack/check/unit stack/check/integration stack/check/bdd \
	stack/golden-path \
	stack/sync stack/generate stack/reconcile stack/excel stack/rca stack/guardrails stack/test

help:
	@echo "=============================================================================="
	@echo "🛠️  Data Analytics & ML Lab — Contrato DX Agnóstico (PROJECT=$(PROJECT))"
	@echo "=============================================================================="
	@echo ""
	@echo "📦  TARGETS CANÓNICOS AGNÓSTICOS (Ciclo de Vida de Datos):"
	@echo "  make stack/setup                 Sincroniza dependencias (uv sync) y activa .githooks"
	@echo "  make stack/clean                 Limpia artefactos generados (sub: /raw, /processed, /deliverables)"
	@echo "  make stack/ingest                Ingesta / genera datos crudos (SEED=$(SEED), TXS=$(TXS))"
	@echo "  make stack/transform             Ejecuta motor analítico de dominio (sub: /summary)"
	@echo "  make stack/export                Exporta entregables showcase (FORMAT=all|excel|html, sub: /excel, /html)"
	@echo "  make stack/serve                 Inicia aplicación interactiva en http://localhost:$(PORT)"
	@echo "  make stack/monitor               Ejecuta guardrails FinOps / SLAs (STRICT=$(STRICT))"
	@echo "  make stack/check                 Quality Gate integral (SCOPE=all|lint|format|test|unit|integration|bdd)"
	@echo "  make stack/golden-path           Ejecuta de punta a punta los 14 pasos (clean->ingest->transform->export->monitor->check)"
	@echo ""
	@echo "⚠️  ALIASES DE RETROCOMPATIBILIDAD [BACKWARD-COMPATIBILITY-ALIAS / DEPRECATION-CANDIDATE]:"
	@echo "  make stack/sync                  -> [ALIAS] Redirige a 'make stack/setup'"
	@echo "  make stack/generate              -> [ALIAS] Redirige a 'make stack/ingest'"
	@echo "  make stack/reconcile             -> [ALIAS] Redirige a 'make stack/transform'"
	@echo "  make stack/excel                 -> [ALIAS] Redirige a 'make stack/export/excel'"
	@echo "  make stack/rca                   -> [ALIAS] Redirige a 'make stack/serve'"
	@echo "  make stack/guardrails            -> [ALIAS] Redirige a 'make stack/monitor'"
	@echo "  make stack/test                  -> [ALIAS] Redirige a 'make stack/check/test'"
	@echo "=============================================================================="

# ------------------------------------------------------------------------------
# 1. TARGETS CANÓNICOS AGNÓSTICOS DEL CICLO DE VIDA
# ------------------------------------------------------------------------------

stack/setup:
	$(UV) sync --all-groups
	git config core.hooksPath .githooks
	@echo "✅ [stack/setup] Entorno uv sincronizado y .githooks activados."

stack/clean:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean

stack/clean/raw:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean/raw

stack/clean/processed:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean/processed

stack/clean/deliverables:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/clean/deliverables

stack/ingest:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/ingest SEED=$(SEED) TXS=$(TXS)

stack/transform:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/transform

stack/transform/summary:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/transform/summary

stack/export:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/export FORMAT=$(FORMAT) SAMPLE_SIZE=$(SAMPLE_SIZE)

stack/export/excel:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/export/excel SAMPLE_SIZE=$(SAMPLE_SIZE)

stack/export/html:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/export/html

stack/serve:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/serve PORT=$(PORT)

stack/monitor:
	@$(MAKE) --no-print-directory -C "$(PROJ_PATH)" stack/monitor STRICT=$(STRICT)

# ------------------------------------------------------------------------------
# 2. QUALITY GATE & PIRÁMIDE DE TESTING (stack/check)
# ------------------------------------------------------------------------------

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
	elif [ "$(SCOPE)" = "bdd" ]; then \
		$(MAKE) --no-print-directory stack/check/bdd; \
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

# ------------------------------------------------------------------------------
# 3. GOLDEN PATH END-TO-END (14 Pasos Reproducibles)
# ------------------------------------------------------------------------------

stack/golden-path: stack/clean stack/ingest stack/transform stack/transform/summary stack/export stack/monitor stack/check
	@echo "🏆 [stack/golden-path] Ejecución integral de punta a punta completada exitosamente."

# ==============================================================================
# 4. ALIASES DE RETROCOMPATIBILIDAD (BACKWARD-COMPATIBILITY-ALIAS)
# ==============================================================================
# WARNING: [BACKWARD-COMPATIBILITY-ALIAS / DEPRECATION-CANDIDATE]
# Todos los targets de esta sección existen únicamente por compatibilidad hacia
# atrás y están discriminados explícitamente para su eventual remoción futura.
# ==============================================================================

# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]: Usar `make stack/setup`
stack/sync:
	@echo "⚠️  [BACKWARD-COMPATIBILITY-ALIAS] 'stack/sync' es un alias candidato a depreciación -> redirigiendo a 'stack/setup'"
	@$(MAKE) --no-print-directory stack/setup

# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]: Usar `make stack/ingest`
stack/generate:
	@echo "⚠️  [BACKWARD-COMPATIBILITY-ALIAS] 'stack/generate' es un alias candidato a depreciación -> redirigiendo a 'stack/ingest'"
	@$(MAKE) --no-print-directory stack/ingest SEED=$(SEED) TXS=$(TXS)

# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]: Usar `make stack/transform`
stack/reconcile:
	@echo "⚠️  [BACKWARD-COMPATIBILITY-ALIAS] 'stack/reconcile' es un alias candidato a depreciación -> redirigiendo a 'stack/transform'"
	@$(MAKE) --no-print-directory stack/transform

# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]: Usar `make stack/export/excel`
stack/excel:
	@echo "⚠️  [BACKWARD-COMPATIBILITY-ALIAS] 'stack/excel' es un alias candidato a depreciación -> redirigiendo a 'stack/export/excel'"
	@$(MAKE) --no-print-directory stack/export/excel SAMPLE_SIZE=$(SAMPLE_SIZE)

# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]: Usar `make stack/serve`
stack/rca:
	@echo "⚠️  [BACKWARD-COMPATIBILITY-ALIAS] 'stack/rca' es un alias candidato a depreciación -> redirigiendo a 'stack/serve'"
	@$(MAKE) --no-print-directory stack/serve PORT=$(PORT)

# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]: Usar `make stack/monitor`
stack/guardrails:
	@echo "⚠️  [BACKWARD-COMPATIBILITY-ALIAS] 'stack/guardrails' es un alias candidato a depreciación -> redirigiendo a 'stack/monitor'"
	@$(MAKE) --no-print-directory stack/monitor STRICT=$(STRICT)

# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]: Usar `make stack/check/test`
stack/test:
	@echo "⚠️  [BACKWARD-COMPATIBILITY-ALIAS] 'stack/test' es un alias candidato a depreciación -> redirigiendo a 'stack/check/test'"
	@$(MAKE) --no-print-directory stack/check/test

