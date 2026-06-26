"""Dialog – Add a new category."""
import ui.theme as _t

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ui.widgets import _ff


class AddCategoryDialog(QDialog):

    def __init__(self, goal_manager, parent=None, category_to_edit=None):
        super().__init__(parent)
        self.goal_manager = goal_manager
        self.category_id  = None
        self.category_to_edit = category_to_edit
        mode = "Edit Category" if self.category_to_edit else "Add Category"
        self.setWindowTitle(mode)
        self.setMinimumWidth(360)
        self.setModal(True)
        self.setStyleSheet(_t.STYLESHEET + f"QDialog {{ background-color: {_t.BG_SURFACE}; }}")
        self._setup_ui(mode)
        if self.category_to_edit:
            self._populate()

    def _setup_ui(self, mode: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(14)

        title = QLabel(f"🗂️  {mode}")
        title.setFont(QFont(_ff(), 14, QFont.Bold))
        title.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        layout.addWidget(title)

        sub = QLabel("Create a category to group related goals.")
        sub.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
        layout.addWidget(sub)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine); layout.addWidget(sep)

        nm_lbl = QLabel("Category Name")
        nm_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; font-weight: 700; background: transparent; border: none;")
        layout.addWidget(nm_lbl)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g. Programming, Fitness, Music…")
        self.name_edit.returnPressed.connect(self._save)
        layout.addWidget(self.name_edit)

        btn_row = QHBoxLayout(); btn_row.addStretch()
        btn_cancel = QPushButton("Cancel"); btn_cancel.setFixedHeight(34)
        btn_cancel.setCursor(Qt.PointingHandCursor); btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)
        btn_save = QPushButton("Save Changes" if self.category_to_edit else "Create Category"); btn_save.setObjectName("btn_primary")
        btn_save.setFixedHeight(34); btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setDefault(True); btn_save.setAutoDefault(True)
        btn_save.clicked.connect(self._save); btn_row.addWidget(btn_save)
        layout.addLayout(btn_row)

    def _populate(self):
        self.name_edit.setText(self.category_to_edit.name)

    def _save(self):
        try:
            name = self.name_edit.text().strip()
            if self.category_to_edit:
                self.goal_manager.update_category(self.category_to_edit.id, name)
                self.category_id = self.category_to_edit.id
            else:
                self.category_id = self.goal_manager.create_category(name)
            self.accept()
        except ValueError as e: QMessageBox.warning(self, "Validation Error", str(e))
        except Exception as e:  QMessageBox.critical(self, "Error", str(e))