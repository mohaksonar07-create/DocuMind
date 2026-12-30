import streamlit as st

from components import ui
from core.ai_provider import AIError
from core.embeddings import EmbeddingError
from services import store

ui.header("AI Assistant", "Answers come from your documents, with page numbers.")
ready = {d["id"]: d["name"] for d in store.documents() if d["status"] == "Ready"}
if not ready:
    st.info("Upload a PDF with selectable text to get started.")
    st.stop()
chosen = st.multiselect("Asking about", list(ready), default=list(ready)[:1], format_func=ready.get)
st.caption("Text from your files is sent to Google Gemini to write answers, so avoid private documents.")
for message in store.messages():
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["sources"] and st.session_state["show_sources"]:
            with st.expander(f"Sources ({len(message['sources'])})"):
                for s in message["sources"]:
                    ui.source_card(s["n"], s["name"], s["page"], s["text"])
st.session_state.setdefault("turn", 0)
picked = st.pills("Suggested questions", ["What is this document about?", "Explain the important concepts",
                                          "List the key points", "What are the conclusions?"],
                  key=f"pick{st.session_state.turn}")
question = st.chat_input("Ask about these documents", disabled=not chosen) or picked
if question and chosen:
    st.session_state.turn += 1
    st.chat_message("user").text(question)
    try:
        with st.spinner("Reading your documents..."):
            store.ask(chosen, question)
        st.rerun()
    except (AIError, EmbeddingError) as error:
        st.error(str(error))
