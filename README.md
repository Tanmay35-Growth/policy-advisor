# Policy Advisor Chatbot

An AI-powered insurance policy comparison and recommendation system built with React, FastAPI, FAISS, and LangChain.

## 🎯 What This Project Does

This is a full-stack learning project that demonstrates:
- **Document Processing**: Upload insurance policy PDFs and extract text
- **Vector Embeddings**: Convert text to numerical representations using OpenAI
- **Semantic Search**: Find relevant policy information using FAISS vector database
- **AI Agents**: Generate intelligent recommendations using GPT-3.5-turbo with LangChain
- **RAG (Retrieval-Augmented Generation)**: Ground AI responses in actual policy documents

### How It Works

1. **Upload Phase**: User uploads 1-2 insurance policy PDF files
   - PDFs are split into 500-character chunks with 50-character overlap
   - Each chunk is converted to a 1536-dimensional vector embedding
   - Embeddings are stored in FAISS vector database and persisted to disk

2. **Chat Phase**: User asks questions about policies
   - Question is converted to an embedding
   - FAISS finds the 4 most similar document chunks (semantic search)
   - Relevant chunks are passed as context to GPT-3.5-turbo
   - AI analyzes the context and generates a personalized recommendation

### Example Scenario

**Uploaded Documents:**
- `Term_Plan_A.pdf` contains: "Premium for smokers: $200/month, diabetic applicants require medical exam"
- `Term_Plan_B.pdf` contains: "Premium for non-smokers: $100/month, no coverage for pre-existing conditions"

**User Question:** "I'm a smoker with diabetes, which plan suits me?"

**System Process:**
1. Converts question to embedding
2. FAISS retrieves relevant chunks mentioning "smokers" and "diabetes"
3. AI reads the chunks and recommends Term Plan A (covers diabetics, though at higher premium)

## 🏗️ Architecture

```
┌─────────────────┐
│  React Frontend │
│   (Port 5173)   │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│  FastAPI Backend│
│   (Port 8000)   │
└────┬───┬───┬────┘
     │   │   │
     │   │   └──────────┐
     │   │              │
     ▼   ▼              ▼
┌─────┐ ┌──────┐  ┌──────────┐
│ DB  │ │FAISS │  │ OpenAI   │
│     │ │Index │  │ API      │
└─────┘ └──────┘  └──────────┘
```

## 📋 Prerequisites

- **Python 3.9+**
- **Node.js 18+**
- **PostgreSQL 12+**
- **OpenAI API Key** (get from https://platform.openai.com/api-keys)

## 🚀 Setup Instructions (Windows)

### 1. Clone or Download the Project

```bash
cd Desktop
# If you have the project files, navigate to the project directory
cd policy-advisor
```

### 2. Backend Setup

#### Create Python Virtual Environment

```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

#### Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `langchain` - LLM orchestration
- `langchain-openai` - OpenAI integration
- `langchain-community` - Community integrations (PyPDFLoader, FAISS)
- `faiss-cpu` - Vector similarity search
- `openai` - OpenAI API client
- `pypdf` - PDF parsing
- `psycopg2-binary` - PostgreSQL adapter
- `sqlalchemy` - ORM for database
- `python-dotenv` - Environment variable management
- `python-multipart` - File upload support

#### Create PostgreSQL Database

Open PostgreSQL command line (psql) or pgAdmin and run:

```sql
CREATE DATABASE policyadvisor;
```

Or using command line:

```bash
psql -U postgres
CREATE DATABASE policyadvisor;
\q
```

#### Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
copy .env.example .env
```

Edit `.env` and fill in your credentials:

```env
OPENAI_API_KEY=sk-your-actual-openai-key-here
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/policyadvisor
```

**Important:**
- Replace `sk-your-actual-openai-key-here` with your real OpenAI API key
- Replace `yourpassword` with your PostgreSQL password
- If PostgreSQL is on a different host/port, update accordingly

#### Start the Backend Server

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload
```

You should see:
```
✓ Database tables initialized
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**Verify backend is running:**
- Open browser to http://localhost:8000
- You should see: `{"status": "running", "message": "Policy Advisor Chatbot API is running..."}`
- Visit http://localhost:8000/docs for interactive API documentation

### 3. Frontend Setup

Open a **new terminal window** (keep backend running):

```bash
cd frontend
```

#### Install Node Dependencies

```bash
npm install
```

This installs:
- `react` - UI library
- `react-dom` - React DOM rendering
- `vite` - Fast build tool and dev server
- `@vitejs/plugin-react` - Vite plugin for React

#### Start the Frontend Dev Server

```bash
npm run dev
```

You should see:
```
  VITE v5.0.0  ready in 500 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

The browser should automatically open to http://localhost:5173

## 🧪 Testing the Application

### End-to-End Test

1. **Upload Documents**
   - On the left panel, click "Choose File" for Policy Document 1
   - Select any PDF file (for testing, any text PDF works)
   - Optionally select a second PDF for Policy Document 2
   - Click "Upload Documents"
   - Wait for success message: "✓ Success! X document chunks indexed"

2. **Ask Questions**
   - In the chat on the right, type: "I am a 40 year old smoker with 2 dependents, which policy suits me better?"
   - Press Enter or click Send
   - Wait for AI response (2-5 seconds)
   - The AI will analyze the uploaded documents and provide a recommendation

3. **Follow-up Questions**
   - Type: "What are the premium differences for a non-smoker?"
   - The AI maintains conversation context and references previous messages

4. **Test History Persistence**
   - Refresh the page (F5)
   - Your conversation history should reload automatically

### Sample Test PDFs

For testing, you can create simple text PDFs with policy information:

**Policy_A.pdf:**
```
Term Life Insurance Policy A

Coverage: $500,000
Premium (Non-smoker): $100/month
Premium (Smoker): $200/month
Age Range: 25-60 years
Medical Exam: Required for applicants with pre-existing conditions
Coverage includes: Death benefit, terminal illness benefit
```

**Policy_B.pdf:**
```
Health Insurance Policy B

Coverage: Medical expenses up to $1,000,000
Premium (Non-smoker): $150/month
Premium (Smoker): $250/month
Age Range: 18-65 years
Pre-existing Conditions: Not covered in first year
Coverage includes: Hospitalization, surgery, medication
```

## 📁 Project Structure

```
policy-advisor/
├── backend/
│   ├── main.py              # FastAPI app with endpoints
│   ├── agent.py             # LangChain AI agent
│   ├── database.py          # SQLAlchemy database config
│   ├── models.py            # Database models
│   ├── schemas.py           # Pydantic validation schemas
│   ├── vector_store.py      # FAISS vector operations
│   ├── requirements.txt     # Python dependencies
│   ├── .env                 # Environment variables (create this)
│   └── .env.example         # Environment template
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Root component
│   │   ├── main.jsx         # Entry point
│   │   └── components/
│   │       ├── Chat.jsx     # Chat interface
│   │       └── UploadDocs.jsx  # Upload interface
│   ├── index.html           # HTML template
│   ├── package.json         # Node dependencies
│   └── vite.config.js       # Vite configuration
│
├── faiss_index/             # FAISS vector database (auto-created)
├── .gitignore
└── README.md
```

## 🔑 Understanding Key Concepts

### What is an Embedding?

Think of an embedding as "coordinates" for text meaning:
- Similar texts get similar coordinates (close together in vector space)
- Different texts get different coordinates (far apart)
- Example: "health insurance" and "medical coverage" would be close together
- Embeddings are 1536-dimensional vectors (arrays of 1536 numbers)

### What is a Vector Store (FAISS)?

FAISS is like a super-fast search engine for embeddings:
- Stores millions of vectors and finds similar ones in milliseconds
- Uses mathematical distance (cosine similarity) to measure similarity
- Much faster than comparing text directly

### Why Chunk Documents?

Large documents can't fit into the AI's context window (limited memory):
- Breaking into 500-character chunks keeps them processable
- 50-character overlap prevents cutting mid-sentence
- Allows precise retrieval of only relevant sections

### How Similarity Search Works

1. Convert user question to embedding: `[0.23, -0.45, 0.67, ...]`
2. Compare with all document embeddings using distance formula
3. Return the k closest matches (smallest distances = most similar)
4. These matches become context for the AI

### RAG (Retrieval-Augmented Generation)

Traditional AI: Relies only on training data (can hallucinate)
RAG: Retrieves relevant documents first, then generates response based on them
- **Retrieval**: Get relevant chunks from FAISS
- **Augmented**: Add chunks as context to prompt
- **Generation**: AI generates response grounded in real documents

## 🔧 Troubleshooting

### Backend won't start

**Error: "OPENAI_API_KEY not set"**
- Solution: Create `.env` file in `backend/` directory with your API key

**Error: "could not connect to server"**
- Solution: Make sure PostgreSQL is running
- Check DATABASE_URL in `.env` matches your PostgreSQL credentials

**Error: "ModuleNotFoundError"**
- Solution: Activate virtual environment and run `pip install -r requirements.txt`

### Frontend won't start

**Error: "Cannot find module"**
- Solution: Run `npm install` in `frontend/` directory

**Error: "Port 5173 already in use"**
- Solution: Kill the process using port 5173 or change port in `vite.config.js`

### Upload fails

**Error: "Invalid PDF file"**
- Solution: Ensure file is a valid PDF (not corrupted)
- Try a different PDF file

**Error: "File too large"**
- Solution: File must be under 10MB
- Split large PDFs or compress them

### Chat returns "Please upload policy documents first"

- Solution: Upload at least one PDF document before chatting
- Check that upload succeeded (look for success message)
- Verify `faiss_index/` directory was created in backend folder

### AI responses are slow

- Normal: GPT-3.5-turbo responses take 2-5 seconds
- Check your internet connection
- Verify OpenAI API key is valid and has credits

## 💰 Cost Considerations

**OpenAI API Costs (approximate):**
- Embeddings (text-embedding-ada-002): $0.0001 per 1K tokens
- Chat (GPT-3.5-turbo): $0.002 per 1K tokens

**Example costs:**
- Upload 2 PDFs (50 pages total): ~$0.05
- 10 chat interactions: ~$0.02
- **Total for testing: < $0.10**

## 🎓 Learning Resources

- **LangChain Docs**: https://python.langchain.com/docs/get_started/introduction
- **FAISS Tutorial**: https://github.com/facebookresearch/faiss/wiki
- **OpenAI API**: https://platform.openai.com/docs/introduction
- **FastAPI Tutorial**: https://fastapi.tiangolo.com/tutorial/
- **React Docs**: https://react.dev/learn

## 📝 Next Steps / Enhancements

- [ ] Add user authentication
- [ ] Support more document formats (DOCX, TXT)
- [ ] Implement conversation memory (remember user profile across sessions)
- [ ] Add document management (view/delete uploaded documents)
- [ ] Deploy to cloud (Heroku, AWS, or Vercel)
- [ ] Add unit tests and integration tests
- [ ] Implement rate limiting
- [ ] Add document metadata (filename, upload date)
- [ ] Support multiple users with separate FAISS indices

## 📄 License

This is a learning project. Feel free to use and modify as needed.

## 🤝 Contributing

This is a learning project, but suggestions and improvements are welcome!

## ❓ Questions?

If you encounter issues:
1. Check the troubleshooting section above
2. Verify all prerequisites are installed
3. Check that both backend and frontend are running
4. Look at terminal output for error messages
5. Verify `.env` file is configured correctly

---

**Happy Learning! 🚀**
