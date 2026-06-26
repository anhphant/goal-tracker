"""Dialog – Add a new goal."""
import ui.theme as _t

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QComboBox, QDoubleSpinBox,
    QTextEdit, QPushButton, QMessageBox, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ui.widgets import _ff


class AddGoalDialog(QDialog):

    def __init__(self, goal_manager, parent=None, goal_to_edit=None):
        super().__init__(parent)
        self.goal_manager = goal_manager
        self.goal_id      = None
        self.goal_to_edit = goal_to_edit
        mode = "Edit Goal" if self.goal_to_edit else "Add Goal"
        self.setWindowTitle(mode)
        self.setMinimumWidth(480)
        self.setModal(True)
        self.setStyleSheet(_t.STYLESHEET + f"QDialog {{ background-color: {_t.BG_SURFACE}; }}")
        self._setup_ui(mode)
        self._load_categories()
        if self.goal_to_edit:
            self._populate()

    def _setup_ui(self, mode: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title = QLabel(f"🎯  {mode}")
        title.setFont(QFont(_ff(), 14, QFont.Bold))
        title.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        layout.addWidget(title)

        sub = QLabel("Set a name, category, target hours, and description.")
        sub.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
        layout.addWidget(sub)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine); layout.addWidget(sep)

        form = QFormLayout(); form.setSpacing(12); form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)

        def lbl(t): 
            l = QLabel(t)
            l.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; font-weight: 700; background: transparent; border: none;")
            return l

        self.name_edit = QLineEdit(); self.name_edit.setPlaceholderText("e.g. Learn Python")
        self.name_edit.returnPressed.connect(self._save)
        form.addRow(lbl("Name"), self.name_edit)

        self.category_combo = QComboBox()
        form.addRow(lbl("Category"), self.category_combo)

        self.target_spin = QDoubleSpinBox()
        self.target_spin.setRange(0.1, 100_000); self.target_spin.setValue(100)
        self.target_spin.setDecimals(1); self.target_spin.setSuffix("  hours")
        form.addRow(lbl("Target Hours"), self.target_spin)

        self.daily_target_spin = QDoubleSpinBox()
        self.daily_target_spin.setRange(0.1, 24.0); self.daily_target_spin.setValue(1.0)
        self.daily_target_spin.setDecimals(1); self.daily_target_spin.setSuffix("  hours/day")
        form.addRow(lbl("Daily Target"), self.daily_target_spin)

        self.desc_edit = QTextEdit(); self.desc_edit.setPlaceholderText("Optional – describe your goal…")
        self.desc_edit.setFixedHeight(80)
        form.addRow(lbl("Description"), self.desc_edit)

        layout.addLayout(form)

        btn_row = QHBoxLayout(); btn_row.addStretch()
        btn_cancel = QPushButton("Cancel"); btn_cancel.setFixedHeight(34)
        btn_cancel.setCursor(Qt.PointingHandCursor); btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)
        btn_save = QPushButton("Save Changes" if self.goal_to_edit else "Create Goal"); btn_save.setObjectName("btn_primary")
        btn_save.setFixedHeight(34); btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setDefault(True); btn_save.setAutoDefault(True)
        btn_save.clicked.connect(self._save); btn_row.addWidget(btn_save)
        layout.addLayout(btn_row)

    def _load_categories(self):
        self.category_combo.clear()
        self.category_combo.addItem("— None —", None)
        for cat in self.goal_manager.get_all_categories():
            self.category_combo.addItem(cat.name, cat.id)

    def _populate(self):
        self.name_edit.setText(self.goal_to_edit.name)
        self.target_spin.setValue(self.goal_to_edit.target_hours)
        self.daily_target_spin.setValue(self.goal_to_edit.daily_target)
        if self.goal_to_edit.description:
            self.desc_edit.setPlainText(self.goal_to_edit.description)
        if self.goal_to_edit.category_id is not None:
            idx = self.category_combo.findData(self.goal_to_edit.category_id)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)

    def _save(self):
        try:
            name = self.name_edit.text().strip()
            target_hours = self.target_spin.value()
            daily_target = self.daily_target_spin.value()
            category_id = self.category_combo.currentData()
            description = self.desc_edit.toPlainText().strip() or None

            if self.goal_to_edit:
                self.goal_manager.update_goal(
                    goal_id=self.goal_to_edit.id,
                    name=name,
                    target_hours=target_hours,
                    daily_target=daily_target,
                    category_id=category_id,
                    description=description
                )
                self.goal_id = self.goal_to_edit.id
            else:
                self.goal_id = self.goal_manager.create_goal(
                    name=name,
                    target_hours=target_hours,
                    daily_target=daily_target,
                    category_id=category_id,
                    description=description
                )
            self.accept()
        except ValueError as e: QMessageBox.warning(self, "Validation Error", str(e))
        except Exception as e:  QMessageBox.critical(self, "Error", str(e))