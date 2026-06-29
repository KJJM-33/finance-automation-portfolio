# Finance Automation Portfolio — Keyaan Martin

Python automation applied to real finance workflows eliminates repetitive manual processing, reduces human error, and frees analysts to focus on high-value decision-making. The three case studies below demonstrate measurable efficiency gains achieved by building purpose-built automation tools on top of standard finance data pipelines.

---

## Automation Wins at a Glance

Assumes a blended analyst hourly rate of **£45/hr** for annual savings calculations.

| Case Study | Manual Time | Automated Time | Annual Saving Est. | Key Technique |
|---|---|---|---|---|
| Month-End Reconciliation | 6 hrs/month | 25 min/month | **£3,083/yr** | Fuzzy date-amount matching |
| Variance Report Generator | 4 hrs/month | 15 min/month | **£2,531/yr** | Threshold commentary engine |
| Invoice Matching | 3 hrs/week | 20 min/week | **£5,590/yr** | Three-way merge + duplicate detection |

> **Combined estimated annual saving: £11,204** across three workflows — before accounting for error-correction overhead eliminated downstream.

---

## Case Study Summaries

**1 · Month-End Reconciliation**
Bank statement rows matched against ERP ledger entries using fuzzy logic tolerant of date offsets (±2 days) and minor amount discrepancies (rounding, FX noise). Output: a flagged exceptions report replacing a six-hour manual trawl.

**2 · Variance Report Generator**
Budget vs. actuals pulled from Excel, deltas calculated per cost centre, and plain-English commentary auto-generated based on configurable threshold rules (e.g. >5% over = "Material overspend — investigate"). Narrative-ready draft delivered in 15 minutes instead of an afternoon.

**3 · Invoice Matching**
Purchase orders, goods-received notes, and supplier invoices joined in a three-way merge. Duplicate invoice detection via normalised vendor name + amount + date clustering catches double-payments before approval. Weekly processing time cut from 3 hours to 20 minutes.

---

## Technical Skills Demonstrated

- **pandas** — data wrangling, merges, groupby aggregations, pivot tables
- **openpyxl** — reading and writing formatted Excel workbooks with conditional styling
- **numpy** — vectorised calculations, tolerance-based comparisons
- **Fuzzy matching** — `rapidfuzz` / `thefuzz` for vendor name normalisation and string deduplication
- **Excel automation** — programmatic report generation preserving finance-team formatting standards
- **Data pipeline design** — modular, re-runnable scripts with structured logging and exception reporting
- **Threshold-driven commentary** — rules engine translating numeric deltas into human-readable narrative

---

## Why This Matters vs. Pure Finance Candidates

- **Scalability** — A manual process that takes 6 hours for 500 rows still takes 6 hours for 50,000 rows. An automated pipeline handles the same volume increase in seconds, with zero additional headcount.
- **Auditability** — Every transformation is logged and version-controlled in Git. A reviewer can trace exactly how each output figure was derived, satisfying audit requirements and making hand-offs frictionless.
- **Speed to insight** — Collapsing a four-hour reporting cycle to 15 minutes means variance analysis lands with the CFO on the morning of period close rather than two days later — when decisions can still be acted on.

---

## Repository & Contact

**GitHub:** [github.com/keyaanmartin/finance-automation-portfolio](https://github.com/keyaanmartin/finance-automation-portfolio)

**Email:** your.email@example.com

---

*All case studies include fully runnable Python source code. Figures calculated at £45/hr blended analyst rate; actual savings will vary by organisation.*