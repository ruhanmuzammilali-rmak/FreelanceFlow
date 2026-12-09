from datetime import datetime
import uuid


class BaseRecord:
    PREFIX = "REC"
    def __init__(self, record_id=None, created_at=None):
        if record_id is None:
            short_id = uuid.uuid4().hex[:6]
            self._record_id = f"{self.PREFIX}-{short_id}"
        else:
            self._record_id = record_id
        if created_at is None:
            self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            self.created_at = created_at

    @property
    def record_id(self):
        return self._record_id
    def to_dict(self):
        return {
            "record_id": self._record_id,
            "created_at": self.created_at,
        }
    def summary(self):
        return f"[{self._record_id}] Created at {self.created_at}"
