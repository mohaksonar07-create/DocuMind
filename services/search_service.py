from core import embeddings, vector_store
from core.chunker import split_page
from database.db_manager import connect


def ensure_index(doc_id: int) -> None:
    """Index a document once; also covers earlier uploads and a changed model."""
    with connect() as db:
        row = db.execute("SELECT model FROM indexed WHERE document_id = ?", (doc_id,)).fetchone()
        if row and row["model"] == embeddings.MODEL and vector_store.exists(doc_id):
            return
        pages = db.execute("SELECT page_number, text FROM pages WHERE document_id = ? ORDER BY page_number",
                           (doc_id,)).fetchall()
    chunks = [(p["page_number"], piece) for p in pages for piece in split_page(p["text"])]
    if not chunks:
        return
    vector_store.save(doc_id, embeddings.embed_passages([text for _, text in chunks]))
    with connect() as db:
        db.execute("DELETE FROM chunks WHERE document_id = ?", (doc_id,))
        db.executemany("INSERT INTO chunks VALUES (?, ?, ?, ?)",
                       [(doc_id, i, page, text) for i, (page, text) in enumerate(chunks)])
        db.execute("INSERT OR REPLACE INTO indexed VALUES (?, ?)", (doc_id, embeddings.MODEL))


def search(user_id: int, doc_ids: list, question: str, k: int = 5) -> list:
    """Closest passages across the chosen documents that belong to this user."""
    query = embeddings.embed_query(question)
    hits = []
    for doc_id in doc_ids:
        with connect() as db:
            doc = db.execute("SELECT name FROM documents WHERE id = ? AND user_id = ? AND status = 'Ready'",
                             (doc_id, user_id)).fetchone()
        if not doc:
            continue
        ensure_index(doc_id)
        for score, position in vector_store.search(doc_id, query, k):
            with connect() as db:
                row = db.execute("SELECT page_number, text FROM chunks WHERE document_id = ? AND position = ?",
                                 (doc_id, position)).fetchone()
            hits.append({"doc_id": doc_id, "score": score, "name": doc["name"], "page": row["page_number"], "text": row["text"]})
    hits = sorted(hits, key=lambda h: h["score"], reverse=True)[:k]
    return hits


def page_hits(user_id: int, doc_ids: list, cap: int = 150_000) -> list:
    """Whole pages for questions about entire documents. Each document gets an equal share."""
    hits, share = [], cap // max(len(doc_ids), 1)
    for doc_id in doc_ids:
        with connect() as db:
            rows = db.execute("SELECT d.name, p.page_number, p.text FROM pages p JOIN documents d "
                              "ON d.id = p.document_id WHERE d.id = ? AND d.user_id = ? AND p.text != '' "
                              "ORDER BY p.page_number", (doc_id, user_id)).fetchall()
        left = share
        for row in rows:
            if left <= 0:
                break
            hits.append({"doc_id": doc_id, "name": row["name"], "page": row["page_number"],
                         "text": row["text"][:left]})
            left -= len(row["text"])
    return hits
