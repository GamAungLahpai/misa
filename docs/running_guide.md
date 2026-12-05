# MISA — Running Guide

[Documentation Index](README.md)

## Requirements

- Python virtual environment located at `.venv/`.
- Installed project dependencies.
- Initialized databases.
- Configured environment variables.
- macOS or Linux (Windows users can use WSL with a Linux virtual environment).

## Starting Services

From the project root, grant execution permissions:

```bash
chmod +x scripts/start_services.sh scripts/stop_services.sh
```

Start all backend services:

```bash
./scripts/start_services.sh
```

The launcher manages startup order, readiness checks, logging,
and process monitoring.

## Service Endpoints

| Service | Port |
|---|---:|
| Flask Backend | 5000 |
| FastAPI AI Service | 8000 |
| MCP Server | 8001 |
| Course Agent | 8002 |
| Feedback Agent | 8003 |
| Study Advisor Agent | 8004 |

FastAPI documentation: http://127.0.0.1:8000/docs

## Service Logs

Individual service logs are stored in `logs/`.

```bash
tail -f logs/*.log
```

## Stopping Services

Press `Ctrl+C` in the launcher terminal or execute:

```bash
./scripts/stop_services.sh
```

## Troubleshooting

If port 5000 is occupied by macOS Control Center, disable
AirPlay Receiver under System Settings > General > AirDrop & Handoff.

## Platform Compatibility

The Bash launcher has been verified on macOS and is intended
for Linux-compatible environments. Native Windows execution
is not supported.