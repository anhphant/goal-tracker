from dataclasses import dataclass
from datetime import datetime

@dataclass
class Session:
    id: int | None
    goal_id: int
    duration: float
    note: str | None
    started_at: str
    created_at: str | None