"""
Database Models Module

This file defines the database table structures using SQLAlchemy ORM.
Each class represents a table, and each attribute represents a column.

Key Concept: ORM (Object-Relational Mapping) lets us define database tables
as Python classes. SQLAlchemy automatically converts between Python objects
and database rows, handling all SQL generation for us.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base


class ChatMessage(Base):
    """
    ChatMessage table stores the conversation history between user and AI assistant.
    
    This table persists all chat interactions so that:
    1. The AI can maintain context across multiple questions
    2. Users can review their conversation history
    3. The system can learn from past interactions
    
    Columns:
        id: Unique identifier for each message (auto-incremented)
        role: Either "user" (human) or "assistant" (AI)
        content: The actual message text
        created_at: Timestamp when the message was created (UTC)
    """
    __tablename__ = "chat_messages"
    
    # Primary key - automatically increments for each new message
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Role must be either "user" or "assistant"
    # String(50) means maximum 50 characters
    role = Column(String(50), nullable=False)
    
    # Message content - Text type allows unlimited length
    content = Column(Text, nullable=False)
    
    # Timestamp - automatically set to current UTC time when created
    # This is crucial for maintaining chronological order of messages
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        """String representation for debugging"""
        return f"<ChatMessage(id={self.id}, role='{self.role}', created_at={self.created_at})>"
