# Month-End Bank Reconciliation Automation

## Business Context

A finance team managing three bank accounts — a main operating account, a payroll account, and a petty cash account — faced a painful month-end ritual. At the close of every period, an analyst would manually pull bank CSV exports from the online banking portal and compare them line by line against the General Ledger export from the ERP system. With combined transaction volumes across all three accounts running into the hundreds of rows, this copy-paste-and-eyeball process consumed **6 hours every single month-end**. The analyst would open both files side by side, search for matching amounts, check dates manually, and highlight discrepancies — a process almost designed to introduce the very errors it was meant to catch. Transposition mistakes (e.g. reading £1,245.60 as £1,254.60) were a recurring issue that sometimes only surfaced during external audit.

---

## What Was Automated

A Python script replaced the manual reconciliation workflow end to end:

1. **Ingestion** — The script reads the bank CSV export and the GL CSV export directly from a designated folder, normalising column names and data types on load.
2. **Fuzzy matching** — Each bank transaction is matched against GL entries using three criteria simultaneously: amount within a £0.01 tolerance, transaction date within a ±2 calendar day window (to handle posting delays and weekends), and partial match on the reference/description field.
3. **Confidence scoring** — Each matched pair receives a confidence score (0–100) reflecting how closely the three fields align. An exact amount + same date + identical reference scores 100; a match that relied on the full 2-day date window and only a partial reference match scores lower.
4. **Output** — The script writes two output files: `matched_pairs.csv` containing every reconciled transaction with its confidence score, and `unmatched_items.csv` flagging anything that could not be paired — the items that actually need a human decision.

The analyst's job becomes reviewing the unmatched items file and spot-checking any matched pairs with confidence scores below a configurable threshold. Everything else is done.

---

## Technical Approach

- **pandas merge** on rounded amount (`round(amount, 2)`) and a date-key derived from expanding each GL date into a 5-row window (date −2 through date +2), enabling a straightforward left-merge to find candidate matches within the tolerance window
- **Date tolerance window** of ±2 calendar days applied by exploding the GL DataFrame on date offsets before the merge, then deduplicating on the best confidence score where multiple GL rows match a single bank row
- **Amount tolerance of £0.01** implemented by rounding both sides to 2 decimal places before merging — avoiding floating-point comparison issues entirely
- **Reference field scoring** using `rapidfuzz.fuzz.token_sort_ratio` to produce a 0–100 similarity score between bank narrative and GL description, weighted at 40% of the overall confidence score (amount match weighted 40%, date proximity weighted 20%)
- **Confidence score column** on every matched row, calculated as a weighted sum: `conf = (amount_score * 0.4) + (ref_score * 0.4) + (date_score * 0.2)`, where date_score decays linearly from 100 (same day) to 0 (beyond 2 days)
- **Threshold flag column** marking any matched pair below a configurable `MIN_CONFIDENCE` (default 75) as `REVIEW_REQUIRED` so the analyst has a clear action queue

---

## Outcome

| Metric | Before | After |
|---|---|---|
| Time per month-end | 6 hours | 25 minutes |
| Transposition errors | Recurring (caught in audit) | Eliminated — amounts matched programmatically |
| Audit trail | Highlighter on a spreadsheet | Timestamped CSV with confidence scores per row |
| Analyst involvement | 6 hours of mechanical matching | 25 minutes reviewing flagged exceptions only |

**Annual time saving:** 5.75 hours × analyst hourly rate × 12 months = annual saving

At a mid-level finance analyst rate of £35/hour (approximate UK benchmark), that is **5.75 × £35 × 12 = £2,415 per year** — from a script that took one afternoon to build. At a senior analyst rate of £55/hour the saving reaches **£3,795/year**. Neither figure accounts for the cost of errors that previously reached audit.

The output files also serve as a built-in audit trail. Every matched pair is documented with its confidence score, the specific bank row and GL row that were paired, and the timestamp of the reconciliation run. External auditors can inspect the logic rather than trust a highlighted spreadsheet.

---

## Interviewer Talking Points

- "The analyst was spending six hours a month doing something a computer is strictly better at — comparing numbers within a tolerance. I rebuilt it in Python over an afternoon: the script matches on amount, date window, and reference field simultaneously, scores each match, and surfaces only the exceptions that genuinely need a human. Month-end went from six hours to twenty-five minutes, and transposition errors dropped to zero because no human is reading across rows anymore."

- "What I find most useful to mention is the confidence score — every matched pair gets a 0-to-100 score based on how closely the three fields aligned. That means the analyst has a ranked exception queue rather than a binary matched/unmatched split, and the auditors have a documented basis for every reconciliation decision rather than a spreadsheet with some cells highlighted."