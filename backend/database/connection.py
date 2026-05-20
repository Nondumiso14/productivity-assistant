# ============================================================
# DATABASE CONNECTION
# This file creates the connection to PostgreSQL database.
# Think of this like opening a door to the database.
# SQLAlchemy is the tool we use to talk to PostgreSQL.
# ============================================================

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the database URL from .env file
# This tells SQLAlchemy where to find our PostgreSQL database
# Format: postgresql://username:password@host:port/database_name
DATABASE_URL = os.getenv("DATABASE_URL")

# Create the engine — this is the actual connection to PostgreSQL
# Think of it like starting a car engine before you can drive
engine = create_engine(DATABASE_URL)

# Create a session factory
# A session is like a conversation with the database
# Every time we want to read or write data we open a session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all our database models
# Every table we create will inherit from this Base
Base = declarative_base()

# ============================================================
# get_db function
# This is a helper that gives us a database session
# We use it in our API routes to talk to the database
# It automatically closes the session when we are done
# ============================================================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()