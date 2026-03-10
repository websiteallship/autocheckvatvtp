# ARCH_overview — Kiến trúc Tổng thể

## 1. Tổng quan

VAT Invoice Extractor là desktop application kiến trúc **monolith 3 module**, chạy hoàn toàn offline, không cần internet, không có backend server, không có database.

```
┌────────────────────────────────────────────────────────────┐
│                   VATExtractor.exe / .app                  │
│  (Portable single-file — built by PyInstaller)             │
├─────────────┬──────────────┬──────────────────────────────┤
│   app.py    │ extractor.py │         exporter.py          │
│    (GUI)    │  (PDF Logic) │        (Excel Logic)         │
└─────────────┴──────────────┴──────────────────────────────┘
       │               │                     │
  CustomTkinter    pdfplumber             openpyxl
```

---

## 2. Các Module

### `app.py` — Tầng Giao diện (Presentation Layer)

**Trách nhiệm:**
- Hiển thị toàn bộ GUI
- Nhận input từ người dùng (thư mục PDF, file output)
- Spawn background thread để chạy extraction
- Cập nhật progress bar và log panel theo thời gian thực

**Phụ thuộc:** `extractor.py`, `exporter.py`, `customtkinter`

**Không được phép:** Chứa bất kỳ logic parse PDF hay write Excel nào.

---

### `extractor.py` — Tầng Trích xuất (Business Logic Layer)

**Trách nhiệm:**
- Đọc file PDF bằng `pdfplumber`
- Parse text với `re` (regex)
- Trả về dict chuẩn hóa với 10 trường

**Phụ thuộc:** `pdfplumber`, `re`, `pathlib`

**Không được phép:** Import `customtkinter`, không có GUI code.

---

### `exporter.py` — Tầng Xuất dữ liệu (Data Export Layer)

**Trách nhiệm:**
- Nhận danh sách dict từ `extractor.py`
- Tạo/format file Excel với `openpyxl`
- Xử lý column width, header styling, alternating rows

**Phụ thuộc:** `openpyxl`, `pathlib`

**Không được phép:** Import `customtkinter`, không có GUI code.

---

## 3. Luồng Điều khiển (Control Flow)

```
User click [Bắt đầu]
    │
    ├── app.py: validate inputs
    ├── app.py: create background Thread
    │
    └── Thread:
         ├── for each PDF:
         │    ├── extractor.extract_invoice(pdf_path) → dict
         │    └── app.py: update progress + log (via .after())
         │
         └── exporter.export_to_excel(results, output_path)
              └── app.py: show success dialog
```

---

## 4. Quyết định Kiến trúc (ADR)

| Quyết định | Lựa chọn | Lý do |
|-----------|---------|-------|
| GUI Framework | CustomTkinter | Nhẹ (~5MB), hỗ trợ dark mode, không cần Electron |
| PDF Library | pdfplumber | Tốt nhất cho text-based PDF, API đơn giản. Verified: extract_text() cho 1621 chars từ 1 page |
| Excel Library | openpyxl | Standard, hỗ trợ full formatting |
| Packaging | PyInstaller `--onefile` | Single file, không cần cài Python |
| Architecture | Monolith 3 module | Đủ đơn giản cho tool nhỏ, tránh over-engineering |
| Threading | `threading.Thread` | Standard lib, tránh freeze GUI |
| MST parsing | `findall` → index `[1]` | PDF chứa 2 MST (bên bán + mua), phải lấy đúng bên mua |
| Amount field | `Total payment` (not `Total amount`) | Total payment đã bao gồm VAT 8% |

---

## 5. Giới hạn Thiết kế

- **Không hỗ trợ PDF scan** (ảnh) — chỉ PDF text-based
- **Không có database** — mỗi lần chạy xử lý độc lập
- **Single file output** — 1 file Excel cho toàn bộ batch
- **Sequential processing** — không parallel để tránh race condition với GUI
- **Regex cho Viettel Post** — tối ưu cho template 2024–2025, cần update nếu Viettel Post thay đổi format
