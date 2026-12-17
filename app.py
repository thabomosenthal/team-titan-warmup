from dotenv import load_dotenv

load_dotenv()  # Loads .env into os.environ locally; no-op on Streamlit Cloud

import streamlit as st
# UI features
from src.features.auth.auth_ui import render_auth_page, render_logout_button
from src.features.items.items_ui import render_items_view
from src.features.lists.lists_ui import render_lists_sidebar
# Utils
from src.utils.session import init_session_state


st.set_page_config(page_title="Team Titan To-Do", page_icon="✅", layout="centered")
init_session_state()

if st.session_state.user is None:
  render_auth_page()
  st.stop()

st.sidebar.caption(f"Signed in as **{st.session_state.user['email']}**")
render_lists_sidebar()
st.sidebar.divider()
render_logout_button()

render_items_view()
