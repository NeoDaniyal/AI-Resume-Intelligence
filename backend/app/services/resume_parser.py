import re
from io import BytesIO
import fitz
from docx import Document
from docx.opc.exceptions import PackageNotFoundError


def _clean_extracted_text(raw_text: str) -> str:
    # Normalize Windows line endings and collapse excessive blank lines
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in normalized.split("\n")]
    cleaned = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", cleaned).strip()


def extract_pdf_text(file_content: bytes) -> str:
    """Extract selectable text from a PDF file in natural reading order using PyMuPDF."""
    if not file_content:
        raise ValueError("Uploaded PDF file is empty.")

    try:
        with fitz.open(stream=file_content, filetype="pdf") as pdf_document:
            if pdf_document.is_encrypted:
                raise ValueError(
                    "Uploaded PDF is password-protected. Please upload an unlocked PDF."
                )
            pages_text = [
                page.get_text("text", sort=True)
                for page in pdf_document
            ]
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to read PDF file. The file may be corrupted.") from exc

    extracted = _clean_extracted_text("\n".join(pages_text))
    if not extracted:
        raise ValueError(
            "No selectable text found in the PDF. Scanned image-only PDFs are not supported."
        )
    return extracted


def extract_docx_text(file_content: bytes) -> str:
    """Extract text from a DOCX file including headers, body paragraphs, and tables."""
    if not file_content:
        raise ValueError("Uploaded DOCX file is empty.")

    try:
        document = Document(BytesIO(file_content))
    except (PackageNotFoundError, Exception) as exc:
        raise ValueError("Unable to read DOCX file. The file may be corrupted.") from exc

    blocks: list[str] = []

    # 1. Extract header/footer text (frequently holds candidate name & contact details)
    for section in document.sections:
        for header_para in section.header.paragraphs:
            if header_para.text.strip():
                blocks.append(header_para.text.strip())

    # 2. Extract main body paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            blocks.append(paragraph.text.strip())

    # 3. Extract table cells while deduplicating merged cells
    seen_cells = set()
    for table in document.tables:
        for row in table.rows:
            row_items: list[str] = []
            for cell in row.cells:
                if cell._tc in seen_cells:
                    continue
                seen_cells.add(cell._tc)
                cell_text = " ".join(
                    p.text.strip() for p in cell.paragraphs if p.text.strip()
                )
                if cell_text:
                    row_items.append(cell_text)
            if row_items:
                blocks.append(" | ".join(row_items))

    extracted = _clean_extracted_text("\n".join(blocks))
    if not extracted:
        raise ValueError("No readable text found inside the DOCX document.")
    return extracted


def extract_text(file_content: bytes, extension: str) -> str:
    ext = (extension or "").strip().lower()
    if ext and not ext.startswith("."):
        ext = f".{ext}"

    if ext == ".pdf":
        return extract_pdf_text(file_content)
    if ext == ".docx":
        return extract_docx_text(file_content)
    raise ValueError(f"Unsupported document format '{extension}'. Only PDF and DOCX are supported.")