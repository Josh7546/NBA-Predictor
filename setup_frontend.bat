@echo off
REM NBAVISION Frontend Setup Script for Windows

echo.
echo =========================================
echo    NBAVISION Frontend Setup
echo =========================================
echo.

REM Check if Node.js is installed
where /q node
if errorlevel 1 (
    echo [ERROR] Node.js is not installed!
    echo Please download from https://nodejs.org/
    pause
    exit /b 1
)

echo [✓] Node.js found

REM Navigate to frontend
cd frontend

REM Check if package.json exists
if not exist "package.json" (
    echo [ERROR] package.json not found!
    echo Make sure you're in the right directory.
    pause
    exit /b 1
)

REM Install dependencies
echo.
echo [*] Installing dependencies...
echo This may take a few minutes...
echo.
call npm install

if errorlevel 1 (
    echo [ERROR] npm install failed!
    pause
    exit /b 1
)

echo.
echo [✓] Dependencies installed successfully!
echo.
echo =========================================
echo    Setup Complete!
echo =========================================
echo.
echo To start the frontend development server, run:
echo    npm run dev
echo.
echo Frontend will be available at: http://localhost:3000
echo.
echo Make sure the backend API is running at: http://localhost:8000
echo.
pause
