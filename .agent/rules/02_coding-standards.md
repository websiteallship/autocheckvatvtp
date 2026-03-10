# Coding Standards

## Python Style

- Python 3.11+, follow PEP 8
- Type hints on all function signatures
- Docstrings on all public functions/classes (Google style)
- Max function length: **30 lines**
- Max file length: **400 lines**
- No magic numbers — use named constants

## Naming Conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Variables | snake_case | `invoice_date` |
| Functions | snake_case verb | `extract_fields()` |
| Classes | PascalCase | `InvoiceExtractor` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRY = 3` |
| Private | Leading underscore | `_parse_amount()` |

## Module Responsibilities (Strict Separation)

- **`app.py`** — GUI only. No business logic. No PDF/Excel code.
- **`extractor.py`** — PDF parsing only. No GUI code. No Excel code.
- **`exporter.py`** — Excel writing only. No GUI code. No PDF code.

## Error Handling

- Use custom exceptions, not bare `except:`
- Always log errors to the GUI log panel, never silently swallow
- File errors: show filename + error type in log
- PDF parsing failure: return empty dict, mark file as failed — do NOT crash

```python
# ✅ CORRECT
try:
    data = extract_invoice(pdf_path)
except PDFReadError as e:
    log_error(f"{pdf_path.name}: {e}")
    return {}

# ❌ WRONG
try:
    data = extract_invoice(pdf_path)
except:
    pass
```

## Import Order

1. Standard library
2. Third-party (`pdfplumber`, `openpyxl`, `customtkinter`)
3. Local modules (`extractor`, `exporter`)

Separate each group with a blank line.

## Comments

- Explain WHY, not WHAT
- Regex patterns MUST have a comment explaining the pattern intent
- Remove dead code — do not comment it out
