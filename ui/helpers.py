import streamlit as st


def set_message(kind, text):
    st.session_state["flash_message"] = {"kind": kind, "text": text}
def show_message():
    if "flash_message" not in st.session_state:
        return
    message = st.session_state.pop("flash_message")
    if message["kind"] == "success":
        st.success(message["text"])
    else:
        st.error(message["text"])
def show_page_header(title, subtitle):
    st.markdown(f"<h1 class='page-title'>{title}</h1>", unsafe_allow_html=True)
    st.caption(subtitle)
def format_status(status):
    icons = {
        "Pending": "🟡",
        "In Progress": "🔵",
        "Completed": "🟢",
        "Cancelled": "⚪",
        "Unpaid": "🔴",
        "Partially Paid": "🟠",
        "Paid": "🟢",
    }
    icon = icons.get(status, "")
    if icon:
        return f"{icon} {status}"
    return status