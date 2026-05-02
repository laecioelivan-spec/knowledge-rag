"""Configurações do projeto via variáveis de ambiente e arquivo .env."""
import os
from pathlib import Path

from pydantic import BaseModel

# Carrega .env na raiz do projeto (não depende do diretório de trabalho atual)
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
try:
    from dotenv import load_dotenv

    load_dotenv(_ENV_FILE)
except ImportError:
    pass


def _env(key: str, default: str = "") -> str:
    v = os.environ.get(key)
    if v is None:
        return default
    return v.strip()


class Settings(BaseModel):
    """Configurações (OPENAI_API_KEY, LLM_MODEL, etc.)."""

    openai_api_key: str = ""
    llm_model: str = "llama3.2"
    embedding_model: str = "all-MiniLM-L6-v2"
    ollama_embedding_model: str = "nomic-embed-text"
    chroma_persist_dir: str = "./chroma_db"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            openai_api_key=_env("OPENAI_API_KEY"),
            llm_model=_env("LLM_MODEL", "llama3.2") or "llama3.2",
            embedding_model=_env("EMBEDDING_MODEL", "all-MiniLM-L6-v2") or "all-MiniLM-L6-v2",
            ollama_embedding_model=_env("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
            or "nomic-embed-text",
            chroma_persist_dir=_env("CHROMA_PERSIST_DIR", "./chroma_db") or "./chroma_db",
        )


def get_settings() -> Settings:
    return Settings.from_env()


def get_documents_dir() -> Path:
    path = Path(__file__).parent.parent / "documents"
    path.mkdir(exist_ok=True)
    return path
