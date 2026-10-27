"""Configuración y fixtures compartidas de pytest para el Proyecto 01."""

from pathlib import Path

import pytest

from shared.generators.reconciliation_generator import export_reconciliation_datasets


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

    # Categorización por capas de la pirámide
    layers = {
        "Unit Tests (Generators & Pure Functions)": {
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
        "BDD Living Specifications (Gherkin Scenarios)": {
            "marker": "@pytest.mark.bdd",
            "total": 0,
            "passed": 0,
            "failed": 0,
            "duration": 0.0,
        },
    }

    bdd_scenarios = []

    for rep in all_reports:
        # Extraer información de capa
        nodeid = rep.nodeid
        duration = getattr(rep, "duration", 0.0)
        is_passed = rep.outcome == "passed"
        is_failed = rep.outcome == "failed"

        if "bdd" in getattr(rep, "keywords", {}) or "test_bdd" in nodeid:
            cat = "BDD Living Specifications (Gherkin Scenarios)"
            if is_passed and "[" in nodeid:
                scenario_param = nodeid.split("[")[-1].rstrip("]")
                # Extraer prefijo de referencia (ej. TX-MATCH-01, TX-SLIP-01)
                tokens = scenario_param.split("-")
                if len(tokens) >= 3 and tokens[0] == "TX":
                    bdd_scenarios.append(f"{tokens[0]}-{tokens[1]}-{tokens[2]}")
                else:
                    bdd_scenarios.append(scenario_param.split("-")[0])
        elif "integration" in getattr(rep, "keywords", {}):
            cat = "Integration Tests (DuckDB, Parquet & OpenPyXL)"
        else:
            cat = "Unit Tests (Generators & Pure Functions)"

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
            "Test Pyramid & BDD Executive Health[/bold cyan]"
        ),
        box=ROUNDED,
        header_style="bold white on #1F4E79",
        show_lines=True,
    )
    table.add_column("Capa / Nivel de Testing", style="bold white", width=42)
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
        "[bold]TOTAL SUITE ACROSS LAYERS[/bold]",
        "[dim]--[/dim]",
        f"[bold]{total_tests}[/bold]",
        f"[bold green]{total_passed}[/bold green]",
        f"[bold red]{total_failed}[/bold red]",
        f"[bold yellow]{total_time:.3f}s[/bold yellow]",
        overall_health,
    )

    console.print("")
    console.print(table)

    if bdd_scenarios:
        unique_scenarios = sorted(list(set(bdd_scenarios)))
        scenarios_str = ", ".join(unique_scenarios)
        features_info = (
            f"[bold green]✔[/bold green] [cyan]anomaly_detection_rules.feature[/cyan]: "
            f"{len(unique_scenarios)} business scenario variations verified ({scenarios_str})"
        )
        console.print(
            Panel(
                features_info,
                title="[bold]Living Documentation (BDD Gherkin Status)[/bold]",
                border_style="green",
                box=ROUNDED,
            )
        )
    console.print("")
