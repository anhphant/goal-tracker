"""
ui/dialogs/goal_detail_dialog.py
────────────────────────────────────────────────────────────────
GoalDetailDialog — shows full goal info + all its deadlines as cards.

Features:
• Deadline cards with live countdown (QTimer, 1-second interval)
• Warning badge with color coded by WarningLevel
• Right-click context menu: Edit / Mark Completed / Delete
• + Deadline button in header
• Deadlines sorted by urgency (Overdue first → Completed last)
"""
from __future__ import annotations
import ui.theme as _t

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QWidget, QFrame,
    QMessageBox, QMenu, QSizePolicy,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QCursor, QColor

from ui.widgets import _ff
from models.warning_level import WarningLevel
from services.deadline_service import WARNING_COLORS


class _DeadlineCard(QFrame):
    """
    Single deadline card widget.
    Displays: title, due date, large countdown, warning badge, action buttons.
    The countdown label is updated externally (by the dialog's QTimer).
    """

    def __init__(self, deadline, service, goal_name: str, parent=None):
        super().__init__(parent)
        self.deadline   = deadline
        self._service   = service
        self._goal_name = goal_name
        self._build()

    def _build(self):
        level  = self.deadline.get_warning_level()
        color  = WARNING_COLORS.get(level, "#757575")
        br     = _t.CURRENT_THEME.get("border_radius", 8)

        self.setObjectName("DeadlineCard")
        self.setStyleSheet(f"""
            #DeadlineCard {{
                background-color: {_t.BG_SURFACE};
                border: 2px solid {_t.BORDER};
                border-left: 6px solid {color};
                border-radius: {br}px;
            }}
        """)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(8)

        # ── Header row ────────────────────────────────────────────────────────
        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        # Emoji icon + title
        title_lbl = QLabel(f"{level.emoji}  {self.deadline.title}")
        title_lbl.setFont(QFont(_ff(), 14, QFont.Bold))
        title_lbl.setStyleSheet(
            f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        title_lbl.setWordWrap(True)
        header_row.addWidget(title_lbl, 1)

        # Warning badge
        badge = QLabel(f"  {level.label}  ")
        badge.setFont(QFont(_ff(), 10, QFont.ExtraBold))
        badge.setStyleSheet(f"""
            color: {_t.BG_BASE};
            background-color: {color};
            border-radius: {max(br - 2, 6)}px;
            padding: 2px 6px;
            border: none;
        """)
        badge.setFixedHeight(24)
        badge.setAlignment(Qt.AlignCenter)
        header_row.addWidget(badge)

        root.addLayout(header_row)

        # ── Due date ──────────────────────────────────────────────────────────
        from datetime import datetime
        due = self.deadline.due_date
        if not isinstance(due, datetime):
            due = datetime.fromisoformat(str(due))
        due_str = due.strftime("📅  %d/%m/%Y  %H:%M")

        due_lbl = QLabel(due_str)
        due_lbl.setStyleSheet(
            f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;"
        )
        root.addWidget(due_lbl)

        # ── Description ───────────────────────────────────────────────────────
        if self.deadline.description:
            desc_lbl = QLabel(self.deadline.description)
            desc_lbl.setStyleSheet(
                f"color: {_t.TEXT_MUTED}; font-size: 11px;"
                f" font-style: italic; background: transparent; border: none;"
            )
            desc_lbl.setWordWrap(True)
            root.addWidget(desc_lbl)

        # ── Countdown (large) ─────────────────────────────────────────────────
        self._countdown_lbl = QLabel(self.deadline.remaining_text())
        self._countdown_lbl.setFont(QFont(_ff(), 22, QFont.Black))
        self._countdown_lbl.setStyleSheet(
            f"color: {color}; background: transparent; border: none; letter-spacing: 1px;"
        )
        root.addWidget(self._countdown_lbl)

        # ── Divider ───────────────────────────────────────────────────────────
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"border: none; background: {_t.BORDER}; max-height: 1px;")
        root.addWidget(div)

        # ── Action buttons ────────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        if not self.deadline.is_completed():
            btn_done = QPushButton("✓  Complete")
            btn_done.setObjectName("btn_primary")
            btn_done.setFixedHeight(30)
            btn_done.setCursor(QCursor(Qt.PointingHandCursor))
            btn_done.clicked.connect(self._mark_complete)
            btn_row.addWidget(btn_done)

        btn_edit = QPushButton("Edit")
        btn_edit.setObjectName("btn_secondary")
        btn_edit.setFixedHeight(30)
        btn_edit.setCursor(QCursor(Qt.PointingHandCursor))
        btn_edit.clicked.connect(self._edit)
        btn_row.addWidget(btn_edit)

        btn_del = QPushButton("Delete")
        btn_del.setObjectName("btn_danger")
        btn_del.setFixedHeight(30)
        btn_del.setCursor(QCursor(Qt.PointingHandCursor))
        btn_del.clicked.connect(self._delete)
        btn_row.addWidget(btn_del)

        btn_row.addStretch()
        root.addLayout(btn_row)

        # ── Right-click context menu ──────────────────────────────────────────
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._context_menu)

    # ── Countdown update (called by parent QTimer) ────────────────────────────

    def refresh_countdown(self):
        """Update the countdown label text. Called every second by parent timer."""
        self._countdown_lbl.setText(self.deadline.remaining_text())

    # ── Actions ───────────────────────────────────────────────────────────────

    def _mark_complete(self):
        reply = QMessageBox.question(
            self, "Mark Completed",
            f"Mark \"{self.deadline.title}\" as completed?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes,
        )
        if reply == QMessageBox.Yes:
            self._service.mark_completed(self.deadline.id)
            self._notify_parent_refresh()

    def _edit(self):
        from ui.dialogs.deadline_dialog import DeadlineDialog
        dlg = DeadlineDialog(
            goal_id          = self.deadline.goal_id,
            deadline_service = self._service,
            parent           = self,
            deadline_to_edit = self.deadline,
        )
        if dlg.exec():
            self._notify_parent_refresh()

    def _delete(self):
        reply = QMessageBox.question(
            self, "Delete Deadline",
            f"Delete \"{self.deadline.title}\" permanently?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            self._service.delete_deadline(self.deadline.id)
            self._notify_parent_refresh()

    def _context_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {_t.BG_SURFACE};
                border: 2px solid {_t.BORDER};
                border-radius: {_t.CURRENT_THEME.get('border_radius', 8)}px;
                padding: 4px;
                color: {_t.TEXT_PRIMARY};
            }}
            QMenu::item {{
                padding: 8px 20px;
                border-radius: {max(_t.CURRENT_THEME.get('border_radius', 8) - 2, 4)}px;
            }}
            QMenu::item:selected {{
                background-color: {_t.BG_ELEVATED};
                color: {_t.ACCENT};
            }}
        """)

        if not self.deadline.is_completed():
            act_done = menu.addAction("✓  Mark Completed")
            act_done.triggered.connect(self._mark_complete)

        act_edit = menu.addAction("✎  Edit")
        act_edit.triggered.connect(self._edit)

        menu.addSeparator()
        act_del = menu.addAction("🗑  Delete")
        act_del.triggered.connect(self._delete)

        menu.exec(self.mapToGlobal(pos))

    def _notify_parent_refresh(self):
        """Walk up to GoalDetailDialog and trigger a full refresh."""
        p = self.parent()
        while p is not None:
            if hasattr(p, "_refresh_deadlines"):
                p._refresh_deadlines()
                return
            p = p.parent()


# ── Goal Detail Dialog ────────────────────────────────────────────────────────

class GoalDetailDialog(QDialog):
    """
    Full goal detail view with all its deadlines as live countdown cards.
    Uses a 1-second QTimer to update all countdowns without reopening.
    """

    def __init__(self, goal, goal_manager, deadline_service, parent=None):
        super().__init__(parent)
        self._goal    = goal
        self._gm      = goal_manager
        self._service = deadline_service

        self.setWindowTitle(f"Goal Detail — {goal.name}")
        self.setMinimumSize(680, 560)
        self.resize(760, 640)
        self.setModal(True)
        self.setStyleSheet(
            _t.STYLESHEET + f"QDialog {{ background-color: {_t.BG_BASE}; }}"
        )

        self._setup_ui()
        self._refresh_deadlines()
        self._start_timer()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Header bar ────────────────────────────────────────────────────────
        header_frame = QFrame()
        header_frame.setStyleSheet(
            f"background-color: {_t.BG_SURFACE}; border-bottom: 2px solid {_t.BORDER};"
        )
        header_frame.setFixedHeight(72)
        h_row = QHBoxLayout(header_frame)
        h_row.setContentsMargins(28, 0, 20, 0)
        h_row.setSpacing(14)

        goal_icon = QLabel("🎯")
        goal_icon.setStyleSheet("font-size: 24px; background: transparent; border: none;")
        h_row.addWidget(goal_icon)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        name_lbl = QLabel(self._goal.name)
        name_lbl.setFont(QFont(_ff(), 16, QFont.Black))
        name_lbl.setStyleSheet(
            f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        title_col.addWidget(name_lbl)

        sub_lbl = QLabel("Deadline Manager")
        sub_lbl.setStyleSheet(
            f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;"
        )
        title_col.addWidget(sub_lbl)
        h_row.addLayout(title_col, 1)

        btn_add = QPushButton("＋  Deadline")
        btn_add.setObjectName("btn_primary")
        btn_add.setFixedHeight(36)
        btn_add.setCursor(QCursor(Qt.PointingHandCursor))
        btn_add.clicked.connect(self._add_deadline)
        h_row.addWidget(btn_add)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(36, 36)
        btn_close.setCursor(QCursor(Qt.PointingHandCursor))
        btn_close.setStyleSheet(
            f"QPushButton {{ background: {_t.BG_ELEVATED}; border: 2px solid {_t.BORDER};"
            f" border-radius: {_t.CURRENT_THEME.get('border_radius', 8)}px; color: {_t.TEXT_MUTED}; }}"
            f"QPushButton:hover {{ color: {_t.DANGER}; border-color: {_t.DANGER}; }}"
        )
        btn_close.clicked.connect(self.reject)
        h_row.addWidget(btn_close)

        outer.addWidget(header_frame)

        # ── Scroll area for deadline cards ────────────────────────────────────
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.NoFrame)
        self._scroll.setStyleSheet("background: transparent;")
        outer.addWidget(self._scroll, 1)

        # Container widget — rebuilt each refresh
        self._cards_container = None
        self._card_widgets: list[_DeadlineCard] = []

    # ── Deadline list build ───────────────────────────────────────────────────

    def _refresh_deadlines(self):
        """Rebuild all deadline cards (called after add/edit/delete/complete)."""
        # Remove old container
        if self._cards_container:
            self._cards_container.deleteLater()
            self._cards_container = None
        self._card_widgets = []

        deadlines = self._service.get_goal_deadlines(self._goal.id)

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        if not deadlines:
            # Empty state
            empty_icon = QLabel("⏳")
            empty_icon.setStyleSheet(
                "font-size: 42px; background: transparent; border: none;"
            )
            empty_icon.setAlignment(Qt.AlignCenter)
            layout.addWidget(empty_icon)

            empty_lbl = QLabel(
                "No deadlines yet.\nClick '＋ Deadline' to add one."
            )
            empty_lbl.setStyleSheet(
                f"color: {_t.TEXT_DIMMED}; font-size: 13px;"
                f" background: transparent; border: none;"
            )
            empty_lbl.setAlignment(Qt.AlignCenter)
            empty_lbl.setWordWrap(True)
            layout.addWidget(empty_lbl)
        else:
            # Count stats
            total     = len(deadlines)
            completed = sum(1 for d in deadlines if d.is_completed())
            overdue   = sum(1 for d in deadlines if d.is_overdue())

            stats_row = QHBoxLayout()
            stats_row.setSpacing(16)
            for text, color in [
                (f"📋  {total} Total",       _t.TEXT_MUTED),
                (f"✅  {completed} Done",     "#4caf50"),
                (f"🔥  {overdue} Overdue",    "#880e4f"),
            ]:
                lbl = QLabel(text)
                lbl.setStyleSheet(
                    f"color: {color}; font-size: 12px; font-weight: 600;"
                    f" background: transparent; border: none;"
                )
                stats_row.addWidget(lbl)
            stats_row.addStretch()
            layout.addLayout(stats_row)

            # Deadline cards
            for dl in deadlines:
                card = _DeadlineCard(dl, self._service, self._goal.name, parent=container)
                layout.addWidget(card)
                self._card_widgets.append(card)

        layout.addStretch()
        self._cards_container = container
        self._scroll.setWidget(container)

    # ── QTimer countdown ─────────────────────────────────────────────────────

    def _start_timer(self):
        self._timer = QTimer(self)
        self._timer.setInterval(1000)   # 1 second
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def _tick(self):
        """Update all visible countdown labels every second."""
        for card in self._card_widgets:
            card.refresh_countdown()

    def closeEvent(self, event):
        self._timer.stop()
        super().closeEvent(event)

    # ── Actions ───────────────────────────────────────────────────────────────

    def _add_deadline(self):
        from ui.dialogs.deadline_dialog import DeadlineDialog
        dlg = DeadlineDialog(
            goal_id          = self._goal.id,
            deadline_service = self._service,
            parent           = self,
        )
        if dlg.exec():
            self._refresh_deadlines()
