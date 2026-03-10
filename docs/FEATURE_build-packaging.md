# FEATURE_build-packaging — Tính năng: Build Portable

## Mô tả

Đóng gói toàn bộ ứng dụng thành một file thực thi duy nhất bằng PyInstaller. Người dùng cuối không cần cài Python hay bất kỳ dependency nào.

---

## User Story

> *"Là người dùng công cụ, tôi muốn nhận được 1 file .exe duy nhất, double-click là chạy ngay, không cần cài đặt gì thêm."*

---

## Phạm vi

### ✅ In Scope
- Build `.exe` cho Windows 10/11 (64-bit)
- Build `.app` cho macOS 11+ (Intel & Apple Silicon)
- Single-file output (`--onefile`)
- No console window (`--windowed`)
- Tên file: `VATExtractor`

### ❌ Out of Scope
- Linux build
- Windows 32-bit
- Code signing / Notarization (tuỳ chọn sau)
- Auto-updater

---

## Build Commands

### Windows (`build.bat`)

```bat
@echo off
pyinstaller --onefile ^
  --windowed ^
  --name VATExtractor ^
  --hidden-import charset_normalizer ^
  --hidden-import pdfminer ^
  --hidden-import pdfminer.high_level ^
  --hidden-import pdfminer.layout ^
  --collect-all pdfplumber ^
  app.py
echo Build complete: dist\VATExtractor.exe
```

### Mac (`build.sh`)

```bash
#!/bin/bash
pyinstaller --onefile \
  --windowed \
  --name VATExtractor \
  --hidden-import charset_normalizer \
  --hidden-import pdfminer \
  --hidden-import pdfminer.high_level \
  --hidden-import pdfminer.layout \
  --collect-all pdfplumber \
  app.py
echo "Build complete: dist/VATExtractor.app"
```

---

## Hidden Imports Giải thích

| Import | Lý do cần |
|--------|---------|
| `charset_normalizer` | pdfplumber dependency — PyInstaller không tự phát hiện |
| `pdfminer` | pdfplumber sử dụng pdfminer nội bộ |
| `pdfminer.high_level` | Submodule được gọi dynamically |
| `pdfminer.layout` | Submodule cho layout analysis |
| `--collect-all pdfplumber` | Đảm bảo toàn bộ data files của pdfplumber được bundle |

---

## Acceptance Criteria

| # | Tiêu chí | Cách kiểm tra |
|---|---------|---------------|
| 1 | File `.exe` chạy được trên máy không có Python | Test trên VM sạch |
| 2 | Không có cửa sổ terminal/console | Chạy bằng double-click |
| 3 | Chọn thư mục PDF → extract thành công | End-to-end test |
| 4 | Không có warning "Hidden import not found" | Xem output build |
| 5 | Startup time < 10 giây | Đo thời gian từ click → cửa sổ xuất hiện |
| 6 | File size < 100MB | `ls -lh dist/VATExtractor.exe` |

---

## Kích thước Build Ước tính

| Component | Size |
|-----------|------|
| Python runtime | ~15 MB |
| pdfplumber + pdfminer | ~8 MB |
| openpyxl | ~3 MB |
| customtkinter | ~5 MB |
| Tổng ước tính | ~31–50 MB |

---

## Troubleshooting Phổ biến

| Lỗi | Nguyên nhân | Giải pháp |
|-----|------------|---------|
| `ModuleNotFoundError: charset_normalizer` | Thiếu hidden import | Thêm `--hidden-import charset_normalizer` |
| Cửa sổ flicker/crash ngay khi mở | Lỗi trong code khởi tạo | Chạy `python app.py` để xem traceback |
| File exe bị antivirus chặn | False positive PyInstaller | Thêm exception trong antivirus |
| `dist/VATExtractor.exe` không xuất hiện | Build fail | Xem error log trong terminal |

---

## `.gitignore` Recommendations

```gitignore
build/
dist/
*.spec
__pycache__/
*.pyc
```
