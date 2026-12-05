#!/usr/bin/env bash

set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

PYTHON="$ROOT_DIR/.venv/bin/python"
LOG_DIR="$ROOT_DIR/logs"
RUN_DIR="$ROOT_DIR/.run"

PIDS=()

export PYTHONUNBUFFERED=1

if [[ ! -x "$PYTHON" ]]; then
    echo "Python virtual environment not found."
    exit 1
fi

mkdir -p "$LOG_DIR"

if ! mkdir "$RUN_DIR" 2>/dev/null; then
    echo "MISA is already running or has a stale runtime directory."
    exit 1
fi

cleanup() {
    trap - EXIT INT TERM

    echo
    echo "Stopping MISA services..."

    for pid in "${PIDS[@]}"; do
        kill -TERM "$pid" 2>/dev/null || true
    done

    for pid in "${PIDS[@]}"; do
        wait "$pid" 2>/dev/null || true
    done

    rm -f "$RUN_DIR/misa.pid"
    rmdir "$RUN_DIR"

    echo "MISA services stopped."
}

trap cleanup EXIT
trap 'exit 0' INT TERM

echo "$$" > "$RUN_DIR/misa.pid"

tcp_ready() {
    "$PYTHON" -c '
import socket
import sys

with socket.socket() as sock:
    sock.settimeout(0.5)
    sys.exit(sock.connect_ex(("127.0.0.1", int(sys.argv[1]))))
' "$1"
}

http_ready() {
    curl --silent --fail --max-time 2 "$1" > /dev/null
}

start_service() {
    local name="$1"
    shift

    echo "Starting $name..."

    "$@" > "$LOG_DIR/$name.log" 2>&1 &

    LAST_PID=$!
    PIDS+=("$LAST_PID")
}

wait_ready() {
    local name="$1"
    local pid="$2"
    shift 2

    for ((attempt=1; attempt<=30; attempt++)); do

        if ! kill -0 "$pid" 2>/dev/null; then
            echo "$name failed. Check logs/$name.log"
            exit 1
        fi

        if "$@"; then
            echo "$name is ready."
            return 0
        fi

        sleep 1
    done

    echo "$name readiness check failed."
    echo "Check logs/$name.log"
    exit 1
}

# Check for port conflicts

for port in 5000 8000 8001 8002 8003 8004; do
    if tcp_ready "$port"; then
        echo "Port $port is already in use."
        exit 1
    fi
done

# Start Flask

start_service flask \
    "$PYTHON" -m flask --app backend.app run \
    --host 127.0.0.1 --port 5000 \
    --no-reload --no-debugger

wait_ready flask "$LAST_PID" \
    http_ready http://127.0.0.1:5000/api/health

# Start MCP

start_service mcp \
    "$PYTHON" -m ai_service.mcp.server

wait_ready mcp "$LAST_PID" tcp_ready 8001

# Start specialist agents

start_service course_agent \
    "$PYTHON" -m ai_service.agents.specialists.course.server

wait_ready course_agent "$LAST_PID" \
    http_ready http://127.0.0.1:8002/.well-known/agent-card.json

start_service feedback_agent \
    "$PYTHON" -m ai_service.agents.specialists.feedback.server

wait_ready feedback_agent "$LAST_PID" \
    http_ready http://127.0.0.1:8003/.well-known/agent-card.json

start_service study_advisor \
    "$PYTHON" -m ai_service.agents.specialists.study_advisor.server

wait_ready study_advisor "$LAST_PID" \
    http_ready http://127.0.0.1:8004/.well-known/agent-card.json

# Start FastAPI

start_service fastapi \
    "$PYTHON" -m uvicorn ai_service.main:app \
    --host 127.0.0.1 --port 8000

wait_ready fastapi "$LAST_PID" \
    http_ready http://127.0.0.1:8000/health/backend

echo
echo "All MISA services are running."
echo "Backend: http://127.0.0.1:5000"
echo "AI API:  http://127.0.0.1:8000"
echo "Swagger: http://127.0.0.1:8000/docs"
echo
echo "Press Ctrl+C to stop all services."

# Monitor running services

while true; do

    for pid in "${PIDS[@]}"; do
        if ! kill -0 "$pid" 2>/dev/null; then
            echo "A MISA service stopped unexpectedly."
            exit 1
        fi
    done

    sleep 2
done