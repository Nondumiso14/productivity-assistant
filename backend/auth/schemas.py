# ============================================================
# SCHEMAS
# Schemas define the shape of data coming IN and going OUT
# of our API. Think of them like forms with specific fields.
# Pydantic validates the data automatically.
# ============================================================

from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# ============================================================
# RegisterRequest
# This is what the frontend sends when a user registers
# The frontend must send exactly these fields
# ============================================================
class RegisterRequest(BaseModel):
    username: str
    password: str
    cohort: str = ""

# ============================================================
# LoginRequest
# This is what the frontend sends when a user logs in
# ============================================================
class LoginRequest(BaseModel):
    username: str
    password: str

# ============================================================
# TokenResponse
# This is what we send BACK to the frontend after login
# The token is like a wristband — proves the user is logged in
# ============================================================
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    is_premium: bool
    cohort: str

# ============================================================
# UserResponse
# This is what we send back when someone asks about a user
# We never include the password in responses
# ============================================================
class UserResponse(BaseModel):
    username: str
    is_premium: bool
    cohort: str
    created_at: datetime

    class Config:
        from_attributes = True