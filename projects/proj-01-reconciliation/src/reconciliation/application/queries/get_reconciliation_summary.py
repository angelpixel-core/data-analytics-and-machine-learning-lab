"""Consultas: Resumen Ejecutivo por Estado y Ranking de Varianzas por Divisa."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reconciliation.application.ports.engines import ReconciliationEnginePort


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
