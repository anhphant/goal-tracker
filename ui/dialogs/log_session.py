"""Dialog – Log or edit a work session for a goal."""
import ui.theme as _t
from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QComboBox, QTextEdit,
    QDateTimeEdit, QPushButton, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QFont
from ui.widgets import _ff


class LogSessionDialog(QDialog):

    def __init__(
        self,
        goal_manager,
        parent=None,
        preselect_goal_id: int | None = None,
        session_to_edit=None
    ):
        super().__init__(parent)
        self.goal_manager      = goal_manager
        self.session_id        = None
        self.preselect_goal_id = preselect_goal_id
        self.session_to_edit   = session_to_edit
        
        mode = "Edit Session" if self.session_to_edit else "Log Session"
        self.setWindowTitle(mode)
        self.setMinimumWidth(460)
        self.setModal(True)
        self.setStyleSheet(_t.STYLESHEET + f"QDialog {{ background-color: {_t.BG_SURFACE}; }}")
        self._setup_ui(mode)
        self._load_goals()
        self._populate_if_editing()

    def _setup_ui(self, mode: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title = QLabel(f"⏱️  {mode}")
        title.setFont(QFont(_ff(), 14, QFont.Bold))
        title.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        layout.addWidget(title)

        sub_text = "Modify your session details." if self.session_to_edit else "Record time you spent working on a goal."
        sub = QLabel(sub_text)
        sub.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
        layout.addWidget(sub)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine); layout.addWidget(sep)

        form = QFormLayout(); form.setSpacing(12); form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; font-weight: 700; background: transparent; border: none;")
            return l

        self.goal_combo = QComboBox()
        # Allow user to change the goal for an existing session
        form.addRow(lbl("Goal"), self.goal_combo)

        now = QDateTime.currentDateTime()
        one_hour_ago = now.addSecs(-3600)

        self.started_at_edit = QDateTimeEdit()
        self.started_at_edit.setDateTime(one_hour_ago)
        self.started_at_edit.setDisplayFormat("yyyy-MM-dd  HH:mm")
        self.started_at_edit.setCalendarPopup(True)
        form.addRow(lbl("Started At"), self.started_at_edit)
        
        self.ended_at_edit = QDateTimeEdit()
        self.ended_at_edit.setDateTime(now)
        self.ended_at_edit.setDisplayFormat("yyyy-MM-dd  HH:mm")
        self.ended_at_edit.setCalendarPopup(True)
        form.addRow(lbl("Ended At"), self.ended_at_edit)

        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Optional – note about this session…")
        self.note_edit.setFixedHeight(70)
        form.addRow(lbl("Note"), self.note_edit)

        layout.addLayout(form)

        btn_row = QHBoxLayout(); btn_row.addStretch()
        btn_cancel = QPushButton("Cancel"); btn_cancel.setFixedHeight(34)
        btn_cancel.setCursor(Qt.PointingHandCursor); btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)
        
        btn_save = QPushButton("Save Changes" if self.session_to_edit else "Log Session")
        btn_save.setObjectName("btn_primary")
        btn_save.setFixedHeight(34); btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setDefault(True); btn_save.setAutoDefault(True)
        btn_save.clicked.connect(self._save); btn_row.addWidget(btn_save)
        layout.addLayout(btn_row)

    def _load_goals(self):
        self.goal_combo.clear()
        goals = self.goal_manager.get_all_goals()
        selected = 0
        
        target_goal_id = self.session_to_edit.goal_id if self.session_to_edit else self.preselect_goal_id
        
        for i, g in enumerate(goals):
            self.goal_combo.addItem(g.name, g.id)
            if g.id == target_goal_id:
                selected = i
        if goals: self.goal_combo.setCurrentIndex(selected)

    def _populate_if_editing(self):
        if not self.session_to_edit:
            return
            
        try:
            started_dt = datetime.fromisoformat(self.session_to_edit.started_at)
            ended_dt = started_dt + timedelta(hours=self.session_to_edit.duration)
            
            self.started_at_edit.setDateTime(QDateTime(
                started_dt.year, started_dt.month, started_dt.day,
                started_dt.hour, started_dt.minute, started_dt.second
            ))
            
            self.ended_at_edit.setDateTime(QDateTime(
                ended_dt.year, ended_dt.month, ended_dt.day,
                ended_dt.hour, ended_dt.minute, ended_dt.second
            ))
            
            if self.session_to_edit.note:
                self.note_edit.setPlainText(self.session_to_edit.note)
        except Exception:
            pass # fallback to current time if parsing fails

    def _save(self):
        start_dt = self.started_at_edit.dateTime().toPython()
        end_dt = self.ended_at_edit.dateTime().toPython()
        
        duration = (end_dt - start_dt).total_seconds() / 3600.0
        
        if duration <= 0:
            QMessageBox.warning(self, "Invalid Time", "End time must be after start time.")
            return

        try:
            started_at_str = start_dt.strftime("%Y-%m-%d %H:%M:%S")
            note = self.note_edit.toPlainText().strip() or None
            
            if self.session_to_edit:
                self.goal_manager.update_session(
                    session_id=self.session_to_edit.id,
                    duration=duration,
                    started_at=started_at_str,
                    note=note,
                    goal_id=self.goal_combo.currentData()
                )
                self.session_id = self.session_to_edit.id
            else:
                self.session_id = self.goal_manager.log_session(
                    goal_id    = self.goal_combo.currentData(),
                    duration   = duration,
                    started_at = started_at_str,
                    note       = note
                )
            self.accept()
        except ValueError as e: 
            QMessageBox.warning(self, "Validation Error", str(e))
        except Exception as e:  
            QMessageBox.critical(self, "Error", str(e))