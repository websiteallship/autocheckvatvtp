# FEATURE_pdf-extraction — Tính năng: Trích xuất PDF

## Mô tả

Đọc hàng loạt file PDF hóa đơn VAT Viettel Post và trích xuất 10 trường thông tin có cấu trúc.

---

## User Story

> *"Là nhân viên kế toán, tôi muốn chọn một thư mục PDF hóa đơn và nhận về Excel với tất cả thông tin đã điền sẵn."*

---

## Phạm vi

### ✅ In Scope
- PDF văn bản (text-based PDF) do Viettel Post phát hành qua vinvoice.viettel.vn
- Xử lý batch nhiều file cùng lúc
- Báo cáo lỗi từng file trong log panel

### ❌ Out of Scope
- PDF dạng ảnh scan (OCR)
- PDF của nhà phát hành khác (EVN, VNPT…)
- PDF bảo vệ bằng mật khẩu

---

## Acceptance Criteria (Kiểm chứng từ K25TAN1706672.pdf)

| # | Tiêu chí | Expected | Verified |
|---|---------|---------|----------|
| 1 | Trích xuất Ký hiệu | `1K25TAN` | ✅ |
| 2 | Trích xuất Số HĐ | `1706672` | ✅ |
| 3 | Trích xuất Ngày HĐ (DD/MM/YYYY) | `31/10/2025` | ✅ |
| 4 | Trích xuất Tên đơn vị mua | `CÔNG TY TNHH ALLSHIP` | ✅ |
| 5 | Trích xuất MST bên MUA (không nhầm bên bán) | `0317877801` (not `0104093672`) | ✅ |
| 6 | Trích xuất Địa chỉ bên MUA | `25/1 Đường số 4...` | ✅ |
| 7 | Trích xuất Tổng tiền thanh toán (bao gồm VAT) | `30000` | ✅ |
| 8 | Trường trống trả về "" | buyer_name, person_id, budget_code | ✅ |
| 9 | PDF lỗi: log ❌, không crash | — | — |

---

## ⚠️ Các Bẫy Kỹ Thuật Đã Phát Hiện

### 1. Duplicate MST & Address
PDF có thông tin **cả bên bán lẫn bên mua**. Phải dùng `findall()` + index `[1]`.

### 2. Amount có 2 giá trị
- `Cộng tiền hàng (Total amount): 27.778` → chưa VAT ❌
- `Tổng cộng tiền thanh toán (Total payment): 30.000` → đã VAT ✅

### 3. Date format đặc biệt
`Ngày (date) 31 tháng (month) 10 năm (year) 2025` → parse 3 groups

---

## Các trường và Độ ưu tiên

| Field | Độ quan trọng | Notes |
|-------|-------------|-------|
| serial | 🔴 Critical | Định danh loại hóa đơn |
| number | 🔴 Critical | Định danh duy nhất |
| date | 🔴 Critical | Dùng để lọc/sắp xếp |
| amount | 🔴 Critical | Giá trị tài chính (đã VAT) |
| tax_code | 🔴 Critical | ⚠️ Phải lấy MST bên MUA |
| company | 🟡 Important | Thông tin đối tác |
| address | 🟡 Important | ⚠️ Phải lấy Address bên MUA |
| buyer_name | 🟢 Nice-to-have | Thường trống |
| person_id | 🟢 Nice-to-have | Thường trống |
| budget_code | 🟢 Nice-to-have | Thường trống |

---

## Known Limitations

- Regex tối ưu cho format Viettel Post 2024–2025
- Nếu Viettel Post thay đổi template → cần update regex
- PDF >500 files có thể làm log panel chậm
