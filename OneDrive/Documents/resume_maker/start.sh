#!/bin/bash
set -e
cd "$(dirname "$0")"

if [ -x "./.venv/bin/python" ]; then
  PYTHON="./.venv/bin/python"
else
  PYTHON="python3"
fi

echo "Installing Python dependencies..."
"$PYTHON" -m pip install -r requirements.txt

echo "Installing Node dependencies..."
npm install

"$PYTHON" -m uvicorn backend_api:app --host 127.0.0.1 --port 8000 &
API_PID=$!
trap 'kill "$API_PID" 2>/dev/null || true' EXIT

npm run dev
