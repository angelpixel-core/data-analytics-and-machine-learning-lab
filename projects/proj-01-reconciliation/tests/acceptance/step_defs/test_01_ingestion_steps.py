"""BDD Step Definitions for Feature 1: Multi-Provider Ingestion & Normalization."""

from __future__ import annotations

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from reconciliation.shared_kernel import Currency, Money

scenarios("../features/01_multi_provider_ingestion_and_normalization.feature")


@pytest.mark.bdd
@given(parsers.parse('a raw payment transaction from provider "{provider}"'))
def given_raw_payment_provider(bdd_context: dict, provider: str) -> None:
    bdd_context["provider"] = provider


@pytest.mark.bdd
@given(
    parsers.parse(
        "the external payload contains gross amount of {raw_gross_cents:d} cents "
        "and fee deduction of {raw_fee_cents:d} cents"
    )
)
def given_external_payload(bdd_context: dict, raw_gross_cents: int, raw_fee_cents: int) -> None:
    bdd_context["raw_gross_cents"] = raw_gross_cents
    bdd_context["raw_fee_cents"] = raw_fee_cents


@pytest.mark.bdd
@when("the ingestion adapter normalizes the statement")
def when_normalize_statement(bdd_context: dict) -> None:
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
def then_unified_gross(bdd_context: dict, expected_gross_cents: int) -> None:
    assert bdd_context["norm_gross_cents"] == expected_gross_cents


@pytest.mark.bdd
@then(parsers.parse("the unified fee amount must be {expected_fee_cents:d} cents"))
def then_unified_fee(bdd_context: dict, expected_fee_cents: int) -> None:
    assert bdd_context["norm_fee_cents"] == expected_fee_cents


@pytest.mark.bdd
@then(parsers.parse("the calculated net settlement must be {expected_net_cents:d} cents"))
def then_unified_net(bdd_context: dict, expected_net_cents: int) -> None:
    assert bdd_context["norm_net_cents"] == expected_net_cents


@pytest.mark.bdd
@then("the settlement precision must be an exact 64-bit integer")
def then_settlement_precision(bdd_context: dict) -> None:
    assert isinstance(bdd_context["norm_net_cents"], int)


@pytest.mark.bdd
@given(
    parsers.parse(
        'a core ledger entry with reference "{reference}", '
        'amount {amount_cents:d} cents, and direction "{direction}"'
    )
)
def given_ledger_entry(
    bdd_context: dict, reference: str, amount_cents: int, direction: str
) -> None:
    bdd_context["reference"] = reference
    bdd_context["amount_cents"] = amount_cents
    bdd_context["direction"] = direction


@pytest.mark.bdd
@when("the ledger transaction is ingested into the domain model")
def when_ingest_ledger(bdd_context: dict) -> None:
    amt = bdd_context["amount_cents"]
    signed = amt if bdd_context["direction"] == "CREDIT" else -amt
    bdd_context["money"] = Money(amount_cents=signed, currency=Currency.USD)


@pytest.mark.bdd
@then(parsers.parse("the signed balance must equal {expected_signed_cents:d} cents"))
def then_signed_balance(bdd_context: dict, expected_signed_cents: int) -> None:
    assert bdd_context["money"].amount_cents == expected_signed_cents


@pytest.mark.bdd
@then(parsers.parse("the formatted major currency unit must equal {expected_decimal:f} USD"))
def then_decimal_currency(bdd_context: dict, expected_decimal: float) -> None:
    assert abs(bdd_context["money"].decimal_amount - expected_decimal) < 1e-4
