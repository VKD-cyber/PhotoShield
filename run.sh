#!/usr/bin/env bash
set -e

echo "============================================================"
echo "  🛡️  Starting PhotoShield - Standalone Image Cloaker       "
echo "============================================================"
echo "  Backend API:  http://localhost:8000"
echo "  Swagger Docs: http://localhost:8000/docs"
echo "  Frontend UI:  http://localhost:5173"
echo "============================================================"
echo "Press Ctrl+C at any time to gracefully stop all services."
echo ""

# Determine Python command
if command -v python3 &>/dev/null; then
    PYTHON_CMD=python3
elif command -v python &>/dev/null; then
    PYTHON_CMD=python
else
    echo "[-] Error: Python is not installed or not in PATH."
    exit 1
fi

# Create and activate virtual environment
VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "[+] Creating Python virtual environment in $VENV_DIR..."
    "$PYTHON_CMD" -m venv "$VENV_DIR"
fi

echo "[+] Activating virtual environment..."
if [ -f "$VENV_DIR/bin/activate" ]; then
    # Linux / macOS
    source "$VENV_DIR/bin/activate"
elif [ -f "$VENV_DIR/Scripts/activate" ]; then
    # Git Bash on Windows
    source "$VENV_DIR/Scripts/activate"
else
    echo "[-] Error: Virtual environment activation script not found."
    exit 1
fi

echo "[+] Installing Python dependencies from requirements.txt..."
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet

# Track background frontend PID for cleanup
FRONTEND_PID=""

cleanup() {
    echo ""
    echo "[+] Shutting down PhotoShield..."
    if [ -n "$FRONTEND_PID" ]; then
        echo "[+] Terminating frontend dev server (PID: $FRONTEND_PID)..."
        kill "$FRONTEND_PID" 2>/dev/null || true
    fi
    echo "[+] PhotoShield stopped successfully."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start Frontend
if [ -d "frontend" ]; then
    echo "[+] Setting up frontend dependencies..."
    cd frontend
    if command -v npm &>/dev/null; then
        npm install --silent
        echo "[+] Launching Vite frontend dev server..."
        npm run dev &
        FRONTEND_PID=$!
    else
        echo "[-] Warning: npm not found. Skipping frontend startup."
    fi
    cd ..
else
    echo "[-] Warning: frontend directory not found. Skipping frontend startup."
fi

# Start Backend
echo "[+] Starting FastAPI backend on http://0.0.0.0:8000..."
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
