from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class Source(BaseModel):
    title: str
    source: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]
