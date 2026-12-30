import html
import re

import streamlit as st

from utils.config import is_demo


def header(title: str, subtitle: str) -> None:
    st.header(title, anchor=False)
    st.html(f"<div class='sub'>{subtitle}</div>")


def stat_strip(stats: dict) -> None:
    icons = {"Documents": "description", "Questions asked": "forum", "Summaries": "article"}
    cards = "".join(f"<div><i class='ms'>{icons[k]}</i><p><b>{v}</b><span>{k}</span></p></div>"
                    for k, v in stats.items())
    st.html(f"<div class='stats'>{cards}</div>")


def _panel(rows: list, empty: str) -> None:
    body = "".join(rows) or f"<div class='row'>{empty}</div>"
    st.html(f"<div class='panel'>{body}</div>")


def document_list(docs: list) -> None:
    rows = []
    for d in docs:
        tone = "ok" if d["status"] == "Ready" else "warn"
        rows.append(f"<div class='row'><i class='ms'>picture_as_pdf</i><p><b>{html.escape(d['name'])}</b>"
                    f"<span>{d['date']}, {d['pages']} pages</span></p><em class='{tone}'>{d['status']}</em></div>")
    _panel(rows, "No documents yet. Upload a PDF to get started.")


def activity_list(items: list) -> None:
    icons = {"Question asked": "chat_bubble", "Document deleted": "delete", "Summary created": "auto_awesome"}
    _panel([f"<div class='row'><i class='ms'>{icons.get(what, 'upload_file')}</i><p><b>{what}</b>"
            f"<span>{html.escape(name)}, {when}</span></p></div>" for what, name, when in items],
           "No activity yet.")


def plain(text: str, limit: int = 400) -> str:
    """Drop Markdown symbols for the short preview on Overview."""
    text = re.sub(r"\*\*|`|^#+ *|^ *[*-] +", "", text, flags=re.M)
    return text[:limit] + ("…" if len(text) > limit else "")


def last_answer(messages: list) -> None:
    if len(messages) < 2:
        _panel([], "No questions yet. Ask one in AI Assistant.")
        return
    question, answer = messages[-2], messages[-1]
    quote = ""
    if answer["sources"]:
        s = answer["sources"][0]
        quote = (f"<blockquote>{html.escape(s['text'][:240])}</blockquote>"
                 f"<small>{html.escape(s['name'])}, page {s['page']}</small>")
    st.html(f"<div class='panel last'><b>{html.escape(question['content'])}</b>"
            f"<p>{html.escape(plain(answer['content']))}</p>{quote}</div>")


def source_card(number: int, name: str, page: int, excerpt: str) -> None:
    st.html(f"<div class='source'><span class='tab'>[{number}] p. {page}</span>"
            f"<blockquote>{html.escape(excerpt)}</blockquote><small>{html.escape(name)}</small></div>")


def sidebar_footer() -> None:
    email = st.session_state.user
    name = html.escape(email.split("@")[0])
    with st.sidebar.container(key="profile"):
        st.html(f"<div class='me'><i>{name[0].upper()}</i><div><b>{name}</b>"
                f"<span>{html.escape(email)}</span></div></div>")
        if is_demo():
            st.caption("Public demo. Please don't upload private files.")
        if st.button("Sign out", icon=":material/logout:", width="stretch"):
            st.session_state.clear()
            st.rerun()
