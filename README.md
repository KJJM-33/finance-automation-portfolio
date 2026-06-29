# Finance Automation Portfolio

## Purpose

This portfolio demonstrates concrete Python automation wins from Keyaan Martin's Finance Intelligence Automation project, providing numbers-backed evidence of technical capability that distinguishes a finance professional who can code from a pure finance candidate. Each case study follows a before → automation built → after → business impact structure, quantifying outcomes in pounds saved, hours reclaimed, or error-rate reductions. The demos are fully runnable so that hiring managers, clients, or collaborators can reproduce every result and inspect the underlying logic.

---

## Repo Structure

```
~/Claude/accounting-automations/finance-automation-portfolio/
├── README.md
├── requirements.txt
├── .env.example
├── case_studies/
│   ├── 01_month_end_reconciliation/
│   │   ├── case_study.md
│   │   └── demo.py
│   ├── 02_budget_variance_alerts/
│   │   ├── case_study.md
│   │   └── demo.py
│   └── 03_invoice_processing/
│       ├── case_study.md
│       └── demo.py
├── pdf_generator/
│   └── generate_portfolio_pdf.py
└── outputs/
    ├── reconciliation_report.csv
    ├── variance_alerts.csv
    ├── invoice_summary.csv
    └── finance_automation_portfolio.pdf
```

---

## Setup

```bash
conda run -n base pip install -r requirements.txt
```

Copy the environment template and populate it with your real values before running any demo:

```bash
cp .env.example .env
```

---

## Running the Demos

**Case Study 01 — Month-End Reconciliation**
```bash
conda run -n base python ~/Claude/accounting-automations/finance-automation-portfolio/case_studies/01_month_end_reconciliation/demo.py
```

**Case Study 02 — Budget Variance Alerts**
```bash
conda run -n base python ~/Claude/accounting-automations/finance-automation-portfolio/case_studies/02_budget_variance_alerts/demo.py
```

**Case Study 03 — Invoice Processing**
```bash
conda run -n base python ~/Claude/accounting-automations/finance-automation-portfolio/case_studies/03_invoice_processing/demo.py
```

**PDF Portfolio Generator**
```bash
conda run -n base python ~/Claude/accounting-automations/finance-automation-portfolio/pdf_generator/generate_portfolio_pdf.py
```

---

## Output Files

| Filename | What It Contains |
|---|---|
| `outputs/reconciliation_report.csv` | Matched and unmatched ledger rows with variance column and auto-classification of discrepancy type |
| `outputs/variance_alerts.csv` | Budget vs actuals comparison table with flagged lines exceeding the configured threshold, ranked by £ impact |
| `outputs/invoice_summary.csv` | Parsed invoice register with extracted fields, duplicate detection flags, and days-to-pay calculation |
| `outputs/finance_automation_portfolio.pdf` | Compiled PDF combining all three case study Markdown narratives and their output tables, ready to share |

---

## Customising with Real Numbers

- Open `.env.example` to see every configurable parameter (threshold percentages, date ranges, file paths, and your Anthropic API key) — copy it to `.env` and replace the placeholder values with your actual figures before running any script.
- Each `case_study.md` file contains clearly marked `<!-- REPLACE: ... -->` comment blocks where you insert your real before/after metrics, team size, system names, and £ impact numbers to make the narrative specific to your experience.
- The synthetic data generators inside each `demo.py` are controlled by seed constants and scaling factors defined at the top of the file; swap those constants for paths to your real CSV exports and the rest of the pipeline runs unchanged against production data.

---

## About

Created by Keyaan Martin as part of the Finance Intelligence Automation project — a technical edge portfolio demonstrating that modern finance professionals can build the tools, not just read the outputs.

## GitHub Topics

Suggested repository topics (set these on the GitHub repo once created):

`python` `finance` `accounting` `automation` `pandas` `reconciliation` `variance-analysis` `reporting` `pdf-generation`
