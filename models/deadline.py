"""
models/deadline.py
────────────────────────────────────────────────────────────────
Deadline dataclass — represents a single deadline linked to a Goal.
Contains helper methods for time computation and warning classification.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime

from models.warning_level import WarningLevel


@dataclass
class Deadline:
    id:           int | None
    goal_id:      int
    title:        str
    description:  str | None
    due_date:     datetime
    completed:    int           # 0 = pending, 1 = done
    completed_at: datetime | None
    created_at:   datetime | None

    # ── Time helpers ──────────────────────────────────────────────────────────

    def remaining_seconds(self) -> int:
        """Seconds until due_date. Negative if overdue."""
        if self.is_completed():
            return 0
        now = datetime.now()
        due = self.due_date if isinstance(self.due_date, datetime) else \
              datetime.fromisoformat(str(self.due_date))
        return int((due - now).total_seconds())

    def remaining_text(self) -> str:
        """
        Human-readable countdown string.
        e.g. '2d 15h 30m', '3h 22m 45s', 'Overdue 1d 4h', 'Completed'
        """
        if self.is_completed():
            return "Completed"

        secs = self.remaining_seconds()

        if secs <= 0:
            # Overdue — show elapsed since due date
            elapsed = abs(secs)
            d, rem  = divmod(elapsed, 86400)
            h, rem2 = divmod(rem, 3600)
            m, s    = divmod(rem2, 60)
            if d > 0:
                return f"Overdue {d}d {h}h"
            elif h > 0:
                return f"Overdue {h}h {m}m"
            else:
                return f"Overdue {m}m {s}s"

        d, rem  = divmod(secs, 86400)
        h, rem2 = divmod(rem, 3600)
        m, s    = divmod(rem2, 60)

        # Show hours + minutes when less than 1 day
        if d == 0 and h > 0:
            return f"{h}h {m}m {s}s"
        elif d == 0 and h == 0:
            return f"{m}m {s}s"
        elif d == 1:
            return f"{d}d {h}h {m}m"
        else:
            return f"{d}d {h}h"

    def is_overdue(self) -> bool:
        """True if past due date and not completed."""
        if self.is_completed():
            return False
        return self.remaining_seconds() < 0

    def is_completed(self) -> bool:
        """True if the deadline has been marked as completed."""
        return bool(self.completed)

    def get_warning_level(self) -> WarningLevel:
        """Classify deadline into a WarningLevel based on remaining time."""
        if self.is_completed():
            return WarningLevel.COMPLETED

        secs = self.remaining_seconds()

        if secs < 0:
            return WarningLevel.OVERDUE

        HOUR   = 3600
        DAY    = 86400
        WEEK   = 7  * DAY
        WEEK2  = 14 * DAY
        WEEK3  = 21 * DAY

        if secs <= HOUR:
            return WarningLevel.ONE_HOUR
        elif secs <= 2 * HOUR:
            return WarningLevel.TWO_HOURS
        elif secs <= 3 * HOUR:
            return WarningLevel.THREE_HOURS
        elif secs <= DAY:
            return WarningLevel.ONE_DAY
        elif secs <= 2 * DAY:
            return WarningLevel.TWO_DAYS
        elif secs <= 3 * DAY:
            return WarningLevel.THREE_DAYS
        elif secs <= WEEK:
            return WarningLevel.ONE_WEEK
        elif secs <= WEEK2:
            return WarningLevel.TWO_WEEKS
        elif secs <= WEEK3:
            return WarningLevel.THREE_WEEKS
        else:
            return WarningLevel.NORMAL
