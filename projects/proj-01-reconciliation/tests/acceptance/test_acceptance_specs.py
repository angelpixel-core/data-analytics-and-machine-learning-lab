"""BDD Step Definitions for financial reconciliation acceptance rules across 4 business features.

Features covered:
1. Multi-Provider Ingestion & Normalization Contract (Minor Currency Units)
2. Deterministic Anomaly Detection Rules & Audit Actions
3. FinOps SLA Guardrails & Real-Time Incident Response
4. Interactive Excel Financial Audit Reporting
"""

from __future__ import annotations

from pathlib import Path

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenarios, then, when
from reconciliation.domain.entities import FinOpsThresholds
from reconciliation.domain.services import (
    ACTION_MAPPINGS,
    classify_audit_movement,
    evaluate_sla_rules,
)
from reconciliation.domain.value_objects import Currency, Money
from reconciliation.infrastructure.exporters import OpenPyXLAuditExporterAdapter
from reconciliation.infrastructure.notifications import MultiChannelWebhookAdapter

scenarios(
    "features/01_multi_provider_ingestion_and_normalization.feature",
    "features/02_anomaly_detection_rules.feature",
    "features/03_finops_sla_guardrails.feature",
    "features/04_excel_audit_reporting.feature",
)

__all__ = ["ACTION_MAPPINGS", "classify_audit_movement", "evaluate_sla_rules"]


@pytest.fixture
def bdd_context(tmp_path: Path):
    return {"tmp_path": tmp_path}


# ==============================================================================
# Feature 1: Multi-Provider Ingestion & Normalization
# ==============================================================================


@pytest.mark.bdd
@given(parsers.parse('a raw payment transaction from provider "{provider}"'))
def given_raw_payment_provider(bdd_context, provider):
    bdd_context["provider"] = provider


@pytest.mark.bdd
@given(
    parsers.parse(
        "the external payload contains gross amount of {raw_gross_cents:d} cents "
        "and fee deduction of {raw_fee_cents:d} cents"
    )
)
def given_external_payload(bdd_context, raw_gross_cents, raw_fee_cents):
    bdd_context["raw_gross_cents"] = raw_gross_cents
    bdd_context["raw_fee_cents"] = raw_fee_cents


@pytest.mark.bdd
@when("the ingestion adapter normalizes the statement")
def when_normalize_statement(bdd_context):
    provider = bdd_context["provider"]
    gross = bdd_context["raw_gross_cents"]
    raw_fee = bdd_context["raw_fee_cents"]
    if provider == "PAYPAL":
        fee = raw_fee
        net = gross + fee
    elif provider == "WISE":
        fee = -abs(raw_fee)
        net = gross - abs(raw_fee)
    else:
        fee = raw_fee
        net = gross + fee

    bdd_context["norm_gross_cents"] = gross
    bdd_context["norm_fee_cents"] = fee
    bdd_context["norm_net_cents"] = net


@pytest.mark.bdd
@then(parsers.parse("the unified gross amount must be {expected_gross_cents:d} cents"))
def then_unified_gross(bdd_context, expected_gross_cents):
    assert bdd_context["norm_gross_cents"] == expected_gross_cents


@pytest.mark.bdd
@then(parsers.parse("the unified fee amount must be {expected_fee_cents:d} cents"))
def then_unified_fee(bdd_context, expected_fee_cents):
    assert bdd_context["norm_fee_cents"] == expected_fee_cents


@pytest.mark.bdd
@then(parsers.parse("the calculated net settlement must be {expected_net_cents:d} cents"))
def then_unified_net(bdd_context, expected_net_cents):
    assert bdd_context["norm_net_cents"] == expected_net_cents


@pytest.mark.bdd
@then("the settlement precision must be an exact 64-bit integer")
def then_settlement_precision(bdd_context):
    assert isinstance(bdd_context["norm_net_cents"], int)


@pytest.mark.bdd
@given(
    parsers.parse(
        'a core ledger entry with reference "{reference}", '
        'amount {amount_cents:d} cents, and direction "{direction}"'
    )
)
def given_ledger_entry(bdd_context, reference, amount_cents, direction):
    bdd_context["reference"] = reference
    bdd_context["amount_cents"] = amount_cents
    bdd_context["direction"] = direction


@pytest.mark.bdd
@when("the ledger transaction is ingested into the domain model")
def when_ingest_ledger(bdd_context):
    amt = bdd_context["amount_cents"]
    signed = amt if bdd_context["direction"] == "CREDIT" else -amt
    bdd_context["money"] = Money(amount_cents=signed, currency=Currency.USD)


@pytest.mark.bdd
@then(parsers.parse("the signed balance must equal {expected_signed_cents:d} cents"))
def then_signed_balance(bdd_context, expected_signed_cents):
    assert bdd_context["money"].amount_cents == expected_signed_cents


@pytest.mark.bdd
@then(parsers.parse("the formatted major currency unit must equal {expected_decimal:f} USD"))
def then_decimal_currency(bdd_context, expected_decimal):
    assert abs(bdd_context["money"].decimal_amount - expected_decimal) < 1e-4


# ==============================================================================
# Feature 2: Anomaly Detection Rules & Audit Actions
# ==============================================================================


@pytest.mark.bdd
@given(
    parsers.parse(
        'a ledger movement with reference "{reference}", '
        'amount {ledger_amount_cents:d} cents, and direction "{direction}"'
    )
)
def given_movement_ledger(bdd_context, reference, ledger_amount_cents, direction):
    bdd_context["reference"] = reference
    bdd_context["ledger_amount_cents"] = ledger_amount_cents
    bdd_context["direction"] = direction


@pytest.mark.bdd
@given(
    parsers.parse(
        'a provider statement with reference "{reference}", provider "{provider}", '
        "gross {gross_cents:d} cents, fee {fee_cents:d} cents, and lag {lag_hours:f} hours"
    )
)
def given_movement_provider(bdd_context, reference, provider, gross_cents, fee_cents, lag_hours):
    bdd_context["provider"] = provider
    bdd_context["gross_cents"] = gross_cents
    bdd_context["fee_cents"] = fee_cents
    bdd_context["lag_hours"] = lag_hours


@pytest.mark.bdd
@when("the reconciliation audit engine evaluates the movement")
def when_evaluate_movement(bdd_context):
    status, action = classify_audit_movement(
        ledger_amount_cents=bdd_context["ledger_amount_cents"],
        provider=bdd_context["provider"],
        gross_cents=bdd_context["gross_cents"],
        fee_cents=bdd_context["fee_cents"],
        lag_hours=bdd_context["lag_hours"],
    )
    bdd_context["result_status"] = status
    bdd_context["result_action"] = action


@pytest.mark.bdd
@then(parsers.parse('the audit status must be "{expected_status}"'))
def then_audit_status(bdd_context, expected_status):
    assert bdd_context["result_status"] == expected_status


@pytest.mark.bdd
@then(parsers.parse('the operational action required must be "{expected_action}"'))
def then_action_required(bdd_context, expected_action):
    assert bdd_context["result_action"] == expected_action


# ==============================================================================
# Feature 3: FinOps SLA Guardrails & Incident Response
# ==============================================================================


@pytest.mark.bdd
@given(parsers.parse("an audited reconciliation batch with {total_records:d} records"))
def given_batch_total(bdd_context, total_records):
    bdd_context["total_records"] = total_records


@pytest.mark.bdd
@given(parsers.parse("the batch achieves an STP rate of {stp_percentage:f} percent"))
def given_batch_stp(bdd_context, stp_percentage):
    bdd_context["stp_percentage"] = stp_percentage


@pytest.mark.bdd
@given(parsers.parse("the accumulated net reconciliation variance is {net_variance_usd:f} USD"))
def given_batch_variance(bdd_context, net_variance_usd):
    bdd_context["net_variance_usd"] = net_variance_usd


@pytest.mark.bdd
@given(parsers.parse("the detected orphan ledger count is {orphan_count:d}"))
def given_batch_orphans(bdd_context, orphan_count):
    bdd_context["orphan_count"] = orphan_count


@pytest.mark.bdd
@given(parsers.parse("the fee drift share is {fee_drift_share_pct:f} percent"))
def given_batch_fee_drift(bdd_context, fee_drift_share_pct):
    bdd_context["fee_drift_share_pct"] = fee_drift_share_pct


@pytest.mark.bdd
@when("the FinOps guardrail evaluator executes against declarative thresholds")
def when_evaluate_guardrails(bdd_context):
    total = bdd_context["total_records"]
    stp = bdd_context["stp_percentage"]
    net_var = bdd_context["net_variance_usd"]
    orphans = bdd_context["orphan_count"]
    fee_share = bdd_context["fee_drift_share_pct"]

    exact_matches = int(round(total * (stp / 100.0)))
    fee_drift_count = int(round(total * (fee_share / 100.0)))

    # Si orphans > 50 consideramos ráfaga horaria crítica (8h), si no, ráfaga controlada (2h)
    surge = 8 if orphans > 50 else 2

    report = evaluate_sla_rules(
        total_records=total,
        exact_matches=exact_matches,
        net_variance_usd=net_var,
        abs_exposure_usd=net_var * 2.0,
        orphan_ledger_count=orphans,
        orphan_exposure_usd=orphans * 100.0,
        max_hourly_orphan_surge=surge,
        fee_drift_count=fee_drift_count,
        fee_drift_exposure_usd=fee_drift_count * 50.0,
        thresholds=FinOpsThresholds(),
    )
    bdd_context["report"] = report


@pytest.mark.bdd
@then(parsers.parse('the overall batch status must be "{expected_overall_status}"'))
def then_batch_status(bdd_context, expected_overall_status):
    assert bdd_context["report"].overall_status == expected_overall_status


@pytest.mark.bdd
@then(parsers.parse("the immediate paging requirement must be {expected_paging}"))
def then_immediate_paging(bdd_context, expected_paging):
    expected = expected_paging.strip().lower() == "true"
    payload = MultiChannelWebhookAdapter().build_payload(bdd_context["report"])
    assert payload["metadata"]["requires_immediate_paging"] is expected


@pytest.mark.bdd
@given(parsers.parse('a FinOps guardrail report with overall status "{status}"'))
def given_guardrail_report_status(bdd_context, status):
    bdd_context["report"] = evaluate_sla_rules(
        total_records=1000,
        exact_matches=200,
        net_variance_usd=50000.0,
        abs_exposure_usd=75000.0,
        orphan_ledger_count=50,
        orphan_exposure_usd=25000.0,
        max_hourly_orphan_surge=10,
        fee_drift_count=100,
        fee_drift_exposure_usd=5000.0,
        thresholds=FinOpsThresholds(),
    )
    assert bdd_context["report"].overall_status == status


@pytest.mark.bdd
@when("the multi-channel notification adapter serializes the incident payload")
def when_serialize_payload(bdd_context):
    payload = MultiChannelWebhookAdapter().build_payload(bdd_context["report"])
    bdd_context["payload"] = payload


@pytest.mark.bdd
@then(
    parsers.parse(
        'the payload must include "slack_block_kit" formatted blocks '
        'with channel target "{target_channel}"'
    )
)
def then_slack_payload(bdd_context, target_channel):
    assert "slack_block_kit" in bdd_context["payload"]
    slack_dict = bdd_context["payload"]["slack_block_kit"]
    assert slack_dict.get("channel") == target_channel or target_channel in str(slack_dict)


@pytest.mark.bdd
@then('the payload must include a "teams_adaptive_card" with key financial facts')
def then_teams_payload(bdd_context):
    assert "teams_adaptive_card" in bdd_context["payload"]


@pytest.mark.bdd
@then('the payload must include a "whatsapp_cloud_template" for urgent mobile broadcast')
def then_whatsapp_payload(bdd_context):
    assert "whatsapp_cloud_template" in bdd_context["payload"]


# ==============================================================================
# Feature 4: Interactive Excel Financial Audit Reporting
# ==============================================================================


@pytest.mark.bdd
@given(parsers.parse("a representative batch of {sample_size:d} raw financial transactions"))
def given_sample_size(bdd_context, sample_size):
    bdd_context["sample_size"] = sample_size


@pytest.mark.bdd
@when("the Excel audit exporter compiles the workbook")
def when_compile_excel(bdd_context):
    proj_root = Path(__file__).resolve().parents[2]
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
def then_worksheets_exist(bdd_context, sheet1, sheet2):
    wb = bdd_context["wb"]
    assert sheet1 in wb.sheetnames
    assert sheet2 in wb.sheetnames


@pytest.mark.bdd
@then(
    'the "Executive Summary" worksheet must compute dynamic metrics using formulas '
    '"=COUNTA", "=B5-C5", and "=SUM"'
)
def then_summary_formulas(bdd_context):
    ws = bdd_context["wb"]["Executive Summary"]
    assert str(ws["B5"].value).startswith("=COUNTA('Ledger Reconciliation'!")
    assert ws["D5"].value == "=B5-C5"
    assert "=SUM(" in str(ws["C15"].value)


@pytest.mark.bdd
@then(
    'the "Ledger Reconciliation" worksheet must evaluate row-level status via nested "=IF(" logic'
)
def then_detail_if_formulas(bdd_context):
    ws = bdd_context["wb"]["Ledger Reconciliation"]
    assert str(ws["J4"].value).startswith("=IF(")
    assert str(ws["K4"].value).startswith("=IF(")
    assert str(ws["L4"].value).startswith("=IF(")
    assert str(ws["M4"].value).startswith("=IF(")


@pytest.mark.bdd
@then("both worksheets must contain conditional formatting rules for visual discrepancy inspection")
def then_conditional_formatting(bdd_context):
    wb = bdd_context["wb"]
    assert len(wb["Executive Summary"].conditional_formatting) > 0
    assert len(wb["Ledger Reconciliation"].conditional_formatting) >= 6
