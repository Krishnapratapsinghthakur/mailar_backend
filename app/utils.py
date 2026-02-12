import io
from fastapi import UploadFile
from pypdf import PdfReader


async def extract_text_from_pdf(file: UploadFile) -> str:
    """Read a PDF file and return its text content."""
    content = await file.read()
    pdf = PdfReader(io.BytesIO(content))
    text = ""
    for page in pdf.pages:
        text += page.extract_text() or ""
    return text
