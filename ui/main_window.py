"""
Main application window — Dark Pastel Neobrutalism + 7-theme switcher.

Sidebar: Dashboard | My Goals | Categories | Statistics | [theme picker]
"""
from __future__ import annotations
from datetime import datetime, timedelta, date
import ui.theme as _t

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QScrollArea,
    QStackedWidget, QSizePolicy, QMessageBox,
    QGraphicsDropShadowEffect, QComboBox, QApplication
)
from PySide6.QtCore import Qt, Signal, QSettings
from PySide6.QtGui import QFont, QColor, QCursor

from services.goal_manager       import GoalManager
from services.statistics_service import StatisticsService
from services.deadline_service   import DeadlineService

from ui.themes   import ALL_THEMES, apply_theme
from ui.widgets  import (
    StatCard, GoalCard, SectionHeader, EmptyState, DashboardSessionRow, _ff
)
from ui.charts   import (
    ChartCard, BarChartWidget, LineAreaChartWidget,
    CalendarHeatmapWidget, GoalProgressWidget, GoalProgressInDayWidget
)
from ui.dialogs.add_goal     import AddGoalDialog
from ui.dialogs.add_category import AddCategoryDialog
from ui.dialogs.log_session  import LogSessionDialog


# ══════════════════════════════════════════════════════════════════════════════
# Sidebar
# ══════════════════════════════════════════════════════════════════════════════

class NavButton(QPushButton):
    def __init__(self, icon: str, label: str, parent=None):
        super().__init__(f"  {icon}  {label}", parent)
        self.setObjectName("NavButton")
        self.setCheckable(True)
        self.setFixedHeight(42)
        self.setCursor(QCursor(Qt.PointingHandCursor))


class Sidebar(QWidget):
    theme_changed        = Signal(dict)   # emitted with new theme dict
    timer_stop_requested = Signal()       # user clicked Stop in the sidebar timer panel
    timer_focus_requested = Signal()      # user clicked Focus in the sidebar timer panel

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(218)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 20, 10, 18)
        layout.setSpacing(4)

        # ── Logo ────────────────────────────────────────────────────────────
        logo_row = QHBoxLayout()
        logo_row.setSpacing(8)
        logo_icon = QLabel("🎯")
        logo_icon.setStyleSheet("font-size: 22px; background: transparent; border: none;")
        logo_row.addWidget(logo_icon)
        logo_txt = QLabel("Goal Tracker")
        logo_txt.setObjectName("SidebarLogoText")
        logo_txt.setFont(QFont("", 13, QFont.Bold))
        logo_txt.setStyleSheet("background: transparent; border: none;")
        logo_row.addWidget(logo_txt)
        logo_row.addStretch()
        logo_w = QWidget()
        logo_w.setStyleSheet("background: transparent; border: none;")
        logo_w.setLayout(logo_row)
        logo_w.setFixedHeight(38)
        layout.addWidget(logo_w)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        sep.setObjectName("SidebarSeparator")
        sep.setStyleSheet("max-height: 1px; border: none;")
        layout.addSpacing(8); layout.addWidget(sep); layout.addSpacing(8)

        # ── Nav buttons ─────────────────────────────────────────────────────
        self.btn_dashboard  = NavButton("🏠", "Dashboard")
        self.btn_goals      = NavButton("📋", "My Goals")
        self.btn_categories = NavButton("🗂️",  "Categories")
        self.btn_statistics = NavButton("📊", "Statistics")
        self.btn_dashboard.setChecked(True)

        for btn in [self.btn_dashboard, self.btn_goals,
                    self.btn_categories, self.btn_statistics]:
            layout.addWidget(btn)

        layout.addStretch()

        # ── Theme picker ─────────────────────────────────────────────────────
        sep2 = QFrame(); sep2.setFrameShape(QFrame.HLine)
        sep2.setObjectName("SidebarSeparator")
        sep2.setStyleSheet("max-height: 1px; border: none;")
        layout.addWidget(sep2)
        layout.addSpacing(6)

        theme_lbl = QLabel("  THEME")
        theme_lbl.setObjectName("SidebarThemeLabel")
        theme_lbl.setFont(QFont("", 8, QFont.Bold))
        theme_lbl.setStyleSheet("background: transparent; border: none;")
        layout.addWidget(theme_lbl)

        self.theme_combo = QComboBox()
        self.theme_combo.setObjectName("theme_combo")
        self.theme_combo.setCursor(QCursor(Qt.PointingHandCursor))

        for theme in ALL_THEMES:
            is_dark_icon = "🌑" if theme["is_dark"] else "☀️"
            self.theme_combo.addItem(
                f"{theme['emoji']} {theme['name']}", theme
            )

        # Select current
        current_id = _t.CURRENT_THEME_ID
        for i, theme in enumerate(ALL_THEMES):
            if theme["id"] == current_id:
                self.theme_combo.setCurrentIndex(i)
                break

        self.theme_combo.currentIndexChanged.connect(self._on_theme_change)
        layout.addWidget(self.theme_combo)

        layout.addSpacing(4)
        ver = QLabel("v1.0  ·  Goal Tracker")
        ver.setObjectName("SidebarVersionLabel")
        ver.setStyleSheet("background: transparent; border: none;")
        ver.setAlignment(Qt.AlignCenter)
        layout.addWidget(ver)

        # ── Timer Panel (hidden when idle) ──────────────────────────────────
        self._timer_panel = self._build_timer_panel()
        layout.insertWidget(layout.count() - 2, self._timer_panel)   # above theme picker

        # Connect to global timer signals
        from ui.timer_state import get_timer
        _tmr = get_timer()
        _tmr.state_changed.connect(self._update_timer_panel)
        _tmr.tick.connect(self._on_timer_tick)
        self._update_timer_panel()   # set initial visibility

    def _on_theme_change(self, idx: int):
        theme = self.theme_combo.itemData(idx)
        if theme:
            self.theme_changed.emit(theme)

    def _build_timer_panel(self) -> QFrame:
        """A compact timer status card shown in the sidebar when a timer is active."""
        panel = QFrame()
        panel.setObjectName("SidebarTimerPanel")
        br = _t.CURRENT_THEME.get("border_radius", 8)
        panel.setStyleSheet(f"""
            #SidebarTimerPanel {{
                background-color: {_t.BG_ELEVATED};
                border: 2px solid {_t.ACCENT};
                border-radius: {max(br - 2, 4)}px;
            }}
        """)
        inner = QVBoxLayout(panel)
        inner.setContentsMargins(12, 10, 12, 10)
        inner.setSpacing(4)

        # Status row
        top_row = QHBoxLayout(); top_row.setSpacing(6)
        self._tp_status = QLabel("🔴  RUNNING")
        self._tp_status.setFont(QFont(_ff(), 8, QFont.Bold))
        self._tp_status.setStyleSheet(
            f"color: {_t.ACCENT}; background: transparent; border: none; letter-spacing: 0.5px;"
        )
        top_row.addWidget(self._tp_status)
        top_row.addStretch()
        inner.addLayout(top_row)

        # Goal name
        self._tp_goal = QLabel("")
        self._tp_goal.setFont(QFont(_ff(), 9, QFont.Bold))
        self._tp_goal.setStyleSheet(
            f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        self._tp_goal.setWordWrap(True)
        inner.addWidget(self._tp_goal)

        # Elapsed
        self._tp_elapsed = QLabel("00:00:00")
        self._tp_elapsed.setFont(QFont(_ff(), 18, QFont.Bold))
        self._tp_elapsed.setStyleSheet(
            f"color: {_t.ACCENT}; background: transparent; border: none; letter-spacing: 2px;"
        )
        inner.addWidget(self._tp_elapsed)

        # Buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        # Focus button
        btn_focus = QPushButton("⛶  Focus")
        btn_focus.setObjectName("btn_primary")
        btn_focus.setFixedHeight(30)
        btn_focus.setCursor(QCursor(Qt.PointingHandCursor))
        btn_focus.clicked.connect(self.timer_focus_requested.emit)
        btn_row.addWidget(btn_focus)

        # Stop button
        btn_stop = QPushButton("■  Stop")
        btn_stop.setObjectName("btn_danger")
        btn_stop.setFixedHeight(30)
        btn_stop.setCursor(QCursor(Qt.PointingHandCursor))
        btn_stop.clicked.connect(self.timer_stop_requested.emit)
        btn_row.addWidget(btn_stop)

        inner.addLayout(btn_row)

        panel.setVisible(False)
        return panel

    def _update_timer_panel(self):
        from ui.timer_state import get_timer, TimerState
        tmr = get_timer()
        if tmr.state == TimerState.IDLE:
            self._timer_panel.setVisible(False)
        else:
            self._timer_panel.setVisible(True)
            self._tp_goal.setText(tmr.goal_name or "")
            if tmr.state == TimerState.RUNNING:
                self._tp_status.setText("🔴  RUNNING")
            else:
                self._tp_status.setText("⏸  PAUSED")
            h, r = divmod(tmr.elapsed_seconds, 3600)
            m, s = divmod(r, 60)
            self._tp_elapsed.setText(f"{h:02d}:{m:02d}:{s:02d}")

    def _on_timer_tick(self, secs: int):
        from ui.timer_state import get_timer, TimerState
        tmr = get_timer()
        if tmr.state == TimerState.RUNNING:
            h, r = divmod(secs, 3600)
            m, s = divmod(r, 60)
            self._tp_elapsed.setText(f"{h:02d}:{m:02d}:{s:02d}")

    def set_active(self, btn: QPushButton):
        for b in [self.btn_dashboard, self.btn_goals,
                  self.btn_categories, self.btn_statistics]:
            b.setChecked(b is btn)


# ══════════════════════════════════════════════════════════════════════════════
# Dashboard Page – recent sessions (read-only)
# ══════════════════════════════════════════════════════════════════════════════

class DashboardPage(QScrollArea):
    def __init__(self, gm: GoalManager, ss: StatisticsService,
                 ds: DeadlineService, parent=None):
        super().__init__(parent)
        self.gm = gm; self.ss = ss; self.ds = ds
        self._is_built = False
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setStyleSheet("background: transparent;")

    def _build(self):
        self._is_built = True
        c = QWidget(); c.setStyleSheet("background: transparent;")
        L = QVBoxLayout(c); L.setContentsMargins(32, 28, 32, 28); L.setSpacing(20)

        title = QLabel("Dashboard")
        title.setFont(QFont(_ff(), 26, QFont.Black))
        title.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        L.addWidget(title)

        sub = QLabel("Overview of your goals and recent session activity.")
        sub.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 12px; background: transparent; border: none;")
        L.addWidget(sub)

        goals        = self.gm.get_all_goals()
        all_sessions = self.gm.get_all_sessions()
        total_h      = sum(s.duration for s in all_sessions)

        # Use bulk stats to avoid N individual DB calls
        bulk = self.ss.get_stats_for_all_goals()
        total_target = sum(g.target_hours for g in goals)
        total_spent  = sum(bulk.get(g.id, {}).get("total", 0.0) for g in goals)
        overall_pct  = min((total_spent / total_target) * 100, 100.0) if total_target > 0 else 0.0
        active       = sum(
            1 for g in goals
            if g.target_hours > 0 and
               (bulk.get(g.id, {}).get("total", 0.0) / g.target_hours) * 100 < 100
        )

        kr = QHBoxLayout(); kr.setSpacing(14)
        kr.addWidget(StatCard("Total Goals",     str(len(goals)),       _t.LAVENDER))
        kr.addWidget(StatCard("Active Goals",    str(active),           _t.SKY))
        kr.addWidget(StatCard("Overall Progress",f"{overall_pct:.0f}%", _t.SAGE))
        kr.addWidget(StatCard("Hours Logged",    f"{total_h:.1f} h",    _t.AMBER))
        L.addLayout(kr)

        # ── Upcoming Deadlines widget ─────────────────────────────────────────
        from ui.deadline_widgets import UpcomingDeadlinesWidget
        self._deadlines_widget = UpcomingDeadlinesWidget(
            deadline_service = self.ds,
            goal_manager     = self.gm,
            parent           = c,
        )
        L.addWidget(self._deadlines_widget)

        L.addWidget(SectionHeader("Recent Sessions"))

        goal_map = {g.id: g for g in goals}
        recent   = sorted(all_sessions, key=lambda s: s.started_at, reverse=True)[:15]

        if not recent:
            L.addWidget(EmptyState("📭", "No sessions logged yet.\nHead to My Goals to get started."))
        else:
            from ui.theme import get_goal_color
            for s in recent:
                g = goal_map.get(s.goal_id)
                if g is None: continue
                color_key = g.category_id if g.category_id is not None else g.id
                row = DashboardSessionRow(s, g.name, get_goal_color(color_key))
                row.edit_clicked.connect(self._edit_session)
                L.addWidget(row)

        L.addStretch()
        self.setWidget(c)

    def refresh(self):
        if w := self.widget(): w.deleteLater()
        self._build()

    def _edit_session(self, session):
        from ui.dialogs.log_session import LogSessionDialog
        if LogSessionDialog(self.gm, parent=self, session_to_edit=session).exec():
            self.refresh()


# ══════════════════════════════════════════════════════════════════════════════
# Goals Page – goal cards with collapsible sessions
# ══════════════════════════════════════════════════════════════════════════════

class GoalsPage(QScrollArea):
    def __init__(self, gm: GoalManager, ss: StatisticsService,
                 ds: DeadlineService, parent=None):
        super().__init__(parent)
        self.gm = gm; self.ss = ss; self.ds = ds
        self._is_built = False
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setStyleSheet("background: transparent;")

    def _build(self):
        self._is_built = True
        c = QWidget(); c.setStyleSheet("background: transparent;")
        L = QVBoxLayout(c); L.setContentsMargins(32, 28, 32, 28); L.setSpacing(16)

        header = SectionHeader("My Goals", "\uff0b  Add Goal")
        header.action_clicked.connect(self._add_goal)
        L.addWidget(header)

        sub = QLabel("Manage your goals and log work sessions.")
        sub.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 12px; background: transparent; border: none;")
        L.addWidget(sub)

        goals      = self.gm.get_all_goals()
        categories = {cat.id: cat.name for cat in self.gm.get_all_categories()}

        goals.sort(key=lambda g: (g.category_id if g.category_id is not None else float('inf'), g.name))

        if not goals:
            L.addWidget(EmptyState("\U0001f3af", "No goals yet.\nClick '\uff0b Add Goal' to create one."))
        else:
            from ui.theme import get_goal_color

            # Fetch ALL sessions and stats in bulk (2 queries total, not N×6)
            bulk_sessions = self.gm.session_repo.get_all_grouped_by_goal()
            bulk_stats    = self.ss.get_stats_for_all_goals()

            # ── 2-column card grid ──────────────────────────────────────────
            grid_widget = QWidget()
            grid_widget.setStyleSheet("background: transparent;")
            grid = QGridLayout(grid_widget)
            grid.setSpacing(16)
            grid.setContentsMargins(0, 0, 0, 0)

            COLS = 2
            for idx, g in enumerate(goals):
                sessions  = bulk_sessions.get(g.id, [])
                color_key = g.category_id if g.category_id is not None else g.id
                stats     = bulk_stats.get(g.id, {})
                total_h   = stats.get("total", 0.0)
                progress  = min((total_h / g.target_hours) * 100, 100.0) if g.target_hours > 0 else 0.0
                streak    = stats.get("streak", 0)
                card = GoalCard(
                    g,
                    progress,
                    total_h,
                    sessions,
                    categories.get(g.category_id, ""),
                    get_goal_color(color_key),
                    goal_manager=self.gm,
                    streak=streak,
                )
                card.log_clicked.connect(self._log_session)
                card.edit_clicked.connect(self._edit_session)
                card.goal_edit_clicked.connect(self._edit_goal)
                card.delete_clicked.connect(self._delete_goal)
                card.session_delete_clicked.connect(self._delete_session)
                card.session_saved.connect(self.refresh)
                card.detail_clicked.connect(self._open_goal_detail)
                # Make each card expand equally in width
                card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
                grid.addWidget(card, idx // COLS, idx % COLS)

            # Ensure both columns stretch equally
            for col in range(COLS):
                grid.setColumnStretch(col, 1)

            L.addWidget(grid_widget)

        L.addStretch()
        self.setWidget(c)

    def refresh(self):
        if w := self.widget(): w.deleteLater()
        self._build()

    def _add_goal(self):
        if AddGoalDialog(self.gm, parent=self).exec(): self.refresh()

    def _edit_goal(self, goal_id: int):
        goal = self.gm.get_goal(goal_id)
        if goal:
            if AddGoalDialog(self.gm, parent=self, goal_to_edit=goal).exec():
                self.refresh()

    def _log_session(self, goal_id: int):
        if LogSessionDialog(self.gm, parent=self, preselect_goal_id=goal_id).exec():
            self.refresh()

    def _edit_session(self, session):
        if LogSessionDialog(self.gm, parent=self, session_to_edit=session).exec():
            self.refresh()

    def _delete_goal(self, goal_id: int):
        if QMessageBox.question(self, "Confirm", "Delete this goal and all its sessions?",
                                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            try: self.gm.delete_goal(goal_id); self.refresh()
            except Exception as e: QMessageBox.critical(self, "Error", str(e))

    def _delete_session(self, session_id: int):
        if QMessageBox.question(self, "Confirm", "Delete this session?",
                                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            try: self.gm.delete_session(session_id); self.refresh()
            except Exception as e: QMessageBox.critical(self, "Error", str(e))

    def _open_goal_detail(self, goal_id: int):
        from ui.dialogs.goal_detail_dialog import GoalDetailDialog
        try:
            goal = self.gm.get_goal(goal_id)
        except Exception:
            return
        GoalDetailDialog(
            goal             = goal,
            goal_manager     = self.gm,
            deadline_service = self.ds,
            parent           = self,
        ).exec()


# ══════════════════════════════════════════════════════════════════════════════
# Categories Page
# ══════════════════════════════════════════════════════════════════════════════

class CategoriesPage(QScrollArea):
    def __init__(self, gm: GoalManager, ss: StatisticsService, parent=None):
        super().__init__(parent)
        self.gm = gm; self.ss = ss
        self._is_built = False
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setStyleSheet("background: transparent;")

    def _build(self):
        self._is_built = True
        c = QWidget(); c.setStyleSheet("background: transparent;")
        L = QVBoxLayout(c); L.setContentsMargins(32, 28, 32, 28); L.setSpacing(16)

        header = SectionHeader("Categories", "＋  Add Category")
        header.action_clicked.connect(self._add_category)
        L.addWidget(header)

        sub = QLabel("Group your goals by theme or area of life.")
        sub.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 12px; background: transparent; border: none;")
        L.addWidget(sub)

        cats = self.gm.get_all_categories()
        if not cats:
            L.addWidget(EmptyState("🗂️", "No categories yet.\nClick '＋ Add Category' to create one."))
        else:
            from ui.theme import get_goal_color
            for cat in cats:
                L.addWidget(self._make_card(cat, get_goal_color(cat.id)))

        L.addStretch()
        self.setWidget(c)

    def _make_card(self, cat, color: str) -> QFrame:
        br = _t.CURRENT_THEME.get("border_radius", 8)
        card = QFrame()
        card.setObjectName("CatCard")
        card.setStyleSheet(f"""
            #CatCard {{
                background-color: {_t.BG_SURFACE};
                border: 2px solid {_t.BORDER};
                border-left: 5px solid {color};
                border-radius: {br}px;
            }}
        """)
        row = QHBoxLayout(card); row.setContentsMargins(18, 14, 18, 14); row.setSpacing(14)

        ico = QLabel("🗂️")
        ico.setStyleSheet("font-size: 20px; background: transparent; border: none;")
        row.addWidget(ico)

        info = QVBoxLayout(); info.setSpacing(4)
        nm = QLabel(cat.name); nm.setFont(QFont(_ff(), 13, QFont.Bold))
        nm.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        info.addWidget(nm)

        try:
            summary  = self.ss.get_category_summary(cat.id)
            n_goals  = len(summary["goals"])
            progress = summary["progress"]
            total    = summary["total_hours"]
            target   = summary["target_hours"]
            meta     = f"{n_goals} goal(s)  ·  {total:.1f} h / {target:.0f} h  ·  {progress:.0f}%"
        except Exception:
            meta = "No goals yet"

        ml = QLabel(meta)
        ml.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 11px; background: transparent; border: none;")
        info.addWidget(ml)
        row.addLayout(info); row.addStretch()

        btn_edit = QPushButton("Edit")
        btn_edit.setObjectName("btn_secondary")
        btn_edit.setFixedHeight(30)
        btn_edit.setCursor(QCursor(Qt.PointingHandCursor))
        btn_edit.clicked.connect(lambda _=False, cat=cat: self._edit_cat(cat))
        row.addWidget(btn_edit)

        btn_del = QPushButton("Delete")
        btn_del.setObjectName("btn_danger")
        btn_del.setFixedHeight(30)
        btn_del.setCursor(QCursor(Qt.PointingHandCursor))
        btn_del.clicked.connect(lambda _=False, cat=cat: self._delete_cat(cat))
        row.addWidget(btn_del)
        return card

    def refresh(self):
        if w := self.widget(): w.deleteLater()
        self._build()

    def _add_category(self):
        if AddCategoryDialog(self.gm, parent=self).exec(): self.refresh()

    def _edit_cat(self, cat):
        if AddCategoryDialog(self.gm, parent=self, category_to_edit=cat).exec():
            self.refresh()

    def _delete_cat(self, cat):
        if QMessageBox.question(self, "Confirm",
                                f"Delete category '{cat.name}'?",
                                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            try: self.gm.delete_category(cat.id); self.refresh()
            except Exception as e: QMessageBox.critical(self, "Error", str(e))


# ══════════════════════════════════════════════════════════════════════════════
# Statistics Page
# ══════════════════════════════════════════════════════════════════════════════

class StatisticsPage(QScrollArea):
    def __init__(self, gm: GoalManager, ss: StatisticsService, parent=None):
        super().__init__(parent)
        self.gm = gm; self.ss = ss
        self._is_built = False
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setStyleSheet("background: transparent;")

    def _load(self):
        from ui.theme import get_goal_color
        goals        = self.gm.get_all_goals()
        all_sessions = self.gm.get_all_sessions()  # 1 query

        # Bulk stats: 1 query for all goals instead of N×5 individual queries
        bulk_stats = self.ss.get_stats_for_all_goals()

        # Get today's sessions for the log
        today = date.today()
        today_sessions = [s for s in all_sessions if datetime.fromisoformat(s.started_at).date() == today]
        today_sessions.sort(key=lambda x: x.started_at, reverse=True)

        goals_dict  = {g.id: g.name for g in goals}
        colors_dict = {
            g.id: get_goal_color(g.category_id if g.category_id is not None else g.id)
            for g in goals
        }

        log_data = []
        for s in today_sessions:
            log_data.append({
                "goal_name": goals_dict.get(s.goal_id, "Unknown Goal"),
                "color":     colors_dict.get(s.goal_id, _t.ACCENT),
                "started_at": s.started_at,
                "duration":   s.duration,
            })

        # Build daily totals in a single pass over all_sessions
        daily: dict[str, float] = {}
        heatmap: dict[str, float] = {}
        for s in all_sessions:
            try:
                d = datetime.fromisoformat(s.started_at).date().isoformat()
                daily[d]   = daily.get(d, 0.0) + s.duration
                heatmap[d] = heatmap.get(d, 0.0) + s.duration
            except Exception:
                pass

        dates     = [(today - timedelta(days=i)).isoformat() for i in range(29, -1, -1)]
        line_data = [(d, daily.get(d, 0.0)) for d in dates]

        # Use pre-computed bulk stats — zero extra DB calls
        total_target = sum(g.target_hours for g in goals)
        total_spent  = sum(bulk_stats.get(g.id, {}).get("total", 0.0) for g in goals)
        overall_pct  = min((total_spent / total_target) * 100, 100.0) if total_target > 0 else 0.0

        progress_rows = [
            {
                "name":        g.name,
                "total_hours": bulk_stats.get(g.id, {}).get("total", 0.0),
                "target_hours": g.target_hours,
                "progress":    min(
                    (bulk_stats.get(g.id, {}).get("total", 0.0) / g.target_hours) * 100, 100.0
                ) if g.target_hours > 0 else 0.0,
                "color": colors_dict[g.id],
            }
            for g in goals
        ]

        goal_daily_progress = [
            {
                "name":         g.name,
                "today_hours":  bulk_stats.get(g.id, {}).get("today", 0.0),
                "daily_target": g.daily_target,
                "progress":     min((bulk_stats.get(g.id, {}).get("today", 0.0) / g.daily_target) * 100, 100.0) if g.daily_target > 0 else 0.0,
                "color":        colors_dict[g.id],
            }
            for g in goals
        ]

        total_sessions = len(all_sessions)
        total_hours    = sum(s.duration for s in all_sessions)
        avg_dur        = total_hours / max(total_sessions, 1)

        return dict(goals=goals, log_data=log_data, line_data=line_data,
                    heatmap=heatmap, progress_rows=progress_rows,
                    goal_daily_progress=goal_daily_progress,
                    total_sessions=total_sessions,
                    total_hours=total_hours, avg_dur=avg_dur,
                    overall_pct=overall_pct)

    def _build(self):
        self._is_built = True
        d = self._load()
        c = QWidget(); c.setStyleSheet("background: transparent;")
        L = QVBoxLayout(c); L.setContentsMargins(32, 28, 32, 28); L.setSpacing(20)

        title = QLabel("Statistics")
        title.setFont(QFont(_ff(), 26, QFont.Black))
        title.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        L.addWidget(title)

        sub = QLabel("Detailed analytics across all your goals and sessions.")
        sub.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-size: 12px; background: transparent; border: none;")
        L.addWidget(sub)

        kr = QHBoxLayout(); kr.setSpacing(14)
        kr.addWidget(StatCard("Total Goals",    str(len(d["goals"])),        _t.LAVENDER))
        kr.addWidget(StatCard("Total Sessions", str(d["total_sessions"]),    _t.SKY))
        kr.addWidget(StatCard("Total Hours",    f"{d['total_hours']:.1f} h", _t.AMBER))
        kr.addWidget(StatCard("Avg Session",    f"{d['avg_dur']:.1f} h",     _t.MINT))
        kr.addWidget(StatCard("Overall Progress",f"{d['overall_pct']:.0f}%", _t.SAGE))
        L.addLayout(kr)

        # Row 1: bar + line
        r1 = QHBoxLayout(); r1.setSpacing(18)
        from ui.charts import TodayLogWidget
        lw_log = TodayLogWidget(d["log_data"]); lw_log.setMinimumHeight(260)
        r1.addWidget(ChartCard("📝  Today's Log", lw_log), 1)
        lw = LineAreaChartWidget(d["line_data"]); lw.setMinimumHeight(260)
        r1.addWidget(ChartCard("📈  Daily Activity (Last 30 Days)", lw), 1)
        L.addLayout(r1)

        # Goal progress
        pg = GoalProgressWidget(d["progress_rows"])
        L.addWidget(ChartCard("🎯  Goal Progress", pg))

        # Goal progress in day
        tb = GoalProgressInDayWidget(d["goal_daily_progress"])
        L.addWidget(ChartCard("⏱️  Goal Progress in Day", tb))

        # Calendar
        hw = CalendarHeatmapWidget(d["heatmap"], weeks=20)
        L.addWidget(ChartCard("🗓️  Activity Calendar (Last 20 Weeks)", hw))

        L.addStretch()
        self.setWidget(c)

    def refresh(self):
        if w := self.widget(): w.deleteLater()
        self._build()


# ══════════════════════════════════════════════════════════════════════════════
# Main Window
# ══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.gm = GoalManager()
        self.ss = StatisticsService()
        self.ds = DeadlineService()
        self._setup_ui()

    def _setup_ui(self):
        self.setWindowTitle("Goal Tracker")
        self.resize(1300, 880)
        self.setMinimumSize(1000, 640)
        self.setStyleSheet(_t.STYLESHEET)

        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        self.setCentralWidget(root)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.theme_changed.connect(self._apply_theme)
        self.sidebar.timer_stop_requested.connect(self._on_sidebar_stop)
        self.sidebar.timer_focus_requested.connect(self._on_sidebar_focus)
        root_layout.addWidget(self.sidebar)

        # Stack
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background-color: {_t.BG_BASE};")
        root_layout.addWidget(self.stack, 1)

        # Pages — created but NOT built yet (lazy build on first visit)
        self.p_dash  = DashboardPage(self.gm, self.ss, self.ds)
        self.p_goals = GoalsPage(self.gm, self.ss, self.ds)
        self.p_cats  = CategoriesPage(self.gm, self.ss)
        self.p_stats = StatisticsPage(self.gm, self.ss)

        for p in [self.p_dash, self.p_goals, self.p_cats, self.p_stats]:
            self.stack.addWidget(p)

        # Navigation
        self._nav_pairs = [
            (self.sidebar.btn_dashboard,  0, self.p_dash),
            (self.sidebar.btn_goals,      1, self.p_goals),
            (self.sidebar.btn_categories, 2, self.p_cats),
            (self.sidebar.btn_statistics, 3, self.p_stats),
        ]
        for btn, idx, page in self._nav_pairs:
            btn.clicked.connect(
                lambda _=False, i=idx, b=btn, pg=page: self._nav(i, b, pg)
            )

        # ── Restore Settings ──
        settings = QSettings("PersonalPlanner", "GoalTracker")

        # 1. Restore Theme (set silently — no rebuild needed yet)
        saved_theme = settings.value("theme_id", "dark_neo")
        for i, theme in enumerate(ALL_THEMES):
            if theme["id"] == saved_theme:
                if self.sidebar.theme_combo.currentIndex() != i:
                    self.sidebar.theme_combo.setCurrentIndex(i)
                break

        # 2. Restore Active Tab — build only the initial page
        try:
            saved_tab = int(settings.value("active_tab_idx", 0))
        except (ValueError, TypeError):
            saved_tab = 0

        if 0 <= saved_tab < len(self._nav_pairs):
            self._nav_initial(saved_tab)
        else:
            self._nav_initial(0)

    def _nav_initial(self, index: int):
        """Build and show the initial page on startup (no double-build)."""
        btn, _, page = self._nav_pairs[index]
        self.sidebar.set_active(btn)
        page._build()                        # build once
        self.stack.setCurrentIndex(index)

    def _nav(self, index: int, active_btn, page):
        """Navigate to a page — build on first visit, refresh on subsequent visits."""
        self.sidebar.set_active(active_btn)
        if not page._is_built:
            page._build()                    # first visit: build
        else:
            page.refresh()                   # subsequent visits: refresh
        self.stack.setCurrentIndex(index)

        settings = QSettings("PersonalPlanner", "GoalTracker")
        settings.setValue("active_tab_idx", index)

    def _apply_theme(self, theme: dict):
        """Switch to a new theme: update module vars → stylesheet → rebuild UI."""
        settings = QSettings("PersonalPlanner", "GoalTracker")
        settings.setValue("theme_id", theme["id"])

        new_ss = apply_theme(theme)

        # Apply global stylesheet to the application
        QApplication.instance().setStyleSheet(new_ss)

        # Update main window's own stylesheet
        self.setStyleSheet(new_ss)
        self.stack.setStyleSheet(f"background-color: {_t.BG_BASE};")

        # Rebuild only pages that have already been built
        curr_idx = self.stack.currentIndex()
        for p in [self.p_dash, self.p_goals, self.p_cats, self.p_stats]:
            if p._is_built:
                p.refresh()

        self.stack.setCurrentIndex(curr_idx)

    def _on_sidebar_stop(self):
        """Sidebar ■ Stop button: pause timer, show confirm dialog, handle result."""
        from ui.timer_state import run_stop_flow
        action = run_stop_flow(self.gm, parent=self)
        if action in ("save", "discard"):
            self._refresh_all_pages()

    def _on_sidebar_focus(self):
        """Sidebar ⛶ Focus button: open FocusModeDialog."""
        from ui.dialogs.focus_mode import FocusModeDialog
        dlg = FocusModeDialog(self.gm, parent=self)
        dlg.exec()
        if dlg.result_action in ("save", "discard"):
            self._refresh_all_pages()

    def _refresh_all_pages(self):
        """Refresh every page that has been built."""
        curr_idx = self.stack.currentIndex()
        for p in [self.p_dash, self.p_goals, self.p_cats, self.p_stats]:
            if p._is_built:
                p.refresh()
        self.stack.setCurrentIndex(curr_idx)