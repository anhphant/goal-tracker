"""
services/deadline_service.py
────────────────────────────────────────────────────────────────
All deadline business logic lives here.
The repository handles SQL; this service handles computation, validation,
sorting, color-mapping, and time arithmetic.
"""
from __future__ import annotations
from datetime import datetime

from models.deadline    import Deadline
from models.warning_level import WarningLevel
from repositories.deadline_repository import DeadlineRepository


# ── Warning-level → display color ────────────────────────────────────────────

WARNING_COLORS: dict[WarningLevel, str] = {
    WarningLevel.NORMAL:      "#4caf50",   # green
    WarningLevel.THREE_WEEKS: "#81c784",   # light green
    WarningLevel.TWO_WEEKS:   "#f9d423",   # yellow
    WarningLevel.ONE_WEEK:    "#ff9800",   # orange
    WarningLevel.THREE_DAYS:  "#f57c00",   # dark orange
    WarningLevel.TWO_DAYS:    "#ef9a9a",   # light red
    WarningLevel.ONE_DAY:     "#f44336",   # red
    WarningLevel.THREE_HOURS: "#d32f2f",   # dark red
    WarningLevel.TWO_HOURS:   "#b71c1c",   # very dark red
    WarningLevel.ONE_HOUR:    "#7b1fa2",   # purple / alarm
    WarningLevel.OVERDUE:     "#880e4f",   # deep crimson
    WarningLevel.COMPLETED:   "#757575",   # grey
}


class DeadlineService:

    def __init__(self):
        self._repo = DeadlineRepository()

    # ── Time calculations ─────────────────────────────────────────────────────

    def remaining_seconds(self, deadline: Deadline) -> int:
        """Seconds remaining until deadline. Negative if overdue."""
        return deadline.remaining_seconds()

    def elapsed_seconds(self, deadline: Deadline) -> int:
        """
        Seconds elapsed since the deadline was created until now.
        Useful for computing percentage of time used.
        """
        if deadline.created_at is None:
            return 0
        created = (
            deadline.created_at
            if isinstance(deadline.created_at, datetime)
            else datetime.fromisoformat(str(deadline.created_at))
        )
        return int((datetime.now() - created).total_seconds())

    def time_used_percent(self, deadline: Deadline) -> float:
        """
        Percentage of the total time window (created → due_date) already elapsed.
        Clamped to [0, 100].
        """
        if deadline.created_at is None:
            return 0.0

        created = (
            deadline.created_at
            if isinstance(deadline.created_at, datetime)
            else datetime.fromisoformat(str(deadline.created_at))
        )
        due = (
            deadline.due_date
            if isinstance(deadline.due_date, datetime)
            else datetime.fromisoformat(str(deadline.due_date))
        )

        total_window = (due - created).total_seconds()
        if total_window <= 0:
            return 100.0

        elapsed = (datetime.now() - created).total_seconds()
        return max(0.0, min(100.0, (elapsed / total_window) * 100.0))

    # ── Status & color ────────────────────────────────────────────────────────

    def get_warning_level(self, deadline: Deadline) -> WarningLevel:
        """Compute the current WarningLevel for a deadline."""
        return deadline.get_warning_level()

    def get_color(self, deadline: Deadline) -> str:
        """Return the hex color string for this deadline's current warning level."""
        return WARNING_COLORS.get(self.get_warning_level(deadline), "#757575")

    def get_color_for_level(self, level: WarningLevel) -> str:
        """Return the hex color string for a given WarningLevel directly."""
        return WARNING_COLORS.get(level, "#757575")

    def get_status_text(self, deadline: Deadline) -> str:
        """Short status description for display."""
        level = self.get_warning_level(deadline)
        return level.label

    # ── Sorting ───────────────────────────────────────────────────────────────

    def sort_deadlines(self, deadlines: list[Deadline]) -> list[Deadline]:
        """
        Sort deadlines by urgency: Overdue first → Completed last.
        Within the same warning level, sort by due_date ascending.
        """
        def sort_key(d: Deadline):
            level = d.get_warning_level()
            due   = (
                d.due_date
                if isinstance(d.due_date, datetime)
                else datetime.fromisoformat(str(d.due_date))
            )
            return (level.sort_key, due)

        return sorted(deadlines, key=sort_key)

    # ── CRUD (delegates to repository, adds validation) ───────────────────────

    def create_deadline(
        self,
        goal_id:     int,
        title:       str,
        due_date:    datetime,
        description: str | None = None,
    ) -> int:
        """Create a new deadline; raises ValueError on invalid input."""
        title = title.strip()
        if not title:
            raise ValueError("Deadline title cannot be empty.")
        if due_date is None:
            raise ValueError("Due date is required.")
        return self._repo.create_deadline(goal_id, title, due_date, description)

    def update_deadline(
        self,
        deadline_id: int,
        title:       str,
        due_date:    datetime,
        description: str | None = None,
    ) -> None:
        """Update deadline fields; raises ValueError on invalid input."""
        title = title.strip()
        if not title:
            raise ValueError("Deadline title cannot be empty.")
        if due_date is None:
            raise ValueError("Due date is required.")

        dl = self._repo.get_deadline(deadline_id)
        if dl is None:
            raise ValueError(f"Deadline {deadline_id} does not exist.")

        dl.title       = title
        dl.description = description
        dl.due_date    = due_date
        self._repo.update_deadline(dl)

    def delete_deadline(self, deadline_id: int) -> None:
        """Delete a deadline permanently."""
        self._repo.delete_deadline(deadline_id)

    def get_deadline(self, deadline_id: int) -> Deadline | None:
        """Fetch a single deadline by id."""
        return self._repo.get_deadline(deadline_id)

    def get_goal_deadlines(self, goal_id: int) -> list[Deadline]:
        """Fetch all deadlines for a goal, sorted by urgency."""
        deadlines = self._repo.get_goal_deadlines(goal_id)
        return self.sort_deadlines(deadlines)

    def get_all_deadlines(self) -> list[Deadline]:
        """Fetch all deadlines across all goals, sorted by urgency."""
        deadlines = self._repo.get_all_deadlines()
        return self.sort_deadlines(deadlines)

    def mark_completed(self, deadline_id: int) -> None:
        """Mark a deadline as completed."""
        self._repo.mark_completed(deadline_id)
