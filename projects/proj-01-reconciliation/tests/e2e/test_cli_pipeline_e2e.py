"""End-to-End (E2E) Black-Box Tests for Project 01 CLI Binaries and Pipeline Flow."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def project_paths() -> dict[str, Path]:
    proj_root = Path(__file__).resolve().parents[2]
    return {
        "proj_root": proj_root,
        "bin_dir": proj_root / "bin",
        "processed_dir": proj_root / "data" / "processed",
        "showcase_dir": proj_root / "docs" / "showcase",
    }


@pytest.mark.e2e
def test_cli_master_help_and_subcommands(project_paths: dict[str, Path]) -> None:
    """Valida la invocación de ayuda del CLI maestro y la disponibilidad de todos los comandos."""
    cli_bin = project_paths["bin_dir"] / "reconcile-cli"

    res = subprocess.run(
        [sys.executable, str(cli_bin), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert res.returncode == 0
    stdout = res.stdout
    assert "CLI Hexagonal del Proyecto 01" in stdout
    assert "ingest" in stdout
    assert "reconcile" in stdout
    assert "summary" in stdout
    assert "ranking" in stdout
    assert "guardrails" in stdout
    assert "export-excel" in stdout
    assert "export-html" in stdout


@pytest.mark.e2e
def test_cli_summary_and_ranking_queries(project_paths: dict[str, Path]) -> None:
    """Valida la ejecución de consultas OLAP en terminal con formateo de tablas Rich."""
    cli_bin = project_paths["bin_dir"] / "reconcile-cli"

    # Test summary query
    res_summary = subprocess.run(
        [sys.executable, str(cli_bin), "summary"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_summary.returncode == 0
    assert "Resumen Ejecutivo de Conciliación por Estado" in res_summary.stdout
    assert "EXACT_MATCH" in res_summary.stdout

    # Test ranking query
    res_ranking = subprocess.run(
        [sys.executable, str(cli_bin), "ranking", "--top-n", "2", "--limit", "4"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_ranking.returncode == 0
    assert "Top 2 Mayores Desvíos por Divisa" in res_ranking.stdout
    assert "#1" in res_ranking.stdout


@pytest.mark.e2e
def test_e2e_reconciliation_pipeline_flow(project_paths: dict[str, Path]) -> None:
    """Valida la ejecución del pipeline analítico DuckDB vía bin/transform de punta a punta."""
    transform_bin = project_paths["bin_dir"] / "transform"

    res = subprocess.run(
        [sys.executable, str(transform_bin), "--clean", "--validate"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert res.returncode == 0
    assert "Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)" in res.stdout

    parquet_file = project_paths["processed_dir"] / "reconciled_movements.parquet"
    assert parquet_file.is_file()
    assert parquet_file.stat().st_size > 10_000


@pytest.mark.e2e
def test_e2e_finops_monitor_and_fail_on_warning_gate(
    project_paths: dict[str, Path],
) -> None:
    """Valida el monitoreo FinOps y la activación del gate de release ante advertencias."""
    monitor_bin = project_paths["bin_dir"] / "monitor"

    # Corrida estándar sin fail-on-warning (debe retornar 0 con status WARNING)
    res_standard = subprocess.run(
        [sys.executable, str(monitor_bin)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_standard.returncode == 0
    assert "FINOPS SLA WARNING" in res_standard.stdout

    payload_file = project_paths["processed_dir"] / "latest_alert_payload.json"
    assert payload_file.is_file()

    # Corrida estricta con fail-on-warning (debe retornar 1 bloqueando el gate)
    res_strict = subprocess.run(
        [sys.executable, str(monitor_bin), "--fail-on-warning"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_strict.returncode == 1


@pytest.mark.e2e
def test_e2e_export_excel_and_deliverables(project_paths: dict[str, Path]) -> None:
    """Valida la exportación reproducible de entregables de auditoría mediante bin/export."""
    export_bin = project_paths["bin_dir"] / "export"

    res = subprocess.run(
        [sys.executable, str(export_bin), "--format", "excel", "--sample-size", "25"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert res.returncode == 0
    excel_file = project_paths["showcase_dir"] / "Fintech_Reconciliation_Audit_Model.xlsx"
    assert excel_file.is_file()
    assert excel_file.stat().st_size > 5_000
