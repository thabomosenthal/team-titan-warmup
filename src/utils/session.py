import hashlib
import hmac
import os
import streamlit as st

# TODO: uncomment next import line when backend services are wired in
# from src.features.auth.auth_service import get_user_by_id

def _get_session_secret() -> bytes:
  secret = os.getenv("SESSION_SECRET")
  if not secret:
    try:
      secret = st.secrets["SESSION_SECRET"]
    except (FileNotFoundError, KeyError):
      secret = "dev-secret-change-in-prod"
  return secret.encode()


_SECRET = _get_session_secret()


def _sign_user_id(user_id: int) -> str:
  """Create an HMAC-signed token in the format '<user_id>.<signature>'."""
  sig = hmac.new(_SECRET, str(user_id).encode(), hashlib.sha256).hexdigest()
  return f"{user_id}.{sig}"


def _verify_token(token: str) -> int | None:
  """Verify token signature and return the integer user_id, or None if invalid."""
  if "." not in token:
    return None
  raw_id, sig = token.split(".", 1)
  if not raw_id.isdigit():
    return None
  expected = hmac.new(_SECRET, raw_id.encode(), hashlib.sha256).hexdigest()
  return int(raw_id) if hmac.compare_digest(sig, expected) else None


def persist_login(user: dict) -> None:
  """Store user in session state and write signed token to URL query params."""
  st.session_state.user = user
  st.query_params["session"] = _sign_user_id(user["id"])


def clear_login() -> None:
  """Clear user session state and remove the session token from URL query params."""
  st.session_state.user = None
  st.session_state.active_list_id = None
  st.query_params.clear()


def init_session_state() -> None:
  """Initialize session keys and restore user login across browser refreshes."""
  if "active_list_id" not in st.session_state:
    st.session_state.active_list_id = None
  if "user" not in st.session_state:
    st.session_state.user = None

  # TODO: Remove mock_lists and mock_items once backend services are wired in
  if "mock_lists" not in st.session_state:
    st.session_state.mock_lists = [
        {"id": 1, "name": "Groceries"},
        {"id": 2, "name": "Sprint Tasks"},
    ]
  if "mock_items" not in st.session_state:
    st.session_state.mock_items = [
        {"id": 101, "list_id": 1, "text": "Milk & Eggs", "is_done": False},
        {"id": 102, "list_id": 1, "text": "Bread", "is_done": True},
        {
            "id": 103,
            "list_id": 2,
            "text": "Review backend PR",
            "is_done": False,
        },
    ]

  # Restore user from signed URL token after a browser refresh
  if st.session_state.user is None and "session" in st.query_params:
    user_id = _verify_token(st.query_params["session"])
    if user_id is not None:
      # res = get_user_by_id(user_id)
      # if res["ok"]:
      #   st.session_state.user = res["data"]
      # else:
      #   st.query_params.clear()
      # TODO: Replace the following line with the above commented-out code when backend services are wired in
      st.session_state.user = {"id": user_id, "email": "restored@example.com"}
    else:
      st.query_params.clear()
