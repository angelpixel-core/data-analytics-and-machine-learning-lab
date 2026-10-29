"""Puertos de acceso a datos para Core Ledger, extractos de pasarelas y almacenamiento Parquet."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol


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
