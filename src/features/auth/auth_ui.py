import streamlit as st

from src.features.auth.auth_service import login_user, register_user
from src.utils.session import clear_login, persist_login


def render_auth_page() -> None:
    st.title("Team Titan To-Do")
    login_tab, signup_tab = st.tabs(["Log In", "Sign Up"])

    with login_tab, st.form("login_form"):
        email = st.text_input("Email or Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log In", use_container_width=True)

        if submitted:
            res = login_user(email, password)
            if not res["ok"]:
                st.error(res["error"] or "Invalid login credentials.")
            else:
                persist_login(res["data"])
                st.rerun()

    with signup_tab, st.form("signup_form"):
        new_email = st.text_input("Email or Username")
        new_password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Create Account", use_container_width=True)

        if submitted:
            res = register_user(new_email, new_password)
            if not res["ok"]:
                st.error(res["error"] or "Unable to create account.")
            else:
                persist_login(res["data"])
                st.rerun()


def render_logout_button() -> None:
    if st.sidebar.button("Log Out", use_container_width=True):
        clear_login()
        st.rerun()
