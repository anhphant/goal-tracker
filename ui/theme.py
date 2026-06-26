"""
ui/theme.py
───────────────────────────────────────────────────────────────────────────────
Module-level color variables.  Starts with Dark Neobrutalism.
Call  ui.themes.apply_theme(theme_dict)  to switch themes at runtime –
that function mutates these module-level vars so that code using
   import ui.theme as _t  / _t.LAVENDER
always sees the current values.
"""

from ui.themes import DARK_NEOBRUTALISM, build_stylesheet, ALL_THEMES

# ── Initialise with dark neobrutalism ────────────────────────────────────────
_t = DARK_NEOBRUTALISM

BTN_PRIMARY_BG = _t["BTN_PRIMARY_BG"]
BTN_PRIMARY_FG = _t["BTN_PRIMARY_FG"]

BG_BASE      = _t["BG_BASE"]
BG_SURFACE   = _t["BG_SURFACE"]
BG_ELEVATED  = _t["BG_ELEVATED"]
BORDER       = _t["BORDER"]
SHADOW       = _t["SHADOW"]

ACCENT   = _t["ACCENT"]
SUCCESS  = _t["SUCCESS"]
WARNING  = _t["WARNING"]
DANGER   = _t["DANGER"]
INFO     = _t["INFO"]

LAVENDER = _t["LAVENDER"]
SAGE     = _t["SAGE"]
AMBER    = _t["AMBER"]
SKY      = _t["SKY"]
ROSE     = _t["ROSE"]
PEACH    = _t["PEACH"]
MINT     = _t["MINT"]
CORAL    = _t["CORAL"]

TEXT_PRIMARY = _t["TEXT_PRIMARY"]
TEXT_MUTED   = _t["TEXT_MUTED"]
TEXT_DIMMED  = _t["TEXT_DIMMED"]

GOAL_COLORS = _t["GOAL_COLORS"]

STYLESHEET       = build_stylesheet(_t)
CURRENT_THEME_ID = _t["id"]
CURRENT_THEME    = _t


# ── Helpers ──────────────────────────────────────────────────────────────────
def get_goal_color(goal_id: int) -> str:
    """Return the current-theme color for a goal, keyed by goal_id."""
    return GOAL_COLORS[goal_id % len(GOAL_COLORS)]
