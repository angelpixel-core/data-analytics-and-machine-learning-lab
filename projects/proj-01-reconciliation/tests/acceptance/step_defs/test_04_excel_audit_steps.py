"""BDD Step Definitions for Feature 4: Interactive Excel Financial Audit Reporting."""

from __future__ import annotations

from pathlib import Path

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenarios, then, when
from reconciliation.audit_reporting import OpenPyXLAuditExporterAdapter

scenarios("../features/04_excel_audit_reporting.feature")


@pytest.mark.bdd
@given(parsers.parse("a representative batch of {sample_size:d} raw financial transactions"))
def given_sample_size(bdd_context: dict, sample_size: int) -> None:
    bdd_context["sample_size"] = sample_size


@pytest.mark.bdd
@when("the Excel audit exporter compiles the workbook")
def when_compile_excel(bdd_context: dict) -> None:
    proj_root = Path(__file__).resolve().parents[3]
    raw_dir = proj_root / "data" / "raw"
    out_file = bdd_context["tmp_path"] / "bdd_test_audit_model.xlsx"
    OpenPyXLAuditExporterAdapter().build_workbook(
        raw_data_dir=raw_dir,
        output_file=out_file,
        sample_size=bdd_context["sample_size"],
    )
    bdd_context["wb"] = load_workbook(out_file, data_only=False)


@pytest.mark.bdd
@then(parsers.parse('the generated workbook must contain the worksheets "{sheet1}" and "{sheet2}"'))
def then_worksheets_exist(bdd_context: dict, sheet1: str, sheet2: str) -> None:
    wb = bdd_context["wb"]
    assert sheet1 in wb.sheetnames
    assert sheet2 in wb.sheetnames


@pytest.mark.bdd
@then(
    'the "Executive Summary" worksheet must compute dynamic metrics using formulas '
    '"=COUNTA", "=B5-C5", and "=SUM"'
)
def then_summary_formulas(bdd_context: dict) -> None:
    ws = bdd_context["wb"]["Executive Summary"]
    assert str(ws["B5"].value).startswith("=COUNTA('Ledger Reconciliation'!")
    assert ws["D5"].value == "=B5-C5"
    assert "=SUM(" in str(ws["C15"].value)


@pytest.mark.bdd
@then(
    'the "Ledger Reconciliation" worksheet must evaluate row-level status via nested "=IF(" logic'
)
def then_detail_if_formulas(bdd_context: dict) -> None:
    ws = bdd_context["wb"]["Ledger Reconciliation"]
    assert str(ws["J4"].value).startswith("=IF(")
    assert str(ws["K4"].value).startswith("=IF(")
    assert str(ws["L4"].value).startswith("=IF(")
    assert str(ws["M4"].value).startswith("=IF(")


@pytest.mark.bdd
@then("both worksheets must contain conditional formatting rules for visual discrepancy inspection")
def then_conditional_formatting(bdd_context: dict) -> None:
    wb = bdd_context["wb"]
    assert len(wb["Executive Summary"].conditional_formatting) > 0
    assert len(wb["Ledger Reconciliation"].conditional_formatting) >= 6
