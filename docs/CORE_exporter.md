# CORE_exporter — Đặc tả Kỹ thuật: exporter.py

## Mục đích

Module nhận danh sách invoice dicts từ `extractor.py`, tạo file Excel (.xlsx) có định dạng chuyên nghiệp.

---

## Public API

### `export_to_excel(results: list[dict], output_path: Path) -> None`

```python
def export_to_excel(results: list[dict], output_path: Path) -> None:
    """
    Xuất danh sách hóa đơn ra file Excel.

    Args:
        results: Danh sách dict từ extract_invoice(). Có thể rỗng.
        output_path: Đường dẫn file .xlsx sẽ tạo/ghi đè.

    Raises:
        ExcelWriteError: Khi không thể ghi file (permission denied, đang mở).
    """
```

---

## Custom Exceptions

```python
class ExcelWriteError(Exception):
    """Raised khi không thể ghi file Excel."""
    pass
```

---

## Cấu trúc File Excel Output

### Header (Row 1)

| Cột | A | B | C | D | E | F | G | H | I | J |
|-----|---|---|---|---|---|---|---|---|---|---|
| Header | Ký hiệu | Số HĐ | Ngày HĐ | Họ tên người mua | Tên đơn vị | Mã số thuế | Mã ĐD cá nhân | Mã ĐV QHNS | Địa chỉ | Thành tiền |

**Header style:**
```python
HEADER_FONT  = Font(name="Arial", bold=True, color="FFFFFF", size=11)
HEADER_FILL  = PatternFill("solid", start_color="2E75B6")
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
ROW_HEIGHT   = 30  # pts
```

### Data Rows (Row 2+)

- Font: Arial 10, màu đen
- Alternating fill: White (`FFFFFF`) / Light gray (`F2F2F2`)
- Cột J (Thành tiền): right-aligned, number format `#,##0`
- Cột C (Ngày): định dạng text DD/MM/YYYY

### Column Widths

```python
COLUMN_WIDTHS = {
    "A": 6,    # STT
    "B": 12,   # Ký hiệu (vd: 1K25TAN)
    "C": 12,   # Số HĐ (vd: 1706672)
    "D": 14,   # Ngày HĐ (vd: 31/10/2025)
    "E": 25,   # Họ tên người mua
    "F": 30,   # Tên đơn vị (vd: CÔNG TY TNHH ALLSHIP)
    "G": 16,   # Mã số thuế (vd: 0317877801)
    "H": 20,   # Mã ĐD cá nhân
    "I": 18,   # Mã ĐV QHNS
    "J": 40,   # Địa chỉ
    "K": 15,   # Thành tiền (vd: 30000)
}
```

---

## Column Mapping: Dict Key → Excel Column

```python
COLUMN_ORDER = [
    # Column A = STT (auto-number)
    "serial",       # B — Ký hiệu
    "number",       # C — Số HĐ
    "date",         # D — Ngày HĐ
    "buyer_name",   # E — Họ tên người mua
    "company",      # F — Tên đơn vị
    "tax_code",     # G — MST (⚠️ bên MUA, index [1])
    "person_id",    # H — Mã ĐD cá nhân
    "budget_code",  # I — Mã ĐV QHNS
    "address",      # J — Địa chỉ (⚠️ bên MUA, index [1])
    "amount",       # K — Thành tiền (Total payment, đã VAT)
]
```

---

## Hành vi Đặc biệt

- `results = []` → Vẫn tạo file với header, không có data row
- `output_path` tồn tại → Ghi đè (không hỏi lại)
- Permission error → raise `ExcelWriteError` với message rõ ràng

---

## Dependencies

```
openpyxl >= 3.1.0   # Excel creation + styling
pathlib              # Standard library
```
