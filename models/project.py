from datetime import datetime
from models.base_record import BaseRecord


class Project(BaseRecord):
    PREFIX = "PR"
    STATUSES = ["Pending", "In Progress", "Completed", "Cancelled"]
    def __init__(self, client_id, name, description, budget, deadline, status="Pending", record_id=None, created_at=None):
        if not isinstance(client_id, str) or not client_id.strip():
            raise ValueError("Client ID cannot be empty.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Project name cannot be empty.")
        if status not in self.STATUSES:
            raise ValueError("Status must be one of: Pending, In Progress, Completed, Cancelled.")
        self._validate_deadline(deadline)

        super().__init__(record_id=record_id, created_at=created_at)
        self.client_id = client_id.strip()
        self.name = name.strip()
        self.description = description
        self.budget = budget
        self.deadline = deadline
        self.status = status

    # Validate that deadline is a real date in YYYY-MM-DD format.
    def _validate_deadline(self, deadline):
        if not isinstance(deadline, str) or len(deadline) != 10:
            raise ValueError("Deadline must be a string in YYYY-MM-DD format.")
        try:
            datetime.strptime(deadline, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Deadline must be a valid date in YYYY-MM-DD format.")
    @property
    def budget(self):
        return self._budget
    @budget.setter
    def budget(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Budget must be a number.")
        if value < 0:
            raise ValueError("Budget cannot be negative.")
        self._budget = value
    def is_overdue(self):
        if self.status in ("Completed", "Cancelled"):
            return False
        today = datetime.now().date()
        due_date = datetime.strptime(self.deadline, "%Y-%m-%d").date()
        return due_date < today
    def to_dict(self):
        data = super().to_dict()
        data["client_id"] = self.client_id
        data["name"] = self.name
        data["description"] = self.description
        data["budget"] = self._budget
        data["deadline"] = self.deadline
        data["status"] = self.status
        return data
    def summary(self):
        return f"{self.record_id} | {self.name} | {self.status} | Budget: {self._budget}"
    @classmethod
    def from_dict(cls, data):
        return cls(
            client_id=data["client_id"],
            name=data["name"],
            description=data.get("description", ""),
            budget=data["budget"],
            deadline=data["deadline"],
            status=data.get("status", "Pending"),
            record_id=data.get("record_id"),
            created_at=data.get("created_at"),
        )