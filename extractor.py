"""
extractor.py — Module trích xuất dữ liệu hóa đơn VAT Viettel Post từ PDF.

Sử dụng pdfplumber để đọc text, regex để parse 10 trường thông tin.
Tối ưu cho template hóa đơn Viettel Post 2024–2025.
"""

import re
from pathlib import Path

import pdfplumber


class PDFReadError(Exception):
    """Raised khi pdfplumber không thể mở hoặc đọc file PDF."""
    pass


# Thứ tự các trường trong dict output
INVOICE_FIELDS = [
    "serial", "number", "date", "buyer_name", "company",
    "tax_code", "person_id", "budget_code", "address", "amount",
]


def extract_invoice(pdf_path: Path) -> dict:
    """
    Đọc và parse hóa đơn VAT từ file PDF.

    Args:
        pdf_path: Đường dẫn đến file PDF.

    Returns:
        Dict với 10 trường. Trường không tìm thấy trả về "".

    Raises:
        PDFReadError: Khi không thể mở/đọc file PDF.
    """
    text = _read_pdf_text(pdf_path)

    return {
        "serial": _extract_serial(text),
        "number": _extract_number(text),
        "date": _extract_date(text),
        "buyer_name": _extract_buyer_name(text),
        "company": _extract_company(text),
        "tax_code": _extract_tax_code(text),
        "person_id": _extract_person_id(text),
        "budget_code": _extract_budget_code(text),
        "address": _extract_address(text),
        "amount": _extract_amount(text),
    }


def _read_pdf_text(pdf_path: Path) -> str:
    """Mở PDF và ghép text tất cả pages thành 1 string."""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            pages_text = []
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            full_text = "\n".join(pages_text)
            if not full_text.strip():
                raise PDFReadError(f"PDF không chứa text: {pdf_path.name}")
            return full_text
    except PDFReadError:
        raise
    except Exception as e:
        raise PDFReadError(f"Không đọc được PDF: {pdf_path.name} ({e})")


def _extract_serial(text: str) -> str:
    """Ký hiệu (Serial) — vd: '1K25TAN'"""
    match = re.search(r"Ký hiệu \(Serial\):\s*(\S+)", text)
    return match.group(1).strip() if match else ""


def _extract_number(text: str) -> str:
    """Số hóa đơn (No.) — vd: '1706672'"""
    match = re.search(r"Số \(No\.\):\s*(\d+)", text)
    return match.group(1).strip() if match else ""


def _extract_date(text: str) -> str:
    """
    Ngày hóa đơn — parse 3 groups rồi format DD/MM/YYYY.
    Text mẫu: 'Ngày (date) 31 tháng (month) 10 năm (year) 2025'
    """
    match = re.search(
        r"Ngày \(date\)\s*(\d+)\s*tháng \(month\)\s*(\d+)\s*năm \(year\)\s*(\d+)",
        text,
    )
    if match:
        day = int(match.group(1))
        month = int(match.group(2))
        year = match.group(3)
        return f"{day:02d}/{month:02d}/{year}"
    return ""


def _extract_buyer_name(text: str) -> str:
    """
    Họ tên người mua hàng — có thể trống.
    Text mẫu: 'Họ tên người mua hàng (Buyer name):'
    """
    match = re.search(
        r"Họ tên người mua.*?Buyer name\):\s*(.+?)(?:\n|$)", text
    )
    if match:
        value = match.group(1).strip()
        # Loại bỏ nếu giá trị thực chất là label dòng tiếp theo
        if value and not value.startswith("Tên đơn vị"):
            return value
    return ""


def _extract_company(text: str) -> str:
    """Tên đơn vị mua — vd: 'CÔNG TY TNHH ALLSHIP'"""
    match = re.search(
        r"Tên đơn vị \(Company name\):\s*(.+?)(?:\n|$)", text
    )
    return match.group(1).strip() if match else ""


def _extract_tax_code(text: str) -> str:
    """
    Mã số thuế bên MUA — lấy MST thứ 2 trong text.
    MST thứ 1 = bên bán (Viettel: 0104093672).
    MST thứ 2 = bên mua (vd: 0317877801).
    """
    all_tax = re.findall(r"Mã số thuế \(Tax code\):\s*(\d[\d-]+)", text)
    if len(all_tax) >= 2:
        return all_tax[1].strip()
    elif len(all_tax) == 1:
        return all_tax[0].strip()
    return ""


def _extract_person_id(text: str) -> str:
    """Mã định danh cá nhân — thường trống."""
    match = re.search(
        r"Mã định danh cá nhân \(ID\):\s*(.+?)(?:\n|$)", text
    )
    if match:
        value = match.group(1).strip()
        # Loại bỏ nếu giá trị là label dòng tiếp theo
        if value and not value.startswith("Mã đơn vị"):
            return value
    return ""


def _extract_budget_code(text: str) -> str:
    """Mã đơn vị quan hệ ngân sách (Budget unit code) — thường trống."""
    match = re.search(
        r"Mã đơn vị quan hệ ngân sách.*?:\s*(.+?)(?:\n|$)", text
    )
    if match:
        value = match.group(1).strip()
        # Loại bỏ nếu giá trị là label dòng tiếp theo
        if value and not value.startswith("Địa chỉ"):
            return value
    return ""


def _extract_address(text: str) -> str:
    """
    Địa chỉ bên MUA — lấy Address thứ 2 trong text.
    Address thứ 1 = bên bán (Viettel).
    Address thứ 2 = bên mua.
    """
    all_addr = re.findall(r"Địa chỉ \(Address\):\s*(.+?)(?:\n|$)", text)
    if len(all_addr) >= 2:
        return all_addr[1].strip()
    elif len(all_addr) == 1:
        return all_addr[0].strip()
    return ""


def _extract_amount(text: str) -> str:
    """
    Tổng cộng tiền thanh toán (Total payment) — đã bao gồm VAT.
    KHÔNG dùng 'Cộng tiền hàng (Total amount)' vì chưa bao gồm VAT.
    Strip dấu '.' phân cách ngàn → trả về raw number string.
    Vd: '30.000' → '30000'
    """
    match = re.search(
        r"Tổng cộng tiền thanh toán \(Total payment\):\s*([\d.]+)", text
    )
    if match:
        return match.group(1).replace(".", "").strip()
    return ""
