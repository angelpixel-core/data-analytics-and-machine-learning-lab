"""Consulta: Ranking de Mayores Varianzas por Divisa con Window Functions (DENSE_RANK)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reconciliation.reconciliation_engine.application.ports.engines import (
    ReconciliationEnginePort,
)


@dataclass(frozen=True, slots=True)
class GetTopVariancesByCurrencyQuery:
    """Consulta de Window Functions (DENSE_RANK y varianza acumulada por divisa)."""

    parquet_path: Path = Path(
        "projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet"
    )
    top_n: int = 2
    limit: int = 8


class GetTopVariancesByCurrencyHandler:
    """Handler de consulta para el ranking de mayores desvíos por moneda."""

    def __init__(self, engine_port: ReconciliationEnginePort) -> None:
        self._engine = engine_port

    def handle(self, query: GetTopVariancesByCurrencyQuery) -> list[dict[str, Any]]:
        """Retorna el top de desvíos por divisa calculado con Window Functions."""
        return self._engine.query_top_variances_by_currency(
            parquet_path=query.parquet_path,
            top_n=query.top_n,
            limit=query.limit,
        )
