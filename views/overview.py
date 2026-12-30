import html

import streamlit as st

from components import ui
from services import store

name = html.escape(st.session_state.user.split("@")[0])
with st.container(key="hero"):
    st.header("Welcome back to DocuMind", anchor=False)
    st.html(f"<p class='lead'>Hello {name}. Ask your PDFs a question and check the page behind the answer.</p>")
    upload, ask, _ = st.columns([1.5, 1.2, 2])
    if upload.button("Upload new document", type="primary", icon=":material/upload:", width="stretch"):
        st.switch_page("views/documents.py")
    if ask.button("Ask a question", icon=":material/forum:", width="stretch"):
        st.switch_page("views/assistant.py")

ui.stat_strip(store.stats())
left, right = st.columns([3, 2], gap="medium")
with left:
    st.subheader("Recent documents", anchor=False)
    ui.document_list(store.documents()[:4])
    st.subheader("Last question", anchor=False)
    ui.last_answer(store.messages())
with right:
    st.subheader("Recent activity", anchor=False)
    ui.activity_list(store.activity()[:5])
