# Automated Budget vs. Actual Variance Report Generator

## Business Context

Every month, the Finance team was required to produce management accounts commentary covering eight cost centres across the business. The process centred on a manually built Excel pivot table: an analyst would download the actuals export from the ERP system, open the approved budget file, copy both into a master workbook, build pivot tables by GL code and cost centre, calculate variance and variance percentage columns by hand, then write free-text commentary for every line that looked material. The finished report was saved as a static PDF and emailed to budget holders.

End-to-end, this consumed approximately **four hours of analyst time per month** — time that could not be used for actual analysis, forecasting, or business partnering. The commentary was also inconsistent: the same £50k adverse variance might be described differently each month depending on who ran the report, making trend-spotting across periods harder than it needed to be. There was no audit trail linking a commentary string back to the underlying numbers that triggered it, and the 10% materiality threshold lived only in the analyst's memory.

---

## What Was Automated

A Python script now handles the entire production step of the variance report:

1. **Ingestion** — The script reads two CSV files: the approved annual budget (broken down by cost centre and GL code) and the month-end actuals export from the ERP. No manual copy-paste, no open workbooks.

2. **Variance calculation** — For every combination of cost centre and GL code present in either file, the script calculates:
   - Absolute variance (Actual minus Budget)
   - Variance as a percentage of budget
   - Favourable / Adverse flag

3. **Threshold flagging** — Any line where the absolute variance percentage exceeds the configurable materiality threshold (default 10%, set via environment variable) is marked as requiring commentary.

4. **Plain-English commentary generation** — For every flagged line, the script produces a structured commentary string using f-string templates. For example:

   > *"Cost Centre: Marketing | GL: 7200 Advertising | Actual: £84,200 | Budget: £70,000 | Variance: £14,200 ADV (20.3%) — Actual spend exceeded budget by 20.3%. Review required."*

   The commentary follows a fixed schema, making it machine-readable and auditable: the same numbers always produce the same string.

5. **Output** — The script writes a formatted Excel workbook with conditional formatting applied (red fill for adverse variances above threshold, green for favourable) and a separate commentary sheet. Optionally, the workbook is saved directly to the shared finance drive path and a summary CSV is written for downstream ingestion by reporting tools.

The analyst's role shifts from *producing* the variance commentary to *reviewing and contextualising* it — adding the business reason behind the number, not calculating the number itself.

---

## Technical Approach

- **`pandas` `groupby` and `merge`** — Budget and actuals DataFrames are loaded and merged on a composite key of `cost_centre` and `gl_code`. A left join ensures budget lines with zero actuals are retained and flagged as underspend. `groupby` aggregates multi-line ERP exports to a single row per GL code before the merge.

- **Threshold filtering** — After calculating `variance_pct = (actual - budget) / budget.abs()`, a boolean mask `df['flagged'] = df['variance_pct'].abs() > threshold` isolates material lines. The threshold value is read from the environment variable `VARIANCE_THRESHOLD` at runtime, defaulting to `0.10` if not set, so Finance can adjust materiality without touching the codebase.

- **f-string commentary templates** — A `generate_commentary()` function accepts a row of the flagged DataFrame and returns a formatted string. Direction (Favourable/Adverse) is derived from the sign of the variance. Templates are stored as constants at the top of the script, making them easy to update centrally.

- **`openpyxl` conditional formatting** — After `pandas` writes the base workbook via `ExcelWriter`, an `openpyxl` post-processing step applies `PatternFill` rules: red for adverse variances exceeding threshold, amber for adverse within threshold, green for favourable. Column widths are auto-fitted and header rows are frozen for readability.

- **CSV-to-Excel pipeline** — The full pipeline is orchestrated in a single `main()` function: read CSVs → merge → calculate → flag → generate commentary → write Excel → write summary CSV. Each step is a discrete function, making unit testing straightforward and individual steps reusable in other reports.

---

## Outcome

| Metric | Before | After |
|---|---|---|
| Time to produce variance report | ~4 hours | ~15 minutes |
| Commentary consistency | Variable, analyst-dependent | Standardised, template-driven |
| Materiality threshold | Informal, in analyst's memory | Configurable via `.env`, version-controlled |
| Audit trail | None (narrative in PDF) | Every commentary string traceable to source row |
| Error risk | Manual formula errors in Excel | Validated, tested Python functions |

The 15 minutes remaining is the analyst's review time — reading the output, adding the *business context* behind flagged lines (e.g. "advertising overspend relates to the Q3 campaign brought forward from Q4"), and signing off. That work requires human judgement and cannot be automated. Everything upstream of it now can be.

The threshold being environment-variable-driven means that when the CFO wants to see everything above 5% for a board pack versus the usual 10% for internal review, the analyst changes one line in the `.env` file, re-runs the script, and has a second cut of the report in under a minute.

---

## Cost Saving

**Formula:** `3.75 hours saved × blended analyst hourly rate × 12 months`

Using a conservative blended rate of **£35/hour** for a mid-level finance analyst:

```
3.75 hours × £35 × 12 = £1,575 per year
```

At a senior analyst rate of **£50/hour**:

```
3.75 hours × £50 × 12 = £2,250 per year
```

This is the direct labour saving on a single report. The secondary value — consistent commentary enabling faster management review, earlier issue identification, and a reusable codebase that can be adapted to other monthly reports — is harder to quantify but compounds over time. If the same pipeline is extended to cover three additional monthly reporting packs (which use the same budget/actuals CSV structure), the saving scales proportionally without rebuilding anything.

---

## Interviewer Talking Points

- **"The output is more trustworthy than the manual process, not just faster."** Because the commentary is generated deterministically from the source data, a manager reviewing the report can trace any flagged line back to the exact numbers that triggered it. There is no ambiguity about whether the analyst used this month's budget file or last month's. Auditability is a byproduct of automation, not an extra step.

- **"I deliberately kept the threshold outside the code because the business question and the technical implementation are separate concerns."** Finance owns the materiality judgement — 10% is their policy, not mine. By reading it from an environment variable, I made it trivial for a non-technical stakeholder to change it without asking for a code deployment. That boundary between "what the business decides" and "what the code executes" is something I try to design explicitly, because it determines who can maintain the tool long-term.