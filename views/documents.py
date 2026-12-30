import html

import streamlit as st

from components import ui
from services import store
from utils.config import is_demo, limits


@st.dialog("Document", width="large")
def view(doc: dict) -> None:
    st.text(doc["name"])
    data = store.file_bytes(doc)
    if data is None:
        st.error("The stored file is missing. Delete this entry and upload it again.")
        return
    st.download_button("Download", data, doc["name"], "application/pdf")
    if doc["status"] == "Failed":
        st.error(doc["error"])
        return
    pdf, text = st.tabs(["PDF", "Extracted text"])
    with pdf:
        st.pdf(data, height=500)
    with text:
        page = st.number_input("Page", 1, doc["pages"], 1)
        st.text(store.page_text(doc["id"], page) or "No text on this page.")


cap = limits()
ui.header("My Documents", "Upload, search and manage your PDFs.")
if is_demo():
    st.caption("Public demo: don't upload private files. Uploads can be wiped when the app restarts.")
st.session_state.setdefault("round", 0)
files = st.file_uploader(f"Upload PDFs, up to {cap['mb']} MB and {cap['pages']} pages each", type="pdf",
                         accept_multiple_files=True, key=f"upload{st.session_state['round']}")
if files:
    with st.spinner("Reading your files..."):
        st.session_state.results = [(f.name, *store.add(f.name, f.getvalue())) for f in files]
    st.session_state["round"] += 1  # a new key empties the uploader
    st.rerun()
for name, ok, message in st.session_state.pop("results", []):
    (st.success if ok else st.warning)(f"{name}: {message}")

query = st.text_input("Search", placeholder="Search by name", label_visibility="collapsed")
rows = [d for d in store.documents() if query.lower() in d["name"].lower()]
if not rows:
    st.caption("No matching documents." if query else "No documents yet.")
for d in rows:
    with st.container(border=True, key=f"doc{d['id']}"):
        info, open_, remove = st.columns([6, 1, 1], vertical_alignment="center")
        tone = "ok" if d["status"] == "Ready" else "warn"
        info.html(f"<div class='row'><p><b>{html.escape(d['name'])}</b><span>{d['date']}, {d['size']}, "
                  f"{d['pages']} pages</span></p><em class='{tone}'>{d['status']}</em></div>")
        if open_.button("Open", key=f"open{d['id']}"):
            view(d)
        with remove.popover("Delete"):
            if st.button("Delete file", key=f"del{d['id']}"):
                store.delete(d["id"])
                st.rerun()
