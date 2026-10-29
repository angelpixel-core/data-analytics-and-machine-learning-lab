"""Caso de Uso: Generación de Datasets Sintéticos Deterministas."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from reconciliation.reconciliation_engine.application.ports.generators import (
    SyntheticGeneratorPort,
)


@dataclass(frozen=True, slots=True)
class GenerateSyntheticDataCommand:
    """Comando para generar extractos sintéticos de Core Ledger, PayPal, Wise y Ground Truth."""

    output_dir: Path = Path("projects/proj-01-reconciliation/data/raw")
    seed: int = 42
    n_transactions: int = 1500
    clean_previous: bool = True


class GenerateSyntheticDataHandler:
    """Handler de aplicación que coordina el puerto generador sintético."""

    def __init__(self, generator_port: SyntheticGeneratorPort) -> None:
        self._generator = generator_port

    def handle(self, command: GenerateSyntheticDataCommand) -> dict[str, str]:
        """Ejecuta la generación idempotente y retorna el mapa de artefactos creados."""
        return self._generator.export_datasets(
            output_dir=command.output_dir,
            seed=command.seed,
            n_transactions=command.n_transactions,
            clean_previous=command.clean_previous,
        )
