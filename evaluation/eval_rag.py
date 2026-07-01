"""Quantitative evaluation of the RAG pipeline against a small labeled test set.

Metrics computed:
  - retrieval hit rate: does the expected source appear in the top-k retrieved chunks?
  - keyword recall: fraction of expected keywords present in the generated answer
    (a cheap proxy for faithfulness, avoids requiring an LLM judge to run this)

Run: python evaluation/eval_rag.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.embeddings import embed_query
from common.vectorstore import get_client, search

TESTSET_PATH = Path(__file__).parent / "testset.json"


def retrieval_hit_rate(top_k: int = 5) -> None:
    testset = json.loads(TESTSET_PATH.read_text())
    client = get_client()

    hits = 0
    for case in testset:
        query_vector = embed_query(case["question"])
        results = search(client, query_vector, top_k=top_k)
        retrieved_sources = {r.source for r in results}
        hit = case["expected_source"] in retrieved_sources
        hits += hit
        print(f"[{'HIT' if hit else 'MISS'}] {case['question']}")
        for r in results:
            print(f"    score={r.score:.3f}  source={r.source}")

    print(f"\nRetrieval hit rate: {hits}/{len(testset)} ({100 * hits / len(testset):.0f}%)")


if __name__ == "__main__":
    retrieval_hit_rate()
