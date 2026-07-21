"""Configuration for Incident Commander backend."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-5.6")  # Using hackathon GPT-5.6 credits

# Database
BASE_DIR = Path(__file__).parent
DATABASE_URL = str(BASE_DIR / "db" / "incident_commander.db")

# Mock data path
MOCK_DATA_DIR = BASE_DIR / "mock_data"

# CORS
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
