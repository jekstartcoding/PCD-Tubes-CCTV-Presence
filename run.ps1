# Script untuk menjalankan server
# Usage: .\run.ps1

Write-Host "=" -ForegroundColor Cyan -NoNewline
Write-Host "=" * 50 -ForegroundColor Cyan
Write-Host "Face Recognition API Server" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Cyan

# Check if virtual environment exists
if (!(Test-Path "venv")) {
    Write-Host "`nVirtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "Virtual environment created!" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Check if requirements are installed
Write-Host "Checking dependencies..." -ForegroundColor Yellow
$checkFastAPI = python -c "import fastapi" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nInstalling dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
    Write-Host "Dependencies installed!" -ForegroundColor Green
}

# Create necessary directories
Write-Host "`nCreating directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "data\registered_faces" | Out-Null
New-Item -ItemType Directory -Force -Path "data\logs" | Out-Null
New-Item -ItemType Directory -Force -Path "models" | Out-Null
Write-Host "Directories ready!" -ForegroundColor Green

# Start server
Write-Host "`nStarting server..." -ForegroundColor Yellow
Write-Host "Server will run at: http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Documentation: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host "=" * 50 -ForegroundColor Cyan

cd app
python main.py
