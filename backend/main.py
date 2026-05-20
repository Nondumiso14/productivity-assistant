# ============================================================
# MAIN APPLICATION FILE
# This is the entry point of our backend.
# It sets up FastAPI, connects the database, and defines routes.
# Routes are the URLs our frontend can call.
# ============================================================

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agents import Runner
from sqlalchemy.orm import Session

# Import our modules
from backend.agents.assistant import build_agent
from backend.memory.session import get_session
from backend.memory.preferences import load_preferences, save_preferences_to_file
from backend.memory.summarizer import summarize_if_needed, add_to_history
from backend.context.user_context import UserContext
from backend.database.connection import engine, get_db, Base
from backend.auth.models import User
from backend.auth.schemas import RegisterRequest, LoginRequest, TokenResponse
from backend.auth.service import register_user, login_user, make_user_premium
from backend.auth.dependencies import get_current_user
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# Create all database tables
# This runs when the app starts and creates the users table
# in PostgreSQL if it does not already exist
# ============================================================
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Personal Productivity Assistant")

# ============================================================
# CORS Middleware
# Allows the frontend to talk to the backend
# Without this the browser blocks the requests
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# AUTHENTICATION ROUTES
# These handle login and registration
# ============================================================

@app.post("/auth/register", response_model=TokenResponse)
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user and return a token immediately."""
    user, error = register_user(db, request)

    if error:
        raise HTTPException(status_code=400, detail=error)

    # Log them in immediately after registration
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
    """Login and return a token."""
    user, token, error = login_user(db, request)

    if error:
        raise HTTPException(status_code=401, detail=error)

    return TokenResponse(
        access_token=token,
        username=user.username,
        is_premium=user.is_premium,
        cohort=user.cohort
    )

# ============================================================
# DEMO HELPER ROUTE
# Makes a user premium — useful for demos
# Example: POST /auth/make-premium?username=Rose
# ============================================================
@app.post("/auth/make-premium")
async def make_premium(username: str, db: Session = Depends(get_db)):
    """Make a user premium — for demo purposes."""
    success = make_user_premium(db, username)
    if success:
        return {"message": f"{username} is now a premium user!"}
    raise HTTPException(status_code=404, detail="User not found")

# ============================================================
# CHAT ROUTE
# This is the main route the frontend calls when sending a message
# It requires a valid token — the user must be logged in
# ============================================================

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(
    request: ChatRequest,
    # get_current_user validates the token automatically
    # If token is invalid it returns 401 Unauthorized
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Log what we receive for debugging
    print(f"User: {current_user.username} | Premium: {current_user.is_premium}")

    # Load saved preferences for this user from file
    saved_preferences = load_preferences(current_user.username)

    # Build the agent with user preferences and premium status
    agent = build_agent(
        saved_preferences,
        is_premium=bool(current_user.is_premium)
    )

    # Get or create session for this user
    session = get_session(current_user.username)

    # Build the context object — this is the ID card for the agent
    context = UserContext(
        user_id=current_user.username,
        is_premium=bool(current_user.is_premium),
        preferences=saved_preferences,
        cohort=current_user.cohort or "",
        created_at=current_user.created_at,
    )

    # Run the agent with the message
    result = await Runner.run(
        agent,
        request.message,
        session=session,
        context=context,
    )

    # Save updated preferences back to file
    save_preferences_to_file(current_user.username, context.preferences)

    # Add to history and summarize if needed
    add_to_history(request.message, result.final_output)
    await summarize_if_needed(agent, session)

    return {
        "response": result.final_output,
        "is_premium": current_user.is_premium,
        "username": current_user.username
    }

@app.get("/")
def root():
    return {"message": "Personal Productivity Assistant API is running"}

@app.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """Returns current logged in user info."""
    return {
        "username": current_user.username,
        "is_premium": current_user.is_premium,
        "cohort": current_user.cohort,
        "created_at": current_user.created_at
    }