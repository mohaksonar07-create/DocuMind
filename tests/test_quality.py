import re

from components import ui
from core import rag_engine
from services import auth, document_service as docs, search_service
from tests.test_documents import text_pdf
from utils.config import ROOT


def test_account_rules():
    assert auth.register("not-an-email", "password123")
    assert auth.register("b@example.com", "short")
    assert auth.register(" A@Example.com", "password123")  # already registered
    assert auth.verify("A@EXAMPLE.COM", "password123")
    assert not auth.verify("a@example.com", "wrong-password")


def test_citations_understand_lists_and_ranges():
    hits = [{"doc_id": 1, "name": "x", "page": n, "text": "t"} for n in range(1, 6)]
    assert [s["n"] for s in rag_engine.cited("A [1, 3] and B [3-5] but not [9].", hits)] == [1, 3, 4, 5]


def test_every_chosen_document_gets_a_share():
    docs.add(1, "one.pdf", text_pdf("alpha " * 9))
    docs.add(1, "two.pdf", text_pdf("beta " * 9))
    ids = [d["id"] for d in docs.list_documents(1)]
    assert {h["doc_id"] for h in search_service.page_hits(1, ids, cap=20)} == set(ids)


def test_preview_has_no_markdown_symbols():
    assert ui.plain("## Title\n**Bold** and `code`\n* point") == "Title\nBold and code\npoint"


def test_example_env_holds_no_key():
    assert re.search(r"^GEMINI_API_KEY=\s*$", (ROOT / ".env.example").read_text(), re.M)
