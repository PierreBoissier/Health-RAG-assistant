import os


class Settings:
    # "ollama" (gratuit, self-hosted, pour le dev/démo) ou "anthropic" (payant,
    # pour la production) — voir services/api/app/llm.py
    llm_provider: str = os.environ.get("LLM_PROVIDER", "ollama")

    ollama_url: str = os.environ.get("OLLAMA_URL", "http://localhost:11434")
    ollama_model: str = os.environ.get("OLLAMA_MODEL", "qwen2.5:1.5b")

    anthropic_api_key: str = os.environ.get("ANTHROPIC_API_KEY", "")
    anthropic_model: str = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")

    top_k: int = int(os.environ.get("RAG_TOP_K", "5"))
    # Kept smaller by default so prompt processing stays fast on CPU-only,
    # memory-constrained self-hosted setups (see OllamaProvider). Raise it
    # freely once running against the Anthropic API in production.
    max_context_chars: int = int(os.environ.get("RAG_MAX_CONTEXT_CHARS", "4000"))


settings = Settings()
