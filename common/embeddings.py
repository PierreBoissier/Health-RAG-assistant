"""Wraps a multilingual sentence-transformers model (works on French medical text).

Uses the E5 convention: queries must be prefixed with "query: " and passages
with "passage: " for the model to produce well-separated embeddings.
Reference: https://huggingface.co/intfloat/multilingual-e5-base
"""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-base"
VECTOR_SIZE = 768


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME)


def embed_passages(texts: list[str]) -> list[list[float]]:
    model = _get_model()
    prefixed = [f"passage: {t}" for t in texts]
    return model.encode(prefixed, normalize_embeddings=True).tolist()


def embed_query(text: str) -> list[float]:
    model = _get_model()
    return model.encode(f"query: {text}", normalize_embeddings=True).tolist()
