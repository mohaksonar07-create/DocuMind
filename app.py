import streamlit as st

from components import ui
from utils.config import ROOT, is_demo

st.set_page_config(page_title="DocuMind", page_icon=":material/description:", layout="wide")
if is_demo():  # visitors should never see file paths or tracebacks
    st.set_option("client.showErrorDetails", "none")
st.html(ROOT / "assets" / "styles.css")
if "user" not in st.session_state:
    st.navigation([st.Page("views/login.py", title="Sign in")], position="hidden").run()
    st.stop()
st.logo(str(ROOT / "assets" / "logo.svg"), size="large")
# Re-assigning keeps this preference alive when the visitor changes page.
st.session_state["show_sources"] = st.session_state.get("show_sources", True)

PAGES = [("overview", "Overview", "dashboard"), ("documents", "My Documents", "folder"),
         ("assistant", "AI Assistant", "forum"), ("summaries", "Summaries", "article"),
         ("settings", "Settings", "settings"), ("about", "About Project", "info")]
page = st.navigation([st.Page(f"views/{f}.py", title=t, icon=f":material/{i}:", default=f == "overview")
                      for f, t, i in PAGES])
ui.sidebar_footer()
page.run()
