from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from backend.auth.models import User
from backend.auth.schemas import RegisterRequest, LoginRequest
import os
import bcrypt

# Use bcrypt directly instead of passlib to avoid version conflicts
SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey123456789")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

def hash_password(password: str) -> str:
    # Truncate to 72 chars — bcrypt limit
    password = password[:72]
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Truncate to 72 chars when verifying too
    plain_password = plain_password[:72]
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def register_user(db: Session, request: RegisterRequest):
    existing_user = db.query(User).filter(
        User.username == request.username
    ).first()

    if existing_user:
        return None, "Username already taken. Please choose another."

    hashed = hash_password(request.password)

    new_user = User(
        username=request.username,
        hashed_password=hashed,
        cohort=request.cohort,
        # ← THIS IS THE ONLY LINE THAT CHANGED
        # Now uses the value from the request
        # instead of always being False
        is_premium=request.is_premium,
        created_at=datetime.utcnow()
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user, None

def login_user(db: Session, request: LoginRequest):
    user = db.query(User).filter(
        User.username == request.username
    ).first()

    if not user:
        return None, None, "Username not found."

    if not verify_password(request.password, user.hashed_password):
        return None, None, "Incorrect password."

    user.check_premium()
    db.commit()

    token = create_access_token({"sub": user.username})

    return user, token, None

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def make_user_premium(db: Session, username: str):
    user = get_user_by_username(db, username)
    if user:
        user.is_premium = True
        db.commit()
        return True
    return False