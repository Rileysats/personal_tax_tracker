#!/usr/bin/env bash
# Wipes the local SQLite database. Restarts the backend afterwards if it was running,
# so the schema gets recreated. Pass --force to skip the confirmation prompt.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DB_FILE="$ROOT_DIR/backend/data/tax_tracker.db"
RUN_DIR="$ROOT_DIR/.run"

if [ "${1:-}" != "--force" ]; then
  read -r -p "This will permanently delete all data in $DB_FILE. Continue? [y/N] " confirm
  if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 0
  fi
fi

was_running=false
if [ -f "$RUN_DIR/backend.pid" ] && kill -0 "$(cat "$RUN_DIR/backend.pid")" 2>/dev/null; then
  was_running=true
  "$ROOT_DIR/scripts/stop.sh"
fi

rm -f "$DB_FILE"
echo "Deleted $DB_FILE"

if [ "$was_running" = true ]; then
  "$ROOT_DIR/scripts/start.sh"
fi
