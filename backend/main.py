"""
FastAPI Main Application

This is the entry point for the backend server. It defines all HTTP endpoints
and coordinates between the database, vector store, and AI agent.

Endpoints:
- POST /upload: Upload PDF documents and store in FAISS
- POST /chat: Send a message and get AI response
- GET /history: Retrieve conversation history
"""

import os
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

# Import our modules
from database import engine, get_db, Base
from models import ChatMessage
from schemas import ChatRequest, ChatResponse, UploadResponse
from vector_store import load_pdf_and_chunk, store_chunks_in_faiss, search_faiss
from agent import get_agent_response

# Create FastAPI application instance
app = FastAPI(
    title="Policy Advisor Chatbot API",
    description="AI-powered insurance policy comparison and recommendation system",
    version="1.0.0"
)

# Configure CORS (Cross-Origin Resource Sharing)
# This allows the React frontend (running on port 5173) to make requests to the backend (port 8000)
# Without CORS, browsers block requests between different origins for security
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)


@app.on_event("startup")
async def startup_event():
    """
    Run once when the server starts.
    
    This creates all database tables if they don't exist.
    SQLAlchemy reads the models and generates CREATE TABLE statements.
    """
    # Create all tables defined in models.py
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables initialized")
    
    # Verify environment variables are set
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠ WARNING: OPENAI_API_KEY not set. Please configure your .env file.")
    if not os.getenv("DATABASE_URL"):
        print("⚠ WARNING: DATABASE_URL not set. Please configure your .env file.")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "message": "Policy Advisor Chatbot API is running. Visit /docs for API documentation."
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Upload and process PDF insurance policy documents.
    
    This endpoint:
    1. Receives PDF files from the frontend
    2. Extracts text and splits into chunks
    3. Generates embeddings for each chunk
    4. Stores embeddings in FAISS vector database
    5. Persists FAISS index to disk
    
    Args:
        files: List of PDF files (max 2 recommended)
        
    Returns:
        UploadResponse with success message and chunk count
        
    Raises:
        HTTPException 400: If file is not a PDF or is corrupted
        HTTPException 500: If processing fails
    """
    try:
        total_chunks = 0
        
        for file in files:
            # Validate file extension
            if not file.filename.endswith('.pdf'):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type: {file.filename}. Only PDF files are accepted."
                )
            
            # Validate file size (10MB limit)
            file_bytes = await file.read()
            file_size_mb = len(file_bytes) / (1024 * 1024)
            if file_size_mb > 10:
                raise HTTPException(
                    status_code=400,
                    detail=f"File too large: {file.filename} ({file_size_mb:.1f}MB). Maximum size is 10MB."
                )
            
            # Reset file pointer after reading
            await file.seek(0)
            file_bytes = await file.read()
            
            # Extract text and split into chunks
            try:
                chunks = load_pdf_and_chunk(file_bytes, file.filename)
            except Exception as e:
                # Handle PDF parsing errors
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid PDF file: {file.filename}. Error: {str(e)}"
                )
            
            # Store chunks in FAISS
            num_chunks = store_chunks_in_faiss(chunks)
            total_chunks += num_chunks
            
            print(f"✓ Processed {file.filename}: {num_chunks} chunks")
        
        return UploadResponse(
            message="Documents uploaded successfully",
            chunks_stored=total_chunks
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Catch any unexpected errors
        print(f"✗ Upload error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process documents: {str(e)}"
        )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Process a chat message and return AI-generated response.
    
    This endpoint orchestrates the RAG (Retrieval-Augmented Generation) flow:
    1. Fetch conversation history from database
    2. Search FAISS for relevant document chunks
    3. Pass context + history + message to AI agent
    4. Save both user message and AI response to database
    5. Return AI response to frontend
    
    Args:
        request: ChatRequest with user's message
        db: Database session (injected by FastAPI)
        
    Returns:
        ChatResponse with AI's reply
        
    Raises:
        HTTPException 500: If processing fails
    """
    try:
        user_message = request.message
        
        # Fetch conversation history from database
        # Order by created_at to maintain chronological order
        # Limit to last 10 messages to avoid overwhelming the AI with too much context
        history_records = db.query(ChatMessage).order_by(ChatMessage.created_at).limit(10).all()
        
        # Convert database records to dict format for the agent
        history = [
            {"role": record.role, "content": record.content}
            for record in history_records
        ]
        
        # Search FAISS for relevant document chunks
        # k=8 retrieves more chunks for broader coverage
        context_chunks = search_faiss(user_message, k=8)
        
        # Check if FAISS index exists (context_chunks will be empty if not)
        if not context_chunks:
            reply = "Please upload policy documents first using the upload section on the left. Once you upload PDFs, I'll be able to answer questions about the policies."
        else:
            # Get AI response using retrieved context and history
            reply = get_agent_response(user_message, context_chunks, history)
        
        # Save user message to database
        user_msg = ChatMessage(
            role="user",
            content=user_message
        )
        db.add(user_msg)
        db.commit()
        
        # Save assistant reply to database
        assistant_msg = ChatMessage(
            role="assistant",
            content=reply
        )
        db.add(assistant_msg)
        db.commit()
        
        print(f"✓ Chat: User asked, AI replied ({len(reply)} chars)")
        
        return ChatResponse(reply=reply)
        
    except Exception as e:
        # Rollback database transaction on error
        db.rollback()
        print(f"✗ Chat error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process chat message: {str(e)}"
        )


@app.get("/debug/search")
async def debug_search(q: str = "policy name"):
    """Debug endpoint to see what chunks FAISS retrieves for a query."""
    chunks = search_faiss(q, k=8)
    return {"query": q, "chunks": chunks, "count": len(chunks)}


@app.post("/reset")
async def reset_session(db: Session = Depends(get_db)):
    """
    Reset the session: clear FAISS index and chat history.
    Allows users to start fresh with new documents.
    """
    try:
        import shutil
        from vector_store import FAISS_INDEX_PATH

        # Delete FAISS index from disk
        if os.path.exists(FAISS_INDEX_PATH):
            shutil.rmtree(FAISS_INDEX_PATH)

        # Clear chat history from database
        db.query(ChatMessage).delete()
        db.commit()

        print("✓ Session reset: FAISS index and chat history cleared")
        return {"message": "Session reset successfully"}

    except Exception as e:
        db.rollback()
        print(f"✗ Reset error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to reset session: {str(e)}")


@app.get("/history")
async def get_history(db: Session = Depends(get_db)):
    """
    Retrieve conversation history from database.
    
    This endpoint is called when the frontend loads to populate
    the chat interface with previous messages.
    
    Args:
        db: Database session (injected by FastAPI)
        
    Returns:
        List of chat messages with role, content, and timestamp
    """
    try:
        # Query all messages ordered by creation time
        messages = db.query(ChatMessage).order_by(ChatMessage.created_at).all()
        
        # Convert to dict format for JSON response
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at.isoformat()
            }
            for msg in messages
        ]
        
    except Exception as e:
        print(f"✗ History error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve history: {str(e)}"
        )


# Run the server (for development)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # Auto-reload on code changes
    )
