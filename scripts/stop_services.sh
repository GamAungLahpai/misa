#!/usr/bin/env bash

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

PID_FILE="$ROOT_DIR/.run/misa.pid"

if [[ ! -f "$PID_FILE" ]]; then
    echo "MISA is not running through the launcher."
    exit 0
fi

pid="$(cat "$PID_FILE")"

if [[ ! "$pid" =~ ^[0-9]+$ ]] || [[ "$pid" -le 1 ]]; then
    echo "Invalid launcher process ID."
    exit 1
fi

command="$(ps -ww -p "$pid" -o command= 2>/dev/null || true)"

if [[ "$command" != *"scripts/start_services.sh"* ]]; then
    echo "MISA launcher process could not be verified."
    exit 1
fi

kill -TERM "$pid"

echo "Shutdown requested."