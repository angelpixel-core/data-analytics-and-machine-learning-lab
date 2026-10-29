"""Puerto para el generador determinista de datasets sintéticos."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol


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
