# Design Document: Policy Advisor Chatbot

## Overview

The Policy Advisor Chatbot is a full-stack learning project demonstrating LangChain, FAISS vector search, and AI agents for insurance policy comparison. Users upload 1-2 insurance policy PDFs, which are chunked and embedded into a FAISS vector store. Users then chat with an AI agent that retrieves relevant document chunks via semantic search and provides personalized insurance recommendations, policy comparisons, and explanations. The system uses React + Vite frontend, FastAPI backend, PostgreSQL for chat history, FAISS for vector storage, and OpenAI GPT-3.5-turbo with LangChain for intelligent responses.

## Architecture

```mermaid
graph TD
    A[React Frontend] -->|HTTP POST /upload| B[FastAPI Backend]
    A -->|HTTP POST /chat| B
    A -->|HTTP GET /history| B
    B -->|PDF Processing| C[PyPDFLoader + TextSplitter]
    C -->|Text Chunks| D[OpenAI Embeddings]
    D -->|Vector Embeddings| E[FAISS Index]
    E -->|Persist| F[faiss_index/ on Disk]
    B -->|Similarity Search| E
    E -->|Top 4 Chunks| G[LangChain Agent]
    G -->|Context + Query| H[OpenAI GPT-3.5-turbo]
    H -->|AI Response| B
    B -->|Save Messages| I[PostgreSQL]
    I -->|Load History| B
    B -->|JSON Response| A
```

## Sequence Diagrams

### Flow 1: Document Upload

```mermaid
sequenceDiagram
    participant User
    participant React
    participant FastAPI
    participant PyPDF
    participant Splitter
    participant OpenAI
    participant FAISS
    
    User->>React: Select PDF files (1-2)
    User->>React: Click Upload
    React->>FastAPI: POST /upload (multipart/form-data)
    FastAPI->>PyPDF: load_pdf_and_chunk(file_bytes)
    PyPDF->>Splitter: Extract text from PDF
    Splitter->>Splitter: RecursiveCharacterTextSplitter(chunk_size=500, overlap=50)
    Splitter->>OpenAI: Generate embeddings for chunks
    OpenAI-->>FAISS: Vector embeddings
    FAISS->>FAISS: Build/merge index
    FAISS->>FAISS: Save to faiss_index/
    FastAPI-->>React: {message: "Success", chunks_stored: N}
    React-->>User: Display success message
```

### Flow 2: Chat Query

```mermaid
sequenceDiagram
    participant User
    participant React
    participant FastAPI
    participant PostgreSQL
    participant FAISS
    participant LangChain
    participant OpenAI
    
    User->>React: Type question
    User->>React: Click Send / Press Enter
    React->>FastAPI: POST /chat {message: "..."}
    FastAPI->>PostgreSQL: SELECT chat history
    PostgreSQL-->>FastAPI: Previous messages
    FastAPI->>FAISS: similarity_search(query, k=4)
    FAISS-->>FastAPI: Top 4 relevant chunks
    FastAPI->>LangChain: get_agent_response(message, chunks, history)
    LangChain->>OpenAI: GPT-3.5-turbo(system + context + history + user)
    OpenAI-->>LangChain: AI response
    LangChain-->>FastAPI: Formatted reply
    FastAPI->>PostgreSQL: INSERT user message
    FastAPI->>PostgreSQL: INSERT assistant reply
    FastAPI-->>React: {reply: "..."}
    React-->>User: Display AI response
```

## Components and Interfaces

### Backend Component: FastAPI Main Application

**Purpose**: HTTP API server handling upload, chat, and history endpoints

**Interface**:
```python
# FastAPI Endpoints
@app.post("/upload")
async def upload_documents(files: List[UploadFile]) -> UploadResponse

@app.post("/chat")
async def chat(request: ChatRequest, db: Session) -> ChatResponse

@app.get("/history")
async def get_history(db: Session) -> List[ChatMessage]
```

**Responsibilities**:
- Handle CORS for React frontend (localhost:5173)
- Receive and process PDF uploads
- Coordinate FAISS search and LangChain agent
- Persist chat messages to PostgreSQL
- Return chat history

### Backend Component: Vector Store Manager

**Purpose**: Manage FAISS vector index for document embeddings

**Interface**:
```python
def load_pdf_and_chunk(file_bytes: bytes, filename: str) -> List[str]

def store_chunks_in_faiss(chunks: List[str]) -> int

def search_faiss(query: str, k: int = 4) -> List[str]
```

**Responsibilities**:
- Load PDF files and extract text using PyPDFLoader
- Split text into chunks (500 chars, 50 overlap)
- Generate OpenAI embeddings for chunks
- Build and persist FAISS index to disk
- Perform similarity search on user queries
- Merge new documents into existing index

### Backend Component: LangChain Agent

**Purpose**: Generate intelligent responses using GPT-3.5-turbo with context

**Interface**:
```python
def get_agent_response(
    user_message: str,
    context_chunks: List[str],
    history: List[Dict[str, str]]
) -> str
```

**Responsibilities**:
- Maintain system prompt for insurance advisor persona
- Format context chunks from FAISS search
- Build message history for conversation continuity
- Invoke OpenAI GPT-3.5-turbo via LangChain
- Return formatted AI response

### Backend Component: Database Manager

**Purpose**: PostgreSQL connection and session management

**Interface**:
```python
def get_db() -> Generator[Session, None, None]

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
```

**Responsibilities**:
- Load DATABASE_URL from .env
- Create SQLAlchemy engine
- Provide database session as FastAPI dependency
- Handle session lifecycle (commit/rollback/close)

### Frontend Component: App.jsx

**Purpose**: Root component orchestrating layout and data flow

**Interface**:
```javascript
function App() {
  const [messages, setMessages] = useState([])
  const [uploadStatus, setUploadStatus] = useState("")
  
  useEffect(() => {
    // Fetch history on mount
  }, [])
  
  return (
    <div style={{display: 'flex'}}>
      <UploadDocs onUploadSuccess={...} />
      <Chat messages={messages} onSendMessage={...} />
    </div>
  )
}
```

**Responsibilities**:
- Fetch chat history on mount (GET /history)
- Manage global message state
- Layout UploadDocs (30%) and Chat (70%) side by side
- Pass callbacks to child components

### Frontend Component: UploadDocs.jsx

**Purpose**: PDF file upload interface

**Interface**:
```javascript
function UploadDocs({ onUploadSuccess }) {
  const [file1, setFile1] = useState(null)
  const [file2, setFile2] = useState(null)
  const [status, setStatus] = useState("")
  
  const handleUpload = async () => {
    // POST /upload with FormData
  }
  
  return (
    <div>
      <input type="file" accept=".pdf" onChange={...} />
      <input type="file" accept=".pdf" onChange={...} />
      <button onClick={handleUpload}>Upload</button>
      <p>{status}</p>
    </div>
  )
}
```

**Responsibilities**:
- Provide two file input fields for PDFs
- Build FormData with selected files
- POST to /upload endpoint
- Display upload status and success messages
- Notify parent on successful upload

### Frontend Component: Chat.jsx

**Purpose**: Chat interface with message display and input

**Interface**:
```javascript
function Chat({ messages, onSendMessage }) {
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)
  
  const sendMessage = async () => {
    // POST /chat with message
  }
  
  const handleKeyPress = (e) => {
    if (e.key === 'Enter') sendMessage()
  }
  
  return (
    <div>
      <div style={{height: '500px', overflow: 'auto'}}>
        {messages.map(msg => <MessageBubble {...msg} />)}
        {loading && <p>Advisor is thinking...</p>}
        <div ref={messagesEndRef} />
      </div>
      <input value={input} onChange={...} onKeyPress={handleKeyPress} />
      <button onClick={sendMessage}>Send</button>
    </div>
  )
}
```

**Responsibilities**:
- Display scrollable message history (500px height)
- Style user messages (right-aligned, blue) vs assistant (left-aligned, gray)
- Show loading indicator during API call
- Auto-scroll to bottom on new messages
- Handle Enter key and Send button
- Optimistic UI updates (add user message immediately)
- POST to /chat endpoint

## Data Models

### ChatMessage (PostgreSQL)

```python
class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id: Integer (Primary Key, Auto-increment)
    role: String(50)  # "user" or "assistant"
    content: Text  # Message content
    created_at: DateTime  # Default: datetime.utcnow
```

**Validation Rules**:
- role must be "user" or "assistant"
- content must not be empty
- created_at auto-generated on insert

### ChatRequest (Pydantic Schema)

```python
class ChatRequest(BaseModel):
    message: str
```

**Validation Rules**:
- message must be non-empty string

### ChatResponse (Pydantic Schema)

```python
class ChatResponse(BaseModel):
    reply: str
```

**Validation Rules**:
- reply must be non-empty string

### UploadResponse (Pydantic Schema)

```python
class UploadResponse(BaseModel):
    message: str
    chunks_stored: int
```

**Validation Rules**:
- message must be non-empty string
- chunks_stored must be non-negative integer

### FAISS Index Structure

```python
# In-memory structure (persisted to faiss_index/)
{
    "index": FAISS IndexFlatL2,  # Vector index
    "docstore": InMemoryDocstore,  # Document storage
    "index_to_docstore_id": Dict[int, str],  # Mapping
    "embeddings": OpenAIEmbeddings  # Embedding function
}
```

**Validation Rules**:
- Index must be loaded before search operations
- Embeddings must use same model (text-embedding-ada-002)
- Index persisted after each upload

## Algorithmic Pseudocode

### Algorithm 1: PDF Upload and Embedding

```pascal
ALGORITHM upload_documents(files)
INPUT: files - List of UploadFile objects (PDFs)
OUTPUT: UploadResponse with total chunks stored

BEGIN
  total_chunks ← 0
  
  FOR each file IN files DO
    // Read file bytes
    file_bytes ← AWAIT file.read()
    
    // Extract and chunk text
    chunks ← load_pdf_and_chunk(file_bytes, file.filename)
    
    // Store in FAISS
    num_chunks ← store_chunks_in_faiss(chunks)
    total_chunks ← total_chunks + num_chunks
  END FOR
  
  RETURN UploadResponse(
    message: "Documents uploaded successfully",
    chunks_stored: total_chunks
  )
END
```

**Preconditions**:
- files is a non-empty list of valid PDF files
- OPENAI_API_KEY is set in environment
- Write permissions exist for faiss_index/ directory

**Postconditions**:
- All PDF chunks are embedded and stored in FAISS
- FAISS index is persisted to disk
- Returns total number of chunks stored

**Loop Invariants**:
- total_chunks accurately reflects chunks processed so far
- FAISS index remains valid after each file processing

### Algorithm 2: Load PDF and Chunk

```pascal
ALGORITHM load_pdf_and_chunk(file_bytes, filename)
INPUT: file_bytes - bytes, filename - string
OUTPUT: List of text chunks

BEGIN
  // Save bytes to temporary file
  temp_path ← f"temp_{filename}"
  WRITE file_bytes TO temp_path
  
  // Load PDF using PyPDFLoader
  loader ← PyPDFLoader(temp_path)
  documents ← loader.load()
  
  // Split into chunks
  text_splitter ← RecursiveCharacterTextSplitter(
    chunk_size: 500,
    chunk_overlap: 50
  )
  chunks ← text_splitter.split_documents(documents)
  
  // Clean up temporary file
  DELETE temp_path
  
  // Extract text content from Document objects
  text_chunks ← [chunk.page_content FOR chunk IN chunks]
  
  RETURN text_chunks
END
```

**Preconditions**:
- file_bytes is valid PDF data
- filename is non-empty string
- Sufficient disk space for temporary file

**Postconditions**:
- Returns list of text chunks (each ≤500 chars with 50 char overlap)
- Temporary file is deleted
- No side effects on input parameters

**Loop Invariants**:
- Each chunk maintains semantic coherence with overlap

### Algorithm 3: Store Chunks in FAISS

```pascal
ALGORITHM store_chunks_in_faiss(chunks)
INPUT: chunks - List of text strings
OUTPUT: Number of chunks stored

BEGIN
  embeddings ← OpenAIEmbeddings()
  
  // Check if index exists
  IF FAISS_INDEX_PATH exists on disk THEN
    // Load existing index
    existing_index ← FAISS.load_local(
      FAISS_INDEX_PATH,
      embeddings
    )
    
    // Create new index from chunks
    new_index ← FAISS.from_texts(chunks, embeddings)
    
    // Merge indices
    existing_index.merge_from(new_index)
    
    // Save merged index
    existing_index.save_local(FAISS_INDEX_PATH)
  ELSE
    // Create new index
    index ← FAISS.from_texts(chunks, embeddings)
    
    // Save to disk
    index.save_local(FAISS_INDEX_PATH)
  END IF
  
  RETURN LENGTH(chunks)
END
```

**Preconditions**:
- chunks is non-empty list of strings
- OPENAI_API_KEY is valid
- Write permissions for FAISS_INDEX_PATH

**Postconditions**:
- All chunks are embedded and stored in FAISS
- Index is persisted to disk
- If previous index existed, new chunks are merged
- Returns accurate count of stored chunks

**Loop Invariants**:
- N/A (no explicit loops, internal to FAISS operations)

### Algorithm 4: Search FAISS

```pascal
ALGORITHM search_faiss(query, k)
INPUT: query - string, k - integer (default 4)
OUTPUT: List of top k relevant text chunks

BEGIN
  // Check if index exists
  IF NOT FAISS_INDEX_PATH exists THEN
    RETURN empty list
  END IF
  
  // Load index
  embeddings ← OpenAIEmbeddings()
  index ← FAISS.load_local(FAISS_INDEX_PATH, embeddings)
  
  // Perform similarity search
  results ← index.similarity_search(query, k)
  
  // Extract text content
  chunks ← [doc.page_content FOR doc IN results]
  
  RETURN chunks
END
```

**Preconditions**:
- query is non-empty string
- k is positive integer
- OPENAI_API_KEY is valid

**Postconditions**:
- Returns up to k most relevant chunks
- Returns empty list if no index exists
- No modifications to index
- Results ordered by relevance (highest first)

**Loop Invariants**:
- Each extracted chunk corresponds to a valid document in results

### Algorithm 5: Chat Endpoint

```pascal
ALGORITHM chat(request, db)
INPUT: request - ChatRequest, db - Database session
OUTPUT: ChatResponse with AI reply

BEGIN
  user_message ← request.message
  
  // Fetch chat history from database
  history_records ← db.query(ChatMessage).order_by(created_at).all()
  history ← [
    {role: record.role, content: record.content}
    FOR record IN history_records
  ]
  
  // Search FAISS for relevant context
  context_chunks ← search_faiss(user_message, k=4)
  
  // Check if FAISS index exists
  IF context_chunks is empty THEN
    reply ← "Please upload policy documents first using the upload section."
  ELSE
    // Get AI response from agent
    reply ← get_agent_response(user_message, context_chunks, history)
  END IF
  
  // Save user message to database
  user_msg ← ChatMessage(role="user", content=user_message)
  db.add(user_msg)
  db.commit()
  
  // Save assistant reply to database
  assistant_msg ← ChatMessage(role="assistant", content=reply)
  db.add(assistant_msg)
  db.commit()
  
  RETURN ChatResponse(reply: reply)
END
```

**Preconditions**:
- request.message is non-empty string
- db is valid database session
- ChatMessage table exists in database

**Postconditions**:
- User message and assistant reply saved to database
- Returns valid ChatResponse
- Database session committed
- If no FAISS index, returns friendly error message

**Loop Invariants**:
- History list maintains chronological order during construction

### Algorithm 6: Get Agent Response

```pascal
ALGORITHM get_agent_response(user_message, context_chunks, history)
INPUT: user_message - string, context_chunks - List[string], history - List[Dict]
OUTPUT: AI-generated response string

BEGIN
  // Initialize LLM
  llm ← ChatOpenAI(
    model: "gpt-3.5-turbo",
    temperature: 0.7
  )
  
  // Build system prompt
  system_prompt ← """
  You are an expert insurance advisor for BrightRock.
  Use the following policy document excerpts to answer questions:
  
  {context}
  
  Guidelines:
  - Identify suitable policies based on user profile
  - Highlight key differences between policies
  - Explain premium factors
  - Cite specific document sections
  - Ask follow-up questions for clarity
  - Be conversational and helpful
  """
  
  // Format context
  context_text ← JOIN context_chunks WITH "\n\n---\n\n"
  formatted_system ← system_prompt.replace("{context}", context_text)
  
  // Build message list
  messages ← [
    {role: "system", content: formatted_system}
  ]
  
  // Add history
  FOR each msg IN history DO
    messages.append({role: msg.role, content: msg.content})
  END FOR
  
  // Add current user message
  messages.append({role: "user", content: user_message})
  
  // Invoke LLM
  response ← llm.invoke(messages)
  
  RETURN response.content
END
```

**Preconditions**:
- user_message is non-empty string
- context_chunks is list (may be empty)
- history is list of dicts with 'role' and 'content' keys
- OPENAI_API_KEY is valid

**Postconditions**:
- Returns AI-generated response string
- Response incorporates context from chunks
- Response maintains conversation continuity from history
- No side effects on input parameters

**Loop Invariants**:
- messages list maintains valid OpenAI message format throughout construction
- Each history entry is properly formatted before appending

### Algorithm 7: Frontend Send Message

```pascal
ALGORITHM sendMessage()
INPUT: None (uses component state)
OUTPUT: None (updates component state)

BEGIN
  // Validate input
  IF input is empty THEN
    RETURN
  END IF
  
  current_input ← input
  
  // Optimistic UI update
  user_msg ← {role: "user", content: current_input, created_at: NOW()}
  messages.append(user_msg)
  
  // Clear input and show loading
  input ← ""
  loading ← true
  
  TRY
    // Call API
    response ← AWAIT fetch("http://localhost:8000/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message: current_input})
    })
    
    data ← AWAIT response.json()
    
    // Add assistant response
    assistant_msg ← {
      role: "assistant",
      content: data.reply,
      created_at: NOW()
    }
    messages.append(assistant_msg)
    
  CATCH error
    // Show error message
    error_msg ← {
      role: "assistant",
      content: "Error: Could not reach server",
      created_at: NOW()
    }
    messages.append(error_msg)
  FINALLY
    loading ← false
    scrollToBottom()
  END TRY
END
```

**Preconditions**:
- input is non-empty string
- Backend server is running on localhost:8000
- messages state array exists

**Postconditions**:
- User message added to messages immediately (optimistic)
- Assistant response added after API call completes
- Input field cleared
- Loading state reset
- Chat scrolled to bottom
- Error message shown if API call fails

**Loop Invariants**:
- N/A (no explicit loops)

## Key Functions with Formal Specifications

### Function 1: upload_documents()

```python
async def upload_documents(files: List[UploadFile]) -> UploadResponse
```

**Preconditions**:
- files is non-empty list
- Each file is valid PDF format
- OPENAI_API_KEY environment variable is set
- faiss_index/ directory is writable

**Postconditions**:
- All PDF files are processed and chunked
- All chunks are embedded and stored in FAISS index
- FAISS index is persisted to disk
- Returns UploadResponse with success message and chunk count
- If error occurs, raises HTTPException with 500 status

**Loop Invariants**:
- After processing each file, FAISS index contains all chunks from processed files
- total_chunks accurately reflects sum of chunks from all processed files

### Function 2: chat()

```python
async def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse
```

**Preconditions**:
- request.message is non-empty string
- db is valid SQLAlchemy session
- chat_messages table exists in database

**Postconditions**:
- User message is saved to database with role="user"
- Assistant reply is saved to database with role="assistant"
- Returns ChatResponse with AI-generated reply
- If FAISS index doesn't exist, returns friendly error message
- Database session is committed
- If error occurs, raises HTTPException with 500 status

**Loop Invariants**:
- During history construction, all fetched messages maintain chronological order

### Function 3: load_pdf_and_chunk()

```python
def load_pdf_and_chunk(file_bytes: bytes, filename: str) -> List[str]
```

**Preconditions**:
- file_bytes contains valid PDF data
- filename is non-empty string
- Sufficient disk space for temporary file

**Postconditions**:
- Returns list of text chunks
- Each chunk is ≤500 characters
- Adjacent chunks have 50 character overlap
- Temporary file is deleted
- No modifications to input parameters

**Loop Invariants**:
- During chunk extraction, each processed chunk maintains valid text content

### Function 4: store_chunks_in_faiss()

```python
def store_chunks_in_faiss(chunks: List[str]) -> int
```

**Preconditions**:
- chunks is non-empty list of strings
- OPENAI_API_KEY is valid
- faiss_index/ directory is writable (or can be created)

**Postconditions**:
- All chunks are embedded using OpenAI embeddings
- Embeddings are stored in FAISS index
- If existing index exists, new chunks are merged
- Index is persisted to faiss_index/ directory
- Returns count of stored chunks (equals len(chunks))

**Loop Invariants**:
- N/A (embedding and indexing handled internally by FAISS)

### Function 5: search_faiss()

```python
def search_faiss(query: str, k: int = 4) -> List[str]
```

**Preconditions**:
- query is non-empty string
- k is positive integer
- OPENAI_API_KEY is valid

**Postconditions**:
- Returns list of up to k most relevant text chunks
- Results ordered by similarity (highest first)
- Returns empty list if FAISS index doesn't exist
- No modifications to FAISS index
- No side effects on input parameters

**Loop Invariants**:
- During result extraction, each chunk corresponds to valid document in search results

### Function 6: get_agent_response()

```python
def get_agent_response(
    user_message: str,
    context_chunks: List[str],
    history: List[Dict[str, str]]
) -> str
```

**Preconditions**:
- user_message is non-empty string
- context_chunks is list (may be empty)
- history is list of dicts with 'role' and 'content' keys
- OPENAI_API_KEY is valid

**Postconditions**:
- Returns AI-generated response string
- Response incorporates context from chunks
- Response maintains conversation continuity
- No modifications to input parameters
- If API call fails, raises exception

**Loop Invariants**:
- During message list construction, all entries maintain valid OpenAI format
- History entries preserve chronological order

## Example Usage

### Example 1: Upload Documents

```python
# Backend endpoint usage
files = [
    UploadFile(filename="policy_a.pdf", file=BytesIO(pdf_bytes_1)),
    UploadFile(filename="policy_b.pdf", file=BytesIO(pdf_bytes_2))
]

response = await upload_documents(files)
# Returns: UploadResponse(message="Documents uploaded successfully", chunks_stored=47)
```

```javascript
// Frontend usage
const handleUpload = async () => {
  const formData = new FormData()
  formData.append('files', file1)
  formData.append('files', file2)
  
  const response = await fetch('http://localhost:8000/upload', {
    method: 'POST',
    body: formData
  })
  
  const data = await response.json()
  setStatus(`Success! ${data.chunks_stored} chunks stored`)
}
```

### Example 2: Chat Query

```python
# Backend endpoint usage
request = ChatRequest(message="What's the difference between Policy A and Policy B for a 35-year-old?")
response = await chat(request, db)
# Returns: ChatResponse(reply="Based on the documents, Policy A offers...")
```

```javascript
// Frontend usage
const sendMessage = async () => {
  const response = await fetch('http://localhost:8000/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: input })
  })
  
  const data = await response.json()
  setMessages([...messages, 
    { role: 'user', content: input },
    { role: 'assistant', content: data.reply }
  ])
}
```

### Example 3: FAISS Search

```python
# Search for relevant chunks
query = "What are the premium factors?"
chunks = search_faiss(query, k=4)
# Returns: [
#   "Premium factors include age, health status, coverage amount...",
#   "Monthly premiums are calculated based on risk assessment...",
#   "Policy A premiums start at $50/month for ages 25-35...",
#   "Premium adjustments occur annually based on..."
# ]
```

### Example 4: Complete Workflow

```python
# 1. Upload documents
files = [policy_a_pdf, policy_b_pdf]
upload_response = await upload_documents(files)
print(f"Stored {upload_response.chunks_stored} chunks")

# 2. User asks question
user_query = "I'm 35, married with 2 kids. Which policy is better?"

# 3. Search FAISS
context = search_faiss(user_query, k=4)

# 4. Get chat history
history = db.query(ChatMessage).all()
history_list = [{"role": msg.role, "content": msg.content} for msg in history]

# 5. Get AI response
reply = get_agent_response(user_query, context, history_list)

# 6. Save to database
db.add(ChatMessage(role="user", content=user_query))
db.add(ChatMessage(role="assistant", content=reply))
db.commit()

# 7. Return to frontend
return ChatResponse(reply=reply)
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Chunk Size Constraint

*For any* extracted text from a PDF, when split into Document_Chunks, all chunks should be at most 500 characters in length.

**Validates: Requirements 1.3**

### Property 2: Document Embedding Completeness

*For any* uploaded PDF file, the number of embeddings stored in the FAISS_Index should equal the number of Document_Chunks created from that PDF.

**Validates: Requirements 1.4, 1.5, 1.8**

### Property 3: Index Merge Preservation

*For any* existing FAISS_Index and new document upload, after merging, chunks from both the original index and the new documents should be retrievable via similarity search.

**Validates: Requirements 1.6**

### Property 4: Index Persistence Round Trip

*For any* FAISS_Index stored to disk, loading the index from disk should allow retrieval of all previously stored chunks.

**Validates: Requirements 1.7**

### Property 5: Search Result Ordering

*For any* similarity search query, the returned results should be ordered by relevance with the highest similarity scores first.

**Validates: Requirements 2.3**

### Property 6: Search Result Count

*For any* similarity search query with parameter k=4, the Vector_Store_Manager should return at most 4 results (or fewer if the index contains fewer than 4 chunks).

**Validates: Requirements 2.2**

### Property 7: Context Chunk Extraction

*For any* search results returned by FAISS, each result should contain non-empty text content extracted from the document.

**Validates: Requirements 2.5**

### Property 8: Chat History Persistence

*For any* chat interaction, exactly two messages (one user message and one assistant message) should be saved to the database.

**Validates: Requirements 4.1, 4.2**

### Property 9: Message Timestamp Assignment

*For any* Chat_Message saved to the database, it should have a valid created_at timestamp that is not null.

**Validates: Requirements 4.3**

### Property 10: Chat History Ordering

*For any* retrieved chat history, messages should be ordered chronologically by their created_at timestamps in ascending order.

**Validates: Requirements 4.4, 4.5**

### Property 11: Context Incorporation

*For any* AI response generated with non-empty Context_Chunks, the response should reference or incorporate information from at least one of the provided chunks.

**Validates: Requirements 3.9**

### Property 12: System Prompt Inclusion

*For any* AI request, the message list sent to GPT-3.5-turbo should include a system prompt identifying the agent as an insurance advisor for BrightRock.

**Validates: Requirements 3.5**

### Property 13: Message List Completeness

*For any* chat request with context and history, the message list should contain the system prompt, all history messages, and the current user message in the correct order.

**Validates: Requirements 3.6**

### Property 14: Context Formatting

*For any* set of Context_Chunks, when formatted for the AI, they should be joined with "---" delimiters between chunks.

**Validates: Requirements 3.4**

### Property 15: Upload Response Accuracy

*For any* successful document upload, the returned chunks_stored count should equal the actual number of chunks created and stored.

**Validates: Requirements 1.8**

### Property 16: Invalid PDF Rejection

*For any* uploaded file that is not a valid PDF or has a corrupted format, the Backend should return an HTTP 400 error with message "Invalid PDF file".

**Validates: Requirements 1.9, 10.3**

### Property 17: Empty Message Rejection

*For any* chat request with an empty or whitespace-only message, the Backend should reject the request through Pydantic validation.

**Validates: Requirements 10.1**

### Property 18: File Extension Validation

*For any* uploaded file without a .pdf extension, the Backend should reject the upload.

**Validates: Requirements 10.2, 12.7**

### Property 19: Chat Message Role Validation

*For any* Chat_Message being saved, the role field should be validated to be either "user" or "assistant".

**Validates: Requirements 10.7**

### Property 20: Chat Message Content Validation

*For any* Chat_Message being saved, the content field should be validated to be non-empty.

**Validates: Requirements 10.8**

### Property 21: Temporary File Cleanup

*For any* uploaded PDF file, after processing completes (successfully or with error), the temporary file should be deleted from disk.

**Validates: Requirements 12.4**

### Property 22: API Key Security

*For any* log output, error message, or API response, the OPENAI_API_KEY should never be included in the output.

**Validates: Requirements 12.1**

### Property 23: File Size Limit Enforcement

*For any* uploaded file larger than 10MB, the Backend should reject the upload.

**Validates: Requirements 12.6**

### Property 24: SQL Injection Prevention

*For any* malicious input containing SQL injection attempts, the SQLAlchemy ORM should prevent the injection from executing arbitrary SQL.

**Validates: Requirements 12.2**

### Property 25: Input Validation Before Processing

*For any* user input (chat message or file upload), Pydantic validation should occur before any business logic processing.

**Validates: Requirements 12.3**

### Property 26: Transaction Rollback on Error

*For any* database operation that fails, the Database_Manager should rollback the transaction to maintain data consistency.

**Validates: Requirements 10.5**

### Property 27: Optimistic UI Update

*For any* message submission in the Chat_Component, the user message should appear in the UI immediately before the API response is received.

**Validates: Requirements 6.10**

### Property 28: Input Field Clearing

*For any* message submission in the Chat_Component, the input field should be cleared after submission.

**Validates: Requirements 6.11**

### Property 29: Auto-Scroll Behavior

*For any* new message added to the chat display, the Chat_Component should automatically scroll to show the most recent message.

**Validates: Requirements 6.15**

### Property 30: API Response Schema Validation

*For any* successful /upload request, the response should contain both "message" (string) and "chunks_stored" (integer) fields.

**Validates: Requirements 8.2**

### Property 31: Chat Response Schema Validation

*For any* successful /chat request, the response should contain a "reply" field with a non-empty string value.

**Validates: Requirements 8.4**

### Property 32: History Response Schema Validation

*For any* successful /history request, the response should be an array where each element contains "role", "content", and "created_at" fields.

**Validates: Requirements 8.6**

### Property 33: CORS Header Presence

*For any* request from localhost:5173, the Backend response should include appropriate CORS headers allowing the request.

**Validates: Requirements 8.7**

### Property 34: Error Status Code Correctness

*For any* endpoint error, the Backend should return HTTP 400 for client errors (invalid input) and HTTP 500 for server errors (internal failures).

**Validates: Requirements 8.8**

### Property 35: Frontend History Loading

*For any* Frontend initialization, a GET request to /history should be made to load previous chat messages.

**Validates: Requirements 7.4**

### Property 36: State Population from History

*For any* successful history fetch, the Frontend should populate the messages state with all retrieved messages.

**Validates: Requirements 7.5**

## Error Handling

### Error Scenario 1: Invalid PDF Upload

**Condition**: User uploads non-PDF file or corrupted PDF
**Response**: 
- PyPDFLoader raises exception
- Catch exception in upload_documents()
- Return HTTPException(status_code=400, detail="Invalid PDF file")
**Recovery**: User notified to upload valid PDF files

### Error Scenario 2: OpenAI API Key Missing

**Condition**: OPENAI_API_KEY not set in environment
**Response**:
- OpenAIEmbeddings initialization fails
- Catch exception at startup
- Log error message
- Return HTTPException(status_code=500, detail="OpenAI API key not configured")
**Recovery**: Admin sets API key and restarts server

### Error Scenario 3: Database Connection Failure

**Condition**: PostgreSQL server unreachable or DATABASE_URL invalid
**Response**:
- SQLAlchemy engine creation fails
- Catch exception at startup
- Log error with connection details
- Application fails to start with clear error message
**Recovery**: Admin fixes database configuration and restarts

### Error Scenario 4: FAISS Index Not Found

**Condition**: User sends chat query before uploading documents
**Response**:
- search_faiss() returns empty list
- chat() detects empty context
- Returns friendly message: "Please upload policy documents first"
**Recovery**: User uploads documents via UploadDocs component

### Error Scenario 5: OpenAI API Rate Limit

**Condition**: Too many requests to OpenAI API
**Response**:
- OpenAI API returns 429 status
- LangChain raises RateLimitError
- Catch exception in get_agent_response()
- Return error message: "Service temporarily busy, please try again"
**Recovery**: User retries after brief delay

### Error Scenario 6: Network Failure (Frontend)

**Condition**: Backend server unreachable from frontend
**Response**:
- fetch() throws network error
- Catch in try-catch block
- Display error message in chat: "Error: Could not reach server"
**Recovery**: User checks backend server status and retries

## Testing Strategy

### Unit Testing Approach

**Backend Unit Tests** (pytest):
- test_load_pdf_and_chunk(): Verify PDF parsing and chunking logic
- test_store_chunks_in_faiss(): Verify FAISS index creation and merging
- test_search_faiss(): Verify similarity search returns relevant results
- test_get_agent_response(): Mock OpenAI API, verify message formatting
- test_chat_endpoint(): Mock database and FAISS, verify flow
- test_upload_endpoint(): Mock file upload, verify chunk storage

**Coverage Goals**: 80%+ line coverage for all backend modules

**Mocking Strategy**:
- Mock OpenAI API calls to avoid costs and rate limits
- Mock database with in-memory SQLite for fast tests
- Mock file I/O for PDF operations

### Property-Based Testing Approach

**Property Test Library**: Hypothesis (Python)

**Property Tests**:

1. **Chunk Size Property**:
```python
@given(st.text(min_size=1000))
def test_chunk_size_property(text):
    # All chunks should be ≤500 chars
    chunks = split_text(text, chunk_size=500, overlap=50)
    assert all(len(chunk) <= 500 for chunk in chunks)
```

2. **FAISS Retrieval Property**:
```python
@given(st.lists(st.text(min_size=10), min_size=5))
def test_faiss_retrieval_property(chunks):
    # Stored chunks should be retrievable
    store_chunks_in_faiss(chunks)
    for chunk in chunks:
        results = search_faiss(chunk[:20], k=5)
        assert any(chunk in r for r in results)
```

3. **Message Persistence Property**:
```python
@given(st.text(min_size=1))
def test_message_persistence_property(message):
    # Every chat message should be saved
    initial_count = db.query(ChatMessage).count()
    chat(ChatRequest(message=message), db)
    assert db.query(ChatMessage).count() == initial_count + 2
```

### Integration Testing Approach

**Integration Tests**:
- test_full_upload_flow(): Upload PDF → verify FAISS index → verify chunks
- test_full_chat_flow(): Upload docs → send query → verify response → check DB
- test_history_continuity(): Multiple chat turns → verify history maintained
- test_index_persistence(): Upload → restart server → verify search works

**Test Environment**:
- Separate test database (PostgreSQL or SQLite)
- Temporary FAISS index directory
- Mock OpenAI API or use test API key with low rate limits

## Performance Considerations

### PDF Processing Performance
- **Constraint**: Large PDFs (>100 pages) may take 10-30 seconds to process
- **Optimization**: Process files asynchronously, show progress indicator
- **Trade-off**: Chunk size 500 balances context vs. search precision

### FAISS Search Performance
- **Constraint**: Search time increases with index size
- **Current**: IndexFlatL2 provides exact search (slower but accurate)
- **Optimization**: For >10,000 chunks, consider IndexIVFFlat for approximate search
- **Expected**: <100ms search time for indexes up to 5,000 chunks

### OpenAI API Latency
- **Constraint**: GPT-3.5-turbo responses take 2-5 seconds
- **Mitigation**: Show "Advisor is thinking..." loading indicator
- **Cost**: ~$0.002 per chat interaction (embeddings + completion)

### Database Query Performance
- **Constraint**: Chat history grows over time
- **Optimization**: Add index on created_at column for ordering
- **Consideration**: Implement pagination if history exceeds 1,000 messages

### Frontend Rendering Performance
- **Constraint**: Large message history may slow rendering
- **Optimization**: Virtualize message list for >100 messages
- **Current**: Acceptable for <500 messages

## Security Considerations

### API Key Protection
- **Threat**: Exposed OPENAI_API_KEY in code or version control
- **Mitigation**: 
  - Store in .env file (gitignored)
  - Use os.getenv() to load
  - Never log or expose in responses
  - Provide .env.example without real keys

### SQL Injection Prevention
- **Threat**: Malicious input in chat messages
- **Mitigation**:
  - Use SQLAlchemy ORM (parameterized queries)
  - Pydantic validation on all inputs
  - No raw SQL queries

### File Upload Security
- **Threat**: Malicious file uploads (non-PDF, oversized, malware)
- **Mitigation**:
  - Validate file extension (.pdf only)
  - Limit file size (e.g., 10MB max)
  - Process in isolated temporary directory
  - Delete temp files immediately after processing
  - Consider virus scanning for production

### CORS Configuration
- **Threat**: Unauthorized frontend access
- **Mitigation**:
  - Restrict CORS to localhost:5173 in development
  - Update to specific domain in production
  - Never use allow_origins=["*"] in production

### Data Privacy
- **Threat**: Sensitive insurance data in chat history
- **Mitigation**:
  - Implement user authentication (future enhancement)
  - Encrypt database at rest
  - Add data retention policies
  - Comply with GDPR/CCPA if applicable

### Rate Limiting
- **Threat**: API abuse or DoS attacks
- **Mitigation**:
  - Implement rate limiting on endpoints (future enhancement)
  - Monitor OpenAI API usage
  - Set spending limits on OpenAI account

## Dependencies

### Backend Dependencies

```
fastapi==0.104.1          # Web framework
uvicorn==0.24.0           # ASGI server
langchain==0.1.0          # LLM orchestration
langchain-openai==0.0.2   # OpenAI integration
langchain-community==0.0.10  # Community integrations
faiss-cpu==1.7.4          # Vector similarity search
openai==1.3.0             # OpenAI API client
pypdf==3.17.0             # PDF parsing
psycopg2-binary==2.9.9    # PostgreSQL adapter
sqlalchemy==2.0.23        # ORM
python-dotenv==1.0.0      # Environment variables
python-multipart==0.0.6   # File upload support
```

### Frontend Dependencies

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0"
  }
}
```

### External Services

- **OpenAI API**: GPT-3.5-turbo for chat, text-embedding-ada-002 for embeddings
- **PostgreSQL**: Version 12+ for chat history storage

### System Requirements

- **Python**: 3.9+
- **Node.js**: 18+
- **PostgreSQL**: 12+
- **OS**: Windows (specified), but cross-platform compatible
- **Disk Space**: ~500MB for dependencies, variable for FAISS index
- **RAM**: 2GB minimum, 4GB recommended for large documents
