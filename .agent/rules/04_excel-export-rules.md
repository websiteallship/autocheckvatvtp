# Excel Export Rules

## Library

Always use **openpyxl** for Excel output.

## Required Output Format (11 Columns: A-K)

```
| STT | Ký hiệu | Số HĐ | Ngày HĐ | Họ tên người mua | Tên đơn vị | Mã số thuế | Mã ĐD cá nhân | Mã ĐV QHNS | Địa chỉ | Thành tiền |
| A   | B        | C      | D        | E                | F          | G          | H             | I          | J       | K          |
```

- Row 1 = Header (bold, background color)
- Row 2+ = Data rows, one invoice per row
- Column A (STT) = auto-number (1, 2, 3...)

## Header Styling

```python
from openpyxl.styles import Font, PatternFill, Alignment

HEADER_FONT  = Font(name="Arial", bold=True, color="FFFFFF", size=11)
HEADER_FILL  = PatternFill("solid", start_color="2E75B6")  # blue
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
ROW_HEIGHT_HEADER = 30
```

## Data Row Styling

- Alternate row fill: white / light gray (`F2F2F2`)
- Column K (Thành tiền): right-aligned, number format `#,##0`
- Column D (Ngày): text format DD/MM/YYYY

## Column Widths

```python
COLUMN_WIDTHS = {
    "A": 6,    # STT
    "B": 12,   # Ký hiệu (vd: 1K25TAN)
    "C": 12,   # Số HĐ (vd: 1706672)
    "D": 14,   # Ngày HĐ (vd: 31/10/2025)
    "E": 25,   # Họ tên người mua
    "F": 30,   # Tên đơn vị (vd: CÔNG TY TNHH ALLSHIP)
    "G": 16,   # MST (vd: 0317877801, bên MUA)
    "H": 20,   # Mã ĐD cá nhân
    "I": 18,   # Mã ĐV QHNS
    "J": 40,   # Địa chỉ (bên MUA)
    "K": 15,   # Thành tiền (vd: 30000)
}
```

## Amount Handling (CRITICAL)

Amount lưu dạng string `"30000"` trong dict → convert sang `int` khi ghi vào Excel:

```python
# ✅ CORRECT — convert to int for Excel number formatting
amount_str = row_data["amount"]
cell.value = int(amount_str) if amount_str.isdigit() else amount_str
cell.number_format = "#,##0"
# "30000" → hiển thị "30,000" trong Excel
```

## File Naming

- Default output: `hoa_don_VAT_{YYYY-MM-DD}.xlsx`
- Never overwrite without user confirmation

## Error Handling

- Output path not writable → show error dialog, do NOT crash
- Empty data list → still create file with headers only
