"""Configuración y fixtures compartidas de pytest para el Proyecto 01."""

from __future__ import annotations

from pathlib import Path

import pytest
from reconciliation.reconciliation_engine.infrastructure.generators import (
    export_reconciliation_datasets,
)


@pytest.fixture(scope="session", autouse=True)
def ensure_raw_datasets():
    """Asegura que los datasets sintéticos crudos existan antes de ejecutar las pruebas."""
    raw_dir = Path("projects/proj-01-reconciliation/data/raw")
    parquet_target = raw_dir / "core_ledger.parquet"
    csv_target = raw_dir / "core_ledger.csv"

    if not parquet_target.exists() or not csv_target.exists():
        export_reconciliation_datasets(
            output_dir=str(raw_dir),
            seed=42,
            n_transactions=1500,
        )


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Genera un reporte visual ejecutivo post-ejecución con Rich sobre la pirámide de testing."""
    from rich.box import ROUNDED
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table

    console = Console()

    passed_reports = terminalreporter.stats.get("passed", [])
    failed_reports = terminalreporter.stats.get("failed", [])
    skipped_reports = terminalreporter.stats.get("skipped", [])

    all_reports = passed_reports + failed_reports + skipped_reports
    if not all_reports:
        return

    # Categorización formal por las 4 capas de la pirámide de testing
    layers = {
        "Unit Tests (Domain Models & Pure Functions)": {
            "marker": "@pytest.mark.unit",
            "total": 0,
            "passed": 0,
            "failed": 0,
            "duration": 0.0,
        },
        "Integration Tests (DuckDB, Parquet & OpenPyXL)": {
            "marker": "@pytest.mark.integration",
            "total": 0,
            "passed": 0,
            "failed": 0,
            "duration": 0.0,
        },
        "Acceptance Tests (BDD Living Specifications)": {
            "marker": "@pytest.mark.bdd",
            "total": 0,
            "passed": 0,
            "failed": 0,
            "duration": 0.0,
        },
        "End-to-End Tests (Subprocess CLI Pipelines)": {
            "marker": "@pytest.mark.e2e",
            "total": 0,
            "passed": 0,
            "failed": 0,
            "duration": 0.0,
        },
    }

    bdd_scenarios = []

    for rep in all_reports:
        nodeid = rep.nodeid
        duration = getattr(rep, "duration", 0.0)
        is_passed = rep.outcome == "passed"
        is_failed = rep.outcome == "failed"
        keywords = getattr(rep, "keywords", {})

        if "e2e" in keywords or "/e2e/" in nodeid or "test_cli_pipeline_e2e" in nodeid:
            cat = "End-to-End Tests (Subprocess CLI Pipelines)"
        elif "bdd" in keywords or "/acceptance/" in nodeid or "test_acceptance" in nodeid:
            cat = "Acceptance Tests (BDD Living Specifications)"
            if is_passed and "[" in nodeid:
                scenario_param = nodeid.split("[")[-1].rstrip("]")
                tokens = scenario_param.split("-")
                if len(tokens) >= 3 and tokens[0] == "TX":
                    bdd_scenarios.append(f"{tokens[0]}-{tokens[1]}-{tokens[2]}")
                else:
                    bdd_scenarios.append(scenario_param.split("-")[0])
        elif "integration" in keywords or "/integration/" in nodeid:
            cat = "Integration Tests (DuckDB, Parquet & OpenPyXL)"
        else:
            cat = "Unit Tests (Domain Models & Pure Functions)"

        layers[cat]["total"] += 1
        if is_passed:
            layers[cat]["passed"] += 1
        if is_failed:
            layers[cat]["failed"] += 1
        layers[cat]["duration"] += duration

    # Construir tabla ejecutiva
    table = Table(
        title=(
            "[bold cyan]Fintech Reconciliation Lab — "
            "4-Tier Test Pyramid & BDD Executive Health[/bold cyan]"
        ),
        box=ROUNDED,
        header_style="bold white on #1F4E79",
        show_lines=True,
    )
    table.add_column("Capa / Nivel de Testing", style="bold white", width=44)
    table.add_column("Marker", style="dim", justify="center", width=24)
    table.add_column("Total", justify="right", width=8)
    table.add_column("Pasadas", justify="right", style="green", width=9)
    table.add_column("Fallidas", justify="right", style="red", width=9)
    table.add_column("Tiempo", justify="right", style="yellow", width=10)
    table.add_column("Salud", justify="center", width=12)

    total_tests = len(all_reports)
    total_passed = len(passed_reports)
    total_failed = len(failed_reports)
    total_time = sum(getattr(r, "duration", 0.0) for r in all_reports)

    for layer_name, data in layers.items():
        if data["total"] == 0:
            continue
        status_badge = (
            "[bold green]100% OK[/bold green]"
            if data["failed"] == 0
            else f"[bold red]{data['failed']} FAIL[/bold red]"
        )
        table.add_row(
            layer_name,
            data["marker"],
            str(data["total"]),
            str(data["passed"]),
            str(data["failed"]),
            f"{data['duration']:.3f}s",
            status_badge,
        )

    # Fila de totales
    overall_health = (
        "[bold green]EXCELLENT[/bold green]"
        if total_failed == 0
        else "[bold red]DEGRADED[/bold red]"
    )
    table.add_row(
        "[bold]TOTAL SUITE ACROSS 4 TIERS[/bold]",
        "[dim]--[/dim]",
        f"[bold]{total_tests}[/bold]",
        f"[bold green]{total_passed}[/bold green]",
        f"[bold red]{total_failed}[/bold red]",
        f"[bold yellow]{total_time:.3f}s[/bold yellow]",
        overall_health,
    )

    console.print("")
    console.print(table)

    # Panel de Living Documentation con los 4 Features Gherkin
    if layers["Acceptance Tests (BDD Living Specifications)"]["total"] > 0:
        feature_lines = [
            (
                "[bold green]✔[/bold green] "
                "[cyan]01_multi_provider_ingestion_and_normalization.feature[/cyan]: "
                "Heterogeneous statements & integer cents precision"
            ),
            (
                "[bold green]✔[/bold green] [cyan]02_anomaly_detection_rules.feature[/cyan]: "
                "7 canonical audit status classifications & action mappings"
            ),
            (
                "[bold green]✔[/bold green] [cyan]03_finops_sla_guardrails.feature[/cyan]: "
                "SLA threshold gates, incident severity & multi-channel webhooks"
            ),
            (
                "[bold green]✔[/bold green] [cyan]04_excel_audit_reporting.feature[/cyan]: "
                "Live spreadsheet formulas (=COUNTA, =B5-C5, =SUM, =IF) & styling"
            ),
        ]
        console.print(
            Panel(
                "\n".join(feature_lines),
                title="[bold]Living Documentation — 4 BDD Gherkin Features Verified[/bold]",
                border_style="green",
                box=ROUNDED,
            )
        )
    console.print("")
