"""Adaptador OLAP basado en DuckDB para conciliación SQL, métricas SLA y consultas RCA.

# INFO: [SHARED-CANDIDATE] El adaptador de consultas vectorizadas sobre Parquet con
# DuckDB in-memory es reutilizable por `proj-02-trading-anomaly` y `proj-04-messaging-bi`.
# TODO(shared-extraction): Extraer `BaseDuckDBEngineAdapter` a `shared/infrastructure/`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
import polars as pl

from reconciliation.domain.entities import FinOpsThresholds, GuardrailReport
from reconciliation.domain.services import evaluate_sla_rules


class DuckDBAdapter:
    """Implementación concreta de `ReconciliationEnginePort` sobre DuckDB en memoria."""

    def execute_sql_file(self, sql_path: Path) -> pl.DataFrame:
        """Ejecuta el pipeline SQL analítico sobre archivos Parquet."""
        query = sql_path.read_text(encoding="utf-8")
        conn = duckdb.connect(database=":memory:")
        return conn.query(query).pl()

    def evaluate_guardrails_dataframe(
        self,
        dataframe: pl.DataFrame,
        thresholds: FinOpsThresholds | None = None,
    ) -> GuardrailReport:
        """Calcula las métricas agregadas en DuckDB y evalúa las reglas de dominio."""
        conn = duckdb.connect(database=":memory:")
        conn.register("reconciled_view", dataframe)

        kpi_row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_records,
                SUM(CASE WHEN audit_status = 'EXACT_MATCH' THEN 1 ELSE 0 END) AS exact_matches,
                COALESCE(SUM(gross_variance_cents) / 100.0, 0.0) AS net_variance_usd,
                COALESCE(SUM(ABS(gross_variance_cents)) / 100.0, 0.0) AS abs_exposure_usd,
                SUM(
                    CASE WHEN audit_status = 'ORPHAN_LEDGER' THEN 1 ELSE 0 END
                ) AS orphan_ledger_count,
                COALESCE(
                    SUM(
                        CASE WHEN audit_status = 'ORPHAN_LEDGER'
                        THEN ABS(gross_variance_cents) ELSE 0 END
                    ) / 100.0,
                    0.0
                ) AS orphan_exposure_usd,
                SUM(CASE WHEN audit_status = 'FEE_DRIFT' THEN 1 ELSE 0 END) AS fee_drift_count,
                COALESCE(
                    SUM(
                        CASE WHEN audit_status = 'FEE_DRIFT'
                        THEN ABS(provider_fee_cents) ELSE 0 END
                    ) / 100.0,
                    0.0
                ) AS fee_drift_exposure_usd
            FROM reconciled_view
            """
        ).fetchone()

        assert kpi_row is not None
        total_records = int(kpi_row[0] or 0)
        exact_matches = int(kpi_row[1] or 0)
        net_variance_usd = float(kpi_row[2] or 0.0)
        abs_exposure_usd = float(kpi_row[3] or 0.0)
        orphan_ledger_count = int(kpi_row[4] or 0)
        orphan_exposure_usd = float(kpi_row[5] or 0.0)
        fee_drift_count = int(kpi_row[6] or 0)
        fee_drift_exposure_usd = float(kpi_row[7] or 0.0)

        surge_row = conn.execute(
            """
            SELECT COALESCE(MAX(hourly_cnt), 0)
            FROM (
                SELECT
                    DATE_TRUNC('hour', TRY_CAST(ledger_timestamp AS TIMESTAMP)) AS hr_bucket,
                    COUNT(*) AS hourly_cnt
                FROM reconciled_view
                WHERE audit_status = 'ORPHAN_LEDGER'
                  AND ledger_timestamp IS NOT NULL
                GROUP BY 1
            )
            """
        ).fetchone()
        max_hourly_orphan_surge = int(surge_row[0] or 0) if surge_row else 0

        return evaluate_sla_rules(
            total_records=total_records,
            exact_matches=exact_matches,
            net_variance_usd=net_variance_usd,
            abs_exposure_usd=abs_exposure_usd,
            orphan_ledger_count=orphan_ledger_count,
            orphan_exposure_usd=orphan_exposure_usd,
            max_hourly_orphan_surge=max_hourly_orphan_surge,
            fee_drift_count=fee_drift_count,
            fee_drift_exposure_usd=fee_drift_exposure_usd,
            thresholds=thresholds,
        )

    def query_status_breakdown(self, parquet_path: Path) -> list[dict[str, Any]]:
        """Retorna el desglose ejecutivo por `audit_status`."""
        conn = duckdb.connect(database=":memory:")
        df = conn.query(
            f"""
            SELECT
                audit_status,
                COUNT(*) AS total_transacciones,
                ROUND(SUM(gross_variance_cents) / 100.0, 2) AS varianza_neta_usd,
                ROUND(AVG(lag_hours), 1) AS lag_promedio_horas
            FROM read_parquet('{parquet_path}')
            GROUP BY audit_status
            ORDER BY total_transacciones DESC
            """
        ).pl()
        return df.to_dicts()

    def query_top_variances_by_currency(
        self,
        parquet_path: Path,
        top_n: int = 2,
        limit: int = 8,
    ) -> list[dict[str, Any]]:
        """Retorna el ranking de severidad por divisa (Window Functions DENSE_RANK)."""
        conn = duckdb.connect(database=":memory:")
        df = conn.query(
            f"""
            SELECT
                transaction_reference,
                provider,
                currency,
                audit_status,
                ROUND(gross_variance_cents / 100.0, 2) AS variance_usd,
                ROUND(running_variance_by_currency_cents / 100.0, 2) AS running_var_usd,
                variance_rank_in_currency
            FROM read_parquet('{parquet_path}')
            WHERE variance_rank_in_currency <= {int(top_n)}
            ORDER BY currency, variance_rank_in_currency
            LIMIT {int(limit)}
            """
        ).pl()
        return df.to_dicts()

    def query_filtered_rca(
        self,
        parquet_path: Path,
        provider: str = "ALL",
        statuses: list[str] | None = None,
        currency: str = "ALL",
        min_abs_variance_usd: float = 0.0,
    ) -> pl.DataFrame:
        """Ejecuta el filtrado parametrizado para el Dashboard RCA."""
        where_clauses = [f"ABS(gross_variance) >= {float(min_abs_variance_usd)}"]
        if provider != "ALL":
            where_clauses.append(f"provider = '{provider}'")
        if currency != "ALL":
            where_clauses.append(f"currency = '{currency}'")
        if statuses and "ALL" not in statuses:
            quoted = ", ".join(f"'{s}'" for s in statuses)
            where_clauses.append(f"audit_status IN ({quoted})")

        where_sql = " AND ".join(where_clauses)
        conn = duckdb.connect(database=":memory:")
        return conn.query(
            f"""
            SELECT *
            FROM read_parquet('{parquet_path}')
            WHERE {where_sql}
            ORDER BY ABS(gross_variance_cents) DESC
            """
        ).pl()
