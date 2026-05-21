# ============================================================
# MAIN APPLICATION
# FastAPI entry point with all routes.
# Now includes chat history and learning goals routes.
# ============================================================

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agents import Runner
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from backend.agents.assistant import build_agent
from backend.memory.session import get_session
from backend.memory.preferences import load_preferences, save_preferences_to_file
from backend.memory.summarizer import summarize_if_needed, add_to_history
from backend.context.user_context import UserContext, GoalItem
from backend.database.connection import engine, get_db, Base
from backend.auth.models import User, Chat, Message, LearningGoal
from backend.auth.schemas import RegisterRequest, LoginRequest, TokenResponse
from backend.auth.service import register_user, login_user, make_user_premium
from backend.auth.dependencies import get_current_user
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Create all tables in PostgreSQL on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Personal Productivity Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Auth routes ───────────────────────────────────────────

@app.post("/auth/register", response_model=TokenResponse)
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    user, error = register_user(db, request)
    if error:
        raise HTTPException(status_code=400, detail=error)
    from backend.auth.service import create_access_token
    token = create_access_token({"sub": user.username})
    return TokenResponse(
        access_token=token,
        username=user.username,
        is_premium=user.is_premium,
        cohort=user.cohort
    )

@app.post("/auth/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    user, token, error = login_user(db, request)
    if error:
        raise HTTPException(status_code=401, detail=error)
    return TokenResponse(
        access_token=token,
        username=user.username,
        is_premium=user.is_premium,
        cohort=user.cohort
    )

@app.get("/auth/make-premium")
async def make_premium(username: str, db: Session = Depends(get_db)):
    success = make_user_premium(db, username)
    if success:
        return {"message": f"{username} is now a premium user!"}
    raise HTTPException(status_code=404, detail="User not found")

# ── Chat routes ───────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    chat_id: Optional[str] = None  # None means start a new chat

@app.post("/chat")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    print(f"User: {current_user.username} | Premium: {current_user.is_premium}")

    # Load preferences
    saved_preferences = load_preferences(current_user.username)

    # Load user goals from database
    db_goals = db.query(LearningGoal).filter(
        LearningGoal.user_id == current_user.id
    ).all()

    goals_list = [
        {"id": str(g.id), "goal": g.goal, "category": g.category, "is_completed": g.is_completed}
        for g in db_goals
    ]

    # Get or create chat session
    if request.chat_id:
        chat_session = db.query(Chat).filter(
            Chat.id == uuid.UUID(request.chat_id),
            Chat.user_id == current_user.id
        ).first()
        if not chat_session:
            raise HTTPException(status_code=404, detail="Chat not found")
    else:
        # Create new chat with title from first message
        title = request.message[:50] + "..." if len(request.message) > 50 else request.message
        chat_session = Chat(
            user_id=current_user.id,
            title=title
        )
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)

    # Build agent
    agent = build_agent(
        saved_preferences,
        is_premium=bool(current_user.is_premium),
        goals=goals_list
    )

    # Get SQLite session for conversation context
    session = get_session(f"{current_user.username}_{str(chat_session.id)[:8]}")

    # Build context with goals
    goal_items = [
        GoalItem(
            id=g["id"],
            goal=g["goal"],
            category=g["category"],
            is_completed=g["is_completed"]
        )
        for g in goals_list
    ]

    context = UserContext(
        user_id=current_user.username,
        is_premium=bool(current_user.is_premium),
        preferences=saved_preferences,
        cohort=current_user.cohort or "",
        goals=goal_items,
        created_at=current_user.created_at,
    )

    # Run agent
    result = await Runner.run(
        agent,
        request.message,
        session=session,
        context=context,
    )

    # Save messages to PostgreSQL
    user_msg = Message(
        chat_id=chat_session.id,
        role="user",
        content=request.message
    )
    assistant_msg = Message(
        chat_id=chat_session.id,
        role="assistant",
        content=result.final_output
    )
    db.add(user_msg)
    db.add(assistant_msg)

    # Update chat timestamp
    chat_session.updated_at = datetime.utcnow()

    # Save any new goals from context back to database
    existing_goal_ids = {str(g.id) for g in db_goals}
    for goal_item in context.goals:
        if goal_item.id not in existing_goal_ids:
            new_goal = LearningGoal(
                user_id=current_user.id,
                goal=goal_item.goal,
                category=goal_item.category,
                is_completed=goal_item.is_completed
            )
            db.add(new_goal)
        else:
            # Update completion status
            for db_goal in db_goals:
                if str(db_goal.id) == goal_item.id:
                    db_goal.is_completed = goal_item.is_completed

    db.commit()

    # Save preferences
    save_preferences_to_file(current_user.username, context.preferences)

    # Summarize if needed
    add_to_history(request.message, result.final_output)
    await summarize_if_needed(agent, session)

    return {
        "response": result.final_output,
        "chat_id": str(chat_session.id),
        "is_premium": current_user.is_premium,
        "username": current_user.username
    }

# ── Chat history routes ───────────────────────────────────

@app.get("/chats")
async def get_chats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all chats for the current user ordered by most recent"""
    chats = db.query(Chat).filter(
        Chat.user_id == current_user.id
    ).order_by(Chat.updated_at.desc()).all()

    return [
        {
            "id": str(c.id),
            "title": c.title,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat()
        }
        for c in chats
    ]

@app.get("/chats/{chat_id}/messages")
async def get_chat_messages(
    chat_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all messages for a specific chat"""
    chat = db.query(Chat).filter(
        Chat.id == uuid.UUID(chat_id),
        Chat.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    messages = db.query(Message).filter(
        Message.chat_id == chat.id
    ).order_by(Message.created_at.asc()).all()

    return [
        {
            "id": str(m.id),
            "role": m.role,
            "content": m.content,
            "created_at": m.created_at.isoformat()
        }
        for m in messages
    ]

@app.delete("/chats/{chat_id}")
async def delete_chat(
    chat_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a chat and all its messages"""
    chat = db.query(Chat).filter(
        Chat.id == uuid.UUID(chat_id),
        Chat.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    db.delete(chat)
    db.commit()
    return {"message": "Chat deleted successfully"}

# ── Learning goals routes ─────────────────────────────────

class GoalRequest(BaseModel):
    goal: str
    category: str = "general"

@app.get("/goals")
async def get_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all learning goals for the current user"""
    goals = db.query(LearningGoal).filter(
        LearningGoal.user_id == current_user.id
    ).order_by(LearningGoal.created_at.asc()).all()

    return [
        {
            "id": str(g.id),
            "goal": g.goal,
            "category": g.category,
            "is_completed": g.is_completed,
            "created_at": g.created_at.isoformat()
        }
        for g in goals
    ]

@app.post("/goals")
async def add_goal(
    request: GoalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new learning goal"""
    new_goal = LearningGoal(
        user_id=current_user.id,
        goal=request.goal,
        category=request.category
    )
    db.add(new_goal)
    db.commit()
    db.refresh(new_goal)

    return {
        "id": str(new_goal.id),
        "goal": new_goal.goal,
        "category": new_goal.category,
        "is_completed": new_goal.is_completed,
        "created_at": new_goal.created_at.isoformat()
    }

@app.patch("/goals/{goal_id}/complete")
async def complete_goal(
    goal_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark a goal as completed"""
    goal = db.query(LearningGoal).filter(
        LearningGoal.id == uuid.UUID(goal_id),
        LearningGoal.user_id == current_user.id
    ).first()

    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    goal.is_completed = True
    db.commit()
    return {"message": "Goal completed!", "goal": goal.goal}

@app.delete("/goals/{goal_id}")
async def delete_goal(
    goal_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a learning goal"""
    goal = db.query(LearningGoal).filter(
        LearningGoal.id == uuid.UUID(goal_id),
        LearningGoal.user_id == current_user.id
    ).first()

    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    db.delete(goal)
    db.commit()
    return {"message": "Goal deleted"}

# ── Other routes ──────────────────────────────────────────

@app.get("/users")
async def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [
        {
            "username": u.username,
            "is_premium": u.is_premium,
            "cohort": u.cohort,
            "created_at": str(u.created_at)
        }
        for u in users
    ]

@app.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "username": current_user.username,
        "is_premium": current_user.is_premium,
        "cohort": current_user.cohort,
        "created_at": current_user.created_at
    }

@app.get("/")
def root():
    return {"message": "Personal Productivity Assistant API is running"}