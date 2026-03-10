"""
app.py — GUI chính của ứng dụng VAT Invoice Extractor.

Features:
- CustomTkinter dark/light mode
- Background thread extraction
- Preview table with extracted data
- Duplicate invoice number detection
- Remember last used PDF folder
"""

import json
import os
import threading
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
from datetime import date
from pathlib import Path

import customtkinter as ctk

from extractor import PDFReadError, extract_invoice
from exporter import ExcelWriteError, export_to_excel

# Cấu hình CustomTkinter
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# Settings file path (beside the exe or script)
SETTINGS_FILE = Path(__file__).parent / ".vat_extractor_settings.json"


def _load_settings() -> dict:
    """Load saved settings from JSON file."""
    try:
        if SETTINGS_FILE.exists():
            return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _save_settings(settings: dict) -> None:
    """Save settings to JSON file."""
    try:
        SETTINGS_FILE.write_text(
            json.dumps(settings, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


class App(ctk.CTk):
    """Cửa sổ chính VAT Invoice Extractor — Viettel Post."""

    def __init__(self):
        super().__init__()

        self.title("VAT Invoice Extractor - Viettel Post")
        self.geometry("900x600")
        self.minsize(800, 500)

        self._is_running = False
        self._pdf_folder = ""
        self._results: list[dict] = []

        self._build_ui()
        self._restore_last_folder()
        self.lift()
        self.focus_force()

    # ── UI Construction ─────────────────────────────────

    def _build_ui(self) -> None:
        """Build main layout."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)  # Preview table area

        # ── Top Frame: Folder picker + Start ──
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))
        top_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(top_frame, text="PDF Folder:").grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        self._entry_pdf = ctk.CTkEntry(
            top_frame,
            placeholder_text="Select folder containing PDF files...",
        )
        self._entry_pdf.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self._btn_browse = ctk.CTkButton(
            top_frame, text="Browse", width=80, command=self._browse_pdf_folder
        )
        self._btn_browse.grid(row=0, column=2, padx=(0, 8))
        self._btn_start = ctk.CTkButton(
            top_frame,
            text="START EXTRACTION",
            width=160,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_start_clicked,
        )
        self._btn_start.grid(row=0, column=3)

        # ── Progress bar ──
        prog_frame = ctk.CTkFrame(self, fg_color="transparent")
        prog_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=4)
        prog_frame.grid_columnconfigure(0, weight=1)

        self._progress_bar = ctk.CTkProgressBar(prog_frame)
        self._progress_bar.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._progress_bar.set(0)

        self._label_progress = ctk.CTkLabel(prog_frame, text="Ready")
        self._label_progress.grid(row=0, column=1)

        # ── Tab view: Preview / Log ──
        self._tabview = ctk.CTkTabview(self, height=300)
        self._tabview.grid(
            row=3, column=0, sticky="nsew", padx=12, pady=(4, 4)
        )
        self._tabview.add("Preview")
        self._tabview.add("Log")

        # Preview tab — scrollable frame with table
        self._preview_frame = ctk.CTkScrollableFrame(
            self._tabview.tab("Preview")
        )
        self._preview_frame.pack(fill="both", expand=True)

        # Log tab
        self._log_textbox = ctk.CTkTextbox(
            self._tabview.tab("Log"), state="disabled", wrap="word"
        )
        self._log_textbox.pack(fill="both", expand=True)

        # ── Bottom: Export button + Copyright ──
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.grid(row=4, column=0, sticky="ew", padx=12, pady=(4, 8))
        bottom_frame.grid_columnconfigure(0, weight=1)

        self._btn_export = ctk.CTkButton(
            bottom_frame,
            text="EXPORT TO EXCEL",
            height=38,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#27ae60",
            hover_color="#219a52",
            command=self._on_export_clicked,
            state="disabled",
        )
        self._btn_export.grid(row=0, column=0, sticky="ew", pady=(0, 4))

        ctk.CTkLabel(
            bottom_frame,
            text="Copyright by allship.vn",
            font=ctk.CTkFont(size=11),
            text_color="gray",
        ).grid(row=1, column=0)

    # ── Remember Last Folder ────────────────────────────

    def _restore_last_folder(self) -> None:
        """Restore last used PDF folder from settings."""
        settings = _load_settings()
        last_folder = settings.get("last_pdf_folder", "")
        if last_folder and Path(last_folder).is_dir():
            self._pdf_folder = last_folder
            self._entry_pdf.insert(0, last_folder)

    def _save_last_folder(self, folder: str) -> None:
        """Save current PDF folder to settings."""
        settings = _load_settings()
        settings["last_pdf_folder"] = folder
        _save_settings(settings)

    # ── File Dialogs ────────────────────────────────────

    def _browse_pdf_folder(self) -> None:
        """Open folder picker dialog."""
        initial = self._entry_pdf.get().strip() or None
        folder = filedialog.askdirectory(
            title="Select PDF Folder", initialdir=initial
        )
        if folder:
            self._pdf_folder = folder
            self._entry_pdf.delete(0, "end")
            self._entry_pdf.insert(0, folder)
            self._save_last_folder(folder)

    def _ask_save_excel(self, invoice_count: int) -> str:
        """Show Save As dialog. Returns filepath or ''."""
        default_name = f"VAT_invoices_{date.today():%Y-%m-%d}.xlsx"
        filepath = filedialog.asksaveasfilename(
            title=f"Save {invoice_count} invoices to Excel",
            defaultextension=".xlsx",
            initialfile=default_name,
            filetypes=[("Excel files", "*.xlsx")],
        )
        return filepath or ""

    # ── Validation ──────────────────────────────────────

    def _validate_inputs(self) -> bool:
        """Validate PDF folder selection."""
        pdf_folder = self._entry_pdf.get().strip()

        if not pdf_folder:
            messagebox.showerror("Error", "Please select a PDF folder.")
            return False

        folder_path = Path(pdf_folder)
        if not folder_path.is_dir():
            messagebox.showerror(
                "Error", f"Folder does not exist:\n{pdf_folder}"
            )
            return False

        pdf_files = list(folder_path.glob("*.pdf"))
        if not pdf_files:
            messagebox.showerror(
                "Error", "No PDF files found in the selected folder."
            )
            return False

        self._pdf_folder = pdf_folder
        self._save_last_folder(pdf_folder)
        return True

    # ── Extraction Logic ────────────────────────────────

    def _on_start_clicked(self) -> None:
        """Start extraction in background thread."""
        if self._is_running:
            return
        if not self._validate_inputs():
            return

        self._set_running_state(True)
        self._clear_log()
        self._clear_preview()
        self._results = []
        self._btn_export.configure(state="disabled")

        thread = threading.Thread(target=self._extraction_worker, daemon=True)
        thread.start()

    def _extraction_worker(self) -> None:
        """Background thread: extract all PDFs."""
        pdf_files = sorted(Path(self._pdf_folder).glob("*.pdf"))
        total = len(pdf_files)
        results = []
        fail_count = 0

        for i, pdf_path in enumerate(pdf_files):
            try:
                data = extract_invoice(pdf_path)
                data["_filename"] = pdf_path.name  # track source file
                results.append(data)
                self.after(0, self._log_success, pdf_path.name)
            except PDFReadError as e:
                fail_count += 1
                self.after(0, self._log_error, pdf_path.name, str(e))

            self.after(0, self._update_progress, i + 1, total)

        self.after(0, self._on_extraction_done, results, fail_count)

    def _on_extraction_done(
        self, results: list[dict], fail_count: int
    ) -> None:
        """Called when extraction finishes (main thread)."""
        self._set_running_state(False)
        self._results = results
        success_count = len(results)

        summary = f"Done: {success_count} succeeded"
        if fail_count > 0:
            summary += f", {fail_count} failed"
        self._log_info(f"\n{'='*40}\n{summary}")

        if success_count == 0:
            self._log_info("No invoices to export.")
            return

        # Check for duplicates
        duplicates = self._find_duplicates(results)
        if duplicates:
            dup_msg = "Duplicate invoice numbers detected:\n"
            for num, files in duplicates.items():
                dup_msg += f"  #{num}: {', '.join(files)}\n"
            self._log_info(f"\n[WARNING] {dup_msg}")
            messagebox.showwarning("Duplicate Invoices", dup_msg)

        # Build preview table
        self._build_preview_table(results)
        self._tabview.set("Preview")  # Switch to Preview tab

        # Enable export button
        self._btn_export.configure(state="normal")
        self._label_progress.configure(
            text=f"{success_count} invoices ready to export"
        )

    # ── Duplicate Detection ─────────────────────────────

    def _find_duplicates(self, results: list[dict]) -> dict[str, list[str]]:
        """Find duplicate invoice numbers. Returns {number: [filenames]}."""
        seen: dict[str, list[str]] = {}
        for r in results:
            num = r.get("number", "").strip()
            fname = r.get("_filename", "?")
            if num:
                seen.setdefault(num, []).append(fname)
        return {num: files for num, files in seen.items() if len(files) > 1}

    # ── Preview Table ───────────────────────────────────

    def _clear_preview(self) -> None:
        """Clear preview table."""
        for widget in self._preview_frame.winfo_children():
            widget.destroy()

    def _build_preview_table(self, results: list[dict]) -> None:
        """Build a table in the Preview tab showing extracted data."""
        self._clear_preview()

        headers = [
            "#", "Serial", "No.", "Date", "Company",
            "Tax Code", "Amount", "File",
        ]
        keys = [
            None, "serial", "number", "date", "company",
            "tax_code", "amount", "_filename",
        ]

        # Configure grid columns
        for col in range(len(headers)):
            self._preview_frame.grid_columnconfigure(col, weight=1 if col == 4 else 0)

        # Header row
        for col, header in enumerate(headers):
            lbl = ctk.CTkLabel(
                self._preview_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
            )
            lbl.grid(row=0, column=col, sticky="ew", padx=4, pady=(4, 8))

        # Duplicate numbers for highlighting
        dups = self._find_duplicates(results)

        # Data rows
        for row_idx, invoice in enumerate(results, start=1):
            is_dup = invoice.get("number", "") in dups
            text_color = "#e74c3c" if is_dup else None  # red for duplicates

            for col, key in enumerate(keys):
                if key is None:
                    value = str(row_idx)
                else:
                    value = invoice.get(key, "")

                # Truncate long values
                display = value[:30] + "..." if len(value) > 30 else value

                lbl = ctk.CTkLabel(
                    self._preview_frame,
                    text=display,
                    font=ctk.CTkFont(size=11),
                    text_color=text_color,
                    anchor="w",
                )
                lbl.grid(
                    row=row_idx, column=col, sticky="ew", padx=4, pady=1
                )

    # ── Export ──────────────────────────────────────────

    def _on_export_clicked(self) -> None:
        """Export button handler — show Save As dialog then export."""
        if not self._results:
            return

        output_file = self._ask_save_excel(len(self._results))
        if not output_file:
            self._log_info("Export cancelled.")
            return

        # Remove internal _filename key before exporting
        clean_results = [
            {k: v for k, v in r.items() if not k.startswith("_")}
            for r in self._results
        ]

        try:
            export_to_excel(clean_results, Path(output_file))
            self._log_info(
                f"\nExported {len(clean_results)} invoices -> "
                f"{Path(output_file).name}"
            )
            messagebox.showinfo(
                "Complete",
                f"Exported {len(clean_results)} invoice(s).\n"
                f"File: {Path(output_file).name}",
            )
            # Open the folder containing the file
            os.startfile(Path(output_file).parent)
        except ExcelWriteError as e:
            self._log_error("Excel", str(e))
            messagebox.showerror("Export Error", str(e))

    # ── UI State Helpers ────────────────────────────────

    def _set_running_state(self, running: bool) -> None:
        """Toggle button states."""
        self._is_running = running
        state = "disabled" if running else "normal"

        self._btn_start.configure(
            text="PROCESSING..." if running else "START EXTRACTION",
            state=state,
        )
        self._btn_browse.configure(state=state)

        if running:
            self._progress_bar.set(0)
            self._label_progress.configure(text="Processing...")

    def _update_progress(self, current: int, total: int) -> None:
        """Update progress bar and label."""
        self._progress_bar.set(current / total if total > 0 else 0)
        self._label_progress.configure(text=f"{current}/{total}")

    # ── Log Helpers ─────────────────────────────────────

    def _clear_log(self) -> None:
        self._log_textbox.configure(state="normal")
        self._log_textbox.delete("1.0", "end")
        self._log_textbox.configure(state="disabled")

    def _append_log(self, text: str) -> None:
        self._log_textbox.configure(state="normal")
        self._log_textbox.insert("end", text + "\n")
        self._log_textbox.see("end")
        self._log_textbox.configure(state="disabled")

    def _log_success(self, filename: str) -> None:
        self._append_log(f"[OK] {filename}")

    def _log_error(self, filename: str, error: str) -> None:
        self._append_log(f"[FAIL] {filename} - {error}")

    def _log_info(self, message: str) -> None:
        self._append_log(message)


if __name__ == "__main__":
    app = App()
    app.mainloop()
