#!/usr/bin/env bash
# Starts the backend (FastAPI/uvicorn), HTML/JS frontend (static file server), and
# the Streamlit UI in the background. PIDs and logs are written to .run/ at the
# project root.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"
mkdir -p "$RUN_DIR"

BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-5500}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"

is_running() {
  [ -f "$1" ] && kill -0 "$(cat "$1")" 2>/dev/null
}

if [ ! -x "$ROOT_DIR/backend/venv/bin/python" ]; then
  echo "Backend venv not found. Run scripts/setup.sh first." >&2
  exit 1
fi

if is_running "$RUN_DIR/backend.pid"; then
  echo "Backend already running (PID $(cat "$RUN_DIR/backend.pid"))"
else
  echo "Starting backend on port $BACKEND_PORT..."
  cd "$ROOT_DIR/backend"
  nohup ./venv/bin/python -m uvicorn app.main:app --port "$BACKEND_PORT" \
    > "$RUN_DIR/backend.log" 2>&1 &
  echo $! > "$RUN_DIR/backend.pid"
  cd "$ROOT_DIR"
fi

if is_running "$RUN_DIR/frontend.pid"; then
  echo "Frontend already running (PID $(cat "$RUN_DIR/frontend.pid"))"
else
  echo "Starting frontend on port $FRONTEND_PORT..."
  cd "$ROOT_DIR/frontend"
  nohup python3 -m http.server "$FRONTEND_PORT" \
    > "$RUN_DIR/frontend.log" 2>&1 &
  echo $! > "$RUN_DIR/frontend.pid"
  cd "$ROOT_DIR"
fi

if [ ! -x "$ROOT_DIR/streamlit_app/venv/bin/streamlit" ]; then
  echo "Streamlit venv not found. Run scripts/setup.sh first." >&2
elif is_running "$RUN_DIR/streamlit.pid"; then
  echo "Streamlit already running (PID $(cat "$RUN_DIR/streamlit.pid"))"
else
  echo "Starting Streamlit UI on port $STREAMLIT_PORT..."
  cd "$ROOT_DIR/streamlit_app"
  API_BASE_URL="http://localhost:$BACKEND_PORT" nohup ./venv/bin/streamlit run app.py \
    --server.port "$STREAMLIT_PORT" --server.headless true \
    > "$RUN_DIR/streamlit.log" 2>&1 &
  echo $! > "$RUN_DIR/streamlit.pid"
  cd "$ROOT_DIR"
fi

sleep 1
echo
echo "Backend:   http://localhost:$BACKEND_PORT  (API docs at /docs, logs: .run/backend.log)"
echo "Frontend:  http://localhost:$FRONTEND_PORT  (logs: .run/frontend.log)"
echo "Streamlit: http://localhost:$STREAMLIT_PORT  (logs: .run/streamlit.log)"
