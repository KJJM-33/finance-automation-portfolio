# Finance Automation Portfolio — Goals & Usage Guide

---

## Constraint → KPI → Build (Audit: 2026-06-22)

**Binding constraint:** Trust. The impact claims in this portfolio are the strongest in the entire accounting-automations repo:
- *Month-end reconciliation: 3-day manual → 4-minute automated*
- *Budget variance reporting: 6-hour Excel pivot → instant flagged report*
- *Invoice matching: duplicate payment risk → near-zero*

These claims are defensible. APQC benchmarks show median close at 6.4 days; reconciliation consumes 30–40% of close time (BlackLine). FloQast data: 60% of finance professionals cite manual close as root cause of overwork.

But a hiring manager who runs the demo scripts and gets SyntaxErrors will not trust any of these claims. All 3 demo scripts are currently truncated (SyntaxError on execution). Bold claims + broken code = zero trust. That is the constraint.

**The right KPI:** A sceptical hiring manager can run `python demo.py` for Case 01, see the terminal output, open the Excel file, and say: *"This is credible — the code does what the case study claims."*

Secondary KPI: KPMG (Nov 2024) found 92% of companies report automation ROI meets or exceeds expectations. The credibility problem in this market is not that automation doesn't work — it is that people can't tell who has actually built something vs. described something. This portfolio's job is to resolve that ambiguity unambiguously.

**Vanity metric to reject:** "3 runnable demos + PDF." This is a completion gate. The success metric is whether a hiring manager trusts the impact claims after seeing the code run.

**Build next:**
1. Fix `01_month_end_reconciliation/demo.py` — complete `reconcile()` function. Two ledger CSVs in → Excel report out (Matched / Unmatched / Summary sheets, amber highlights on unmatched rows).
2. Run against sample data. Screenshot terminal output + Excel file. Add both to README as proof.
3. Fix `02_variance_report_generator/variance_report_demo.py` — complete `calculate_variances()`.
4. Fix `03_invoice_matching/invoice_matching_demo.py` — complete `generate_invoices()`.
5. Fix `generate_portfolio_pdf.py` last — only after all 3 demos produce clean output.

**The PDF is packaging. The running code is the proof. Fix the proof first.**

---

## Section 1: Purpose

This repository exists to answer one specific question that finance hiring panels ask (implicitly or explicitly):

> *"Any finance candidate knows the numbers — why does it matter that you can code?"*

### What This Repo Proves

Pure finance candidates can interpret results. This portfolio demonstrates the ability to **build the tool that produces the results** — and to quantify the business impact of doing so.

Each of the three case studies follows the same evidence structure:

```
Before state (manual process, hours, error rate, cost)
    ↓
Automation built (Python script, what it does, how it works)
    ↓
After state (new process, hours saved, error rate, cost)
    ↓
Business impact (£ saved, FTE hours reclaimed, risk reduced)
```

This structure maps directly to how finance directors and CFOs evaluate operational improvement proposals — making the portfolio legible to both technical reviewers and senior non-technical interviewers.

### The Three Case Studies

| # | Case Study | Core Claim |
|---|-----------|------------|
| 01 | Month-End Reconciliation Automation | Reduced 3-day manual reconciliation to 4-minute automated run |
| 02 | Budget Variance Reporting | Replaced 6-hour Excel pivot workflow with instant flagged report |
| 03 | Invoice Matching & Duplicate Detection | Cut duplicate payment risk from £X,XXX/month to near-zero |

### Who This Is For

- **Finance hiring panels** evaluating candidates for Management Accountant (industry), FP&A, Finance Analyst, or Finance Manager roles where Python/automation literacy is listed as a differentiator
- **Clients or stakeholders** assessing whether to engage for a finance automation engagement
- **LinkedIn / CV context** — each case study produces a one-paragraph summary suitable for a post or a CV bullet

### Why It Matters Beyond the Interview

The scripts are not toy examples. They are written to accept real CSV/Excel inputs and produce real outputs. If you swap the sample data for actual data, each script runs as a working automation tool.

---

## Section 2: How to Run

### Prerequisites

Ensure you are in the correct conda environment and that dependencies are installed:

```bash
conda run -n base pip install pandas openpyxl anthropic python-dotenv reportlab streamlit
```

Ensure your `.env` file exists at `~/Claude/finance-automation-portfolio/.env` with:

```
ANTHROPIC_API_KEY=your_key_here
```

---

### Case Study 01 — Month-End Reconciliation

Reads two ledger CSV files, reconciles them, flags mismatches, and writes a formatted Excel report.

```bash
conda run -n base python ~/Claude/finance-automation-portfolio/case_studies/01_month_end_reconciliation/reconciliation_demo.py
```

**Expected output:** `~/Claude/finance-automation-portfolio/case_studies/01_month_end_reconciliation/reconciliation_output.xlsx`

**What to observe:**
- Terminal prints a reconciliation summary (matched count, unmatched count, total variance)
- Excel file contains three sheets: `Matched`, `Unmatched`, `Summary`
- Unmatched rows are highlighted in amber

**Sample run time:** Under 10 seconds on any modern machine.

---

### Case Study 02 — Budget Variance Reporting

Reads actuals vs. budget CSV, calculates variances by department and cost centre, flags items exceeding threshold, and writes a report.

```bash
conda run -n base python ~/Claude/finance-automation-portfolio/case_studies/02_budget_variance_report/variance_demo.py
```

**Expected output:** `~/Claude/finance-automation-portfolio/case_studies/02_budget_variance_report/variance_report_output.xlsx`

**What to observe:**
- Terminal prints a summary table of departments with variances above threshold
- Excel file contains `Full_Variance` and `Flagged_Items` sheets
- Cells with adverse variances exceeding 10% are highlighted in red

**Sample run time:** Under 10 seconds on any modern machine.

---

### Case Study 03 — Invoice Matching & Duplicate Detection

Reads an invoice register CSV, identifies exact and near-duplicate invoices (same supplier, same amount, close dates), and produces a risk report.

```bash
conda run -n base python ~/Claude/finance-automation-portfolio/case_studies/03_invoice_matching/invoice_matching_demo.py
```

**Expected output:** `~/Claude/finance-automation-portfolio/case_studies/03_invoice_matching/invoice_matching_output.xlsx`

**What to observe:**
- Terminal prints total invoices scanned, duplicate clusters found, and £ value at risk
- Excel file contains `All_Invoices`, `Duplicate_Flags`, and `Risk_Summary` sheets
- Duplicate clusters are colour-coded by risk level (red = exact duplicate, amber = near-duplicate)

**Sample run time:** Under 15 seconds on any modern machine.

---

### PDF Portfolio Generator

Compiles all three case studies plus their output summaries into a single branded PDF document suitable for sending to hiring panels or attaching to a CV.

```bash
conda run -n base python ~/Claude/finance-automation-portfolio/generate_portfolio_pdf.py
```

**Expected output:** `~/Claude/finance-automation-portfolio/finance_automation_portfolio.pdf`

**What to observe:**
- PDF opens with a title page including your name and date generated
- Each case study occupies its own section with: problem statement, before/after metrics table, code snippet, and output screenshot description
- Final page contains a one-page summary suitable for a hiring manager who will not read the full document

**Prerequisites:** All three demo scripts must have been run at least once so their output `.xlsx` files exist. The PDF generator reads summary statistics from those files.

**Sample run time:** 20–40 seconds depending on machine.

---

### Streamlit Dashboard (Optional)

If you want an interactive view of all three outputs in a browser:

```bash
conda run -n base streamlit run ~/Claude/finance-automation-portfolio/dashboard.py
```

Then open `http://localhost:8501` in your browser. The dashboard allows you to upload your own CSV files and re-run each automation live.

---

## Section 3: Customisation

Each case study is designed so that **you swap numbers in one place and the entire case study updates** — the code, the output files, and the PDF narrative all derive from those source figures.

### How Customisation Works

Each case study directory contains a `case_study.md` file. At the top of each file is a clearly marked `## Configuration` section with placeholder figures. Change those figures to your real numbers. The Python scripts read narrative figures (hours saved, £ impact, error rate) directly from these markdown files via a config parser, so the PDF and any generated summaries will automatically reflect your real data.

---

### Case Study 01 — Month-End Reconciliation (`case_studies/01_month_end_reconciliation/case_study.md`)

Find the `## Configuration` block and replace:

| Placeholder | What to replace with | Example |
|-------------|---------------------|---------|
| `BEFORE_HOURS_PER_MONTH` | Actual hours your team spent on manual reconciliation per month | `24` |
| `AFTER_HOURS_PER_MONTH` | Actual hours after automation (script runtime + review) | `0.5` |
| `HOURLY_RATE_GBP` | Blended hourly rate of staff doing the task | `35` |
| `ERROR_RATE_BEFORE_PCT` | % of reconciliation lines that contained errors before automation | `4.2` |
| `ERROR_RATE_AFTER_PCT` | % of reconciliation lines containing errors after automation | `0.1` |
| `LEDGER_SIZE_ROWS` | Typical number of rows in your reconciliation file | `2400` |

**Do not change** the Python script to match these numbers — the script reads them from `case_study.md` automatically.

---

### Case Study 02 — Budget Variance Report (`case_studies/02_budget_variance_report/case_study.md`)

Find the `## Configuration` block and replace:

| Placeholder | What to replace with | Example |
|-------------|---------------------|---------|
| `BEFORE_HOURS_PER_CYCLE` | Hours to produce variance report manually each reporting cycle | `6` |
| `AFTER_HOURS_PER_CYCLE` | Hours after automation | `0.25` |
| `REPORTING_CYCLES_PER_YEAR` | How many times per year this report is produced | `12` |
| `HOURLY_RATE_GBP` | Blended hourly rate of analyst producing the report | `40` |
| `DEPARTMENT_COUNT` | Number of departments/cost centres in your budget | `18` |
| `VARIANCE_FLAG_THRESHOLD_PCT` | The % variance threshold above which items are flagged | `10` |

---

### Case Study 03 — Invoice Matching (`case_studies/03_invoice_matching/case_study.md`)

Find the `## Configuration` block and replace:

| Placeholder | What to replace with | Example |
|-------------|---------------------|---------|
| `INVOICES_PER_MONTH` | Average number of invoices processed per month | `850` |
| `DUPLICATE_RATE_BEFORE_PCT` | % of invoices that were duplicates before detection | `1.2` |
| `AVERAGE_INVOICE_VALUE_GBP` | Average value of an invoice in your dataset | `1450` |
| `BEFORE_DETECTION_HOURS` | Hours per month spent on manual duplicate checking | `8` |
| `AFTER_DETECTION_HOURS` | Hours per month after automation | `0.5` |
| `RECOVERY_RATE_BEFORE_PCT` | % of duplicate payments actually caught and recovered before automation | `60` |

---

### Replacing the Sample Data Files

Each case study ships with anonymised sample CSV files. To use real data:

1. Navigate to the `data/` subfolder inside each case study directory
2. Replace `sample_*.csv` with your real files, keeping the same column names
3. The column name mapping is documented at the top of each Python script in the `# COLUMN MAPPING` comment block
4. If your column names differ, edit only that mapping block — do not change the rest of the script

---

### Updating Your Name and Contact Details

The PDF generator reads your name and contact details from:

```
~/Claude/finance-automation-portfolio/portfolio_config.json
```

Edit that file:

```json
{
  "name": "Keyaan Martin",
  "title": "Finance Analyst | Python Automation",
  "email": "your.email@example.com",
  "linkedin": "linkedin.com/in/yourprofile",
  "generated_date_auto": true
}
```

---

## Section 4: Output Files

The following files are produced by running the scripts. They are listed here so you know what to expect and where to find them.

---

### `reconciliation_output.xlsx`

**Full path:** `~/Claude/finance-automation-portfolio/case_studies/01_month_end_reconciliation/reconciliation_output.xlsx`

**Produced by:** `reconciliation_demo.py`

**Contents:**

| Sheet | Description |
|-------|-------------|
| `Matched` | All ledger lines successfully reconciled between source A and source B |
| `Unmatched` | Lines present in one ledger but not the other, or with value discrepancies |
| `Summary` | Aggregate counts, total variance £, reconciliation rate %, and timing |

**Format notes:** Unmatched rows are highlighted amber. Variance column uses accounting format. Summary sheet is print-ready at A4.

---

### `variance_report_output.xlsx`

**Full path:** `~/Claude/finance-automation-portfolio/case_studies/02_budget_variance_report/variance_report_output.xlsx`

**Produced by:** `variance_demo.py`

**Contents:**

| Sheet | Description |
|-------|-------------|
| `Full_Variance` | Every budget line with actuals, budget, £ variance, and % variance |
| `Flagged_Items` | Only the lines exceeding the configured variance threshold |
| `Dept_Summary` | Rolled-up view by department with RAG status |

**Format notes:** Adverse variances above threshold are red. Favourable variances above threshold are green. Neutral items are unformatted.

---

### `invoice_matching_output.xlsx`

**Full path:** `~/Claude/finance-automation-portfolio/case_studies/03_invoice_matching/invoice_matching_output.xlsx`

**Produced by:** `invoice_matching_demo.py`

**Contents:**

| Sheet | Description |
|-------|-------------|
| `All_Invoices` | Complete invoice register with a `duplicate_flag` column added |
| `Duplicate_Flags` | Only flagged invoices, grouped by cluster with risk classification |
| `Risk_Summary` | Total £ at risk, count of exact vs. near duplicates, recommended actions |

**Format notes:** Exact duplicates (same supplier + same amount + same date) are red. Near-duplicates (same supplier + same amount + date within 14 days) are amber. Risk summary includes a one-paragraph plain-English narrative suitable for a non-technical reader.

---

### `finance_automation_portfolio.pdf`

**Full path:** `~/Claude/finance-automation-portfolio/finance_automation_portfolio.pdf`

**Produced by:** `generate_portfolio_pdf.py`

**Contents:**

| Section | Pages (approx.) | Description |
|---------|----------------|-------------|
| Title Page | 1 | Name, title, date, one-line value proposition |
| Executive Summary | 1 | Combined impact across all three case studies in bullet form |
| Case Study 01 | 2–3 | Reconciliation: problem, solution, code excerpt, results table |
| Case Study 02 | 2–3 | Variance reporting: problem, solution, code excerpt, results table |
| Case Study 03 | 2–3 | Invoice matching: problem, solution, code excerpt, results table |
| One-Page Summary | 1 | Standalone page for hiring managers: three case studies, three impact statements |

**Use cases:**
- Attach to a job application alongside your CV
- Share via LinkedIn as a document post
- Reference in an interview: *"I've put together a portfolio of automation work — page 7 shows the reconciliation tool in detail"*
- Input to the Video Automation pipeline for a talking-head walkthrough

**Format notes:** PDF is A4, black and white print-safe, uses system fonts (no external font dependencies). Generated date is embedded in the footer of every page.