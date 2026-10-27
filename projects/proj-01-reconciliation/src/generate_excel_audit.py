"""Automatización para exportar el modelo de auditoría en Excel a partir de datos crudos.

Genera un libro interactivo (.xlsx) con fórmulas vivas de Excel (COUNTA, COUNTIF,
SUMIF, IF), formato condicional semafórico y tarjetas KPI ejecutivas.
"""

from datetime import datetime
from pathlib import Path

import polars as pl
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def build_audit_workbook(
    raw_data_dir: Path,
    output_file: Path,
    sample_size: int = 100,
) -> Path:
    """Construye el libro interactivo de conciliación financiera en Excel."""
    # 1. Cargar datasets con Polars
    ledger_path = raw_data_dir / "core_ledger.parquet"
    if not ledger_path.exists():
        ledger_path = raw_data_dir / "core_ledger.csv"

    paypal_path = raw_data_dir / "paypal_statement.parquet"
    if not paypal_path.exists():
        paypal_path = raw_data_dir / "paypal_statement.csv"

    wise_path = raw_data_dir / "wise_statement.parquet"
    if not wise_path.exists():
        wise_path = raw_data_dir / "wise_statement.csv"

    df_ledger = (
        pl.read_parquet(ledger_path)
        if str(ledger_path).endswith(".parquet")
        else pl.read_csv(ledger_path)
    )
    df_paypal = (
        pl.read_parquet(paypal_path)
        if str(paypal_path).endswith(".parquet")
        else pl.read_csv(paypal_path)
    )
    df_wise = (
        pl.read_parquet(wise_path)
        if str(wise_path).endswith(".parquet")
        else pl.read_csv(wise_path)
    )

    # Limitar muestra para agilidad del reporte ejecutivo
    df_sample = df_ledger.head(sample_size)

    # Mapeos de búsqueda rápida por referencia
    paypal_map: dict[str, dict[str, int | str]] = {}
    for row in df_paypal.iter_rows(named=True):
        ref = row.get("reference_id")
        if ref:
            paypal_map[ref] = {
                "tx_id": str(row["transaction_id"]),
                "gross_cents": int(row["gross_amount_cents"]),
                "fee_cents": int(row["fee_amount_cents"]),
            }

    wise_map: dict[str, dict[str, int | str]] = {}
    for row in df_wise.iter_rows(named=True):
        ref = row.get("merchant_reference")
        if ref:
            # En Wise, el monto origen en céntimos es el bruto
            wise_map[ref] = {
                "tx_id": str(row["transfer_id"]),
                "gross_cents": int(row["source_amount_cents"]),
                "fee_cents": -int(row["fee_cents"]),  # Se guarda como deducción negativa
            }

    # 2. Inicializar Workbook y Estilos
    wb = Workbook()

    navy_dark = "1F4E79"
    navy_fill = PatternFill(start_color=navy_dark, end_color=navy_dark, fill_type="solid")
    kpi_hdr_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
    kpi_blue_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

    font_title = Font(name="Calibri", size=16, bold=True, color=navy_dark)
    font_subtitle = Font(name="Calibri", size=10, italic=True, color="595959")
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_kpi_title = Font(name="Calibri", size=9, bold=True, color="595959")
    font_kpi_value = Font(name="Calibri", size=16, bold=True, color=navy_dark)
    font_bold = Font(name="Calibri", size=11, bold=True)
    font_regular = Font(name="Calibri", size=10)

    border_thin = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )
    border_total = Border(
        top=Side(style="thin", color="000000"),
        bottom=Side(style="double", color="000000"),
    )

    fmt_currency = '$#,##0.00;($#,##0.00);"-"'
    fmt_integer = "#,##0"
    fmt_percent = "0.0%"

    # ==========================================
    # PESTAÑA 1: Executive Summary
    # ==========================================
    ws_summary = wb.active
    ws_summary.title = "Executive Summary"
    ws_summary.views.sheetView[0].showGridLines = True

    ws_summary["A1"] = "Fintech Multi-Source Reconciliation & Audit Model"
    ws_summary["A1"].font = font_title
    ws_summary["A2"] = "Automated cross-check: Core Ledger vs. PayPal & Wise Settlements"
    ws_summary["A2"].font = font_subtitle

    # Tarjetas KPI (Fila 4-5, Columnas B a F)
    kpis = [
        (
            "B",
            "Total Core Ledger Records",
            f"=COUNTA('Ledger Reconciliation'!A4:A{sample_size + 3})",
            fmt_integer,
        ),
        (
            "C",
            "Matched Records",
            f"=COUNTIF('Ledger Reconciliation'!L4:L{sample_size + 3}, \"EXACT_MATCH\")",
            fmt_integer,
        ),
        ("D", "Discrepancy / Orphan Count", "=B5-C5", fmt_integer),
        (
            "E",
            "Net Ledger Cash Movement",
            f"=SUM('Ledger Reconciliation'!E4:E{sample_size + 3})",
            fmt_currency,
        ),
        (
            "F",
            "Net Reconciliation Variance",
            f"=SUM('Ledger Reconciliation'!K4:K{sample_size + 3})",
            fmt_currency,
        ),
    ]

    for col, title, formula, num_fmt in kpis:
        # Header cell
        hdr_cell = ws_summary[f"{col}4"]
        hdr_cell.value = title
        hdr_cell.fill = kpi_hdr_fill
        hdr_cell.font = font_kpi_title
        hdr_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        hdr_cell.border = border_thin

        # Value cell
        val_cell = ws_summary[f"{col}5"]
        val_cell.value = formula
        val_cell.font = font_kpi_value
        val_cell.alignment = Alignment(horizontal="center", vertical="center")
        val_cell.number_format = num_fmt
        val_cell.border = border_thin

        if col == "F":
            val_cell.fill = kpi_blue_fill
            val_cell.border = Border(
                left=Side(style="medium", color="4472C4"),
                right=Side(style="medium", color="4472C4"),
                top=Side(style="medium", color="4472C4"),
                bottom=Side(style="medium", color="4472C4"),
            )

    # Tabla: Audit Status Breakdown (Filas 8-15)
    ws_summary["B8"] = "Audit Status Breakdown"
    ws_summary["B8"].font = Font(name="Calibri", size=11, bold=True, color=navy_dark)

    breakdown_headers = [
        ("B", "Reconciliation Status", Alignment(horizontal="left", vertical="center")),
        ("C", "Record Count", Alignment(horizontal="right", vertical="center")),
        ("D", "% of Total", Alignment(horizontal="right", vertical="center")),
        ("E", "Total Ledger Amount", Alignment(horizontal="right", vertical="center")),
        ("F", "Net Variance ($)", Alignment(horizontal="right", vertical="center")),
    ]

    for col, text, align in breakdown_headers:
        cell = ws_summary[f"{col}9"]
        cell.value = text
        cell.fill = navy_fill
        cell.font = font_header
        cell.alignment = align

    statuses = [
        ("EXACT_MATCH", 10),
        ("SETTLEMENT_LAG", 11),
        ("FEE_DRIFT", 12),
        ("FX_SLIPPAGE", 13),
        ("ORPHAN_LEDGER", 14),
    ]

    last_recon_row = sample_size + 3

    for status_name, row_idx in statuses:
        ws_summary[f"B{row_idx}"] = status_name
        ws_summary[f"B{row_idx}"].font = font_bold
        ws_summary[f"B{row_idx}"].border = border_thin

        # Count
        c_cell = ws_summary[f"C{row_idx}"]
        c_cell.value = f"=COUNTIF('Ledger Reconciliation'!$L$4:$L${last_recon_row}, B{row_idx})"
        c_cell.font = font_regular
        c_cell.alignment = Alignment(horizontal="right")
        c_cell.number_format = fmt_integer
        c_cell.border = border_thin

        # % of Total
        d_cell = ws_summary[f"D{row_idx}"]
        d_cell.value = f"=C{row_idx}/$C$15"
        d_cell.font = font_regular
        d_cell.alignment = Alignment(horizontal="right")
        d_cell.number_format = fmt_percent
        d_cell.border = border_thin

        # Total Amount
        e_cell = ws_summary[f"E{row_idx}"]
        e_cell.value = (
            f"=SUMIF('Ledger Reconciliation'!$L$4:$L${last_recon_row}, "
            f"B{row_idx}, 'Ledger Reconciliation'!$E$4:$E${last_recon_row})"
        )
        e_cell.font = font_regular
        e_cell.alignment = Alignment(horizontal="right")
        e_cell.number_format = fmt_currency
        e_cell.border = border_thin

        # Net Variance
        f_cell = ws_summary[f"F{row_idx}"]
        f_cell.value = (
            f"=SUMIF('Ledger Reconciliation'!$L$4:$L${last_recon_row}, "
            f"B{row_idx}, 'Ledger Reconciliation'!$K$4:$K${last_recon_row})"
        )
        f_cell.font = font_regular
        f_cell.alignment = Alignment(horizontal="right")
        f_cell.number_format = fmt_currency
        f_cell.border = border_thin

    # Fila Total (Fila 15)
    ws_summary["B15"] = "Total"
    ws_summary["B15"].font = font_bold
    ws_summary["B15"].border = border_total

    ws_summary["C15"] = "=SUM(C10:C14)"
    ws_summary["C15"].font = font_bold
    ws_summary["C15"].alignment = Alignment(horizontal="right")
    ws_summary["C15"].number_format = fmt_integer
    ws_summary["C15"].border = border_total

    ws_summary["D15"] = "=SUM(D10:D14)"
    ws_summary["D15"].font = font_bold
    ws_summary["D15"].alignment = Alignment(horizontal="right")
    ws_summary["D15"].number_format = fmt_percent
    ws_summary["D15"].border = border_total

    ws_summary["E15"] = "=SUM(E10:E14)"
    ws_summary["E15"].font = font_bold
    ws_summary["E15"].alignment = Alignment(horizontal="right")
    ws_summary["E15"].number_format = fmt_currency
    ws_summary["E15"].border = border_total

    ws_summary["F15"] = "=SUM(F10:F14)"
    ws_summary["F15"].font = font_bold
    ws_summary["F15"].alignment = Alignment(horizontal="right")
    ws_summary["F15"].number_format = fmt_currency
    ws_summary["F15"].border = border_total

    # Anchos de columna en Summary
    col_widths_summary = {"A": 4, "B": 28, "C": 16, "D": 14, "E": 24, "F": 24}
    for col_letter, width in col_widths_summary.items():
        ws_summary.column_dimensions[col_letter].width = width

    # Regla de formato condicional para valores monetarios negativos (fondo pastel suave #FCE8E6)
    # Se mantienen los valores positivos limpios/neutros para evitar sobrecarga visual.
    rule_neg_val = CellIsRule(
        operator="lessThan",
        formula=["0"],
        stopIfTrue=False,
        fill=PatternFill(start_color="FCE8E6", end_color="FCE8E6", fill_type="solid"),
        font=Font(color="C00000", bold=False),
    )
    ws_summary.conditional_formatting.add("E5:F5", rule_neg_val)
    ws_summary.conditional_formatting.add("E10:F15", rule_neg_val)

    # ==========================================
    # PESTAÑA 2: Ledger Reconciliation
    # ==========================================
    ws_recon = wb.create_sheet(title="Ledger Reconciliation")
    ws_recon.views.sheetView[0].showGridLines = True

    recon_headers = [
        ("A", "Ledger Entry ID"),
        ("B", "TX Reference"),
        ("C", "Timestamp"),
        ("D", "Provider"),
        ("E", "Ledger Amount"),
        ("F", "Currency"),
        ("G", "Provider TX ID"),
        ("H", "Provider Gross"),
        ("I", "Provider Fee"),
        ("J", "Provider Net"),
        ("K", "Variance"),
        ("L", "Audit Status"),
        ("M", "Action Required"),
    ]

    for col, h in recon_headers:
        c = ws_recon[f"{col}3"]
        c.value = h
        c.fill = navy_fill
        c.font = font_header
        c.alignment = Alignment(horizontal="center", vertical="center")

    # Poblar filas de datos
    for i, row in enumerate(df_sample.iter_rows(named=True), start=4):
        ref = str(row["transaction_reference"])
        provider = str(row["provider"])
        amount_cents = int(row["amount_cents"])
        ledger_amount = amount_cents / 100.0

        ts_val = row["created_at"]
        ts_str = (
            ts_val.strftime("%Y-%m-%d %H:%M:%S") if isinstance(ts_val, datetime) else str(ts_val)
        )

        # Buscar en extractos externos según proveedor
        prov_info = paypal_map.get(ref) if provider == "PAYPAL" else wise_map.get(ref)

        ws_recon[f"A{i}"] = str(row["entry_id"])
        ws_recon[f"B{i}"] = ref
        ws_recon[f"C{i}"] = ts_str
        ws_recon[f"D{i}"] = provider

        cell_e = ws_recon[f"E{i}"]
        cell_e.value = ledger_amount
        cell_e.number_format = fmt_currency

        ws_recon[f"F{i}"] = str(row["currency"])

        if prov_info is not None:
            ws_recon[f"G{i}"] = prov_info["tx_id"]

            cell_h = ws_recon[f"H{i}"]
            # Para PayPal, gross_cents ya viene con el signo contable (+ inflow, - outflow).
            # Para Wise, source_amount_cents es positivo; se asigna signo negativo si es OUTFLOW.
            if provider == "WISE":
                sign = -1.0 if amount_cents < 0 else 1.0
                cell_h.value = sign * (int(prov_info["gross_cents"]) / 100.0)
            else:
                cell_h.value = int(prov_info["gross_cents"]) / 100.0
            cell_h.number_format = fmt_currency

            cell_i = ws_recon[f"I{i}"]
            cell_i.value = int(prov_info["fee_cents"]) / 100.0
            cell_i.number_format = fmt_currency
        else:
            ws_recon[f"G{i}"] = "NOT_FOUND"

            cell_h = ws_recon[f"H{i}"]
            cell_h.value = 0.0
            cell_h.number_format = fmt_currency

            cell_i = ws_recon[f"I{i}"]
            cell_i.value = 0.0
            cell_i.number_format = fmt_currency

        # Columna J: Provider Net = Gross + Fee
        cell_j = ws_recon[f"J{i}"]
        cell_j.value = f'=IF(G{i}="NOT_FOUND", 0, H{i}+I{i})'
        cell_j.number_format = fmt_currency

        # Columna K: Variance = Ledger Amount - Provider Gross
        cell_k = ws_recon[f"K{i}"]
        cell_k.value = f'=IF(G{i}="NOT_FOUND", E{i}, E{i}-H{i})'
        cell_k.number_format = fmt_currency

        # Columna L: Audit Status multicondicional
        ws_recon[f"L{i}"].value = (
            f'=IF(G{i}="NOT_FOUND", "ORPHAN_LEDGER", '
            f'IF(ABS(K{i})>1.0, "FX_SLIPPAGE", '
            f'IF(ABS(I{i})>(ABS(E{i})*0.05), "FEE_DRIFT", '
            f'IF(ABS(K{i})>0.01, "SETTLEMENT_LAG", "EXACT_MATCH"))))'
        )

        # Columna M: Action Required
        ws_recon[f"M{i}"].value = (
            f'=IF(L{i}="EXACT_MATCH", "None - Settled", '
            f'IF(L{i}="ORPHAN_LEDGER", "Investigate missing webhook", '
            f'IF(L{i}="FEE_DRIFT", "Review gateway fee tier", '
            f'IF(L{i}="FX_SLIPPAGE", "Check FX conversion rate", "Monitor settlement delay"))))'
        )

        # Aplicar estilos y bordes regulares a la fila
        for col_idx in range(1, 14):
            c = ws_recon.cell(row=i, column=col_idx)
            c.font = font_regular
            c.border = border_thin
            if col_idx in (1, 2, 3, 4, 6, 7, 12):
                c.alignment = Alignment(horizontal="center", vertical="center")
            elif col_idx in (5, 8, 9, 10, 11):
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    # Formato Condicional en Columna L (Audit Status)
    rule_green = CellIsRule(
        operator="equal",
        formula=['"EXACT_MATCH"'],
        stopIfTrue=True,
        fill=PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"),
        font=Font(color="375623", bold=True),
    )
    rule_red = CellIsRule(
        operator="equal",
        formula=['"ORPHAN_LEDGER"'],
        stopIfTrue=True,
        fill=PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
        font=Font(color="C65911", bold=True),
    )
    rule_amber_fee = CellIsRule(
        operator="equal",
        formula=['"FEE_DRIFT"'],
        stopIfTrue=True,
        fill=PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
        font=Font(color="833C0C", bold=True),
    )
    rule_amber_fx = CellIsRule(
        operator="equal",
        formula=['"FX_SLIPPAGE"'],
        stopIfTrue=True,
        fill=PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
        font=Font(color="833C0C", bold=True),
    )
    rule_blue_lag = CellIsRule(
        operator="equal",
        formula=['"SETTLEMENT_LAG"'],
        stopIfTrue=True,
        fill=PatternFill(start_color="EDF2F8", end_color="EDF2F8", fill_type="solid"),
        font=Font(color="203764", bold=True),
    )

    range_status = f"L4:L{last_recon_row}"
    ws_recon.conditional_formatting.add(range_status, rule_green)
    ws_recon.conditional_formatting.add(range_status, rule_red)
    ws_recon.conditional_formatting.add(range_status, rule_amber_fee)
    ws_recon.conditional_formatting.add(range_status, rule_amber_fx)
    ws_recon.conditional_formatting.add(range_status, rule_blue_lag)

    # Formato condicional para valores monetarios negativos (egresos / deducciones / déficits)
    # Fondo rosa suave (#FCE8E6) con tipografía carmesí (#C00000)
    for col_letter in ("E", "H", "I", "J", "K"):
        ws_recon.conditional_formatting.add(
            f"{col_letter}4:{col_letter}{last_recon_row}",
            rule_neg_val,
        )

    # Congelar paneles en Fila 4
    ws_recon.freeze_panes = "A4"

    # Ajuste automático de ancho de columnas
    for col in ws_recon.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            val_str = str(cell.value or "")
            if val_str.startswith("="):
                # Para fórmulas, asignar un estimado
                max_len = max(max_len, 14)
            else:
                max_len = max(max_len, len(val_str))
        ws_recon.column_dimensions[col_letter].width = max(max_len + 4, 12)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_file)
    print(f"Modelo de auditoría generado exitosamente en: {output_file}")
    return output_file


if __name__ == "__main__":
    base_path = Path("projects/proj-01-reconciliation")
    build_audit_workbook(
        raw_data_dir=base_path / "data/raw",
        output_file=base_path / "deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx",
        sample_size=100,
    )
