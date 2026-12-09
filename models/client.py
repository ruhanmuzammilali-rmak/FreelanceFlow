from models.base_record import BaseRecord


class Client(BaseRecord):
    PREFIX = "CL"
    def __init__(self, name, email, phone="", company="", notes="", record_id=None, created_at=None):
        if not name or not name.strip():
            raise ValueError("Client name cannot be empty.")
        if not email or "@" not in email:
            raise ValueError("Client email must contain '@'.")

        super().__init__(record_id=record_id, created_at=created_at)
        self.name = name.strip()
        self.email = email.strip()
        self.phone = phone
        self.company = company
        self.notes = notes
    def to_dict(self):
        data = super().to_dict()
        data["name"] = self.name
        data["email"] = self.email
        data["phone"] = self.phone
        data["company"] = self.company
        data["notes"] = self.notes
        return data
    def summary(self):
        if self.company:
            return f"{self.record_id} | {self.name} ({self.company}) - {self.email}"
        return f"{self.record_id} | {self.name} - {self.email}"
    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            email=data["email"],
            phone=data.get("phone", ""),
            company=data.get("company", ""),
            notes=data.get("notes", ""),
            record_id=data.get("record_id"),
            created_at=data.get("created_at"),
        )
