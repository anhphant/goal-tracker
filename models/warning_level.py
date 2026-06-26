"""
models/warning_level.py
────────────────────────────────────────────────────────────────
WarningLevel Enum — represents the urgency stage of a deadline.
Sort order: most urgent first (OVERDUE=0) → least urgent / done last.
"""
from enum import Enum


class WarningLevel(Enum):
    """Urgency levels for deadlines, ordered from most to least urgent."""

    # ── Active deadline levels (ordered: most urgent → least urgent) ──────────
    OVERDUE      = 0   # Past due date
    ONE_HOUR     = 1   # ≤ 1 hour remaining
    TWO_HOURS    = 2   # ≤ 2 hours remaining
    THREE_HOURS  = 3   # ≤ 3 hours remaining
    ONE_DAY      = 4   # ≤ 1 day remaining
    TWO_DAYS     = 5   # ≤ 2 days remaining
    THREE_DAYS   = 6   # ≤ 3 days remaining
    ONE_WEEK     = 7   # ≤ 1 week remaining
    TWO_WEEKS    = 8   # ≤ 2 weeks remaining
    THREE_WEEKS  = 9   # ≤ 3 weeks remaining
    NORMAL       = 10  # > 3 weeks remaining
    COMPLETED    = 11  # Deadline is marked complete

    @property
    def sort_key(self) -> int:
        """Lower → shown first in sorted lists."""
        return self.value

    @property
    def label(self) -> str:
        """Human-readable badge text."""
        _labels = {
            WarningLevel.NORMAL:      "On Track",
            WarningLevel.THREE_WEEKS: "3 Weeks Left",
            WarningLevel.TWO_WEEKS:   "2 Weeks Left",
            WarningLevel.ONE_WEEK:    "1 Week Left",
            WarningLevel.THREE_DAYS:  "3 Days Left",
            WarningLevel.TWO_DAYS:    "2 Days Left",
            WarningLevel.ONE_DAY:     "1 Day Left",
            WarningLevel.THREE_HOURS: "3 Hours Left",
            WarningLevel.TWO_HOURS:   "2 Hours Left",
            WarningLevel.ONE_HOUR:    "1 Hour Left!",
            WarningLevel.OVERDUE:     "Overdue",
            WarningLevel.COMPLETED:   "Completed",
        }
        return _labels.get(self, "Unknown")

    @property
    def emoji(self) -> str:
        """Emoji indicator for the warning level."""
        _emojis = {
            WarningLevel.NORMAL:      "🟢",
            WarningLevel.THREE_WEEKS: "🟢",
            WarningLevel.TWO_WEEKS:   "🟡",
            WarningLevel.ONE_WEEK:    "🟠",
            WarningLevel.THREE_DAYS:  "🟠",
            WarningLevel.TWO_DAYS:    "🔴",
            WarningLevel.ONE_DAY:     "🔴",
            WarningLevel.THREE_HOURS: "🔴",
            WarningLevel.TWO_HOURS:   "🔴",
            WarningLevel.ONE_HOUR:    "🔥",
            WarningLevel.OVERDUE:     "🔥",
            WarningLevel.COMPLETED:   "✅",
        }
        return _emojis.get(self, "❓")
