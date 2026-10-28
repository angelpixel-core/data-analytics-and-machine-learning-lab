"""Generador sintético determinista de Core Ledger y Extractos de Proveedores.

Genera transacciones financieras simulando patrones operativos reales y
discrepancias controladas para auditoría y conciliación.
"""

import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Garantizar que la raíz del repositorio esté en sys.path para ejecuciones directas
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import polars as pl  # noqa: E402

from shared.generators.models import (  # noqa: E402
    LedgerEntry,
    PayPalStatementRow,
    ReconciliationGroundTruth,
    WiseStatementRow,
)


class ReconciliationDataGenerator:
    """Generador determinista de transacciones de ledger y extractos externos."""

    def __init__(self, seed: int = 42) -> None:
        self.seed = seed
        self.random = random.Random(self.seed)

    def generate(
        self,
        n_transactions: int = 1000,
        start_date: datetime = datetime(2026, 1, 1),
    ) -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame, pl.DataFrame]:
        """Genera DataFrames de Polars para ledger, paypal, wise y ground_truth."""
        ledger_entries: list[LedgerEntry] = []
        paypal_rows: list[PayPalStatementRow] = []
        wise_rows: list[WiseStatementRow] = []
        ground_truths: list[ReconciliationGroundTruth] = []

        currencies = ["USD", "EUR", "GBP", "ARS"]
        fx_rates = {"USD": 1.0, "EUR": 1.08, "GBP": 1.28, "ARS": 0.00095}

        for i in range(1, n_transactions + 1):
            tx_ref = f"TX-{100000 + i}"
            provider = self.random.choice(["PAYPAL", "WISE"])
            currency = self.random.choices(
                currencies,
                weights=[0.60, 0.20, 0.10, 0.10],
                k=1,
            )[0]
            # Monto en céntimos ($15.00 a $3,500.00)
            gross_cents = self.random.randint(1500, 350000)
            direction = self.random.choice(["INFLOW", "OUTFLOW"])

            # Timestamp base
            tx_time = start_date + timedelta(minutes=i * 12 + self.random.randint(0, 15))

            # Clasificación de anomalía controlada
            anomaly_type = self.random.choices(
                ["EXACT_MATCH", "SETTLEMENT_LAG", "FEE_DRIFT", "FX_SLIPPAGE", "ORPHAN"],
                weights=[0.70, 0.10, 0.08, 0.07, 0.05],
                k=1,
            )[0]

            is_orphan_provider = anomaly_type == "ORPHAN" and self.random.random() < 0.5
            is_orphan_ledger = anomaly_type == "ORPHAN" and not is_orphan_provider

            # 1. Registro en Core Ledger (excepto si es huérfana de proveedor)
            if not is_orphan_provider:
                signed_amount = gross_cents if direction == "INFLOW" else -gross_cents
                ledger_entries.append(
                    LedgerEntry(
                        entry_id=f"LEDGER-{200000 + i}",
                        account_id=f"ACC-{self.random.randint(100, 999)}",
                        transaction_reference=tx_ref,
                        provider=provider,
                        amount_cents=signed_amount,
                        currency=currency,
                        direction=direction,
                        created_at=tx_time,
                        status="POSTED",
                    )
                )

            # Si es huérfana del ledger, no emitir fila en extractos
            if is_orphan_ledger:
                ground_truths.append(
                    ReconciliationGroundTruth(
                        transaction_reference=tx_ref,
                        provider=provider,
                        anomaly_type="ORPHAN_LEDGER",
                        ledger_amount_cents=gross_cents if direction == "INFLOW" else -gross_cents,
                        provider_gross_cents=None,
                        expected_fee_cents=None,
                        actual_fee_cents=None,
                        fee_diff_cents=None,
                        lag_minutes=None,
                        fx_slippage_bps=None,
                    )
                )
                continue

            # 2. Desfase temporal
            delay_minutes = self.random.randint(5, 45)
            if anomaly_type == "SETTLEMENT_LAG":
                delay_minutes = self.random.randint(1440, 4320)  # 24h a 72h
            provider_time = tx_time + timedelta(minutes=delay_minutes)

            # 3. Emisión según proveedor
            expected_fee_cents: int | None = None
            actual_fee_cents: int | None = None
            fee_diff_cents: int | None = None
            fx_slippage_bps: int | None = None

            if provider == "PAYPAL":
                # Comisiones estándar PayPal: 3.4% + $0.35 (35 céntimos)
                expected_fee_cents = int(round(gross_cents * 0.034 + 35))
                actual_fee_cents = expected_fee_cents
                settled_gross_cents = gross_cents

                if anomaly_type == "FX_SLIPPAGE":
                    slippage_factor = self.random.choice([0.96, 1.04])
                    settled_gross_cents = int(round(gross_cents * slippage_factor))
                    if abs(settled_gross_cents - gross_cents) <= 100:
                        settled_gross_cents = gross_cents + 150

                elif anomaly_type == "FEE_DRIFT":
                    # Forzar fee por encima del 5% para disparar la condición de auditoría
                    actual_fee_cents = int(round(gross_cents * 0.075 + 50))
                    fee_diff_cents = actual_fee_cents - expected_fee_cents

                net_cents = (
                    settled_gross_cents - actual_fee_cents
                    if direction == "INFLOW"
                    else -settled_gross_cents - actual_fee_cents
                )
                signed_gross = (
                    settled_gross_cents if direction == "INFLOW" else -settled_gross_cents
                )

                paypal_rows.append(
                    PayPalStatementRow(
                        transaction_id=f"PP-{800000 + i}",
                        reference_id=tx_ref,
                        date=provider_time,
                        type="General Payment" if direction == "INFLOW" else "Transfer",
                        gross_amount_cents=signed_gross,
                        fee_amount_cents=-actual_fee_cents,
                        net_amount_cents=net_cents,
                        currency=currency,
                        status="Completed",
                    )
                )

            elif provider == "WISE":
                # Transferencias cross-border
                base_rate = fx_rates.get(currency, 1.0)
                effective_rate = base_rate
                settled_gross_cents = gross_cents

                if anomaly_type == "FX_SLIPPAGE":
                    slippage_factor = self.random.choice([0.95, 1.05])
                    effective_rate = round(base_rate * slippage_factor, 6)
                    fx_slippage_bps = int(round(abs(slippage_factor - 1.0) * 10000))
                    settled_gross_cents = int(round(gross_cents * slippage_factor))
                    if abs(settled_gross_cents - gross_cents) <= 100:
                        settled_gross_cents = gross_cents + 150

                # Fee estándar Wise: 0.7% + $1.20 (120 céntimos)
                expected_fee_cents = int(round(gross_cents * 0.007 + 120))
                actual_fee_cents = expected_fee_cents

                if anomaly_type == "FEE_DRIFT":
                    # Forzar comisiones por encima del umbral de auditoría (5%)
                    actual_fee_cents = int(round(gross_cents * 0.065 + 100))
                    fee_diff_cents = actual_fee_cents - expected_fee_cents

                target_currency = "USD" if currency != "USD" else "EUR"
                target_cents = int(round(settled_gross_cents * effective_rate - actual_fee_cents))

                wise_rows.append(
                    WiseStatementRow(
                        transfer_id=f"WISE-{900000 + i}",
                        merchant_reference=tx_ref,
                        created_on=provider_time,
                        source_amount_cents=settled_gross_cents,
                        source_currency=currency,
                        target_amount_cents=target_cents,
                        target_currency=target_currency,
                        exchange_rate=effective_rate,
                        fee_cents=actual_fee_cents,
                        status="COMPLETED",
                    )
                )

            # Registro en Ground Truth
            actual_anomaly = "ORPHAN_PROVIDER" if is_orphan_provider else anomaly_type
            ground_truths.append(
                ReconciliationGroundTruth(
                    transaction_reference=tx_ref,
                    provider=provider,
                    anomaly_type=actual_anomaly,
                    ledger_amount_cents=None if is_orphan_provider else gross_cents,
                    provider_gross_cents=gross_cents,
                    expected_fee_cents=expected_fee_cents,
                    actual_fee_cents=actual_fee_cents,
                    fee_diff_cents=fee_diff_cents,
                    lag_minutes=delay_minutes,
                    fx_slippage_bps=fx_slippage_bps,
                )
            )

        schema_ledger = {
            "entry_id": pl.String,
            "account_id": pl.String,
            "transaction_reference": pl.String,
            "provider": pl.String,
            "amount_cents": pl.Int64,
            "currency": pl.String,
            "direction": pl.String,
            "created_at": pl.Datetime,
            "status": pl.String,
        }
        schema_paypal = {
            "transaction_id": pl.String,
            "reference_id": pl.String,
            "date": pl.Datetime,
            "type": pl.String,
            "gross_amount_cents": pl.Int64,
            "fee_amount_cents": pl.Int64,
            "net_amount_cents": pl.Int64,
            "currency": pl.String,
            "status": pl.String,
        }
        schema_wise = {
            "transfer_id": pl.String,
            "merchant_reference": pl.String,
            "created_on": pl.Datetime,
            "source_amount_cents": pl.Int64,
            "source_currency": pl.String,
            "target_amount_cents": pl.Int64,
            "target_currency": pl.String,
            "exchange_rate": pl.Float64,
            "fee_cents": pl.Int64,
            "status": pl.String,
        }
        schema_gt = {
            "transaction_reference": pl.String,
            "provider": pl.String,
            "anomaly_type": pl.String,
            "ledger_amount_cents": pl.Int64,
            "provider_gross_cents": pl.Int64,
            "expected_fee_cents": pl.Int64,
            "actual_fee_cents": pl.Int64,
            "fee_diff_cents": pl.Int64,
            "lag_minutes": pl.Int64,
            "fx_slippage_bps": pl.Int64,
        }

        df_ledger = pl.DataFrame([vars(e) for e in ledger_entries], schema=schema_ledger)
        df_paypal = pl.DataFrame([vars(p) for p in paypal_rows], schema=schema_paypal)
        df_wise = pl.DataFrame([vars(w) for w in wise_rows], schema=schema_wise)
        df_ground_truth = pl.DataFrame([vars(g) for g in ground_truths], schema=schema_gt)

        return df_ledger, df_paypal, df_wise, df_ground_truth


def export_reconciliation_datasets(
    output_dir: str = "projects/proj-01-reconciliation/data/raw",
    seed: int = 42,
    n_transactions: int = 1500,
    clean_previous: bool = True,
) -> dict[str, str]:
    """Genera y almacena los datasets crudos en formato CSV y Parquet."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    if clean_previous:
        for old_file in out_path.glob("*"):
            if old_file.is_file() and old_file.suffix in {".csv", ".parquet"}:
                old_file.unlink()

    generator = ReconciliationDataGenerator(seed=seed)
    df_ledger, df_paypal, df_wise, df_ground_truth = generator.generate(
        n_transactions=n_transactions
    )

    paths = {
        "ledger_csv": str(out_path / "core_ledger.csv"),
        "ledger_parquet": str(out_path / "core_ledger.parquet"),
        "paypal_csv": str(out_path / "paypal_statement.csv"),
        "paypal_parquet": str(out_path / "paypal_statement.parquet"),
        "wise_csv": str(out_path / "wise_statement.csv"),
        "wise_parquet": str(out_path / "wise_statement.parquet"),
        "ground_truth_csv": str(out_path / "reconciliation_ground_truth.csv"),
        "ground_truth_parquet": str(out_path / "reconciliation_ground_truth.parquet"),
    }

    df_ledger.write_csv(paths["ledger_csv"])
    df_ledger.write_parquet(paths["ledger_parquet"])

    df_paypal.write_csv(paths["paypal_csv"])
    df_paypal.write_parquet(paths["paypal_parquet"])

    df_wise.write_csv(paths["wise_csv"])
    df_wise.write_parquet(paths["wise_parquet"])

    df_ground_truth.write_csv(paths["ground_truth_csv"])
    df_ground_truth.write_parquet(paths["ground_truth_parquet"])

    return paths


if __name__ == "__main__":
    saved_files = export_reconciliation_datasets()
    print("Archivos de conciliación generados exitosamente:")
    for key, path in saved_files.items():
        print(f"  - {key}: {path}")
