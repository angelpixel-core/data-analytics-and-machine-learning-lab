"""Pruebas de integración para el generador del modelo de auditoría en Excel."""

import importlib.util
from pathlib import Path

import pytest
from openpyxl import load_workbook


def _load_audit_module():
    src_path = (Path(__file__).parent.parent / "src" / "generate_excel_audit.py").resolve()
    spec = importlib.util.spec_from_file_location("generate_excel_audit", src_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"No se pudo cargar el módulo desde {src_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.integration
def test_build_audit_workbook(tmp_path: Path):
    mod = _load_audit_module()
    raw_dir = Path("projects/proj-01-reconciliation/data/raw")
    out_file = tmp_path / "test_audit_model.xlsx"

    result_path = mod.build_audit_workbook(
        raw_data_dir=raw_dir,
        output_file=out_file,
        sample_size=20,
    )

    assert result_path.exists()

    wb = load_workbook(result_path, data_only=False)
    assert "Executive Summary" in wb.sheetnames
    assert "Ledger Reconciliation" in wb.sheetnames

    ws_summary = wb["Executive Summary"]
    assert "Fintech Multi-Source Reconciliation & Audit Model" in str(ws_summary["A1"].value)
    assert ws_summary["B4"].value == "Total Core Ledger Records"
    assert ws_summary["B5"].value is not None
    assert str(ws_summary["B5"].value).startswith("=COUNTA('Ledger Reconciliation'!")
    assert ws_summary["D4"].value == "Discrepancy / Orphan Count"
    assert ws_summary["D5"].value == "=B5-C5"
    assert ws_summary["E4"].value == "Net Ledger Cash Movement"
    assert ws_summary["C15"].value == "=SUM(C10:C14)"
    assert len(ws_summary.conditional_formatting) > 0

    ws_recon = wb["Ledger Reconciliation"]
    assert ws_recon["A3"].value == "Ledger Entry ID"
    assert ws_recon["L3"].value == "Audit Status"
    assert ws_recon["M3"].value == "Action Required"

    # Verificar que la fila 4 tiene fórmulas vivas
    assert str(ws_recon["J4"].value).startswith("=IF(")
    assert str(ws_recon["K4"].value).startswith("=IF(")
    assert str(ws_recon["L4"].value).startswith("=IF(")
    assert str(ws_recon["M4"].value).startswith("=IF(")

    # Verificar formato condicional en ambas hojas
    assert len(ws_recon.conditional_formatting) >= 6
