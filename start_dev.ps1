# NBA Vision - Development Startup Script
# Run this from the project root to start both backend and frontend

Write-Host "Starting NBA Vision Development Environment..." -ForegroundColor Cyan
Write-Host ""

# Set working directory
$projectRoot = "C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning"
Set-Location $projectRoot

# Kill any existing processes on our ports
Write-Host "Cleaning up existing processes..." -ForegroundColor Yellow
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | ForEach-Object { 
    Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue 
}
Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue | ForEach-Object { 
    Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue 
}
Start-Sleep -Seconds 2

# Start Backend API in a separate window that stays open
Write-Host "[1/2] Starting FastAPI Backend on http://localhost:8000" -ForegroundColor Yellow
Start-Process cmd -ArgumentList "/k", "cd /d `"$projectRoot`" && .\.venv\Scripts\python.exe -m uvicorn api.main:app --host 0.0.0.0 --port 8000"

# Wait for backend to be ready
Write-Host "Waiting for API to start..." -ForegroundColor Gray
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $null = Invoke-RestMethod -Uri "http://localhost:8000/api/health" -TimeoutSec 2 -ErrorAction Stop
        $ready = $true
        break
    } catch {
        Start-Sleep -Seconds 1
    }
}

if (-not $ready) {
    Write-Host "WARNING: API may not have started correctly" -ForegroundColor Red
}

Write-Host "[OK] API is running!" -ForegroundColor Green

# Start Frontend
Write-Host "[2/2] Starting Next.js Frontend on http://localhost:3000" -ForegroundColor Yellow
Set-Location "$projectRoot\frontend"
pnpm dev
