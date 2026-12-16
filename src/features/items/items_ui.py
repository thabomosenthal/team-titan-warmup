import streamlit as st


def render_items_view() -> None:
  lists = st.session_state.mock_lists
  if not lists:
    st.info("Create your first list in the sidebar to get started.")
    return

  # Default to first list if none selected
  active_id = st.session_state.active_list_id or lists[0]["id"]
  st.session_state.active_list_id = active_id
  current_list = next((l for l in lists if l["id"] == active_id), lists[0])

  # List header + Rename / Delete controls
  st.header(current_list["name"])
  with st.expander("List Settings (Rename / Delete)"):
    new_title = st.text_input("Rename list", value=current_list["name"])
    if st.button("Save Name") and new_title.strip():
      current_list["name"] = new_title.strip()
      st.rerun()

    confirm_delete = st.checkbox(
        "Confirm permanent deletion of this list", key=f"del_chk_{active_id}"
    )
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
      item["is_done"] = checked
      st.rerun()

    display_text = f"~~{item['text']}~~" if item["is_done"] else item["text"]
    c_txt.markdown(display_text)

    if c_edit.button("Edit", key=f"edit_btn_{item['id']}"):
      st.session_state[f"editing_{item['id']}"] = not st.session_state.get(
          f"editing_{item['id']}", False
      )

    if c_del.button("🗑️", key=f"del_item_{item['id']}"):
      st.session_state.mock_items = [
          i for i in st.session_state.mock_items if i["id"] != item["id"]
      ]
      st.rerun()

    if st.session_state.get(f"editing_{item['id']}", False):
      updated = st.text_input(
          "Edit text", value=item["text"], key=f"edit_input_{item['id']}"
      )
      if st.button("Update", key=f"save_edit_{item['id']}") and updated.strip():
        item["text"] = updated.strip()
        st.session_state[f"editing_{item['id']}"] = False
        st.rerun()
