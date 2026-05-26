from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4
from typing import Optional


PRIORITY_LEVELS = ["none", "low", "medium", "high"]


def _now():
    return datetime.now(timezone.utc).isoformat()


def _uuid():
    return str(uuid4())


@dataclass
class Note:
    id: str = field(default_factory=_uuid)
    title: str = ""
    content: str = ""
    tags: list[str] = field(default_factory=list)
    category: str = ""
    pinned: bool = False
    archived: bool = False
    deleted_at: Optional[str] = None
    priority: str = "none"
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)

    def to_dict(self):
        d = {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "tags": self.tags,
            "category": self.category,
            "pinned": self.pinned,
            "archived": self.archived,
            "priority": self.priority,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self.deleted_at is not None:
            d["deleted_at"] = self.deleted_at
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Note":
        return cls(
            id=d.get("id", _uuid()),
            title=d.get("title", ""),
            content=d.get("content", ""),
            tags=d.get("tags", []),
            category=d.get("category", ""),
            pinned=d.get("pinned", False),
            archived=d.get("archived", False),
            deleted_at=d.get("deleted_at"),
            priority=d.get("priority", "none") if d.get("priority") in PRIORITY_LEVELS else "none",
            created_at=d.get("created_at", _now()),
            updated_at=d.get("updated_at", _now()),
        )

    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key) and value is not None:
                if key == "priority" and value not in PRIORITY_LEVELS:
                    continue
                setattr(self, key, value)
        self.updated_at = _now()
