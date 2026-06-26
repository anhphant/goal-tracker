"""
ui/deadline_widgets.py
────────────────────────────────────────────────────────────────
Reusable deadline widgets used on the Dashboard.

UpcomingDeadlinesWidget
  • Shows all deadlines across all goals, sorted by urgency
  • Live countdown via QTimer (1 s)
  • Double-click → opens GoalDetailDialog for that goal
  • Color-coded by WarningLevel
"""
from __future__ import annotations
import ui.theme as _t

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QFrame, QSizePolicy,
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QColor

from ui.widgets import _ff
from services.deadline_service import WARNING_COLORS
from models.warning_level import WarningLevel


# ── Single row in the Upcoming Deadlines list ─────────────────────────────────

class _UpcomingDeadlineRow(QFrame):
    """
    A single row in the Upcoming Deadlines dashboard widget.
    Shows: warning emoji | deadline title | goal name | countdown | badge
    Double-click → emits goal_double_clicked(goal_id)
    """
    goal_double_clicked = Signal(int)

    def __init__(self, deadline, goal_name: str, parent=None):
        super().__init__(parent)
        self.deadline  = deadline
        self._goal_name = goal_name

        level = deadline.get_warning_level()
        color = WARNING_COLORS.get(level, "#757575")
        br    = _t.CURRENT_THEME.get("border_radius", 8)

        self.setObjectName("UpcomingDeadlineRow")
        self.setStyleSheet(f"""
            #UpcomingDeadlineRow {{
                background-color: {_t.BG_ELEVATED};
                border: 1px solid {_t.BORDER};
                border-left: 4px solid {color};
                border-radius: {max(br - 4, 0)}px;
            }}
            #UpcomingDeadlineRow:hover {{
                background-color: {_t.BG_SURFACE};
                border-left: 4px solid {color};
            }}
        """)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)

        row = QHBoxLayout(self)
        row.setContentsMargins(10, 7, 12, 7)
        row.setSpacing(10)

        # Warning emoji
        emoji_lbl = QLabel(level.emoji)
        emoji_lbl.setStyleSheet(
            "font-size: 14px; background: transparent; border: none;"
        )
        emoji_lbl.setFixedWidth(22)
        row.addWidget(emoji_lbl)

        # Title + goal name (stacked)
        title_col = QVBoxLayout()
        title_col.setSpacing(1)

        title_lbl = QLabel(deadline.title)
        title_lbl.setFont(QFont(_ff(), 11, QFont.Bold))
        title_lbl.setStyleSheet(
            f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        title_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        title_col.addWidget(title_lbl)

        goal_lbl = QLabel(f"🎯 {goal_name}")
        goal_lbl.setStyleSheet(
            f"color: {_t.TEXT_MUTED}; font-size: 10px;"
            f" background: transparent; border: none;"
        )
        title_col.addWidget(goal_lbl)

        row.addLayout(title_col, 1)

        # Countdown label (updated by parent timer)
        self._countdown_lbl = QLabel(deadline.remaining_text())
        self._countdown_lbl.setFont(QFont(_ff(), 11, QFont.Bold))
        self._countdown_lbl.setStyleSheet(
            f"color: {color}; background: transparent; border: none;"
        )
        self._countdown_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._countdown_lbl.setFixedWidth(120)
        row.addWidget(self._countdown_lbl)

        # Warning badge
        badge = QLabel(f"  {level.label}  ")
        badge.setFont(QFont(_ff(), 9, QFont.ExtraBold))
        badge.setStyleSheet(f"""
            color: {_t.BG_BASE};
            background-color: {color};
            border-radius: {max(br - 4, 4)}px;
            padding: 1px 4px;
            border: none;
        """)
        badge.setFixedHeight(20)
        badge.setAlignment(Qt.AlignCenter)
        badge.setMinimumWidth(80)
        row.addWidget(badge)

    def refresh_countdown(self):
        """Update countdown text — called every second by parent timer."""
        self._countdown_lbl.setText(self.deadline.remaining_text())

    def mouseDoubleClickEvent(self, event):
        self.goal_double_clicked.emit(self.deadline.goal_id)
        super().mouseDoubleClickEvent(event)


# ── Upcoming Deadlines Widget (Dashboard) ─────────────────────────────────────

class UpcomingDeadlinesWidget(QWidget):
    """
    Dashboard section widget: "Upcoming Deadlines"
    • Fetches all deadlines sorted by urgency
    • Live 1-second countdown via QTimer
    • Double-click row → opens GoalDetailDialog
    • Shows up to MAX_ROWS rows (rest accessible via GoalDetail)
    """

    MAX_ROWS = 10   # Maximum rows shown on dashboard

    def __init__(self, deadline_service, goal_manager, parent=None):
        super().__init__(parent)
        self._service  = deadline_service
        self._gm       = goal_manager
        self._row_widgets: list[_UpcomingDeadlineRow] = []

        self._build()
        self._start_timer()

    # ── Build ─────────────────────────────────────────────────────────────────

    def _build(self):
        self.setStyleSheet("background: transparent;")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(12)

        # ── Section header ────────────────────────────────────────────────────
        from ui.widgets import SectionHeader
        hdr = SectionHeader("⏳  Upcoming Deadlines")
        outer.addWidget(hdr)

        sub = QLabel("Double-click a row to open the goal's deadline manager.")
        sub.setStyleSheet(
            f"color: {_t.TEXT_MUTED}; font-size: 11px;"
            f" background: transparent; border: none;"
        )
        outer.addWidget(sub)

        # ── List container (will be rebuilt on refresh) ───────────────────────
        self._list_frame = QFrame()
        self._list_frame.setStyleSheet("background: transparent; border: none;")
        self._list_layout = QVBoxLayout(self._list_frame)
        self._list_layout.setContentsMargins(0, 0, 0, 0)
        self._list_layout.setSpacing(6)
        outer.addWidget(self._list_frame)

        self._populate()

    def _populate(self):
        """Clear and rebuild the deadline rows."""
        # Remove old rows
        while self._list_layout.count():
            item = self._list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._row_widgets = []

        deadlines = self._service.get_all_deadlines()
        # Exclude completed unless they're the only ones
        active = [d for d in deadlines if not d.is_completed()]
        done   = [d for d in deadlines if d.is_completed()]

        # Show active first, then up to a few completed
        shown = (active + done[:2])[: self.MAX_ROWS]

        if not shown:
            empty_lbl = QLabel("📭  No deadlines yet. Open a goal and add a deadline.")
            empty_lbl.setStyleSheet(
                f"color: {_t.TEXT_DIMMED}; font-size: 12px;"
                f" background: transparent; border: none;"
            )
            self._list_layout.addWidget(empty_lbl)
            return

        # Build goal name map
        goals = {g.id: g.name for g in self._gm.get_all_goals()}

        for dl in shown:
            goal_name = goals.get(dl.goal_id, "Unknown Goal")
            row = _UpcomingDeadlineRow(dl, goal_name, parent=self._list_frame)
            row.goal_double_clicked.connect(self._open_goal_detail)
            self._list_layout.addWidget(row)
            self._row_widgets.append(row)

        # Overflow hint
        if len(deadlines) > self.MAX_ROWS:
            hint = QLabel(
                f"  +{len(deadlines) - self.MAX_ROWS} more — open a goal to see all deadlines"
            )
            hint.setStyleSheet(
                f"color: {_t.TEXT_DIMMED}; font-size: 11px;"
                f" background: transparent; border: none;"
            )
            self._list_layout.addWidget(hint)

    def refresh(self):
        """Full refresh — called when deadlines change."""
        self._populate()

    # ── QTimer ────────────────────────────────────────────────────────────────

    def _start_timer(self):
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def _tick(self):
        for row in self._row_widgets:
            row.refresh_countdown()

    # ── Double-click → GoalDetailDialog ──────────────────────────────────────

    def _open_goal_detail(self, goal_id: int):
        from ui.dialogs.goal_detail_dialog import GoalDetailDialog
        try:
            goal = self._gm.get_goal(goal_id)
        except Exception:
            return

        dlg = GoalDetailDialog(
            goal             = goal,
            goal_manager     = self._gm,
            deadline_service = self._service,
            parent           = self,
        )
        dlg.exec()
        # Refresh rows after dialog closes (user may have changed deadlines)
        self._populate()
