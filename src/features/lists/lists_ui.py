import streamlit as st

from src.db.connection import get_db_path
from src.features.items.item_service import get_items
from src.features.lists.list_service import create_list, get_lists

db_path = get_db_path()  # For debugging only, remove in production


def render_lists_sidebar() -> None:
    user_id = st.session_state.user["id"]
    st.sidebar.header("My Lists")
    st.sidebar.caption(f"DEBUG user={st.session_state.user!r} | db={db_path}")

    # Create new list
    with st.sidebar.form("create_list_form", clear_on_submit=True):
        new_name = st.text_input(
            "New list", placeholder="e.g. Work", label_visibility="collapsed"
        )
        if st.form_submit_button("+ Create List", use_container_width=True):
            res = create_list(user_id, new_name)
            if not res["ok"]:
                st.sidebar.error(res["error"] or "Could not create list.")
            else:
                st.session_state.active_list_id = res["data"]["id"]
                st.rerun()

    st.sidebar.divider()

    # Fetch and render user's lists
    lists_res = get_lists(user_id)
    if not lists_res["ok"]:
        st.sidebar.error(lists_res["error"] or "Failed to load lists.")
        return

    # Render existing lists with real SQLite open item counts
    for lst in lists_res["data"]:
        items_res = get_items(user_id, lst["id"])
        open_count = (
            sum(1 for item in items_res["data"] if not item["is_done"])
            if items_res["ok"]
            else 0
        )
        is_selected = st.session_state.get("active_list_id") == lst["id"]
        label = f"{lst['name']} ({open_count})"
        if st.sidebar.button(
            label,
            key=f"select_list_{lst['id']}",
            type="primary" if is_selected else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_list_id = lst["id"]
            st.rerun()
