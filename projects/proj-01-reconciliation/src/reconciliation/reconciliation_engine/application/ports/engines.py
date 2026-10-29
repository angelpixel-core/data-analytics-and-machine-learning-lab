"""Puerto para el motor analítico OLAP de conciliación y consultas financieras."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol


class ReconciliationEnginePort(Protocol):
    """Puerto para el motor analítico OLAP de cruce y consultas de conciliación."""

    def execute_sql_file(self, sql_path: Path) -> Any:
        """Ejecuta el pipeline SQL de conciliación y retorna el dataset procesado."""
        ...

    def evaluate_guardrails_dataframe(
        self,
        dataframe: Any,
        thresholds: Any = None,
    ) -> Any:
        """Evalúa los 4 SLA Gates sobre un DataFrame conciliado."""
        ...

    def query_status_breakdown(self, parquet_path: Path) -> list[dict[str, Any]]:
        """Obtiene el resumen agrupado por estado de conciliación."""
        ...

    def query_top_variances_by_currency(
        self,
        parquet_path: Path,
        top_n: int = 2,
        limit: int = 8,
    ) -> list[dict[str, Any]]:
        """Obtiene el ranking de mayores desvíos por divisa (Window Functions DENSE_RANK)."""
        ...

    def query_filtered_rca(
        self,
        parquet_path: Path,
        provider: str = "ALL",
        statuses: list[str] | None = None,
        currency: str = "ALL",
        min_abs_variance_usd: float = 0.0,
    ) -> Any:
        """Filtra movimientos conciliados para análisis de causa raíz (RCA)."""
        ...
