from io import BytesIO
from typing import Tuple
import filetype
from pdfminer.high_level import extract_text as pdf_extract_text
from docx import Document as DocxDocument

def guess_mime(filename: str, content_type: str | None, data: bytes) -> str:
    if content_type and content_type != "application/octet-stream":
        return content_type
    kind = filetype.guess(data)
    if kind:
        return kind.mime
    # Fallback by extension
    lower = filename.lower()
    if lower.endswith(".pdf"): return "application/pdf"
    if lower.endswith(".docx"): return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if lower.endswith(".txt"): return "text/plain"
    return "application/octet-stream"

def extract_text(filename: str, mime: str, data: bytes) -> Tuple[str, int]:
    """
    Returns (text, word_count). Gracefully degrades to empty text on failure.
    """
    try:
        if mime == "application/pdf":
            text = pdf_extract_text(BytesIO(data)) or ""
        elif mime in ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword"):
            doc = DocxDocument(BytesIO(data))
            text = "\n".join(p.text for p in doc.paragraphs) or ""
        elif mime.startswith("text/"):
            text = data.decode("utf-8", errors="replace")
        else:
            # Unknown; best effort: try UTF-8
            text = data.decode("utf-8", errors="replace")
    except Exception:
        text = ""
    words = len([w for w in text.split() if w.strip()])
    return text, words