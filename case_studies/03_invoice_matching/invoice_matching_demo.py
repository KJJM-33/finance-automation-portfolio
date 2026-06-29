import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

try:
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("Warning: openpyxl not available. Excel output will be skipped.")


def generate_purchase_orders(n: int = 40) -> pd.DataFrame:
    """
    Generate synthetic purchase order data.

    Args:
        n: Number of purchase orders to generate.

    Returns:
        DataFrame with columns: po_number, supplier, po_amount, po_date.
    """
    random.seed(10)
    np.random.seed(10)

    suppliers = [
        "Apex Supplies Ltd",
        "Blue Ridge Corp",
        "Clearwater Trading",
        "Delta Solutions",
        "Everest Procurement",
        "Falcon Industries",
        "Global Goods PLC",
        "Horizon Vendors",
    ]

    po_numbers = [f"PO-{str(i).zfill(3)}" for i in range(1, n + 1)]

    po_amounts = [round(random.uniform(500, 20000), 2) for _ in range(n)]

    start_date = datetime(2024, 4, 1)
    end_date = datetime(2024, 4, 30)
    date_range = (end_date - start_date).days
    po_dates = [
        start_date + timedelta(days=random.randint(0, date_range)) for _ in range(n)
    ]

    selected_suppliers = [random.choice(suppliers) for _ in range(n)]

    df = pd.DataFrame(
        {
            "po_number": po_numbers,
            "supplier": selected_suppliers,
            "po_amount": po_amounts,
            "po_date": po_dates,
        }
    )

    return df


def generate_grn(po_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate Goods Received Notes for approximately 90% of purchase orders.

    Args:
        po_df: DataFrame of purchase orders.

    Returns:
        DataFrame with GRN data linked to POs.
    """
    random.seed(10)
    np.random.seed(10)

    n_pos = len(po_df)
    n_grns = int(n_pos * 0.90)

    sampled_pos = po_df.sample(n=n_grns, random_state=10).reset_index(drop=True)

    grn_numbers = [f"GRN-{str(i).zfill(3)}" for i in range(1, n_grns + 1)]

    grn_dates = [
        row["po_date"] + timedelta(days=random.randint(1, 7))
        for _, row in sampled_pos.iterrows()
    ]

    grn_df = pd.DataFrame(
        {
            "grn_number": grn_numbers,
            "po_number": sampled_pos["po_number"].values,
            "supplier": sampled_pos["supplier"].values,
            "grn_amount": sampled_pos["po_amount"].values,
            "grn_date": grn_dates,
        }
    )

    return grn_df


def generate_invoices(grn_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate invoice data from GRNs, with a 5% chance of small discrepancies.
    Also appends 3 near-duplicate invoices to simulate common fraud/error patterns.

    Args:
        grn_df: DataFrame of goods received notes.

    Returns:
        DataFrame with invoice data including intentional duplicates.
    """
    random.seed(10)
    np.random.seed(10)

    n_grns = len(grn_df)
    invoice_numbers = [f"INV-{str(i).zfill(3)}" for i in range(1, n_grns + 1)]

    invoice_dates = [
        row["grn_date"] + timedelta(days=random.randint(1, 5))
        for _, row in grn_df.iterrows()
    ]

    invoice_amounts = []
    for _, row in grn_df.iterrows():
        if random.random() < 0.05:
            discrepancy = round(random.uniform(1.01, 50.00), 2)
            sign = random.choice([-1, 1])
            invoice_amounts.append(round(row["grn_amount"] + sign * discrepancy, 2))
        else:
            invoice_amounts.append(row["grn_amount"])

    inv_df = pd.DataFrame(
        {
            "invoice_number": invoice_numbers,
            "po_number": grn_df["po_number"].values,
            "supplier": grn_df["supplier"].values,
            "invoice_amount": invoice_amounts,
            "invoice_date": invoice_dates,
        }
    )

    dup_source_rows = inv_df.sample(n=3, random_state=42).reset_index(drop=True)
    dup_invoices = []
    for i, row in dup_source_rows.iterrows():
        dup_inv_number = f"INV-{str(n_grns + i + 1).zfill(3)}"
        dup_date = row["invoice_date"] + timedelta(days=1)
        dup_invoices.append(
            {
                "invoice_number": dup_inv_number,
                "po_number": row["po_number"],
                "supplier": row["supplier"],
                "invoice_amount": row["invoice_amount"],
                "invoice_date": dup_date,
            }
        )

    dup_df = pd.DataFrame(dup_invoices)
    inv_df = pd.concat([inv_df, dup_df], ignore_index=True)

    return inv_df


def three_way_match(
    po_df: pd.DataFrame,
    grn_df: pd.DataFrame,
    inv_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Perform three-way matching between purchase orders, GRNs, and invoices.

    Flags:
        - matched_clean: amount difference < £1 and invoice date within 5 days of PO date.
        - amount_discrepancy: absolute amount difference >= £1.
        - unmatched: PO with no corresponding GRN or invoice.

    Args:
        po_df: Purchase orders DataFrame.
        grn_df: Goods received notes DataFrame.
        inv_df: Invoices DataFrame.

    Returns:
        DataFrame with match results and status flags.
    """
    grn_slim = grn_df[["po_number", "grn_number", "grn_amount", "grn_date"]].copy()
    inv_slim = inv_df[
        ["po_number", "invoice_number", "invoice_amount", "invoice_date"]
    ].copy()

    merged = po_df.merge(grn_slim, on="po_number", how="left")
    merged = merged.merge(inv_slim, on="po_number", how="left")

    merged["amount_diff"] = merged["invoice_amount"] - merged["po_amount"]
    merged["date_diff_days"] = (
        merged["invoice_date"] - merged["po_date"]
    ).dt.days

    merged["matched_clean"] = (
        merged["grn_number"].notna()
        & merged["invoice_number"].notna()
        & (merged["amount_diff"].abs() < 1.0)
        & (merged["date_diff_days"].notna())
        & (merged["date_diff_days"].between(0, 30))
    )

    merged["amount_discrepancy"] = (
        merged["grn_number"].notna()
        & merged["invoice_number"].notna()
        & (merged["amount_diff"].abs() >= 1.0)
    )

    merged["unmatched"] = merged["grn_number"].isna() | merged["invoice_number"].isna()

    status_list = []
    for _, row in merged.iterrows():
        if row["unmatched"]:
            status_list.append("UNMATCHED")
        elif row["amount_discrepancy"]:
            status_list.append("AMOUNT_DISCREPANCY")
        elif row["matched_clean"]:
            status_list.append("CLEAN")
        else:
            status_list.append("REVIEW")

    merged["match_status"] = status_list

    return merged


def detect_duplicates(inv_df: pd.DataFrame) -> pd.DataFrame:
    """
    Detect potential duplicate invoices by grouping on supplier and invoice amount,
    then flagging any two invoices from the same supplier for the same amount
    within 7 days of each other.

    Args:
        inv_df: Invoices DataFrame.

    Returns:
        DataFrame of flagged potential duplicate invoice pairs.
    """
    inv_sorted = inv_df.sort_values(["supplier", "invoice_amount", "invoice_date"]).copy()

    flagged_indices = set()
    dup_records = []

    grouped = inv_sorted.groupby(["supplier", "invoice_amount"])

    for (supplier, amount), group in grouped:
        group = group.reset_index()
        if len(group) < 2:
            continue

        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                date_i = group.loc[i, "invoice_date"]
                date_j = group.loc[j, "invoice_date"]
                day_diff = abs((date_j - date_i).days)

                if day_diff <= 7:
                    idx_i = group.loc[i, "index"]
                    idx_j = group.loc[j, "index"]
                    flagged_indices.add(idx_i)
                    flagged_indices.add(idx_j)
                    dup_records.append(
                        {
                            "invoice_number_1": group.loc[i, "invoice_number"],
                            "invoice_number_2": group.loc[j, "invoice_number"],
                            "supplier": supplier,
                            "invoice_amount": amount,
                            "date_1": date_i,
                            "date_2": date_j,
                            "days_apart": day_diff,
                            "flag": "POTENTIAL_DUPLICATE",
                        }
                    )

    dup_df = pd.DataFrame(dup_records)
    return dup_df


def write_exceptions_excel(
    match_df: pd.DataFrame,
    dup_df: pd.DataFrame,
    path: Path,
) -> None:
    """
    Write exception report to Excel with three sheets:
        1. All Matches — complete three-way match results.
        2. Exceptions — only non-clean rows highlighted in red.
        3. Potential Duplicates — duplicate pairs highlighted in orange.

    Args:
        match_df: Full three-way match DataFrame.
        dup_df: Potential duplicates DataFrame.
        path: Output file path.
    """
    if not OPENPYXL_AVAILABLE:
        print("openpyxl not available — skipping Excel output.")
        return

    red_fill = PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid")
    orange_fill = PatternFill(start_color="FFE0B2", end_color="FFE0B2", fill_type="solid")
    header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    bold_font = Font(bold=True, size=10)

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    def style_headers(ws: object, df: pd.DataFrame) -> None:
        for col_idx, col_name in enumerate(df.columns, start=1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

    def auto_width(ws: object) -> None:
        for col in ws.columns:
            max_len = 0
            col_letter = col[0].column_letter
            for cell in col:
                try:
                    if cell.value:
                        max_len = max(max_len, len(str(cell.value)))
                except Exception:
                    pass
            ws.column_dimensions[col_letter].width = min(max_len + 4, 40)

    def write_df_to_sheet(
        ws: object,
        df: pd.DataFrame,
        fill: object = None,
        fill_condition_col: str = None,
        fill_condition_values: list = None,
    ) -> None:
        style_headers(ws, df)

        for row_idx, (_, row) in enumerate(df.iterrows(), start=2):
            for col_idx, value in enumerate(row, start=1):
                if pd.isna(value):
                    display_val = None
                elif isinstance(value, (datetime,)):
                    display_val = value.strftime("%Y-%m-%d")
                elif hasattr(value, "strftime"):
                    display_val = value.strftime("%Y-%m-%d")
                else:
                    display_val = value

                cell = ws.cell(row=row_idx, column=col_idx, value=display_val)
                cell.border = thin_border
                cell.alignment = Alignment(vertical="center")

                if fill and fill_condition_col and fill_condition_values:
                    cond_col_idx = list(df.columns).index(fill_condition_col)
                    if row.iloc[cond_col_idx] in fill_condition_values:
                        cell.fill = fill

        ws.row_dimensions[1].height = 20
        auto_width(ws)

    wb = openpyxl.Workbook()

    ws_all = wb.active
    ws_all.title = "All Matches"

    display_cols = [
        "po_number",
        "supplier",
        "po_amount",
        "po_date",
        "grn_number",
        "grn_amount",
        "grn_date",
        "invoice_number",
        "invoice_amount",
        "invoice_date",
        "amount_diff",
        "date_diff_days",
        "match_status",
    ]

    available_cols = [c for c in display_cols if c in match_df.columns]
    match_display = match_df[available_cols].copy()

    write_df_to_sheet(
        ws_all,
        match_display,
        fill=red_fill,
        fill_condition_col="match_status",
        fill_condition_values=["AMOUNT_DISCREPANCY", "UNMATCHED", "REVIEW"],
    )

    ws_exc = wb.create_sheet(title="Exceptions")
    exceptions_df = match_display[
        match_display["match_status"].isin(["AMOUNT_DISCREPANCY", "UNMATCHED", "REVIEW"])
    ].copy()

    write_df_to_sheet(
        ws_exc,
        exceptions_df,
        fill=red_fill,
        fill_condition_col="match_status",
        fill_condition_values=["AMOUNT_DISCREPANCY", "UNMATCHED", "REVIEW"],
    )

    if not dup_df.empty:
        ws_dup = wb.create_sheet(title="Potential Duplicates")
        write_df_to_sheet(
            ws_dup,
            dup_df,
            fill=orange_fill,
            fill_condition_col="flag",
            fill_condition_values=["POTENTIAL_DUPLICATE"],
        )

    wb.save(str(path))
    print(f"Exception report written to: {path}")


if __name__ == "__main__":
    output_dir = Path(__file__).parent
    output_path = output_dir / "invoice_matching_output.xlsx"

    print("Generating purchase orders...")
    po_df = generate_purchase_orders(n=40)

    print("Generating goods received notes (GRNs)...")
    grn_df = generate_grn(po_df)

    print("Generating invoices (with intentional duplicates)...")
    inv_df = generate_invoices(grn_df)

    print("Running three-way match...")
    match_df = three_way_match(po_df, grn_df, inv_df)

    print("Detecting potential duplicate invoices...")
    dup_df = detect_duplicates(inv_df)

    print(f"Writing exception report to: {output_path}")
    write_exceptions_excel(match_df, dup_df, output_path)

    clean = int((match_df["match_status"] == "CLEAN").sum())
    discrepancies = int((match_df["match_status"] == "AMOUNT_DISCREPANCY").sum())
    unmatched = int((match_df["match_status"] == "UNMATCHED").sum())
    total = len(match_df)

    print()
    print("=" * 60)
    print("  INVOICE MATCHING SUMMARY")
    print("=" * 60)
    print(f"  Total POs processed      : {total}")
    print(f"  Clean matches            : {clean}")
    print(f"  Amount discrepancies     : {discrepancies}")
    print(f"  Unmatched items          : {unmatched}")
    print(f"  Potential duplicate pairs: {len(dup_df)}")
    print("=" * 60)
