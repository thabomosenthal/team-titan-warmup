import hashlib
import hmac
import os

import streamlit as st

from src.features.auth.auth_service import get_user_by_id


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
    st.query_params.pop("session", None)


def init_session_state() -> None:
    """Initialize session keys and restore user login across browser refreshes."""
    st.session_state.setdefault("active_list_id", None)
    st.session_state.setdefault("user", None)

    # Restore user from signed URL token after a browser refresh
    if st.session_state.user is None and "session" in st.query_params:
        user_id = _verify_token(st.query_params["session"])
        res = get_user_by_id(user_id) if user_id is not None else {"ok": False}
        if res["ok"]:
            st.session_state.user = res["data"]
        else:
            st.query_params.pop("session", None)
