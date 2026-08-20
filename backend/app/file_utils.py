from io import BytesIO
from pathlib import Path

from docx import Document
from fastapi import HTTPException, UploadFile
from pypdf import PdfReader

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


async def extract_resume_text_from_file(upload_file: UploadFile) -> tuple[str, str]:
    """Read uploaded resume files and convert them into plain text."""
    filename = upload_file.filename or "uploaded_resume"
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload a PDF, DOCX, or TXT file.",
        )

    file_bytes = await upload_file.read()

    if extension == ".pdf":
        try:
            reader = PdfReader(BytesIO(file_bytes))
            extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Could not read PDF file: {exc}") from exc
    elif extension == ".docx":
        try:
            document = Document(BytesIO(file_bytes))
            extracted_text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Could not read DOCX file: {exc}") from exc
    else:
        extracted_text = file_bytes.decode("utf-8", errors="ignore")

    if not extracted_text.strip():
        raise HTTPException(status_code=400, detail="The uploaded file does not contain readable text.")

    return extracted_text.strip(), filename