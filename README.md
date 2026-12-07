# Intelligent Invoice Processing (UiPath)

An unattended-style RPA workflow built in **UiPath Studio** (VB.NET) that takes PDF invoices from an input folder, extracts their data, validates it against business rules, detects duplicates, records every invoice in an Excel register, routes each file to the right folder, and produces a run summary. Invoices that cannot be processed safely are never auto-approved: they go to a human-review folder with the reason recorded.

> Portfolio project. All suppliers, invoices and tax IDs are fictional and were generated for testing.

## What it does

1. **Intake** – picks up every PDF in `Data\Input`, in alphabetical order.
2. **Extraction** – reads the PDF text and extracts ten fields (invoice number, supplier name, tax ID, invoice date, due date, subtotal, tax, total, currency, PO number) from two different invoice layouts.
3. **Validation** – applies six business rules (below).
4. **Duplicate detection** – compares supplier + invoice number with the Excel register, which persists between runs.
5. **Processing** – records every invoice in `Data\InvoiceRegister.xlsx` and moves the PDF to `Processed`, `Review` or `Rejected`.
6. **Exception handling** – a Try Catch around each invoice: a failure is logged, recorded as `FAILED` with the error text, filed in `Rejected`, and the run continues.
7. **Reporting** – writes a summary (`Reports\ProcessingSummary_<timestamp>.txt`) with totals and a line per invoice.

## Outcomes

| Condition | Status | Folder |
|-----------|--------|--------|
| All rules pass | `PROCESSED` | `Data\Processed` |
| Required field missing / nothing extractable | `REVIEW` | `Data\Review` |
| Subtotal + tax does not equal total (beyond tolerance) | `REVIEW` | `Data\Review` |
| Supplier not in reference data, or tax ID mismatch | `REVIEW` | `Data\Review` |
| Invalid amount, or impossible/unreasonable date | `REJECTED` | `Data\Rejected` |
| Same supplier + invoice number already registered | `DUPLICATE` | `Data\Rejected` |
| Unexpected error (for example a corrupt file) | `FAILED` | `Data\Rejected` |

## Validation rules (`ValidateInvoice.xaml`)

1. Every field in `RequiredFields` (from `Config.xlsx`) has a value.
2. Subtotal, tax and total are valid, non-negative numbers (`Decimal`, invariant culture).
3. Subtotal + tax equals total within `AmountTolerance`.
4. Invoice date and due date are real dates; invoice date is not older than `MaxInvoiceAgeDays` or more than `MaxFutureDays` ahead; due date is not earlier than invoice date.
5. Supplier name exists in `Suppliers.xlsx` and the tax ID matches the reference record.
6. Not a duplicate of an invoice already registered as `PROCESSED` or `REVIEW` (a `REJECTED` invoice can be resubmitted).

Status only moves towards the stricter outcome, so a mild rule can never downgrade a `REJECTED` verdict.

## Project structure

```
IntelligentInvoiceProcessing/
  Main.xaml                  Orchestrates the run (loop, Try Catch, register save)
  Config.xlsx                All settings (paths, tolerance, date limits, required fields)
  Workflows/
    Initialize.xaml          Reads Config.xlsx into a dictionary
    ExtractInvoiceData.xaml  Reads PDF text, extracts the ten fields with regex
    ValidateInvoice.xaml     Rules 1-6 (two Invoke Code activities)
    FinalizeInvoice.xaml     Moves the file and adds the register row
    GenerateReport.xaml      Writes the run summary
  Data/
    Input/ Processed/ Review/ Rejected/
    Reference/Suppliers.xlsx
    InvoiceRegister.xlsx
  Reports/                   Run summaries
  Tests/                     Sample invoices, expected results, generator script
  Documentation/             Architecture, test results, screenshots
  ResetDemo.bat              Restores the sample invoices and an empty register
```

See [`Documentation/Architecture.md`](Documentation/Architecture.md) for the design decisions and per-workflow documentation, and [`Documentation/TestResults.md`](Documentation/TestResults.md) for the test evidence.

## Technology

- UiPath Studio 2027.0.207 (Windows project, VB.NET)
- Packages: `UiPath.System.Activities`, `UiPath.Excel.Activities` (Workbook activities, no Excel installation required), `UiPath.PDF.Activities`
- Native-first: no Document Understanding, no paid add-ons

## How to run it

1. Open the project in UiPath Studio.
2. Run `ResetDemo.bat` from **Windows File Explorer** (it opens as text if you double-click it inside Studio). It puts the seven sample invoices in `Data\Input` and empties the register and result folders.
3. In Studio, open `Main.xaml` and choose **Run** (Debug mode pauses at handled exceptions until you click Continue).
4. Check the folders, `Data\InvoiceRegister.xlsx` and the newest file in `Reports`.

To test exception handling, put a corrupt PDF (for example `Tests\FailureTest\INV_08_corrupt.pdf`) in `Data\Input` before running.

## Test results

All seven scenarios from the brief, plus a corrupt-file test, produce the expected outcome. Details are in [`Documentation/TestResults.md`](Documentation/TestResults.md).

| File | Scenario | Result |
|------|----------|--------|
| INV_01_valid | Valid invoice | `PROCESSED` |
| INV_02_missing_supplier | Missing supplier information | `REVIEW` |
| INV_03_wrong_total | Incorrect total | `REVIEW` |
| INV_04_duplicate | Duplicate of INV_01 | `DUPLICATE` |
| INV_05_invalid_date | Due date before invoice date | `REJECTED` |
| INV_06_unreadable | Image-only scan | `REVIEW` |
| INV_07_inconsistent_supplier | Wrong tax ID | `REVIEW` |
| INV_08_corrupt | Corrupt PDF | `FAILED` |

## Screenshots

## Screenshots

### Main workflow
![Main workflow](Documentation/Screenshots/main-workflow.png)
![Main workflow](Documentation/Screenshots/main-workflow-2nd.png)

### Validation workflow
![ValidateInvoice workflow](Documentation/Screenshots/validate-invoice.png)

### Run output
![Run output](Documentation/Screenshots/output-log.png)

### Excel register after a run
![Register, first columns](Documentation/Screenshots/register.png)

## Known limitations

- **Scanned invoices** (`INV_06`) are not read; native text extraction returns nothing, so they go to human review. OCR is a possible extension.
- **Human review is file-based** (`Data\Review` plus the reason in the register). UiPath Action Center is not used.
- **Extraction** uses regular expressions written for two invoice layouts. Other layouts would need new patterns, or Document Understanding.
- The register is read fully into memory and rewritten after each invoice. This is fine for hundreds of invoices, not for very large volumes.
- Runs from Studio as an attended robot; it has not been deployed to Orchestrator.
