# ============================================================
# USER CONTEXT
# The ID card passed to the agent before every request.
# Now includes multiple learning goals for better personalisation.
# ============================================================

from dataclasses import dataclass, field
from datetime import datetime
from typing import List

@dataclass
class GoalItem:
    """Represents a single learning goal"""
    id: str
    goal: str
    category: str
    is_completed: bool

@dataclass
class UserContext:
    # Basic user info
    user_id: str
    is_premium: bool

    # General saved preferences
    preferences: dict = field(default_factory=dict)

    # Study specific fields
    programming_language: str = ""
    weaknesses: str = ""
    study_interests: str = ""
    cohort: str = ""

    # Multiple learning goals — replaces single learning_goals string
    # Each goal is a GoalItem with id, text, category and completion status
    goals: List[GoalItem] = field(default_factory=list)

    # When the user registered
    created_at: datetime = None

    def calculate_premium(self) -> bool:
        if self.created_at is None:
            return self.is_premium
        days = (datetime.utcnow() - self.created_at).days
        if days >= 7:
            self.is_premium = True
        return self.is_premium

    def get_active_goals(self) -> List[GoalItem]:
        """Returns only incomplete goals"""
        return [g for g in self.goals if not g.is_completed]

    def get_goals_summary(self) -> str:
        """Returns a formatted summary of all goals for the agent"""
        if not self.goals:
            return "No learning goals set yet."

        active = [g for g in self.goals if not g.is_completed]
        completed = [g for g in self.goals if g.is_completed]

        summary = ""
        if active:
            summary += "Active goals:\n"
            for g in active:
                summary += f"  - [{g.category}] {g.goal}\n"
        if completed:
            summary += "Completed goals:\n"
            for g in completed:
                summary += f"  - ✓ {g.goal}\n"
        return summary