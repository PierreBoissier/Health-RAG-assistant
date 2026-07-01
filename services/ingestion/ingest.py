"""Ingestion pipeline: raw docs -> chunks -> embeddings -> Qdrant.

Run locally:      python services/ingestion/ingest.py
Run in Docker/K8s: this is the entrypoint of the ingestion image, also used
                   by the periodic CronJob (see k8s/ingestion-cronjob.yaml).
"""
import logging
import os
import uuid
from pathlib import Path

from loaders import load_documents
from qdrant_client.models import PointStruct

from common.chunking import split_into_chunks
from common.embeddings import embed_passages
from common.vectorstore import ensure_collection, get_client, upsert_chunks

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ingest")

RAW_DIR = Path(os.environ.get("RAW_DATA_DIR", "data/raw"))
BATCH_SIZE = 64


def main() -> None:
    client = get_client()
    ensure_collection(client)

    docs = load_documents(RAW_DIR)
    log.info("Loaded %d source documents from %s", len(docs), RAW_DIR)
    if not docs:
        log.warning("No documents found — add .txt/.pdf files to %s", RAW_DIR)
        return

    total_chunks = 0
    for doc in docs:
        chunks = split_into_chunks(doc["text"])
        if not chunks:
            continue

        for batch_start in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[batch_start:batch_start + BATCH_SIZE]
            vectors = embed_passages([c.text for c in batch])
            points = [
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vector,
                    payload={
                        "text": chunk.text,
                        "title": doc["title"],
                        "source": doc["source"],
                        "chunk_index": chunk.index,
                    },
                )
                for chunk, vector in zip(batch, vectors)
            ]
            upsert_chunks(client, points)
            total_chunks += len(points)

        log.info("Indexed %d chunks from %s", len(chunks), doc["source"])

    log.info("Done. %d chunks indexed in total.", total_chunks)


if __name__ == "__main__":
    main()
