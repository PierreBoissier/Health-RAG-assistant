"""Thin wrapper around the Qdrant client for the health_docs collection."""
import os
from dataclasses import dataclass

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from common.embeddings import VECTOR_SIZE

COLLECTION_NAME = "health_docs"


@dataclass
class RetrievedChunk:
    text: str
    source: str
    title: str
    score: float


def get_client() -> QdrantClient:
    url = os.environ.get("QDRANT_URL", "http://localhost:6333")
    return QdrantClient(url=url)


def ensure_collection(client: QdrantClient) -> None:
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )


def upsert_chunks(client: QdrantClient, points: list[PointStruct]) -> None:
    client.upsert(collection_name=COLLECTION_NAME, points=points)


def search(client: QdrantClient, query_vector: list[float], top_k: int = 5) -> list[RetrievedChunk]:
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    ).points
    return [
        RetrievedChunk(
            text=r.payload["text"],
            source=r.payload["source"],
            title=r.payload["title"],
            score=r.score,
        )
        for r in results
    ]
