# Architecture and Workflow Documentation

## Design principles

- **Native-first.** PDF Activities and regular expressions for extraction; Workbook activities for Excel. No paid dependencies.
- **Configuration-driven.** Paths, tolerances, date limits, required fields, allowed currencies and the invoice-number pattern live in `Config.xlsx`, read once by `Initialize.xaml` into a `Dictionary(Of String, String)`.
- **Safe by default.** Anything uncertain goes to human review. Nothing is auto-approved, and a failed invoice is always recorded and filed.
- **One place per responsibility.** Extraction, validation and file/register handling are separate workflows with explicit arguments.

## Run flow

```
Main
  Initialize ........ Config.xlsx -> Config dictionary
  load Suppliers.xlsx -> dtSuppliers
  load InvoiceRegister.xlsx -> dtRegister
  record run start time
  For each PDF in Data\Input (alphabetical)
    Try
      ExtractInvoiceData  -> fields
      ValidateInvoice     -> status, reason
      FinalizeInvoice     -> move file, add register row
    Catch
      status = FAILED, reason = error text
      FinalizeInvoice
    write dtRegister to Excel (after every invoice)
  GenerateReport -> Reports\ProcessingSummary_<timestamp>.txt
```

## Workflows

| Workflow | Purpose | Inputs | Outputs |
|----------|---------|--------|---------|
| `Main.xaml` | Orchestration, per-invoice Try Catch, register save | - | - |
| `Initialize.xaml` | Load settings from `Config.xlsx` | - | `out_Config` |
| `ExtractInvoiceData.xaml` | Read PDF text; extract ten fields with regex; normalise dates to `yyyy-MM-dd` and strip thousands separators from amounts | `in_FilePath` | `out_RawText`, `out_Fields` |
| `ValidateInvoice.xaml` | Rules 1-6; first Invoke Code runs rules 1-5, second runs the duplicate check | `in_Fields`, `in_Config`, `in_Suppliers`, `in_Register` | `out_Status`, `out_Reason` |
| `FinalizeInvoice.xaml` | Move the PDF by status (never overwrites; adds a timestamp on name clash); add the register row | `in_FilePath`, `in_Fields`, `in_Config`, `in_Status`, `in_Reason`, `in_Register` | `out_Destination` |
| `GenerateReport.xaml` | Count this run's rows (by timestamp) and write the summary | `in_Config`, `in_Register`, `in_RunStart` | `out_ReportPath` |

Mapping to the originally proposed modules: `GetInvoices` is the loop in `Main`; `CheckDuplicates` is rule 6 in `ValidateInvoice`; `ProcessInvoice` and `HandleExceptions` are `FinalizeInvoice` plus the Catch in `Main`. They were merged to avoid unnecessary fragmentation.

## Key technical decisions

- **Invoke Code with explicit arguments** for the rules and extraction. The VB.NET is easier to read and test than long chains of activities. Invoke Code cannot see the workflow's own arguments, so each box has its own argument table.
- **`Decimal` for money**, parsed with the invariant culture, so rounding and regional formats cannot corrupt totals.
- **Dates normalised at extraction** to `yyyy-MM-dd`; an unrecognised date is kept as text and fails validation, so it is rejected, not guessed.
- **Status severity only increases** within `ValidateInvoice`, so a later, milder rule cannot downgrade `REJECTED`.
- **Duplicate key** is supplier name + invoice number, checked against `PROCESSED` and `REVIEW` rows only, so a rejected invoice can be corrected and resubmitted.
- **Register saved after every invoice**, outside the Try, so records survive a mid-run failure.
- **Report counts only the current run** using the `ProcessedAt` timestamp against the recorded run start.
- **Files are moved, never deleted or overwritten.**

## Register columns

`ProcessedAt, FileName, InvoiceNumber, SupplierName, TaxID, InvoiceDate, DueDate, Subtotal, TaxAmount, TotalAmount, Currency, PONumber, Status, Reason`

## Configuration (`Config.xlsx`, sheet `Settings`)

`InputFolder, ProcessedFolder, RejectedFolder, ReviewFolder, ReportsFolder, LogsFolder, RegisterFilePath, SupplierReferenceFile, AmountTolerance, MaxInvoiceAgeDays, MaxFutureDays, MinTextLength, UseOcrFallback, RequiredFields, AllowedCurrencies, InvoiceNumberPattern`

`MinTextLength`, `UseOcrFallback`, `AllowedCurrencies`, `InvoiceNumberPattern` and `LogsFolder` are defined for future use and are not applied by the current workflows.
