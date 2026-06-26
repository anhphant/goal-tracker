from database.connection import get_connection
from models.goal import Goal


class GoalRepository:

    @staticmethod
    def _to_goal(row):
        if row is None:
            return None

        return Goal(
            id=row["id"],
            category_id=row["category_id"],
            name=row["name"],
            description=row["description"],
            target_hours=row["target_hours"],
            daily_target=row["daily_target"],
            created_at=row["created_at"]
        )

    def add(self, goal: Goal) -> int:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO goals (
                category_id,
                name,
                description,
                target_hours,
                daily_target
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            goal.category_id,
            goal.name,
            goal.description,
            goal.target_hours,
            goal.daily_target
        ))

        conn.commit()
        return cur.lastrowid

    def get_by_id(self, goal_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM goals
            WHERE id = ?
        """, (goal_id,))

        return self._to_goal(cur.fetchone())

    def get_all(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM goals
            ORDER BY created_at DESC
        """)

        return [self._to_goal(row) for row in cur.fetchall()]

    def get_by_category(self, category_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM goals
            WHERE category_id = ?
            ORDER BY created_at DESC
        """, (category_id,))

        return [self._to_goal(row) for row in cur.fetchall()]

    def search_by_name(self, keyword: str):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM goals
            WHERE name LIKE ?
            ORDER BY created_at DESC
        """, (f"%{keyword}%",))

        return [self._to_goal(row) for row in cur.fetchall()]

    def update(self, goal: Goal):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE goals
            SET
                category_id = ?,
                name = ?,
                description = ?,
                target_hours = ?,
                daily_target = ?
            WHERE id = ?
        """, (
            goal.category_id,
            goal.name,
            goal.description,
            goal.target_hours,
            goal.daily_target,
            goal.id
        ))

        conn.commit()

    def delete(self, goal_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM goals
            WHERE id = ?
        """, (goal_id,))

        conn.commit()

    def exists(self, goal_id: int) -> bool:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 1
            FROM goals
            WHERE id = ?
        """, (goal_id,))

        return cur.fetchone() is not None

    def count(self) -> int:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT COUNT(*)
            FROM goals
        """)

        return cur.fetchone()[0]