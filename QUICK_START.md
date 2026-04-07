# Quick Start Commands

Copy and paste these commands to get started quickly.

## Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 12+
- OpenAI API Key

## Backend Setup (Terminal 1)

### Option A: Using Windows Installation Script (Recommended)
```bash
# Navigate to backend
cd backend

# Run Windows installation script
# For Command Prompt:
install_windows.bat

# OR for PowerShell:
# .\install_windows.ps1
```

### Option B: Manual Installation
```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Edit .env file (use Notepad)
notepad .env
```

**In .env file, set (choose ONE option):**

**Option 1: OpenRouter (recommended - free models available)**
```env
OPENROUTER_API_KEY=sk-or-v1-your-openrouter-key-here
OPENROUTER_MODEL=mistralai/mistral-7b-instruct
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/policyadvisor
```

**Option 2: Direct OpenAI**
```env
OPENAI_API_KEY=sk-your-actual-key-here
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/policyadvisor
```

**Create PostgreSQL database:**
```bash
# Open psql
psql -U postgres

# In psql, run:
CREATE DATABASE policyadvisor;
\q
```

**Start backend:**
```bash
python main.py
```

**Verify:** Open http://localhost:8000 in browser

## Frontend Setup (Terminal 2)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

**Verify:** Browser should open to http://localhost:5173

## Test the Application

1. Upload a PDF document (left panel)
2. Type a question in chat (right panel)
3. Get AI response

## Stop the Application

**Terminal 1 (Backend):**
```
Ctrl+C
deactivate
```

**Terminal 2 (Frontend):**
```
Ctrl+C
```

## Restart Later

**Terminal 1:**
```bash
cd backend
venv\Scripts\activate
python main.py
```

**Terminal 2:**
```bash
cd frontend
npm run dev
```

## Troubleshooting

**Backend won't start:**
```bash
# Check Python version
python --version

# Reinstall dependencies
pip install -r requirements.txt

# Check .env file exists
dir .env

# If NumPy compilation error on Windows:
# 1. Try: pip install numpy==1.24.4
# 2. Or run: install_windows.bat
```

**Frontend won't start:**
```bash
# Check Node version
node --version

# Reinstall dependencies
npm install

# Clear cache
npm cache clean --force
npm install
```

**Database connection error:**
```bash
# Check PostgreSQL is running
psql -U postgres -c "SELECT version();"

# Verify database exists
psql -U postgres -c "\l"

# Recreate database if needed
psql -U postgres -c "DROP DATABASE IF EXISTS policyadvisor;"
psql -U postgres -c "CREATE DATABASE policyadvisor;"
```

## Useful Commands

**Check if backend is running:**
```bash
curl http://localhost:8000
```

**Check if frontend is running:**
```bash
curl http://localhost:5173
```

**View backend logs:**
- Look at Terminal 1 where backend is running

**View frontend logs:**
- Look at Terminal 2 where frontend is running
- Or open browser console (F12)

**Reset FAISS index:**
```bash
cd backend
rmdir /s /q faiss_index
```

**Reset chat history:**
```sql
psql -U postgres -d policyadvisor
DELETE FROM chat_messages;
\q
```

**View chat history:**
```sql
psql -U postgres -d policyadvisor
SELECT * FROM chat_messages ORDER BY created_at;
\q
```

## File Structure Check

Your project should look like this:

```
policy-advisor/
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── vector_store.py
│   ├── requirements.txt
│   ├── .env              ← You create this
│   ├── .env.example
│   └── venv/             ← Created by python -m venv venv
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── components/
│   │       ├── Chat.jsx
│   │       └── UploadDocs.jsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── node_modules/     ← Created by npm install
│
├── faiss_index/          ← Created when you upload PDFs
├── README.md
├── HOW_IT_WORKS.md
├── SETUP_GUIDE.md
├── DATABASE_VS_FAISS.md
└── QUICK_START.md
```

## Success Indicators

✅ Backend running: Terminal shows "Uvicorn running on http://0.0.0.0:8000"
✅ Frontend running: Terminal shows "Local: http://localhost:5173/"
✅ Database connected: No errors in backend terminal
✅ Upload works: Success message after uploading PDF
✅ Chat works: AI responds to your messages
✅ History persists: Refresh page and see previous messages

## Common Mistakes

❌ Forgot to activate venv → Run `venv\Scripts\activate`
❌ No .env file → Run `copy .env.example .env` and edit it
❌ Wrong DATABASE_URL → Check PostgreSQL password
❌ Backend not running → Frontend can't connect
❌ No PDFs uploaded → Chat says "Please upload documents first"

## Getting Help

1. Check error messages in terminal
2. Read SETUP_GUIDE.md for detailed instructions
3. Read HOW_IT_WORKS.md to understand the system
4. Check that all prerequisites are installed
5. Verify .env file is configured correctly

## Next Steps

Once everything works:
- Read HOW_IT_WORKS.md to understand the architecture
- Read DATABASE_VS_FAISS.md to understand data storage
- Try uploading real insurance policy PDFs
- Experiment with different questions
- Check API docs at http://localhost:8000/docs
