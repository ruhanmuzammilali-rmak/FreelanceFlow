import streamlit as st
from ui.helpers import format_status, set_message, show_message, show_page_header


def _build_client_options(clients):
    options = {}
    labels = []
    for client in clients:
        label = f"{client.name} ({client.record_id})"
        options[label] = client
        labels.append(label)
    return options, labels
def _show_all_clients_tab(manager):
    search_text = st.text_input(
        "Search clients",
        placeholder="Search by name, email, or company",
        key="clients_search_input",
    )

    if search_text.strip():
        clients = manager.search_clients(search_text)
    else:
        clients = manager.get_all_clients()

    if len(clients) == 0:
        if search_text.strip():
            st.write("Clients found: 0")
            st.info("No matching clients found.")
        else:
            st.info("No clients yet. Add your first client in the Add Client tab.")
        return

    st.write(f"Clients found: {len(clients)}")

    table_rows = []
    for client in clients:
        table_rows.append({
            "ID": client.record_id,
            "Name": client.name,
            "Email": client.email,
            "Phone": client.phone,
            "Company": client.company,
        })
    st.dataframe(table_rows, hide_index=True)

    st.subheader("Client Details")
    client_options, option_labels = _build_client_options(clients)
    selected_label = st.selectbox("Select a client", option_labels, key="client_details_select")
    chosen = client_options[selected_label]

    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Name:** {chosen.name}")
        st.write(f"**Email:** {chosen.email}")
        st.write(f"**Phone:** {chosen.phone or '-'}")
    with col2:
        st.write(f"**Company:** {chosen.company or '-'}")
        st.write(f"**Created Date:** {chosen.created_at}")
        st.write(f"**Notes:** {chosen.notes or '-'}")

    st.write("**Client Projects:**")
    projects = manager.get_projects_by_client(chosen.record_id)
    if len(projects) == 0:
        st.info("No projects for this client yet.")
        return

    project_rows = []
    for project in projects:
        project_rows.append({
            "Project": project.name,
            "Status": format_status(project.status),
            "Budget": f"{project.budget:,.0f}",
            "Deadline": project.deadline,
        })
    st.dataframe(project_rows, hide_index=True)

def _show_add_client_tab(manager):
    with st.form("add_client_form", clear_on_submit=True):
        name = st.text_input("Name *", key="add_client_name")
        email = st.text_input("Email *", key="add_client_email")
        phone = st.text_input("Phone", key="add_client_phone")
        company = st.text_input("Company", key="add_client_company")
        notes = st.text_area("Notes", key="add_client_notes")
        submitted = st.form_submit_button("Add Client")

    if submitted:
        try:
            client = manager.add_client(name, email, phone, company, notes)
            set_message("success", f"Client '{client.name}' added successfully.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
def _show_edit_delete_client_tab(manager):
    clients = manager.get_all_clients()
    if len(clients) == 0:
        st.info("No clients yet. Add your first client in the Add Client tab.")
        return

    client_options, option_labels = _build_client_options(clients)
    selected_label = st.selectbox("Choose a client", option_labels, key="edit_client_select")
    chosen = client_options[selected_label]

    with st.form(f"edit_client_form_{chosen.record_id}"):
        name = st.text_input("Name *", value=chosen.name, key=f"edit_name_{chosen.record_id}")
        email = st.text_input("Email *", value=chosen.email, key=f"edit_email_{chosen.record_id}")
        phone = st.text_input("Phone", value=chosen.phone, key=f"edit_phone_{chosen.record_id}")
        company = st.text_input("Company", value=chosen.company, key=f"edit_company_{chosen.record_id}")
        notes = st.text_area("Notes", value=chosen.notes, key=f"edit_notes_{chosen.record_id}")
        save_clicked = st.form_submit_button("Save Changes")

    if save_clicked:
        try:
            updated = manager.update_client(chosen.record_id, name, email, phone, company, notes)
            if updated:
                set_message("success", f"Client '{name.strip()}' updated successfully.")
                st.rerun()
            else:
                st.error("Client could not be found.")
        except ValueError as error:
            st.error(str(error))

    st.divider()
    st.subheader("Delete Client")
    confirm = st.checkbox(
        "I understand this cannot be undone",
        key=f"delete_confirm_{chosen.record_id}",
    )
    delete_clicked = st.button(
        "Delete Client",
        disabled=not confirm,
        key=f"delete_btn_{chosen.record_id}",
    )
    if delete_clicked:
        success, message = manager.delete_client(chosen.record_id)
        if success:
            set_message("success", message)
            st.rerun()
        else:
            st.error(message)


def show_clients_page(manager):
    show_page_header("Clients", "Manage your freelance clients and view their projects.")
    show_message()

    tab_all, tab_add, tab_edit = st.tabs(["All Clients", "Add Client", "Edit / Delete Client"])
    with tab_all:
        _show_all_clients_tab(manager)
    with tab_add:
        _show_add_client_tab(manager)
    with tab_edit:
        _show_edit_delete_client_tab(manager)