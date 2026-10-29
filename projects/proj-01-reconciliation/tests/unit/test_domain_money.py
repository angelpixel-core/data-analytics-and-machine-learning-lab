"""Unit tests for domain Value Objects (Money, Currency, AuditStatus)."""

import pytest
from reconciliation.domain.value_objects import AuditStatus, Currency, Money, ProviderName


@pytest.mark.unit
def test_money_creation_and_decimal_representation():
    """Valida la representación decimal exacta sin errores de coma flotante IEEE 754."""
    m = Money(amount_cents=10050, currency=Currency.USD)
    assert m.amount_cents == 10050
    assert m.decimal_amount == 100.50
    assert m.currency == Currency.USD
    assert m.abs_cents() == 10050


@pytest.mark.unit
def test_money_addition_and_subtraction():
    """Valida operaciones aritméticas inmutables en céntimos enteros."""
    m1 = Money(amount_cents=2500, currency=Currency.EUR)
    m2 = Money(amount_cents=1250, currency=Currency.EUR)

    res_add = m1.add(m2)
    assert res_add.amount_cents == 3750
    assert res_add.decimal_amount == 37.50
    assert res_add.currency == Currency.EUR

    res_sub = m1.subtract(m2)
    assert res_sub.amount_cents == 1250
    assert res_sub.decimal_amount == 12.50


@pytest.mark.unit
def test_money_rejects_cross_currency_arithmetic():
    """Valida que no se permitan operaciones aritméticas directas entre divisas distintas."""
    m_usd = Money(amount_cents=1000, currency=Currency.USD)
    m_eur = Money(amount_cents=1000, currency=Currency.EUR)

    with pytest.raises(ValueError, match="No se pueden sumar divisas distintas"):
        m_usd.add(m_eur)

    with pytest.raises(ValueError, match="No se pueden restar divisas distintas"):
        m_usd.subtract(m_eur)


@pytest.mark.unit
def test_money_negative_amounts_and_abs():
    """Valida el manejo contable de débitos/salidas negativas y su valor absoluto."""
    debit = Money(amount_cents=-4520, currency=Currency.GBP)
    assert debit.amount_cents == -4520
    assert debit.decimal_amount == -45.20
    assert debit.abs_cents() == 4520


@pytest.mark.unit
def test_enum_value_objects():
    """Valida que los enumeradores canónicos contengan los valores de contrato esperados."""
    assert AuditStatus.EXACT_MATCH == "EXACT_MATCH"
    assert AuditStatus.SETTLEMENT_LAG == "SETTLEMENT_LAG"
    assert AuditStatus.FEE_DRIFT == "FEE_DRIFT"
    assert AuditStatus.FX_SLIPPAGE == "FX_SLIPPAGE"
    assert AuditStatus.ORPHAN_LEDGER == "ORPHAN_LEDGER"
    assert AuditStatus.ORPHAN_PROVIDER == "ORPHAN_PROVIDER"
    assert ProviderName.PAYPAL == "PAYPAL"
    assert ProviderName.WISE == "WISE"
