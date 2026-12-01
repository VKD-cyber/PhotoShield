@echo off
setlocal enabledelayedexpansion
title PhotoShield Launcher

echo ============================================================
echo   [PhotoShield] Standalone Adversarial Image Cloaking
echo ============================================================
echo   Backend API:   http://localhost:8000
echo   API Docs:      http://localhost:8000/docs
echo   Frontend UI:   http://localhost:5173
echo ============================================================
echo.

:: Check for Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not available in PATH.
    pause
    exit /b 1
)

:: Virtual environment setup
set VENV_DIR=.venv
if not exist "%VENV_DIR%" (
    echo [+] Creating virtual environment in %VENV_DIR%...
    python -m venv "%VENV_DIR%"
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

echo [+] Activating virtual environment...
call "%VENV_DIR%\Scripts\activate.bat"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment.
    pause
    exit /b 1
)

echo [+] Installing Python dependencies...
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install Python dependencies.
    pause
    exit /b 1
)

:: Start Frontend dev server in a new command window
if exist "frontend" (
    echo [+] Launching Frontend dev server in separate window...
    start "PhotoShield Frontend" cmd /k "cd frontend && npm install && npm run dev"
) else (
    echo [WARN] frontend folder not found; skipping frontend launch.
)

:: Start Backend in current window
echo [+] Starting FastAPI Backend on http://0.0.0.0:8000...
echo.
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

endlocal
