from dataclasses import dataclass
from datetime import datetime

@dataclass
class Goal:
    id: int | None
    category_id: int | None
    name: str
    description: str
    target_hours: float
    daily_target: float
    created_at: datetime | None