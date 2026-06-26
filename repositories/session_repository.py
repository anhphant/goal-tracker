from database.connection import get_connection
from models.session import Session


class SessionRepository:

    @staticmethod
    def _to_session(row):
        if row is None:
            return None

        return Session(
            id=row["id"],
            goal_id=row["goal_id"],
            duration=row["duration"],
            note=row["note"],
            started_at=row["started_at"],
            created_at=row["created_at"]
        )

    def add(self, session: Session) -> int:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO sessions (
                goal_id,
                duration,
                note,
                started_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            session.goal_id,
            session.duration,
            session.note,
            session.started_at
        ))

        conn.commit()
        return cur.lastrowid

    def get_by_id(self, session_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM sessions
            WHERE id = ?
        """, (session_id,))

        return self._to_session(cur.fetchone())

    def get_all(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM sessions
            ORDER BY started_at DESC
        """)

        return [self._to_session(row) for row in cur.fetchall()]

    def get_by_goal(self, goal_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM sessions
            WHERE goal_id = ?
            ORDER BY started_at DESC
        """, (goal_id,))

        return [self._to_session(row) for row in cur.fetchall()]

    def update(self, session: Session):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE sessions
            SET
                goal_id = ?,
                duration = ?,
                note = ?,
                started_at = ?
            WHERE id = ?
        """, (
            session.goal_id,
            session.duration,
            session.note,
            session.started_at,
            session.id
        ))

        conn.commit()

    def delete(self, session_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM sessions
            WHERE id = ?
        """, (session_id,))

        conn.commit()

    def get_total_duration(self, goal_id: int) -> float:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT COALESCE(SUM(duration), 0)
            FROM sessions
            WHERE goal_id = ?
        """, (goal_id,))

        return cur.fetchone()[0]

    def get_total_duration_all(self) -> dict:
        """Return {goal_id: total_duration} for ALL goals in a single query."""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT goal_id, COALESCE(SUM(duration), 0)
            FROM sessions
            GROUP BY goal_id
        """)
        return {row[0]: row[1] for row in cur.fetchall()}

    def get_all_grouped_by_goal(self) -> dict:
        """Return {goal_id: [Session, ...]} for ALL goals in a single query."""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM sessions ORDER BY goal_id, started_at DESC
        """)
        result = {}
        for row in cur.fetchall():
            session = self._to_session(row)
            result.setdefault(session.goal_id, []).append(session)
        return result

    def count(self) -> int:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT COUNT(*)
            FROM sessions
        """)

        return cur.fetchone()[0]