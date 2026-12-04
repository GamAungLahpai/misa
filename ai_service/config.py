import os
from pathlib import Path

from dotenv import load_dotenv


# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
CHROMA_PATH = BASE_DIR / "storage" / "chroma"

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Flask configuration
FLASK_BASE_URL = os.getenv(
    "FLASK_BASE_URL",
    "http://127.0.0.1:5000"
)

# MCP configuration
MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8001/mcp"
)

# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_GATEWAY_MODEL = os.getenv(
    "GROQ_GATEWAY_MODEL",
    "openai/gpt-oss-20b"
)

GROQ_REASONING_MODEL = os.getenv(
    "GROQ_REASONING_MODEL",
    "openai/gpt-oss-120b"
)