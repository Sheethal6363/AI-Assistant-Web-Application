import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file if present
load_dotenv(BASE_DIR / ".env")

class Config:
    """Application configuration setup."""
    
    # Secret Key for Flask Session security
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev_secret_key_change_in_production_12345")
    
    # Instance directory for SQLite database
    INSTANCE_PATH = BASE_DIR / "instance"
    INSTANCE_PATH.mkdir(parents=True, exist_ok=True)
    
    # Database Configuration (Use explicit forward-slashed absolute path for SQLite)
    db_url = os.environ.get("DATABASE_URL", "")
    if not db_url or db_url.startswith("sqlite:///instance/"):
        db_file = INSTANCE_PATH / 'chatbot.db'
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_file.as_posix()}"
    else:
        SQLALCHEMY_DATABASE_URI = db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # AI Provider Settings ('openai', 'gemini', or 'mock')
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "openai").lower()
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

    
    # Default Generic System Prompt
    DEFAULT_SYSTEM_PROMPT = os.environ.get(
        "SYSTEM_PROMPT",
        "You are a versatile, intelligent, accurate, and friendly AI assistant. "
        "Rules:\n"
        "- Provide clear, helpful answers across any domain including science, history, general knowledge, writing, math, and programming.\n"
        "- Explain complex topics simply using examples when appropriate.\n"
        "- Use Markdown formatting for headings, bullet points, and code blocks.\n"
        "- If you are uncertain about factual information, clearly state your uncertainty."
    )
    
    # Maximum conversation history context messages sent to AI
    MAX_CONTEXT_MESSAGES = int(os.environ.get("MAX_CONTEXT_MESSAGES", "10"))
    
    # Debug Mode
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1", "t")

class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "test_secret_key"
    AI_PROVIDER = "mock"
