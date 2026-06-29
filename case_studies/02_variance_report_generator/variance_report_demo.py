import pandas as pd
import numpy as np
import random
import openpyxl
from openpyxl.styles import PatternFill, Font, numbers
import os
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

COST_CENTRES: list[str] = [
    "Marketing",
    "IT",
    "Operations",
    "HR",
    "Finance",
    "Sales",
    "Legal",
    "Facilities",
]

GL_CODES: list[str] = [
    "Salaries",
    "Rent",
    "Software",
    "Travel",
    "Contractors",
    "Equipment",
    "Training",
    "Utilities",
    "Insurance",
    "Marketing Spend",
]

VARIANCE_THRESHOLD_PCT: float = 0.10


def generate_budget(seed: int = 1) -> pd.DataFrame:
    """
    Generate synthetic budget data for each cost centre and GL code combination.

    Args:
        seed: Random seed for reproducibility.

    Returns:
        DataFrame with columns: cost_centre, gl_code, budget_amount.
    """
    random.seed(seed)
    np.random.seed(seed)

    rows: list[dict] = []
    for cost_centre in COST_CENTRES:
        for gl_code in GL_CODES:
            budget_amount = round(random.uniform(1000, 50000), 2)
            rows.append(
                {
                    "cost_centre": cost_centre,
                    "gl_code": gl_code,
                    "budget_amount": budget_amount,
                }
            )

    return pd.DataFrame(rows)


def generate_actuals(budget_df: pd.DataFrame, seed: int = 2) -> pd.DataFrame:
    """
    Generate synthetic actuals by applying a random variance factor to budget amounts.

    Each budget amount is multiplied by a factor between 0.70 and 1.40 to simulate
    real-world over/under spend scenarios.

    Args:
        budget_df: DataFrame with budget data containing budget_amount column.
        seed: Random seed for reproducibility.

    Returns:
        DataFrame with columns: cost_centre, gl_code, actual_amount.
    """
    random.seed(seed)
    np.random.seed(seed)

    actuals_df = budget_df.copy()
    factors = np.random.uniform(0.70, 1.40, size=len(actuals_df))
    actuals_df["actual_amount"] = (actuals_df["budget_amount"] * factors).round(2)
    actuals_df = actuals_df.drop(columns=["budget_amount"])

    return actuals_df


def calculate_variances(
    budget_df: pd.DataFrame, actuals_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Merge budget and actuals, compute variances, flag significant lines, and add commentary.

    Variance is defined as actual_amount minus budget_amount (positive = overspend).
    Lines are flagged as significant when abs(variance_pct) exceeds VARIANCE_THRESHOLD_PCT.

    Args:
        budget_df: DataFrame with columns cost_centre, gl_code, budget_amount.
        actuals_df: DataFrame with columns cost_centre, gl_code, actual_amount.

    Returns:
        DataFrame with full variance analysis including commentary column.
    """
    merged = pd.merge(budget_df, actuals_df, on=["cost_centre", "gl_code"], how="inner")

    merged["variance"] = (merged["actual_amount"] - merged["budget_amount"]).round(2)
    merged["variance_pct"] = (merged["variance"] / merged["budget_amount"]).round(6)
    merged["is_significant"] = merged["variance_pct"].abs() > VARIANCE_THRESHOLD_PCT

    def build_commentary(row: pd.Series) -> str:
        pct_display = round(abs(row["variance_pct"]) * 100, 1)
        actual_fmt = f"£{row['actual_amount']:,.0f}"
        budget_fmt = f"£{row['budget_amount']:,.0f}"

        if row["variance_pct"] > VARIANCE_THRESHOLD_PCT:
            return (
                f"{row['cost_centre']} {row['gl_code']} is {pct_display}% over budget "
                f"({actual_fmt} actual vs {budget_fmt} budget)."
            )
        elif row["variance_pct"] < -VARIANCE_THRESHOLD_PCT:
            return (
                f"{row['cost_centre']} {row['gl_code']} is {pct_display}% under budget "
                f"({actual_fmt} actual vs {budget_fmt} budget)."
            )
        else:
            return (
                f"{row['cost_centre']} {row['gl_code']} is on track "
                f"({actual_fmt} actual vs {budget_fmt} budget)."
            )

    merged["commentary"] = merged.apply(build_commentary, axis=1)

    return merged


def write_variance_excel(df: pd.DataFrame, path: str) -> None:
    """
    Write variance report to an Excel workbook with two sheets and conditional formatting.

    Sheet 'Summary' contains all rows.
    Sheet 'Flagged' contains only rows where is_significant is True.

    Variance column cells are coloured:
        - Red fill: actual > budget (overspend)
        - Green fill: actual < budget (underspend)
        - Yellow fill: on track (within threshold)

    Args:
        df: Full variance DataFrame from calculate_variances().
        path: Absolute file path for the output .xlsx file.
    """
    red_fill = PatternFill(start_color="FF9999", end_color="FF9999", fill_type="solid")
    green_fill = PatternFill(start_color="AAFFAA", end_color="AAFFAA", fill_type="solid")
    yellow_fill = PatternFill(start_color="FFFF99", end_color="FFFF99", fill_type="solid")
    bold_font = Font(bold=True)

    gbp_format = '£#,##0.00'

    display_columns: list[str] = [
        "cost_centre",
        "gl_code",
        "budget_amount",
        "actual_amount",
        "variance",
        "variance_pct",
        "is_significant",
        "commentary",
    ]

    flagged_df = df[df["is_significant"] == True].copy()

    wb = openpyxl.Workbook()

    def write_sheet(ws: openpyxl.worksheet.worksheet.Worksheet, data: pd.DataFrame) -> None:
        """Write a DataFrame to a worksheet with formatting."""
        headers = display_columns
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col_idx, value=header.replace("_", " ").title())
            cell.font = bold_font

        amount_cols = {"budget_amount", "actual_amount", "variance"}
        pct_col_name = "variance_pct"
        variance_col_idx = headers.index("variance") + 1

        for row_idx, (_, row) in enumerate(data[headers].iterrows(), start=2):
            for col_idx, col_name in enumerate(headers, start=1):
                value = row[col_name]

                if col_name in amount_cols:
                    cell = ws.cell(row=row_idx, column=col_idx, value=float(value))
                    cell.number_format = gbp_format
                elif col_name == pct_col_name:
                    cell = ws.cell(row=row_idx, column=col_idx, value=float(value))
                    cell.number_format = '0.00%'
                elif col_name == "is_significant":
                    cell = ws.cell(row=row_idx, column=col_idx, value=bool(value))
                else:
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)

                if col_idx == variance_col_idx:
                    variance_pct_val = float(row[pct_col_name])
                    if variance_pct_val > VARIANCE_THRESHOLD_PCT:
                        cell.fill = red_fill
                    elif variance_pct_val < -VARIANCE_THRESHOLD_PCT:
                        cell.fill = green_fill
                    else:
                        cell.fill = yellow_fill

        for col_idx in range(1, len(headers) + 1):
            col_letter = openpyxl.utils.get_column_letter(col_idx)
            ws.column_dimensions[col_letter].width = 22

        ws.column_dimensions[
            openpyxl.utils.get_column_letter(headers.index("commentary") + 1)
        ].width = 60

    summary_ws = wb.active
    summary_ws.title = "Summary"
    write_sheet(summary_ws, df)

    flagged_ws = wb.create_sheet(title="Flagged")
    write_sheet(flagged_ws, flagged_df)

    wb.save(path)
    print(f"Variance report written to: {path}")


if __name__ == "__main__":
    output_dir = Path(__file__).parent
    output_path = str(output_dir / "variance_report_output.xlsx")

    print("Generating synthetic budget data...")
    budget_df = generate_budget(seed=1)

    print("Generating synthetic actuals data...")
    actuals_df = generate_actuals(budget_df, seed=2)

    print("Calculating variances...")
    variance_df = calculate_variances(budget_df, actuals_df)

    write_variance_excel(variance_df, output_path)

    flagged_count = int(variance_df["is_significant"].sum())
    over_budget_df = variance_df[variance_df["variance"] > 0]
    total_over_budget_exposure = over_budget_df["variance"].sum()

    print("\n--- Variance Report Summary ---")
    print(f"Total line items analysed : {len(variance_df)}")
    print(f"Flagged lines (>{int(VARIANCE_THRESHOLD_PCT * 100)}% variance): {flagged_count}")
    print(f"Total over-budget exposure: £{total_over_budget_exposure:,.2f}")

    over_count = int((variance_df["variance_pct"] > VARIANCE_THRESHOLD_PCT).sum())
    under_count = int((variance_df["variance_pct"] < -VARIANCE_THRESHOLD_PCT).sum())
    on_track_count = int(len(variance_df) - over_count - under_count)

    print(f"\nBreakdown of flagged lines:")
    print(f"  Over budget  : {over_count}")
    print(f"  Under budget : {under_count}")
    print(f"  On track     : {on_track_count}")

    top_overspend = (
        variance_df[variance_df["variance"] > 0]
        .nlargest(3, "variance")[["cost_centre", "gl_code", "variance", "variance_pct"]]
        .copy()
    )
    top_overspend["variance_pct"] = (top_overspend["variance_pct"] * 100).round(1)
    top_overspend.columns = ["Cost Centre", "GL Code", "Variance (£)", "Variance (%)"]

    print("\nTop 3 overspend lines:")
    print(top_overspend.to_string(index=False))