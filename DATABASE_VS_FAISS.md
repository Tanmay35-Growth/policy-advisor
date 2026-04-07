# Understanding Database vs FAISS in Policy Advisor Chatbot

This document clarifies the roles of PostgreSQL (traditional database) and FAISS (vector database) in the system.

## Two Different Storage Systems

The application uses **two separate storage systems** for different purposes:

### 1. PostgreSQL Database (Traditional Database)
**Purpose:** Store conversation history

**What it stores:**
- Chat messages (user questions and AI responses)
- Message metadata (role, timestamp)

**Why we use it:**
- Persistent storage of conversations
- Easy to query chronologically
- Supports transactions (ACID properties)
- Good for structured data

**Example data:**
```sql
SELECT * FROM chat_messages;

id | role      | content                                    | created_at
---+-----------+--------------------------------------------+-------------------
1  | user      | I'm a 40-year-old smoker with diabetes    | 2024-01-15 10:30:00
2  | assistant | Based on the policies, I recommend Plan A | 2024-01-15 10:30:05
3  | user      | What if I quit smoking?                   | 2024-01-15 10:31:00
4  | assistant | Your premium would drop to $150/month     | 2024-01-15 10:31:04
```

### 2. FAISS Vector Database
**Purpose:** Store and search document embeddings

**What it stores:**
- Document chunks (text segments from PDFs)
- Vector embeddings (1536-dimensional arrays)
- Mapping between vectors and original text

**Why we use it:**
- Fast similarity search (finds similar text)
- Handles high-dimensional vectors efficiently
- Optimized for semantic search
- Can search millions of vectors in milliseconds

**Example data (conceptual):**
```
Chunk ID | Original Text                              | Embedding Vector
---------+--------------------------------------------+------------------
1        | "Plan A accepts diabetes, premium $250"   | [0.23, -0.45, ...]
2        | "Plan B excludes pre-existing conditions" | [0.15, -0.34, ...]
3        | "Smoker premium: $200/month"              | [0.18, -0.29, ...]
```

## How They Work Together

### Complete Flow Example

**User asks:** "I have diabetes and smoke. Which plan is best?"

#### Step 1: FAISS Search (Find Relevant Information)
```
1. Convert question to embedding: [0.21, -0.38, 0.67, ...]
2. FAISS searches its index for similar embeddings
3. Returns top 4 most relevant document chunks:
   - "Plan A accepts diabetes, premium $250/month"
   - "Plan B excludes pre-existing conditions"
   - "Smoker surcharge applies to all plans"
   - "Medical exam required for Plan A"
```

#### Step 2: PostgreSQL Query (Get Conversation History)
```sql
SELECT role, content FROM chat_messages 
ORDER BY created_at 
LIMIT 10;

-- Returns previous conversation for context
```

#### Step 3: AI Generation
```
AI receives:
- Context from FAISS (relevant policy info)
- History from PostgreSQL (previous conversation)
- Current question

AI generates response based on all this information
```

#### Step 4: PostgreSQL Insert (Save Conversation)
```sql
-- Save user message
INSERT INTO chat_messages (role, content, created_at)
VALUES ('user', 'I have diabetes and smoke...', NOW());

-- Save AI response
INSERT INTO chat_messages (role, content, created_at)
VALUES ('assistant', 'Based on the policies...', NOW());
```

## Visual Comparison

```
┌─────────────────────────────────────────────────────────────┐
│                    USER ASKS QUESTION                        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
              ┌───────────────────────────────┐
              │   What information do we need? │
              └───────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
                ▼                           ▼
    ┌──────────────────┐        ┌──────────────────┐
    │  FAISS SEARCH    │        │ POSTGRESQL QUERY │
    │                  │        │                  │
    │ "Find relevant   │        │ "Get previous    │
    │  policy info"    │        │  conversation"   │
    │                  │        │                  │
    │ Returns:         │        │ Returns:         │
    │ - Policy chunks  │        │ - Chat history   │
    │ - Coverage info  │        │ - User profile   │
    │ - Premium rates  │        │ - Past questions │
    └──────────────────┘        └──────────────────┘
                │                           │
                └─────────────┬─────────────┘
                              ▼
                    ┌──────────────────┐
                    │   AI GENERATES   │
                    │    RESPONSE      │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ POSTGRESQL SAVE  │
                    │                  │
                    │ Save both:       │
                    │ - User message   │
                    │ - AI response    │
                    └──────────────────┘
```

## Key Differences

| Aspect | PostgreSQL | FAISS |
|--------|-----------|-------|
| **Data Type** | Structured (rows/columns) | Vectors (arrays of numbers) |
| **Query Type** | SQL (exact matches) | Similarity search (approximate) |
| **Use Case** | Store conversation history | Find relevant documents |
| **Search Method** | WHERE clauses, indexes | Vector distance calculation |
| **Speed** | Fast for exact queries | Ultra-fast for similarity |
| **Storage** | Disk (persistent) | Disk + Memory (loaded on demand) |
| **Updates** | Easy (UPDATE, DELETE) | Rebuild index for changes |

## Why Not Just Use One?

### Why Not Just PostgreSQL?

**Problem:** PostgreSQL can't do semantic search efficiently.

```sql
-- ❌ This doesn't work well
SELECT * FROM policies 
WHERE content LIKE '%diabetes%';

-- Problems:
-- 1. Misses synonyms ("diabetic condition", "blood sugar disease")
-- 2. No ranking by relevance
-- 3. Slow for large documents
-- 4. Can't understand context
```

### Why Not Just FAISS?

**Problem:** FAISS can't store structured conversation data efficiently.

```
❌ FAISS is not designed for:
- Storing chat history with timestamps
- Querying by date/time
- Updating individual messages
- Complex queries (JOIN, GROUP BY, etc.)
```

## Real-World Analogy

Think of it like a library:

**PostgreSQL = Checkout Desk**
- Keeps records of who borrowed what and when
- Tracks conversation history
- Organized by time and user

**FAISS = Smart Search System**
- Finds books similar to what you're looking for
- Understands meaning, not just keywords
- Returns most relevant results quickly

When you ask a librarian (AI) for help:
1. They check your borrowing history (PostgreSQL)
2. They search for relevant books (FAISS)
3. They give you personalized recommendations (AI)
4. They record the interaction (PostgreSQL)

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      PDF UPLOAD FLOW                         │
└─────────────────────────────────────────────────────────────┘

PDF File
   │
   ▼
Extract Text
   │
   ▼
Split into Chunks
   │
   ▼
Generate Embeddings (OpenAI API)
   │
   ▼
Store in FAISS Index ──────► Saved to disk: faiss_index/
   │
   │ (PostgreSQL NOT involved in document storage)
   │
   ▼
Return success message


┌─────────────────────────────────────────────────────────────┐
│                      CHAT FLOW                               │
└─────────────────────────────────────────────────────────────┘

User Question
   │
   ├──────────────────────┬──────────────────────┐
   │                      │                      │
   ▼                      ▼                      ▼
PostgreSQL:          FAISS:              OpenAI:
Get chat history     Search for          Convert question
(last 10 messages)   relevant chunks     to embedding
   │                      │                      │
   └──────────────────────┴──────────────────────┘
                          │
                          ▼
                    AI Generates Response
                    (using context + history)
                          │
                          ▼
                    PostgreSQL:
                    Save user message
                    Save AI response
                          │
                          ▼
                    Return to user
```

## Storage Locations

### PostgreSQL
```
Location: PostgreSQL server (default: localhost:5432)
Database: policyadvisor
Table: chat_messages

Access:
psql -U postgres -d policyadvisor
SELECT * FROM chat_messages;
```

### FAISS
```
Location: backend/faiss_index/ directory
Files:
- index.faiss (vector index)
- index.pkl (metadata and mappings)

Access:
- Loaded programmatically via Python
- Not human-readable (binary format)
```

## Common Questions

### Q: Can I see the FAISS data?

**A:** Not directly. FAISS stores data in binary format optimized for fast search. You can query it programmatically:

```python
from vector_store import search_faiss

# Search for chunks about diabetes
results = search_faiss("diabetes", k=5)
for chunk in results:
    print(chunk)
```

### Q: What happens if I delete the FAISS index?

**A:** 
- Chat history remains in PostgreSQL (conversations are safe)
- Document search stops working
- Users get message: "Please upload policy documents first"
- Solution: Re-upload PDF documents to rebuild index

### Q: What happens if I delete the PostgreSQL database?

**A:**
- FAISS index remains (document search still works)
- All chat history is lost
- Users start with empty conversation
- Solution: Recreate database and start fresh

### Q: Can I backup the data?

**A:** Yes, backup both:

```bash
# Backup PostgreSQL
pg_dump -U postgres policyadvisor > backup.sql

# Backup FAISS
# Just copy the entire faiss_index/ folder
xcopy faiss_index faiss_index_backup /E /I
```

### Q: How much storage does each use?

**A:**

**PostgreSQL:**
- ~1 KB per message
- 1000 messages ≈ 1 MB
- Very small

**FAISS:**
- ~6 KB per chunk (1536 floats × 4 bytes)
- 1000 chunks ≈ 6 MB
- Grows with document size

## Performance Characteristics

### PostgreSQL Queries
```
Chat history query: ~10ms
Insert message: ~5ms
Bottleneck: Network latency, not database
```

### FAISS Searches
```
Search 1,000 chunks: ~10ms
Search 10,000 chunks: ~50ms
Search 100,000 chunks: ~200ms
Bottleneck: Vector dimensionality and index size
```

## Summary

**PostgreSQL:**
- Stores **conversation history**
- Provides **context** from previous messages
- Enables **chat continuity**

**FAISS:**
- Stores **document knowledge**
- Provides **relevant policy information**
- Enables **semantic search**

**Together:**
- PostgreSQL remembers **what you said**
- FAISS knows **what the policies say**
- AI combines both to give **personalized recommendations**

The magic happens when these three components work together:
1. FAISS finds relevant policy information
2. PostgreSQL provides conversation context
3. AI synthesizes both into intelligent responses

This architecture is called **RAG (Retrieval-Augmented Generation)** and is the foundation of modern AI applications that need to work with custom knowledge bases.
