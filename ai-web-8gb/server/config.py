# File: server/config.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # === MODALITÀ DI ESECUZIONE ('local' o 'remote') ===
    EXECUTION_MODE: str = "remote"  # <-- Cambia in "local" per usare Ollama 8B

    # === BACKEND ===
    PROJECT_NAME: str = "GENESIS Engine 2.0"
    API_V1_STR: str = "/v1"
    DATA_PATH: str = os.path.join(os.getcwd(), "data")
    DB_PATH: str = os.path.join(DATA_PATH, "ai_consciousness.db")

    # === HTTP client ===
    CLIENT_TIMEOUT: float = 120.0

    # === OLLAMA (modelli locali) ===
    OLLAMA_URL: str = "http://127.0.0.1:11435"
    PLANNER_MODEL: str = "llama3:8b"
    ANALYST_MODEL: str = "llama3:8b"
    SYNTHESIZER_MODEL_LOCAL: str = "llama3:8b"

    # === API REMOTE (Groq) ===
    REMOTE_API_URL: str = "https://api.groq.com/openai/v1/chat/completions"
    GROQ_API_KEY: str | None = None
    # LA CORREZIONE È QUI
    REMOTE_MODEL: str = "llama-3.3-70b-versatile" 

    # === GEMINI / API KEY (Opzionale) ===
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-1.5-pro"

    # === TAVILY (motore di ricerca) ===
    TAVILY_API_KEY: str | None = None
    TAVILY_ENDPOINT: str = "https://api.tavily.com/search"

    # === DEBUG ===
    DEBUG_MODE: bool = True

    # --- Configurazione per Pydantic ---
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        extra = 'ignore'

# Istanza unica
settings = Settings()