"""Load text records from the supported document formats."""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader


class DocumentRecord(TypedDict):
    """A piece of extracted document text and its location."""

    text: str
    source: str
    page_or_section: str


def load_pdf(path: Path, filename: str) -> list[DocumentRecord]:
    """Extract one record per non-empty PDF page, using OCR for scanned pages."""
    records: list[DocumentRecord] = []
    reader = PdfReader(str(path))
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            records.append({"text": text, "source": filename, "page_or_section": f"page {page_number}"})
            continue

        try:
            import pytesseract
            from PIL import Image
        except ImportError:
            continue
        from pytesseract import TesseractError, TesseractNotFoundError

        for candidate in (
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ):
            if Path(candidate).is_file():
                pytesseract.pytesseract.tesseract_cmd = candidate
                break

        ocr_parts: list[str] = []
        for image in getattr(page, "images", []):
            try:
                pil_image = image.image
                if not isinstance(pil_image, Image.Image):
                    pil_image = Image.frombytes(
                        pil_image.mode,
                        pil_image.size,
                        pil_image.tobytes(),
                    )
                ocr_text = pytesseract.image_to_string(pil_image).strip()
                if ocr_text:
                    ocr_parts.append(ocr_text)
            except (OSError, ValueError, RuntimeError, TesseractError, TesseractNotFoundError):
                continue

        text = "\n".join(ocr_parts).strip()
        if text:
            records.append({"text": text, "source": filename, "page_or_section": f"page {page_number}"})
    return records


def load_docx(path: Path, filename: str) -> list[DocumentRecord]:
    """Extract one record per non-empty DOCX paragraph or table row."""
    records: list[DocumentRecord] = []
    document = Document(str(path))
    for paragraph_number, paragraph in enumerate(document.paragraphs, start=1):
        text = paragraph.text.strip()
        if text:
            records.append(
                {"text": text, "source": filename, "page_or_section": f"paragraph {paragraph_number}"}
            )
    for table_number, table in enumerate(document.tables, start=1):
        for row_number, row in enumerate(table.rows, start=1):
            values = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]
            if values:
                records.append(
                    {
                        "text": " | ".join(values),
                        "source": filename,
                        "page_or_section": f"table {table_number}, row {row_number}",
                    }
                )
    return records


def load_excel(path: Path, filename: str) -> list[DocumentRecord]:
    """Extract one record per non-empty worksheet row from an Excel workbook."""
    workbook = load_workbook(filename=str(path), read_only=True, data_only=True)
    records: list[DocumentRecord] = []
    try:
        for worksheet in workbook.worksheets:
            for row_number, row in enumerate(worksheet.iter_rows(values_only=True), start=1):
                values = [str(value).strip() for value in row if value is not None and str(value).strip()]
                if values:
                    records.append(
                        {
                            "text": " | ".join(values),
                            "source": filename,
                            "page_or_section": f"sheet {worksheet.title}, row {row_number}",
                        }
                    )
    finally:
        workbook.close()
    return records


def load_document(path: str | Path) -> list[DocumentRecord]:
    """Extract text records from a PDF, DOCX, XLSX, or XLSM document."""
    document_path = Path(path)
    if not document_path.is_file():
        raise FileNotFoundError(f"Document not found: {document_path}")

    filename = document_path.name
    extension = document_path.suffix.lower()
    if extension == ".pdf":
        return load_pdf(document_path, filename)
    if extension == ".docx":
        return load_docx(document_path, filename)
    if extension in {".xlsx", ".xlsm"}:
        return load_excel(document_path, filename)
    raise ValueError(f"Unsupported file format: {extension or '<none>'}")
