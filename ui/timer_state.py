"""
ui/timer_state.py
─────────────────
Global real-time timer.  Only ONE timer may run across the whole app.

Public API
──────────
    from ui.timer_state import get_timer, run_stop_flow

    timer = get_timer()
    timer.start_fresh(goal_id, goal_name)
    timer.pause()
    timer.resume()
    timer.reset()
    timer.elapsed_seconds   # int property
    timer.snapshot()        # → dict with goal_id / start_time / end_time / elapsed

    run_stop_flow(goal_manager, parent_widget)
        Pauses the timer, opens TimerConfirmDialog, and handles the result.
        Returns "save" | "discard" | "resume".
"""
from __future__ import annotations
from datetime import datetime

from PySide6.QtCore import QObject, QTimer, Signal


class TimerState(QObject):
    """
    Singleton that holds the one running/paused timer.

    Signals
    ───────
    tick(int)       – emitted every second while RUNNING; value = elapsed_seconds
    state_changed() – emitted on every state transition
    """

    IDLE    = "idle"
    RUNNING = "running"
    PAUSED  = "paused"

    tick          = Signal(int)
    state_changed = Signal()

    def __init__(self):
        super().__init__()
        self.state:      str             = self.IDLE
        self.goal_id:    int | None      = None
        self.goal_name:  str | None      = None
        self.start_time: datetime | None = None   # absolute start of whole session

        self._base_elapsed:  int             = 0
        self._segment_start: datetime | None = None

        self._qtimer = QTimer(self)
        self._qtimer.setInterval(1000)
        self._qtimer.timeout.connect(self._on_tick)

    # ── private ───────────────────────────────────────────────────────────────
    def _on_tick(self):
        self.tick.emit(self.elapsed_seconds)

    # ── properties ────────────────────────────────────────────────────────────
    @property
    def elapsed_seconds(self) -> int:
        base = self._base_elapsed
        if self._segment_start is not None:
            base += int((datetime.now() - self._segment_start).total_seconds())
        return base

    # ── public API ────────────────────────────────────────────────────────────
    def start_fresh(self, goal_id: int, goal_name: str):
        """Begin a brand-new timer for the given goal."""
        self.goal_id         = goal_id
        self.goal_name       = goal_name
        self.start_time      = datetime.now()
        self._base_elapsed   = 0
        self._segment_start  = datetime.now()
        self.state           = self.RUNNING
        self._qtimer.start()
        self.state_changed.emit()

    def resume(self):
        """Continue a paused timer (same goal / same start_time)."""
        if self.state == self.PAUSED:
            self._segment_start = datetime.now()
            self.state          = self.RUNNING
            self._qtimer.start()
            self.state_changed.emit()

    def pause(self):
        """Freeze elapsed time without discarding the session."""
        if self.state == self.RUNNING:
            self._base_elapsed  = self.elapsed_seconds
            self._segment_start = None
            self._qtimer.stop()
            self.state = self.PAUSED
            self.state_changed.emit()

    def snapshot(self) -> dict:
        """Return current session data for the confirmation dialog."""
        return {
            "goal_id":    self.goal_id,
            "goal_name":  self.goal_name,
            "start_time": self.start_time,
            "end_time":   datetime.now(),
            "elapsed":    self.elapsed_seconds,
        }

    def reset(self):
        """Clear all state after save or discard."""
        self._qtimer.stop()
        self.state          = self.IDLE
        self.goal_id        = None
        self.goal_name      = None
        self.start_time     = None
        self._base_elapsed  = 0
        self._segment_start = None
        self.state_changed.emit()


# ── Singleton ─────────────────────────────────────────────────────────────────
_INSTANCE: TimerState | None = None


def get_timer() -> TimerState:
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = TimerState()
    return _INSTANCE


# ── Stop-flow helper ──────────────────────────────────────────────────────────
def run_stop_flow(goal_manager, parent=None, then_start: tuple | None = None) -> str:
    """
    Full stop workflow:
      1. Pause the timer (capture elapsed).
      2. Open TimerConfirmDialog.
      3. Handle result:
         - "save"    → log_session, reset timer, optionally start next goal.
         - "discard" → reset timer, optionally start next goal.
         - "resume"  → resume timer, do NOT start next goal.

    Parameters
    ----------
    goal_manager  : GoalManager instance for log_session()
    parent        : QWidget parent for the dialog
    then_start    : (goal_id, goal_name) to auto-start after save/discard,
                    or None to leave timer idle.

    Returns the result_action string: "save" | "discard" | "resume".
    """
    timer = get_timer()
    if timer.state == TimerState.IDLE:
        return "discard"

    # Freeze elapsed time
    timer.pause()
    snap = timer.snapshot()

    # Colour for the badge in the dialog
    from ui.theme import get_goal_color
    goal_color = get_goal_color(timer.goal_id)

    # Show dialog (import here to avoid module-level circular import)
    from ui.dialogs.timer_confirm import TimerConfirmDialog
    dlg = TimerConfirmDialog(snap, goal_color, parent=parent)
    dlg.exec()
    action = dlg.result_action

    if action == "resume":
        timer.resume()
        return "resume"

    if action == "save":
        data = dlg.get_save_data()
        try:
            goal_manager.log_session(
                goal_id    = data["goal_id"],
                duration   = data["duration"],
                started_at = data["started_at"],
                note       = data["note"],
            )
        except Exception as exc:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(parent, "Error Saving Session", str(exc))

    # save or discard → clear timer
    timer.reset()

    if then_start:
        g_id, g_name = then_start
        timer.start_fresh(g_id, g_name)

    return action
