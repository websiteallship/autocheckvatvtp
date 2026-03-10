"""Test script for extractor.py"""
from pathlib import Path
from extractor import extract_invoice

result = extract_invoice(Path("pdf_invoices/K25TAN1706672.pdf"))

print("=== RESULTS ===")
for k, v in result.items():
    print(f"  {k:15s} = [{v}]")

# Assertions
errors = []
tests = [
    ("serial", "1K25TAN"),
    ("number", "1706672"),
    ("date", "31/10/2025"),
    ("company", "CÔNG TY TNHH ALLSHIP"),
    ("tax_code", "0317877801"),
    ("amount", "30000"),
]

for field, expected in tests:
    actual = result[field]
    if actual != expected:
        errors.append(f"  FAIL {field}: expected [{expected}], got [{actual}]")
    else:
        print(f"  PASS {field}")

# Address partial match
if "25/1" not in result["address"]:
    errors.append(f"  FAIL address: expected contains '25/1', got [{result['address']}]")
else:
    print(f"  PASS address (contains '25/1')")

if errors:
    print("\n=== FAILURES ===")
    for e in errors:
        print(e)
else:
    print("\n=== ALL TESTS PASSED ===")
