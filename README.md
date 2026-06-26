# GoalTracker

GoalTracker is a desktop application built with Python and PySide6 (PyQt) to help you manage and track your personal goals.

## Features
- Interactive user interface built with PySide6.
- Local SQLite database to store your goals securely.
- Track progress and stay organized.

## Project Structure
- `main.py`: The entry point of the application.
- `database/`: Contains the SQLite database schema and connection utilities.
- `models/`: Data models for the application.
- `repositories/`: Database interaction layer.
- `services/`: Business logic.
- `ui/`: User interface components and assets (including custom fonts).

## Setup & Installation

1. Ensure you have Python installed on your system.
2. Install the required dependencies (e.g., PySide6):
   ```bash
   pip install PySide6
   ```
3. Run the application:
   ```bash
   python main.py
   ```
*(Note: A desktop shortcut can also be created to easily run the app without opening the console).*
