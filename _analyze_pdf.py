import pdfplumber

pdf_path = r"d:\TOOL AI\TOOL_AUTOCHECK_VAT_VIETTELPOST\autocheckvatvtp\pdf_invoices\K25TAN1706672.pdf"

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        print(f"=== PAGE {i+1} (chars={len(text) if text else 0}) ===")
        if text:
            print(text)
        print()
        tables = page.extract_tables()
        if tables:
            print(f"=== TABLES ({len(tables)}) ===")
            for j, table in enumerate(tables):
                print(f"Table {j+1}:")
                for row in table:
                    print(row)
            print()
