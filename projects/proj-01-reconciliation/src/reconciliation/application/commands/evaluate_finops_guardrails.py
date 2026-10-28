"""Caso de Uso: Evaluación de Umbrales FinOps (SLA Guardrails) y Despacho de Alertas."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from reconciliation.application.commands.run_reconciliation import (
    RunReconciliationCommand,
    RunReconciliationHandler,
)
from reconciliation.application.ports.engines import ReconciliationEnginePort
from reconciliation.application.ports.notifications import AlertNotifierPort
from reconciliation.application.ports.repositories import ReconciliationStoragePort
from reconciliation.domain.entities import FinOpsThresholds, GuardrailReport
from reconciliation.domain.value_objects import OverallHealthStatus


def load_thresholds(config_path: Path | None = None) -> FinOpsThresholds:
    """Carga los umbrales FinOps desde archivo JSON o retorna los valores por defecto."""
    if config_path is not None and config_path.exists():
        raw_data = json.loads(config_path.read_text(encoding="utf-8"))
        return FinOpsThresholds.from_dict(raw_data)
    return FinOpsThresholds()


@dataclass(frozen=True, slots=True)
class EvaluateFinOpsGuardrailsCommand:
    """Comando para evaluar los 4 SLA Gates y despachar notificaciones multi-canal."""

    base_dir: Path = Path("projects/proj-01-reconciliation")
    config_path: Path | None = None
    fail_on_warning: bool = False


class EvaluateFinOpsGuardrailsHandler:
    """Handler que coordina la evaluación de guardrails FinOps y sus notificadores."""

    def __init__(
        self,
        engine_port: ReconciliationEnginePort,
        storage_port: ReconciliationStoragePort,
        console_notifier: AlertNotifierPort,
        webhook_notifier: AlertNotifierPort,
        reconciliation_handler: RunReconciliationHandler | None = None,
    ) -> None:
        self._engine = engine_port
        self._storage = storage_port
        self._console_notifier = console_notifier
        self._webhook_notifier = webhook_notifier
        self._reconciliation_handler = reconciliation_handler

    def handle(self, command: EvaluateFinOpsGuardrailsCommand) -> tuple[GuardrailReport, Path, int]:
        """Ejecuta la auditoría de umbrales FinOps, emite alertas y retorna el código de salida."""
        parquet_path = command.base_dir / "data/processed/reconciled_movements.parquet"
        default_cfg_path = command.config_path or (
            command.base_dir / "config/finops_thresholds.json"
        )
        payload_out_path = command.base_dir / "data/processed/latest_alert_payload.json"

        if not parquet_path.exists() and self._reconciliation_handler is not None:
            self._reconciliation_handler.handle(RunReconciliationCommand(base_dir=command.base_dir))

        df = self._storage.load_reconciled_dataset(parquet_path)
        thresholds = load_thresholds(default_cfg_path)
        report = self._engine.evaluate_guardrails_dataframe(df, thresholds=thresholds)

        self._webhook_notifier.notify(
            report=report,
            thresholds=thresholds,
            output_path=payload_out_path,
        )
        self._console_notifier.notify(report=report, thresholds=thresholds)
        print(f"Payload de alerta exportado exitosamente en: {payload_out_path}")

        exit_code = 0
        if report.overall_status == OverallHealthStatus.FAILED.value:
            exit_code = 1
        elif command.fail_on_warning and report.overall_status == OverallHealthStatus.WARNING.value:
            exit_code = 1

        return report, payload_out_path, exit_code
