# ============================================================
# USER MODEL
# This file defines what a User looks like in the database.
# Think of this like designing a form with specific fields.
# Each field becomes a column in the PostgreSQL users table.
# ============================================================

from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from backend.database.connection import Base
from datetime import datetime
import uuid

class User(Base):
    # This tells SQLAlchemy what to call the table in PostgreSQL
    __tablename__ = "users"

    # Unique ID for each user — automatically generated
    # UUID is a special type of ID that is almost impossible to guess
    # Example: "550e8400-e29b-41d4-a716-446655440000"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )

    # Username — must be unique, no two users can have the same one
    username = Column(String, unique=True, index=True, nullable=False)

    # Password stored as a hash — NEVER store plain passwords
    # A hash is a scrambled version of the password
    # Example: "mypassword" becomes "$2b$12$abc123xyz..."
    hashed_password = Column(String, nullable=False)

    # When the user registered
    # This is used for our time-based premium system
    created_at = Column(DateTime, default=datetime.utcnow)

    # Whether the user is premium or not
    # This gets automatically calculated based on created_at
    # But we store it so we can also manually set it for demos
    is_premium = Column(Boolean, default=False)

    # Cohort or program the student is in
    # Example: "WIL 2025, Computer Science"
    cohort = Column(String, default="")

    # ============================================================
    # check_premium method
    # Automatically checks if user should be premium
    # based on how long they have been registered
    # Premium = registered for more than 7 days
    # For demo purposes we can also manually set is_premium=True
    # ============================================================
    def check_premium(self):
        days_registered = (datetime.utcnow() - self.created_at).days
        if days_registered >= 7:
            self.is_premium = True
        return self.is_premium