"""Text chunking utilities shared by ingestion and evaluation."""
from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    index: int


def split_into_chunks(text: str, chunk_size: int = 1800, overlap: int = 200) -> list[Chunk]:
    """Split text into overlapping character-based chunks, breaking on paragraph
    boundaries where possible so we don't cut a sentence in half."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buffer = ""

    for para in paragraphs:
        if len(buffer) + len(para) + 2 <= chunk_size:
            buffer = f"{buffer}\n\n{para}" if buffer else para
        else:
            if buffer:
                chunks.append(buffer)
            if len(para) > chunk_size:
                for start in range(0, len(para), chunk_size - overlap):
                    chunks.append(para[start:start + chunk_size])
                buffer = ""
            else:
                buffer = para
    if buffer:
        chunks.append(buffer)

    # add overlap between consecutive chunks
    overlapped: list[str] = []
    for i, c in enumerate(chunks):
        if i == 0:
            overlapped.append(c)
        else:
            tail = chunks[i - 1][-overlap:]
            overlapped.append(f"{tail}\n\n{c}")

    return [Chunk(text=c, index=i) for i, c in enumerate(overlapped)]
