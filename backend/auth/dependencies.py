# ============================================================
# DEPENDENCIES
# This file handles token validation for protected routes.
# Think of it like a bouncer checking wristbands.
# Any route that needs login uses this to verify the user.
# ============================================================

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from backend.database.connection import get_db
from backend.auth.models import User
import os

# This tells FastAPI where to find the token
# The frontend sends the token in the Authorization header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey123456789")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

# ============================================================
# get_current_user
# Validates the token and returns the current logged in user
# Used as a dependency in protected routes
# If token is invalid or expired — raises 401 Unauthorized
# ============================================================
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # This error is raised if token is invalid
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Decode the token using our secret key
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Get the username from the token
        username: str = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    # Find the user in the database
    user = db.query(User).filter(User.username == username).first()

    if user is None:
        raise credentials_exception

    return user