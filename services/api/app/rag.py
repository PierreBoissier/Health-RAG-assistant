"""Core RAG logic: retrieve relevant chunks from Qdrant, then ask an LLM to
answer strictly from that context, with numbered citations."""
from common.embeddings import embed_query
from common.vectorstore import RetrievedChunk, get_client, search

from .config import settings
from .llm import get_llm_provider

SYSTEM_PROMPT = """Tu es un assistant d'information santé qui répond UNIQUEMENT à partir \
des extraits de documents fournis dans le contexte ci-dessous. Règles strictes :

1. N'utilise aucune connaissance médicale en dehors du contexte fourni.
2. Cite tes sources en utilisant leur numéro entre crochets, par ex. [1], [2].
3. Si le contexte ne permet pas de répondre, dis-le explicitement au lieu d'inventer.
4. Termine systématiquement ta réponse par : "Ceci est une information générale, \
pas un avis médical. Consultez un professionnel de santé pour toute décision médicale."
"""


def build_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for i, c in enumerate(chunks, start=1):
        parts.append(f"[{i}] Source: {c.title} ({c.source})\n{c.text}")
    return "\n\n---\n\n".join(parts)


def answer_question(question: str) -> tuple[str, list[RetrievedChunk]]:
    client = get_client()
    query_vector = embed_query(question)
    chunks = search(client, query_vector, top_k=settings.top_k)

    if not chunks:
        return (
            "Aucun document indexé ne permet de répondre à cette question. "
            "Lancez d'abord le pipeline d'ingestion.",
            [],
        )

    context = build_context(chunks)[: settings.max_context_chars]

    llm = get_llm_provider()
    answer = llm.generate(SYSTEM_PROMPT, f"Contexte:\n{context}\n\nQuestion: {question}")
    return answer, chunks
