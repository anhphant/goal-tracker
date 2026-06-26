"""
ui/themes.py  –  7 retro themes + stylesheet generator + apply_theme()
Changes v2: softer Trebuchet MS font, coral-red buttons, brighter TEXT_MUTED
"""
from __future__ import annotations


# ─────────────────────────────────────────────────────────────────────────────
# Stylesheet generator
# ─────────────────────────────────────────────────────────────────────────────

def build_stylesheet(t: dict) -> str:
    br      = t.get("border_radius", 8)
    ff      = t.get("font_family", "'Nunito', 'Segoe UI', sans-serif")
    bg      = t["BG_BASE"];    surf = t["BG_SURFACE"]; elev = t["BG_ELEVATED"]
    bord    = t["BORDER"];     acc  = t["ACCENT"];     dan  = t["DANGER"]
    tp      = t["TEXT_PRIMARY"]; tm_ = t["TEXT_MUTED"]; td_ = t.get("TEXT_DIMMED", tm_)
    btn_bg  = t.get("BTN_PRIMARY_BG", acc)
    btn_fg  = t.get("BTN_PRIMARY_FG", bg)
    brh     = max(br - 4, 0)

    return f"""
/* ── Global ─────────────────────────────────────────── */
QWidget {{
    background-color: {bg};
    color: {tp};
    font-family: {ff};
    font-size: 13px;
    font-weight: 400;
}}
QMainWindow, QDialog, QStackedWidget {{ background-color: {bg}; }}

/* ── Scrollbars ─────────────────────────────────────── */
QScrollBar:vertical {{
    background: {surf}; width: 7px; border-radius: 4px; border: none; margin: 0;
}}
QScrollBar::handle:vertical {{ background: {bord}; border-radius: 4px; min-height: 20px; }}
QScrollBar::handle:vertical:hover {{ background: {btn_bg}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background: {surf}; height: 7px; border-radius: 4px; border: none;
}}
QScrollBar::handle:horizontal {{ background: {bord}; border-radius: 4px; }}
QScrollBar::handle:horizontal:hover {{ background: {btn_bg}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ── Sidebar ─────────────────────────────────────────── */
QWidget#Sidebar {{ background-color: {surf}; border-right: 2px solid {bord}; }}

/* Sidebar custom widgets */
QLabel#SidebarLogoText {{
    color: {tp};
    font-weight: 700;
}}
QLabel#SidebarThemeLabel {{
    color: {td_};
    letter-spacing: 1px;
    font-size: 8px;
    font-weight: 700;
}}
QLabel#SidebarVersionLabel {{
    color: {td_};
    font-size: 10px;
}}
QFrame#SidebarSeparator {{
    background-color: {bord};
    max-height: 1px;
}}

/* btn_secondary inherits theme text color explicitly */
QPushButton#btn_secondary {{
    background-color: {elev}; color: {tm_};
    border: 2px solid {bord}; border-radius: {br}px;
    padding: 6px 14px; font-weight: 600;
}}
QPushButton#btn_secondary:hover {{ color: {tp}; border-color: {btn_bg}; }}

/* ── Nav buttons ─────────────────────────────────────── */
QPushButton#NavButton {{
    background: transparent; color: {tm_};
    border: none; border-left: 3px solid transparent;
    border-radius: 0px; text-align: left;
    padding: 0 14px; font-size: 13px; font-weight: 600; letter-spacing: 0.3px;
}}
QPushButton#NavButton:hover {{ background: {elev}; color: {tp}; }}
QPushButton#NavButton:checked {{ background: {elev}; color: {btn_bg}; border-left: 3px solid {btn_bg}; }}

/* ── Inputs ──────────────────────────────────────────── */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {elev}; border: 2px solid {bord};
    border-radius: {br}px; padding: 8px 12px; color: {tp}; font-weight: 400;
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{ border-color: {btn_bg}; }}
QSpinBox, QDoubleSpinBox {{
    background-color: {elev}; border: 2px solid {bord};
    border-radius: {br}px; padding: 8px 12px; color: {tp};
}}
QSpinBox:focus, QDoubleSpinBox:focus {{ border-color: {btn_bg}; }}
QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {{ background: transparent; border: none; width: 20px; }}

/* ── Combo ───────────────────────────────────────────── */
QComboBox {{
    background-color: {elev}; border: 2px solid {bord};
    border-radius: {br}px; padding: 8px 12px; color: {tp};
}}
QComboBox:focus {{ border-color: {btn_bg}; }}
QComboBox::drop-down {{ border: none; width: 28px; }}
QComboBox::down-arrow {{
    image: none;
    border-left: 5px solid transparent; border-right: 5px solid transparent;
    border-top: 6px solid {tm_}; margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background-color: {elev}; border: 2px solid {bord};
    selection-background-color: {btn_bg}; color: {tp}; padding: 4px; outline: none;
}}

/* ── DateTime ────────────────────────────────────────── */
QDateTimeEdit {{
    background-color: {elev}; border: 2px solid {bord};
    border-radius: {br}px; padding: 8px 12px; color: {tp};
}}
QDateTimeEdit:focus {{ border-color: {btn_bg}; }}
QDateTimeEdit::drop-down {{ border: none; width: 22px; }}
QCalendarWidget {{ background-color: {surf}; color: {tp}; }}
QCalendarWidget QAbstractItemView {{
    background-color: {elev}; selection-background-color: {btn_bg};
    color: {tp}; alternate-background-color: {surf};
}}
QCalendarWidget QToolButton {{ background-color: transparent; color: {tp}; border: none; font-weight: 700; }}

/* ── Buttons ─────────────────────────────────────────── */
QPushButton {{
    background-color: {elev}; color: {tm_};
    border: 2px solid {bord}; border-radius: {br}px;
    padding: 8px 18px; font-weight: 600; font-size: 12px; letter-spacing: 0.2px;
}}
QPushButton:hover {{ color: {tp}; border-color: {btn_bg}; }}
QPushButton:pressed {{ color: {btn_bg}; }}

QPushButton#btn_primary {{
    background-color: {btn_bg}; color: {btn_fg};
    border: 2px solid {btn_bg}; font-weight: 700; letter-spacing: 0.5px;
}}
QPushButton#btn_primary:hover {{
    background-color: transparent; color: {btn_bg};
}}

QPushButton#btn_danger {{
    background-color: transparent; color: {dan}; border: 2px solid {dan};
}}
QPushButton#btn_danger:hover {{ background-color: {dan}; color: {btn_fg}; }}

QPushButton#btn_icon {{
    background: transparent; border: none; color: {tm_};
    padding: 4px 8px; font-size: 14px; border-radius: {br}px; font-weight: 400;
}}
QPushButton#btn_icon:hover {{ background: {elev}; color: {dan}; }}

QPushButton#btn_toggle {{
    background: transparent; border: 1px solid {bord};
    border-radius: {brh}px; color: {tm_};
    padding: 4px 12px; font-size: 11px; font-weight: 600; text-align: left;
}}
QPushButton#btn_toggle:hover {{ border-color: {btn_bg}; color: {tp}; background: {elev}; }}

/* ── Progress ────────────────────────────────────────── */
QProgressBar {{
    background-color: {elev}; border: none; border-radius: {brh}px;
    height: 10px; color: transparent; text-align: center;
}}
QProgressBar::chunk {{ border-radius: {brh}px; background-color: {btn_bg}; }}

/* ── Separators ──────────────────────────────────────── */
QFrame[frameShape="4"], QFrame[frameShape="5"] {{
    color: {bord}; background: {bord}; border: none; max-height: 1px;
}}

/* ── Misc ────────────────────────────────────────────── */
QToolTip {{
    background-color: {elev}; color: {tp};
    border: 2px solid {bord}; border-radius: {brh}px; padding: 4px 10px;
}}
QMessageBox {{ background-color: {surf}; }}
QMessageBox QLabel {{ color: {tp}; }}
""" + t.get("extra_css", "")


# ─────────────────────────────────────────────────────────────────────────────
# 7 Theme definitions
# ─────────────────────────────────────────────────────────────────────────────

_SOFT_SANS = "'Nunito', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
_MONO      = "'Consolas', 'Courier New', 'Lucida Console', monospace"
_SERIF     = "'Georgia', 'Palatino Linotype', 'Book Antiqua', serif"

DARK_NEOBRUTALISM = {
    "id": "dark_neo", "name": "Dark Neobrutalism", "emoji": "🌑", "is_dark": True,
    "font_family": _SOFT_SANS, "font_display": "Nunito", "border_radius": 10,
    "BG_BASE":  "#0d0d1a", "BG_SURFACE":  "#161625", "BG_ELEVATED": "#1e1e35",
    "BORDER":   "#38386a", "SHADOW":      "#06060e",
    "ACCENT":   "#c084fc", "SUCCESS":     "#86efac", "WARNING":     "#fcd34d",
    "DANGER":   "#ff6b7a", "INFO":        "#67e8f9",
    "BTN_PRIMARY_BG": "#e05c65",  "BTN_PRIMARY_FG": "#ffffff",
    "LAVENDER": "#c084fc", "SAGE":   "#86efac", "AMBER":  "#fcd34d",
    "SKY":      "#67e8f9", "ROSE":   "#f9a8d4", "PEACH":  "#fb923c",
    "MINT":     "#6ee7b7", "CORAL":  "#ff6b7a",
    "TEXT_PRIMARY": "#eeeeff", "TEXT_MUTED":  "#9898ba", "TEXT_DIMMED": "#5a5a7a",
    "GOAL_COLORS": ["#c084fc","#67e8f9","#86efac","#fcd34d","#f9a8d4","#fb923c","#6ee7b7","#ff6b7a"],
    "extra_css": "",
}

CRT_TERMINAL = {
    "id": "crt_green", "name": "CRT Terminal", "emoji": "💻", "is_dark": True,
    "font_family": _MONO, "font_display": "Consolas", "border_radius": 2,
    "BG_BASE":  "#000d00", "BG_SURFACE":  "#001500", "BG_ELEVATED": "#001e00",
    "BORDER":   "#004400", "SHADOW":      "#000000",
    "ACCENT":   "#39ff14", "SUCCESS":     "#00ff80", "WARNING":     "#ffb000",
    "DANGER":   "#ff4444", "INFO":        "#00e5cc",
    "MINT":     "#00ff80", "CORAL":  "#ff4444",
    "BTN_PRIMARY_BG": "#39ff14", "BTN_PRIMARY_FG": "#005500",
    "LAVENDER": "#39ff14", "SAGE":   "#00ff80", "AMBER":  "#ffb000",
    "SKY":      "#00e5cc", "ROSE":   "#80ff40", "PEACH":  "#ffb000",
    "MINT":     "#00ff80", "CORAL":  "#ff4444",
    "TEXT_PRIMARY": "#39ff14", "TEXT_MUTED":  "#33cc10", "TEXT_DIMMED": "#1a7a08",
    "GOAL_COLORS": ["#39ff14","#00ff80","#ffb000","#00e5cc","#85ff40","#00ff60","#ff6600","#1affcc"],
    "extra_css": """
QWidget#Sidebar { border-right: 1px solid #004400; }
QPushButton { font-family: 'Consolas', monospace; }
""",
}

AMBER_MONITOR = {
    "id": "amber", "name": "Amber Monitor", "emoji": "🟡", "is_dark": True,
    "font_family": _MONO, "font_display": "Consolas", "border_radius": 3,
    "BG_BASE":  "#0d0700", "BG_SURFACE":  "#160c00", "BG_ELEVATED": "#1e1200",
    "BORDER":   "#4a2e00", "SHADOW":      "#000000",
    "ACCENT":   "#ffb000", "SUCCESS":     "#ffd700", "WARNING":     "#ff8c00",
    "DANGER":   "#ff4400", "INFO":        "#ffe44d",
    "MINT":     "#ffd700", "CORAL":  "#ff4400",
    "BTN_PRIMARY_BG": "#ffb000", "BTN_PRIMARY_FG": "#663300",
    "LAVENDER": "#ffb000", "SAGE":   "#ffd700", "AMBER":  "#ffb000",
    "SKY":      "#ffe44d", "ROSE":   "#ff8040", "PEACH":  "#ff8c00",
    "MINT":     "#ffd700", "CORAL":  "#ff4400",
    "TEXT_PRIMARY": "#ffb000", "TEXT_MUTED":  "#e08800", "TEXT_DIMMED": "#a06000",
    "GOAL_COLORS": ["#ffb000","#ffd700","#ff8c00","#ffe44d","#d4870a","#ffcc00","#ff9500","#e6a020"],
    "extra_css": "",
}

SYNTHWAVE = {
    "id": "synthwave", "name": "Synthwave", "emoji": "🌆", "is_dark": True,
    "font_family": _SOFT_SANS, "font_display": "Nunito", "border_radius": 12,
    "BG_BASE":  "#0d0017", "BG_SURFACE":  "#160028", "BG_ELEVATED": "#1e0038",
    "BORDER":   "#5c0080", "SHADOW":      "#040010",
    "ACCENT":   "#ff2d78", "SUCCESS":     "#00e5ff", "WARNING":     "#ffd700",
    "DANGER":   "#ff5555", "INFO":        "#7c3aff",
    "BTN_PRIMARY_BG": "#ff2d78", "BTN_PRIMARY_FG": "#ffffff",
    "LAVENDER": "#ff2d78", "SAGE":   "#00e5ff", "AMBER":  "#ffd700",
    "SKY":      "#7c3aff", "ROSE":   "#ff79c6", "PEACH":  "#ffb86c",
    "MINT":     "#50fa7b", "CORAL":  "#ff5555",
    "TEXT_PRIMARY": "#f8f8f2", "TEXT_MUTED":  "#c8a8f8", "TEXT_DIMMED": "#7065a8",
    "GOAL_COLORS": ["#ff2d78","#00e5ff","#bd93f9","#ffd700","#50fa7b","#ffb86c","#ff79c6","#8be9fd"],
    "extra_css": "",
}

PAPER_CRAFT = {
    "id": "paper", "name": "Paper Craft", "emoji": "📜", "is_dark": False,
    "font_family": _SERIF, "font_display": "Georgia", "border_radius": 6,
    "BG_BASE":  "#fdf6e3", "BG_SURFACE":  "#f5edd8", "BG_ELEVATED": "#ede4cc",
    "BORDER":   "#c9b99a", "SHADOW":      "#b8a88050",
    "ACCENT":   "#c0392b", "SUCCESS":     "#27ae60", "WARNING":     "#e67e22",
    "DANGER":   "#c0392b", "INFO":        "#2980b9",
    "MINT":     "#1abc9c", "CORAL":  "#e74c3c",
    "BTN_PRIMARY_BG": "#c0392b", "BTN_PRIMARY_FG": "#ff0000",
    "LAVENDER": "#8e44ad", "SAGE":   "#27ae60", "AMBER":  "#e67e22",
    "SKY":      "#2980b9", "ROSE":   "#c0392b", "PEACH":  "#e74c3c",
    "MINT":     "#1abc9c", "CORAL":  "#e74c3c",
    "TEXT_PRIMARY": "#2c1810", "TEXT_MUTED":  "#5a3825", "TEXT_DIMMED": "#7a5840",
    "GOAL_COLORS": ["#c0392b","#27ae60","#2980b9","#e67e22","#8e44ad","#16a085","#d35400","#2c3e50"],
    "extra_css": """
QPushButton#btn_primary { background-color: #fdf6e3; color: #ff0000; border: 2px solid #ff0000; }
QPushButton#btn_primary:hover { background-color: #f5edd8; color: #ff0000; }
""",
}

RETRO_MAC = {
    "id": "retro_mac", "name": "Retro Mac", "emoji": "🖥️", "is_dark": False,
    "font_family": "'Nunito', 'Arial', sans-serif", "font_display": "Nunito",
    "border_radius": 0,
    "BG_BASE":  "#c8c8c8", "BG_SURFACE":  "#d4d0c8", "BG_ELEVATED": "#ffffff",
    "BORDER":   "#000000", "SHADOW":      "#80808080",
    "ACCENT":   "#000080", "SUCCESS":     "#006400", "WARNING":     "#c07800",
    "DANGER":   "#c00000", "INFO":        "#000080",
    "BTN_PRIMARY_BG": "#000080", "BTN_PRIMARY_FG": "#ff0000",
    "LAVENDER": "#000080", "SAGE":   "#006400", "AMBER":  "#c07800",
    "SKY":      "#008080", "ROSE":   "#c00040", "PEACH":  "#c05800",
    "MINT":     "#008060", "CORAL":  "#c00000",
    "TEXT_PRIMARY": "#000000", "TEXT_MUTED":  "#333333", "TEXT_DIMMED": "#888888",
    "GOAL_COLORS": ["#000080","#800000","#006400","#808000","#800080","#008080","#c05800","#404040"],
    "extra_css": """
QPushButton {
    border-top: 2px solid #ffffff; border-left: 2px solid #ffffff;
    border-right: 2px solid #808080; border-bottom: 2px solid #808080;
    border-radius: 0px; background-color: #c8c8c8; color: #000000;
}
QPushButton:pressed {
    border-top: 2px solid #808080; border-left: 2px solid #808080;
    border-right: 2px solid #ffffff; border-bottom: 2px solid #ffffff;
}
QPushButton#btn_primary { background-color: #000080; color: #ff0000; border: 2px solid #000000; }
QPushButton#btn_primary:hover { background-color: #0000aa; color: #ff0000; }
QPushButton#btn_danger { color: #c00000; border: 2px solid #c00000; background: #d4d0c8; }
""",
}

LIGHT_NEOBRUTALISM = {
    "id": "light_neo", "name": "Light Neobrutalism", "emoji": "☀️", "is_dark": False,
    "font_family": _SOFT_SANS, "font_display": "Nunito", "border_radius": 10,
    "BG_BASE":  "#f0eeff", "BG_SURFACE":  "#e8e4ff", "BG_ELEVATED": "#ffffff",
    "BORDER":   "#9980d4", "SHADOW":      "#9980d440",
    "ACCENT":   "#5b21b6", "SUCCESS":     "#059669", "WARNING":     "#d97706",
    "DANGER":   "#dc2626", "INFO":        "#0284c7",
    "BTN_PRIMARY_BG": "#dc2626", "BTN_PRIMARY_FG": "#ff0000",
    "LAVENDER": "#5b21b6", "SAGE":   "#059669", "AMBER":  "#d97706",
    "SKY":      "#0284c7", "ROSE":   "#db2777", "PEACH":  "#ea580c",
    "MINT":     "#0d9488", "CORAL":  "#dc2626",
    "TEXT_PRIMARY": "#1e1b4b", "TEXT_MUTED":  "#5b5394", "TEXT_DIMMED": "#9990cc",
    "GOAL_COLORS": ["#5b21b6","#0284c7","#059669","#d97706","#dc2626","#ea580c","#0d9488","#db2777"],
    "extra_css": """
QPushButton#btn_primary { background-color: #ffffff; color: #ff0000; border: 2px solid #ff0000; }
QPushButton#btn_primary:hover { background-color: #f0eeff; color: #ff0000; }
""",
}


# ─────────────────────────────────────────────────────────────────────────────
# Registry
# ─────────────────────────────────────────────────────────────────────────────

FOREST_GREEN = {
    "id": "forest_green", "name": "Forest Green", "emoji": "🌲", "is_dark": False,
    "font_family": _SOFT_SANS, "font_display": "Nunito", "border_radius": 12,
    "BG_BASE":  "#f0fdf4", "BG_SURFACE":  "#dcfce7", "BG_ELEVATED": "#ffffff",
    "BORDER":   "#86efac", "SHADOW":      "#00000015",
    "ACCENT":   "#10b981", "SUCCESS":     "#059669", "WARNING":     "#d97706",
    "DANGER":   "#dc2626", "INFO":        "#0284c7",
    "LAVENDER": "#6366f1", "SAGE":   "#10b981", "AMBER":  "#f59e0b",
    "SKY":      "#0ea5e9", "ROSE":   "#e11d48", "PEACH":  "#ea580c",
    "MINT":     "#14b8a6", "CORAL":  "#dc2626",
    "TEXT_PRIMARY": "#14532d", "TEXT_MUTED":  "#166534", "TEXT_DIMMED": "#15803d",
    "GOAL_COLORS": ["#15803d","#059669","#047857","#0f766e","#4338ca","#be123c","#c2410c","#b45309"],
}

OCEAN_BLUE = {
    "id": "ocean_blue", "name": "Ocean Blue", "emoji": "🌊", "is_dark": False,
    "font_family": _SOFT_SANS, "font_display": "Nunito", "border_radius": 12,
    "BG_BASE":  "#f0f9ff", "BG_SURFACE":  "#e0f2fe", "BG_ELEVATED": "#ffffff",
    "BORDER":   "#7dd3fc", "SHADOW":      "#00000015",
    "ACCENT":   "#0284c7", "SUCCESS":     "#059669", "WARNING":     "#d97706",
    "DANGER":   "#dc2626", "INFO":        "#0284c7",
    "LAVENDER": "#4f46e5", "SAGE":   "#059669", "AMBER":  "#d97706",
    "SKY":      "#0284c7", "ROSE":   "#e11d48", "PEACH":  "#ea580c",
    "MINT":     "#0d9488", "CORAL":  "#dc2626",
    "TEXT_PRIMARY": "#0c4a6e", "TEXT_MUTED":  "#075985", "TEXT_DIMMED": "#0369a1",
    "GOAL_COLORS": ["#0369a1","#1d4ed8","#4338ca","#0f766e","#15803d","#b45309","#be123c","#c2410c"],
}

ALL_THEMES: list[dict] = [
    DARK_NEOBRUTALISM, CRT_TERMINAL, AMBER_MONITOR, SYNTHWAVE,
    PAPER_CRAFT, RETRO_MAC, LIGHT_NEOBRUTALISM, FOREST_GREEN, OCEAN_BLUE
]
_THEME_BY_ID = {t["id"]: t for t in ALL_THEMES}


def get_theme(theme_id: str) -> dict:
    return _THEME_BY_ID.get(theme_id, DARK_NEOBRUTALISM)


# ─────────────────────────────────────────────────────────────────────────────
# Apply theme  –  mutates ui.theme module-level variables
# ─────────────────────────────────────────────────────────────────────────────

_COLOR_FIELDS = [
    "BG_BASE","BG_SURFACE","BG_ELEVATED","BORDER","SHADOW",
    "ACCENT","SUCCESS","WARNING","DANGER","INFO",
    "BTN_PRIMARY_BG","BTN_PRIMARY_FG",
    "LAVENDER","SAGE","AMBER","SKY","ROSE","PEACH","MINT","CORAL",
    "TEXT_PRIMARY","TEXT_MUTED","TEXT_DIMMED",
    "GOAL_COLORS",
]


def apply_theme(t: dict) -> str:
    import ui.theme as _m
    for field in _COLOR_FIELDS:
        if field in t:
            setattr(_m, field, t[field])
    stylesheet = build_stylesheet(t)
    _m.STYLESHEET        = stylesheet
    _m.CURRENT_THEME_ID  = t["id"]
    _m.CURRENT_THEME     = t
    return stylesheet
