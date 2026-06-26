from database.connection import get_connection
from models.category import Category


class CategoryRepository:

    @staticmethod
    def _to_category(row):
        if row is None:
            return None

        return Category(
            id=row["id"],
            name=row["name"],
            created_at=row["created_at"]
        )

    def add(self, category: Category) -> int:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO categories (
                name
            )
            VALUES (?)
        """, (
            category.name,
        ))

        conn.commit()
        return cur.lastrowid

    def get_by_id(self, category_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM categories
            WHERE id = ?
        """, (category_id,))

        return self._to_category(cur.fetchone())

    def get_by_name(self, name: str):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM categories
            WHERE name = ?
        """, (name,))

        return self._to_category(cur.fetchone())

    def get_all(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM categories
            ORDER BY name
        """)

        return [self._to_category(row) for row in cur.fetchall()]

    def update(self, category: Category):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE categories
            SET
                name = ?
            WHERE id = ?
        """, (
            category.name,
            category.id
        ))

        conn.commit()

    def delete(self, category_id: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM categories
            WHERE id = ?
        """, (category_id,))

        conn.commit()

    def exists(self, category_id: int) -> bool:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 1
            FROM categories
            WHERE id = ?
        """, (category_id,))

        return cur.fetchone() is not None

    def count(self) -> int:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT COUNT(*)
            FROM categories
        """)

        return cur.fetchone()[0]