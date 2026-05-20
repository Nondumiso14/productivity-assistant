# ============================================================
# AUTH SERVICE
# This file handles all the login and register logic.
# Think of it like the security guard at the door.
# It checks passwords, creates tokens, and validates users.
# ============================================================

from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from backend.auth.models import User
from backend.auth.schemas import RegisterRequest, LoginRequest
import os

# ============================================================
# Password hashing setup
# passlib handles converting plain passwords to hashed versions
# bcrypt is the hashing algorithm — very secure
# Example: "mypassword123" → "$2b$12$randomcharshere..."
# ============================================================
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ============================================================
# JWT settings
# JWT = JSON Web Token — this is our wristband system
# SECRET_KEY is used to sign the token — keep it secret!
# ALGORITHM is the method used to create the token
# ============================================================
SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey123456789")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

# ============================================================
# hash_password
# Converts a plain password to a secure hash
# We NEVER store plain passwords in the database
# ============================================================
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# ============================================================
# verify_password
# Checks if a plain password matches a stored hash
# Returns True if they match, False if they don't
# ============================================================
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# ============================================================
# create_access_token
# Creates a JWT token for the user after login
# The token contains the username and expiry time
# ============================================================
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# ============================================================
# register_user
# Creates a new user in the database
# Checks if username already exists before creating
# ============================================================
def register_user(db: Session, request: RegisterRequest):
    # Check if username already taken
    existing_user = db.query(User).filter(
        User.username == request.username
    ).first()

    if existing_user:
        return None, "Username already taken. Please choose another."

    # Hash the password before storing
    hashed = hash_password(request.password)

    # Create new user object
    new_user = User(
        username=request.username,
        hashed_password=hashed,
        cohort=request.cohort,
        # New users start as free
        # They become premium after 7 days automatically
        is_premium=False,
        created_at=datetime.utcnow()
    )

    # Save to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user, None

# ============================================================
# login_user
# Validates username and password
# Returns a token if correct
# ============================================================
def login_user(db: Session, request: LoginRequest):
    # Find user by username
    user = db.query(User).filter(
        User.username == request.username
    ).first()

    # User not found
    if not user:
        return None, None, "Username not found."

    # Check password
    if not verify_password(request.password, user.hashed_password):
        return None, None, "Incorrect password."

    # Check and update premium status based on days registered
    user.check_premium()
    db.commit()

    # Create access token
    token = create_access_token({"sub": user.username})

    return user, token, None

# ============================================================
# get_user_by_username
# Simple helper to find a user by their username
# ============================================================
def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

# ============================================================
# make_user_premium
# Helper for demo purposes — manually set a user as premium
# Useful when you want to demo premium features quickly
# ============================================================
def make_user_premium(db: Session, username: str):
    user = get_user_by_username(db, username)
    if user:
        user.is_premium = True
        db.commit()
        return True
    return False