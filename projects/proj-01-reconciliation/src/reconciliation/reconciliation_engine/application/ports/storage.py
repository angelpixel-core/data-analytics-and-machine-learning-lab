"""Puertos de acceso a datos para Core Ledger, extractos de pasarelas y almacenamiento Parquet."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol


@dataclass(slots=True, frozen=True)
class AuditRunRecord:
    """Registro inmutable de auditoría para una corrida del motor de conciliación."""

    run_id: str
    evaluated_at: datetime
    total_records: int
    stp_rate: float
    net_variance_usd: float
    status: str
    status_counts: dict[str, int]
    checksum_sha256: str
    storage_engine: str = "UNKNOWN"  # "POSTGRESQL" | "PARQUET_FALLBACK" | "UNKNOWN"


class LedgerRepositoryPort(Protocol):
    """Puerto para lectura del libro mayor contable interno (Core Ledger)."""

    def load_ledger(self, raw_data_dir: Path) -> Any:
        """Carga el dataset de Core Ledger desde el directorio de datos crudos."""
        ...


class StatementProviderPort(Protocol):
    """Puerto para lectura de extractos de pasarelas externas (PayPal, Wise)."""

    def load_provider_statement(self, raw_data_dir: Path, provider: str) -> Any:
        """Carga el extracto de liquidaciones de un proveedor específico."""
        ...


class ReconciliationStoragePort(Protocol):
    """Puerto para persistencia y lectura de datasets conciliados en formato columnar."""

    def save_reconciled_dataset(
        self,
        dataframe: Any,
        output_path: Path,
        clean_previous: bool = True,
    ) -> Path:
        """Persiste el dataset conciliado limpiando opcionalmente artefactos previos."""
        ...

    def load_reconciled_dataset(self, parquet_path: Path) -> Any:
        """Carga el dataset conciliado desde almacenamiento Parquet."""
        ...


class AuditRunRepositoryPort(Protocol):
    """Puerto para registro y consulta histórica inmutable de corridas de auditoría."""

    def record_run(self, record: AuditRunRecord) -> AuditRunRecord:
        """Registra una corrida en base de datos relacional o fallback local."""
        ...

    def get_latest_runs(self, limit: int = 10) -> list[AuditRunRecord]:
        """Obtiene las últimas corridas registradas en orden cronológico inverso."""
        ...
