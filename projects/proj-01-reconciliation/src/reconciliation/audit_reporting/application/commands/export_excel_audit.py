"""Caso de Uso: Exportación del Modelo Interactivo de Auditoría en Excel (.xlsx)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from reconciliation.audit_reporting.application.ports.excel_exporter import (
    AuditWorkbookExporterPort,
)


@dataclass(frozen=True, slots=True)
class ExportExcelAuditCommand:
    """Comando para construir el libro interactivo de auditoría financiera en Excel."""

    raw_data_dir: Path = Path("projects/proj-01-reconciliation/data/raw")
    output_file: Path = Path(
        "projects/proj-01-reconciliation/docs/showcase/Fintech_Reconciliation_Audit_Model.xlsx"
    )
    sample_size: int = 100


class ExportExcelAuditHandler:
    """Handler de aplicación que invoca el puerto exportador de libros de auditoría."""

    def __init__(self, exporter_port: AuditWorkbookExporterPort) -> None:
        self._exporter = exporter_port

    def handle(self, command: ExportExcelAuditCommand) -> Path:
        """Construye y persiste el archivo Excel retornando su ruta."""
        return self._exporter.build_workbook(
            raw_data_dir=command.raw_data_dir,
            output_file=command.output_file,
            sample_size=command.sample_size,
        )
