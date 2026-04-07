"""
Pydantic Schemas Module

This file defines the data validation schemas for API requests and responses.
Pydantic automatically validates incoming data and provides clear error messages
if the data doesn't match the expected format.

Key Concept: Pydantic schemas act as contracts between frontend and backend.
They ensure data is valid before processing and provide automatic API documentation.
"""

from pydantic import BaseModel, Field, validator


class ChatRequest(BaseModel):
    """
    Schema for incoming chat messages from the frontend.
    
    The frontend sends user questions in this format.
    Pydantic validates that the message field exists and is a non-empty string.
    """
    message: str = Field(..., min_length=1, description="User's chat message")
    
    @validator('message')
    def message_must_not_be_empty(cls, v):
        """Ensure message is not just whitespace"""
        if not v or not v.strip():
            raise ValueError('Message cannot be empty or whitespace')
        return v.strip()


class ChatResponse(BaseModel):
    """
    Schema for chat responses sent back to the frontend.
    
    After the AI generates a response, it's sent back in this format.
    """
    reply: str = Field(..., description="AI assistant's response")


class UploadResponse(BaseModel):
    """
    Schema for document upload responses.
    
    After successfully uploading and processing PDFs, the backend returns
    a success message and the number of text chunks that were stored in FAISS.
    """
    message: str = Field(..., description="Success or error message")
    chunks_stored: int = Field(..., ge=0, description="Number of document chunks stored in FAISS")
    
    class Config:
        # Example for API documentation
        schema_extra = {
            "example": {
                "message": "Documents uploaded successfully",
                "chunks_stored": 47
            }
        }
