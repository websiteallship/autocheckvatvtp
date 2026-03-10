# 🧾 VAT Invoice Extractor — Viettel Post

Công cụ desktop tự động trích xuất dữ liệu từ **hóa đơn VAT PDF của Viettel Post** và xuất ra file **Excel (.xlsx)** có định dạng chuyên nghiệp.

> Được tối ưu cho template hóa đơn Viettel Post 2024–2025.  
> Đóng gói thành file `.exe` — **không cần cài Python**.

---

## ✨ Tính năng

| Tính năng | Mô tả |
|---|---|
| 📂 Batch processing | Xử lý toàn bộ file PDF trong một thư mục |
| 🔍 Trích xuất thông minh | Dùng regex để parse 10 trường dữ liệu hóa đơn |
| ⚠️ Phát hiện trùng lặp | Cảnh báo khi có số hóa đơn bị lặp |
| 📊 Preview trực tiếp | Xem trước dữ liệu ngay trong ứng dụng trước khi xuất |
| 📁 Nhớ thư mục cuối | Tự động khôi phục thư mục PDF lần dùng trước |
| 🌗 Dark / Light mode | Hỗ trợ cả hai chế độ giao diện (theo hệ thống) |
| ⚙️ Background thread | Xử lý không làm treo giao diện |

---

## 📋 Dữ liệu được trích xuất

Ứng dụng trích xuất **10 trường** từ mỗi hóa đơn:

| Cột Excel | Trường | Ví dụ |
|---|---|---|
| Ký hiệu | Serial | `1K25TAN` |
| Số HĐ | Số hóa đơn | `1706672` |
| Ngày HĐ | Ngày phát hành | `31/10/2025` |
| Họ tên người mua | Buyer name | (có thể trống) |
| Tên đơn vị | Company name | `CÔNG TY TNHH ALLSHIP` |
| Mã số thuế | Tax code (bên mua) | `0317877801` |
| Mã ĐD cá nhân | Person ID | (có thể trống) |
| Mã ĐV QHNS | Budget unit code | (có thể trống) |
| Địa chỉ | Địa chỉ bên mua | `123 Nguyễn Văn Linh...` |
| Thành tiền | Tổng thanh toán (VAT) | `30,000` |

---

## 🚀 Sử dụng nhanh (file .exe)

1. Tải file `VATExtractor.exe` từ thư mục `dist/`
2. Chạy file — không cần cài Python hay thư viện
3. Chọn thư mục chứa file PDF hóa đơn
4. Nhấn **START EXTRACTION**
5. Kiểm tra dữ liệu tại tab **Preview**
6. Nhấn **EXPORT TO EXCEL** → chọn nơi lưu file

---

## 🛠️ Chạy từ source code

### Yêu cầu

- Python 3.10+
- Các thư viện trong `requirements.txt`

### Cài đặt

```bash
pip install -r requirements.txt
```

### Chạy ứng dụng

```bash
python app.py
```

---

## 📦 Build file .exe

### Windows

```bat
build.bat
```

### macOS / Linux

```bash
bash build.sh
```

Output: `dist/VATExtractor.exe` (Windows) hoặc `dist/VATExtractor` (Mac/Linux)

---

## 🗂️ Cấu trúc dự án

```
autocheckvatvtp/
├── app.py              # GUI chính (CustomTkinter)
├── extractor.py        # Trích xuất dữ liệu từ PDF
├── exporter.py         # Xuất dữ liệu ra Excel
├── requirements.txt    # Thư viện Python
├── build.bat           # Build script cho Windows
├── build.sh            # Build script cho macOS/Linux
├── test_extractor.py   # Unit test cho extractor
├── test_exporter.py    # Unit test cho exporter
└── dist/
    └── VATExtractor.exe  # File thực thi đã build
```

---

## 🔧 Thư viện sử dụng

| Thư viện | Mục đích |
|---|---|
| `pdfplumber` | Đọc và trích xuất text từ PDF |
| `customtkinter` | Giao diện đồ họa (GUI) hiện đại |
| `openpyxl` | Tạo và định dạng file Excel |
| `pyinstaller` | Đóng gói thành file `.exe` |

---

## 📝 Lưu ý

- Công cụ được tối ưu cho **hóa đơn điện tử Viettel Post** (template 2024–2025).
- Nếu PDF là **bản scan ảnh** (không có text layer), công cụ sẽ báo lỗi và bỏ qua file đó.
- Mã số thuế được lấy của **bên mua** (MST thứ 2 trong hóa đơn). MST thứ nhất là Viettel Post.

---

## 📄 License

Copyright © [allship.vn](https://allship.vn) — All rights reserved.
