#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKUP_ROOT="$PROJECT_DIR/DemoReady"
BACKUP_DIR="$BACKUP_ROOT/full_project_backup_$(date +%Y%m%d_%H%M%S)"

if ! command -v rsync >/dev/null 2>&1; then
    echo "ERROR: rsync is required for project backups."
    exit 1
fi

mkdir -p "$BACKUP_DIR"

rsync -a \
    --exclude 'venv/' \
    --exclude 'DemoReady/' \
    --exclude '.git/' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '.DS_Store' \
    "$PROJECT_DIR/" "$BACKUP_DIR/"

echo "✅ Full project backup created → $BACKUP_DIR"
du -sh "$BACKUP_DIR"