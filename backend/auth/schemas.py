
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class RegisterRequest(BaseModel):
    username: str
    password: str
    cohort: str = ""
    is_premium: bool = False  # defaults to False if not sent

# This is what the frontend sends when a user logs in
class LoginRequest(BaseModel):
    username: str
    password: str

# TokenResponse
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    is_premium: bool
    cohort: str


# This is what we send back when someone asks about a user
# We never include the password in responses
class UserResponse(BaseModel):
    username: str
    is_premium: bool
    cohort: str
    created_at: datetime

    class Config:
        from_attributes = True