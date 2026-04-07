# Installing Required Libraries and Frameworks

This guide explains how to install all necessary libraries for the Policy Advisor Chatbot.

## Overview

The project uses:
- **Python libraries**: FastAPI, LangChain, FAISS, OpenAI, etc.
- **Node.js packages**: React, Vite
- **Database**: PostgreSQL

## Step 1: Install Python (if not installed)

### Check if Python is installed:
```bash
python --version
```

If you see `Python 3.9.x` or higher, you're good. Otherwise:

### Install Python:
1. Go to https://www.python.org/downloads/
2. Download Python 3.9 or higher
3. Run installer
4. ✅ **IMPORTANT**: Check "Add Python to PATH" during installation
5. Restart Command Prompt
6. Verify: `python --version`

## Step 2: Install Node.js (if not installed)

### Check if Node.js is installed:
```bash
node --version
npm --version
```

If you see version numbers, you're good. Otherwise:

### Install Node.js:
1. Go to https://nodejs.org/
2. Download LTS version (18.x or higher)
3. Run installer (use default settings)
4. Restart Command Prompt
5. Verify: `node --version` and `npm --version`

## Step 3: Install PostgreSQL (if not installed)

### Check if PostgreSQL is installed:
```bash
psql --version
```

If you see a version number, you're good. Otherwise:

### Install PostgreSQL:
1. Go to https://www.postgresql.org/download/windows/
2. Download installer (version 12 or higher)
3. Run installer
4. Remember the password you set for the `postgres` user
5. Keep default port (5432)
6. Restart Command Prompt
7. Verify: `psql --version`

## Step 4: Install Python Libraries

### Navigate to backend directory:
```bash
cd Desktop\policy-advisor\backend
```

### Create virtual environment:
```bash
python -m venv venv
```

This creates an isolated Python environment for the project.

### Activate virtual environment:
```bash
venv\Scripts\activate
```

You should see `(venv)` at the start of your prompt.

### Install all Python libraries:
```bash
pip install -r requirements.txt
```

This installs:

#### 1. FastAPI (Web Framework)
```bash
pip install fastapi==0.104.1
```
- Modern Python web framework
- Automatic API documentation
- Fast and easy to use

#### 2. Uvicorn (ASGI Server)
```bash
pip install uvicorn==0.24.0
```
- Runs the FastAPI application
- Handles HTTP requests

#### 3. LangChain (LLM Framework)
```bash
pip install langchain==0.1.0
```
- Orchestrates LLM operations
- Provides abstractions for AI agents

#### 4. LangChain OpenAI Integration
```bash
pip install langchain-openai==0.0.2
```
- Connects LangChain to OpenAI API
- Provides ChatOpenAI and OpenAIEmbeddings

#### 5. LangChain Community
```bash
pip install langchain-community==0.0.10
```
- Community-contributed integrations
- Includes PyPDFLoader and FAISS support

#### 6. FAISS (Vector Search)
```bash
pip install faiss-cpu==1.7.4
```
- Facebook AI Similarity Search
- Fast vector similarity search
- CPU version (no GPU required)

#### 7. OpenAI (API Client)
```bash
pip install openai==1.3.0
```
- Official OpenAI Python client
- Handles API authentication and requests

#### 8. PyPDF (PDF Parser)
```bash
pip install pypdf==3.17.0
```
- Extracts text from PDF files
- Pure Python implementation

#### 9. psycopg2-binary (PostgreSQL Driver)
```bash
pip install psycopg2-binary==2.9.9
```
- PostgreSQL database adapter
- Allows Python to connect to PostgreSQL

#### 10. SQLAlchemy (ORM)
```bash
pip install sqlalchemy==2.0.23
```
- Object-Relational Mapping
- Work with database using Python classes

#### 11. python-dotenv (Environment Variables)
```bash
pip install python-dotenv==1.0.0
```
- Loads environment variables from .env file
- Keeps secrets out of code

#### 12. python-multipart (File Uploads)
```bash
pip install python-multipart==0.0.6
```
- Handles multipart/form-data
- Required for file uploads in FastAPI

### Verify installation:
```bash
pip list
```

You should see all 12 packages listed.

## Step 5: Install Node.js Packages

### Navigate to frontend directory:
```bash
cd ..\frontend
```

### Install all Node packages:
```bash
npm install
```

This installs:

#### 1. React (UI Library)
```bash
npm install react@18.2.0
```
- JavaScript library for building UIs
- Component-based architecture

#### 2. React DOM (React Renderer)
```bash
npm install react-dom@18.2.0
```
- Renders React components to the DOM
- Required for web applications

#### 3. Vite (Build Tool)
```bash
npm install vite@5.0.0 --save-dev
```
- Fast build tool and dev server
- Hot module replacement (HMR)

#### 4. Vite React Plugin
```bash
npm install @vitejs/plugin-react@4.2.0 --save-dev
```
- Enables React support in Vite
- Fast refresh during development

### Verify installation:
```bash
npm list --depth=0
```

You should see all 4 packages listed.

## Step 6: Get OpenAI API Key

### Create OpenAI Account:
1. Go to https://platform.openai.com/signup
2. Sign up for an account
3. Add payment method (required for API access)

### Get API Key:
1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (starts with `sk-proj-...`)
4. Save it securely (you won't see it again)

### Add to .env file:
```bash
cd ..\backend
copy .env.example .env
notepad .env
```

In .env:
```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/policyadvisor
```

## Step 7: Create PostgreSQL Database

### Open PostgreSQL command line:
```bash
psql -U postgres
```

Enter your PostgreSQL password.

### Create database:
```sql
CREATE DATABASE policyadvisor;
```

### Verify:
```sql
\l
```

You should see `policyadvisor` in the list.

### Exit:
```sql
\q
```

## Troubleshooting

### Python Issues

**Problem: "python is not recognized"**
```
Solution:
1. Reinstall Python
2. Check "Add Python to PATH" during installation
3. Restart Command Prompt
```

**Problem: "pip is not recognized"**
```
Solution:
1. Python installation includes pip
2. Try: python -m pip --version
3. If that works, use: python -m pip install -r requirements.txt
```

**Problem: "error: Microsoft Visual C++ 14.0 is required" or "ERROR: Unknown compiler(s)"**
```
Solution:
1. Install Visual C++ Build Tools
2. Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
3. Or use pre-built wheels: pip install --only-binary :all: package-name
4. For NumPy specifically: pip install numpy==1.24.4 (pre-built wheel available)
```

### Node.js Issues

**Problem: "npm is not recognized"**
```
Solution:
1. Reinstall Node.js
2. Use default installation settings
3. Restart Command Prompt
```

**Problem: "npm ERR! EACCES: permission denied"**
```
Solution:
1. Run Command Prompt as Administrator
2. Or change npm's default directory
```

**Problem: "npm ERR! network"**
```
Solution:
1. Check internet connection
2. Try: npm config set registry https://registry.npmjs.org/
3. Clear cache: npm cache clean --force
```

### PostgreSQL Issues

**Problem: "psql is not recognized"**
```
Solution:
1. Add PostgreSQL to PATH
2. Default location: C:\Program Files\PostgreSQL\15\bin
3. Add to System Environment Variables
4. Restart Command Prompt
```

**Problem: "password authentication failed"**
```
Solution:
1. Use the password you set during PostgreSQL installation
2. Reset password if forgotten (see PostgreSQL docs)
```

**Problem: "could not connect to server"**
```
Solution:
1. Check PostgreSQL service is running
2. Open Services (services.msc)
3. Find "postgresql-x64-15" (or similar)
4. Start the service
```

## Verification Checklist

After installation, verify everything works:

### Python:
```bash
python --version
# Should show: Python 3.9.x or higher
```

### pip:
```bash
pip --version
# Should show: pip 23.x.x or higher
```

### Node.js:
```bash
node --version
# Should show: v18.x.x or higher
```

### npm:
```bash
npm --version
# Should show: 9.x.x or higher
```

### PostgreSQL:
```bash
psql --version
# Should show: psql (PostgreSQL) 12.x or higher
```

### Python packages:
```bash
cd backend
venv\Scripts\activate
pip list
# Should show all 12 packages
```

### Node packages:
```bash
cd frontend
npm list --depth=0
# Should show all 4 packages
```

### OpenAI API Key:
```bash
cd backend
type .env
# Should show your API key (starts with sk-proj-)
```

### PostgreSQL database:
```bash
psql -U postgres -c "\l" | findstr policyadvisor
# Should show: policyadvisor
```

## Installation Complete!

If all checks pass, you're ready to run the application!

### Next Steps:
1. Read QUICK_START.md for startup commands
2. Follow SETUP_GUIDE.md for detailed setup
3. Start backend: `python main.py`
4. Start frontend: `npm run dev`
5. Test the application

## Library Sizes

**Python packages total:** ~500 MB
- FAISS: ~200 MB (largest)
- LangChain: ~100 MB
- Others: ~200 MB

**Node packages total:** ~300 MB
- React + dependencies: ~200 MB
- Vite + dependencies: ~100 MB

**Total disk space needed:** ~1 GB (including virtual environment)

## Update Libraries (Optional)

To update to latest versions:

### Python:
```bash
pip install --upgrade -r requirements.txt
```

### Node:
```bash
npm update
```

**Note:** Updating may introduce breaking changes. Stick with specified versions for guaranteed compatibility.

## Uninstall (If Needed)

### Remove Python packages:
```bash
cd backend
rmdir /s /q venv
```

### Remove Node packages:
```bash
cd frontend
rmdir /s /q node_modules
```

### Remove PostgreSQL database:
```sql
psql -U postgres
DROP DATABASE policyadvisor;
\q
```

## Summary

You've installed:
- ✅ Python 3.9+ with 12 packages
- ✅ Node.js 18+ with 4 packages
- ✅ PostgreSQL 12+ with policyadvisor database
- ✅ OpenAI API key configured

**Total installation time:** ~30 minutes
**Total disk space:** ~1 GB

You're now ready to run the Policy Advisor Chatbot! 🚀
