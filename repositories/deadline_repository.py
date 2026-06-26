"""
repositories/deadline_repository.py
────────────────────────────────────────────────────────────────
Pure SQL CRUD for the `deadlines` table.
Business logic lives in DeadlineService — this class only handles queries.
"""
from __future__ import annotations
from datetime import datetime

from database.connection import get_connection
from models.deadline import Deadline


class DeadlineRepository:

    # ── Row → Deadline ────────────────────────────────────────────────────────

    @staticmethod
    def _parse_dt(value) -> datetime | None:
        """Safely parse a datetime string or return None."""
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(str(value))
        except (ValueError, TypeError):
            return None

    @classmethod
    def _to_deadline(cls, row) -> Deadline | None:
        if row is None:
            return None
        return Deadline(
            id           = row["id"],
            goal_id      = row["goal_id"],
            title        = row["title"],
            description  = row["description"],
            due_date     = cls._parse_dt(row["due_date"]),
            completed    = row["completed"],
            completed_at = cls._parse_dt(row["completed_at"]),
            created_at   = cls._parse_dt(row["created_at"]),
        )

    # ── Create ────────────────────────────────────────────────────────────────

    def create_deadline(
        self,
        goal_id:     int,
        title:       str,
        due_date:    datetime,
        description: str | None = None,
    ) -> int:
        """Insert a new deadline row; returns the new row id."""
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            """
            INSERT INTO deadlines (goal_id, title, description, due_date)
            VALUES (?, ?, ?, ?)
            """,
            (
                goal_id,
                title,
                description,
                due_date.isoformat() if isinstance(due_date, datetime) else due_date,
            ),
        )
        conn.commit()
        return cur.lastrowid

    # ── Read ──────────────────────────────────────────────────────────────────

    def get_deadline(self, deadline_id: int) -> Deadline | None:
        """Return a single Deadline by its primary key."""
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute("SELECT * FROM deadlines WHERE id = ?", (deadline_id,))
        return self._to_deadline(cur.fetchone())

    def get_goal_deadlines(self, goal_id: int) -> list[Deadline]:
        """Return all deadlines for a given goal, ordered by due_date ASC."""
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            "SELECT * FROM deadlines WHERE goal_id = ? ORDER BY due_date ASC",
            (goal_id,),
        )
        return [self._to_deadline(row) for row in cur.fetchall()]

    def get_all_deadlines(self) -> list[Deadline]:
        """Return every deadline across all goals, ordered by due_date ASC."""
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute("SELECT * FROM deadlines ORDER BY due_date ASC")
        return [self._to_deadline(row) for row in cur.fetchall()]

    # ── Update ────────────────────────────────────────────────────────────────

    def update_deadline(self, deadline: Deadline) -> None:
        """Persist field changes for an existing deadline."""
        conn = get_connection()
        due  = (
            deadline.due_date.isoformat()
            if isinstance(deadline.due_date, datetime)
            else deadline.due_date
        )
        conn.execute(
            """
            UPDATE deadlines
            SET title = ?, description = ?, due_date = ?
            WHERE id = ?
            """,
            (deadline.title, deadline.description, due, deadline.id),
        )
        conn.commit()

    def mark_completed(self, deadline_id: int) -> None:
        """Mark a deadline as completed with the current timestamp."""
        conn = get_connection()
        conn.execute(
            """
            UPDATE deadlines
            SET completed = 1, completed_at = ?
            WHERE id = ?
            """,
            (datetime.now().isoformat(), deadline_id),
        )
        conn.commit()

    # ── Delete ────────────────────────────────────────────────────────────────

    def delete_deadline(self, deadline_id: int) -> None:
        """Remove a deadline row permanently."""
        conn = get_connection()
        conn.execute("DELETE FROM deadlines WHERE id = ?", (deadline_id,))
        conn.commit()
