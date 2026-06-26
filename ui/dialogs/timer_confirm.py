"""
ui/dialogs/timer_confirm.py
────────────────────────────
Confirmation dialog shown when the user presses ■ Stop.

After exec():
  .result_action == "save"    → call .get_save_data() for the payload
  .result_action == "discard" → session should be discarded
  .result_action == "resume"  → timer should resume, no session created
"""
from __future__ import annotations
from datetime import datetime

import ui.theme as _t

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QTextEdit, QPushButton, QFrame, QDateTimeEdit,
    QWidget,
)
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QFont
from ui.widgets import _ff, _body_ff


class TimerConfirmDialog(QDialog):
    """
    snap = {
        "goal_id"    : int,
        "goal_name"  : str,
        "start_time" : datetime,
        "end_time"   : datetime,
        "elapsed"    : int  (seconds),
    }
    """

    def __init__(self, snap: dict, goal_color: str = None, parent=None):
        super().__init__(parent)
        self.snap          = snap
        self.goal_color    = goal_color or _t.ACCENT
        self.result_action = "resume"          # safe default: do nothing
        self.setWindowTitle("Stop Timer")
        self.setMinimumWidth(520)
        self.setMinimumHeight(400)
        self.setModal(True)
        self.setStyleSheet(
            _t.STYLESHEET + f"QDialog {{ background-color: {_t.BG_SURFACE}; }}"
        )
        self._build()

    # ── build ─────────────────────────────────────────────────────────────────
    def _build(self):
        br = _t.CURRENT_THEME.get("border_radius", 8)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(30, 26, 30, 26)
        lay.setSpacing(16)

        # ── Header ───────────────────────────────────────────────────────────
        hdr = QLabel("⏱  Stop Timer")
        hdr.setFont(QFont(_ff(), 16, QFont.Bold))
        hdr.setStyleSheet(
            f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        lay.addWidget(hdr)

        # ── Goal badge ────────────────────────────────────────────────────────
        badge_w = QWidget()
        badge_w.setStyleSheet("background: transparent; border: none;")
        badge_row = QHBoxLayout(badge_w)
        badge_row.setContentsMargins(0, 0, 0, 0)
        badge_row.setSpacing(0)

        badge = QLabel(f"  {self.snap['goal_name']}  ")
        badge.setFont(QFont(_ff(), 11, QFont.Bold))
        badge.setStyleSheet(
            f"color: {self.goal_color};"
            f" background: {_t.BG_ELEVATED};"
            f" border: 2px solid {self.goal_color};"
            f" border-radius: {max(br - 2, 4)}px;"
            f" padding: 2px 0;"
        )
        badge.setFixedHeight(30)
        badge.setAlignment(Qt.AlignCenter)
        badge_row.addWidget(badge)
        badge_row.addStretch()
        lay.addWidget(badge_w)

        # ── Big elapsed display ───────────────────────────────────────────────
        h, rem = divmod(self.snap["elapsed"], 3600)
        m, s   = divmod(rem, 60)
        elapsed_str = f"{int(h):02d}:{int(m):02d}:{int(s):02d}"

        elapsed_lbl = QLabel(elapsed_str)
        elapsed_lbl.setFont(QFont(_ff(), 32, QFont.Bold))
        elapsed_lbl.setStyleSheet(
            f"color: {self.goal_color}; background: transparent; border: none;"
        )
        lay.addWidget(elapsed_lbl)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        lay.addWidget(sep)

        # ── Form ─────────────────────────────────────────────────────────────
        form = QFormLayout()
        form.setSpacing(12)
        form.setHorizontalSpacing(18)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)

        def field_lbl(text: str) -> QLabel:
            l = QLabel(text)
            l.setStyleSheet(
                f"color: {_t.TEXT_MUTED}; font-size: 11px; font-weight: 700;"
                " background: transparent; border: none;"
            )
            return l

        # Started At
        self.start_edit = QDateTimeEdit()
        self.start_edit.setDisplayFormat("yyyy-MM-dd  HH:mm:ss")
        self.start_edit.setCalendarPopup(True)
        _fill_qdt(self.snap["start_time"], self.start_edit)
        form.addRow(field_lbl("Started At"), self.start_edit)

        # Ended At
        self.end_edit = QDateTimeEdit()
        self.end_edit.setDisplayFormat("yyyy-MM-dd  HH:mm:ss")
        self.end_edit.setCalendarPopup(True)
        _fill_qdt(self.snap["end_time"], self.end_edit)
        form.addRow(field_lbl("Ended At"), self.end_edit)

        # Note
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Optional – notes about this session…")
        self.note_edit.setFixedHeight(72)
        form.addRow(field_lbl("Note"), self.note_edit)

        lay.addLayout(form)

        sep2 = QFrame(); sep2.setFrameShape(QFrame.HLine)
        lay.addWidget(sep2)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        btn_resume = QPushButton("▶  Resume Timer")
        btn_resume.setFixedHeight(38)
        btn_resume.setCursor(Qt.PointingHandCursor)
        btn_resume.clicked.connect(self._do_resume)
        btn_row.addWidget(btn_resume)

        btn_row.addStretch()

        btn_disc = QPushButton("✕  Discard")
        btn_disc.setObjectName("btn_danger")
        btn_disc.setFixedHeight(38)
        btn_disc.setCursor(Qt.PointingHandCursor)
        btn_disc.clicked.connect(self._do_discard)
        btn_row.addWidget(btn_disc)

        btn_save = QPushButton("✔  Save Session")
        btn_save.setObjectName("btn_primary")
        btn_save.setFixedHeight(38)
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._do_save)
        btn_row.addWidget(btn_save)

        lay.addLayout(btn_row)

    # ── slots ─────────────────────────────────────────────────────────────────
    def _do_save(self):
        self.result_action = "save"
        self.accept()

    def _do_discard(self):
        self.result_action = "discard"
        self.reject()

    def _do_resume(self):
        self.result_action = "resume"
        self.reject()

    # ── data ──────────────────────────────────────────────────────────────────
    def get_save_data(self) -> dict:
        """Only meaningful when result_action == 'save'."""
        start = self.start_edit.dateTime().toPython()
        end   = self.end_edit.dateTime().toPython()
        # Ensure at least 1-second duration (> 0 required by GoalManager)
        dur   = max((end - start).total_seconds() / 3600.0, 1 / 3600.0)
        return {
            "goal_id":    self.snap["goal_id"],
            "started_at": start.strftime("%Y-%m-%d %H:%M:%S"),
            "duration":   dur,
            "note":       self.note_edit.toPlainText().strip() or None,
        }


# ── helper ────────────────────────────────────────────────────────────────────
def _fill_qdt(dt: datetime, widget: QDateTimeEdit):
    widget.setDateTime(QDateTime(
        dt.year, dt.month, dt.day,
        dt.hour, dt.minute, dt.second
    ))
