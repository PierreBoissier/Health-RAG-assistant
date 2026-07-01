from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .rag import answer_question
from .schemas import QueryRequest, QueryResponse, Source

app = FastAPI(title="Health RAG Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    answer, chunks = answer_question(request.question)
    return QueryResponse(
        answer=answer,
        sources=[Source(title=c.title, source=c.source, score=c.score) for c in chunks],
    )
