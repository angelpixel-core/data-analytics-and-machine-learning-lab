"""Adaptador de almacenamiento columnar en Parquet y CSV con Polars.

# INFO: [SHARED-CANDIDATE] La lectura y escritura idempotente de datasets Parquet/CSV
# es un patrón común para todos los proyectos del laboratorio.
# TODO(shared-extraction): Promover `ParquetStorageAdapter` a `shared/infrastructure/persistence/`.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl


class ParquetStorageAdapter:
    """Implementa `LedgerRepositoryPort`, `StatementProviderPort` y `ReconciliationStoragePort`."""

    def load_ledger(self, raw_data_dir: Path) -> pl.DataFrame:
        """Carga el dataset de Core Ledger desde Parquet o CSV."""
        parquet_path = raw_data_dir / "core_ledger.parquet"
        if parquet_path.exists():
            return pl.read_parquet(parquet_path)
        return pl.read_csv(raw_data_dir / "core_ledger.csv")

    def load_provider_statement(self, raw_data_dir: Path, provider: str) -> pl.DataFrame:
        """Carga el extracto de PayPal o Wise desde Parquet o CSV."""
        prefix = provider.lower()
        parquet_path = raw_data_dir / f"{prefix}_statement.parquet"
        if parquet_path.exists():
            return pl.read_parquet(parquet_path)
        return pl.read_csv(raw_data_dir / f"{prefix}_statement.csv")

    def save_reconciled_dataset(
        self,
        dataframe: pl.DataFrame,
        output_path: Path,
        clean_previous: bool = True,
    ) -> Path:
        """Persiste el DataFrame conciliado en Parquet limpiando artefactos previos."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if clean_previous:
            for old_file in output_path.parent.glob("*.parquet"):
                old_file.unlink()
        dataframe.write_parquet(output_path)
        return output_path

    def load_reconciled_dataset(self, parquet_path: Path) -> pl.DataFrame:
        """Lee un archivo Parquet conciliado hacia un DataFrame de Polars."""
        return pl.read_parquet(parquet_path)
