"""Contenedor de Inyección de Dependencias para ensamblar Puertos y Adaptadores."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reconciliation.application.commands import (
    EvaluateFinOpsGuardrailsCommand,
    EvaluateFinOpsGuardrailsHandler,
    ExportExcelAuditHandler,
    GenerateSyntheticDataHandler,
    RunReconciliationCommand,
    RunReconciliationHandler,
)
from reconciliation.application.queries import (
    GetRCAAnalyticsHandler,
    GetReconciliationSummaryHandler,
)
from reconciliation.domain.entities import GuardrailReport
from reconciliation.infrastructure.exporters import OpenPyXLAuditExporterAdapter
from reconciliation.infrastructure.generators import SyntheticDataGeneratorAdapter
from reconciliation.infrastructure.notifications import (
    MultiChannelWebhookAdapter,
    RichConsoleAdapter,
)
from reconciliation.infrastructure.persistence import (
    DuckDBAdapter,
    ParquetStorageAdapter,
)


@dataclass(slots=True)
class ReconciliationContainer:
    """Ensamblador explícito de dependencias (Ports -> Concrete Adapters -> Handlers)."""

    duckdb_adapter: DuckDBAdapter
    parquet_adapter: ParquetStorageAdapter
    generator_adapter: SyntheticDataGeneratorAdapter
    excel_adapter: OpenPyXLAuditExporterAdapter
    webhook_adapter: MultiChannelWebhookAdapter
    console_adapter: RichConsoleAdapter
    generate_data_handler: GenerateSyntheticDataHandler
    run_reconciliation_handler: RunReconciliationHandler
    export_excel_handler: ExportExcelAuditHandler
    evaluate_guardrails_handler: EvaluateFinOpsGuardrailsHandler
    summary_query_handler: GetReconciliationSummaryHandler
    rca_query_handler: GetRCAAnalyticsHandler


def build_container() -> ReconciliationContainer:
    """Construye e inyecta todos los adaptadores en los casos de uso de `application`."""
    duckdb_adapter = DuckDBAdapter()
    parquet_adapter = ParquetStorageAdapter()
    generator_adapter = SyntheticDataGeneratorAdapter()
    excel_adapter = OpenPyXLAuditExporterAdapter()
    webhook_adapter = MultiChannelWebhookAdapter()
    console_adapter = RichConsoleAdapter()

    generate_data_handler = GenerateSyntheticDataHandler(generator_port=generator_adapter)
    run_reconciliation_handler = RunReconciliationHandler(
        engine_port=duckdb_adapter,
        storage_port=parquet_adapter,
    )
    export_excel_handler = ExportExcelAuditHandler(exporter_port=excel_adapter)
    evaluate_guardrails_handler = EvaluateFinOpsGuardrailsHandler(
        engine_port=duckdb_adapter,
        storage_port=parquet_adapter,
        console_notifier=console_adapter,
        webhook_notifier=webhook_adapter,
        reconciliation_handler=run_reconciliation_handler,
    )
    summary_query_handler = GetReconciliationSummaryHandler(engine_port=duckdb_adapter)
    rca_query_handler = GetRCAAnalyticsHandler(engine_port=duckdb_adapter)

    return ReconciliationContainer(
        duckdb_adapter=duckdb_adapter,
        parquet_adapter=parquet_adapter,
        generator_adapter=generator_adapter,
        excel_adapter=excel_adapter,
        webhook_adapter=webhook_adapter,
        console_adapter=console_adapter,
        generate_data_handler=generate_data_handler,
        run_reconciliation_handler=run_reconciliation_handler,
        export_excel_handler=export_excel_handler,
        evaluate_guardrails_handler=evaluate_guardrails_handler,
        summary_query_handler=summary_query_handler,
        rca_query_handler=rca_query_handler,
    )


def run_reconciliation(base_dir: Path) -> Any:
    """Helper de alto nivel que ejecuta `RunReconciliationCommand` con el contenedor por defecto."""
    container = build_container()
    return container.run_reconciliation_handler.handle(RunReconciliationCommand(base_dir=base_dir))


def run_finops_guardrails(
    base_dir: Path,
    config_path: Path | None = None,
    fail_on_warning: bool = False,
) -> tuple[GuardrailReport, Path, int]:
    """Helper de alto nivel que ejecuta `EvaluateFinOpsGuardrailsCommand`."""
    container = build_container()
    return container.evaluate_guardrails_handler.handle(
        EvaluateFinOpsGuardrailsCommand(
            base_dir=base_dir,
            config_path=config_path,
            fail_on_warning=fail_on_warning,
        )
    )
