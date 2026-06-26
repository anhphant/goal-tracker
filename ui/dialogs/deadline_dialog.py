"""
ui/dialogs/deadline_dialog.py
────────────────────────────────────────────────────────────────
Add / Edit deadline dialog.
Fields: Title, Description, Due DateTime (QDateTimeEdit with calendar popup).
Validates title (required) and due date (required).
"""
from __future__ import annotations
import ui.theme as _t

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton,
    QMessageBox, QFrame, QDateTimeEdit,
)
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QFont, QCursor

from ui.widgets import _ff


class DeadlineDialog(QDialog):
    """Dialog for adding or editing a Deadline."""

    def __init__(
        self,
        goal_id: int,
        deadline_service,
        parent=None,
        deadline_to_edit=None,
    ):
        super().__init__(parent)
        self._goal_id         = goal_id
        self._service         = deadline_service
        self._deadline_to_edit = deadline_to_edit

        mode = "Edit Deadline" if deadline_to_edit else "Add Deadline"
        self.setWindowTitle(mode)
        self.setMinimumWidth(480)
        self.setModal(True)
        self.setStyleSheet(
            _t.STYLESHEET + f"QDialog {{ background-color: {_t.BG_SURFACE}; }}"
        )

        self._setup_ui(mode)
        if deadline_to_edit:
            self._populate()

    # ── UI Construction ───────────────────────────────────────────────────────

    def _setup_ui(self, mode: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Title
        title_lbl = QLabel(f"⏳  {mode}")
        title_lbl.setFont(QFont(_ff(), 14, QFont.Bold))
        title_lbl.setStyleSheet(
            f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        layout.addWidget(title_lbl)

        sub = QLabel("Set a title, optional description, and due date/time.")
        sub.setStyleSheet(
            f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;"
        )
        layout.addWidget(sub)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        layout.addWidget(sep)

        # Form
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)

        def lbl(text: str) -> QLabel:
            l = QLabel(text)
            l.setStyleSheet(
                f"color: {_t.TEXT_MUTED}; font-size: 11px; font-weight: 700;"
                f" background: transparent; border: none;"
            )
            return l

        # Title field
        self._title_edit = QLineEdit()
        self._title_edit.setPlaceholderText("e.g. Submit Final Report")
        self._title_edit.returnPressed.connect(self._save)
        form.addRow(lbl("Title *"), self._title_edit)

        # Description field
        self._desc_edit = QTextEdit()
        self._desc_edit.setPlaceholderText("Optional – additional notes…")
        self._desc_edit.setFixedHeight(72)
        form.addRow(lbl("Description"), self._desc_edit)

        # Due DateTime field
        self._due_dt_edit = QDateTimeEdit()
        self._due_dt_edit.setDisplayFormat("dd/MM/yyyy  HH:mm")
        self._due_dt_edit.setCalendarPopup(True)
        self._due_dt_edit.setDateTime(
            QDateTime.currentDateTime().addDays(7)   # default: 1 week from now
        )
        self._due_dt_edit.setStyleSheet(
            f"""
            QDateTimeEdit {{
                background-color: {_t.BG_ELEVATED};
                border: 2px solid {_t.BORDER};
                border-radius: {_t.CURRENT_THEME.get('border_radius', 8)}px;
                padding: 8px 12px;
                color: {_t.TEXT_PRIMARY};
            }}
            QDateTimeEdit:focus {{ border-color: {_t.ACCENT}; }}
            QDateTimeEdit::drop-down {{
                border: none;
                width: 24px;
            }}
            """
        )
        form.addRow(lbl("Due Date *"), self._due_dt_edit)

        layout.addLayout(form)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setFixedHeight(34)
        btn_cancel.setCursor(QCursor(Qt.PointingHandCursor))
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_save = QPushButton(
            "Save Changes" if self._deadline_to_edit else "Create Deadline"
        )
        btn_save.setObjectName("btn_primary")
        btn_save.setFixedHeight(34)
        btn_save.setCursor(QCursor(Qt.PointingHandCursor))
        btn_save.setDefault(True)
        btn_save.setAutoDefault(True)
        btn_save.clicked.connect(self._save)
        btn_row.addWidget(btn_save)

        layout.addLayout(btn_row)

    # ── Populate for edit mode ────────────────────────────────────────────────

    def _populate(self):
        dl = self._deadline_to_edit
        self._title_edit.setText(dl.title)
        if dl.description:
            self._desc_edit.setPlainText(dl.description)

        from datetime import datetime
        due = dl.due_date
        if not isinstance(due, datetime):
            due = datetime.fromisoformat(str(due))

        q_dt = QDateTime(
            due.year, due.month, due.day,
            due.hour, due.minute, due.second,
        )
        self._due_dt_edit.setDateTime(q_dt)

    # ── Save ──────────────────────────────────────────────────────────────────

    def _save(self):
        from datetime import datetime

        title = self._title_edit.text().strip()
        desc  = self._desc_edit.toPlainText().strip() or None
        q_dt  = self._due_dt_edit.dateTime()
        due   = datetime(
            q_dt.date().year(),
            q_dt.date().month(),
            q_dt.date().day(),
            q_dt.time().hour(),
            q_dt.time().minute(),
            q_dt.time().second(),
        )

        try:
            if self._deadline_to_edit:
                self._service.update_deadline(
                    deadline_id = self._deadline_to_edit.id,
                    title       = title,
                    due_date    = due,
                    description = desc,
                )
            else:
                self._service.create_deadline(
                    goal_id     = self._goal_id,
                    title       = title,
                    due_date    = due,
                    description = desc,
                )
            self.accept()

        except ValueError as e:
            QMessageBox.warning(self, "Validation Error", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
