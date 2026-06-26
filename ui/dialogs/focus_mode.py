"""
ui/dialogs/focus_mode.py
────────────────────────
distraction-free focus mode with a giant zoomable timer.
"""
from __future__ import annotations
import ui.theme as _t

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSlider, QFrame, QMessageBox, QWidget,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QKeyEvent
from ui.widgets import _ff


class FocusModeDialog(QDialog):
    def __init__(self, goal_manager, parent=None):
        super().__init__(parent)
        self.goal_manager = goal_manager
        self.result_action = "resume"
        self._is_fullscreen = False

        self.setWindowTitle("Focus Mode")
        self.setMinimumSize(640, 480)
        self.setModal(True)

        # Style sheet matching the current theme
        self.setStyleSheet(
            _t.STYLESHEET + f"QDialog {{ background-color: {_t.BG_BASE}; }}"
        )

        # Active zoom percentage
        self._zoom_percent = 100

        self._build()

        # Connect to global timer
        from ui.timer_state import get_timer
        self._timer = get_timer()
        self._timer.tick.connect(self._on_tick)
        self._timer.state_changed.connect(self._on_state_changed)

        # Set initial values
        self._update_ui()

    def _build(self):
        br = _t.CURRENT_THEME.get("border_radius", 8)
        self.layout_root = QVBoxLayout(self)
        self.layout_root.setContentsMargins(40, 30, 40, 30)
        self.layout_root.setSpacing(20)

        # ── Top Bar ──────────────────────────────────────────────────────────
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        self.lbl_goal = QLabel("Active Goal")
        self.lbl_goal.setFont(QFont(_ff(), 14, QFont.Bold))
        self.lbl_goal.setStyleSheet(
            f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        top_bar.addWidget(self.lbl_goal, 1)

        # Fullscreen Toggle Button
        self.btn_fs = QPushButton("⛶  Fullscreen")
        self.btn_fs.setFixedHeight(34)
        self.btn_fs.setCursor(Qt.PointingHandCursor)
        self.btn_fs.clicked.connect(self._toggle_fullscreen)
        top_bar.addWidget(self.btn_fs)

        # Close/Exit Focus Mode
        btn_close = QPushButton("✕  Exit Focus")
        btn_close.setObjectName("btn_secondary")
        btn_close.setFixedHeight(34)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.accept)
        top_bar.addWidget(btn_close)

        self.layout_root.addLayout(top_bar)

        # Separator line
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"border: none; background: {_t.BORDER}; max-height: 1px;")
        self.layout_root.addWidget(sep)

        # ── Middle Area (Giant Timer) ────────────────────────────────────────
        self.layout_middle = QVBoxLayout()
        self.layout_middle.setAlignment(Qt.AlignCenter)

        self.lbl_clock = QLabel("00:00:00")
        self.lbl_clock.setAlignment(Qt.AlignCenter)
        self.lbl_clock.setStyleSheet(
            "background: transparent; border: none; font-weight: bold; letter-spacing: 2px;"
        )
        self.layout_middle.addWidget(self.lbl_clock)

        self.layout_root.addLayout(self.layout_middle, 1)

        # Separator line 2
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet(f"border: none; background: {_t.BORDER}; max-height: 1px;")
        self.layout_root.addWidget(sep2)

        # ── Bottom Control Panel ─────────────────────────────────────────────
        bottom_panel = QVBoxLayout()
        bottom_panel.setSpacing(14)

        # Play/Pause and Stop controllers
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(12)
        ctrl_row.addStretch()

        self.btn_play_pause = QPushButton("⏸  Pause")
        self.btn_play_pause.setObjectName("btn_primary")
        self.btn_play_pause.setMinimumWidth(140)
        self.btn_play_pause.setFixedHeight(40)
        self.btn_play_pause.setCursor(Qt.PointingHandCursor)
        self.btn_play_pause.clicked.connect(self._on_play_pause_clicked)
        ctrl_row.addWidget(self.btn_play_pause)

        self.btn_stop = QPushButton("■  Stop")
        self.btn_stop.setObjectName("btn_danger")
        self.btn_stop.setMinimumWidth(100)
        self.btn_stop.setFixedHeight(40)
        self.btn_stop.setCursor(Qt.PointingHandCursor)
        self.btn_stop.clicked.connect(self._on_stop_clicked)
        ctrl_row.addWidget(self.btn_stop)

        ctrl_row.addStretch()
        bottom_panel.addLayout(ctrl_row)

        # Zoom Slider Row
        zoom_row = QHBoxLayout()
        zoom_row.setSpacing(10)
        zoom_row.addStretch()

        lbl_small = QLabel("A⁻")
        lbl_small.setFont(QFont(_ff(), 10, QFont.Bold))
        lbl_small.setStyleSheet(f"color: {_t.TEXT_MUTED}; background: transparent; border: none;")
        zoom_row.addWidget(lbl_small)

        self.slider_zoom = QSlider(Qt.Horizontal)
        self.slider_zoom.setRange(50, 200)
        self.slider_zoom.setValue(self._zoom_percent)
        self.slider_zoom.setFixedWidth(200)
        self.slider_zoom.setCursor(Qt.PointingHandCursor)
        self.slider_zoom.valueChanged.connect(self._on_zoom_changed)
        zoom_row.addWidget(self.slider_zoom)

        lbl_large = QLabel("A⁺")
        lbl_large.setFont(QFont(_ff(), 14, QFont.Bold))
        lbl_large.setStyleSheet(f"color: {_t.TEXT_MUTED}; background: transparent; border: none;")
        zoom_row.addWidget(lbl_large)

        zoom_row.addStretch()
        bottom_panel.addLayout(zoom_row)

        self.layout_root.addLayout(bottom_panel)

    def _apply_clock_font(self):
        # Calculate dynamic size based on current dialog size
        base_w = self.width() / 8.0
        # Subtract height overhead for top bar, bottom bar, margins and spacing
        base_h = max(20, (self.height() - 160) / 2.5)
        base_size = min(base_w, base_h)
        # Multiply by the zoom factor percentage
        final_size = max(12, int(base_size * (self._zoom_percent / 100.0)))
        
        goal_color = getattr(self, "_goal_color", _t.ACCENT)
        self.lbl_clock.setStyleSheet(
            f"color: {goal_color};"
            f" font-family: '{_ff()}';"
            f" font-size: {final_size}px;"
            f" font-weight: bold;"
            f" background: transparent;"
            f" border: none;"
            f" letter-spacing: 2px;"
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._apply_clock_font()

    def _toggle_fullscreen(self):
        self._is_fullscreen = not self._is_fullscreen
        if self._is_fullscreen:
            self.showFullScreen()
            self.btn_fs.setText("🗗  Exit Fullscreen")
        else:
            self.showNormal()
            self.btn_fs.setText("⛶  Fullscreen")

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            if self._is_fullscreen:
                self._toggle_fullscreen()
            else:
                super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)

    def _on_zoom_changed(self, value: int):
        self._zoom_percent = value
        self._apply_clock_font()

    def _on_play_pause_clicked(self):
        from ui.timer_state import TimerState
        if self._timer.state == TimerState.RUNNING:
            self._timer.pause()
        elif self._timer.state == TimerState.PAUSED:
            self._timer.resume()

    def _on_stop_clicked(self):
        from ui.timer_state import run_stop_flow
        # Since run_stop_flow will open the confirmation dialog with 'self' as parent,
        # it handles the pause/save/resume flow nicely
        action = run_stop_flow(self.goal_manager, parent=self)
        self.result_action = action
        # If saved or discarded, timer is IDLE now, so state_changed signal will handle close

    def _on_tick(self, secs: int):
        from ui.timer_state import TimerState
        if self._timer.state == TimerState.RUNNING:
            h, r = divmod(secs, 3600)
            m, s = divmod(r, 60)
            self.lbl_clock.setText(f"{h:02d}:{m:02d}:{s:02d}")

    def _on_state_changed(self):
        self._update_ui()

    def _update_ui(self):
        from ui.timer_state import TimerState
        state = self._timer.state

        if state == TimerState.IDLE:
            # Timer has been saved or discarded, close the focus mode
            self.accept()
            return

        # Update goal name label
        self.lbl_goal.setText(f"🎯  Focusing on:  {self._timer.goal_name}")

        # Update goal color for clock text if available
        from ui.theme import get_goal_color
        self._goal_color = get_goal_color(self._timer.goal_id) if self._timer.goal_id is not None else _t.ACCENT
        self._apply_clock_font()

        # Update tick immediately
        h, r = divmod(self._timer.elapsed_seconds, 3600)
        m, s = divmod(r, 60)
        self.lbl_clock.setText(f"{h:02d}:{m:02d}:{s:02d}")

        if state == TimerState.RUNNING:
            self.btn_play_pause.setText("⏸  Pause")
            self.btn_play_pause.setEnabled(True)
        elif state == TimerState.PAUSED:
            self.btn_play_pause.setText("▶  Resume")
            self.btn_play_pause.setEnabled(True)
