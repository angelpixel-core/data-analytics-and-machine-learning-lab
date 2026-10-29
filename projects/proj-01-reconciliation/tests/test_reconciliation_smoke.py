"""Smoke & Domain Value Object tests for Project 01 Clean/Hexagonal Architecture."""

from pathlib import Path

import pytest
from reconciliation.domain.value_objects import Currency, Money


@pytest.mark.unit
def test_reconciliation_hexagonal_structure():
    """Verifica que las 4 capas hexagonales, bin/ y Makefile existan físicamente."""
    proj_root = Path(__file__).parent.parent
    pkg_root = proj_root / "src" / "reconciliation"

    assert (pkg_root / "domain").is_dir()
    assert (pkg_root / "application" / "commands").is_dir()
    assert (pkg_root / "application" / "queries").is_dir()
    assert (pkg_root / "application" / "ports").is_dir()
    assert (pkg_root / "infrastructure" / "persistence").is_dir()
    assert (pkg_root / "infrastructure" / "exporters").is_dir()
    assert (pkg_root / "infrastructure" / "notifications").is_dir()
    assert (pkg_root / "interfaces" / "cli").is_dir()
    assert (proj_root / "bin" / "reconcile-cli").is_file()
    assert (proj_root / "Makefile").is_file()
    sql_file = pkg_root / "infrastructure" / "persistence" / "sql" / "reconcile_movements.sql"
    assert sql_file.is_file()
    assert (pkg_root / "interfaces" / "web" / "marimo" / "reconciliation_rca.py").is_file()
    assert (proj_root / "docs" / "showcase").is_dir()
    assert (proj_root / "docs" / "publications").is_dir()
    assert not (proj_root / "sql").exists()
    assert not (proj_root / "notebooks").exists()
    assert not (proj_root / "deliverables").exists()

    # Verificar que el dominio operé con Minor Currency Units sin errores IEEE 754
    m1 = Money(amount_cents=1050, currency=Currency.USD)
    m2 = Money(amount_cents=250, currency=Currency.USD)
    assert m1.add(m2).amount_cents == 1300
    assert m1.subtract(m2).decimal_amount == 8.0
