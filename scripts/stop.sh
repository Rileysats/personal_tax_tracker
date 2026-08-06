#!/usr/bin/env bash
# Stops the backend and Streamlit processes started by scripts/start.sh.
# Falls back to killing whatever is bound to the expected port if the PID
# file is missing/stale (e.g. .run/ was deleted by hand), so this can't
# silently leave a server running.
set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"

BACKEND_PORT="${BACKEND_PORT:-8000}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"

stop_one() {
  local name="$1" pid_file="$2" port="$3"
  local pid=""

  if [ -f "$pid_file" ]; then
    pid="$(cat "$pid_file")"
    rm -f "$pid_file"
    kill -0 "$pid" 2>/dev/null || pid=""
  fi

  if [ -z "$pid" ]; then
    pid="$(lsof -ti:"$port" -sTCP:LISTEN 2>/dev/null | head -n1)"
  fi

  if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
    kill "$pid"
    echo "Stopped $name (PID $pid)"
  else
    echo "$name not running"
  fi
}

stop_one "backend" "$RUN_DIR/backend.pid" "$BACKEND_PORT"
stop_one "streamlit" "$RUN_DIR/streamlit.pid" "$STREAMLIT_PORT"
