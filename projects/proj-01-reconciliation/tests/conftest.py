"""Configuración y fixtures compartidas de pytest para el Proyecto 01."""

from pathlib import Path

import pytest

from shared.generators.reconciliation_generator import export_reconciliation_datasets


@pytest.fixture(scope="session", autouse=True)
def ensure_raw_datasets():
    """Asegura que los datasets sintéticos crudos existan antes de ejecutar las pruebas."""
    raw_dir = Path("projects/proj-01-reconciliation/data/raw")
    parquet_target = raw_dir / "core_ledger.parquet"
    csv_target = raw_dir / "core_ledger.csv"

    if not parquet_target.exists() or not csv_target.exists():
        export_reconciliation_datasets(
            output_dir=str(raw_dir),
            seed=42,
            n_transactions=1500,
        )
