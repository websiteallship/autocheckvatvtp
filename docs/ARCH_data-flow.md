# ARCH_data-flow — Luồng Dữ liệu

## 1. Luồng Dữ liệu Tổng thể

```
[Thư mục PDF]
      │
      │  List[Path]  (*.pdf)
      ▼
[extractor.py]
  pdfplumber.open() → page.extract_text()
      │
      │  text: str (vd: 1621 chars cho K25TAN1706672.pdf)
      │
      │  10× regex match  (⚠️ MST & Address: findall → index [1])
      │
      │  Dict[str, str]
      ▼
[app.py - buffer]
  results: List[Dict]
      │
      ▼
[exporter.py]
  openpyxl.Workbook() → ws.append() per row
      │
      ▼
[output.xlsx]
```

---

## 2. Data Contract: `INVOICE_TEMPLATE`

Kiểm chứng từ `K25TAN1706672.pdf`:

```python
{
    "serial":      "1K25TAN",                    # Ký hiệu
    "number":      "1706672",                    # Số
    "date":        "31/10/2025",                 # DD/MM/YYYY
    "buyer_name":  "",                           # Có thể trống
    "company":     "CÔNG TY TNHH ALLSHIP",       # Tên đơn vị mua
    "tax_code":    "0317877801",                 # MST bên MUA (index [1])
    "person_id":   "",                           # Có thể trống
    "budget_code": "",                           # Có thể trống
    "address":     "25/1 Đường số 4, KP2...",    # Address bên MUA (index [1])
    "amount":      "30000",                      # Total payment, đã strip "."
}
```

**Quy tắc:**
- Tất cả values là `str`, không bao giờ `None` hay `int`
- Giá trị thiếu → `""` (chuỗi rỗng)
- `amount`: `"30.000"` → strip `.` → `"30000"`

---

## 3. Column Mapping: Dict → Excel

| Key dict | Cột | Header | Example |
|----------|-----|--------|---------|
| _(auto)_ | A | STT | 1 |
| `serial` | B | Ký hiệu | 1K25TAN |
| `number` | C | Số HĐ | 1706672 |
| `date` | D | Ngày HĐ | 31/10/2025 |
| `buyer_name` | E | Họ tên người mua | |
| `company` | F | Tên đơn vị | CÔNG TY TNHH ALLSHIP |
| `tax_code` | G | Mã số thuế | 0317877801 |
| `person_id` | H | Mã ĐD cá nhân | |
| `budget_code` | I | Mã ĐV QHNS | |
| `address` | J | Địa chỉ | 25/1 Đường số 4... |
| `amount` | K | Thành tiền | 30000 |

---

## 4. ⚠️ Duplicate Fields trong PDF

PDF Viettel Post chứa thông tin **cả bên bán và bên mua**:

```
                    BÊN BÁN                    BÊN MUA
MST            0104093672 (Viettel)        0317877801 (Allship)
Địa chỉ       Số 2, ngõ 15 Duy Tân...    25/1 Đường số 4...
```

**Giải pháp:** `re.findall()` → lấy `[1]` (index 1 = bên mua)

---

## 5. Luồng Lỗi (Error Flow)

```
PDF không mở được
    └── raise PDFReadError
         └── app.py: log "❌ {filename}: Không đọc được PDF"
              └── tiếp tục file kế (không crash)

PDF mở được nhưng parse rỗng
    └── return dict (all empty strings)
         └── app.py: log "⚠️ {filename}: Không tìm thấy dữ liệu"

Excel không ghi được
    └── raise ExcelWriteError
         └── app.py: show error dialog
```

---

## 6. Thread Communication

```
Main Thread (GUI)              Background Thread
      │                               │
      │── threading.Thread ──────────►│
      │                               │  for pdf in pdfs:
      │                               │    extract_invoice(pdf)
      │◄── root.after(0, callback) ──│
      │  update_progress()            │
      │  update_log()                 │
```

> `root.after(0, fn)` là cách DUY NHẤT an toàn để update GUI từ background thread.
