#!/usr/bin/env bash
# Recreates a venv from scratch. Use this after renaming/moving a directory
# that contains a venv/ (venv console scripts bake in absolute paths and
# break when moved - see .run/streamlit.log's "No such file or directory"),
# or any time a venv seems corrupted. Restarts services afterwards if they
# were running before this script started.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-all}"

PYTHON_BIN="${PYTHON_BIN:-python3.11}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Warning: $PYTHON_BIN not found, falling back to python3" >&2
  PYTHON_BIN="python3"
fi

case "$TARGET" in
  backend) targets=(backend) ;;
  frontend) targets=(frontend) ;;
  all) targets=(backend frontend) ;;
  *)
    echo "Usage: $0 [backend|frontend|all]" >&2
    exit 1
    ;;
esac

recreate() {
  local dir="$1"
  echo "Recreating $dir/venv using $("$PYTHON_BIN" --version)..."
  rm -rf "$ROOT_DIR/$dir/venv"
  "$PYTHON_BIN" -m venv "$ROOT_DIR/$dir/venv"
  "$ROOT_DIR/$dir/venv/bin/pip" install -q --upgrade pip
  "$ROOT_DIR/$dir/venv/bin/pip" install -q -r "$ROOT_DIR/$dir/requirements.txt"
  echo "Done: $dir/venv"
}

status_output="$("$ROOT_DIR/scripts/status.sh")"
was_running=false
if [[ "$status_output" == *"running"* ]]; then
  was_running=true
  "$ROOT_DIR/scripts/stop.sh"
fi

for dir in "${targets[@]}"; do
  recreate "$dir"
done

if [ "$was_running" = true ]; then
  "$ROOT_DIR/scripts/start.sh"
fi
