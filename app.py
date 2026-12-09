import streamlit as st
from manager.freelance_manager import FreelanceManager
from ui.clients_page import show_clients_page
from ui.projects_page import show_projects_page


def apply_custom_css():
    st.markdown(
        """
        <style>
        .block-container { padding-top: 2rem; padding-bottom: 2rem; }
        .page-title { font-size: 2rem; font-weight: 700; margin-bottom: 0.1rem; }
        div[data-testid="stForm"], div[data-testid="stMetric"] {
            border-radius: 10px;
            padding: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

def get_manager():
    if "manager" not in st.session_state:
        st.session_state["manager"] = FreelanceManager("data")
    return st.session_state["manager"]
def main():
    st.set_page_config(page_title="FreelanceFlow", page_icon="💼", layout="wide")
    apply_custom_css()
    manager = get_manager()

    st.sidebar.title("FreelanceFlow")
    st.sidebar.caption("Freelancer Business Management")
    pages = ["Clients", "Projects"]
    selected_page = st.sidebar.radio("Navigation", pages, key="sidebar_navigation")
    st.sidebar.divider()
    st.sidebar.caption("FreelanceFlow v1.0 - Sprint 1")

    if selected_page == "Clients":
        show_clients_page(manager)
    elif selected_page == "Projects":
        show_projects_page(manager)


if __name__ == "__main__":
    main()