# CORE_extractor — Đặc tả Kỹ thuật: extractor.py

## Mục đích

Module đọc file PDF hóa đơn VAT Viettel Post, trích xuất 10 trường thông tin bằng regex, trả về dict chuẩn hóa.

---

## Public API

### `extract_invoice(pdf_path: Path) -> dict`

```python
def extract_invoice(pdf_path: Path) -> dict:
    """
    Đọc và parse hóa đơn VAT từ file PDF.

    Args:
        pdf_path: Đường dẫn tuyệt đối đến file PDF.

    Returns:
        Dict với 10 trường. Trường không tìm thấy trả về "".

    Raises:
        PDFReadError: Khi không thể mở file PDF.
    """
```

**Ví dụ thực tế (K25TAN1706672.pdf):**
```python
result = extract_invoice(Path("pdf_invoices/K25TAN1706672.pdf"))
# {
#     "serial": "1K25TAN",
#     "number": "1706672",
#     "date": "31/10/2025",
#     "buyer_name": "",
#     "company": "CÔNG TY TNHH ALLSHIP",
#     "tax_code": "0317877801",
#     "person_id": "",
#     "budget_code": "",
#     "address": "25/1 Đường số 4, KP2, Phường An Khánh, Hồ Chí Minh",
#     "amount": "30000",
# }
```

---

## Custom Exceptions

```python
class PDFReadError(Exception):
    """Raised khi pdfplumber không thể mở hoặc đọc file."""
    pass
```

---

## Cấu trúc Nội bộ

```python
# Luồng thực thi:
# 1. pdfplumber.open() → page.extract_text() → ghép thành 1 string
# 2. Gọi lần lượt 10 hàm _extract_*()
# 3. Trả về dict
```

### 10 Extract Functions

```python
def _extract_serial(text: str) -> str: ...
def _extract_number(text: str) -> str: ...
def _extract_date(text: str) -> str: ...
def _extract_buyer_name(text: str) -> str: ...
def _extract_company(text: str) -> str: ...
def _extract_tax_code(text: str) -> str: ...   # ⚠️ MST thứ 2
def _extract_person_id(text: str) -> str: ...
def _extract_budget_code(text: str) -> str: ...
def _extract_address(text: str) -> str: ...     # ⚠️ Address thứ 2
def _extract_amount(text: str) -> str: ...      # ⚠️ Total payment
```

---

## Regex Patterns (Kiểm chứng từ K25TAN1706672.pdf)

| # | Field | Pattern | Output mẫu |
|---|-------|---------|-----------|
| 1 | serial | `Ký hiệu \(Serial\):\s*(\S+)` | `1K25TAN` |
| 2 | number | `Số \(No\.\):\s*(\d+)` | `1706672` |
| 3 | date | `Ngày \(date\)\s*(\d+)\s*tháng \(month\)\s*(\d+)\s*năm \(year\)\s*(\d+)` → `f"{d}/{m}/{y}"` | `31/10/2025` |
| 4 | buyer_name | `Họ tên người mua.*?Buyer name\):\s*(.+?)(?:\n\|$)` | `""` |
| 5 | company | `Tên đơn vị \(Company name\):\s*(.+?)(?:\n\|$)` | `CÔNG TY TNHH ALLSHIP` |
| 6 | tax_code | `re.findall(r"Mã số thuế \(Tax code\):\s*(\d[\d-]+)", text)` → `[1]` | `0317877801` |
| 7 | person_id | `Mã định danh cá nhân \(ID\):\s*(.+?)(?:\n\|$)` | `""` |
| 8 | budget_code | `Mã đơn vị quan hệ ngân sách.*?:\s*(.+?)(?:\n\|$)` | `""` |
| 9 | address | `re.findall(r"Địa chỉ \(Address\):\s*(.+?)(?:\n\|$)", text)` → `[1]` | `25/1 Đường số 4...` |
| 10 | amount | `Tổng cộng tiền thanh toán \(Total payment\):\s*([\d.]+)` → `.replace(".", "")` | `30000` |

---

## ⚠️ CRITICAL: Các Bẫy Kỹ Thuật

### 1. Duplicate Fields (MST & Địa chỉ)

PDF chứa **2 MST** và **2 Address**:
- Index 0 = bên bán (Viettel) → **BỎ QUA**
- Index 1 = bên mua → **LẤY**

```python
# MST bên MUA
all_tax = re.findall(r"Mã số thuế \(Tax code\):\s*(\d[\d-]+)", text)
return all_tax[1] if len(all_tax) >= 2 else (all_tax[0] if all_tax else "")
```

### 2. Amount: Total Payment vs Total Amount

- `Cộng tiền hàng (Total amount): 27.778` → chưa VAT ❌
- `Tổng cộng tiền thanh toán (Total payment): 30.000` → đã VAT ✅

### 3. Date: 3-group parsing

```python
# "Ngày (date) 31 tháng (month) 10 năm (year) 2025"
match = re.search(
    r"Ngày \(date\)\s*(\d+)\s*tháng \(month\)\s*(\d+)\s*năm \(year\)\s*(\d+)", text
)
if match:
    return f"{int(match.group(1)):02d}/{int(match.group(2)):02d}/{match.group(3)}"
```

---

## Dependencies

```
pdfplumber >= 0.9.0
re                    # Standard library
pathlib               # Standard library
```

---

## Test Cases (Dựa trên K25TAN1706672.pdf)

| Field | Expected | Status |
|-------|---------|--------|
| serial | `1K25TAN` | ✅ Verified |
| number | `1706672` | ✅ Verified |
| date | `31/10/2025` | ✅ Verified |
| buyer_name | `""` | ✅ Verified (trống) |
| company | `CÔNG TY TNHH ALLSHIP` | ✅ Verified |
| tax_code | `0317877801` | ✅ Verified (MST #2) |
| person_id | `""` | ✅ Verified (trống) |
| budget_code | `""` | ✅ Verified (trống) |
| address | `25/1 Đường số 4, KP2, Phường An Khánh, Hồ Chí Minh` | ✅ Verified |
| amount | `30000` | ✅ Verified (strip ".") |
