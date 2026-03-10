# VAT Invoice Extractor – Viettel Post

> **Công cụ tự động trích xuất hóa đơn VAT Viettel Post từ PDF → Excel**
> Chạy portable trên Windows và Mac — không cần cài Python.

---

## Tính năng chính

- 📂 Chọn thư mục chứa nhiều file PDF hóa đơn VAT
- 🔍 Tự động trích xuất 10 trường thông tin từ mỗi hóa đơn
- 📊 Xuất kết quả ra file Excel có định dạng đẹp
- ⚡ Giao diện hiện đại, hỗ trợ Dark/Light Mode
- 📦 Portable: chỉ cần 1 file `.exe` (Windows) hoặc `.app` (Mac)

---

## Yêu cầu hệ thống

| Platform | Yêu cầu |
|----------|---------|
| Windows | Windows 10/11 (64-bit) |
| Mac | macOS 11+ (Intel hoặc Apple Silicon) |

> Không cần cài Python, không cần cài thêm bất kỳ phần mềm nào.

---

## Cài đặt & Sử dụng

### 🖥️ Chế độ Portable (dành cho người dùng)

1. Tải file `VATExtractor.exe` (Windows) hoặc `VATExtractor.app` (Mac)
2. Double-click để chạy

### 🛠️ Chế độ Dev (dành cho nhà phát triển)

```bash
# Clone hoặc giải nén source
cd autocheckvatvtp

# Cài dependencies
pip install -r requirements.txt

# Chạy ứng dụng
python app.py
```

---

## Hướng dẫn sử dụng

1. **Chọn thư mục PDF** — Click [Duyệt...] → chọn thư mục chứa file PDF hóa đơn
2. **Chọn file Excel output** — Click [Duyệt...] → chọn nơi lưu kết quả
3. **Bắt đầu trích xuất** — Click [🚀 Bắt đầu trích xuất]
4. Theo dõi tiến trình trong progress bar và log bên dưới
5. Mở file Excel kết quả

---

## Các trường trích xuất

| # | Tên trường | Ví dụ |
|---|-----------|-------|
| 1 | Ký hiệu (Serial) | 1K25TAN |
| 2 | Số (No.) | 4775459 |
| 3 | Ngày hóa đơn | 31/12/2025 |
| 4 | Họ tên người mua | Nguyễn Văn A |
| 5 | Tên đơn vị | Công ty ABC |
| 6 | Mã số thuế | 0123456789 |
| 7 | Mã định danh cá nhân | — |
| 8 | Mã đơn vị QHNS | — |
| 9 | Địa chỉ người mua | 123 Đường XYZ, Hà Nội |
| 10 | Thành tiền | 629667 |

---

## Build từ Source

```bash
# Windows
build.bat

# Mac / Linux
chmod +x build.sh && ./build.sh
```

Output: `dist/VATExtractor.exe` hoặc `dist/VATExtractor.app`

---

## Cấu trúc Source

```
autocheckvatvtp/
├── app.py           # GUI (CustomTkinter)
├── extractor.py     # Logic đọc PDF + parse
├── exporter.py      # Xuất Excel
├── requirements.txt
├── build.bat        # Build script Windows
├── build.sh         # Build script Mac
├── docs/            # Tài liệu kỹ thuật
└── .agent/          # Cấu hình AI agent
```

---

## License

Internal tool – Viettel Post Internal Use Only.
