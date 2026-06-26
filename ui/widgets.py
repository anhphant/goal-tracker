"""
Reusable widget components.
ALL colour references go through `import ui.theme as _t` so that
theme switching (which mutates ui.theme module vars) is reflected
in every new widget created after the switch.
"""
from __future__ import annotations
import ui.theme as _t

from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QFrame, QSizePolicy, QProgressBar,
    QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor, QCursor


def _ff() -> str:
    """Current theme's display font family."""
    return _t.CURRENT_THEME.get("font_display", "Nunito")


def _body_ff() -> str:
    """Current theme's primary body font family."""
    family = _t.CURRENT_THEME.get("font_family", "Nunito")
    first = family.split(",")[0].strip().strip("'\"")
    return first


# ─── Shadow helper ───────────────────────────────────────────────────────────
def _neo_shadow(widget: QWidget, offset: int = 4):
    eff = QGraphicsDropShadowEffect()
    eff.setBlurRadius(3)
    eff.setOffset(offset, offset)
    eff.setColor(QColor(_t.SHADOW))
    widget.setGraphicsEffect(eff)


# ─── Stat Card ────────────────────────────────────────────────────────────────
class StatCard(QWidget):
    def __init__(self, title: str, value: str, accent: str = None, parent=None):
        super().__init__(parent)
        if accent is None:
            accent = _t.ACCENT
        self._value_lbl = None

        self.setObjectName("StatCard")
        self.setStyleSheet(f"""
            #StatCard {{
                background-color: {_t.BG_SURFACE};
                border: 2px solid {_t.BORDER};
                border-left: 5px solid {accent};
                border-radius: {_t.CURRENT_THEME.get('border_radius', 8)}px;
            }}
        """)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(92)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        val_lbl = QLabel(value)
        val_lbl.setFont(QFont(_ff(), 24, QFont.Black))
        val_lbl.setStyleSheet(f"color: {accent}; background: transparent; border: none;")
        self._value_lbl = val_lbl
        layout.addWidget(val_lbl)

        title_lbl = QLabel(title.upper())
        title_lbl.setFont(QFont(_ff(), 9, QFont.ExtraBold))
        title_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; letter-spacing: 1.5px; background: transparent; border: none;")
        layout.addWidget(title_lbl)

        _neo_shadow(self)

    def set_value(self, v: str):
        if self._value_lbl:
            self._value_lbl.setText(v)


# ─── Session Row ──────────────────────────────────────────────────────────────
class SessionRow(QFrame):
    edit_clicked = Signal(object)
    delete_clicked = Signal(int)

    def __init__(self, session, goal_color: str, show_actions: bool = True, parent=None):
        super().__init__(parent)
        self.session = session
        self.session_id = session.id
        br = _t.CURRENT_THEME.get("border_radius", 8)

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {_t.BG_ELEVATED};
                border: 1px solid {_t.BORDER};
                border-left: 3px solid {goal_color};
                border-radius: {max(br - 4, 0)}px;
            }}
        """)

        row = QHBoxLayout(self)
        row.setContentsMargins(10, 6, 8, 6)
        row.setSpacing(10)

        dot = QLabel("●")
        dot.setStyleSheet(f"color: {goal_color}; font-size: 10px; background: transparent; border: none;")
        row.addWidget(dot)

        try:
            from datetime import datetime
            dt = datetime.fromisoformat(session.started_at)
            date_str = dt.strftime("%d/%m/%Y  %H:%M")
        except Exception:
            date_str = str(session.started_at)[:16]

        date_lbl = QLabel(date_str)
        date_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
        date_lbl.setFixedWidth(132)
        row.addWidget(date_lbl)

        dur_lbl = QLabel(f"{session.duration:.1f} h")
        dur_lbl.setFont(QFont(_ff(), 11, QFont.Bold))
        dur_lbl.setStyleSheet(f"color: {goal_color}; background: transparent; border: none;")
        dur_lbl.setFixedWidth(55)
        row.addWidget(dur_lbl)

        if session.note:
            note_lbl = QLabel(session.note)
            note_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; font-style: italic; background: transparent; border: none;")
            note_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            row.addWidget(note_lbl, 1)
        else:
            row.addStretch(1)

        if show_actions:
            btn_edit = QPushButton("✎")
            btn_edit.setObjectName("btn_icon")
            btn_edit.setFixedSize(24, 24)
            btn_edit.setCursor(QCursor(Qt.PointingHandCursor))
            btn_edit.setToolTip("Edit session")
            btn_edit.clicked.connect(lambda: self.edit_clicked.emit(self.session))
            row.addWidget(btn_edit)

            btn_del = QPushButton("✕")
            btn_del.setObjectName("btn_icon")
            btn_del.setFixedSize(24, 24)
            btn_del.setCursor(QCursor(Qt.PointingHandCursor))
            btn_del.setToolTip("Delete session")
            btn_del.clicked.connect(lambda: self.delete_clicked.emit(self.session_id))
            row.addWidget(btn_del)


# ─── Dashboard Session Row ────────────────────────────────────────────────────
class DashboardSessionRow(QFrame):
    edit_clicked = Signal(object)

    def __init__(self, session, goal_name: str, goal_color: str, parent=None):
        super().__init__(parent)
        self.session = session
        br = _t.CURRENT_THEME.get("border_radius", 8)

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {_t.BG_SURFACE};
                border: 1px solid {_t.BORDER};
                border-left: 5px solid {goal_color};
                border-radius: {max(br - 2, 0)}px;
            }}
        """)

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 8, 14, 8)
        row.setSpacing(12)

        badge = QLabel(goal_name)
        badge.setFont(QFont(_ff(), 11, QFont.ExtraBold))
        badge.setStyleSheet(f"color: {goal_color}; background: transparent; border: none;")
        badge.setFixedWidth(160)
        row.addWidget(badge)

        try:
            from datetime import datetime
            dt = datetime.fromisoformat(session.started_at)
            date_str = dt.strftime("%d/%m/%Y  %H:%M")
        except Exception:
            date_str = str(session.started_at)[:16]

        date_lbl = QLabel(date_str)
        date_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
        date_lbl.setFixedWidth(132)
        row.addWidget(date_lbl)

        dur_lbl = QLabel(f"{session.duration:.1f} h")
        dur_lbl.setFont(QFont(_ff(), 12, QFont.Bold))
        dur_lbl.setStyleSheet(f"color: {goal_color}; background: transparent; border: none;")
        row.addWidget(dur_lbl)

        if session.note:
            note_lbl = QLabel(f"· {session.note}")
            note_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; font-style: italic; background: transparent; border: none;")
            note_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            row.addWidget(note_lbl, 1)
        else:
            row.addStretch(1)

        btn_edit = QPushButton("✎")
        btn_edit.setFixedSize(24, 24)
        btn_edit.setCursor(QCursor(Qt.PointingHandCursor))
        btn_edit.setStyleSheet(f"color: {_t.TEXT_MUTED}; background: transparent; border: none; font-size: 14px;")
        btn_edit.clicked.connect(lambda: self.edit_clicked.emit(self.session))
        row.addWidget(btn_edit)


# ─── Goal Card ────────────────────────────────────────────────────────────────
class GoalCard(QFrame):
    log_clicked            = Signal(int)
    edit_clicked           = Signal(object)
    goal_edit_clicked      = Signal(int)
    delete_clicked         = Signal(int)
    session_delete_clicked = Signal(int)
    detail_clicked         = Signal(int)   # open GoalDetailDialog
    # Emitted (with a singleShot delay) after a timer session is saved or
    # discarded – the parent page should connect this to its refresh() method.
    session_saved          = Signal()

    def __init__(self, goal, progress: float, total_hours: float,
                 sessions: list, category_name: str = "",
                 goal_color: str = None, goal_manager=None, streak: int = 0, parent=None):
        super().__init__(parent)
        if goal_color is None:
            goal_color = _t.ACCENT
        self.goal          = goal
        self.goal_id       = goal.id
        self.goal_color    = goal_color
        self._sessions     = sessions
        self._goal_manager = goal_manager
        self._streak       = streak
        br = _t.CURRENT_THEME.get("border_radius", 8)

        self.setObjectName("GoalCard")
        self.setToolTip("Right-click for options (Timer, Log, Deadlines...)")
        self.setStyleSheet(f"""
            #GoalCard {{
                background-color: {_t.BG_SURFACE};
                border: 2px solid {_t.BORDER};
                border-left: 5px solid {goal_color};
                border-radius: {br}px;
            }}
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(10)

        # ── Header ─────────────────────────────────────────────────────────
        header = QHBoxLayout()
        self._name_lbl = QLabel(goal.name)
        self._name_lbl.setFont(QFont(_ff(), 16, QFont.Black))
        self._name_lbl.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        self._name_lbl.setWordWrap(True)
        header.addWidget(self._name_lbl, 1)

        # ── Streak badge ────────────────────────────────────────────────────
        if streak > 0:
            flame = "🔥" if streak >= 3 else "✨"
            streak_lbl = QLabel(f"  {flame} {streak}d  ")
            streak_lbl.setFont(QFont(_ff(), 10, QFont.ExtraBold))
            streak_bg = goal_color
            streak_lbl.setStyleSheet(f"""
                color: {_t.BG_BASE};
                background-color: {streak_bg};
                border-radius: {max(br - 2, 6)}px;
                padding: 1px 4px;
                border: none;
            """)
            streak_lbl.setToolTip(f"{streak} day streak — keep it up!" if streak >= 3 else f"{streak} day streak")
            header.addWidget(streak_lbl)

        pct_lbl = QLabel(f"{progress:.0f}%")
        pct_lbl.setFont(QFont(_ff(), 16, QFont.Bold))
        pct_lbl.setStyleSheet(f"color: {goal_color}; background: transparent; border: none;")
        pct_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header.addWidget(pct_lbl)
        root.addLayout(header)

        # ── Category badge ──────────────────────────────────────────────────
        if category_name:
            badge = QLabel(f"  {category_name}  ")
            badge.setFont(QFont(_ff(), 10, QFont.Bold))
            badge.setStyleSheet(f"""
                color: {goal_color};
                background-color: {_t.BG_ELEVATED};
                border: 1px solid {goal_color};
                border-radius: {max(br - 4, 0)}px;
                padding: 1px 0;
            """)
            badge.setFixedHeight(22)
            badge.setMaximumWidth(180)
            badge.setAlignment(Qt.AlignCenter)
            root.addWidget(badge)

        # ── Progress bar ────────────────────────────────────────────────────
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(int(min(progress, 100)))
        bar.setFixedHeight(10)
        bar.setTextVisible(False)
        bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {_t.BG_ELEVATED}; border: none;
                border-radius: {max(br - 4, 0)}px;
            }}
            QProgressBar::chunk {{
                background-color: {goal_color};
                border-radius: {max(br - 4, 0)}px;
            }}
        """)
        root.addWidget(bar)

        # ── Stats ───────────────────────────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(16)
        for text in [f"✅  {total_hours:.1f} h done",
                     f"🎯  {goal.target_hours:.0f} h target",
                     f"📋  {len(sessions)} session(s)"]:
            lbl = QLabel(text)
            lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
            stats.addWidget(lbl)
            
        # Elapsed label (visible only when this goal's timer is active)
        self._elapsed_lbl = QLabel("00:00:00")
        self._elapsed_lbl.setFont(QFont(_ff(), 11, QFont.Bold))
        self._elapsed_lbl.setStyleSheet(
            f"color: {goal_color}; background: transparent; border: none; letter-spacing: 1px;"
        )
        self._elapsed_lbl.setVisible(False)

        # Status pill (RUNNING / PAUSED) – only shown when this goal is active
        self._status_pill = QLabel()
        self._status_pill.setFont(QFont(_ff(), 8, QFont.Bold))
        self._status_pill.setFixedHeight(18)
        self._status_pill.setStyleSheet(
            f"color: {_t.BG_BASE}; background: {goal_color};"
            f" border-radius: 9px; padding: 0 6px; border: none;"
        )
        self._status_pill.setVisible(False)
        
        stats.addWidget(self._status_pill)
        stats.addWidget(self._elapsed_lbl)

        stats.addStretch()
        root.addLayout(stats)

        # ── Description ─────────────────────────────────────────────────────
        if goal.description:
            desc = QLabel(goal.description)
            desc.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
            desc.setWordWrap(True)
            root.addWidget(desc)

        # ── Sessions toggle ─────────────────────────────────────────────────
        n_s = len(sessions)
        self._sessions_open = False
        if n_s > 0:
            self._toggle_btn = QPushButton(f"▸  Sessions  ({n_s})")
            self._toggle_btn.setObjectName("btn_toggle")
            self._toggle_btn.setCursor(QCursor(Qt.PointingHandCursor))
            self._toggle_btn.clicked.connect(self._toggle_sessions)
            root.addWidget(self._toggle_btn)

            self._sessions_panel = QWidget()
            self._sessions_panel.setStyleSheet("background: transparent; border: none;")
            sp_layout = QVBoxLayout(self._sessions_panel)
            sp_layout.setContentsMargins(0, 4, 0, 0)
            sp_layout.setSpacing(5)

            for s in sessions:
                row = SessionRow(s, goal_color, show_actions=True)
                row.edit_clicked.connect(self.edit_clicked.emit)
                row.delete_clicked.connect(self.session_delete_clicked.emit)
                sp_layout.addWidget(row)

            self._sessions_panel.setVisible(False)
            root.addWidget(self._sessions_panel)

        _neo_shadow(self, offset=4)

        # ── Right-click Context Menu ────────────────────────────────────────
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._context_menu)

        # ── Connect to global timer ──────────────────────────────────────────
        from ui.timer_state import get_timer
        _tmr = get_timer()
        _tmr.state_changed.connect(self._update_timer_ui)
        _tmr.tick.connect(self._on_tick)
        self._update_timer_ui()   # set initial state

    # ── Session toggle ────────────────────────────────────────────────────────
    def _toggle_sessions(self):
        self._sessions_open = not self._sessions_open
        self._sessions_panel.setVisible(self._sessions_open)
        icon = "▾" if self._sessions_open else "▸"
        self._toggle_btn.setText(f"{icon}  Sessions  ({len(self._sessions)})")

    # ── Context Menu ──────────────────────────────────────────────────────────
    def _context_menu(self, pos):
        from PySide6.QtWidgets import QMenu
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

        # Timer actions
        from ui.timer_state import get_timer, TimerState
        tmr = get_timer()
        is_mine = tmr.goal_id == self.goal_id
        is_running = tmr.state == TimerState.RUNNING
        is_paused = tmr.state == TimerState.PAUSED
        is_idle = tmr.state == TimerState.IDLE

        if is_idle or not is_mine:
            act_start = menu.addAction("▶  Start Timer")
            act_start.triggered.connect(self._on_start)
        else:
            if is_paused:
                act_start = menu.addAction("▶  Resume Timer")
                act_start.triggered.connect(self._on_start)
            if is_running:
                act_pause = menu.addAction("⏸  Pause Timer")
                act_pause.triggered.connect(self._on_pause)
            
            act_stop = menu.addAction("■  Stop Timer")
            act_stop.triggered.connect(self._on_stop)
            
            act_focus = menu.addAction("⛶  Focus Mode")
            act_focus.triggered.connect(self._on_focus)

        menu.addSeparator()

        # Goal actions
        act_log = menu.addAction("＋  Log Session")
        act_log.triggered.connect(lambda: self.log_clicked.emit(self.goal_id))

        act_deadlines = menu.addAction("📋  Deadlines")
        act_deadlines.triggered.connect(lambda: self.detail_clicked.emit(self.goal_id))

        act_edit = menu.addAction("✎  Edit Goal")
        act_edit.triggered.connect(lambda: self.goal_edit_clicked.emit(self.goal_id))

        menu.addSeparator()

        act_del = menu.addAction("🗑  Delete Goal")
        act_del.triggered.connect(lambda: self.delete_clicked.emit(self.goal_id))

        menu.exec(self.mapToGlobal(pos))

    # ── Timer UI state ────────────────────────────────────────────────────────
    def _update_timer_ui(self):
        from ui.timer_state import get_timer, TimerState
        tmr    = get_timer()
        is_mine    = tmr.goal_id == self.goal_id
        is_running = tmr.state == TimerState.RUNNING
        is_paused  = tmr.state == TimerState.PAUSED
        is_idle    = tmr.state == TimerState.IDLE

        if is_idle:
            self._elapsed_lbl.setVisible(False)
            self._status_pill.setVisible(False)

        elif is_running and is_mine:
            self._elapsed_lbl.setVisible(True)
            self._status_pill.setText("  RUNNING  ")
            self._status_pill.setVisible(True)

        elif is_paused and is_mine:
            self._elapsed_lbl.setVisible(True)
            self._status_pill.setText("  PAUSED  ")
            self._status_pill.setVisible(True)
            # Show paused time immediately
            h, r = divmod(tmr.elapsed_seconds, 3600)
            m, s = divmod(r, 60)
            self._elapsed_lbl.setText(f"{h:02d}:{m:02d}:{s:02d}")

        else:
            # Another goal's timer is running/paused
            self._elapsed_lbl.setVisible(False)
            self._status_pill.setVisible(False)

    def _on_tick(self, secs: int):
        from ui.timer_state import get_timer, TimerState
        tmr = get_timer()
        if tmr.goal_id == self.goal_id and tmr.state == TimerState.RUNNING:
            h, r = divmod(secs, 3600)
            m, s = divmod(r, 60)
            self._elapsed_lbl.setText(f"{h:02d}:{m:02d}:{s:02d}")

    # ── Timer button handlers ─────────────────────────────────────────────────
    def _on_start(self):
        from ui.timer_state import get_timer, TimerState
        tmr = get_timer()

        if tmr.state == TimerState.IDLE:
            tmr.start_fresh(self.goal_id, self.goal.name)

        elif tmr.state in (TimerState.RUNNING, TimerState.PAUSED) and tmr.goal_id == self.goal_id:
            tmr.resume()

        else:
            # Conflict: another goal's timer is running
            self._handle_conflict()

    def _on_pause(self):
        from ui.timer_state import get_timer
        get_timer().pause()

    def _on_stop(self):
        from ui.timer_state import run_stop_flow
        if self._goal_manager is None:
            return
        action = run_stop_flow(
            self._goal_manager,
            parent=self,
        )
        if action in ("save", "discard"):
            # Defer refresh so this widget isn't deleted mid-call-stack
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self.session_saved.emit)

    def _on_focus(self):
        from ui.dialogs.focus_mode import FocusModeDialog
        if self._goal_manager is None:
            return
        dlg = FocusModeDialog(self._goal_manager, parent=self)
        dlg.exec()
        if dlg.result_action in ("save", "discard"):
            # Defer refresh so this widget isn't deleted mid-call-stack
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self.session_saved.emit)

    def _handle_conflict(self):
        """Another goal's timer is active. Ask user if they want to switch."""
        from PySide6.QtWidgets import QMessageBox
        from ui.timer_state import get_timer, run_stop_flow
        tmr = get_timer()

        reply = QMessageBox.question(
            self,
            "Timer Already Running",
            f"A timer is already running for:\n\n"
            f"  \"{tmr.goal_name}\"\n\n"
            f"Stop it and start a new timer for:\n\n"
            f"  \"{self.goal.name}\"?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        if self._goal_manager is None:
            return

        action = run_stop_flow(
            self._goal_manager,
            parent=self,
            then_start=(self.goal_id, self.goal.name),
        )
        if action in ("save", "discard"):
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self.session_saved.emit)


# ─── Section Header ───────────────────────────────────────────────────────────
class SectionHeader(QWidget):
    action_clicked = Signal()

    def __init__(self, title: str, action_label: str = "", parent=None):
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)

        lbl = QLabel(title)
        lbl.setFont(QFont(_ff(), 18, QFont.Black))
        lbl.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        row.addWidget(lbl)
        row.addStretch()

        if action_label:
            btn = QPushButton(action_label)
            btn.setObjectName("btn_primary")
            btn.setFixedHeight(32)
            btn.setCursor(QCursor(Qt.PointingHandCursor))
            btn.clicked.connect(self.action_clicked.emit)
            row.addWidget(btn)


# ─── Empty State ──────────────────────────────────────────────────────────────
class EmptyState(QWidget):
    def __init__(self, icon: str, message: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(8)
        layout.setContentsMargins(0, 40, 0, 40)

        ico = QLabel(icon)
        ico.setStyleSheet("font-size: 38px; background: transparent; border: none;")
        ico.setAlignment(Qt.AlignCenter)
        layout.addWidget(ico)

        msg = QLabel(message)
        msg.setStyleSheet(f"color: {_t.TEXT_DIMMED}; font-size: 13px; background: transparent; border: none;")
        msg.setAlignment(Qt.AlignCenter)
        msg.setWordWrap(True)
        layout.addWidget(msg)
