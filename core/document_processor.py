import io

from pypdf import PdfReader


class DocumentError(Exception):
    """The file was saved but cannot be read."""


class Rejected(Exception):
    """The file is not accepted at all."""


def validate(name: str, data: bytes, max_mb: int) -> None:
    if not name.lower().endswith(".pdf") or b"%PDF-" not in data[:1024]:
        raise Rejected("This is not a PDF file.")
    if len(data) > max_mb * 1024 * 1024:
        raise Rejected(f"Larger than the {max_mb} MB limit.")


def extract_pages(data: bytes, max_pages: int) -> list:
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted and not reader.decrypt(""):
            raise DocumentError("Password-protected PDF.")
        if len(reader.pages) > max_pages:
            raise Rejected(f"More than {max_pages} pages.")
        # Some PDFs yield characters SQLite cannot store, so drop those.
        return [(p.extract_text() or "").encode("utf-8", "ignore").decode().strip() for p in reader.pages]
    except (DocumentError, Rejected):
        raise
    except Exception as exc:
        raise DocumentError("The PDF is damaged or could not be read.") from exc
