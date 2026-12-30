"""What the views call: adds the signed-in user to every data request."""
import streamlit as st

from database.db_manager import connect
from services import chat_service, document_service as docs, summary_service


def user_id() -> int:
    with connect() as db:
        row = db.execute("SELECT id FROM users WHERE email = ?", (st.session_state.user,)).fetchone()
    if not row:  # the database was reset while this session stayed open
        st.session_state.clear()
        st.rerun()
    return row["id"]


def documents() -> list:
    return docs.list_documents(user_id())


def add(name: str, data: bytes) -> tuple:
    return docs.add(user_id(), name, data)


def delete(doc_id: int) -> None:
    docs.delete(user_id(), doc_id)


def clear_documents() -> None:
    docs.clear(user_id())


def file_bytes(doc: dict):
    return docs.file_bytes(doc["file"])


def page_text(doc_id: int, page: int) -> str:
    return docs.page_text(user_id(), doc_id, page)


def activity() -> list:
    return docs.activity(user_id())


def stats() -> dict:
    uid = user_id()
    return {"Documents": len(docs.list_documents(uid)),
            "Questions asked": docs.count(uid, "Question asked"),
            "Summaries": docs.count(uid, "Summary created")}


def messages() -> list:
    return chat_service.messages(user_id())


def ask(doc_ids: list, question: str) -> None:
    chat_service.ask(user_id(), doc_ids, question)


def clear_chat() -> None:
    chat_service.clear(user_id())


def summaries(doc_id: int) -> dict:
    return summary_service.saved(user_id(), doc_id)


def summarise(doc_id: int, kind: str) -> None:
    summary_service.create(user_id(), doc_id, kind)
