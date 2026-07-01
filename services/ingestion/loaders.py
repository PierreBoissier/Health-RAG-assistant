"""Loads raw documents (.txt, .pdf) from a directory into (title, source, text) tuples."""
from pathlib import Path

from pypdf import PdfReader


def load_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n\n".join(page.extract_text() or "" for page in reader.pages)


def load_documents(raw_dir: Path) -> list[dict]:
    """Returns a list of {title, source, text} dicts, one per file found in raw_dir."""
    docs = []
    for path in sorted(raw_dir.glob("**/*")):
        if path.suffix.lower() == ".txt":
            text = load_txt(path)
        elif path.suffix.lower() == ".pdf":
            text = load_pdf(path)
        else:
            continue
        if not text.strip():
            continue
        docs.append({"title": path.stem, "source": path.name, "text": text})
    return docs
