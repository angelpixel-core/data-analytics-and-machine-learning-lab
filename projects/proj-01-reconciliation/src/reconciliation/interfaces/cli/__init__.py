"""Adaptador primario de Línea de Comandos (CLI) e Inyección de Dependencias."""

from reconciliation.interfaces.cli.app import app, main
from reconciliation.interfaces.cli.container import (
    ReconciliationContainer,
    build_container,
    run_finops_guardrails,
    run_reconciliation,
)

__all__ = [
    "ReconciliationContainer",
    "app",
    "build_container",
    "main",
    "run_finops_guardrails",
    "run_reconciliation",
]
