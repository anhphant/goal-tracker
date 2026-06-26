from datetime import datetime, timedelta, date as _date

from repositories.goal_repository import GoalRepository
from repositories.session_repository import SessionRepository
from repositories.category_repository import CategoryRepository


class StatisticsService:

    def __init__(self):
        self.goal_repo = GoalRepository()
        self.session_repo = SessionRepository()
        self.category_repo = CategoryRepository()

    # =========================
    # Helpers
    # =========================

    def _get_goal(self, goal_id: int):
        goal = self.goal_repo.get_by_id(goal_id)
        if goal is None:
            raise ValueError(f"Goal {goal_id} does not exist.")
        return goal

    def _get_category(self, category_id: int):
        category = self.category_repo.get_by_id(category_id)
        if category is None:
            raise ValueError(f"Category {category_id} does not exist.")
        return category

    # =========================
    # Bulk Statistics (used at page build time to avoid N+1)
    # =========================

    def get_stats_for_all_goals(self) -> dict:
        """
        Compute total/today/week/month/streak for ALL goals with a SINGLE DB query.
        Returns: {goal_id: {"total": float, "today": float, "week": float,
                             "month": float, "streak": int}}
        """
        all_sessions_by_goal = self.session_repo.get_all_grouped_by_goal()

        today = _date.today()
        week_start = today - timedelta(days=6)
        now = datetime.now()

        result = {}
        for goal_id, sessions in all_sessions_by_goal.items():
            total = 0.0
            today_h = 0.0
            week_h = 0.0
            month_h = 0.0
            active_dates: set = set()

            for s in sessions:
                try:
                    dt = datetime.fromisoformat(s.started_at)
                    d = dt.date()
                    total += s.duration
                    active_dates.add(d)
                    if d == today:
                        today_h += s.duration
                    if week_start <= d <= today:
                        week_h += s.duration
                    if dt.year == now.year and dt.month == now.month:
                        month_h += s.duration
                except Exception:
                    pass

            # Streak
            check = today if today in active_dates else today - timedelta(days=1)
            streak = 0
            if check in active_dates:
                while check in active_dates:
                    streak += 1
                    check -= timedelta(days=1)

            result[goal_id] = {
                "total": total,
                "today": today_h,
                "week": week_h,
                "month": month_h,
                "streak": streak,
            }

        return result

    # =========================
    # Goal Statistics (per-goal — kept for compatibility)
    # =========================

    def get_total_hours(self, goal_id: int) -> float:
        self._get_goal(goal_id)
        return self.session_repo.get_total_duration(goal_id)

    def get_progress(self, goal_id: int) -> float:
        goal = self._get_goal(goal_id)
        total = self.session_repo.get_total_duration(goal_id)
        if goal.target_hours <= 0:
            return 0.0
        return min((total / goal.target_hours) * 100, 100.0)

    def get_today_hours(self, goal_id: int) -> float:
        self._get_goal(goal_id)
        sessions = self.session_repo.get_by_goal(goal_id)
        today = datetime.now().date()
        return sum(
            s.duration for s in sessions
            if datetime.fromisoformat(s.started_at).date() == today
        )

    def get_week_hours(self, goal_id: int) -> float:
        self._get_goal(goal_id)
        sessions = self.session_repo.get_by_goal(goal_id)
        today = datetime.now().date()
        start = today - timedelta(days=6)
        return sum(
            s.duration for s in sessions
            if start <= datetime.fromisoformat(s.started_at).date() <= today
        )

    def get_month_hours(self, goal_id: int) -> float:
        self._get_goal(goal_id)
        sessions = self.session_repo.get_by_goal(goal_id)
        now = datetime.now()
        return sum(
            s.duration for s in sessions
            if (dt := datetime.fromisoformat(s.started_at)).year == now.year
            and dt.month == now.month
        )

    def get_daily_hours(self, goal_id: int) -> dict:
        self._get_goal(goal_id)
        sessions = self.session_repo.get_by_goal(goal_id)
        result = {}
        for session in sessions:
            day = datetime.fromisoformat(session.started_at).date().isoformat()
            result[day] = result.get(day, 0.0) + session.duration
        return result

    def get_streak(self, goal_id: int) -> int:
        """
        Count how many consecutive days ending today the goal had at least one session.
        """
        self._get_goal(goal_id)
        sessions = self.session_repo.get_by_goal(goal_id)
        if not sessions:
            return 0

        active_dates: set = set()
        for s in sessions:
            try:
                active_dates.add(datetime.fromisoformat(s.started_at).date())
            except Exception:
                pass

        if not active_dates:
            return 0

        today = _date.today()
        check = today if today in active_dates else today - timedelta(days=1)

        if check not in active_dates:
            return 0

        streak = 0
        while check in active_dates:
            streak += 1
            check -= timedelta(days=1)

        return streak

    def get_goal_summary(self, goal_id: int):
        goal = self._get_goal(goal_id)
        return {
            "goal": goal,
            "total_hours": self.get_total_hours(goal_id),
            "progress": self.get_progress(goal_id),
            "today": self.get_today_hours(goal_id),
            "week": self.get_week_hours(goal_id),
            "month": self.get_month_hours(goal_id),
        }

    # =========================
    # Category Statistics
    # =========================

    def get_category_total_hours(self, category_id: int) -> float:
        self._get_category(category_id)
        goals = self.goal_repo.get_by_category(category_id)
        # Use a single bulk query for all sessions, filter by goal ids
        total_map = self.session_repo.get_total_duration_all()
        return sum(total_map.get(g.id, 0.0) for g in goals)

    def get_category_target_hours(self, category_id: int) -> float:
        self._get_category(category_id)
        goals = self.goal_repo.get_by_category(category_id)
        return sum(g.target_hours for g in goals)

    def get_category_progress(self, category_id: int) -> float:
        spent = self.get_category_total_hours(category_id)
        target = self.get_category_target_hours(category_id)
        if target <= 0:
            return 0.0
        return min((spent / target) * 100, 100.0)

    def get_category_summary(self, category_id: int):
        category = self._get_category(category_id)
        goals = self.goal_repo.get_by_category(category_id)
        total_map = self.session_repo.get_total_duration_all()

        total_hours = sum(total_map.get(g.id, 0.0) for g in goals)
        target_hours = sum(g.target_hours for g in goals)
        progress = min((total_hours / target_hours) * 100, 100.0) if target_hours > 0 else 0.0

        return {
            "category": category,
            "goals": goals,
            "total_hours": total_hours,
            "target_hours": target_hours,
            "progress": progress,
        }

    # =========================
    # Overall Statistics
    # =========================

    def get_overall_progress(self) -> float:
        """Single-pass: total spent and target from one DB query each."""
        goals = self.goal_repo.get_all()
        if not goals:
            return 0.0

        total_target = sum(g.target_hours for g in goals)
        if total_target <= 0:
            return 0.0

        # One bulk query instead of N individual queries
        total_map = self.session_repo.get_total_duration_all()
        total_spent = sum(total_map.get(g.id, 0.0) for g in goals)

        return min((total_spent / total_target) * 100, 100.0)