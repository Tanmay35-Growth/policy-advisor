# Implementation Plan: Policy Advisor Chatbot

## Overview

This implementation plan breaks down the Policy Advisor Chatbot into discrete coding tasks. The system uses Python/FastAPI for the backend, React for the frontend, FAISS for vector search, and LangChain with OpenAI GPT-3.5-turbo for intelligent responses. Tasks are ordered to build incrementally, starting with core infrastructure, then document processing, chat functionality, and finally frontend integration.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create backend/ directory with main.py, requirements.txt
  - Create frontend/ directory with package.json, vite.config.js
  - Install Python dependencies: fastapi, uvicorn, langchain, langchain-openai, langchain-community, faiss-cpu, openai, pypdf, psycopg2-binary, sqlalchemy, python-dotenv, python-multipart
  - Install Node dependencies: react, react-dom, vite, @vitejs/plugin-react
  - Create .env.example with OPENAI_API_KEY and DATABASE_URL placeholders
  - Create .gitignore with .env, __pycache__, node_modules, faiss_index/
  - _Requirements: 9.5, 9.6_

- [x] 2. Implement database models and configuration
  - [ ] 2.1 Create database.py with SQLAlchemy engine and session management
    - Implement get_db() dependency function
    - Load DATABASE_URL from environment using python-dotenv
    - Create engine with create_engine(DATABASE_URL)
    - Create SessionLocal with sessionmaker
    - _Requirements: 9.2, 4.6_
  
  - [ ] 2.2 Create models.py with ChatMessage model
    - Define ChatMessage table with id, role, content, created_at columns
    - Add validation for role field (user/assistant)
    - Set created_at default to datetime.utcnow
    - Create Base.metadata.create_all() initialization
    - _Requirements: 4.1, 4.2, 4.3, 10.7_
  
  - [ ]* 2.3 Write property test for ChatMessage validation
    - **Property 19: Chat Message Role Validation**
    - **Property 20: Chat Message Content Validation**
    - **Validates: Requirements 10.7, 10.8**

- [ ] 3. Implement vector store manager for FAISS operations
  - [ ] 3.1 Create vector_store.py with PDF loading and chunking
    - Implement load_pdf_and_chunk(file_bytes, filename) function
    - Use PyPDFLoader to extract text from PDF bytes
    - Use RecursiveCharacterTextSplitter with chunk_size=500, overlap=50
    - Clean up temporary files after processing
    - _Requirements: 1.2, 1.3, 12.4_
  
  - [ ]* 3.2 Write property test for chunk size constraint
    - **Property 1: Chunk Size Constraint**
    - **Validates: Requirements 1.3**
  
  - [ ] 3.3 Implement store_chunks_in_faiss(chunks) function
    - Initialize OpenAIEmbeddings with text-embedding-ada-002
    - Check if faiss_index/ exists, load existing index if present
    - Create FAISS index from chunks using FAISS.from_texts()
    - Merge with existing index if applicable
    - Persist index to faiss_index/ directory
    - Return count of stored chunks
    - _Requirements: 1.4, 1.5, 1.6, 1.7_
  
  - [ ]* 3.4 Write property tests for FAISS operations
    - **Property 2: Document Embedding Completeness**
    - **Property 3: Index Merge Preservation**
    - **Property 4: Index Persistence Round Trip**
    - **Validates: Requirements 1.4, 1.5, 1.6, 1.7, 1.8_
  
  - [ ] 3.5 Implement search_faiss(query, k=4) function
    - Load FAISS index from disk if exists
    - Return empty list if index doesn't exist
    - Perform similarity_search with query and k parameter
    - Extract page_content from results
    - Return list of text chunks ordered by relevance
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ]* 3.6 Write property tests for FAISS search
    - **Property 5: Search Result Ordering**
    - **Property 6: Search Result Count**
    - **Property 7: Context Chunk Extraction**
    - **Validates: Requirements 2.2, 2.3, 2.5**

- [ ] 4. Checkpoint - Ensure vector store tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Implement LangChain agent for AI responses
  - [ ] 5.1 Create agent.py with get_agent_response() function
    - Initialize ChatOpenAI with model="gpt-3.5-turbo", temperature=0.7
    - Define system prompt for BrightRock insurance advisor persona
    - Format context_chunks with "---" delimiters
    - Build message list: system prompt + history + user message
    - Invoke LLM and return response.content
    - _Requirements: 3.4, 3.5, 3.6, 3.7, 3.8_
  
  - [ ]* 5.2 Write unit tests for agent message formatting
    - Test system prompt inclusion
    - Test context formatting with delimiters
    - Test message list completeness
    - Mock OpenAI API calls
    - _Requirements: 3.4, 3.5, 3.6_
  
  - [ ]* 5.3 Write property test for context incorporation
    - **Property 11: Context Incorporation**
    - **Property 12: System Prompt Inclusion**
    - **Property 13: Message List Completeness**
    - **Property 14: Context Formatting**
    - **Validates: Requirements 3.4, 3.5, 3.6, 3.9**

- [ ] 6. Implement Pydantic schemas for API validation
  - Create schemas.py with ChatRequest, ChatResponse, UploadResponse models
  - ChatRequest: message field (non-empty string)
  - ChatResponse: reply field (non-empty string)
  - UploadResponse: message field (string), chunks_stored field (non-negative int)
  - Add Pydantic validators for non-empty strings
  - _Requirements: 8.2, 8.4, 10.1_

- [ ] 7. Implement FastAPI endpoints
  - [ ] 7.1 Create main.py with FastAPI app and CORS configuration
    - Initialize FastAPI app
    - Configure CORS for localhost:5173
    - Add startup event to initialize database tables
    - _Requirements: 8.7_
  
  - [ ] 7.2 Implement POST /upload endpoint
    - Accept List[UploadFile] parameter
    - Validate file extensions (.pdf only)
    - Validate file size (max 10MB)
    - Call load_pdf_and_chunk() for each file
    - Call store_chunks_in_faiss() with chunks
    - Return UploadResponse with success message and chunk count
    - Handle invalid PDF errors with HTTP 400
    - _Requirements: 1.1, 1.8, 1.9, 8.1, 8.2, 10.2, 10.3, 12.6, 12.7_
  
  - [ ]* 7.3 Write unit tests for upload endpoint
    - Test successful upload with valid PDFs
    - Test rejection of non-PDF files
    - Test rejection of oversized files
    - Test error handling for corrupted PDFs
    - _Requirements: 1.9, 10.2, 10.3, 12.6, 12.7_
  
  - [ ] 7.4 Implement POST /chat endpoint
    - Accept ChatRequest with message field
    - Inject database session with Depends(get_db)
    - Fetch chat history ordered by created_at
    - Call search_faiss() with user message
    - If context empty, return "Please upload policy documents first"
    - Call get_agent_response() with message, context, history
    - Save user message to database with role="user"
    - Save assistant reply to database with role="assistant"
    - Commit database transaction
    - Return ChatResponse with reply
    - Handle errors with rollback and HTTP 500
    - _Requirements: 3.1, 3.2, 3.3, 4.1, 4.2, 4.6, 8.3, 8.4, 10.5_
  
  - [ ]* 7.5 Write unit tests for chat endpoint
    - Test chat with valid FAISS index
    - Test chat without FAISS index (friendly error)
    - Test database persistence of messages
    - Test transaction rollback on error
    - Mock FAISS and OpenAI calls
    - _Requirements: 3.3, 4.1, 4.2, 10.5_
  
  - [ ] 7.6 Implement GET /history endpoint
    - Query all ChatMessage records ordered by created_at
    - Return list of messages with role, content, created_at fields
    - _Requirements: 4.4, 4.5, 8.5, 8.6_
  
  - [ ]* 7.7 Write property tests for chat history
    - **Property 8: Chat History Persistence**
    - **Property 9: Message Timestamp Assignment**
    - **Property 10: Chat History Ordering**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

- [ ] 8. Checkpoint - Ensure backend tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 9. Implement error handling and validation
  - [ ] 9.1 Add error handlers for common exceptions
    - Handle PyPDFLoader exceptions with HTTP 400 "Invalid PDF file"
    - Handle OpenAI RateLimitError with "Service temporarily busy" message
    - Handle database errors with rollback and HTTP 500
    - Ensure OPENAI_API_KEY never appears in logs or responses
    - _Requirements: 10.3, 10.4, 10.5, 12.1_
  
  - [ ]* 9.2 Write property tests for validation and security
    - **Property 16: Invalid PDF Rejection**
    - **Property 17: Empty Message Rejection**
    - **Property 18: File Extension Validation**
    - **Property 21: Temporary File Cleanup**
    - **Property 22: API Key Security**
    - **Property 23: File Size Limit Enforcement**
    - **Property 25: Input Validation Before Processing**
    - **Property 26: Transaction Rollback on Error**
    - **Validates: Requirements 10.1, 10.2, 10.3, 10.5, 12.1, 12.3, 12.4, 12.6**

- [ ] 10. Implement React frontend structure
  - [ ] 10.1 Create frontend/src/App.jsx with layout
    - Initialize messages state with useState([])
    - Initialize uploadStatus state
    - Add useEffect to fetch /history on mount
    - Populate messages state from history response
    - Render UploadDocs (30% width) and Chat (70% width) side by side
    - Pass messages and callbacks to child components
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6_
  
  - [ ] 10.2 Create frontend/src/main.jsx entry point
    - Import React, ReactDOM, App component
    - Render App to root element
    - _Requirements: 7.1_
  
  - [ ] 10.3 Create frontend/index.html with root div
    - Add basic HTML structure
    - Include root div for React mounting
    - _Requirements: 7.1_
  
  - [ ] 10.4 Configure vite.config.js
    - Set up React plugin
    - Configure dev server port (default 5173)
    - _Requirements: 7.1_

- [ ] 11. Implement UploadDocs component
  - [ ] 11.1 Create frontend/src/UploadDocs.jsx
    - Add two file input fields with accept=".pdf"
    - Add upload button
    - Implement handleUpload() to create FormData with selected files
    - POST to http://localhost:8000/upload with multipart/form-data
    - Display success message with chunks_stored count
    - Display error message on failure
    - Call onUploadSuccess callback on success
    - Prevent upload if no files selected
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8_
  
  - [ ]* 11.2 Write integration tests for upload flow
    - Test successful upload with mock backend
    - Test error handling for network failures
    - Test validation for empty file selection
    - _Requirements: 5.3, 5.7_

- [ ] 12. Implement Chat component
  - [ ] 12.1 Create frontend/src/Chat.jsx with message display
    - Create scrollable message area with 500px height
    - Map messages to display with role-based styling
    - User messages: right-aligned, blue background
    - Assistant messages: left-aligned, gray background
    - Display message content and timestamp
    - Add messagesEndRef for auto-scrolling
    - Implement scrollToBottom() function
    - _Requirements: 6.1, 6.2, 6.3, 6.4_
  
  - [ ] 12.2 Add input field and send functionality
    - Create input field with value bound to state
    - Create send button
    - Implement sendMessage() function
    - Validate input is non-empty before sending
    - Add user message to display immediately (optimistic update)
    - Clear input field after sending
    - Show loading indicator "Advisor is thinking..."
    - POST to http://localhost:8000/chat with JSON body
    - Add assistant response to messages on success
    - Display error message on network failure
    - Call scrollToBottom() after adding messages
    - Handle Enter key press to send message
    - _Requirements: 6.5, 6.6, 6.7, 6.8, 6.9, 6.10, 6.11, 6.12, 6.13, 6.14, 6.15, 6.16_
  
  - [ ]* 12.3 Write integration tests for chat flow
    - Test message sending with mock backend
    - Test optimistic UI updates
    - Test error handling
    - Test auto-scroll behavior
    - Test Enter key functionality
    - _Requirements: 6.10, 6.15, 6.16_

- [ ] 13. Checkpoint - Ensure frontend components render correctly
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 14. Integration and final wiring
  - [ ] 14.1 Create backend startup script
    - Create run_backend.py or add to main.py
    - Use uvicorn.run() with host="0.0.0.0", port=8000
    - Add reload=True for development
    - _Requirements: 8.1_
  
  - [ ] 14.2 Update frontend to use correct API URLs
    - Verify all fetch calls use http://localhost:8000
    - Add error handling for CORS issues
    - _Requirements: 8.7_
  
  - [ ] 14.3 Create README.md with setup instructions
    - Document environment variable setup (.env file)
    - Document backend setup (pip install, database setup)
    - Document frontend setup (npm install)
    - Document how to run backend (uvicorn main:app --reload)
    - Document how to run frontend (npm run dev)
    - Include example .env configuration
    - _Requirements: 9.1, 9.2, 9.5_
  
  - [ ]* 14.4 Write end-to-end integration tests
    - Test full upload → chat → history flow
    - Test index persistence across restarts
    - Test error scenarios end-to-end
    - _Requirements: 1.1, 3.1, 4.4_

- [ ] 15. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- Backend uses Python with FastAPI, LangChain, FAISS, and PostgreSQL
- Frontend uses React with Vite for fast development
- All code should follow PEP 8 style guide for Python and ESLint standards for JavaScript
