import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME: str = os.getenv("DATABASE_NAME", "resume_intelligence")

# Local Ollama / LLM Engine Configuration
LLM_API_KEY: str = os.getenv("LLM_API_KEY", "ollama")
LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", LLM_BASE_URL).rstrip("/")
LLM_MODEL: str = os.getenv("LLM_MODEL") or os.getenv("OLLAMA_MODEL") or "qwen2.5:1.5b"
LLM_TIMEOUT: float = float(os.getenv("LLM_TIMEOUT", "180.0"))
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))
LLM_MAX_RETRIES: int = int(os.getenv("LLM_MAX_RETRIES", "2"))

# Application & Upload Settings
FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
MAX_UPLOAD_MB: int = int(os.getenv("MAX_UPLOAD_MB", "10"))