import marimo

__generated_with = "0.25.2"
app = marimo.App(width="full", app_title="Fintech Reconciliation - Root Cause Analysis")


@app.cell
def __():
    from pathlib import Path

    import altair as alt
    import duckdb
    import marimo as mo
    import polars as pl

    return Path, alt, duckdb, mo, pl


@app.cell
def __(Path, duckdb, mo):
    # Asegurar que el dataset procesado exista
    parquet_path = Path(
        "projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet"
    )
    if not parquet_path.exists():
        from run_sql_reconciliation import run_reconciliation

        run_reconciliation(Path("projects/proj-01-reconciliation"))

    conn = duckdb.connect(database=":memory:")

    # Header institucional
    header = mo.md(
        """
        # 🔍 Fintech Reconciliation Lab — Root Cause Analysis (RCA)
        ### *Interactive Diagnostic Dashboard & Capital Leakage Investigation*
        **Dataset:** `reconciled_movements.parquet` (DuckDB in-memory OLAP engine)
        ---
        """
    )
    return conn, header, parquet_path


@app.cell
def __(header, mo):
    return mo.vstack([header])


@app.cell
def __(conn, mo, parquet_path):
    # Cargar opciones únicas para los filtros reactivos
    q_prov = f"SELECT DISTINCT provider FROM read_parquet('{parquet_path}') ORDER BY provider"
    providers_raw = conn.query(q_prov).fetchall()
    providers_list = ["ALL"] + [r[0] for r in providers_raw if r[0] is not None]

    q_stat = (
        f"SELECT DISTINCT audit_status FROM read_parquet('{parquet_path}') ORDER BY audit_status"
    )
    statuses_raw = conn.query(q_stat).fetchall()
    statuses_list = ["ALL"] + [r[0] for r in statuses_raw if r[0] is not None]

    q_curr = f"SELECT DISTINCT currency FROM read_parquet('{parquet_path}') ORDER BY currency"
    currencies_raw = conn.query(q_curr).fetchall()
    currencies_list = ["ALL"] + [r[0] for r in currencies_raw if r[0] is not None]

    # Controles reactivos de Marimo
    provider_filter = mo.ui.dropdown(
        options=providers_list,
        value="ALL",
        label="Proveedor de Pago:",
    )

    status_filter = mo.ui.dropdown(
        options=statuses_list,
        value="ALL",
        label="Estado de Auditoría:",
    )

    currency_filter = mo.ui.dropdown(
        options=currencies_list,
        value="ALL",
        label="Divisa Operativa:",
    )

    min_variance_slider = mo.ui.slider(
        start=0,
        stop=5000,
        step=50,
        value=0,
        label="Varianza Mínima Absoluta (USD):",
    )

    filters_callout = mo.callout(
        mo.hstack(
            [provider_filter, status_filter, currency_filter, min_variance_slider],
            justify="start",
            gap=2,
        ),
        title="Filtros Reactivos de Investigación",
    )

    return (
        currencies_list,
        currencies_raw,
        currency_filter,
        filters_callout,
        min_variance_slider,
        provider_filter,
        providers_list,
        providers_raw,
        status_filter,
        statuses_list,
        statuses_raw,
    )


@app.cell
def __(filters_callout):
    return filters_callout


@app.cell
def __(
    conn,
    currency_filter,
    min_variance_slider,
    parquet_path,
    provider_filter,
    status_filter,
):
    # Consulta SQL reactiva condicionada según los controles de Marimo
    conditions = [f"ABS(gross_variance) >= {min_variance_slider.value}"]

    if provider_filter.value != "ALL":
        conditions.append(f"provider = '{provider_filter.value}'")

    if status_filter.value != "ALL":
        conditions.append(f"audit_status = '{status_filter.value}'")

    if currency_filter.value != "ALL":
        conditions.append(f"currency = '{currency_filter.value}'")

    where_clause = " AND ".join(conditions)

    query = f"""
        SELECT *
        FROM read_parquet('{parquet_path}')
        WHERE {where_clause}
        ORDER BY ABS(gross_variance_cents) DESC
    """
    filtered_df = conn.query(query).pl()
    return conditions, filtered_df, query, where_clause


@app.cell
def __(filtered_df, mo):
    # KPI Cards reactivas calculadas sobre el subconjunto filtrado
    total_records = filtered_df.height
    matched_count = filtered_df.filter(filtered_df["audit_status"] == "EXACT_MATCH").height
    anomaly_count = total_records - matched_count
    total_net_variance = filtered_df["gross_variance"].sum() if total_records > 0 else 0.0
    stp_rate = (matched_count / total_records * 100) if total_records > 0 else 0.0

    kpi_view = mo.hstack(
        [
            mo.stat(
                value=f"{total_records:,}",
                label="Registros Seleccionados",
                caption="Transacciones en filtro actual",
            ),
            mo.stat(
                value=f"{stp_rate:.1f}%",
                label="Tasa STP Reactiva",
                caption=f"{matched_count} de {total_records} cuadradas",
            ),
            mo.stat(
                value=f"{anomaly_count:,}",
                label="Anomalías / Discrepancias",
                caption="Excepciones de auditoría",
            ),
            mo.stat(
                value=f"${total_net_variance:,.2f}",
                label="Varianza Neta Filtrada",
                caption="Exposición agregada",
            ),
        ],
        justify="space-between",
        gap=2,
    )
    return (
        anomaly_count,
        kpi_view,
        matched_count,
        stp_rate,
        total_net_variance,
        total_records,
    )


@app.cell
def __(kpi_view):
    return kpi_view


@app.cell
def __(filtered_df, mo):
    # Tabla interactiva de datos filtrados
    table_view = mo.ui.table(
        filtered_df.to_pandas().head(100),
        selection=None,
        page_size=10,
        label="Detalle de Movimientos Auditados (Top 100 por Discrepancia Absoluta)",
    )
    return (table_view,)


@app.cell
def __(mo, table_view):
    return mo.vstack(
        [
            mo.md("### 📑 Vista Detallada de Auditoría (Resultados Filtrados)"),
            table_view,
        ]
    )


if __name__ == "__main__":
    app.run()
