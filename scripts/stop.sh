#!/usr/bin/env bash
# Stops the backend and frontend processes started by scripts/start.sh.
set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"

stop_one() {
  local name="$1" pid_file="$2"
  if [ -f "$pid_file" ]; then
    local pid
    pid="$(cat "$pid_file")"
    if kill -0 "$pid" 2>/dev/null; then
      kill "$pid"
      echo "Stopped $name (PID $pid)"
    else
      echo "$name not running (stale PID file removed)"
    fi
    rm -f "$pid_file"
  else
    echo "$name not running"
  fi
}

stop_one "backend" "$RUN_DIR/backend.pid"
stop_one "frontend" "$RUN_DIR/frontend.pid"
stop_one "streamlit" "$RUN_DIR/streamlit.pid"
