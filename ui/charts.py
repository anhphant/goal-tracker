"""
Custom QPainter chart widgets.
Uses  import ui.theme as _t  so that paintEvent always reads the current theme.
"""
from __future__ import annotations
from datetime import date, datetime, timedelta
import ui.theme as _t

from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy,
    QGraphicsDropShadowEffect, QScrollArea
)
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QLinearGradient,
    QPolygonF
)


# ─── Font helpers ─────────────────────────────────────────────────────────────
def _ff() -> str:
    """Current theme's display font family."""
    return _t.CURRENT_THEME.get("font_display", "Nunito")


def _body_ff() -> str:
    """Current theme's primary body font family."""
    family = _t.CURRENT_THEME.get("font_family", "Nunito")
    first = family.split(",")[0].strip().strip("'\"")
    return first


# ─── Shadow helper ────────────────────────────────────────────────────────────
def apply_shadow(widget: QWidget, offset: int = 5, blur: int = 2):
    eff = QGraphicsDropShadowEffect()
    eff.setBlurRadius(blur)
    eff.setOffset(offset, offset)
    eff.setColor(QColor(_t.SHADOW))
    widget.setGraphicsEffect(eff)


# ─── Chart Card ───────────────────────────────────────────────────────────────
class ChartCard(QFrame):
    def __init__(self, title: str, chart_widget: QWidget, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {_t.BG_SURFACE};
                border: 2px solid {_t.BORDER};
                border-radius: {_t.CURRENT_THEME.get('border_radius', 8)}px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 16)
        layout.setSpacing(10)

        lbl = QLabel(title)
        lbl.setFont(QFont(_ff(), 11, QFont.Bold))
        lbl.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; background: transparent; border: none;")
        layout.addWidget(lbl)

        chart_widget.setParent(self)
        layout.addWidget(chart_widget)
        apply_shadow(self, offset=4, blur=2)


# ─── Bar Chart ────────────────────────────────────────────────────────────────
class BarChartWidget(QWidget):
    """Vertical bar chart.  data = [(label, value, color), ...]"""

    def __init__(self, data: list[tuple[str, float, str]], parent=None):
        super().__init__(parent)
        self.data = data
        n = max(len(data), 1)
        self.setMinimumHeight(max(320, n * 38 + 120))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)

        w, h = self.width(), self.height()
        ML, MR, MT, MB = 52, 12, 30, 64

        cw = w - ML - MR
        ch = h - MT - MB

        p.fillRect(0, 0, w, h, QColor(_t.BG_ELEVATED))

        if not self.data:
            p.setPen(QColor(_t.TEXT_DIMMED))
            p.setFont(QFont(_ff(), 11))
            p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, "No data yet")
            p.end(); return

        max_val = max(v for _, v, _ in self.data) or 1
        n = len(self.data)
        N_GRID = 5

        # Grid
        gpen = QPen(QColor(_t.BORDER)); gpen.setStyle(Qt.DotLine)
        for i in range(N_GRID + 1):
            ratio = i / N_GRID
            y = MT + ch * (1 - ratio)
            p.setPen(gpen); p.drawLine(ML, int(y), ML + cw, int(y))
            p.setPen(QColor(_t.TEXT_DIMMED))
            p.setFont(QFont(_body_ff(), 8))
            p.drawText(0, int(y) - 9, ML - 6, 18, Qt.AlignRight | Qt.AlignVCenter, f"{max_val * ratio:.0f}h")

        # Bars
        slot_w = cw / n
        bar_w  = max(slot_w * 0.55, 12)
        for i, (label, value, color) in enumerate(self.data):
            bar_h = (value / max_val) * ch if max_val else 0
            x = ML + i * slot_w + (slot_w - bar_w) / 2
            y = MT + ch - bar_h

            # Shadow
            sc = QColor(_t.SHADOW); sc.setAlpha(100)
            p.setBrush(QBrush(sc)); p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(x + 3, y + 3, bar_w, bar_h), 4, 4)

            # Fill
            fc = QColor(color); fc.setAlpha(200)
            p.setBrush(QBrush(fc)); p.setPen(QPen(QColor(color), 1.5))
            p.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 4, 4)

            # Value label (clamped to visible area)
            if bar_h > 0:
                p.setPen(QColor(color)); p.setFont(QFont(_ff(), 8, QFont.Bold))
                lbl_y = max(2, int(y) - 18)
                p.drawText(int(x - 6), lbl_y, int(bar_w + 12), 15,
                           Qt.AlignCenter, f"{value:.1f}h")

            # X label – uses full slot width so labels don't overlap
            p.setPen(QColor(_t.TEXT_MUTED)); p.setFont(QFont(_body_ff(), 8))
            p.drawText(int(ML + i * slot_w), MT + ch + 8,
                       int(slot_w), MB - 10,
                       Qt.AlignTop | Qt.AlignHCenter | Qt.TextWordWrap, label)

        # Axes
        p.setPen(QPen(QColor(_t.BORDER), 2))
        p.drawLine(ML, MT, ML, MT + ch)
        p.drawLine(ML, MT + ch, ML + cw, MT + ch)
        p.end()


# ─── Today Log Widget ────────────────────────────────────────────────────────
class TodayLogWidget(QScrollArea):
    """Displays a chronological list of today's sessions."""
    def __init__(self, log_data: list[dict], parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet(f"QScrollArea {{ border: none; background: transparent; }}")
        
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        if not log_data:
            lbl = QLabel("No active sessions today.")
            lbl.setStyleSheet(f"color: {_t.TEXT_DIMMED}; font-size: 13px;")
            lbl.setAlignment(Qt.AlignCenter)
            layout.addWidget(lbl)
        else:
            for item in log_data:
                dt = datetime.fromisoformat(item["started_at"])
                time_str = dt.strftime("%H:%M")
                dur_m = int(item["duration"] * 60)
                if dur_m == 0:
                    dur_m = 1
                
                row = QFrame()
                row.setStyleSheet(f"""
                    QFrame {{
                        background-color: {_t.BG_ELEVATED};
                        border-left: 4px solid {item['color']};
                        border-radius: {_t.CURRENT_THEME.get('border_radius', 4)}px;
                    }}
                """)
                rl = QHBoxLayout(row)
                rl.setContentsMargins(12, 10, 12, 10)
                
                time_lbl = QLabel(time_str)
                time_lbl.setFixedWidth(50)
                time_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-weight: bold; font-family: {_body_ff()};")
                
                name_lbl = QLabel(item["goal_name"])
                name_lbl.setStyleSheet(f"color: {_t.TEXT_PRIMARY}; font-weight: bold; font-family: {_ff()};")
                
                dur_lbl = QLabel(f"{dur_m}m")
                dur_lbl.setStyleSheet(f"color: {_t.TEXT_MUTED}; font-family: {_body_ff()};")
                
                rl.addWidget(time_lbl)
                rl.addWidget(name_lbl, 1)
                rl.addWidget(dur_lbl)
                
                layout.addWidget(row)
                
        layout.addStretch()
        self.setWidget(container)


# ─── Line / Area Chart ────────────────────────────────────────────────────────
class LineAreaChartWidget(QWidget):
    """Area chart for time-series.  data = [(date_iso, value), ...] oldest→newest"""

    def __init__(self, data: list[tuple[str, float]], color: str = None, parent=None):
        super().__init__(parent)
        self.data  = data
        self.color = color  # None → use _t.ACCENT at paint time
        self.setMinimumHeight(220)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)

        w, h = self.width(), self.height()
        ML, MR, MT, MB = 52, 12, 8, 36
        cw = w - ML - MR; ch = h - MT - MB

        p.fillRect(0, 0, w, h, QColor(_t.BG_ELEVATED))

        line_color = self.color if self.color else _t.ACCENT

        if not self.data or all(v == 0 for _, v in self.data):
            p.setPen(QColor(_t.TEXT_DIMMED)); p.setFont(QFont(_ff(), 11))
            p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, "No sessions logged yet")
            p.end(); return

        values  = [v for _, v in self.data]
        max_val = max(values) or 1
        n       = len(self.data)

        def gx(i): return ML + (i / (n - 1)) * cw if n > 1 else ML + cw / 2
        def gy(v): return MT + ch - (v / max_val) * ch

        # Grid
        gpen = QPen(QColor(_t.BORDER)); gpen.setStyle(Qt.DotLine)
        for i in range(5):
            ratio = i / 4
            y = MT + ch * (1 - ratio)
            p.setPen(gpen); p.drawLine(ML, int(y), ML + cw, int(y))
            p.setPen(QColor(_t.TEXT_DIMMED)); p.setFont(QFont(_body_ff(), 8))
            p.drawText(0, int(y) - 9, ML - 6, 18, Qt.AlignRight | Qt.AlignVCenter,
                       f"{max_val * ratio:.1f}")

        # Area fill
        c = QColor(line_color)
        poly = QPolygonF()
        poly.append(QPointF(gx(0), MT + ch))
        for i, (_, v) in enumerate(self.data):
            poly.append(QPointF(gx(i), gy(v)))
        poly.append(QPointF(gx(n - 1), MT + ch))

        grad = QLinearGradient(0, MT, 0, MT + ch)
        tc = QColor(c); tc.setAlpha(120); grad.setColorAt(0, tc)
        bc = QColor(c); bc.setAlpha(8);  grad.setColorAt(1, bc)
        p.setBrush(QBrush(grad)); p.setPen(Qt.NoPen)
        p.drawPolygon(poly)

        # Line
        pen = QPen(QColor(line_color), 2.5)
        pen.setCapStyle(Qt.RoundCap); pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen); p.setBrush(Qt.NoBrush)
        pts = [QPointF(gx(i), gy(v)) for i, (_, v) in enumerate(self.data)]
        for i in range(1, len(pts)): p.drawLine(pts[i - 1], pts[i])

        # Dots
        for pt, (_, v) in zip(pts, self.data):
            if v > 0:
                p.setBrush(QBrush(QColor(line_color)))
                p.setPen(QPen(QColor(_t.BG_BASE), 2))
                p.drawEllipse(pt, 4.5, 4.5)

        # X labels
        step = max(1, (n - 1) // 6)
        p.setPen(QColor(_t.TEXT_MUTED)); p.setFont(QFont(_body_ff(), 8))
        for i in range(0, n, step):
            try:
                lbl = datetime.fromisoformat(self.data[i][0]).strftime("%d/%m")
            except Exception:
                lbl = self.data[i][0][-5:]
            x = gx(i)
            p.drawText(int(x) - 22, MT + ch + 6, 44, 20, Qt.AlignCenter, lbl)

        # Axes
        p.setPen(QPen(QColor(_t.BORDER), 2))
        p.drawLine(ML, MT, ML, MT + ch); p.drawLine(ML, MT + ch, ML + cw, MT + ch)
        p.end()


# ─── Calendar Heatmap ─────────────────────────────────────────────────────────
class CalendarHeatmapWidget(QWidget):
    """GitHub-style contribution calendar."""

    def __init__(self, data: dict[str, float], weeks: int = 16,
                 accent: str = None, parent=None):
        super().__init__(parent)
        self.data   = data
        self.weeks  = weeks
        self.accent = accent  # None → use _t.ACCENT at paint time
        self.setMinimumHeight(7 * 19 + 3 + 48)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor(_t.BG_ELEVATED))

        color = self.accent if self.accent else _t.ACCENT

        CS, GAP = 16, 3
        ML, MT  = 28, 22

        today = date.today()
        days_back = today.weekday() + (self.weeks - 1) * 7
        start = today - timedelta(days=days_back)

        max_val = max(self.data.values()) if self.data else 1
        if max_val == 0: max_val = 1

        base   = QColor(_t.BG_BASE)
        accent = QColor(color)

        DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        p.setFont(QFont(_body_ff(), 7))
        for di, dl in enumerate(DAYS):
            if di % 2 == 0:
                p.setPen(QColor(_t.TEXT_DIMMED))
                p.drawText(0, MT + di * (CS + GAP), ML - 4, CS,
                           Qt.AlignRight | Qt.AlignVCenter, dl)

        prev_month = None
        for wi in range(self.weeks):
            ws = start + timedelta(weeks=wi)
            if ws.month != prev_month:
                p.setPen(QColor(_t.TEXT_MUTED))
                p.setFont(QFont(_ff(), 7, QFont.Bold))
                p.drawText(ML + wi * (CS + GAP), 0, CS * 4, MT - 2,
                           Qt.AlignLeft | Qt.AlignVCenter, ws.strftime("%b"))
                prev_month = ws.month

        for wi in range(self.weeks):
            for di in range(7):
                cur = start + timedelta(weeks=wi, days=di)
                if cur > today: break
                hours = self.data.get(cur.isoformat(), 0.0)
                ratio = min(hours / max_val, 1.0)
                r = int(base.red()   + (accent.red()   - base.red())   * ratio)
                g = int(base.green() + (accent.green() - base.green()) * ratio)
                b = int(base.blue()  + (accent.blue()  - base.blue())  * ratio)
                x = ML + wi * (CS + GAP); y = MT + di * (CS + GAP)
                p.setBrush(QBrush(QColor(r, g, b)))
                p.setPen(QPen(QColor(_t.BORDER), 1))
                p.drawRoundedRect(x, y, CS, CS, 2, 2)
                if cur == today:
                    p.setBrush(Qt.NoBrush)
                    p.setPen(QPen(QColor(_t.AMBER), 1.5))
                    p.drawRoundedRect(x, y, CS, CS, 2, 2)

        # Legend
        lx = w - 10 - 5 * 12
        ly = h - 14
        p.setFont(QFont(_body_ff(), 7))
        p.setPen(QColor(_t.TEXT_DIMMED))
        p.drawText(lx - 28, ly, 26, 12, Qt.AlignRight | Qt.AlignVCenter, "Less")
        for step in range(5):
            ratio = step / 4
            r = int(base.red()   + (accent.red()   - base.red())   * ratio)
            g = int(base.green() + (accent.green() - base.green()) * ratio)
            b = int(base.blue()  + (accent.blue()  - base.blue())  * ratio)
            p.setBrush(QBrush(QColor(r, g, b)))
            p.setPen(QPen(QColor(_t.BORDER), 1))
            p.drawRoundedRect(lx + step * 12, ly, 10, 10, 2, 2)
        p.setPen(QColor(_t.TEXT_DIMMED))
        p.drawText(lx + 62, ly, 28, 12, Qt.AlignLeft | Qt.AlignVCenter, "More")
        p.end()


# ─── Goal Progress Bars ───────────────────────────────────────────────────────
class GoalProgressWidget(QWidget):
    def __init__(self, data: list[dict], parent=None):
        super().__init__(parent)
        self.data = data
        self.setMinimumHeight(max(120, len(data) * 44 + 20))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)

        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor(_t.BG_ELEVATED))

        if not self.data:
            p.setPen(QColor(_t.TEXT_DIMMED)); p.setFont(QFont(_ff(), 11))
            p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, "No goals"); p.end(); return

        ML = 10; MR = 10; NAME_W = 160; PCT_W = 46; HOURS_W = 84; BAR_H = 12; ROW_H = 44
        bar_x = ML + NAME_W + 8
        bar_w = w - bar_x - MR - PCT_W - HOURS_W - 12

        for i, d in enumerate(self.data):
            y   = i * ROW_H + 10
            pct = min(d["progress"], 100)
            c   = QColor(d["color"])

            p.setPen(QColor(_t.TEXT_PRIMARY)); p.setFont(QFont(_ff(), 11, QFont.Bold))
            nm = d["name"][:20] + ("…" if len(d["name"]) > 20 else "")
            p.drawText(ML, y, NAME_W, ROW_H - 10, Qt.AlignLeft | Qt.AlignVCenter, nm)

            track_y = y + (ROW_H - 10) // 2 - BAR_H // 2
            p.setBrush(QBrush(QColor(_t.BORDER))); p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(bar_x, track_y, bar_w, BAR_H), BAR_H // 2, BAR_H // 2)

            if pct > 0:
                fc = QColor(c); fc.setAlpha(220)
                p.setBrush(QBrush(fc))
                p.drawRoundedRect(QRectF(bar_x, track_y, bar_w * pct / 100, BAR_H),
                                  BAR_H // 2, BAR_H // 2)

            p.setPen(QColor(d["color"])); p.setFont(QFont(_ff(), 10, QFont.Bold))
            p.drawText(int(bar_x + bar_w + 6), y, PCT_W, ROW_H - 10,
                       Qt.AlignLeft | Qt.AlignVCenter, f"{pct:.0f}%")

            p.setPen(QColor(_t.TEXT_MUTED)); p.setFont(QFont(_body_ff(), 9))
            p.drawText(int(bar_x + bar_w + PCT_W + 10), y, HOURS_W, ROW_H - 10,
                       Qt.AlignLeft | Qt.AlignVCenter,
                       f"{d['total_hours']:.1f}/{d['target_hours']:.0f}h")

            if i < len(self.data) - 1:
                p.setPen(QPen(QColor(_t.BORDER), 1))
                p.drawLine(ML, (i + 1) * ROW_H + 6, w - MR, (i + 1) * ROW_H + 6)

        p.end()


# ─── Goal Progress in Day ────────────────────────────────────────────────────
class GoalProgressInDayWidget(QWidget):
    """
    Displays progress made today for each goal towards its daily target.
    data = [{"name": str, "today_hours": float, "daily_target": float,
              "progress": float, "color": str}, ...]
    """
    def __init__(self, data: list[dict], parent=None):
        super().__init__(parent)
        self.data = data
        self.setMinimumHeight(max(120, len(data) * 44 + 20))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)

        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor(_t.BG_ELEVATED))

        if not self.data:
            p.setPen(QColor(_t.TEXT_DIMMED)); p.setFont(QFont(_ff(), 11))
            p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, "No progress logged today."); p.end(); return

        ML = 10; MR = 10; NAME_W = 160; PCT_W = 46; HOURS_W = 84; BAR_H = 12; ROW_H = 44
        bar_x = ML + NAME_W + 8
        bar_w = w - bar_x - MR - PCT_W - HOURS_W - 12

        for i, d in enumerate(self.data):
            y   = i * ROW_H + 10
            pct = min(d["progress"], 100)
            c   = QColor(d["color"])

            p.setPen(QColor(_t.TEXT_PRIMARY)); p.setFont(QFont(_ff(), 11, QFont.Bold))
            nm = d["name"][:20] + ("…" if len(d["name"]) > 20 else "")
            p.drawText(ML, y, NAME_W, ROW_H - 10, Qt.AlignLeft | Qt.AlignVCenter, nm)

            track_y = y + (ROW_H - 10) // 2 - BAR_H // 2
            p.setBrush(QBrush(QColor(_t.BORDER))); p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(bar_x, track_y, bar_w, BAR_H), BAR_H // 2, BAR_H // 2)

            if pct > 0:
                fc = QColor(c); fc.setAlpha(220)
                p.setBrush(QBrush(fc))
                p.drawRoundedRect(QRectF(bar_x, track_y, bar_w * pct / 100, BAR_H),
                                  BAR_H // 2, BAR_H // 2)

            p.setPen(QColor(d["color"])); p.setFont(QFont(_ff(), 10, QFont.Bold))
            p.drawText(int(bar_x + bar_w + 6), y, PCT_W, ROW_H - 10,
                       Qt.AlignLeft | Qt.AlignVCenter, f"{pct:.0f}%")

            p.setPen(QColor(_t.TEXT_MUTED)); p.setFont(QFont(_body_ff(), 9))
            p.drawText(int(bar_x + bar_w + PCT_W + 10), y, HOURS_W, ROW_H - 10,
                       Qt.AlignLeft | Qt.AlignVCenter,
                       f"{d['today_hours']:.1f}/{d['daily_target']:.1f}h")

            if i < len(self.data) - 1:
                p.setPen(QPen(QColor(_t.BORDER), 1))
                p.drawLine(ML, (i + 1) * ROW_H + 6, w - MR, (i + 1) * ROW_H + 6)

        p.end()
