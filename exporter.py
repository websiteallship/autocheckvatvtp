"""
exporter.py — Module xuất dữ liệu hóa đơn VAT ra file Excel (.xlsx).

Sử dụng openpyxl để tạo file Excel có định dạng chuyên nghiệp:
- Header: bold, màu xanh, chữ trắng
- Data: alternating row fill, number format cho amount
- 11 cột: STT + 10 trường dữ liệu
"""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


class ExcelWriteError(Exception):
    """Raised khi không thể ghi file Excel."""
    pass


# Header labels (11 cột: A=STT, B-K=data)
HEADERS = [
    "STT", "Ký hiệu", "Số HĐ", "Ngày HĐ",
    "Họ tên người mua", "Tên đơn vị", "Mã số thuế",
    "Mã ĐD cá nhân", "Mã ĐV QHNS", "Địa chỉ", "Thành tiền",
]

# Dict key → column order (B-K)
COLUMN_ORDER = [
    "serial", "number", "date", "buyer_name", "company",
    "tax_code", "person_id", "budget_code", "address", "amount",
]

# Column widths
COLUMN_WIDTHS = {
    "A": 6, "B": 14, "C": 12, "D": 14, "E": 25,
    "F": 30, "G": 16, "H": 20, "I": 18, "J": 40, "K": 15,
}

# Styles
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=11)
HEADER_FILL = PatternFill("solid", fgColor="2E75B6")
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)

DATA_FONT = Font(name="Arial", size=10)
DATA_ALIGN = Alignment(vertical="center", wrap_text=True)

ROW_FILL_EVEN = PatternFill("solid", fgColor="FFFFFF")
ROW_FILL_ODD = PatternFill("solid", fgColor="F2F2F2")

THIN_BORDER = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)


def export_to_excel(results: list[dict], output_path: Path) -> None:
    """
    Xuất danh sách hóa đơn ra file Excel.

    Args:
        results: Danh sách dict từ extract_invoice(). Có thể rỗng.
        output_path: Đường dẫn file .xlsx sẽ tạo.

    Raises:
        ExcelWriteError: Khi không thể ghi file.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Hóa đơn VAT"

    _write_header(ws)
    _write_data_rows(ws, results)
    _set_column_widths(ws)
    ws.freeze_panes = "A2"  # Freeze header row

    _save_workbook(wb, output_path)


def _write_header(ws) -> None:
    """Ghi header row với styling."""
    for col_idx, header in enumerate(HEADERS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = HEADER_ALIGN
        cell.border = THIN_BORDER
    ws.row_dimensions[1].height = 30


def _write_data_rows(ws, results: list[dict]) -> None:
    """Ghi data rows với alternating fill."""
    for row_idx, invoice in enumerate(results, start=2):
        # STT (column A)
        stt_cell = ws.cell(row=row_idx, column=1, value=row_idx - 1)
        stt_cell.alignment = Alignment(horizontal="center", vertical="center")

        # Data columns (B-K)
        for col_offset, key in enumerate(COLUMN_ORDER):
            col_idx = col_offset + 2  # B=2, C=3, ..., K=11
            value = invoice.get(key, "")

            # Amount: convert to int for number formatting
            if key == "amount" and value:
                try:
                    value = int(value)
                except ValueError:
                    pass

            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = DATA_FONT
            cell.alignment = DATA_ALIGN
            cell.border = THIN_BORDER

            # Amount column: right-align + number format
            if key == "amount":
                cell.alignment = Alignment(
                    horizontal="right", vertical="center"
                )
                cell.number_format = "#,##0"

        # Alternating row fill
        fill = ROW_FILL_ODD if row_idx % 2 == 0 else ROW_FILL_EVEN
        for col in range(1, len(HEADERS) + 1):
            ws.cell(row=row_idx, column=col).fill = fill
            ws.cell(row=row_idx, column=col).border = THIN_BORDER

        ws.row_dimensions[row_idx].height = 22


def _set_column_widths(ws) -> None:
    """Đặt column widths theo spec."""
    for col_letter, width in COLUMN_WIDTHS.items():
        ws.column_dimensions[col_letter].width = width


def _save_workbook(wb: Workbook, output_path: Path) -> None:
    """Lưu workbook, tạo thư mục nếu cần."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(output_path))
    except PermissionError:
        raise ExcelWriteError(
            f"Không có quyền ghi hoặc file đang mở: {output_path.name}"
        )
    except Exception as e:
        raise ExcelWriteError(f"Lỗi ghi file Excel: {e}")
