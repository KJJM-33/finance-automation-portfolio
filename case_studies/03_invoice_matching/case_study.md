# Automated Three-Way Invoice Matching: Fraud Risk Reduction and AP Efficiency

## Business Context

The accounts payable team was manually matching three separate document types — purchase orders (POs), goods received notes (GRNs), and supplier invoices — each exported from a different system as a standalone CSV file. Every week, a finance team member spent **approximately 3 hours** pulling these three exports, opening them side by side in Excel, and manually cross-referencing PO numbers, quantities, and amounts to confirm that each invoice was legitimate and fully supported by a corresponding PO and GRN.

Beyond the time cost, the process carried genuine financial risk. Because the matching was manual and the volume was high, **duplicate payments were occasionally slipping through** — supplier invoices submitted twice, or invoices that closely resembled a prior payment in amount and date. Without a systematic duplicate-detection step, these near-matches were easy to miss when working across three separate spreadsheets under time pressure. Duplicate payments in AP are a well-documented fraud vector and a routine audit finding; catching them requires exactly the kind of pattern-matching that manual review handles poorly at scale.

---

## What Was Automated

A Python script replaced the manual matching process end to end:

1. **Three CSV ingestion**: The script reads the three system exports — `purchase_orders.csv`, `goods_received.csv`, and `supplier_invoices.csv` — directly from their export folder.

2. **Three-way matching**: Records are merged on PO number, with amount tolerance applied (invoiced amount must fall within ±2% of the PO value), and date proximity enforced (GRN date must fall within 5 days of the invoice date). Any invoice that fails any one of these three conditions is flagged as an exception.

3. **Duplicate detection**: Before exceptions are surfaced, a separate duplicate-detection pass groups invoices by supplier name, amount (rounded to the nearest pound), and a rolling 30-day date window. Any group with more than one member is flagged as a potential duplicate payment and added to the exception report.

4. **Exception-only output**: Rather than producing a full matched ledger for human review, the script writes only the exceptions — unmatched invoices and suspected duplicates — to a single output CSV. Reviewers see only the rows that require a decision.

---

## Technical Approach

- **Three-way merge logic**: `pandas.merge()` joins invoices to POs on `po_number`, then joins the result to GRNs on the same key. A vectorised filter then applies the amount tolerance condition (`abs(invoice_amount - po_amount) / po_amount <= 0.02`) and the date proximity condition (`abs((grn_date - invoice_date).dt.days) <= 5`). Rows failing either condition drop into the exceptions frame.

- **Duplicate detection with `groupby` and size filter**: Invoices are grouped by `supplier_name`, `amount_bucket` (invoice amount rounded to nearest £1), and `date_window` (invoice date floored to a 30-day period using `pd.Grouper`). A `groupby().transform('size')` call attaches group size to every row; any row in a group of size ≥ 2 is flagged as a suspected duplicate without requiring a loop.

- **Exception-only output reducing review volume by ~90%**: In a typical week with 200–300 invoices, fewer than 20–30 require human attention after automated matching. The reviewer opens one CSV rather than reconciling three spreadsheets, and every row in that CSV is already annotated with its exception reason (`AMOUNT_MISMATCH`, `DATE_GAP`, `SUSPECTED_DUPLICATE`) so triage is immediate.

- **Runnable demo**: The accompanying `demo.py` generates synthetic PO, GRN, and invoice data — including seeded duplicates and deliberate mismatches — and runs the full pipeline, printing a summary and writing `matched_clean.csv` and `exceptions.csv` to the output folder.

---

## Outcome

| Metric | Before | After |
|---|---|---|
| Weekly matching time | ~3 hours | ~20 minutes |
| Time saving per week | — | ~2 hours 40 minutes |
| Annualised time saving | — | ~138 hours (~3.5 working weeks) |
| Duplicate near-matches caught in demo run | — | 6 suspected duplicates flagged from 250 synthetic invoices |
| Exception review volume | 100% of invoices | ~10% of invoices |

**Annual saving formula** (for interviewer context):

```
Hours saved = 2.67 hrs/week × 52 weeks = 138.8 hrs/year
Cost saving = 138.8 hrs × fully-loaded hourly rate
At £35/hr all-in: £4,858/year from time alone
Duplicate prevention: each avoided duplicate payment = 100% recovery of that invoice value
```

Even one avoided duplicate payment per quarter at an average invoice value of £2,000 adds **£8,000/year** in prevented leakage — making the risk-reduction case larger than the efficiency case.

---

## Interviewer Talking Points

- **Risk reduction framing, not just efficiency**: Most AP automation conversations start and end with "hours saved." This example leads with the fraud and audit risk angle — duplicate payments are a Top 10 internal audit finding across industries, and a systematic detection layer directly reduces that exposure. The automation doesn't just save time; it closes a control gap that existed in the manual process by design.

- **Exception-only output as a control philosophy decision**: Choosing to surface only exceptions — rather than a full matched register — reflects an understanding of how finance teams actually work under time pressure. A reviewer who sees 250 rows will scan; a reviewer who sees 18 annotated exceptions will act. The 90% volume reduction isn't just an efficiency number; it's a behavioural nudge that makes the control more likely to be effective in practice, which is the kind of thinking that distinguishes someone who understands finance operations from someone who only understands code.