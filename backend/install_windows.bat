@echo off
echo ============================================
echo Policy Advisor Chatbot - Windows Installation
echo ============================================
echo.

echo Step 1: Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo Failed to create virtual environment
    pause
    exit /b 1
)

echo Step 2: Activating virtual environment...
call venv\Scripts\activate
if %errorlevel% neq 0 (
    echo Failed to activate virtual environment
    pause
    exit /b 1
)

echo Step 3: Upgrading pip...
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo Failed to upgrade pip
    pause
    exit /b 1
)

echo Step 4: Installing NumPy (pre-built wheel)...
pip install numpy==2.4.4
if %errorlevel% neq 0 (
    echo Failed to install NumPy
    echo Trying alternative: python -m pip install numpy==1.24.4
    python -m pip install numpy==1.24.4
    if %errorlevel% neq 0 (
        echo Still failed. You may need to install Visual C++ Build Tools
        echo Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
        pause
        exit /b 1
    )
)

echo Step 5: Installing other dependencies...
pip install fastapi==0.104.1 uvicorn==0.24.0
if %errorlevel% neq 0 (
    echo Failed to install FastAPI/UVicorn
    pause
    exit /b 1
)

echo Step 6: Installing LangChain packages...
pip install langchain==1.2.15 langchain-openai==1.1.12 langchain-community==0.4.1
if %errorlevel% neq 0 (
    echo Failed to install LangChain packages
    pause
    exit /b 1
)

echo Step 7: Installing FAISS (this may take a while)...
pip install faiss-cpu==1.13.2
if %errorlevel% neq 0 (
    echo Failed to install FAISS
    echo Trying to find compatible version...
    pip install faiss-cpu
    if %errorlevel% neq 0 (
        echo Still failed. Trying latest version...
        pip install faiss-cpu --no-deps
        pip install numpy==1.24.4
    )
)

echo Step 8: Installing remaining packages...
pip install openai==2.30.0 pypdf==3.17.0 psycopg2-binary==2.9.11 sqlalchemy==2.0.49 python-dotenv==1.0.0 python-multipart==0.0.6 sentence-transformers==2.2.2
if %errorlevel% neq 0 (
    echo Failed to install remaining packages
    pause
    exit /b 1
)

echo Step 9: Verifying installation...
pip list
if %errorlevel% neq 0 (
    echo Failed to list packages
    pause
    exit /b 1
)

echo.
echo ============================================
echo Installation complete!
echo ============================================
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo 2. Edit .env with your OpenRouter API key
echo 3. Start the backend: python main.py
echo 4. In another terminal, go to frontend and run: npm install
echo 5. Then run: npm run dev
echo.
pause