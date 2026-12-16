import streamlit as st


def render_auth_page() -> None:
  st.title("Team Titan To-Do")
  login_tab, signup_tab = st.tabs(["Log In", "Sign Up"])

  with login_tab:
    with st.form("login_form"):
      email = st.text_input("Email or Username")
      password = st.text_input("Password", type="password")
      submitted = st.form_submit_button("Log In", use_container_width=True)

      if submitted:
        if not email.strip() or not password.strip():
          st.error("Please enter both your email/username and password.")
        else:
          # TODO: Replace with auth_service.verify_login(email, password)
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
        if not new_email.strip() or not new_password.strip():
          st.error("All fields are required to sign up.")
        else:
          # TODO: Replace with auth_service.signup_user(new_email, new_password)
          st.session_state.user = {"id": 1, "email": new_email.strip()}
          st.rerun()


def render_logout_button() -> None:
  if st.sidebar.button("Log Out", use_container_width=True):
    st.session_state.user = None
    st.session_state.active_list_id = None
    st.rerun()
