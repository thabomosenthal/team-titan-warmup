import streamlit as st
# TODO: uncomment next import line when backend services is wired in
# from src.features.lists.list_service import create_list, get_user_lists

def render_lists_sidebar() -> None:
  # TODO: uncomment the following line when backend services are wired in
  # user_id = st.session_state.user["id"]
  st.sidebar.header("My Lists")

  # Create new list
  with st.sidebar.form("create_list_form", clear_on_submit=True):
    new_name = st.text_input(
        "New list", placeholder="e.g. Work", label_visibility="collapsed"
    )
    if st.form_submit_button("+ Create List", use_container_width=True):
      # res = create_list(user_id, new_name)
      # if not res["ok"]:
      #   st.sidebar.error(res["error"] or "Could not create list.")
      # else:
      #   st.session_state.active_list_id = res["data"]["id"]
      #   st.rerun()
      # TODO: Replace the following line with the above commented-out code when backend services are wired in
      if new_name.strip():
        next_id = max([l["id"] for l in st.session_state.mock_lists], default=0) + 1
        st.session_state.mock_lists.append(
            {"id": next_id, "name": new_name.strip()}
        )
        st.session_state.active_list_id = next_id
        st.rerun()

  st.sidebar.divider()

  # TODO: uncomment the following lines when backend services are wired in
  # Fetch and render user's lists
  # lists_res = get_user_lists(user_id)
  # if not lists_res["ok"]:
  #   st.sidebar.error(lists_res["error"] or "Failed to load lists.")
  #   return

  # Render existing lists with open item counts
  # for lst in lists_res["data"]:
  # TODO: Replace the following block (until before `is_selected` line) with the above commented-out code when backend services are wired in
  for lst in st.session_state.mock_lists:
    open_count = sum(
        1
        for item in st.session_state.mock_items
        if item["list_id"] == lst["id"] and not item["is_done"]
    )
    is_selected = st.session_state.active_list_id == lst["id"]
    label = f"{lst['name']} ({open_count})"
    if st.sidebar.button(
        label,
        key=f"select_list_{lst['id']}",
        type="primary" if is_selected else "secondary",
        use_container_width=True,
    ):
      st.session_state.active_list_id = lst["id"]
      st.rerun()
