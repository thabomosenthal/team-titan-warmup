import streamlit as st
# TODO: uncomment next import line when backend services is wired in
# from src.features.auth.auth_service import signup_user, verify_login

def render_auth_page() -> None:
  st.title("Team Titan To-Do")
  login_tab, signup_tab = st.tabs(["Log In", "Sign Up"])

  with login_tab:
    with st.form("login_form"):
      email = st.text_input("Email or Username")
      password = st.text_input("Password", type="password")
      submitted = st.form_submit_button("Log In", use_container_width=True)

      if submitted:
        # res = verify_login(email, password)
        # if not res["ok"]:
        #   st.error(res["error"] or "Invalid login credentials.")
        # TODO: Replace the following line with the above commented-out code when backend services are wired in
        if not email.strip() or not password.strip():
          st.error("Please enter both your email/username and password.")
        else:
          # st.session_state.user = res["data"]
          # TODO: Replace the following line with the above commented-out code when backend services are wired in
          st.session_state.user = {"id": 1, "email": email.strip()}
          st.rerun()

  with signup_tab:
    with st.form("signup_form"):
      new_email = st.text_input("Email or Username")
      new_password = st.text_input("Password", type="password")
      submitted = st.form_submit_button(
          "Create Account", use_container_width=True
      )

      if submitted:
        # res = signup_user(new_email, new_password)
        # if not res["ok"]:
        #   st.error(res["error"] or "Unable to create account.")
        # TODO: Replace the following lines with the above commented-out code when backend services are wired in
        if not new_email.strip() or not new_password.strip():
          st.error("All fields are required to sign up.")
        else:
          # st.session_state.user = res["data"]
          # TODO: Replace the following line with the above commented-out code when backend services are wired in
          st.session_state.user = {"id": 1, "email": new_email.strip()}
          st.rerun()


def render_logout_button() -> None:
  if st.sidebar.button("Log Out", use_container_width=True):
    st.session_state.user = None
    st.session_state.active_list_id = None
    st.rerun()
