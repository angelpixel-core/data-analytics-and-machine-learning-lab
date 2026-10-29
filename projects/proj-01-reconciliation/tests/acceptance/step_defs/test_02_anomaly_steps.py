"""BDD Step Definitions for Feature 2: Deterministic Anomaly Detection Rules & Audit Actions."""

from __future__ import annotations

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from reconciliation.reconciliation_engine import (
    classify_audit_movement,
)

scenarios("../features/02_anomaly_detection_rules.feature")


@pytest.mark.bdd
@given(
    parsers.parse(
        'a ledger movement with reference "{reference}", '
        'amount {ledger_amount_cents:d} cents, and direction "{direction}"'
    )
)
def given_movement_ledger(
    bdd_context: dict, reference: str, ledger_amount_cents: int, direction: str
) -> None:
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
def given_movement_provider(
    bdd_context: dict,
    reference: str,
    provider: str,
    gross_cents: int,
    fee_cents: int,
    lag_hours: float,
) -> None:
    bdd_context["provider"] = provider
    bdd_context["gross_cents"] = gross_cents
    bdd_context["fee_cents"] = fee_cents
    bdd_context["lag_hours"] = lag_hours


@pytest.mark.bdd
@when("the reconciliation audit engine evaluates the movement")
def when_evaluate_movement(bdd_context: dict) -> None:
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
def then_audit_status(bdd_context: dict, expected_status: str) -> None:
    assert bdd_context["result_status"] == expected_status


@pytest.mark.bdd
@then(parsers.parse('the operational action required must be "{expected_action}"'))
def then_action_required(bdd_context: dict, expected_action: str) -> None:
    assert bdd_context["result_action"] == expected_action
