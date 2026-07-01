"""LLM provider abstraction.

Two interchangeable backends, selected at runtime via the LLM_PROVIDER env var:
  - "ollama"    : free, self-hosted model running in its own container — no API
                  key needed, good for local dev and for the portfolio demo.
  - "anthropic" : Claude API — swap to this for production quality/latency by
                  setting LLM_PROVIDER=anthropic and ANTHROPIC_API_KEY, nothing
                  else in the codebase needs to change.
"""
from abc import ABC, abstractmethod

import requests
from anthropic import Anthropic

from .config import settings


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        ...


class OllamaProvider(LLMProvider):
    def __init__(self) -> None:
        self._url = settings.ollama_url
        self._model = settings.ollama_model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        # CPU inference on a modest machine can take minutes for a full
        # context + generation pass — a short timeout here just turns a slow
        # but successful answer into a spurious 500.
        response = requests.post(
            f"{self._url}/api/chat",
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "stream": False,
                "options": {"num_predict": 512},
            },
            timeout=600,
        )
        response.raise_for_status()
        return response.json()["message"]["content"]


class AnthropicProvider(LLMProvider):
    def __init__(self) -> None:
        self._client = Anthropic(api_key=settings.anthropic_api_key)
        self._model = settings.anthropic_model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return "".join(block.text for block in response.content if block.type == "text")


def get_llm_provider() -> LLMProvider:
    if settings.llm_provider == "ollama":
        return OllamaProvider()
    if settings.llm_provider == "anthropic":
        return AnthropicProvider()
    raise ValueError(f"Unknown LLM_PROVIDER: {settings.llm_provider!r}")
