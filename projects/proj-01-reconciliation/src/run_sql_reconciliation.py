"""Runner de conciliación analítica en DuckDB con exportación a processed
y validación de ground truth.
"""

from pathlib import Path

import duckdb
import polars as pl


def run_reconciliation(base_dir: Path) -> pl.DataFrame:
    """Ejecuta la consulta SQL de conciliación analítica sobre Parquet con DuckDB."""
    sql_path = base_dir / "sql/reconcile_movements.sql"
    processed_parquet_path = base_dir / "data/processed/reconciled_movements.parquet"
    ground_truth_path = base_dir / "data/raw/reconciliation_ground_truth.parquet"

    with open(sql_path, encoding="utf-8") as f:
        query = f.read()

    # Ejecución dentro de DuckDB en memoria apuntando a los archivos Parquet
    conn = duckdb.connect(database=":memory:")
    reconciled_df = conn.query(query).pl()

    # Persistir dataset procesado (limpiando artefactos previos del directorio processed)
    processed_parquet_path.parent.mkdir(parents=True, exist_ok=True)
    for old_file in processed_parquet_path.parent.glob("*.parquet"):
        old_file.unlink()
    reconciled_df.write_parquet(processed_parquet_path)
    print(f"Dataset conciliado exportado exitosamente: {processed_parquet_path}")

    # Validación contra Ground Truth si existe
    if ground_truth_path.exists():
        gt_df = pl.read_parquet(ground_truth_path)
        comparison = reconciled_df.join(
            gt_df.select(["transaction_reference", "anomaly_type"]),
            on="transaction_reference",
            how="inner",
        )
        matches = comparison.filter(pl.col("audit_status") == pl.col("anomaly_type")).height
        total = comparison.height
        accuracy = (matches / total) * 100 if total > 0 else 0.0
        print(f"Validación contra Ground Truth: {matches}/{total} ({accuracy:.2f}% coincidencia)")

    return reconciled_df


if __name__ == "__main__":
    project_root = Path("projects/proj-01-reconciliation")
    run_reconciliation(project_root)
