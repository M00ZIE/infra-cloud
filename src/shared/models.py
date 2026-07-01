from datetime import datetime, timezone
from typing import Any


def new_document(data: dict[str, Any], category: str = "default") -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    doc = {
        "id": data.get("id") or _generate_id(),
        "category": category,
        "data": data.get("data", data),
        "createdAt": now,
        "updatedAt": now,
    }
    return doc


def _generate_id() -> str:
    import uuid
    return str(uuid.uuid4())
