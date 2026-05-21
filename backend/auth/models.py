# ============================================================
# DATABASE MODELS
# Defines all our database tables.
# SQLAlchemy converts these Python classes into PostgreSQL tables.
# ============================================================

from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.database.connection import Base
from datetime import datetime
import uuid

# ============================================================
# USER MODEL
# Stores user accounts — login, premium status, cohort
# ============================================================
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_premium = Column(Boolean, default=False)
    cohort = Column(String, default="")

    # Relationships — one user has many chats and goals
    chats = relationship("Chat", back_populates="user", cascade="all, delete-orphan")
    goals = relationship("LearningGoal", back_populates="user", cascade="all, delete-orphan")

    def check_premium(self):
        days_registered = (datetime.utcnow() - self.created_at).days
        if days_registered >= 7:
            self.is_premium = True
        return self.is_premium

# ============================================================
# CHAT MODEL
# Each chat session the user starts.
# Think of it like a conversation thread.
# ============================================================
class Chat(Base):
    __tablename__ = "chats"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Links this chat to a specific user
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Title is generated from the first message
    # Example: "My name is Mbali and I use Python"
    title = Column(String, default="New Chat")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="chats")
    messages = relationship("Message", back_populates="chat", cascade="all, delete-orphan", order_by="Message.created_at")

# ============================================================
# MESSAGE MODEL
# Each individual message inside a chat.
# role = "user" or "assistant"
# ============================================================
class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Links this message to a specific chat
    chat_id = Column(UUID(as_uuid=True), ForeignKey("chats.id"), nullable=False)

    # Who sent the message — "user" or "assistant"
    role = Column(String, nullable=False)

    # The actual message text
    content = Column(Text, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    chat = relationship("Chat", back_populates="messages")

# ============================================================
# LEARNING GOAL MODEL
# Stores multiple learning goals per user.
# Each goal can be marked complete.
# ============================================================
class LearningGoal(Base):
    __tablename__ = "learning_goals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Links this goal to a specific user
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # The goal text
    # Example: "Become a data scientist"
    goal = Column(String, nullable=False)

    # Category helps the agent contextualise
    # Examples: "career", "language", "project", "skill"
    category = Column(String, default="general")

    # Whether the goal has been achieved
    is_completed = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="goals")