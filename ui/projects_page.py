from datetime import datetime
import streamlit as st
from models.project import Project
from ui.helpers import format_status, set_message, show_message, show_page_header


def _build_client_map(clients):
    client_map = {}
    for client in clients:
        client_map[client.record_id] = client.name
    return client_map
def _build_client_options(clients):
    options = {}
    labels = []
    for client in clients:
        label = f"{client.name} ({client.record_id})"
        options[label] = client
        labels.append(label)
    return options, labels
def _build_project_options(projects):
    options = {}
    labels = []
    for project in projects:
        label = f"{project.name} ({project.record_id})"
        options[label] = project
        labels.append(label)
    return options, labels
def _filter_projects(manager, selected_client_id, selected_status, search_text):
    if selected_client_id is not None:
        projects = manager.get_projects_by_client(selected_client_id)
    elif selected_status != "All Statuses":
        projects = manager.get_projects_by_status(selected_status)
    else:
        projects = manager.get_all_projects()

    query = search_text.strip().lower()
    filtered = []
    for project in projects:
        if selected_status != "All Statuses" and project.status != selected_status:
            continue
        if query and query not in project.name.lower():
            continue
        filtered.append(project)
    return filtered
def _show_all_projects_tab(manager):
    clients = manager.get_all_clients()
    client_map = _build_client_map(clients)
    client_options, client_labels = _build_client_options(clients)

    col1, col2, col3 = st.columns(3)
    with col1:
        selected_client_label = st.selectbox(
            "Filter by Client",
            ["All Clients"] + client_labels,
            key="proj_filter_client",
        )
    with col2:
        selected_status = st.selectbox(
            "Filter by Status",
            ["All Statuses"] + Project.STATUSES,
            key="proj_filter_status",
        )
    with col3:
        search_text = st.text_input(
            "Search by project name",
            placeholder="Type project name...",
            key="proj_filter_search",
        )

    selected_client_id = None
    if selected_client_label != "All Clients":
        selected_client_id = client_options[selected_client_label].record_id

    projects = _filter_projects(manager, selected_client_id, selected_status, search_text)

    if len(projects) == 0:
        has_filters = selected_client_id is not None or selected_status != "All Statuses" or bool(search_text.strip())
        if has_filters:
            st.write("Projects found: 0")
            st.info("No matching projects found.")
        else:
            st.info("No projects yet. Add your first project in the Add Project tab.")
        return

    st.write(f"Projects found: {len(projects)}")

    table_rows = []
    for project in projects:
        client_name = client_map.get(project.client_id, "Unknown")
        overdue_text = "Yes" if project.is_overdue() else "No"
        table_rows.append({
            "ID": project.record_id,
            "Project": project.name,
            "Client": client_name,
            "Status": format_status(project.status),
            "Budget": f"{project.budget:,.0f}",
            "Deadline": project.deadline,
            "Overdue": overdue_text,
        })
    st.dataframe(table_rows, hide_index=True)

    st.subheader("Project Details")
    project_options, project_labels = _build_project_options(projects)
    selected_label = st.selectbox("Select a project", project_labels, key="proj_details_select")
    chosen = project_options[selected_label]
    chosen_client_name = client_map.get(chosen.client_id, "Unknown")

    if chosen.is_overdue():
        st.warning("This project is overdue!")

    info_col1, info_col2 = st.columns(2)
    with info_col1:
        st.write(f"**Name:** {chosen.name}")
        st.write(f"**Client:** {chosen_client_name}")
        st.write(f"**Status:** {format_status(chosen.status)}")
        st.write(f"**Description:** {chosen.description or '-'}")
    with info_col2:
        st.write(f"**Budget:** {chosen.budget:,.0f}")
        st.write(f"**Deadline:** {chosen.deadline}")
        st.write(f"**Created Date:** {chosen.created_at}")

    st.write("**Change Status**")
    status_col, button_col = st.columns([3, 1])
    with status_col:
        current_index = Project.STATUSES.index(chosen.status)
        new_status = st.selectbox(
            "New status",
            Project.STATUSES,
            index=current_index,
            label_visibility="collapsed",
            key=f"proj_status_select_{chosen.record_id}",
        )
    with button_col:
        update_clicked = st.button("Update Status", key=f"proj_status_btn_{chosen.record_id}")

    if update_clicked:
        try:
            updated = manager.update_project_status(chosen.record_id, new_status)
            if updated:
                set_message("success", f"Project '{chosen.name}' status updated to '{new_status}'.")
                st.rerun()
            else:
                st.error("Project could not be found.")
        except ValueError as error:
            st.error(str(error))
def _show_add_project_tab(manager):
    clients = manager.get_all_clients()
    if len(clients) == 0:
        st.warning("Add a client first before creating a project.")
        return
    client_options, client_labels = _build_client_options(clients)
    with st.form("proj_add_form", clear_on_submit=True):
        selected_client = st.selectbox("Client *", client_labels, key="proj_add_client")
        name = st.text_input("Project Name *", key="proj_add_name")
        description = st.text_area("Description", key="proj_add_description")
        budget = st.number_input("Budget *", min_value=0.0, step=50.0, key="proj_add_budget")
        deadline = st.date_input("Deadline *", key="proj_add_deadline")
        submitted = st.form_submit_button("Add Project")

    if submitted:
        client_id = client_options[selected_client].record_id
        deadline_str = deadline.strftime("%Y-%m-%d")
        try:
            project = manager.add_project(client_id, name, description, budget, deadline_str)
            set_message("success", f"Project '{project.name}' added successfully.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
def _show_edit_delete_project_tab(manager):
    projects = manager.get_all_projects()
    if len(projects) == 0:
        st.info("No projects yet. Add your first project in the Add Project tab.")
        return

    client_map = _build_client_map(manager.get_all_clients())
    project_options, project_labels = _build_project_options(projects)
    selected_label = st.selectbox("Choose a project", project_labels, key="proj_edit_select")
    chosen = project_options[selected_label]
    client_name = client_map.get(chosen.client_id, "Unknown")
    saved_deadline = datetime.strptime(chosen.deadline, "%Y-%m-%d").date()

    st.write(f"**Client:** {client_name}")

    with st.form(f"proj_edit_form_{chosen.record_id}"):
        name = st.text_input("Project Name *", value=chosen.name, key=f"proj_edit_name_{chosen.record_id}")
        description = st.text_area("Description", value=chosen.description, key=f"proj_edit_desc_{chosen.record_id}")
        budget = st.number_input(
            "Budget *",
            min_value=0.0,
            value=float(chosen.budget),
            step=50.0,
            key=f"proj_edit_budget_{chosen.record_id}",
        )
        deadline = st.date_input("Deadline *", value=saved_deadline, key=f"proj_edit_deadline_{chosen.record_id}")
        save_clicked = st.form_submit_button("Save Changes")

    if save_clicked:
        deadline_str = deadline.strftime("%Y-%m-%d")
        try:
            updated = manager.update_project(chosen.record_id, name, description, budget, deadline_str)
            if updated:
                set_message("success", f"Project '{name.strip()}' updated successfully.")
                st.rerun()
            else:
                st.error("Project could not be found.")
        except ValueError as error:
            st.error(str(error))

    st.divider()
    st.subheader("Delete Project")
    confirm = st.checkbox(
        "I understand this cannot be undone",
        key=f"proj_delete_confirm_{chosen.record_id}",
    )
    delete_clicked = st.button(
        "Delete Project",
        disabled=not confirm,
        key=f"proj_delete_btn_{chosen.record_id}",
    )
    if delete_clicked:
        success, message = manager.delete_project(chosen.record_id)
        if success:
            set_message("success", message)
            st.rerun()
        else:
            st.error(message)
def show_projects_page(manager):
    show_page_header("Projects", "Track client projects, budgets, and deadlines.")
    show_message()
    tab_all, tab_add, tab_edit = st.tabs(["All Projects", "Add Project", "Edit / Delete Project"])
    with tab_all:
        _show_all_projects_tab(manager)
    with tab_add:
        _show_add_project_tab(manager)
    with tab_edit:
        _show_edit_delete_project_tab(manager)