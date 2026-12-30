import streamlit as st

from services import auth


def enter(email: str) -> None:
    st.session_state.user = email.strip().lower()
    st.rerun()


story, form = st.columns([1.15, 1], gap="large", vertical_alignment="center")
with story:
    st.html("<div class='hero'><div class='brand'>DocuMind</div><h1>Your Documents.<br>Understood.</h1>"
            "<p>Ask a question, get an answer, and see the page it came from.</p>"
            "<div class='quote'><span>Operating Systems Notes, page 14</span><blockquote>"
            "A deadlock can arise only if four conditions hold at the same time.</blockquote></div></div>")
with form:
    sign_in, create = st.tabs(["Sign in", "Create account"])
    with sign_in, st.form("sign_in", border=False):
        email = st.text_input("Email", key="email", placeholder="you@example.com", autocomplete="email")
        password = st.text_input("Password", key="password", type="password", autocomplete="current-password")
        if st.form_submit_button("Sign in", type="primary", width="stretch"):
            if auth.verify(email, password):
                enter(email)
            st.error("Email or password is incorrect.")
    with create, st.form("create", border=False):
        email = st.text_input("Email", key="new_email", placeholder="you@example.com", autocomplete="email")
        password = st.text_input("Password (8 characters or more)", key="new_password",
                                 type="password", autocomplete="new-password")
        st.caption("This is a student project. Don't reuse a password from another site.")
        if st.form_submit_button("Create account", type="primary", width="stretch"):
            error = auth.register(email, password)
            if not error:
                enter(email)
            st.error(error)
