import pytest

from core import ai_provider
from services import chat_service, document_service as docs, summary_service
from tests.test_documents import text_pdf


class FakeProvider:
    def generate(self, system, prompt):
        return "Four conditions are needed [1][9]."


@pytest.fixture
def doc(monkeypatch):
    monkeypatch.setattr(ai_provider, "get_provider", FakeProvider)
    docs.add(1, "os.pdf", text_pdf())
    return docs.list_documents(1)[0]["id"]


def test_answer_is_saved_with_real_sources_only(doc):
    chat_service.ask(1, [doc], "What does deadlock need?")
    assert [s["page"] for s in chat_service.messages(1)[-1]["sources"]] == [1]
    assert docs.count(1, "Question asked") == 1


def test_delete_removes_summaries_and_sources(doc):
    summary_service.create(1, doc, "Short")
    assert "Short" in summary_service.saved(1, doc)
    chat_service.ask(1, [doc], "Summarize this document")
    docs.delete(1, doc)
    assert summary_service.saved(1, doc) == {}
    assert chat_service.messages(1)[-1]["sources"] == []


def test_demo_limit(doc, monkeypatch):
    monkeypatch.setenv("APP_MODE", "demo")
    monkeypatch.setattr(chat_service, "PER_USER", 0)
    with pytest.raises(ai_provider.AIError):
        chat_service.ask(1, [doc], "deadlock")


def test_missing_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(ai_provider.AIError):
        ai_provider.get_provider()
