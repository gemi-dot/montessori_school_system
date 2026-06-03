#!/bin/bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python"
MANAGE="$PROJECT_DIR/manage.py"
HOST="${1:-0.0.0.0}"
PORT="${2:-8000}"

cd "$PROJECT_DIR"

echo "=============================================="
echo " Montessori School System - Demo Launcher"
echo "=============================================="
echo "Project: $PROJECT_DIR"
echo "Server : http://$HOST:$PORT"
echo ""

if [ ! -f "$VENV_PYTHON" ]; then
    echo "ERROR: Virtual environment Python not found at $VENV_PYTHON"
    echo "Create venv first: python3 -m venv venv"
    exit 1
fi

if [ ! -f "$MANAGE" ]; then
    echo "ERROR: manage.py not found in $PROJECT_DIR"
    exit 1
fi

# Optional quick backup before starting the demo server.
if [ -f "$PROJECT_DIR/backup_db.sh" ]; then
    echo "Running pre-demo database backup..."
    bash "$PROJECT_DIR/backup_db.sh" || echo "Warning: backup step failed; continuing demo startup."
    echo ""
fi

echo "Running Django system check..."
"$VENV_PYTHON" "$MANAGE" check

echo "Applying migrations (if any)..."
"$VENV_PYTHON" "$MANAGE" migrate --noinput

echo "Collecting static files (safe for demo)..."
"$VENV_PYTHON" "$MANAGE" collectstatic --noinput >/dev/null 2>&1 || true

echo ""
echo "Starting demo server at http://$HOST:$PORT"
echo "Press Ctrl+C to stop."
echo ""
exec "$VENV_PYTHON" "$MANAGE" runserver "$HOST:$PORT"
