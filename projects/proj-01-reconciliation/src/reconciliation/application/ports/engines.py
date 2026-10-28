"""Puertos para motores analíticos, generadores sintéticos y exportadores de auditoría."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

from reconciliation.domain.entities import FinOpsThresholds, GuardrailReport


class SyntheticGeneratorPort(Protocol):
    """Puerto para el generador determinista de datasets sintéticos."""

    def export_datasets(
        self,
        output_dir: str | Path,
        seed: int = 42,
        n_transactions: int = 1500,
        clean_previous: bool = True,
    ) -> dict[str, str]:
        """Genera y persiste los datasets crudos y Ground Truth."""
        ...


class ReconciliationEnginePort(Protocol):
    """Puerto para el motor analítico OLAP de cruce y métricas financieras."""

    def execute_sql_file(self, sql_path: Path) -> Any:
        """Ejecuta el pipeline SQL de conciliación y retorna el dataset procesado."""
        ...

    def evaluate_guardrails_dataframe(
        self,
        dataframe: Any,
        thresholds: FinOpsThresholds | None = None,
    ) -> GuardrailReport:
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


class AuditWorkbookExporterPort(Protocol):
    """Puerto para la exportación del modelo interactivo de auditoría en Excel."""

    def build_workbook(
        self,
        raw_data_dir: Path,
        output_file: Path,
        sample_size: int = 100,
    ) -> Path:
        """Construye y guarda el archivo .xlsx con fórmulas dinámicas y formato condicional."""
        ...
