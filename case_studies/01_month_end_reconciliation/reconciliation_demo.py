import pandas as pd
import numpy as np
import random
from datetime import date, timedelta
import warnings
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font

warnings.filterwarnings("ignore")


def generate_bank_statement(n: int = 50) -> pd.DataFrame:
    """
    Generate a synthetic bank statement with n transactions in May 2024.

    Returns a DataFrame with columns: bank_date, bank_amount, bank_reference.
    """
    random.seed(42)
    np.random.seed(42)

    records = []
    for i in range(n):
        day = random.randint(1, 31)
        day = min(day, 31)
        try:
            txn_date = date(2024, 5, day)
        except ValueError:
            txn_date = date(2024, 5, 30)

        amount = round(random.uniform(100.0, 9999.99), 2)
        reference = f"REF-{1000 + i}"

        records.append({
            "bank_date": txn_date,
            "bank_amount": amount,
            "bank_reference": reference,
        })

    return pd.DataFrame(records)


def generate_gl_export(bank_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate a synthetic GL export derived from the bank statement.

    Takes ~80% of bank rows, shifts dates by -2 to +2 days, adds tiny noise
    to amounts, renames columns, and appends 10 unmatched GL-only rows.

    Args:
        bank_df: The bank statement DataFrame produced by generate_bank_statement.

    Returns:
        A DataFrame with columns: gl_date, gl_amount, gl_reference.
    """
    random.seed(99)
    np.random.seed(99)

    sample_size = int(len(bank_df) * 0.80)
    sampled = bank_df.sample(n=sample_size, random_state=7).copy()

    gl_records = []
    for _, row in sampled.iterrows():
        date_shift = random.randint(-2, 2)
        new_date = row["bank_date"] + timedelta(days=date_shift)
        noise = round(random.uniform(-0.005, 0.005), 4)
        new_amount = round(row["bank_amount"] + noise, 2)

        gl_records.append({
            "gl_date": new_date,
            "gl_amount": new_amount,
            "gl_reference": row["bank_reference"],
        })

    for j in range(10):
        day = random.randint(1, 28)
        extra_date = date(2024, 5, day)
        extra_amount = round(random.uniform(50.0, 4999.99), 2)
        extra_ref = f"GL-EXTRA-{j + 1:03d}"

        gl_records.append({
            "gl_date": extra_date,
            "gl_amount": extra_amount,
            "gl_reference": extra_ref,
        })

    return pd.DataFrame(gl_records)


def reconcile(
    bank_df: pd.DataFrame,
    gl_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Perform fuzzy reconciliation between bank statement and GL export.

    Matching criteria:
    - Amount difference < £0.01
    - Date difference <= 2 days (strictly less than 3)
    - Best match chosen by closest date; ties broken by amount proximity

    Confidence score = 1 - (abs_date_gap / 3), so a same-day match scores 1.0.

    Args:
        bank_df: Bank statement DataFrame.
        gl_df:   GL export DataFrame.

    Returns:
        Tuple of (matched_df, unmatched_bank_df, unmatched_gl_df).
    """
    matched_rows = []
    used_gl_indices: set[int] = set()

    gl_working = gl_df.copy().reset_index(drop=True)

    for _, bank_row in bank_df.iterrows():
        b_date: date = bank_row["bank_date"]
        b_amount: float = bank_row["bank_amount"]
        b_ref: str = bank_row["bank_reference"]

        candidates = []
        for gl_idx, gl_row in gl_working.iterrows():
            if gl_idx in used_gl_indices:
                continue

            amount_diff = abs(gl_row["gl_amount"] - b_amount)
            date_diff = abs((gl_row["gl_date"] - b_date).days)

            if amount_diff < 0.01 and date_diff < 3:
                candidates.append({
                    "gl_idx": gl_idx,
                    "gl_date": gl_row["gl_date"],
                    "gl_amount": gl_row["gl_amount"],
                    "gl_reference": gl_row["gl_reference"],
                    "date_diff": date_diff,
                    "amount_diff": amount_diff,
                })

        if candidates:
            best = min(candidates, key=lambda c: (c["date_diff"], c["amount_diff"]))
            confidence_score = round(1.0 - (best["date_diff"] / 3.0), 4)

            matched_rows.append({
                "bank_date": b_date,
                "bank_amount": b_amount,
                "bank_reference": b_ref,
                "gl_date": best["gl_date"],
                "gl_amount": best["gl_amount"],
                "gl_reference": best["gl_reference"],
                "date_diff_days": best["date_diff"],
                "amount_diff_gbp": round(best["amount_diff"], 4),
                "confidence_score": confidence_score,
                "match_status": "MATCHED",
            })
            used_gl_indices.add(best["gl_idx"])
        else:
            matched_rows.append({
                "bank_date": b_date,
                "bank_amount": b_amount,
                "bank_reference": b_ref,
                "gl_date": None,
                "gl_amount": None,
                "gl_reference": None,
                "date_diff_days": None,
                "amount_diff_gbp": None,
                "confidence_score": 0.0,
                "match_status": "UNMATCHED_BANK",
            })

    full_df = pd.DataFrame(matched_rows)
    matched_df = full_df[full_df["match_status"] == "MATCHED"].copy()
    unmatched_bank_df = full_df[full_df["match_status"] == "UNMATCHED_BANK"].copy()

    matched_gl_indices = set()
    for _, row in matched_df.iterrows():
        mask = (
            (gl_working["gl_reference"] == row["gl_reference"]) &
            (gl_working["gl_amount"] == row["gl_amount"])
        )
        hits = gl_working[mask].index.tolist()
        if hits:
            matched_gl_indices.add(hits[0])

    unmatched_gl_df = gl_working[
        ~gl_working.index.isin(used_gl_indices)
    ].copy()

    return matched_df, unmatched_bank_df, unmatched_gl_df


def _apply_header_style(ws, fill: PatternFill) -> None:
    """Bold the header row and apply a fill colour to it."""
    header_fill = PatternFill(start_color="2F4F4F", end_color="2F4F4F", fill_type="solid")
    bold_white = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.font = bold_white
        cell.fill = header_fill


def _auto_size_columns(ws) -> None:
    """Auto-size all columns based on maximum content width."""
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                cell_len = len(str(cell.value)) if cell.value is not None else 0
                if cell_len > max_len:
                    max_len = cell_len
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = min(max_len + 4, 40)


def _write_dataframe_to_sheet(ws, df: pd.DataFrame) -> None:
    """Write a DataFrame to an openpyxl worksheet, headers first."""
    headers = list(df.columns)
    ws.append(headers)
    for _, row in df.iterrows():
        ws.append([
            v.isoformat() if isinstance(v, date) else v
            for v in row.values
        ])


def write_excel_report(
    matched: pd.DataFrame,
    unmatched_bank: pd.DataFrame,
    unmatched_gl: pd.DataFrame,
    path: Path,
) -> None:
    """
    Write a formatted Excel reconciliation report with three sheets.

    Sheets:
    - Matched:        Green rows for confidence >= 0.9, yellow for lower.
    - Unmatched Bank: Red fill on all data rows.
    - Unmatched GL:   Orange fill on all data rows.

    All sheets have bold white headers on a dark background and auto-sized columns.

    Args:
        matched:        Matched transactions DataFrame.
        unmatched_bank: Bank transactions with no GL match.
        unmatched_gl:   GL entries with no bank match.
        path:           Absolute path for the output .xlsx file.
    """
    wb = Workbook()

    GREEN = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    YELLOW = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
    RED = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    ORANGE = PatternFill(start_color="FFDAB9", end_color="FFDAB9", fill_type="solid")

    ws_matched = wb.active
    ws_matched.title = "Matched"
    _write_dataframe_to_sheet(ws_matched, matched)
    _apply_header_style(ws_matched, GREEN)

    confidence_col_idx = list(matched.columns).index("confidence_score") + 1
    for row_idx in range(2, ws_matched.max_row + 1):
        conf_cell = ws_matched.cell(row=row_idx, column=confidence_col_idx)
        try:
            conf_val = float(conf_cell.value) if conf_cell.value is not None else 0.0
        except (TypeError, ValueError):
            conf_val = 0.0
        fill = GREEN if conf_val >= 0.9 else YELLOW
        for col_idx in range(1, ws_matched.max_column + 1):
            ws_matched.cell(row=row_idx, column=col_idx).fill = fill

    _auto_size_columns(ws_matched)

    ws_bank = wb.create_sheet(title="Unmatched Bank")
    _write_dataframe_to_sheet(ws_bank, unmatched_bank)
    _apply_header_style(ws_bank, RED)
    for row_idx in range(2, ws_bank.max_row + 1):
        for col_idx in range(1, ws_bank.max_column + 1):
            ws_bank.cell(row=row_idx, column=col_idx).fill = RED
    _auto_size_columns(ws_bank)

    ws_gl = wb.create_sheet(title="Unmatched GL")
    _write_dataframe_to_sheet(ws_gl, unmatched_gl)
    _apply_header_style(ws_gl, ORANGE)
    for row_idx in range(2, ws_gl.max_row + 1):
        for col_idx in range(1, ws_gl.max_column + 1):
            ws_gl.cell(row=row_idx, column=col_idx).fill = ORANGE
    _auto_size_columns(ws_gl)

    wb.save(path)


if __name__ == "__main__":
    output_dir = Path(__file__).parent
    output_path = output_dir / "reconciliation_output.xlsx"

    print("Generating synthetic bank statement (50 transactions)...")
    bank_df = generate_bank_statement(n=50)

    print("Generating synthetic GL export...")
    gl_df = generate_gl_export(bank_df)

    print("Running fuzzy reconciliation...")
    matched_df, unmatched_bank_df, unmatched_gl_df = reconcile(bank_df, gl_df)

    print(f"Writing Excel report to: {output_path}")
    write_excel_report(matched_df, unmatched_bank_df, unmatched_gl_df, output_path)

    n_matched = len(matched_df)
    n_unmatched_bank = len(unmatched_bank_df)
    n_unmatched_gl = len(unmatched_gl_df)
    total_items = n_matched + n_unmatched_bank + n_unmatched_gl

    manual_minutes_per_item = 3.0
    minutes_saved = round(n_matched * manual_minutes_per_item, 1)
    high_conf = len(matched_df[matched_df["confidence_score"] >= 0.9])
    low_conf = n_matched - high_conf

    print()
    print("=" * 60)
    print("  RECONCILIATION SUMMARY")
    print("=" * 60)
    print(f"  Total bank transactions  : {len(bank_df)}")
    print(f"  Total GL entries         : {len(gl_df)}")
    print(f"  Matched (high conf ≥0.9) : {high_conf}")
    print(f"  Matched (low conf <0.9)  : {low_conf}")
    print(f"  Unmatched bank items     : {n_unmatched_bank}")
    print(f"  Unmatched GL items       : {n_unmatched_gl}")
    print(f"  Estimated minutes saved  : {minutes_saved:.1f} min "
          f"(vs {manual_minutes_per_item} min/item manual)")
    print(f"  Report written to        : {output_path.name}")
    print("=" * 60)
    print()
    print(f"RESULT: {n_matched} matched, "
          f"{n_unmatched_bank} unmatched bank, "
          f"{n_unmatched_gl} unmatched GL — "
          f"estimated {minutes_saved:.0f} minutes saved vs manual reconciliation.")