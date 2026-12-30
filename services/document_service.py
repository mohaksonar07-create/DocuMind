import hashlib
import json
import uuid
from datetime import datetime

from core import embeddings, vector_store
from core.document_processor import DocumentError, Rejected, extract_pages, validate
from database.db_manager import connect
from services import search_service
from utils.config import ROOT, limits

UPLOADS = ROOT / "data" / "uploads"


def _query(sql: str, *args) -> list:
    with connect() as db:
        return db.execute(sql, args).fetchall()


def _log(db, user_id: int, event: str, name: str) -> None:
    db.execute("INSERT INTO activity(user_id, event, name) VALUES (?, ?, ?)", (user_id, event, name))


def add(user_id: int, name: str, data: bytes) -> tuple:
    """Validate, extract and store one file. Returns (success, message)."""
    cap = limits()
    digest = hashlib.sha256(data).hexdigest()
    try:
        validate(name, data, cap["mb"])
        if _query("SELECT 1 FROM documents WHERE user_id = ? AND sha256 = ?", user_id, digest):
            raise Rejected("You have already uploaded this file.")
        if len(list_documents(user_id)) >= cap["docs"]:
            raise Rejected(f"Limit of {cap['docs']} documents reached. Delete one first.")
        try:
            pages = extract_pages(data, cap["pages"])
            status, error = ("Ready" if any(pages) else "No text found"), ""
        except DocumentError as exc:
            pages, status, error = [], "Failed", str(exc)
    except Rejected as exc:
        return False, str(exc)

    UPLOADS.mkdir(parents=True, exist_ok=True)
    stored = UPLOADS / f"{uuid.uuid4().hex}.pdf"  # never build a path from the user's file name
    stored.write_bytes(data)
    try:
        with connect() as db:
            doc_id = db.execute(
                "INSERT INTO documents(user_id, name, file, sha256, size, pages, status, error) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (user_id, name, stored.name, digest, len(data), len(pages), status, error)).lastrowid
            db.executemany("INSERT INTO pages VALUES (?, ?, ?)",
                           [(doc_id, number, text) for number, text in enumerate(pages, 1)])
            _log(db, user_id, "Document uploaded", name)
    except Exception:
        stored.unlink(missing_ok=True)
        raise
    if status == "Ready":
        try:
            search_service.ensure_index(doc_id)
        except embeddings.EmbeddingError:
            pass  # searching retries this and shows the reason
    return status == "Ready", error or status


def _day(stamp: str, pattern: str = "%d %b %Y") -> str:
    return datetime.fromisoformat(stamp).strftime(pattern)


def list_documents(user_id: int) -> list:
    rows = _query("SELECT * FROM documents WHERE user_id = ? ORDER BY id DESC", user_id)
    return [{**dict(r), "date": _day(r["created_at"]),
             "size": f"{r['size'] / 1048576:.1f} MB" if r["size"] >= 104858 else f"{r['size'] // 1024 + 1} KB"}
            for r in rows]


def delete(user_id: int, doc_id: int) -> None:
    with connect() as db:
        row = db.execute("SELECT name, file FROM documents WHERE id = ? AND user_id = ?",
                         (doc_id, user_id)).fetchone()
        if not row:
            return
        db.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        for message in db.execute("SELECT id, sources FROM messages WHERE user_id = ?", (user_id,)).fetchall():
            kept = [s for s in json.loads(message["sources"]) if s["doc_id"] != doc_id]
            db.execute("UPDATE messages SET sources = ? WHERE id = ?", (json.dumps(kept), message["id"]))
        _log(db, user_id, "Document deleted", row["name"])
    (UPLOADS / row["file"]).unlink(missing_ok=True)
    vector_store.delete(doc_id)


def clear(user_id: int) -> None:
    for doc in list_documents(user_id):
        delete(user_id, doc["id"])
    with connect() as db:
        # Usage rows stay (without file names) so the demo limit cannot be reset.
        db.execute("DELETE FROM activity WHERE user_id = ? AND event LIKE 'Document%'", (user_id,))
        db.execute("UPDATE activity SET name = 'Removed document' WHERE user_id = ?", (user_id,))


def file_bytes(file: str):
    path = UPLOADS / file
    return path.read_bytes() if path.exists() else None


def page_text(user_id: int, doc_id: int, page: int) -> str:
    rows = _query("SELECT text FROM pages JOIN documents d ON d.id = document_id "
                  "WHERE d.user_id = ? AND d.id = ? AND page_number = ?", user_id, doc_id, page)
    return rows[0]["text"] if rows else ""


def activity(user_id: int) -> list:
    rows = _query("SELECT * FROM activity WHERE user_id = ? ORDER BY id DESC LIMIT 8", user_id)
    return [(r["event"], r["name"], _day(r["created_at"], "%d %b")) for r in rows]


def count(user_id: int, event: str) -> int:
    return _query("SELECT COUNT(*) FROM activity WHERE user_id = ? AND event = ?", user_id, event)[0][0]
