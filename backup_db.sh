#!/bin/bash
# ─────────────────────────────────────────────
#  Montessori School System — Database Backup
#  Run anytime:  bash backup_db.sh
# ─────────────────────────────────────────────

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
DB_FILE="$PROJECT_DIR/db.sqlite3"
BACKUP_DIR="$PROJECT_DIR/DemoReady/db_backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/db_backup_${TIMESTAMP}.sqlite3"
FIXTURE_FILE="$BACKUP_DIR/data_backup_${TIMESTAMP}.json"
KEEP_LAST=30   # number of backups to keep before pruning old ones

# ── 1. Guard: make sure the database exists ──
if [ ! -f "$DB_FILE" ]; then
    echo "ERROR: db.sqlite3 not found at $DB_FILE"
    exit 1
fi

# ── 2. Create backup folder if missing ──
mkdir -p "$BACKUP_DIR"

# ── 3. Copy the raw SQLite file ──
cp "$DB_FILE" "$BACKUP_FILE"
echo "✅ Database file backed up → $BACKUP_FILE"

# ── 4. Dump all data to JSON fixture (portable & readable) ──
VENV_PYTHON="$PROJECT_DIR/venv/bin/python"
if [ -f "$VENV_PYTHON" ]; then
    "$VENV_PYTHON" "$PROJECT_DIR/manage.py" dumpdata \
        --natural-foreign \
        --natural-primary \
        --indent 2 \
        --exclude auth.permission \
        --exclude contenttypes \
        > "$FIXTURE_FILE"

    if [ $? -eq 0 ]; then
        echo "✅ JSON fixture backed up  → $FIXTURE_FILE"
    else
        echo "⚠️  JSON fixture failed — SQLite copy is still safe."
    fi
else
    echo "⚠️  venv not found, skipping JSON fixture (SQLite copy is still safe)."
fi

# ── 5. Show backup size ──
echo ""
echo "📦 Backup size:"
du -sh "$BACKUP_FILE"

# ── 6. Prune old backups — keep only the last $KEEP_LAST ──
SQLITE_COUNT=$(ls "$BACKUP_DIR"/db_backup_*.sqlite3 2>/dev/null | wc -l | tr -d ' ')
if [ "$SQLITE_COUNT" -gt "$KEEP_LAST" ]; then
    REMOVE=$((SQLITE_COUNT - KEEP_LAST))
    ls "$BACKUP_DIR"/db_backup_*.sqlite3 | head -n "$REMOVE" | xargs rm -f
    echo "🗑  Pruned $REMOVE old SQLite backups (keeping last $KEEP_LAST)."
fi

JSON_COUNT=$(ls "$BACKUP_DIR"/data_backup_*.json 2>/dev/null | wc -l | tr -d ' ')
if [ "$JSON_COUNT" -gt "$KEEP_LAST" ]; then
    REMOVE=$((JSON_COUNT - KEEP_LAST))
    ls "$BACKUP_DIR"/data_backup_*.json | head -n "$REMOVE" | xargs rm -f
    echo "🗑  Pruned $REMOVE old JSON backups (keeping last $KEEP_LAST)."
fi

# ── 7. List last 5 backups ──
echo ""
echo "📋 Last 5 database backups:"
ls -lt "$BACKUP_DIR"/db_backup_*.sqlite3 2>/dev/null | head -5

echo ""
echo "Done. $(date '+%B %d, %Y %H:%M:%S')"
