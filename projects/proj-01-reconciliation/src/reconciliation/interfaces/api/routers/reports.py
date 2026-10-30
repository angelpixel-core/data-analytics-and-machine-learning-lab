"""Router de FastAPI para descarga de entregables y artefactos de auditoría."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

from reconciliation.interfaces.api.dependencies import get_project_root

router = APIRouter(prefix="/reports", tags=["Audit & RCA Reports"])


@router.get(
    "/excel",
    summary="Descargar modelo de auditoría financiera institucional en Excel (.xlsx)",
    response_description="Archivo binario OpenPyXL con fórmulas vivas y formato condicional",
)
def download_excel_audit(
    project_root: Path = Depends(get_project_root),
) -> FileResponse:
    """Descarga el libro de cálculo con fórmulas vivas =COUNTA, =B5-C5, =SUM e =IF."""
    excel_path = project_root / "docs" / "showcase" / "Fintech_Reconciliation_Audit_Model.xlsx"
    if not excel_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Fintech_Reconciliation_Audit_Model.xlsx no encontrado en docs/showcase/.",
        )

    return FileResponse(
        path=excel_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="Fintech_Reconciliation_Audit_Model.xlsx",
    )


@router.get(
    "/rca-html",
    summary="Ver o descargar el reporte estático interactivo del Dashboard RCA",
    response_class=HTMLResponse,
)
def view_rca_html(
    project_root: Path = Depends(get_project_root),
) -> HTMLResponse:
    """Retorna la aplicación estática de diagnóstico de causa raíz de Marimo."""
    html_path = project_root / "docs" / "showcase" / "rca_dashboard.html"
    if not html_path.exists():
        raise HTTPException(
            status_code=404,
            detail="rca_dashboard.html no encontrado en docs/showcase/.",
        )

    with open(html_path, encoding="utf-8") as f:
        content = f.read()

    return HTMLResponse(content=content)
