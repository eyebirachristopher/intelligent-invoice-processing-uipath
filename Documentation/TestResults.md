# Test Results

**Project:** Intelligent Invoice Processing (UiPath Studio, VB.NET)
**Test date:** 2026-12-07
**Method:** each run starts from a clean state (`ResetDemo.bat`: sample invoices restored to `Data\Input`, empty register, empty result folders). The expected outcomes come from `Tests\ExpectedResults.xlsx`; the actual outcomes come from the Output log, the processing report and the destination folders of the same run.

## Results

| # | File | Scenario | Expected status | Expected folder | Actual status | Actual folder | Result |
|---|------|----------|-----------------|-----------------|---------------|---------------|--------|
| 1 | INV_01_valid.pdf | Completely valid invoice | PROCESSED | Processed | PROCESSED | Processed | PASS |
| 2 | INV_02_missing_supplier.pdf | Missing supplier name and tax ID | REVIEW | Review | REVIEW (Missing required field: SupplierName) | Review | PASS |
| 3 | INV_03_wrong_total.pdf | Subtotal + tax does not equal total | REVIEW | Review | REVIEW (expected 2580.00) | Review | PASS |
| 4 | INV_04_duplicate.pdf | Same supplier and invoice number as INV_01 | DUPLICATE | Rejected | DUPLICATE (duplicate of INV_01_valid.pdf) | Rejected | PASS |
| 5 | INV_05_invalid_date.pdf | Due date earlier than invoice date | REJECTED | Rejected | REJECTED (due date earlier than invoice date) | Rejected | PASS |
| 6 | INV_06_unreadable.pdf | Image-only scan, no extractable text | REVIEW | Review | REVIEW (eight required fields missing) | Review | PASS |
| 7 | INV_07_inconsistent_supplier.pdf | Correct supplier name, wrong tax ID | REVIEW | Review | REVIEW (tax ID does not match reference data) | Review | PASS |
| 8 | INV_08_corrupt.pdf | Corrupt file that cannot be opened (exception test) | FAILED | Rejected | FAILED (file not in PDF format or corrupted) | Rejected | PASS |

## Run summary produced for the 8-file run

| Measure | Value |
|---------|-------|
| Total invoices received | 8 |
| Successfully processed | 1 |
| Rejected | 1 |
| Requiring human review | 4 |
| Duplicates | 1 |
| Processing failures | 1 |

## Checks beyond the eight scenarios

| Check | Result |
|-------|--------|
| The run continues after an invoice fails (Try Catch per invoice) | PASS |
| `Data\Input` is empty after a run (no invoice left unhandled) | PASS |
| Every invoice, including failures, appears in the report with a status and reason | PASS |
| Report counts only the current run (rows stamped after the run start) | PASS |
| Register is reloaded at the start of a run (duplicates are detected across runs) | PASS |

## Known limitations

- **INV_06 (scanned invoice):** native PDF text extraction returns nothing, so the invoice is routed to human review. OCR is not implemented; routing to review is the safe outcome.
- **Human review** is file-based (`Data\Review` plus the reason in the register and report). UiPath Action Center is not used.
- **Layout coverage:** extraction patterns were written for the two generated layouts (labelled and semi-structured). Other invoice layouts would need new patterns or Document Understanding.
- **Debugger:** in Debug mode Studio pauses at the handled exception until Continue is clicked; Run mode does not pause.
