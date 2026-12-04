import os

from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
CHROMA_PATH = BASE_DIR / "storage" / "chroma"

load_dotenv()

FLASK_BASE_URL = os.getenv(
    "FLASK_BASE_URL",
    "http://127.0.0.1:5000"
)