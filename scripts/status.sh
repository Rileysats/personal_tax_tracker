#!/usr/bin/env bash
# Reports whether the backend and frontend dev servers are currently running.
set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"

BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-5500}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"

check() {
  local name="$1" pid_file="$2" url="$3"
  if [ -f "$pid_file" ] && kill -0 "$(cat "$pid_file")" 2>/dev/null; then
    echo "$name: running (PID $(cat "$pid_file")) - $url"
  else
    echo "$name: stopped"
  fi
}

check "Backend  " "$RUN_DIR/backend.pid" "http://localhost:$BACKEND_PORT"
check "Frontend " "$RUN_DIR/frontend.pid" "http://localhost:$FRONTEND_PORT"
check "Streamlit" "$RUN_DIR/streamlit.pid" "http://localhost:$STREAMLIT_PORT"
