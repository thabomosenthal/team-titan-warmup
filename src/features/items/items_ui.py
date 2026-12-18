import streamlit as st
# TODO: uncomment next import lines when backend services is wired in
# from src.features.items.item_service import (
#     add_item,
#     delete_item,
#     get_items,
#     toggle_item_done,
#     update_item_text,
# )
# from src.features.lists.list_service import (
#     delete_list,
#     get_user_lists,
#     rename_list,
# )

def render_items_view() -> None:
  # user_id = st.session_state.user["id"]

  # lists_res = get_user_lists(user_id)
  # if not lists_res["ok"]:
  #   st.error(lists_res["error"] or "Failed to load lists.")
  #   return

  # lists = lists_res["data"]
  # TODO: Replace the following line with the above commented-out code when backend services are wired in
  lists = st.session_state.mock_lists
  if not lists:
    st.info("Create your first list in the sidebar to get started.")
    return
  # Keep active_list_id valid (fallback to first list if deleted or unset)
  # valid_ids = {lst["id"] for lst in lists}
  # if st.session_state.active_list_id not in valid_ids:
  #   st.session_state.active_list_id = lists[0]["id"]

  # active_id = st.session_state.active_list_id
  # TODO: Replace the following block (until before `current_list` line) with the above commented-out code when backend services are wired in
  # Default to first list if none selected
  active_id = st.session_state.active_list_id or lists[0]["id"]
  st.session_state.active_list_id = active_id
  current_list = next((lst for lst in lists if lst["id"] == active_id), lists[0])

  # List header + Rename / Delete controls
  st.header(current_list["name"])
  with st.expander("List Settings (Rename / Delete)"):
    new_title = st.text_input("Rename list", value=current_list["name"])
    # if st.button("Save Name", key=f"save_name_{active_id}"):
    #   res = rename_list(user_id, active_id, new_title)
    #   if not res["ok"]:
    #     st.error(res["error"] or "Could not rename list.")
    #   else:
    #     st.rerun()
    # TODO: Replace the following block (until before `confirm_delete` line) with the above commented-out code when backend services are wired in
    if st.button("Save Name") and new_title.strip():
      current_list["name"] = new_title.strip()
      st.rerun()

    confirm_delete = st.checkbox(
        "Confirm permanent deletion of this list", key=f"del_chk_{active_id}"
    )
    # if st.button("Delete List", type="primary", disabled=not confirm_delete, key=f"del_btn_{active_id}"):
    #   res = delete_list(user_id, active_id)
    #   if not res["ok"]:
    #     st.error(res["error"] or "Could not delete list.")
    #   else:
    #     st.session_state.active_list_id = None
    #     st.rerun()
    # TODO: Replace the following block (until `if st.rerun()` line) with the above commented-out code when backend services are wired in
    if st.button("Delete List", type="primary", disabled=not confirm_delete):
      st.session_state.mock_lists = [l for l in lists if l["id"] != active_id]
      st.session_state.mock_items = [
          i for i in st.session_state.mock_items if i["list_id"] != active_id
      ]
      st.session_state.active_list_id = None
      st.rerun()

  # Add new item
  with st.form("add_item_form", clear_on_submit=True):
    col_input, col_btn = st.columns([4, 1])
    item_text = col_input.text_input(
        "Add item", placeholder="Add a new task...", label_visibility="collapsed"
    )
    # if col_btn.form_submit_button("Add", use_container_width=True):
    #   res = add_item(user_id, active_id, item_text)
    #   if not res["ok"]:
    #     st.error(res["error"] or "Could not add item.")
    #   else:
    #     st.rerun()
    # TODO: Replace the following block (until `st.rerun()` line) with the above commented-out code when backend services are wired in
    if col_btn.form_submit_button("Add", use_container_width=True) and item_text.strip():
      next_id = (
          max([i["id"] for i in st.session_state.mock_items], default=100) + 1
      )
      st.session_state.mock_items.append({
          "id": next_id,
          "list_id": active_id,
          "text": item_text.strip(),
          "is_done": False,
      })
      st.rerun()
  # Fetch and display items (open items first, completed items at bottom)
  # items_res = get_items(user_id, active_id)
  # if not items_res["ok"]:
  #   st.error(items_res["error"] or "Failed to load items.")
  #   return

  # sorted_items = sorted(items_res["data"], key=lambda x: x["is_done"])
  # TODO: Replace the following block (until before `for item in sorted_items` line) with the above commented-out code when backend services are wired in

  # Display items (Open first, Done at the bottom with strikethrough)
  list_items = [
      i for i in st.session_state.mock_items if i["list_id"] == active_id
  ]
  sorted_items = sorted(list_items, key=lambda x: x["is_done"])

  for item in sorted_items:
    c_chk, c_txt, c_edit, c_del = st.columns([0.5, 4, 0.7, 0.7])
    checked = c_chk.checkbox(
        "Done",
        value=item["is_done"],
        key=f"done_{item['id']}",
        label_visibility="collapsed",
    )
    if checked != item["is_done"]:
      # res = toggle_item_done(user_id, item["id"], checked)
      # if not res["ok"]:
      #   st.error(res["error"] or "Could not update item.")
      # else:
      #   st.rerun()
      # TODO: Replace the following block (until `st.rerun()` line) with the above commented-out code when backend services are wired in
      item["is_done"] = checked
      st.rerun()

    display_text = f"~~{item['text']}~~" if item["is_done"] else item["text"]
    c_txt.markdown(display_text)

    if c_edit.button("Edit", key=f"edit_btn_{item['id']}"):
      st.session_state[f"editing_{item['id']}"] = not st.session_state.get(
          f"editing_{item['id']}", False
      )

    if c_del.button("🗑️", key=f"del_item_{item['id']}"):
      # res = delete_item(user_id, item["id"])
      # if not res["ok"]:
      #   st.error(res["error"] or "Could not delete item.")
      # else:
      #   st.rerun()
      # TODO: Replace the following block (until `st.rerun()` line) with the above commented-out code when backend services are wired in
      st.session_state.mock_items = [
          i for i in st.session_state.mock_items if i["id"] != item["id"]
      ]
      st.rerun()

    if st.session_state.get(f"editing_{item['id']}", False):
      updated = st.text_input(
          "Edit text", value=item["text"], key=f"edit_input_{item['id']}"
      )
      # if st.button("Update", key=f"save_edit_{item['id']}"):
      #   res = update_item_text(user_id, item["id"], updated)
      #   if not res["ok"]:
      #     st.error(res["error"] or "Could not update item text.")
      #   else:
      #     st.session_state[f"editing_{item['id']}"] = False
      #     st.rerun()
      # TODO: Replace the following block (until `st.rerun()` line) with the above commented-out code when backend services are wired in
      if st.button("Update", key=f"save_edit_{item['id']}") and updated.strip():
        item["text"] = updated.strip()
        st.session_state[f"editing_{item['id']}"] = False
        st.rerun()
