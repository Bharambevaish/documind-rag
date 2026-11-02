"""
config.py - loads all settings in ONE place.

Every other module does `from src.config import settings` instead of reading
environment variables itself. That way:
  * secrets (the API key) never live in the code or in Git,
  * changing a setting never means hunting through the code,
  * bad values are caught early with a clear error message.

Where settings come from (first match wins):
  1. Streamlit secrets - `.streamlit/secrets.toml` locally, or the "Secrets" box
     in Streamlit Community Cloud when deployed.
  2. Environment variables / the `.env` file - normal local use.
  3. The defaults below.

Run `python -m src.config` to print the loaded settings.
"""

import os
from dataclasses import dataclass, fields
from pathlib import Path

from dotenv import load_dotenv

# Project root = the folder that contains `src/`. Building paths from here means
# the app works no matter which folder you start it from.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Read key=value pairs from `.env` into environment variables.
# Real environment variables win over .env (override=False), which is handy
# on servers where you set secrets in the hosting dashboard instead.
load_dotenv(PROJECT_ROOT / ".env", override=False)

# Default model for each provider, used when MODEL_NAME is left empty.
# (Groq retired its Llama 3 chat models in 2026; Qwen3 followed our citation
# format most reliably in testing. Alternative: "openai/gpt-oss-20b".)
DEFAULT_MODELS = {
    "groq": "qwen/qwen3.8-27b",
    "ollama": "llama3",
}


@dataclass(frozen=True)  # frozen = settings can't be changed by accident at runtime
class Settings:
    # --- LLM ---
    llm_provider: str
    groq_api_key: str
    model_name: str
    ollama_base_url: str

    # --- Retrieval ---
    top_k: int

    # --- Public demo mode (true on Streamlit Cloud, false locally) ---
    demo_mode: bool

    # --- Demo limits (only applied when demo_mode is true) ---
    demo_max_upload_mb: int = 5      # per file
    demo_max_uploads: int = 3        # files per browser session
    demo_max_questions: int = 20     # questions per browser session

    # --- Fixed project settings (from PLAN.md, not meant to change per user) ---
    embedding_model: str = "all-MiniLM-L6-v2"
    chunk_size: int = 800
    chunk_overlap: int = 150
    # If even the BEST chunk scores below this cosine similarity, the question is
    # unrelated to the documents, so we skip the LLM and answer "not found".
    # Chosen by measurement: real questions scored 0.34-0.72, unrelated ones 0.08-0.14.
    similarity_threshold: float = 0.25

    # --- Paths ---
    chroma_dir: Path = PROJECT_ROOT / "data" / "chroma"
    sample_docs_dir: Path = PROJECT_ROOT / "data" / "sample_docs"
    log_file: Path = PROJECT_ROOT / "logs" / "queries.jsonl"

    def masked_api_key(self) -> str:
        """Show only the last 4 characters so the key is never printed in full."""
        if not self.groq_api_key:
            return "(not set)"
        return "*" * 8 + self.groq_api_key[-4:]


def _read_setting(name: str, default: str = "") -> str:
    """
    Look up one setting: Streamlit secrets first, then environment variables / .env.

    Reading `st.secrets` raises an error when there is no secrets.toml file
    (the normal case locally), so we catch it and fall back to the environment.
    """
    try:
        import streamlit as st

        if name in st.secrets:
            return str(st.secrets[name]).strip()
    except Exception:
        pass  # no secrets file (or Streamlit not installed) -> use .env / env vars
    return os.getenv(name, default).strip()


def _read_int(name: str, default: int) -> int:
    """Read an integer setting, with a clear error if it isn't a number."""
    raw = _read_setting(name)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f"{name} must be a whole number, got '{raw}'") from None


def _read_bool(name: str, default: bool = False) -> bool:
    """Read a true/false setting. Accepts true/false, yes/no, 1/0 (any case)."""
    raw = _read_setting(name).lower()
    if not raw:
        return default
    return raw in {"true", "1", "yes", "on"}


def load_settings() -> Settings:
    """Read secrets / environment, apply defaults, validate, and return a Settings object."""
    demo_mode = _read_bool("DEMO_MODE", False)

    provider = _read_setting("LLM_PROVIDER", "groq").lower()
    if provider not in DEFAULT_MODELS:
        raise ValueError(f"LLM_PROVIDER must be 'groq' or 'ollama', got '{provider}'")
    # The public demo runs on Streamlit Cloud, where there is no Ollama server.
    if demo_mode:
        provider = "groq"

    top_k = _read_int("TOP_K", 4)
    if top_k < 1:
        raise ValueError(f"TOP_K must be at least 1, got {top_k}")

    api_key = _read_setting("GROQ_API_KEY")
    # Treat the placeholder from .env.example / secrets.toml.example as "not set".
    if api_key == "your_groq_api_key_here":
        api_key = ""

    return Settings(
        llm_provider=provider,
        groq_api_key=api_key,
        model_name=_read_setting("MODEL_NAME") or DEFAULT_MODELS[provider],
        ollama_base_url=_read_setting("OLLAMA_BASE_URL", "http://localhost:11434"),
        top_k=top_k,
        demo_mode=demo_mode,
    )


# Load once when the module is first imported; everyone shares this object.
settings = load_settings()


def reload_settings() -> bool:
    """
    Re-read the settings into the shared `settings` object. Returns True if anything changed.

    Streamlit Cloud applies edited Secrets WITHOUT restarting the app, but `settings`
    was built once at import time - so without this, a key added after startup is
    never seen. app.py calls this at the top of every run (it's just a dict lookup).
    We update the object in place because other modules hold a reference to it.
    """
    fresh = load_settings()
    if fresh == settings:
        return False
    for field in fields(Settings):
        object.__setattr__(settings, field.name, getattr(fresh, field.name))  # bypass frozen=True
    return True


def secret_names() -> list[str]:
    """Names (never values) of the Streamlit secrets this app can see - for error messages."""
    try:
        import streamlit as st

        return sorted(st.secrets.keys())
    except Exception:
        return []  # no secrets file


if __name__ == "__main__":
    # Phase 1 test: print the loaded config (with the API key masked).
    print("DocuMind configuration")
    print("-" * 40)
    print(f"LLM provider     : {settings.llm_provider}")
    print(f"Model name       : {settings.model_name}")
    print(f"Groq API key     : {settings.masked_api_key()}")
    print(f"Ollama URL       : {settings.ollama_base_url}")
    print(f"Top-K            : {settings.top_k}")
    print(f"Demo mode        : {settings.demo_mode}")
    print(f"Embedding model  : {settings.embedding_model}")
    print(f"Chunk size       : {settings.chunk_size} chars (overlap {settings.chunk_overlap})")
    print(f"Min similarity   : {settings.similarity_threshold}")
    print(f"Chroma dir       : {settings.chroma_dir}")
    print(f"Log file         : {settings.log_file}")

    if settings.llm_provider == "groq" and not settings.groq_api_key:
        print("\nWARNING: GROQ_API_KEY is not set. Add it to your .env file "
              "(or to Secrets on Streamlit Cloud).")
