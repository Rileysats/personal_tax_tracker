#!/usr/bin/env bash
# First-time setup: creates the backend and Streamlit venvs and installs dependencies.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

PYTHON_BIN="${PYTHON_BIN:-python3.11}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Warning: $PYTHON_BIN not found, falling back to python3" >&2
  PYTHON_BIN="python3"
fi

echo "Creating virtualenv at backend/venv using $("$PYTHON_BIN" --version)..."
"$PYTHON_BIN" -m venv "$ROOT_DIR/backend/venv"

echo "Installing backend dependencies..."
"$ROOT_DIR/backend/venv/bin/pip" install -q --upgrade pip
"$ROOT_DIR/backend/venv/bin/pip" install -q -r "$ROOT_DIR/backend/requirements.txt"

echo "Creating virtualenv at streamlit_app/venv..."
"$PYTHON_BIN" -m venv "$ROOT_DIR/streamlit_app/venv"

echo "Installing Streamlit app dependencies..."
"$ROOT_DIR/streamlit_app/venv/bin/pip" install -q --upgrade pip
"$ROOT_DIR/streamlit_app/venv/bin/pip" install -q -r "$ROOT_DIR/streamlit_app/requirements.txt"

echo "Setup complete. Run scripts/start.sh to launch the app."
