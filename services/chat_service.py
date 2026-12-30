import json

from core import ai_provider, rag_engine
from database.db_manager import connect
from services import search_service
from utils.config import is_demo

PER_USER, EVERYONE = 10, 200  # demo requests per day, to protect the shared free quota


def check_allowance(user_id: int) -> None:
    if not is_demo():
        return
    today = ("SELECT COUNT(*) FROM activity WHERE event IN ('Question asked', 'Summary created') "
             "AND date(created_at) = date('now', 'localtime')")
    with connect() as db:
        mine = db.execute(today + " AND user_id = ?", (user_id,)).fetchone()[0]
        total = db.execute(today).fetchone()[0]
    if mine >= PER_USER or total >= EVERYONE:
        raise ai_provider.AIError("The demo's daily limit is reached. Please try again tomorrow.")


def messages(user_id: int) -> list:
    with connect() as db:
        rows = db.execute("SELECT role, content, sources FROM messages WHERE user_id = ? ORDER BY id",
                          (user_id,)).fetchall()
    return [{"role": r["role"], "content": r["content"], "sources": json.loads(r["sources"])} for r in rows]


def clear(user_id: int) -> None:
    with connect() as db:
        db.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))


def ask(user_id: int, doc_ids: list, question: str) -> None:
    check_allowance(user_id)
    provider = ai_provider.get_provider()
    past = [m["content"] for m in messages(user_id) if m["role"] == "user"]
    earlier = past[-1] if past and len(question.split()) <= 6 else ""  # short follow-up
    if rag_engine.WHOLE.search(question):
        hits = search_service.page_hits(user_id, doc_ids)
    else:
        hits = search_service.search(user_id, doc_ids, f"{earlier} {question}".strip())
    if not hits:
        raise ai_provider.AIError("No readable text in the selected documents.")
    answer = provider.generate(rag_engine.SYSTEM, rag_engine.prompt(question, hits, earlier))
    answer = answer.replace("![", "[")  # never load images named by a document
    sources = rag_engine.cited(answer, hits)
    with connect() as db:
        insert = "INSERT INTO messages(user_id, role, content, sources) VALUES (?, ?, ?, ?)"
        db.execute(insert, (user_id, "user", question, "[]"))
        db.execute(insert, (user_id, "assistant", answer, json.dumps(sources)))
        db.execute("INSERT INTO activity(user_id, event, name) VALUES (?, 'Question asked', ?)",
                   (user_id, hits[0]["name"]))
