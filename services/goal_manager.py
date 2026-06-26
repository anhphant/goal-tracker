from models.goal import Goal
from models.category import Category
from models.session import Session

from repositories.goal_repository import (
    GoalRepository
)
from repositories.category_repository import (
    CategoryRepository
)
from repositories.session_repository import (
    SessionRepository
)


class GoalManager:

    def __init__(self):
        self.goal_repo = GoalRepository()
        self.category_repo = CategoryRepository()
        self.session_repo = SessionRepository()

    # =========================
    # Goal
    # =========================

    def create_goal(
        self,
        name: str,
        target_hours: float,
        daily_target: float = 1.0,
        category_id: int | None = None,
        description: str | None = None
    ) -> int:

        name = name.strip()

        if not name:
            raise ValueError(
                "Goal name cannot be empty."
            )

        if target_hours <= 0:
            raise ValueError(
                "Target hours must be greater than 0."
            )

        if daily_target <= 0:
            raise ValueError(
                "Daily target hours must be greater than 0."
            )

        if (
            category_id is not None and
            not self.category_repo.exists(
                category_id
            )
        ):
            raise ValueError(
                f"Category {category_id} does not exist."
            )

        goal = Goal(
            id=None,
            category_id=category_id,
            name=name,
            description=description,
            target_hours=target_hours,
            daily_target=daily_target,
            created_at=None
        )

        return self.goal_repo.add(goal)

    def get_goal(
        self,
        goal_id: int
    ):
        goal = self.goal_repo.get_by_id(
            goal_id
        )

        if goal is None:
            raise ValueError(
                f"Goal {goal_id} does not exist."
            )

        return goal

    def get_all_goals(self):
        return self.goal_repo.get_all()

    def get_goals_by_category(
        self,
        category_id: int
    ):
        return self.goal_repo.get_by_category(
            category_id
        )

    def search_goals(
        self,
        keyword: str
    ):
        keyword = keyword.strip()

        if not keyword:
            return []

        return self.goal_repo.search_by_name(
            keyword
        )

    def update_goal(
        self,
        goal_id: int,
        name: str,
        target_hours: float,
        daily_target: float = 1.0,
        category_id: int | None = None,
        description: str | None = None
    ):
        goal = self.get_goal(goal_id)

        name = name.strip()

        if not name:
            raise ValueError(
                "Goal name cannot be empty."
            )

        if target_hours <= 0:
            raise ValueError(
                "Target hours must be greater than 0."
            )

        if daily_target <= 0:
            raise ValueError(
                "Daily target hours must be greater than 0."
            )

        if (
            category_id is not None and
            not self.category_repo.exists(
                category_id
            )
        ):
            raise ValueError(
                f"Category {category_id} does not exist."
            )

        goal.category_id = category_id
        goal.name = name
        goal.description = description
        goal.target_hours = target_hours
        goal.daily_target = daily_target

        self.goal_repo.update(goal)

    def delete_goal(
        self,
        goal_id: int
    ):
        if not self.goal_repo.exists(
            goal_id
        ):
            raise ValueError(
                f"Goal {goal_id} does not exist."
            )

        self.goal_repo.delete(goal_id)

    def total_goals(self):
        return self.goal_repo.count()

    # =========================
    # Category
    # =========================

    def create_category(
        self,
        name: str
    ) -> int:

        name = name.strip()

        if not name:
            raise ValueError(
                "Category name cannot be empty."
            )

        category = (
            self.category_repo
            .get_by_name(name)
        )

        if category is not None:
            raise ValueError(
                "Category already exists."
            )

        category = Category(
            id=None,
            name=name,
            created_at=None
        )

        return self.category_repo.add(
            category
        )

    def get_all_categories(self):
        return self.category_repo.get_all()

    def update_category(
        self,
        category_id: int,
        name: str
    ):
        if not self.category_repo.exists(category_id):
            raise ValueError(f"Category {category_id} does not exist.")

        name = name.strip()
        if not name:
            raise ValueError("Category name cannot be empty.")

        existing = self.category_repo.get_by_name(name)
        if existing is not None and existing.id != category_id:
            raise ValueError("Another category with this name already exists.")

        category = Category(
            id=category_id,
            name=name,
            created_at=None
        )
        self.category_repo.update(category)

    def delete_category(
        self,
        category_id: int
    ):
        if not self.category_repo.exists(
            category_id
        ):
            raise ValueError(
                f"Category {category_id} does not exist."
            )

        self.category_repo.delete(
            category_id
        )

    # =========================
    # Session
    # =========================

    def log_session(
        self,
        goal_id: int,
        duration: float,
        started_at: str,
        note: str | None = None
    ) -> int:

        if not self.goal_repo.exists(
            goal_id
        ):
            raise ValueError(
                f"Goal {goal_id} does not exist."
            )

        if duration <= 0:
            raise ValueError(
                "Duration must be greater than 0."
            )

        session = Session(
            id=None,
            goal_id=goal_id,
            duration=duration,
            note=note,
            started_at=started_at,
            created_at=None
        )

        return self.session_repo.add(
            session
        )

    def update_session(
        self,
        session_id: int,
        duration: float,
        started_at: str,
        note: str | None = None,
        goal_id: int | None = None
    ):
        session = self.session_repo.get_by_id(session_id)
        if session is None:
            raise ValueError(f"Session {session_id} does not exist.")
        
        if duration <= 0:
            raise ValueError("Duration must be greater than 0.")
        
        session.duration = duration
        session.started_at = started_at
        session.note = note
        
        if goal_id is not None:
            if not self.goal_repo.exists(goal_id):
                raise ValueError(f"Goal {goal_id} does not exist.")
            session.goal_id = goal_id
            
        self.session_repo.update(session)

    def get_all_sessions(self):
        """Return every session across all goals, ordered by started_at DESC."""
        return self.session_repo.get_all()

    def get_goal_sessions(
        self,
        goal_id: int
    ):
        if not self.goal_repo.exists(
            goal_id
        ):
            raise ValueError(
                f"Goal {goal_id} does not exist."
            )

        return (
            self.session_repo
            .get_by_goal(goal_id)
        )

    def delete_session(
        self,
        session_id: int
    ):
        session = (
            self.session_repo
            .get_by_id(session_id)
        )

        if session is None:
            raise ValueError(
                f"Session {session_id} does not exist."
            )

        self.session_repo.delete(
            session_id
        )