"""
Database Configuration Module

This file manages the PostgreSQL database connection using SQLAlchemy. It provides:
- Database engine creation from environment variables
- Session management for database transactions
- Dependency injection for FastAPI endpoints

Key Concept: SQLAlchemy ORM (Object-Relational Mapping) lets us work with database
tables as Python classes, automatically handling SQL queries and preventing SQL injection.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables from .env file
# This keeps sensitive credentials out of source code
load_dotenv()

# Get database connection string from environment
# Format: postgresql://username:password@host:port/database_name
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set. Please check your .env file.")

# Create database engine
# This establishes the connection pool to PostgreSQL
engine = create_engine(DATABASE_URL)

# Create session factory
# Sessions handle transactions (commit/rollback) for database operations
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all database models
# All table models will inherit from this
Base = declarative_base()


def get_db():
    """
    Database session dependency for FastAPI endpoints.
    
    This function is used with FastAPI's Depends() to inject a database session
    into endpoint functions. It ensures the session is properly closed after use.
    
    Yields:
        Session: SQLAlchemy database session
        
    Example usage in FastAPI:
        @app.post("/chat")
        def chat(request: ChatRequest, db: Session = Depends(get_db)):
            # db is automatically provided and cleaned up
            pass
    """
    db = SessionLocal()
    try:
        # Yield the session to the endpoint
        yield db
    finally:
        # Always close the session, even if an error occurs
        db.close()
