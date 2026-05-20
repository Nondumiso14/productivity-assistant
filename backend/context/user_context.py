# ============================================================
# USER CONTEXT
# This is the ID card passed to the agent before each request.
# It tells the agent who is talking and what they are allowed.
# The premium status now comes from the database automatically.
# ============================================================

from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class UserContext:
    # Basic user info
    user_id: str
    is_premium: bool

    # General saved preferences — any key value pairs
    preferences: dict = field(default_factory=dict)

    # Study specific fields — used by Study Coach Agent
    learning_goals: str = ""
    programming_language: str = ""
    weaknesses: str = ""
    study_interests: str = ""
    cohort: str = ""

    # When the user registered — used for premium calculation
    created_at: datetime = None

    # ============================================================
    # calculate_premium method
    # Automatically checks if user should be premium
    # based on how many days they have been registered
    # Premium threshold = 7 days
    # For demo: manually set is_premium=True in database
    # ============================================================
    def calculate_premium(self) -> bool:
        if self.created_at is None:
            return self.is_premium
        days = (datetime.utcnow() - self.created_at).days
        if days >= 7:
            self.is_premium = True
        return self.is_premium