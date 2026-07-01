import os


class Settings:
    anthropic_api_key: str = os.environ.get("ANTHROPIC_API_KEY", "")
    anthropic_model: str = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")
    top_k: int = int(os.environ.get("RAG_TOP_K", "5"))
    max_context_chars: int = int(os.environ.get("RAG_MAX_CONTEXT_CHARS", "8000"))


settings = Settings()
