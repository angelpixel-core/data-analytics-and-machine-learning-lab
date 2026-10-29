"""Puerto para la exportación del modelo interactivo de auditoría en Excel."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol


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
