# CORE_gui — Đặc tả Kỹ thuật: app.py (GUI)

## Mục đích

Module giao diện người dùng. Hiển thị cửa sổ ứng dụng, nhận input, chạy extraction trong background thread, cập nhật UI real-time.

---

## Framework

```python
import customtkinter as ctk

ctk.set_appearance_mode("System")   # Tự động theo OS dark/light
ctk.set_default_color_theme("blue")
```

---

## Class Chính

### `class App(ctk.CTk)`

```python
class App(ctk.CTk):
    """
    Cửa sổ chính của ứng dụng VAT Invoice Extractor.
    
    Attributes:
        pdf_folder: Path đến thư mục PDF được chọn
        output_file: Path đến file Excel output
        is_running: bool trạng thái đang xử lý
    """
```

---

## Layout

```
┌─────────────────────────────────────────────────┐  min: 600×450
│  VAT Invoice Extractor – Viettel Post           │
├─────────────────────────────────────────────────┤
│                                                 │
│  📁 Thư mục PDF:  [__________________] [Duyệt] │  row 0
│                                                 │
│  📊 File Excel:   [__________________] [Duyệt] │  row 1
│                                                 │
│  [██████████████████████████░░░░░░░]  15/20    │  row 2
│                                                 │
│  ┌─ Nhật ký xử lý ─────────────────────────┐  │  row 3
│  │ ✅ hoadon_001.pdf → OK                  │  │
│  │ ❌ hoadon_002.pdf → Không đọc được PDF  │  │
│  └─────────────────────────────────────────┘  │
│                                                 │
│          [ 🚀  Bắt đầu trích xuất ]           │  row 4
│                                                 │
└─────────────────────────────────────────────────┘
```

---

## Widgets

| Widget | CTk Class | ID | Mô tả |
|--------|-----------|-----|-------|
| PDF folder entry | `CTkEntry` | `entry_pdf_folder` | Hiển thị path thư mục PDF |
| PDF browse button | `CTkButton` | `btn_browse_pdf` | Mở folder dialog |
| Excel output entry | `CTkEntry` | `entry_output_file` | Hiển thị path file output |
| Excel browse button | `CTkButton` | `btn_browse_excel` | Mở save file dialog |
| Progress bar | `CTkProgressBar` | `progress_bar` | 0.0 – 1.0 |
| Progress label | `CTkLabel` | `label_progress` | `"15/20"` |
| Log textbox | `CTkTextbox` | `log_textbox` | Read-only, auto-scroll |
| Start button | `CTkButton` | `btn_start` | Trigger extraction |

---

## Threading – CRITICAL

```python
def _on_start_clicked(self):
    """Button handler — KHÔNG làm heavy work ở đây."""
    if not self._validate_inputs():
        return
    self._set_running_state(True)
    thread = threading.Thread(target=self._extraction_worker, daemon=True)
    thread.start()

def _extraction_worker(self):
    """Chạy trong background thread. Không được touch widget trực tiếp."""
    pdf_files = list(Path(self.pdf_folder).glob("*.pdf"))
    results = []
    for i, pdf in enumerate(pdf_files):
        try:
            data = extract_invoice(pdf)
            results.append(data)
            self.after(0, self._log_success, pdf.name)
        except PDFReadError as e:
            self.after(0, self._log_error, pdf.name, str(e))
        self.after(0, self._update_progress, i + 1, len(pdf_files))
    self.after(0, self._on_extraction_done, results)
```

> **Quy tắc tuyệt đối:** Chỉ dùng `self.after(0, fn)` để cập nhật GUI từ background thread. KHÔNG gọi widget methods trực tiếp.

---

## Trạng thái Button

| Trạng thái | `btn_start` text | `btn_start` state | Browse buttons |
|-----------|-----------------|-------------------|---------------|
| Idle | `🚀 Bắt đầu trích xuất` | `normal` | `normal` |
| Running | `⏳ Đang xử lý...` | `disabled` | `disabled` |
| Done | `🚀 Bắt đầu trích xuất` | `normal` | `normal` |

---

## Log Panel

```python
def _log_success(self, filename: str):
    self._append_log(f"✅ {filename} → OK\n", color="green")

def _log_error(self, filename: str, error: str):
    self._append_log(f"❌ {filename} → {error}\n", color="red")

def _append_log(self, text: str, color: str):
    self.log_textbox.configure(state="normal")
    self.log_textbox.insert("end", text)
    self.log_textbox.see("end")  # auto-scroll
    self.log_textbox.configure(state="disabled")
```

---

## Validation

Khi click [Bắt đầu], phải kiểm tra:
1. `pdf_folder` không rỗng và là thư mục tồn tại
2. `pdf_folder` có ít nhất 1 file `.pdf`
3. `output_file` không rỗng và có đuôi `.xlsx`

Nếu fail → hiện `CTkMessagebox` error, không start thread.

---

## Dependencies

```
customtkinter >= 5.2.0   # GUI framework
threading                 # Standard library
tkinter.filedialog        # Standard library – folder/file picker
extractor                 # Local module
exporter                  # Local module
```
