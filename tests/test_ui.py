import pytest
from streamlit.testing.v1 import AppTest

from core import ai_provider
from services import document_service as docs
from tests.test_assistant import FakeProvider
from tests.test_documents import text_pdf
from utils.config import ROOT


def run(page=None, user="a@example.com"):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    if user:
        at.session_state["user"] = user
    at.run()
    if page:
        at.switch_page(f"views/{page}.py").run()
    assert not at.exception
    return at


def click(at, label):
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception


def test_signed_out_visitors_only_get_sign_in():
    at = run(user=None)
    assert not at.header
    at.text_input(key="email").input("a@example.com")
    at.text_input(key="password").input("password123")
    click(at, "Sign in")
    assert at.session_state["user"] == "a@example.com"


@pytest.mark.parametrize("page", ["overview", "documents", "assistant", "summaries", "settings", "about"])
def test_page_loads_with_no_documents(page):
    run(page)


def test_ask_and_summarise(monkeypatch):
    monkeypatch.setattr(ai_provider, "get_provider", FakeProvider)
    docs.add(1, "os.pdf", text_pdf())
    at = run("assistant")
    at.chat_input[0].set_value("What is deadlock?").run()
    assert len(at.chat_message) == 2
    at = run("summaries")
    click(at, "Generate summary")
    assert at.code
    run("overview")
    run("documents")


def test_demo_mode_loads(monkeypatch):
    monkeypatch.setenv("APP_MODE", "demo")
    run("overview")
