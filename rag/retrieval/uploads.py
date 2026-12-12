"""Documents uploaded through the API: parsed, chunked, embedded and kept in their own Chroma index (storage/uploads_db).

The five built-in papers are never touched. Every uploaded chunk carries a doc_id, so a question can be limited to one document.
"""

import hashlib
import tempfile
import time
from pathlib import Path

import chromadb

from rag.config import MAX_DOCUMENTS, UPLOADS_DIR
from rag.ingest.chunker import chunk_pages
from rag.ingest.loader import SUPPORTED, load_document
from rag.retrieval.store import COLLECTION, Corpus, model

corpus = Corpus(chromadb.PersistentClient(path=str(UPLOADS_DIR)).get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"}))


class UploadError(Exception):
    """The file cannot be used; the message is safe to show to the person who uploaded it."""


def _summary(doc_id: str) -> dict | None:
    metas = corpus.collection.get(where={"doc_id": doc_id}, include=["metadatas"])["metadatas"]
    if not metas:
        return None
    return {"document_id": doc_id, "filename": metas[0]["source"], "pages": len({m["page"] for m in metas}), "chunks": len(metas)}


def exists(doc_id: str) -> bool:
    return bool(corpus.collection.get(where={"doc_id": doc_id}, limit=1)["ids"])


def list_documents() -> list[dict]:
    metas = corpus.collection.get(include=["metadatas"])["metadatas"]
    docs: dict[str, dict] = {}
    for m in metas:
        d = docs.setdefault(m["doc_id"], {"document_id": m["doc_id"], "filename": m["source"], "pages": set(), "chunks": 0})
        d["pages"].add(m["page"])
        d["chunks"] += 1
    return [{**d, "pages": len(d["pages"])} for d in sorted(docs.values(), key=lambda d: d["filename"].lower())]


def add_document(filename: str, data: bytes, batch_size: int = 64) -> dict:
    """Index one uploaded file. The same bytes uploaded twice give the same document_id and are stored once."""
    name = Path(filename or "").name  # never trust a path from the client
    suffix = Path(name).suffix.lower()
    if suffix not in SUPPORTED:
        raise UploadError(f"unsupported file type {suffix or '(none)'}; use one of {', '.join(sorted(SUPPORTED))}")
    if not data:
        raise UploadError("the file is empty")

    doc_id = hashlib.sha1(data).hexdigest()[:12]
    started = time.perf_counter()
    existing = _summary(doc_id)
    if existing:
        return {**existing, "already_uploaded": True, "seconds": 0.0}
    if len({d["document_id"] for d in list_documents()}) >= MAX_DOCUMENTS:
        raise UploadError(f"the limit of {MAX_DOCUMENTS} stored documents is reached; delete one first")

    with tempfile.TemporaryDirectory() as tmp:  # the PDF reader wants a real file
        path = Path(tmp) / ("upload" + suffix)
        path.write_bytes(data)
        try:
            pages = load_document(str(path), name)
        except Exception as e:  # a corrupt or password-protected file
            raise UploadError(f"could not read the file ({type(e).__name__})") from e
    chunks = chunk_pages(pages)
    if not chunks:
        raise UploadError("no text could be extracted from the file (a scanned PDF needs OCR first)")

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        texts = [c["text"] for c in batch]
        corpus.collection.add(
            ids=[f"{doc_id}-{c['idx']}" for c in batch],
            documents=texts,
            embeddings=model.encode(texts, normalize_embeddings=True).tolist(),
            metadatas=[{"source": c["source"], "page": c["page"], "idx": c["idx"], "doc_id": doc_id} for c in batch],
        )
    corpus.forget()
    return {**_summary(doc_id), "already_uploaded": False, "seconds": round(time.perf_counter() - started, 2)}


def delete_document(doc_id: str) -> bool:
    if not exists(doc_id):
        return False
    corpus.collection.delete(where={"doc_id": doc_id})
    corpus.forget()
    return True
