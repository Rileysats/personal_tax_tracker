#!/usr/bin/env bash
# Reports whether the backend and Streamlit dev servers are currently running.
# Falls back to checking the port directly if the PID file is missing/stale
# (e.g. .run/ was deleted by hand), so status stays accurate either way.
set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"

BACKEND_PORT="${BACKEND_PORT:-8000}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"

check() {
  local name="$1" pid_file="$2" port="$3"
  local url="http://localhost:$port"
  if [ -f "$pid_file" ] && kill -0 "$(cat "$pid_file")" 2>/dev/null; then
    echo "$name: running (PID $(cat "$pid_file")) - $url"
    return
  fi
  local port_pid
  port_pid="$(lsof -ti:"$port" -sTCP:LISTEN 2>/dev/null | head -n1)"
  if [ -n "$port_pid" ]; then
    echo "$name: running (PID $port_pid, no/stale PID file) - $url"
  else
    echo "$name: stopped"
  fi
}

check "Backend  " "$RUN_DIR/backend.pid" "$BACKEND_PORT"
check "Streamlit" "$RUN_DIR/streamlit.pid" "$STREAMLIT_PORT"
