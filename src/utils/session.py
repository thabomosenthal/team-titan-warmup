import streamlit as st


def init_session_state() -> None:
  defaults = {
      "user": None,  # Dict: {"id": 1, "email": "judge@example.com"}
      "active_list_id": None,
      # TODO: remove the following temporary mock data until backend services are wired in:
      "mock_lists": [
          {"id": 1, "name": "Groceries"},
          {"id": 2, "name": "Sprint Tasks"},
      ],
      "mock_items": [
          {"id": 101, "list_id": 1, "text": "Milk & Eggs", "is_done": False},
          {"id": 102, "list_id": 1, "text": "Bread", "is_done": True},
          {"id": 103, "list_id": 2, "text": "Deploy live URL", "is_done": False},
      ],
  }
  for key, value in defaults.items():
    if key not in st.session_state:
      st.session_state[key] = value
