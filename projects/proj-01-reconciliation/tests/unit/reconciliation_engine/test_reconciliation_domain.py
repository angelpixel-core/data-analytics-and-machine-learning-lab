"""Smoke & Architecture verification tests for Project 01 Clean/Hexagonal Architecture."""

from pathlib import Path

import pytest


@pytest.mark.unit
def test_reconciliation_hexagonal_structure():
    """Verifica que los 4 slices verticales, shared_kernel y tests existan."""
    proj_root = Path(__file__).resolve().parents[3]
    pkg_root = proj_root / "src" / "reconciliation"

    # Shared Kernel
    assert (pkg_root / "shared_kernel" / "domain").is_dir()

    # Slice 1: reconciliation_engine
    assert (pkg_root / "reconciliation_engine" / "domain").is_dir()
    assert (pkg_root / "reconciliation_engine" / "application" / "commands").is_dir()
    assert (pkg_root / "reconciliation_engine" / "application" / "queries").is_dir()
    assert (pkg_root / "reconciliation_engine" / "application" / "ports").is_dir()
    assert (pkg_root / "reconciliation_engine" / "infrastructure" / "persistence").is_dir()

    # Slice 2: finops_monitoring
    assert (pkg_root / "finops_monitoring" / "domain").is_dir()
    assert (pkg_root / "finops_monitoring" / "application" / "commands").is_dir()
    assert (pkg_root / "finops_monitoring" / "infrastructure" / "notifications").is_dir()

    # Slice 3: audit_reporting
    assert (pkg_root / "audit_reporting" / "application" / "commands").is_dir()
    assert (pkg_root / "audit_reporting" / "infrastructure" / "exporters").is_dir()

    # Slice 4: rca_analytics
    assert (pkg_root / "rca_analytics" / "application" / "queries").is_dir()
    assert (
        pkg_root / "rca_analytics" / "interfaces" / "web" / "marimo" / "reconciliation_rca.py"
    ).is_file()

    # Interfaces Centralizadas
    assert (pkg_root / "interfaces" / "cli").is_dir()

    assert (proj_root / "bin" / "reconcile-cli").is_file()
    assert (proj_root / "Makefile").is_file()
    assert (proj_root / "TREE.txt").is_file()

    sql_file = (
        pkg_root
        / "reconciliation_engine"
        / "infrastructure"
        / "persistence"
        / "sql"
        / "reconcile_movements.sql"
    )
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
