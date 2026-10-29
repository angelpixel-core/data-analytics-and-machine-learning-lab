"""Consulta: Resumen Ejecutivo de Conciliación por Estado de Auditoría."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reconciliation.reconciliation_engine.application.ports.engines import (
    ReconciliationEnginePort,
)


@dataclass(frozen=True, slots=True)
class GetReconciliationSummaryQuery:
    """Consulta para obtener el desglose agregado de movimientos conciliados."""

    parquet_path: Path = Path(
        "projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet"
    )


class GetReconciliationSummaryHandler:
    """Handler de consulta que delega en el motor analítico OLAP."""

    def __init__(self, engine_port: ReconciliationEnginePort) -> None:
        self._engine = engine_port

    def handle(self, query: GetReconciliationSummaryQuery) -> list[dict[str, Any]]:
        """Retorna la lista de métricas agrupadas por `audit_status`."""
        return self._engine.query_status_breakdown(query.parquet_path)
