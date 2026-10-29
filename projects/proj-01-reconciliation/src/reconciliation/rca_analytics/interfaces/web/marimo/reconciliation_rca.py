import marimo

__generated_with = "0.25.2"
app = marimo.App(
    width="full",
    app_title="Fintech Reconciliation - Root Cause Analysis",
)


@app.cell
def _():
    from pathlib import Path

    import altair as alt
    import duckdb
    import marimo as mo
    import polars as pl

    return Path, alt, duckdb, mo, pl


@app.cell
def _(Path, duckdb, mo):
    # Asegurar que el dataset procesado exista
    parquet_path = Path(
        "projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet"
    )
    if not parquet_path.exists():
        import sys

        src_dir = str(Path("projects/proj-01-reconciliation/src").resolve())
        if src_dir not in sys.path:
            sys.path.insert(0, src_dir)
        from reconciliation.interfaces.cli.container import build_container
        from reconciliation.reconciliation_engine.application.commands import (
            RunReconciliationCommand,
        )

        build_container().run_reconciliation_handler.handle(
            RunReconciliationCommand(base_dir=Path("projects/proj-01-reconciliation"))
        )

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
def _(header, mo):
    mo.output.replace(header)
    return


@app.cell
def _(conn, mo, parquet_path):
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
        currency_filter,
        filters_callout,
        min_variance_slider,
        provider_filter,
        status_filter,
    )


@app.cell
def _(filters_callout):
    filters_callout  # noqa: B018
    return


@app.cell
def _(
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
    return (filtered_df,)


@app.cell
def _(filtered_df, mo, pl):
    # ── Sección 3.4: KPI Cards Reactivas con Resumen Ejecutivo ──
    total_records = filtered_df.height
    matched_count = filtered_df.filter(pl.col("audit_status") == "EXACT_MATCH").height
    anomaly_count = total_records - matched_count
    total_net_variance = filtered_df["gross_variance"].sum() if total_records > 0 else 0.0
    stp_rate = (matched_count / total_records * 100) if total_records > 0 else 0.0

    # KPIs financieros adicionales
    max_single_exposure = filtered_df["gross_variance"].abs().max() if total_records > 0 else 0.0
    dominant_anomaly = (
        filtered_df.filter(pl.col("audit_status") != "EXACT_MATCH")
        .group_by("audit_status")
        .agg(pl.len().alias("cnt"))
        .sort("cnt", descending=True)
        .head(1)
    )
    top_anomaly_label = (
        dominant_anomaly["audit_status"][0] if dominant_anomaly.height > 0 else "N/A"
    )

    kpi_cards = mo.hstack(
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
            mo.stat(
                value=f"${max_single_exposure:,.2f}",
                label="Máx. Exposición Individual",
                caption="Mayor varianza absoluta",
            ),
            mo.stat(
                value=top_anomaly_label,
                label="Anomalía Dominante",
                caption="Tipo más frecuente",
            ),
        ],
        justify="space-between",
        gap=2,
    )
    return (kpi_cards,)


@app.cell
def _(kpi_cards, mo):
    mo.output.replace(
        mo.callout(
            kpi_cards,
            title="📊 Resumen Ejecutivo — KPIs Reactivos de Impacto Financiero",
        )
    )
    return


@app.cell
def _(alt, filtered_df, mo, pl):
    # ── Módulo 1: FX Slippage — Dispersión de Tasa Cambiaria Implícita ──
    fx_df = filtered_df.filter(filtered_df["audit_status"] == "FX_SLIPPAGE")

    if fx_df.height > 0:
        fx_pandas = (
            fx_df.with_columns(
                (pl.col("provider_gross") / pl.col("ledger_amount")).alias("implicit_fx_rate"),
                pl.col("gross_variance").abs().alias("abs_variance"),
            )
            .select(
                "provider",
                "currency",
                "implicit_fx_rate",
                "abs_variance",
                "gross_variance",
                "transaction_reference",
            )
            .drop_nulls(subset=["implicit_fx_rate"])
            .to_pandas()
        )

        scatter = (
            alt.Chart(fx_pandas)
            .mark_circle(opacity=0.75, stroke="#fff", strokeWidth=0.5)
            .encode(
                x=alt.X(
                    "implicit_fx_rate:Q",
                    title="Tasa Cambiaria Implícita (Provider / Ledger)",
                    scale=alt.Scale(zero=False),
                ),
                y=alt.Y(
                    "abs_variance:Q",
                    title="Varianza Absoluta (USD)",
                ),
                color=alt.Color(
                    "provider:N",
                    scale=alt.Scale(
                        domain=["PAYPAL", "WISE"],
                        range=["#6366f1", "#22d3ee"],
                    ),
                    title="Proveedor",
                ),
                size=alt.Size(
                    "abs_variance:Q",
                    scale=alt.Scale(range=[40, 600]),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("transaction_reference:N", title="Ref ID"),
                    alt.Tooltip("provider:N", title="Proveedor"),
                    alt.Tooltip("currency:N", title="Divisa"),
                    alt.Tooltip("implicit_fx_rate:Q", title="FX Rate", format=".4f"),
                    alt.Tooltip("gross_variance:Q", title="Varianza", format="$,.2f"),
                ],
            )
            .properties(
                title="Módulo 1 · FX Slippage — Dispersión de Tasa Implícita vs Varianza",
                width="container",
                height=360,
            )
            .interactive()
        )

        total_fx_leak = fx_pandas["gross_variance"].sum()
        fx_summary = mo.md(
            f"**Fuga Agregada FX Slippage:** `${total_fx_leak:,.2f}` "
            f"sobre **{fx_df.height}** transacciones con deslizamiento cambiario."
        )
        fx_module = mo.vstack([mo.as_html(scatter), fx_summary])
    else:
        fx_module = mo.callout(
            mo.md("Sin transacciones **FX_SLIPPAGE** en el filtro actual."),
            kind="warn",
        )
    return (fx_module,)


@app.cell
def _(fx_module, mo):
    mo.output.replace(
        mo.callout(fx_module, title="🔀 Módulo 1: Deslizamiento Cambiario (FX Slippage)")
    )
    return


@app.cell
def _(alt, filtered_df, mo, pl):
    # ── Módulo 2: Fee Drift — Histograma de Comisiones con Umbral Contractual ──
    fee_df = filtered_df.filter(pl.col("provider_gross").abs() > 0).with_columns(
        (pl.col("provider_fee").abs() / pl.col("provider_gross").abs() * 100).alias("fee_pct")
    )

    if fee_df.height > 0:
        fee_pandas = (
            fee_df.select(
                "provider",
                "currency",
                "fee_pct",
                "provider_fee",
                "audit_status",
                "transaction_reference",
            )
            .drop_nulls(subset=["fee_pct"])
            .to_pandas()
        )

        hist = (
            alt.Chart(fee_pandas)
            .mark_bar(
                opacity=0.8,
                cornerRadiusTopLeft=3,
                cornerRadiusTopRight=3,
            )
            .encode(
                x=alt.X(
                    "fee_pct:Q",
                    bin=alt.Bin(maxbins=30),
                    title="Comisión Relativa (%)",
                ),
                y=alt.Y("count()", title="Frecuencia"),
                color=alt.Color(
                    "provider:N",
                    scale=alt.Scale(
                        domain=["PAYPAL", "WISE"],
                        range=["#6366f1", "#22d3ee"],
                    ),
                    title="Proveedor",
                ),
                tooltip=[
                    alt.Tooltip("provider:N", title="Proveedor"),
                    alt.Tooltip("count()", title="Transacciones"),
                ],
            )
            .properties(
                title="Módulo 2 · Fee Drift — Distribución de Comisiones por Proveedor",
                width="container",
                height=320,
            )
        )

        # Línea vertical del umbral contractual 5%
        threshold_rule = (
            alt.Chart({"values": [{"threshold": 5.0}]})
            .mark_rule(color="#ef4444", strokeWidth=2, strokeDash=[6, 4])
            .encode(x="threshold:Q")
        )

        threshold_label = (
            alt.Chart({"values": [{"threshold": 5.0, "label": "Umbral 5%"}]})
            .mark_text(
                align="left",
                dx=5,
                dy=-10,
                fontSize=12,
                color="#ef4444",
                fontWeight="bold",
            )
            .encode(x="threshold:Q", text="label:N")
        )

        fee_chart = hist + threshold_rule + threshold_label

        over_threshold = fee_pandas[fee_pandas["fee_pct"] > 5.0].shape[0]
        fee_summary = mo.md(
            f"**{over_threshold}** transacciones superan el umbral contractual "
            f"del **5.0%** de comisión sobre un total de **{fee_pandas.shape[0]}** "
            f"registros con fee calculable."
        )
        fee_module = mo.vstack([mo.as_html(fee_chart), fee_summary])
    else:
        fee_module = mo.callout(
            mo.md("Sin transacciones con comisiones calculables en el filtro actual."),
            kind="warn",
        )
    return (fee_module,)


@app.cell
def _(fee_module, mo):
    mo.output.replace(mo.callout(fee_module, title="💸 Módulo 2: Auditoría de Tarifas (Fee Drift)"))
    return


@app.cell
def _(alt, filtered_df, mo, pl):
    # ── Módulo 3: Settlement Lag — Distribución de Horas de Retraso ──
    lag_df = filtered_df.filter(pl.col("lag_hours").is_not_null())

    if lag_df.height > 0:
        lag_pandas = (
            lag_df.with_columns(
                pl.col("provider_timestamp").cast(pl.Datetime).dt.weekday().alias("weekday_num")
            )
            .with_columns(
                pl.when(pl.col("weekday_num") >= 6)
                .then(pl.lit("Fin de Semana"))
                .otherwise(pl.lit("Día Hábil"))
                .alias("day_type")
            )
            .select(
                "provider",
                "lag_hours",
                "day_type",
                "audit_status",
                "gross_variance",
                "transaction_reference",
            )
            .to_pandas()
        )

        lag_hist = (
            alt.Chart(lag_pandas)
            .mark_bar(
                opacity=0.8,
                cornerRadiusTopLeft=3,
                cornerRadiusTopRight=3,
            )
            .encode(
                x=alt.X(
                    "lag_hours:Q",
                    bin=alt.Bin(maxbins=25),
                    title="Horas de Retraso en Liquidación",
                ),
                y=alt.Y("count()", title="Frecuencia"),
                color=alt.Color(
                    "day_type:N",
                    scale=alt.Scale(
                        domain=["Día Hábil", "Fin de Semana"],
                        range=["#22d3ee", "#f97316"],
                    ),
                    title="Tipo de Día",
                ),
                tooltip=[
                    alt.Tooltip("day_type:N", title="Tipo de Día"),
                    alt.Tooltip("count()", title="Transacciones"),
                ],
            )
            .properties(
                title="Módulo 3 · Settlement Lag — Distribución con Detección Weekend",
                width="container",
                height=320,
            )
        )

        # Regla vertical en 72h (SLA típico de liquidación)
        sla_rule = (
            alt.Chart({"values": [{"sla": 72}]})
            .mark_rule(color="#ef4444", strokeWidth=2, strokeDash=[6, 4])
            .encode(x="sla:Q")
        )

        sla_label = (
            alt.Chart({"values": [{"sla": 72, "label": "SLA 72h"}]})
            .mark_text(
                align="left",
                dx=5,
                dy=-10,
                fontSize=12,
                color="#ef4444",
                fontWeight="bold",
            )
            .encode(x="sla:Q", text="label:N")
        )

        lag_chart = lag_hist + sla_rule + sla_label

        weekend_count = lag_pandas[lag_pandas["day_type"] == "Fin de Semana"].shape[0]
        median_lag = lag_pandas["lag_hours"].median()
        lag_summary = mo.md(
            f"**Mediana de retraso:** `{median_lag:.1f}h` · "
            f"**{weekend_count}** transacciones caen en fin de semana / feriado "
            f"(potencial cuello de botella bancario)."
        )
        lag_module = mo.vstack([mo.as_html(lag_chart), lag_summary])
    else:
        lag_module = mo.callout(
            mo.md("Sin datos de latencia de liquidación en el filtro actual."),
            kind="warn",
        )
    return (lag_module,)


@app.cell
def _(lag_module, mo):
    mo.output.replace(
        mo.callout(lag_module, title="⏱️ Módulo 3: Cuello de Botella Operativo (Settlement Lag)")
    )
    return


@app.cell
def _(alt, filtered_df, mo, pl):
    # ── Módulo 4: Orphan Diagnostics — Serie Temporal de Eventos Huérfanos ──
    orphan_df = filtered_df.filter(
        pl.col("audit_status").is_in(["ORPHAN_LEDGER", "ORPHAN_PROVIDER"])
    )

    if orphan_df.height > 0:
        orphan_pandas = (
            orphan_df.with_columns(
                pl.coalesce(["ledger_timestamp", "provider_timestamp"])
                .cast(pl.Date)
                .alias("event_date")
            )
            .select(
                "provider",
                "event_date",
                "audit_status",
                "gross_variance",
                "currency",
                "transaction_reference",
            )
            .drop_nulls(subset=["event_date"])
            .to_pandas()
        )

        time_series = (
            alt.Chart(orphan_pandas)
            .mark_bar(
                opacity=0.85,
                cornerRadiusTopLeft=3,
                cornerRadiusTopRight=3,
            )
            .encode(
                x=alt.X("event_date:T", title="Fecha del Evento"),
                y=alt.Y("count()", title="Eventos Huérfanos"),
                color=alt.Color(
                    "audit_status:N",
                    scale=alt.Scale(
                        domain=["ORPHAN_LEDGER", "ORPHAN_PROVIDER"],
                        range=["#f97316", "#ef4444"],
                    ),
                    title="Tipo de Huérfano",
                ),
                tooltip=[
                    alt.Tooltip("event_date:T", title="Fecha"),
                    alt.Tooltip("audit_status:N", title="Tipo"),
                    alt.Tooltip("count()", title="Eventos"),
                ],
            )
            .properties(
                title="Módulo 4 · Orphan Diagnostics — Serie Temporal de Pérdida de Eventos",
                width="container",
                height=320,
            )
        )

        # Distribución por proveedor (donut auxiliar)
        donut_data = (
            orphan_pandas.groupby(["provider", "audit_status"]).size().reset_index(name="count")
        )

        donut = (
            alt.Chart(donut_data)
            .mark_arc(innerRadius=50, outerRadius=100, stroke="#1e1e2e", strokeWidth=2)
            .encode(
                theta=alt.Theta("count:Q"),
                color=alt.Color(
                    "provider:N",
                    scale=alt.Scale(
                        domain=["PAYPAL", "WISE"],
                        range=["#6366f1", "#22d3ee"],
                    ),
                    title="Proveedor",
                ),
                tooltip=[
                    alt.Tooltip("provider:N", title="Proveedor"),
                    alt.Tooltip("audit_status:N", title="Tipo"),
                    alt.Tooltip("count:Q", title="Eventos"),
                ],
            )
            .properties(title="Distribución por Proveedor", width=220, height=220)
        )

        orphan_exposure = orphan_pandas["gross_variance"].sum()
        orphan_summary = mo.md(
            f"**{orphan_df.height}** transacciones huérfanas detectadas · "
            f"Exposición neta: `${orphan_exposure:,.2f}` · "
            f"ORPHAN_LEDGER (sin confirmación del proveedor) / "
            f"ORPHAN_PROVIDER (sin registro interno)."
        )
        orphan_module = mo.vstack(
            [
                mo.hstack(
                    [mo.as_html(time_series), mo.as_html(donut)],
                    widths=[3, 1],
                    gap=1,
                ),
                orphan_summary,
            ]
        )
    else:
        orphan_module = mo.callout(
            mo.md("Sin transacciones huérfanas en el filtro actual."),
            kind="warn",
        )
    return (orphan_module,)


@app.cell
def _(mo, orphan_module):
    mo.output.replace(
        mo.callout(
            orphan_module,
            title="👻 Módulo 4: Diagnóstico de Pérdida de Eventos (Orphan Ledger / Provider)",
        )
    )
    return


@app.cell
def _(filtered_df, mo, pl):
    # ── Sección 3.4: Tabla Dinámica Filtrable con Selección ──
    anomalies_df = filtered_df.filter(pl.col("audit_status") != "EXACT_MATCH")
    display_cols = [
        "transaction_reference",
        "provider",
        "currency",
        "audit_status",
        "gross_variance",
        "provider_fee",
        "lag_hours",
        "ledger_amount",
        "provider_gross",
    ]
    available_cols = [c for c in display_cols if c in anomalies_df.columns]
    table_data = anomalies_df.select(available_cols).head(200).to_pandas()

    table_view = mo.ui.table(
        table_data,
        selection="multi",
        page_size=15,
        label=(f"Tabla de Anomalías Filtradas ({anomalies_df.height} registros, mostrando 200)"),
    )
    return (table_view,)


@app.cell
def _(table_view):
    table_view  # noqa: B018
    return


@app.cell
def _(filtered_df, mo, pl):
    # ── Sección 3.4: Exportador de Evidencias CSV para Compliance ──
    anomalies_for_export = filtered_df.filter(pl.col("audit_status") != "EXACT_MATCH")

    if anomalies_for_export.height > 0:
        csv_bytes = anomalies_for_export.write_csv().encode("utf-8")
        download_btn = mo.download(
            data=csv_bytes,
            filename="rca_anomalies_export.csv",
            mimetype="text/csv",
            label=(f"⬇️ Descargar {anomalies_for_export.height} anomalías filtradas (.csv)"),
        )
        export_section = mo.vstack(
            [
                download_btn,
                mo.md(
                    "*Exporta las anomalías del filtro activo en "
                    "formato CSV para revisión de compliance.*"
                ),
            ]
        )
    else:
        export_section = mo.callout(
            mo.md("No hay anomalías para exportar con los filtros actuales."),
            kind="warn",
        )
    return (export_section,)


@app.cell
def _(export_section, mo):
    mo.output.replace(
        mo.callout(
            export_section,
            title="📥 Exportador de Evidencias para Compliance",
        )
    )
    return


if __name__ == "__main__":
    app.run()
