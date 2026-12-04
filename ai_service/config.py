import os

from dotenv import load_dotenv

load_dotenv()

FLASK_BASE_URL = os.getenv(
    "FLASK_BASE_URL",
    "http://127.0.0.1:5000"
)