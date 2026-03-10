"""Test script for exporter.py"""
from pathlib import Path
from extractor import extract_invoice
from exporter import export_to_excel

# Extract from sample PDF
result = extract_invoice(Path("pdf_invoices/K25TAN1706672.pdf"))
output = Path("test_output.xlsx")

# Export
export_to_excel([result], output)
print(f"File created: {output} ({output.stat().st_size} bytes)")

# Verify
import openpyxl
wb = openpyxl.load_workbook(output)
ws = wb.active

assert ws.cell(1, 1).value == "STT", f"Header A1: {ws.cell(1, 1).value}"
assert ws.cell(1, 2).value == "Ký hiệu", f"Header B1: {ws.cell(1, 2).value}"
assert ws.cell(1, 11).value == "Thành tiền", f"Header K1: {ws.cell(1, 11).value}"
assert ws.cell(2, 1).value == 1, f"STT: {ws.cell(2, 1).value}"
assert ws.cell(2, 2).value == "1K25TAN", f"Serial: {ws.cell(2, 2).value}"
assert ws.cell(2, 11).value == 30000, f"Amount: {ws.cell(2, 11).value}"

print("PASS: Headers correct")
print("PASS: STT = 1")
print("PASS: Serial = 1K25TAN")
print("PASS: Amount = 30000 (int)")
print()
print("=== EXCEL TEST PASSED ===")

# Cleanup
output.unlink()
print("Cleaned up test file")
