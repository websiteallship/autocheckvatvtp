# PDF Extraction Rules

## Library

Always use **pdfplumber** (NOT pypdf, NOT PyMuPDF).

## Real PDF Structure (Viettel Post Invoice)

Dựa trên phân tích `K25TAN1706672.pdf`:

```
HÓA ĐƠN GIÁ TRỊ GIA TĂNG Ký hiệu (Serial): 1K25TAN
(VAT INVOICE) Số (No.): 1706672
Ngày (date) 31 tháng (month) 10 năm (year) 2025
Đơn vị bán hàng (Issued): TỔNG CÔNG TY CP BƯU CHÍNH VIETTEL
Mã số thuế (Tax code): 0104093672                ← MST #1 (BÊN BÁN)
Họ tên người mua hàng (Buyer name):              ← có thể trống
Tên đơn vị (Company name): CÔNG TY TNHH ALLSHIP
Mã số thuế (Tax code): 0317877801                ← MST #2 (BÊN MUA) ✅
Mã định danh cá nhân (ID):                       ← có thể trống
Mã đơn vị quan hệ ngân sách (Budget unit code):  ← có thể trống
Địa chỉ (Address): 25/1 Đường số 4...           ← Address #2 (BÊN MUA) ✅
Cộng tiền hàng (Total amount): 27.778            ← KHÔNG dùng cái này
Tổng cộng tiền thanh toán (Total payment): 30.000 ← DÙNG CÁI NÀY ✅
```

## CRITICAL: Duplicate Fields

PDF chứa **2 lần Mã số thuế** và **2 lần Địa chỉ**:
- Lần 1 = bên bán (Viettel) → **BỎ QUA**
- Lần 2 = bên mua → **LẤY CÁI NÀY**

```python
# ✅ CORRECT — Lấy MST bên MUA (index 1)
all_tax = re.findall(r"Mã số thuế \(Tax code\):\s*(\d[\d-]+)", text)
buyer_tax = all_tax[1] if len(all_tax) >= 2 else ""

# ❌ WRONG — Lấy nhầm bên BÁN
match = re.search(r"Mã số thuế \(Tax code\):\s*(\d+)", text)
```

## Regex Patterns (Đã kiểm chứng)

| # | Field | Pattern | Notes |
|---|-------|---------|-------|
| 1 | serial | `Ký hiệu \(Serial\):\s*(\S+)` | |
| 2 | number | `Số \(No\.\):\s*(\d+)` | |
| 3 | date | `Ngày \(date\)\s*(\d+)\s*tháng \(month\)\s*(\d+)\s*năm \(year\)\s*(\d+)` | → `DD/MM/YYYY` |
| 4 | buyer_name | `Họ tên người mua.*?Buyer name\):\s*(.+?)(?:\n\|$)` | Có thể trống |
| 5 | company | `Tên đơn vị \(Company name\):\s*(.+?)(?:\n\|$)` | |
| 6 | tax_code | `findall` → index `[1]` | MST thứ 2 |
| 7 | person_id | `Mã định danh cá nhân \(ID\):\s*(.+?)(?:\n\|$)` | Có thể trống |
| 8 | budget_code | `Mã đơn vị quan hệ ngân sách.*?:\s*(.+?)(?:\n\|$)` | Có thể trống |
| 9 | address | `findall` Address → index `[1]` | Address thứ 2 |
| 10 | amount | `Tổng cộng tiền thanh toán \(Total payment\):\s*([\d.]+)` | Strip `.` |

## CRITICAL: Amount Field

Dùng **`Tổng cộng tiền thanh toán (Total payment)`** (đã bao gồm VAT).
**KHÔNG** dùng `Cộng tiền hàng (Total amount)` (chưa bao gồm VAT).

```python
# ✅ CORRECT — Total payment (bao gồm VAT)
match = re.search(r"Tổng cộng tiền thanh toán \(Total payment\):\s*([\d.]+)", text)

# ❌ WRONG — Total amount (chưa VAT)  
match = re.search(r"Cộng tiền hàng \(Total amount\):\s*([\d.]+)", text)
```

## Return Format

```python
INVOICE_TEMPLATE = {
    "serial":      "",   # Ký hiệu — "1K25TAN"
    "number":      "",   # Số — "1706672"
    "date":        "",   # "31/10/2025"
    "buyer_name":  "",   # Có thể trống
    "company":     "",   # "CÔNG TY TNHH ALLSHIP"
    "tax_code":    "",   # "0317877801" (bên MUA)
    "person_id":   "",   # Có thể trống
    "budget_code": "",   # Có thể trống
    "address":     "",   # "25/1 Đường số 4..." (bên MUA)
    "amount":      "",   # "30000" (đã strip ".")
}
```

- Missing fields = `""`, NEVER `None`
- Amount: strip dấu `.` phân cách ngàn → return raw number string
