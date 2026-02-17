@echo off
REM NeuroSec AI Website - Development Startup Script (Windows)

echo ================================
echo NeuroSec AI Website
echo Development Startup Script
echo ================================
echo.

REM Check if node_modules exists
if not exist "node_modules" (
    echo 📦 Installing dependencies...
    call npm install
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        exit /b 1
    )
    echo ✅ Dependencies installed
) else (
    echo ✅ Dependencies already installed
)

REM Check if .env.local exists
if not exist ".env.local" (
    echo.
    echo ⚠️  .env.local not found!
    echo Creating .env.local with defaults...
    (
        echo # NeuroSec AI Backend URL
        echo NEXT_PUBLIC_API_URL=http://localhost:8000
    ) > .env.local
    echo ✅ Created .env.local
    echo 📝 Edit .env.local if you need to change the API URL
)

echo.
echo 🚀 Starting development server...
echo 📱 URL: http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo.

call npm run dev
