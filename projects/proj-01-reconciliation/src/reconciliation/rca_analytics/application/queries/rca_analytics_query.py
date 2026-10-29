"""Consulta: Filtrado Analítico Reactivo para Root Cause Analysis (RCA)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reconciliation.reconciliation_engine.application.ports.engines import (
    ReconciliationEnginePort,
)


@dataclass(frozen=True, slots=True)
class GetRCAAnalyticsQuery:
    """Consulta parametrizada para el Dashboard RCA y exploraciones CLI What-If."""

    parquet_path: Path = Path(
        "projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet"
    )
    provider: str = "ALL"
    statuses: list[str] | None = None
    currency: str = "ALL"
    min_abs_variance_usd: float = 0.0


class GetRCAAnalyticsHandler:
    """Handler de consulta que ejecuta el filtrado RCA sobre el motor analítico."""

    def __init__(self, engine_port: ReconciliationEnginePort) -> None:
        self._engine = engine_port

    def handle(self, query: GetRCAAnalyticsQuery) -> Any:
        """Retorna el DataFrame filtrado según los predicados de auditoría."""
        return self._engine.query_filtered_rca(
            parquet_path=query.parquet_path,
            provider=query.provider,
            statuses=query.statuses,
            currency=query.currency,
            min_abs_variance_usd=query.min_abs_variance_usd,
        )
