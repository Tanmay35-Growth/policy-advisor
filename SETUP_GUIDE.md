# Quick Setup Guide for Windows

Follow these steps in order to get the Policy Advisor Chatbot running on your Windows machine.

## Prerequisites Checklist

Before starting, make sure you have:

- [ ] Python 3.9 or higher installed
  - Check: Open Command Prompt and run `python --version`
  - Download from: https://www.python.org/downloads/

- [ ] Node.js 18 or higher installed
  - Check: Open Command Prompt and run `node --version`
  - Download from: https://nodejs.org/

- [ ] PostgreSQL 12 or higher installed
  - Check: Open Command Prompt and run `psql --version`
  - Download from: https://www.postgresql.org/download/windows/

- [ ] OpenAI API Key
  - Get from: https://platform.openai.com/api-keys
  - You'll need to create an account and add payment method

## Step-by-Step Setup

### Step 1: Navigate to Project Directory

```bash
cd Desktop\policy-advisor
```

### Step 2: Set Up Backend

#### 2.1 Create Virtual Environment

```bash
cd backend
python -m venv venv
```

#### 2.2 Activate Virtual Environment

```bash
venv\Scripts\activate
```

You should see `(venv)` at the start of your command prompt.

#### 2.3 Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will take 2-3 minutes. You should see packages being installed.

#### 2.4 Create PostgreSQL Database

Open a new Command Prompt window and run:

```bash
psql -U postgres
```

Enter your PostgreSQL password when prompted, then run:

```sql
CREATE DATABASE policyadvisor;
\q
```

#### 2.5 Configure Environment Variables

```bash
copy .env.example .env
```

Now edit the `.env` file with Notepad:

```bash
notepad .env
```

Replace the placeholder values:

```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
DATABASE_URL=postgresql://postgres:your_postgres_password@localhost:5432/policyadvisor
```

**Important:**
- Replace `sk-proj-your-actual-key-here` with your real OpenAI API key
- Replace `your_postgres_password` with your PostgreSQL password

Save and close Notepad.

#### 2.6 Start Backend Server

```bash
python main.py
```

You should see:
```
✓ Database tables initialized
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal window open!** The backend needs to keep running.

#### 2.7 Verify Backend

Open your browser and go to: http://localhost:8000

You should see:
```json
{
  "status": "running",
  "message": "Policy Advisor Chatbot API is running. Visit /docs for API documentation."
}
```

### Step 3: Set Up Frontend

Open a **NEW** Command Prompt window (keep backend running in the first one).

#### 3.1 Navigate to Frontend Directory

```bash
cd Desktop\policy-advisor\frontend
```

#### 3.2 Install Node Dependencies

```bash
npm install
```

This will take 1-2 minutes.

#### 3.3 Start Frontend Dev Server

```bash
npm run dev
```

You should see:
```
  VITE v5.0.0  ready in 500 ms

  ➜  Local:   http://localhost:5173/
```

Your browser should automatically open to http://localhost:5173

**Keep this terminal window open too!**

### Step 4: Test the Application

#### 4.1 Create Test PDF

Create a simple text file and save it as PDF, or use this content:

**test_policy.txt** (then convert to PDF or use any existing PDF):
```
BrightRock Term Life Insurance - Plan A

ELIGIBILITY:
- Age: 25-60 years
- Medical exam required
- Accepts pre-existing conditions including diabetes

PREMIUMS:
- Non-smoker (healthy): $100/month
- Non-smoker (with diabetes): $150/month
- Smoker (healthy): $200/month
- Smoker (with diabetes): $250/month

COVERAGE:
- Death benefit: $500,000
- Terminal illness benefit: $100,000
```

#### 4.2 Upload Document

1. In the browser (http://localhost:5173), look at the left panel
2. Click "Choose File" for Policy Document 1
3. Select your test PDF
4. Click "Upload Documents"
5. Wait for success message: "✓ Success! X document chunks indexed"

#### 4.3 Chat with AI

In the chat on the right, type:
```
I am a 40 year old smoker with diabetes and 2 dependents. Which policy suits me?
```

Press Enter and wait 2-5 seconds for the AI response.

#### 4.4 Follow-up Question

Type:
```
What if I quit smoking?
```

The AI should reference the previous conversation and provide relevant information.

## Troubleshooting

### Backend Issues

**Problem: "OPENAI_API_KEY not set"**
```
Solution:
1. Make sure .env file exists in backend/ directory
2. Open .env and verify OPENAI_API_KEY is set
3. Restart backend server
```

**Problem: "could not connect to server"**
```
Solution:
1. Make sure PostgreSQL is running
2. Check Windows Services for "postgresql" service
3. Verify DATABASE_URL in .env matches your PostgreSQL setup
```

**Problem: "ModuleNotFoundError: No module named 'fastapi'"**
```
Solution:
1. Make sure virtual environment is activated (you should see (venv) in prompt)
2. Run: pip install -r requirements.txt
```

### Frontend Issues

**Problem: "Cannot find module 'react'"**
```
Solution:
1. Navigate to frontend/ directory
2. Run: npm install
```

**Problem: "Port 5173 is already in use"**
```
Solution:
1. Close any other Vite dev servers
2. Or change port in vite.config.js
```

### Upload Issues

**Problem: "Invalid PDF file"**
```
Solution:
1. Make sure file is a valid PDF (not corrupted)
2. Try a different PDF
3. Check file size (must be under 10MB)
```

### Chat Issues

**Problem: "Please upload policy documents first"**
```
Solution:
1. Upload at least one PDF document
2. Wait for success message
3. Check that faiss_index/ folder was created in backend/ directory
```

**Problem: AI responses are very slow**
```
Solution:
1. This is normal - GPT-3.5-turbo takes 2-5 seconds
2. Check your internet connection
3. Verify OpenAI API key is valid
```

## Stopping the Application

To stop the application:

1. **Stop Frontend**: In the frontend terminal, press `Ctrl+C`
2. **Stop Backend**: In the backend terminal, press `Ctrl+C`
3. **Deactivate Virtual Environment**: Type `deactivate`

## Restarting the Application

To restart later:

**Terminal 1 (Backend):**
```bash
cd Desktop\policy-advisor\backend
venv\Scripts\activate
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd Desktop\policy-advisor\frontend
npm run dev
```

## Next Steps

Once everything is working:

1. Read `HOW_IT_WORKS.md` to understand the system architecture
2. Try uploading real insurance policy PDFs
3. Experiment with different user profiles and questions
4. Check out the API documentation at http://localhost:8000/docs

## Getting Help

If you're stuck:

1. Check the error message in the terminal
2. Look at the Troubleshooting section above
3. Verify all prerequisites are installed correctly
4. Make sure both backend and frontend are running
5. Check that .env file is configured correctly

## Common First-Time Mistakes

❌ **Forgetting to activate virtual environment**
- Always run `venv\Scripts\activate` before starting backend

❌ **Not creating .env file**
- Must copy .env.example to .env and fill in values

❌ **Wrong PostgreSQL password in DATABASE_URL**
- Double-check your PostgreSQL password

❌ **Not keeping backend running**
- Backend must stay running in its terminal window

❌ **Trying to chat before uploading documents**
- Must upload at least one PDF first

## Success Checklist

You know everything is working when:

- [ ] Backend shows "Uvicorn running on http://0.0.0.0:8000"
- [ ] Frontend shows "Local: http://localhost:5173/"
- [ ] Browser opens to the application
- [ ] You can upload a PDF successfully
- [ ] You can send a chat message and get a response
- [ ] Refreshing the page shows your chat history

**Congratulations! You're ready to explore AI-powered insurance recommendations! 🎉**
