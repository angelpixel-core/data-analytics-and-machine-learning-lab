"""Adaptador para la generación de datasets sintéticos deterministas multi-fuente."""

from __future__ import annotations

from pathlib import Path

from shared.generators.reconciliation_generator import (
    ReconciliationDataGenerator,
    export_reconciliation_datasets,
)


class SyntheticDataGeneratorAdapter:
    """Implementa `SyntheticGeneratorPort` delegando en el motor determinista con semilla fija."""

    def export_datasets(
        self,
        output_dir: str | Path,
        seed: int = 42,
        n_transactions: int = 1500,
        clean_previous: bool = True,
    ) -> dict[str, str]:
        """Genera y persiste los archivos CSV y Parquet en `data/raw/`."""
        return export_reconciliation_datasets(
            output_dir=str(output_dir),
            seed=seed,
            n_transactions=n_transactions,
            clean_previous=clean_previous,
        )

    def create_generator(self, seed: int = 42) -> ReconciliationDataGenerator:
        """Retorna una instancia en memoria del generador determinista."""
        return ReconciliationDataGenerator(seed=seed)
