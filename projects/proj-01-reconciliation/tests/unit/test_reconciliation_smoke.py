"""Smoke & Architecture verification tests for Project 01 Clean/Hexagonal Architecture."""

from pathlib import Path

import pytest


@pytest.mark.unit
def test_reconciliation_hexagonal_structure():
    """Verifica que las 4 capas hexagonales, bin/, docs/, Makefile y tests/ existan físicamente."""
    proj_root = Path(__file__).resolve().parents[2]
    pkg_root = proj_root / "src" / "reconciliation"

    assert (pkg_root / "domain").is_dir()
    assert (pkg_root / "application" / "commands").is_dir()
    assert (pkg_root / "application" / "queries").is_dir()
    assert (pkg_root / "application" / "ports").is_dir()
    assert (pkg_root / "infrastructure" / "persistence").is_dir()
    assert (pkg_root / "infrastructure" / "exporters").is_dir()
    assert (pkg_root / "infrastructure" / "notifications").is_dir()
    assert (pkg_root / "interfaces" / "cli").is_dir()
    assert (pkg_root / "interfaces" / "web" / "marimo" / "reconciliation_rca.py").is_file()

    assert (proj_root / "bin" / "reconcile-cli").is_file()
    assert (proj_root / "Makefile").is_file()
    assert (proj_root / "TREE.txt").is_file()

    sql_file = pkg_root / "infrastructure" / "persistence" / "sql" / "reconcile_movements.sql"
    assert sql_file.is_file()

    assert (proj_root / "docs" / "showcase").is_dir()
    assert (proj_root / "docs" / "publications").is_dir()

    # Verificar que tests esté estructurado en los 4 niveles modulares
    assert (proj_root / "tests" / "unit").is_dir()
    assert (proj_root / "tests" / "integration").is_dir()
    assert (proj_root / "tests" / "acceptance").is_dir()
    assert (proj_root / "tests" / "e2e").is_dir()

    assert not (proj_root / "sql").exists()
    assert not (proj_root / "notebooks").exists()
    assert not (proj_root / "deliverables").exists()
