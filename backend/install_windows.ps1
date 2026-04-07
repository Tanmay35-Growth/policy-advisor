Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Policy Advisor Chatbot - Windows Installation" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Step 1: Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to create virtual environment" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Step 2: Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to activate virtual environment" -ForegroundColor Red
    Write-Host "Trying alternative activation method..." -ForegroundColor Yellow
    & .\venv\Scripts\Activate.ps1
    if ($LASTEXITCODE -ne 0) {
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host "Step 3: Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to upgrade pip" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Step 4: Installing NumPy (pre-built wheel)..." -ForegroundColor Yellow
pip install numpy==2.4.4
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install NumPy" -ForegroundColor Red
    Write-Host "Trying alternative: python -m pip install numpy==1.24.4" -ForegroundColor Yellow
    python -m pip install numpy==1.24.4
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Still failed. You may need to install Visual C++ Build Tools" -ForegroundColor Red
        Write-Host "Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host "Step 5: Installing other dependencies..." -ForegroundColor Yellow
pip install fastapi==0.104.1 uvicorn==0.24.0
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install FastAPI/UVicorn" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Step 6: Installing LangChain packages..." -ForegroundColor Yellow
pip install langchain==1.2.15 langchain-openai==1.1.12 langchain-community==0.4.1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install LangChain packages" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Step 7: Installing FAISS (this may take a while)..." -ForegroundColor Yellow
pip install faiss-cpu==1.13.2
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install FAISS" -ForegroundColor Red
    Write-Host "Trying to find compatible version..." -ForegroundColor Yellow
    pip install faiss-cpu
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Still failed. Trying latest version..." -ForegroundColor Yellow
        pip install faiss-cpu --no-deps
        pip install numpy==1.24.4
    }
}

Write-Host "Step 8: Installing remaining packages..." -ForegroundColor Yellow
pip install openai==2.30.0 pypdf==3.17.0 psycopg2-binary==2.9.11 sqlalchemy==2.0.49 python-dotenv==1.0.0 python-multipart==0.0.6 sentence-transformers==2.2.2
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install remaining packages" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Step 9: Verifying installation..." -ForegroundColor Yellow
pip list
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to list packages" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host "Installation complete!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host "" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Copy .env.example to .env" -ForegroundColor White
Write-Host "2. Edit .env with your OpenRouter API key" -ForegroundColor White
Write-Host "3. Start the backend: python main.py" -ForegroundColor White
Write-Host "4. In another terminal, go to frontend and run: npm install" -ForegroundColor White
Write-Host "5. Then run: npm run dev" -ForegroundColor White
Write-Host "" -ForegroundColor Green
Read-Host "Press Enter to exit"