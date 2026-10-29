"""Caso de Uso: Ejecución del Motor Analítico de Conciliación SQL y Validación Ground Truth."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reconciliation.reconciliation_engine.application.ports.engines import (
    ReconciliationEnginePort,
)
from reconciliation.reconciliation_engine.application.ports.storage import (
    ReconciliationStoragePort,
)


@dataclass(frozen=True, slots=True)
class RunReconciliationCommand:
    """Comando para ejecutar la conciliación multi-fuente y persistir el dataset procesado."""

    base_dir: Path = Path("projects/proj-01-reconciliation")
    validate_ground_truth: bool = True
    clean_previous: bool = True


class RunReconciliationHandler:
    """Handler que orquesta el motor SQL y el adaptador de almacenamiento Parquet."""

    def __init__(
        self,
        engine_port: ReconciliationEnginePort,
        storage_port: ReconciliationStoragePort,
    ) -> None:
        self._engine = engine_port
        self._storage = storage_port

    def handle(self, command: RunReconciliationCommand) -> Any:
        """Ejecuta el pipeline SQL, guarda el Parquet y valida contra Ground Truth si existe."""
        sql_rel = (
            "src/reconciliation/reconciliation_engine/infrastructure/persistence/sql"
            "/reconcile_movements.sql"
        )
        primary_sql = command.base_dir / sql_rel
        legacy_sql = (
            command.base_dir
            / "src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql"
        )
        sql_path = primary_sql if primary_sql.exists() else legacy_sql

        processed_parquet_path = command.base_dir / "data/processed/reconciled_movements.parquet"
        ground_truth_path = command.base_dir / "data/raw/reconciliation_ground_truth.parquet"

        reconciled_df = self._engine.execute_sql_file(sql_path)
        self._storage.save_reconciled_dataset(
            dataframe=reconciled_df,
            output_path=processed_parquet_path,
            clean_previous=command.clean_previous,
        )
        print(f"Dataset conciliado exportado exitosamente: {processed_parquet_path}")

        if command.validate_ground_truth and ground_truth_path.exists():
            gt_df = self._storage.load_reconciled_dataset(ground_truth_path)
            comparison = reconciled_df.join(
                gt_df.select(["transaction_reference", "anomaly_type"]),
                on="transaction_reference",
                how="inner",
            )
            matches = int((comparison["audit_status"] == comparison["anomaly_type"]).sum())
            total = comparison.height
            accuracy = (matches / total) * 100.0 if total > 0 else 0.0
            print(
                f"Validación contra Ground Truth: {matches}/{total} ({accuracy:.2f}% coincidencia)"
            )

        return reconciled_df
