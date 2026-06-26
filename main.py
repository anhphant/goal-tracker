import sys
import os

from PySide6.QtWidgets import QApplication, QSplashScreen
from PySide6.QtGui import QFontDatabase, QPixmap, QPainter, QColor, QFont
from PySide6.QtCore import Qt

from database.connection import get_connection
from ui.main_window import MainWindow

# Set working directory to project root
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def initialize_database():
    """Initialize the database schema"""
    import sqlite3
    conn = get_connection()

    # Safe migration: add daily_target column if it does not exist
    try:
        conn.execute("ALTER TABLE goals ADD COLUMN daily_target REAL DEFAULT 1.0;")
        conn.commit()
    except sqlite3.OperationalError:
        pass

    # Read and execute schema
    with open("database/schema.sql", "r") as f:
        schema = f.read()

    conn.executescript(schema)
    conn.commit()


def _make_splash(app: QApplication) -> QSplashScreen:
    """Create a minimal, styled splash screen shown immediately on startup."""
    w, h = 420, 220
    px = QPixmap(w, h)
    px.fill(Qt.transparent)

    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing)

    # Background card
    p.setBrush(QColor("#1e1e2e"))
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(0, 0, w, h, 18, 18)

    # Accent border top
    p.setBrush(QColor("#c792ea"))
    p.drawRoundedRect(0, 0, w, 4, 2, 2)

    # Emoji icon
    p.setFont(QFont("Segoe UI Emoji", 38))
    p.setPen(QColor("#ffffff"))
    p.drawText(px.rect().adjusted(0, 28, 0, -60), Qt.AlignHCenter, "🎯")

    # App name
    font_title = QFont("Segoe UI", 20, QFont.Bold)
    p.setFont(font_title)
    p.setPen(QColor("#c792ea"))
    p.drawText(px.rect().adjusted(0, 108, 0, -30), Qt.AlignHCenter, "Goal Tracker")

    # Sub-label
    font_sub = QFont("Segoe UI", 10)
    p.setFont(font_sub)
    p.setPen(QColor("#6c6c8a"))
    p.drawText(px.rect().adjusted(0, 148, 0, -10), Qt.AlignHCenter, "Loading…")

    p.end()

    splash = QSplashScreen(px, Qt.WindowStaysOnTopHint)
    splash.setWindowFlags(Qt.SplashScreen | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
    return splash


app = QApplication(sys.argv)

# Show splash immediately so the user sees something right away
splash = _make_splash(app)
splash.show()
app.processEvents()

# Load custom application fonts
font_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui", "fonts")
for font_file in ["Nunito.ttf", "Nunito-Italic.ttf"]:
    font_path = os.path.join(font_dir, font_file)
    if os.path.exists(font_path):
        QFontDatabase.addApplicationFont(font_path)

# Initialize database
initialize_database()

window = MainWindow()
window.show()

# Close splash once the main window is ready
splash.finish(window)

sys.exit(app.exec())