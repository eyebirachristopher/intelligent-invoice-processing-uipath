@echo off
cd /d "%~dp0"
echo Resetting demo data for IntelligentInvoiceProcessing...
echo Running from: %cd%
echo.
echo Files found in Tests:
dir /b "Tests" 2>nul
echo.
set "TEMPLATE="
if exist "Tests\InvoiceRegister_template.xlsx" set "TEMPLATE=Tests\InvoiceRegister_template.xlsx"
if not defined TEMPLATE if exist "Tests\InvoiceRegister_template.xlsx.xlsx" set "TEMPLATE=Tests\InvoiceRegister_template.xlsx.xlsx"
if not exist "Tests\SampleInvoices\INV_01_valid.pdf" (
  echo ERROR: Tests\SampleInvoices does not contain the sample invoices. Nothing was changed.
  pause
  exit /b 1
)
if not defined TEMPLATE (
  echo ERROR: no register template found in Tests. Nothing was changed.
  pause
  exit /b 1
)
echo Using register template: %TEMPLATE%
if not exist "Data\Input" mkdir "Data\Input"
if not exist "Data\Processed" mkdir "Data\Processed"
if not exist "Data\Review" mkdir "Data\Review"
if not exist "Data\Rejected" mkdir "Data\Rejected"
if not exist "Reports" mkdir "Reports"
del /q "Data\Input\*.pdf" 2>nul
del /q "Data\Processed\*.pdf" 2>nul
del /q "Data\Rejected\*.pdf" 2>nul
del /q "Data\Review\*.pdf" 2>nul
copy /y "Tests\SampleInvoices\*.pdf" "Data\Input\" >nul
copy /y "%TEMPLATE%" "Data\InvoiceRegister.xlsx" >nul
echo Done. The 7 sample invoices are back in Data\Input and the register is empty.
pause
