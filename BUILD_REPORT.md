# Build Report: Finance Intelligence Automation Portfolio
_Generated 2026-06-09 22:12 · Updated 2026-06-24 (current working state after fixes)_

## What Was Built
A 3-case-study portfolio demonstrating Python automation wins in corporate finance. Each case study includes a markdown writeup with business impact metrics and a corresponding demo script showing the technical implementation. The portfolio is designed to showcase technical depth (automation, data processing, reconciliation logic) that differentiates a candidate from pure finance backgrounds.

**Three concrete examples:**
1. **Month-End Reconciliation** — Automated GL-to-bank matching; reduces manual reconciliation from 8 hours to 15 minutes (~97% time saving).
2. **Variance Report Generator** — Automated monthly P&L variance analysis; eliminates Excel pivot table manual work; enables real-time dashboarding.
3. **Invoice Matching** — 3-way invoice matching (PO/receipt/invoice) with duplicate detection; reduces AP processing time and catches discrepancies automatically.

## Files Created
- `requirements.txt` — Python dependencies (pandas, fpdf2, etc.)
- `.env.example` — Config template (hourly rate, GL thresholds, etc.)
- `GOALS.md` — Project objectives and success criteria
- `case_studies/01_month_end_reconciliation/{case_study.md, reconciliation_demo.py}`
- `case_studies/02_variance_report_generator/{case_study.md, variance_report_demo.py}`
- `case_studies/03_invoice_matching/{case_study.md, invoice_matching_demo.py}`
- `portfolio_summary.md` — Executive overview
- `generate_portfolio_pdf.py` — PDF export tool for case studies
- `README.md` — Setup and usage instructions

## Current State (verified 2026-06-24)
**All scripts run end-to-end with no errors.** Verified via:
```bash
python case_studies/01_month_end_reconciliation/reconciliation_demo.py   # → reconciliation_output.xlsx
python case_studies/02_variance_report_generator/variance_report_demo.py # → variance_report_output.xlsx
python case_studies/03_invoice_matching/invoice_matching_demo.py         # → invoice_matching_output.xlsx
python generate_portfolio_pdf.py                                         # → portfolio.pdf (~23.8 KB)
```

Outputs produced:
- `case_studies/01_month_end_reconciliation/reconciliation_output.xlsx`
- `case_studies/02_variance_report_generator/variance_report_output.xlsx`
- `case_studies/03_invoice_matching/invoice_matching_output.xlsx`
- `portfolio.pdf`

## Issues Resolved
All previously-flagged truncation issues are now fixed:
- `reconciliation_demo.py` — `reconcile()` implemented; runs clean.
- `variance_report_demo.py` — `calculate_variances()` implemented; runs clean.
- `invoice_matching_demo.py` — `generate_invoices()` completed. Additional bug fixed (2026-06-24): a `pd.NaT` value passed the `isinstance(value, datetime)` check then crashed on `.strftime`; added a `pd.isna` guard before the date format step.
- `generate_portfolio_pdf.py` — PDF generation logic completed; produces `portfolio.pdf` without errors.

## Manual Steps (for live use)
1. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and set ANALYST_HOURLY_RATE_GBP, GL_TOLERANCE_THRESHOLD, etc. with real figures
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Replace synthetic data** — Update each demo's `generate_*()` calls with real `pd.read_csv()` pointing to actual GL exports and AP files before live use.
4. **Font fix (if needed)** — If PDF generation fails on font lookup, install `dejavu-fonts` or edit `generate_portfolio_pdf.py` to use a built-in font.
