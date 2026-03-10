# FEATURE_excel-export — Tính năng: Xuất Excel

## Mô tả

Sau khi trích xuất dữ liệu từ PDF, tính năng này tạo file Excel (.xlsx) có định dạng chuyên nghiệp, dễ đọc và dễ lọc.

---

## User Story

> *"Là nhân viên kế toán, tôi muốn nhận được file Excel với header rõ ràng, dữ liệu căn chỉnh đẹp và cột thành tiền có format số, để có thể dùng ngay mà không cần chỉnh sửa thêm."*

---

## Phạm vi

### ✅ In Scope
- Xuất 10 cột theo đúng thứ tự quy định
- Header được tô màu, in đậm
- Cột Thành tiền có number format
- Auto column width
- Alternating row colors

### ❌ Out of Scope
- Công thức Excel (SUM, AVERAGE…) — user tự thêm nếu cần
- Multiple sheets
- Charts/biểu đồ
- Pivot table

---

## Acceptance Criteria

| # | Tiêu chí | Cách kiểm tra |
|---|---------|---------------|
| 1 | File .xlsx mở được trong Excel và LibreOffice | Mở thực tế |
| 2 | Header row đúng 10 cột, đúng tên tiếng Việt | Kiểm tra row 1 |
| 3 | Header có fill màu xanh, chữ trắng, bold | Kiểm tra format |
| 4 | Dữ liệu từ row 2 trở đi, 1 hóa đơn = 1 row | Đếm rows |
| 5 | Cột Thành tiền hiển thị đúng số (không có ".") | Kiểm tra cell value |
| 6 | Thư mục output không tồn tại → auto-create | Test với path mới |
| 7 | Kết quả rỗng → file tạo với header, không có data row | Chạy với 0 PDF |

---

## Format Spec

### Bảng màu

| Element | Hex | RGB |
|---------|-----|-----|
| Header background | `#2E75B6` | (46, 117, 182) |
| Header text | `#FFFFFF` | (255, 255, 255) |
| Row chẵn | `#FFFFFF` | trắng |
| Row lẻ | `#F2F2F2` | xám nhạt |
| Amount cell | `#E8F4FD` | xanh nhạt (tùy chọn) |

### Column Widths

```
A(STT): 6   B(Ký hiệu): 12  C(Số HĐ): 12  D(Ngày): 14
E(Họ tên): 25  F(Đơn vị): 30  G(MST): 16  H(Mã ĐD): 20
I(QHNS): 18   J(Địa chỉ): 40  K(Thành tiền): 15
```

### Number Format - Thành tiền

```python
# Cột K — Thành tiền
ws["K2"].number_format = "#,##0"
# "30000" trong Python → "30,000" khi hiển thị trong Excel
```

---

## Default Filename

```python
from datetime import date

default_name = f"hoa_don_VAT_{date.today():%Y-%m-%d}.xlsx"
# Ví dụ: "hoa_don_VAT_2026-03-09.xlsx"
```

---

## Error Cases

| Lỗi | Hành động |
|-----|---------|
| File Excel đang mở trong Excel | raise `ExcelWriteError("File đang được mở. Vui lòng đóng lại.")` |
| Không có quyền ghi vào thư mục | raise `ExcelWriteError("Không có quyền ghi. Chọn thư mục khác.")` |
| Đường dẫn không tồn tại | Tự tạo thư mục bằng `Path.mkdir(parents=True, exist_ok=True)` |
