# VAT Extractor – Project Overview

## Project Description

Desktop tool to extract fields from Viettel Post VAT invoices (PDF) and export to Excel (.xlsx).

- **Type**: Portable desktop app (no Python required by end-user)
- **Platform**: Windows (.exe) and Mac (.app)
- **Distribution**: Single executable via PyInstaller
- **Invoice source**: Viettel Post e-invoices (vinvoice.viettel.vn)

## Tech Stack

| Layer | Technology |
|-------|------------|
| GUI | CustomTkinter (dark/light mode) |
| PDF parsing | pdfplumber |
| Excel export | openpyxl |
| Packaging | PyInstaller (`--onefile --windowed`) |
| Language | Python 3.11+ |

## Extracted Fields (Verified from K25TAN1706672.pdf)

| # | Field | Key | Example | Notes |
|---|-------|-----|---------|-------|
| 1 | Ký hiệu (Serial) | `serial` | 1K25TAN | |
| 2 | Số (No.) | `number` | 1706672 | |
| 3 | Ngày hóa đơn | `date` | 31/10/2025 | Parse 3 groups |
| 4 | Họ tên người mua | `buyer_name` | _(trống)_ | Có thể trống |
| 5 | Tên đơn vị | `company` | CÔNG TY TNHH ALLSHIP | |
| 6 | Mã số thuế (MUA) | `tax_code` | 0317877801 | MST thứ 2 trong text |
| 7 | Mã định danh cá nhân | `person_id` | _(trống)_ | Có thể trống |
| 8 | Mã đơn vị QHNS | `budget_code` | _(trống)_ | Có thể trống |
| 9 | Địa chỉ (MUA) | `address` | 25/1 Đường số 4... | Address thứ 2 |
| 10 | Tổng tiền thanh toán | `amount` | 30000 | Strip dấu `.`, bao gồm VAT |

## File Structure

```
autocheckvatvtp/
├── app.py           # GUI chính (CustomTkinter)
├── extractor.py     # Logic đọc PDF + regex parsing
├── exporter.py      # Xuất dữ liệu ra Excel
├── requirements.txt
├── build.bat        # Build script Windows
├── build.sh         # Build script Mac
├── pdf_invoices/    # Thư mục PDF mẫu
├── docs/            # Tài liệu kỹ thuật
└── .agent/
    ├── rules/       # Project rules
    └── skills/      # Agent skills
```

## Key Commands

| Task | Command |
|------|---------|
| Run dev | `python app.py` |
| Install deps | `pip install -r requirements.txt` |
| Build exe | `build.bat` (Win) / `build.sh` (Mac) |
