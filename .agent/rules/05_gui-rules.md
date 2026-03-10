# GUI Rules (CustomTkinter)

## Framework

Always use **CustomTkinter** (not Tkinter, not PyQt).

```python
import customtkinter as ctk
ctk.set_appearance_mode("System")  # auto dark/light
ctk.set_default_color_theme("blue")
```

## Layout

```
┌─────────────────────────────────────────┐
│  📄 VAT Invoice Extractor - Viettel    │
├─────────────────────────────────────────┤
│  📁 Thư mục PDF:   [Entry]  [Browse]  │
│  📊 File Excel:    [Entry]  [Browse]  │
│  [================] 15/20  (Progress) │
│  ┌─ Log ─────────────────────────────┐ │
│  │ ✅ file_001.pdf → OK             │ │
│  │ ❌ file_003.pdf → Lỗi đọc       │ │
│  └───────────────────────────────────┘ │
│       [ 🚀 Bắt đầu trích xuất ]      │
└─────────────────────────────────────────┘
```

## UI Rules

- Window title: `VAT Invoice Extractor – Viettel Post`
- Min window size: 600×450
- All Vietnamese labels, all error/log messages in Vietnamese
- Layout uses grid, not pack

## Threading Rule (CRITICAL)

**ALL** PDF extraction and Excel writing MUST run in a background thread.
The GUI thread must NEVER be blocked.

```python
import threading

def _run_extraction(self):
    """Called from button click — spawns background thread."""
    thread = threading.Thread(target=self._extract_worker, daemon=True)
    thread.start()

def _extract_worker(self):
    """Runs in background. Updates GUI via after()."""
    for i, pdf in enumerate(self.pdf_files):
        result = extract_invoice(pdf)
        # MUST use after() to update GUI from background thread
        self.after(0, self._update_log, pdf.name, result)
        self.after(0, self._update_progress, i + 1, len(self.pdf_files))
```

## Button States

| State | Start button | Browse buttons |
|-------|-------------|----------------|
| Idle | Enabled | Enabled |
| Running | Disabled ("Đang xử lý...") | Disabled |
| Done | Enabled ("Bắt đầu trích xuất") | Enabled |

## Log Panel

- Use `CTkTextbox` with `state="disabled"` (read-only)
- ✅ Green prefix for success; ❌ Red prefix for error
- Auto-scroll to bottom on each new entry
- Clear log when starting a new extraction

## Progress Bar

- Show `{current}/{total}` count next to bar
- Reset to 0 when starting new extraction
