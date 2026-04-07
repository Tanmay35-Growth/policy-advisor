# System Architecture

This document provides a visual overview of how all components work together.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER'S BROWSER                           │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │              React Frontend (Port 5173)                 │    │
│  │                                                          │    │
│  │  ┌──────────────┐              ┌──────────────┐        │    │
│  │  │  UploadDocs  │              │     Chat     │        │    │
│  │  │  Component   │              │  Component   │        │    │
│  │  │              │              │              │        │    │
│  │  │ - File input │              │ - Messages   │        │    │
│  │  │ - Upload btn │              │ - Input box  │        │    │
│  │  └──────────────┘              └──────────────┘        │    │
│  │         │                              │                │    │
│  └─────────┼──────────────────────────────┼────────────────┘    │
│            │                              │                     │
└────────────┼──────────────────────────────┼─────────────────────┘
             │                              │
             │ HTTP POST /upload            │ HTTP POST /chat
             │ (multipart/form-data)        │ (JSON)
             │                              │
             ▼                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (Port 8000)                   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                      main.py                              │  │
│  │                                                            │  │
│  │  POST /upload  ──┐    POST /chat  ──┐    GET /history    │  │
│  │                  │                  │                      │  │
│  └──────────────────┼──────────────────┼──────────────────────┘  │
│                     │                  │                         │
│                     ▼                  ▼                         │
│  ┌──────────────────────┐    ┌──────────────────────┐          │
│  │   vector_store.py    │    │      agent.py        │          │
│  │                      │    │                      │          │
│  │ - load_pdf_and_chunk │    │ - get_agent_response │          │
│  │ - store_in_faiss     │    │ - LangChain agent    │          │
│  │ - search_faiss       │    │ - GPT-3.5-turbo      │          │
│  └──────────────────────┘    └──────────────────────┘          │
│           │                            │                         │
└───────────┼────────────────────────────┼─────────────────────────┘
            │                            │
            ▼                            ▼
┌──────────────────────┐    ┌──────────────────────────────────┐
│   FAISS Index        │    │      OpenAI API                   │
│   (faiss_index/)     │    │                                   │
│                      │    │  - text-embedding-ada-002         │
│ - Vector embeddings  │    │    (for embeddings)               │
│ - Document chunks    │    │                                   │
│ - Similarity search  │    │  - gpt-3.5-turbo                  │
│                      │    │    (for chat responses)           │
└──────────────────────┘    └──────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    PostgreSQL Database                           │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              chat_messages table                          │  │
│  │                                                            │  │
│  │  id | role | content | created_at                         │  │
│  │  ───┼──────┼─────────┼────────────                        │  │
│  │  1  | user | "I'm a smoker..." | 2024-01-15 10:30:00     │  │
│  │  2  | assistant | "I recommend..." | 2024-01-15 10:30:05 │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Document Upload Flow

```
┌──────────┐
│   User   │
│  selects │
│   PDF    │
└────┬─────┘
     │
     ▼
┌─────────────────┐
│  UploadDocs.jsx │
│  Creates        │
│  FormData       │
└────┬────────────┘
     │
     │ POST /upload
     │ (multipart/form-data)
     ▼
┌─────────────────────────────────────────────────────────┐
│  main.py: upload_documents()                            │
│  1. Validate file (PDF, <10MB)                          │
│  2. Read file bytes                                     │
└────┬────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│  vector_store.py: load_pdf_and_chunk()                  │
│  1. Save to temp file                                   │
│  2. PyPDFLoader extracts text                           │
│  3. RecursiveCharacterTextSplitter                      │
│     - chunk_size=500                                    │
│     - chunk_overlap=50                                  │
│  4. Delete temp file                                    │
│  5. Return list of text chunks                          │
└────┬────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│  vector_store.py: store_chunks_in_faiss()               │
│  1. Initialize OpenAIEmbeddings                         │
│  2. For each chunk:                                     │
│     - Send to OpenAI API                                │
│     - Get 1536-dim vector                               │
│  3. Build FAISS index                                   │
│  4. Merge with existing index (if exists)               │
│  5. Save to faiss_index/ directory                      │
│  6. Return chunk count                                  │
└────┬────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────┐
│  Return to user │
│  Success message│
│  + chunk count  │
└─────────────────┘
```

## Chat Query Flow

```
┌──────────┐
│   User   │
│  types   │
│ question │
└────┬─────┘
     │
     ▼
┌─────────────────┐
│   Chat.jsx      │
│  1. Optimistic  │
│     UI update   │
│  2. POST /chat  │
└────┬────────────┘
     │
     │ POST /chat
     │ {message: "..."}
     ▼
┌─────────────────────────────────────────────────────────┐
│  main.py: chat()                                        │
│  1. Receive message                                     │
│  2. Get database session                                │
└────┬────────────────────────────────────────────────────┘
     │
     ├──────────────────┬──────────────────┐
     │                  │                  │
     ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ PostgreSQL   │  │ FAISS Search │  │ OpenAI API   │
│              │  │              │  │              │
│ Query last   │  │ Convert msg  │  │ (happens in  │
│ 10 messages  │  │ to embedding │  │  next step)  │
│              │  │              │  │              │
│ Return       │  │ Find top 4   │  │              │
│ history      │  │ similar      │  │              │
│              │  │ chunks       │  │              │
└──────┬───────┘  └──────┬───────┘  └──────────────┘
       │                 │
       │                 │
       └────────┬────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────┐
│  agent.py: get_agent_response()                         │
│  1. Format context chunks with "---" delimiters         │
│  2. Build message list:                                 │
│     - SystemMessage (with context)                      │
│     - History messages                                  │
│     - Current HumanMessage                              │
│  3. Call ChatOpenAI.invoke()                            │
│  4. Return response.content                             │
└────┬────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│  OpenAI API                                             │
│  - Receives: system + context + history + question     │
│  - Processes with GPT-3.5-turbo                         │
│  - Returns: AI-generated response                       │
└────┬────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│  main.py: chat() (continued)                            │
│  1. Save user message to database                       │
│  2. Save assistant response to database                 │
│  3. Commit transaction                                  │
│  4. Return ChatResponse                                 │
└────┬────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────┐
│   Chat.jsx      │
│  1. Receive     │
│     response    │
│  2. Add to      │
│     messages    │
│  3. Display     │
└─────────────────┘
```

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    DATA STORAGE LAYERS                       │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────┐    ┌──────────────────────────┐
│   PostgreSQL Database    │    │     FAISS Index          │
│   (Structured Data)      │    │   (Vector Data)          │
│                          │    │                          │
│  ┌────────────────────┐  │    │  ┌────────────────────┐  │
│  │  chat_messages     │  │    │  │  Document Vectors  │  │
│  │                    │  │    │  │                    │  │
│  │  - User questions  │  │    │  │  - Embeddings      │  │
│  │  - AI responses    │  │    │  │  - Original text   │  │
│  │  - Timestamps      │  │    │  │  - Metadata        │  │
│  └────────────────────┘  │    │  └────────────────────┘  │
│                          │    │                          │
│  Purpose:                │    │  Purpose:                │
│  - Conversation history  │    │  - Semantic search       │
│  - User context          │    │  - Policy knowledge      │
│  - Audit trail           │    │  - Document retrieval    │
└──────────────────────────┘    └──────────────────────────┘
         │                                   │
         │                                   │
         └──────────────┬────────────────────┘
                        │
                        ▼
              ┌──────────────────┐
              │   AI Agent       │
              │   (GPT-3.5)      │
              │                  │
              │  Combines both:  │
              │  - History       │
              │  - Knowledge     │
              │                  │
              │  To generate:    │
              │  - Personalized  │
              │  - Contextual    │
              │  - Accurate      │
              │    responses     │
              └──────────────────┘
```

## Component Interaction Matrix

```
┌──────────────┬─────────┬─────────┬──────────┬──────────┬─────────┐
│ Component    │ FastAPI │ FAISS   │ OpenAI   │ Postgres │ React   │
├──────────────┼─────────┼─────────┼──────────┼──────────┼─────────┤
│ FastAPI      │    -    │  Read/  │  Calls   │  Read/   │ Serves  │
│ (main.py)    │         │  Write  │  API     │  Write   │ API     │
├──────────────┼─────────┼─────────┼──────────┼──────────┼─────────┤
│ FAISS        │  Used   │    -    │  Needs   │    -     │    -    │
│ (vector_     │   by    │         │  for     │          │         │
│  store.py)   │         │         │  embed   │          │         │
├──────────────┼─────────┼─────────┼──────────┼──────────┼─────────┤
│ OpenAI       │  Called │  Needed │    -     │    -     │    -    │
│ (agent.py)   │   by    │  for    │          │          │         │
│              │         │  search │          │          │         │
├──────────────┼─────────┼─────────┼──────────┼──────────┼─────────┤
│ PostgreSQL   │  Used   │    -    │    -     │    -     │    -    │
│ (database.py)│   by    │         │          │          │         │
├──────────────┼─────────┼─────────┼──────────┼──────────┼─────────┤
│ React        │  Calls  │    -    │    -     │    -     │    -    │
│ (Frontend)   │  API    │         │          │          │         │
└──────────────┴─────────┴─────────┴──────────┴──────────┴─────────┘
```

## Technology Stack Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│                                                              │
│  React 18 + Vite                                            │
│  - Component-based UI                                       │
│  - State management (useState, useEffect)                   │
│  - HTTP requests (fetch API)                                │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/JSON
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                         │
│                                                              │
│  FastAPI + Uvicorn                                          │
│  - REST API endpoints                                       │
│  - Request validation (Pydantic)                            │
│  - CORS middleware                                          │
│  - Dependency injection                                     │
└─────────────────────────────────────────────────────────────┘
                            │
                ┌───────────┼───────────┐
                │           │           │
                ▼           ▼           ▼
┌──────────────────┐ ┌──────────────┐ ┌──────────────────┐
│  BUSINESS LOGIC  │ │  AI LAYER    │ │  DATA LAYER      │
│                  │ │              │ │                  │
│  vector_store.py │ │  agent.py    │ │  database.py     │
│  - PDF parsing   │ │  - LangChain │ │  - SQLAlchemy    │
│  - Chunking      │ │  - Prompts   │ │  - ORM models    │
│  - Embeddings    │ │  - Context   │ │  - Sessions      │
└──────────────────┘ └──────────────┘ └──────────────────┘
        │                    │                  │
        ▼                    ▼                  ▼
┌──────────────────┐ ┌──────────────┐ ┌──────────────────┐
│  STORAGE LAYER   │ │  EXTERNAL    │ │  DATABASE        │
│                  │ │  SERVICES    │ │                  │
│  FAISS Index     │ │  OpenAI API  │ │  PostgreSQL      │
│  - Vectors       │ │  - Embeddings│ │  - Tables        │
│  - Documents     │ │  - Chat      │ │  - Indexes       │
└──────────────────┘ └──────────────┘ └──────────────────┘
```

## Request/Response Flow

### Upload Request
```
Client                    Server                    External
  │                         │                          │
  │  POST /upload          │                          │
  │  (PDF files)           │                          │
  ├────────────────────────>│                          │
  │                         │                          │
  │                         │  Extract text            │
  │                         │  Split into chunks       │
  │                         │                          │
  │                         │  Generate embeddings     │
  │                         ├─────────────────────────>│
  │                         │                          │ OpenAI
  │                         │<─────────────────────────┤ API
  │                         │  Return vectors          │
  │                         │                          │
  │                         │  Store in FAISS          │
  │                         │  Save to disk            │
  │                         │                          │
  │  {chunks_stored: 47}   │                          │
  │<────────────────────────┤                          │
  │                         │                          │
```

### Chat Request
```
Client                    Server                    External
  │                         │                          │
  │  POST /chat            │                          │
  │  {message: "..."}      │                          │
  ├────────────────────────>│                          │
  │                         │                          │
  │                         │  Query PostgreSQL        │
  │                         │  (get history)           │
  │                         │                          │
  │                         │  Search FAISS            │
  │                         │  (find relevant chunks)  │
  │                         │                          │
  │                         │  Call GPT-3.5-turbo      │
  │                         ├─────────────────────────>│
  │                         │                          │ OpenAI
  │                         │<─────────────────────────┤ API
  │                         │  Return AI response      │
  │                         │                          │
  │                         │  Save to PostgreSQL      │
  │                         │  (user + assistant msgs) │
  │                         │                          │
  │  {reply: "..."}        │                          │
  │<────────────────────────┤                          │
  │                         │                          │
```

## Deployment Architecture (Future)

```
┌─────────────────────────────────────────────────────────────┐
│                         PRODUCTION                           │
└─────────────────────────────────────────────────────────────┘

┌──────────────┐
│   Users      │
└──────┬───────┘
       │
       │ HTTPS
       ▼
┌──────────────────┐
│  Load Balancer   │
│  (Nginx/Caddy)   │
└──────┬───────────┘
       │
       ├─────────────────┬─────────────────┐
       │                 │                 │
       ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  Frontend    │  │  Backend     │  │  Backend     │
│  (Vercel/    │  │  Instance 1  │  │  Instance 2  │
│   Netlify)   │  │  (Docker)    │  │  (Docker)    │
└──────────────┘  └──────┬───────┘  └──────┬───────┘
                         │                 │
                         └────────┬────────┘
                                  │
                    ┌─────────────┼─────────────┐
                    │             │             │
                    ▼             ▼             ▼
            ┌──────────────┐ ┌──────────┐ ┌──────────┐
            │  PostgreSQL  │ │  FAISS   │ │  OpenAI  │
            │  (Managed)   │ │  (S3)    │ │   API    │
            └──────────────┘ └──────────┘ └──────────┘
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      SECURITY LAYERS                         │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  1. Transport Security                                        │
│     - HTTPS (TLS 1.3)                                        │
│     - Secure WebSocket (WSS)                                 │
└──────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│  2. Application Security                                      │
│     - CORS (localhost:5173 only)                             │
│     - Input validation (Pydantic)                            │
│     - File type validation (.pdf only)                       │
│     - File size limits (10MB max)                            │
└──────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│  3. Data Security                                             │
│     - SQL injection prevention (SQLAlchemy ORM)              │
│     - Environment variables (.env)                           │
│     - API key protection (never logged)                      │
│     - Temporary file cleanup                                 │
└──────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│  4. Database Security                                         │
│     - Parameterized queries                                  │
│     - Connection pooling                                     │
│     - Transaction management                                 │
└──────────────────────────────────────────────────────────────┘
```

## Summary

The architecture follows a clean separation of concerns:

1. **Frontend (React)**: User interface and interaction
2. **Backend (FastAPI)**: Business logic and orchestration
3. **Vector Store (FAISS)**: Document knowledge and semantic search
4. **Database (PostgreSQL)**: Conversation history and metadata
5. **AI Service (OpenAI)**: Embeddings and chat completion

Each component has a specific role and communicates through well-defined interfaces, making the system:
- **Modular**: Easy to update individual components
- **Scalable**: Can handle more users and documents
- **Maintainable**: Clear separation of concerns
- **Testable**: Each component can be tested independently
