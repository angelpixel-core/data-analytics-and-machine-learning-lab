"""BDD Step Definitions for Feature 3: FinOps SLA Guardrails & Real-Time Incident Response."""

from __future__ import annotations

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from reconciliation.finops_monitoring import (
    FinOpsThresholds,
    MultiChannelWebhookAdapter,
    evaluate_sla_rules,
)

scenarios("../features/03_finops_sla_guardrails.feature")


@pytest.mark.bdd
@given(parsers.parse("an audited reconciliation batch with {total_records:d} records"))
def given_batch_total(bdd_context: dict, total_records: int) -> None:
    bdd_context["total_records"] = total_records


@pytest.mark.bdd
@given(parsers.parse("the batch achieves an STP rate of {stp_percentage:f} percent"))
def given_batch_stp(bdd_context: dict, stp_percentage: float) -> None:
    bdd_context["stp_percentage"] = stp_percentage


@pytest.mark.bdd
@given(parsers.parse("the accumulated net reconciliation variance is {net_variance_usd:f} USD"))
def given_batch_variance(bdd_context: dict, net_variance_usd: float) -> None:
    bdd_context["net_variance_usd"] = net_variance_usd


@pytest.mark.bdd
@given(parsers.parse("the detected orphan ledger count is {orphan_count:d}"))
def given_batch_orphans(bdd_context: dict, orphan_count: int) -> None:
    bdd_context["orphan_count"] = orphan_count


@pytest.mark.bdd
@given(parsers.parse("the fee drift share is {fee_drift_share_pct:f} percent"))
def given_batch_fee_drift(bdd_context: dict, fee_drift_share_pct: float) -> None:
    bdd_context["fee_drift_share_pct"] = fee_drift_share_pct


@pytest.mark.bdd
@when("the FinOps guardrail evaluator executes against declarative thresholds")
def when_evaluate_guardrails(bdd_context: dict) -> None:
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
def then_batch_status(bdd_context: dict, expected_overall_status: str) -> None:
    assert bdd_context["report"].overall_status == expected_overall_status


@pytest.mark.bdd
@then(parsers.parse("the immediate paging requirement must be {expected_paging}"))
def then_immediate_paging(bdd_context: dict, expected_paging: str) -> None:
    expected = expected_paging.strip().lower() == "true"
    payload = MultiChannelWebhookAdapter().build_payload(bdd_context["report"])
    assert payload["metadata"]["requires_immediate_paging"] is expected


@pytest.mark.bdd
@given(parsers.parse('a FinOps guardrail report with overall status "{status}"'))
def given_guardrail_report_status(bdd_context: dict, status: str) -> None:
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
def when_serialize_payload(bdd_context: dict) -> None:
    payload = MultiChannelWebhookAdapter().build_payload(bdd_context["report"])
    bdd_context["payload"] = payload


@pytest.mark.bdd
@then(
    parsers.parse(
        'the payload must include "slack_block_kit" formatted blocks '
        'with channel target "{target_channel}"'
    )
)
def then_slack_payload(bdd_context: dict, target_channel: str) -> None:
    assert "slack_block_kit" in bdd_context["payload"]
    slack_dict = bdd_context["payload"]["slack_block_kit"]
    assert slack_dict.get("channel") == target_channel or target_channel in str(slack_dict)


@pytest.mark.bdd
@then('the payload must include a "teams_adaptive_card" with key financial facts')
def then_teams_payload(bdd_context: dict) -> None:
    assert "teams_adaptive_card" in bdd_context["payload"]


@pytest.mark.bdd
@then('the payload must include a "whatsapp_cloud_template" for urgent mobile broadcast')
def then_whatsapp_payload(bdd_context: dict) -> None:
    assert "whatsapp_cloud_template" in bdd_context["payload"]
