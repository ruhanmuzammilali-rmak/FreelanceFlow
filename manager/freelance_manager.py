from models.client import Client
from models.projects import Project
from storage.file_manager import FileManager


class FreelanceManager:
    def __init__(self, data_folder="data", export_folder="exports"):
        self.file_manager = FileManager(data_folder, export_folder)
        self.clients_file = "clients.json"
        self.projects_file = "projects.json"
        self.invoices_file = "invoices.json"
        self.payments_file = "payments.json"
    def _load_objects(self, filename, model_class):
        records = self.file_manager.read_all(filename)
        objects = []
        for record in records:
            objects.append(model_class.from_dict(record))
        return objects

    def _find_object_by_id(self, filename, record_id, model_class):
        record = self.file_manager.find_by_id(filename, record_id)
        if record is None:
            return None
        return model_class.from_dict(record)

    # --- CLIENT METHODS ---

    # Create a new Client, save it, and return the Client object.
    def add_client(self, name, email, phone="", company="", notes=""):
        client = Client(name=name, email=email, phone=phone, company=company, notes=notes)
        self.file_manager.add_record(self.clients_file, client.to_dict())
        return client
    def get_all_clients(self):
        return self._load_objects(self.clients_file, Client)
    def get_client(self, client_id):
        return self._find_object_by_id(self.clients_file, client_id, Client)
    def update_client(self, client_id, name, email, phone="", company="", notes=""):
        existing = self.get_client(client_id)
        if existing is None:
            return False
        updated = Client(
            name=name,
            email=email,
            phone=phone,
            company=company,
            notes=notes,
            record_id=existing.record_id,
            created_at=existing.created_at,
        )
        return self.file_manager.update_record(self.clients_file, client_id, updated.to_dict())
    def delete_client(self, client_id):
        if self.get_client(client_id) is None:
            return (False, "Client not found")
        projects = self.get_projects_by_client(client_id)
        if len(projects) > 0:
            return (False, f"Cannot delete client: {len(projects)} project(s) still exist.")
        self.file_manager.delete_record(self.clients_file, client_id)
        return (True, "Client deleted")
    def search_clients(self, text):
        query = text.strip().lower()
        matches = []
        for client in self.get_all_clients():
            if query in client.name.lower() or query in client.email.lower() or query in client.company.lower():
                matches.append(client)
        return matches

    # --- PROJECT METHODS ---

    # Create a new Project for an existing client, save it, and return it.
    def add_project(self, client_id, name, description, budget, deadline):
        if self.get_client(client_id) is None:
            raise ValueError("Client not found")
        project = Project(
            client_id=client_id,
            name=name,
            description=description,
            budget=budget,
            deadline=deadline,
        )
        self.file_manager.add_record(self.projects_file, project.to_dict())
        return project
    def get_all_projects(self):
        return self._load_objects(self.projects_file, Project)
    def get_project(self, project_id):
        return self._find_object_by_id(self.projects_file, project_id, Project)
    def get_projects_by_client(self, client_id):
        result = []
        for project in self.get_all_projects():
            if project.client_id == client_id:
                result.append(project)
        return result
    def get_projects_by_status(self, status):
        result = []
        for project in self.get_all_projects():
            if project.status == status:
                result.append(project)
        return result
    def update_project(self, project_id, name, description, budget, deadline):
        existing = self.get_project(project_id)
        if existing is None:
            return False
        updated = Project(
            client_id=existing.client_id,
            name=name,
            description=description,
            budget=budget,
            deadline=deadline,
            status=existing.status,
            record_id=existing.record_id,
            created_at=existing.created_at,
        )
        return self.file_manager.update_record(self.projects_file, project_id, updated.to_dict())
    def update_project_status(self, project_id, new_status):
        if new_status not in Project.STATUSES:
            raise ValueError("Status must be one of: Pending, In Progress, Completed, Cancelled.")
        existing = self.get_project(project_id)
        if existing is None:
            return False
        existing.status = new_status
        return self.file_manager.update_record(self.projects_file, project_id, existing.to_dict())
    def delete_project(self, project_id):
        if self.get_project(project_id) is None:
            return (False, "Project not found")
        invoices = [
            inv for inv in self.file_manager.read_all(self.invoices_file)
            if inv.get("project_id") == project_id
        ]
        if len(invoices) > 0:
            return (False, f"Cannot delete project: {len(invoices)} invoice(s) still exist.")
        self.file_manager.delete_record(self.projects_file, project_id)
        return (True, "Project deleted")
    def get_corrupted_files(self):
        return self.file_manager.get_corrupted_files()