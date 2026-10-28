"""BDD Step Definitions for financial reconciliation anomaly detection rules.

Validates ubiquitous language and business rules for audit statuses:
- EXACT_MATCH
- ORPHAN_LEDGER
- FX_SLIPPAGE
- FEE_DRIFT
- SETTLEMENT_LAG
"""

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from reconciliation.domain.services import ACTION_MAPPINGS, classify_audit_movement

scenarios("features/anomaly_detection_rules.feature")

__all__ = ["ACTION_MAPPINGS", "classify_audit_movement"]


@pytest.fixture
def transaction_context():
    return {}


@pytest.mark.bdd
@given(
    parsers.parse(
        'a ledger movement with reference "{reference}", '
        'amount {ledger_amount_cents:d} cents, and direction "{direction}"'
    )
)
def ledger_movement(transaction_context, reference, ledger_amount_cents, direction):
    transaction_context["reference"] = reference
    transaction_context["ledger_amount_cents"] = ledger_amount_cents
    transaction_context["direction"] = direction


@pytest.mark.bdd
@given(
    parsers.parse(
        'a provider statement with reference "{reference}", provider "{provider}", '
        "gross {gross_cents:d} cents, fee {fee_cents:d} cents, and lag {lag_hours:f} hours"
    )
)
def provider_statement(transaction_context, reference, provider, gross_cents, fee_cents, lag_hours):
    transaction_context["provider"] = provider
    transaction_context["gross_cents"] = gross_cents
    transaction_context["fee_cents"] = fee_cents
    transaction_context["lag_hours"] = lag_hours


@pytest.mark.bdd
@when("the reconciliation audit engine evaluates the movement")
def evaluate_reconciliation(transaction_context):
    status, action = classify_audit_movement(
        ledger_amount_cents=transaction_context["ledger_amount_cents"],
        provider=transaction_context["provider"],
        gross_cents=transaction_context["gross_cents"],
        fee_cents=transaction_context["fee_cents"],
        lag_hours=transaction_context["lag_hours"],
    )
    transaction_context["result_status"] = status
    transaction_context["result_action"] = action


@pytest.mark.bdd
@then(parsers.parse('the audit status must be "{expected_status}"'))
def assert_audit_status(transaction_context, expected_status):
    assert transaction_context["result_status"] == expected_status


@pytest.mark.bdd
@then(parsers.parse('the operational action required must be "{expected_action}"'))
def assert_action_required(transaction_context, expected_action):
    assert transaction_context["result_action"] == expected_action
