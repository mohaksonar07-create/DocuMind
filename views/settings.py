import streamlit as st

from components import ui
from services import store
from utils.config import has_key, is_demo

ui.header("Settings", "Provider, preferences and data.")
st.subheader("AI provider", anchor=False)
st.markdown("**Gemini**, free tier")
if has_key("gemini"):
    st.success("API key: Configured")
else:
    st.warning("API key: Missing. Add GEMINI_API_KEY to .env or the app's secrets.")
st.caption("Use a key from a Google project without billing, so it can't be charged.")
st.caption(f"Mode: {'Public demo' if is_demo() else 'Local'}")
st.subheader("Preferences", anchor=False)
st.toggle("Show sources under answers", key="show_sources")
st.subheader("Data", anchor=False)
if st.button("Clear chat history"):
    store.clear_chat()
    st.toast("Chat history cleared")
sure = st.checkbox("I want to remove all documents")
if st.button("Clear document data", disabled=not sure):
    store.clear_documents()
    st.toast("Documents cleared")
