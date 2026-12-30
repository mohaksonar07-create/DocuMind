import streamlit as st

from components import ui
from core.ai_provider import AIError
from services import store
from services.summary_service import KINDS

ui.header("Summaries", "Short, detailed, bullet-point or key takeaways.")
ready = {d["id"]: d["name"] for d in store.documents() if d["status"] == "Ready"}
if not ready:
    st.info("Upload a PDF with selectable text to get started.")
    st.stop()
doc_id = st.selectbox("Document", list(ready), format_func=ready.get)
kind = st.segmented_control("Type", list(KINDS), default="Short") or "Short"
saved = store.summaries(doc_id)
if st.button("Generate again" if kind in saved else "Generate summary", type="primary"):
    try:
        with st.spinner("Summarising..."):
            store.summarise(doc_id, kind)
        st.rerun()
    except AIError as error:
        st.error(str(error))
if kind in saved:
    with st.container(border=True):
        st.markdown(saved[kind])
    with st.expander("Copy text"):
        with st.container(key="summary"):
            st.code(saved[kind], language=None, wrap_lines=True)  # built-in copy button
