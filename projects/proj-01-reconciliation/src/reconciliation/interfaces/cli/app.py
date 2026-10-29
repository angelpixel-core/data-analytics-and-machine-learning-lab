"""Aplicación CLI unificada con `Typer` para el Proyecto 01 (Financial Reconciliation)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from reconciliation.audit_reporting import ExportExcelAuditCommand
from reconciliation.finops_monitoring import EvaluateFinOpsGuardrailsCommand
from reconciliation.interfaces.cli.container import build_container
from reconciliation.reconciliation_engine import (
    GenerateSyntheticDataCommand,
    GetReconciliationSummaryQuery,
    GetTopVariancesByCurrencyQuery,
    RunReconciliationCommand,
)

app = typer.Typer(
    name="reconcile-cli",
    help=(
        "CLI Hexagonal del Proyecto 01: Conciliación Financiera Multi-Fuente, "
        "Auditoría Excel, Dashboard RCA (Marimo) y FinOps Guardrails."
    ),
    add_completion=False,
)


@app.command("ingest")
def cmd_ingest(
    output_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation/data/raw"),
        "--output-dir",
        help="Directorio destino para los archivos crudos CSV/Parquet.",
    ),
    seed: int = typer.Option(
        42,
        "--seed",
        help="Semilla determinista del generador sintético.",
    ),
    transactions: int = typer.Option(
        1500,
        "--transactions",
        help="Cantidad de transacciones sintéticas a generar.",
    ),
    clean: bool = typer.Option(
        True,
        "--clean/--no-clean",
        help="Limpia artefactos de corridas anteriores antes de exportar.",
    ),
) -> None:
    """Genera los datasets sintéticos deterministas (Core Ledger, PayPal, Wise y Ground Truth)."""
    container = build_container()
    paths = container.generate_data_handler.handle(
        GenerateSyntheticDataCommand(
            output_dir=output_dir,
            seed=seed,
            n_transactions=transactions,
            clean_previous=clean,
        )
    )
    print("Archivos de conciliación generados exitosamente:")
    for key, val in paths.items():
        print(f"  - {key}: {val}")


@app.command("reconcile")
def cmd_reconcile(
    base_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation"),
        "--base-dir",
        help="Directorio raíz del Proyecto 01.",
    ),
    validate: bool = typer.Option(
        True,
        "--validate/--no-validate",
        help="Valida precisión contra Ground Truth.",
    ),
    clean: bool = typer.Option(
        True,
        "--clean/--no-clean",
        help="Limpia archivos Parquet previos en data/processed/.",
    ),
) -> None:
    """Ejecuta el pipeline analítico SQL en DuckDB y valida contra Ground Truth."""
    container = build_container()
    container.run_reconciliation_handler.handle(
        RunReconciliationCommand(
            base_dir=base_dir,
            validate_ground_truth=validate,
            clean_previous=clean,
        )
    )


@app.command("summary")
def cmd_summary(
    base_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation"),
        "--base-dir",
        help="Directorio raíz del Proyecto 01.",
    ),
) -> None:
    """Imprime en consola el resumen analítico por estado de conciliación desde Parquet."""
    container = build_container()
    parquet_path = base_dir / "data/processed/reconciled_movements.parquet"
    if not parquet_path.exists():
        container.run_reconciliation_handler.handle(RunReconciliationCommand(base_dir=base_dir))
    rows = container.summary_query_handler.handle(
        GetReconciliationSummaryQuery(parquet_path=parquet_path)
    )
    console = Console()
    table = Table(
        title="Resumen Ejecutivo de Conciliación por Estado (DuckDB OLAP)",
        header_style="bold cyan",
    )
    table.add_column("Audit Status", style="bold")
    table.add_column("Total Transacciones", justify="right")
    table.add_column("Varianza Neta (USD)", justify="right")
    table.add_column("Lag Promedio (h)", justify="right")

    for r in rows:
        table.add_row(
            str(r["audit_status"]),
            f"{int(r['total_transacciones']):,}",
            f"${float(r['varianza_neta_usd']):,.2f}",
            f"{float(r['lag_promedio_horas'] or 0.0):.1f}h",
        )
    console.print(table)


@app.command("ranking")
def cmd_ranking(
    base_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation"),
        "--base-dir",
        help="Directorio raíz del Proyecto 01.",
    ),
    top_n: int = typer.Option(
        2,
        "--top-n",
        help="Top N mayores desvíos por divisa según DENSE_RANK.",
    ),
    limit: int = typer.Option(
        8,
        "--limit",
        help="Cantidad máxima de registros a mostrar en la tabla.",
    ),
) -> None:
    """Imprime el ranking de mayores desvíos por divisa (Window Functions DENSE_RANK)."""
    container = build_container()
    parquet_path = base_dir / "data/processed/reconciled_movements.parquet"
    if not parquet_path.exists():
        container.run_reconciliation_handler.handle(RunReconciliationCommand(base_dir=base_dir))
    rows = container.ranking_query_handler.handle(
        GetTopVariancesByCurrencyQuery(
            parquet_path=parquet_path,
            top_n=top_n,
            limit=limit,
        )
    )
    console = Console()
    table = Table(
        title=(
            f"Top {top_n} Mayores Desvíos por Divisa — Window Functions "
            "(DENSE_RANK & Running Variance)"
        ),
        header_style="bold cyan",
    )
    table.add_column("Ref ID", style="bold")
    table.add_column("Provider")
    table.add_column("Currency", justify="center")
    table.add_column("Audit Status")
    table.add_column("Variance (USD)", justify="right")
    table.add_column("Running Var (USD)", justify="right")
    table.add_column("Rank in Currency", justify="right")

    for r in rows:
        table.add_row(
            str(r["transaction_reference"] or "N/A"),
            str(r["provider"] or "NONE"),
            str(r["currency"]),
            str(r["audit_status"]),
            f"${float(r['variance_usd']):,.2f}",
            f"${float(r['running_var_usd']):,.2f}",
            f"#{int(r['variance_rank_in_currency'])}",
        )
    console.print(table)


@app.command("export-excel")
def cmd_export_excel(
    base_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation"),
        "--base-dir",
        help="Directorio raíz del Proyecto 01.",
    ),
    output_file: Path | None = typer.Option(
        None,
        "--output-file",
        help="Ruta opcional de salida del archivo .xlsx.",
    ),
    sample_size: int = typer.Option(
        100,
        "--sample-size",
        help="Cantidad de movimientos del Ledger a incluir en la muestra interactiva.",
    ),
) -> None:
    """Genera el modelo interactivo de auditoría en Excel (.xlsx) con fórmulas vivas."""
    container = build_container()
    target_xlsx = output_file or (
        base_dir / "docs/showcase/Fintech_Reconciliation_Audit_Model.xlsx"
    )
    container.export_excel_handler.handle(
        ExportExcelAuditCommand(
            raw_data_dir=base_dir / "data/raw",
            output_file=target_xlsx,
            sample_size=sample_size,
        )
    )


@app.command("export-html")
def cmd_export_html(
    base_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation"),
        "--base-dir",
        help="Directorio raíz del Proyecto 01.",
    ),
    output_file: Path | None = typer.Option(
        None,
        "--output-file",
        help="Ruta opcional del reporte HTML exportado.",
    ),
) -> None:
    """Exporta el Dashboard RCA de Marimo como reporte HTML estático autocontenido."""
    primary_nb = (
        base_dir / "src/reconciliation/rca_analytics/interfaces/web/marimo/reconciliation_rca.py"
    )
    legacy_nb = base_dir / "src/reconciliation/interfaces/web/marimo/reconciliation_rca.py"
    notebook_path = primary_nb if primary_nb.exists() else legacy_nb
    target_html = output_file or (base_dir / "docs/showcase/rca_dashboard.html")
    target_html.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "marimo",
        "export",
        "html",
        str(notebook_path),
        "-o",
        str(target_html),
        "--no-include-code",
        "-f",
    ]
    subprocess.run(cmd, check=True)
    print(f"Dashboard RCA exportado exitosamente en: {target_html}")


@app.command("serve-rca")
def cmd_serve_rca(
    base_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation"),
        "--base-dir",
        help="Directorio raíz del Proyecto 01.",
    ),
    port: int = typer.Option(
        2718,
        "--port",
        help="Puerto HTTP local donde levantar el servidor interactivo Marimo.",
    ),
) -> None:
    """Inicia el servidor interactivo de Marimo para el Dashboard RCA (http://localhost:2718)."""
    primary_nb = (
        base_dir / "src/reconciliation/rca_analytics/interfaces/web/marimo/reconciliation_rca.py"
    )
    legacy_nb = base_dir / "src/reconciliation/interfaces/web/marimo/reconciliation_rca.py"
    notebook_path = primary_nb if primary_nb.exists() else legacy_nb
    cmd = [
        sys.executable,
        "-m",
        "marimo",
        "edit",
        str(notebook_path),
        "--port",
        str(port),
    ]
    subprocess.run(cmd, check=True)


@app.command("guardrails")
def cmd_guardrails(
    base_dir: Path = typer.Option(
        Path("projects/proj-01-reconciliation"),
        "--base-dir",
        help="Directorio raíz del Proyecto 01.",
    ),
    config: Path | None = typer.Option(
        None,
        "--config",
        help="Ruta opcional al archivo JSON de umbrales FinOps.",
    ),
    fail_on_warning: bool = typer.Option(
        False,
        "--fail-on-warning",
        help="Retorna exit code 1 también ante alertas de severidad WARNING.",
    ),
) -> None:
    """Evalúa los 4 SLA Gates FinOps y despacha alertas (Rich + Slack/Teams/WhatsApp JSON)."""
    container = build_container()
    _, _, exit_code = container.evaluate_guardrails_handler.handle(
        EvaluateFinOpsGuardrailsCommand(
            base_dir=base_dir,
            config_path=config,
            fail_on_warning=fail_on_warning,
        )
    )
    if exit_code != 0:
        raise typer.Exit(code=exit_code)


def main() -> None:
    """Entrypoint principal para `[project.scripts]` y `bin/reconcile-cli`."""
    app()


if __name__ == "__main__":
    main()
