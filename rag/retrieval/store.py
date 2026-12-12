import hashlib
import os
import re
from pathlib import Path

import chromadb
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from rag.config import CHROMA_DIR, DATA_DIR
from rag.ingest.chunker import chunk_pages
from rag.ingest.loader import load_pdf

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
model = SentenceTransformer(MODEL_NAME)

# BGE models were trained with this instruction in front of the *question* (never in front of chunks)
QUERY_PREFIX = "Represent this sentence for searching relevant passages: " if "bge" in MODEL_NAME.lower() else ""

# one collection per embedding model: vectors from different models can't be compared with each other
COLLECTION = "papers" if MODEL_NAME.endswith("all-MiniLM-L6-v2") else "papers_" + re.sub(r"[^A-Za-z0-9_-]+", "_", MODEL_NAME.split("/")[-1])

# cosine distance so that similarity = 1 - distance is an easy-to-read score (Chroma defaults to L2)
collection = chromadb.PersistentClient(path=str(CHROMA_DIR)).get_or_create_collection(
    COLLECTION, metadata={"hnsw:space": "cosine"}
)


def chunk_id(chunk: dict) -> str:
    """Same content always gives the same id, so re-running never creates duplicates."""
    key = f"{chunk['source']}|{chunk['page']}|{chunk['text']}"
    return hashlib.sha1(key.encode()).hexdigest()


def index_pdfs(data_dir: Path = DATA_DIR, batch_size: int = 64) -> None:
    chunks = [c for pdf in sorted(Path(data_dir).glob("*.pdf")) for c in chunk_pages(load_pdf(str(pdf)))]
    unique = {chunk_id(c): c for c in chunks}  # identical text on the same page collapses to one entry
    already = set(collection.get(ids=list(unique))["ids"])
    new = [(i, c) for i, c in unique.items() if i not in already]
    print(f"{len(unique)} unique chunks ({len(chunks) - len(unique)} duplicates dropped), {len(already)} already stored, embedding {len(new)}")

    for start in range(0, len(new), batch_size):
        batch = new[start : start + batch_size]
        texts = [c["text"] for _, c in batch]
        collection.add(
            ids=[i for i, _ in batch],
            documents=texts,
            embeddings=model.encode(texts, normalize_embeddings=True).tolist(),
            metadatas=[{"source": c["source"], "page": c["page"], "idx": c["idx"]} for _, c in batch],
        )


def embed_query(query: str):
    return model.encode([QUERY_PREFIX + query], normalize_embeddings=True)[0]


def _tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


class Corpus:
    """One Chroma collection plus a BM25 index over it. The built-in papers and the uploaded documents are
    two corpora, searched in the same way. doc_id limits a search to one uploaded document."""

    def __init__(self, coll):
        self.collection = coll
        self._bm25 = {}  # doc_id (None = the whole collection) -> (BM25 index, stored chunks)

    def forget(self) -> None:
        """Call after chunks were added or removed, so the BM25 index is built again on its next use."""
        self._bm25 = {}

    def search(self, query: str, k: int = 5, q_vec=None, doc_id: str | None = None) -> list[dict]:
        q = [(embed_query(query) if q_vec is None else q_vec).tolist()]  # q_vec lets hybrid_search embed the question only once
        where = {"doc_id": doc_id} if doc_id else None
        res = self.collection.query(query_embeddings=q, n_results=k, where=where)
        return [
            {"text": t, "source": m["source"], "page": m["page"], "idx": m["idx"], "score": 1 - d}
            for t, m, d in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
        ]

    def _bm25_index(self, doc_id: str | None):
        """Built on first use (not at import) so indexing into an empty collection still works."""
        if doc_id not in self._bm25:
            where = {"doc_id": doc_id} if doc_id else None
            chunks = self.collection.get(where=where, include=["documents", "metadatas", "embeddings"])  # stored vectors, so BM25-only hits need no re-embedding
            self._bm25[doc_id] = (BM25Okapi([_tokens(d) for d in chunks["documents"]]) if chunks["documents"] else None, chunks)
        return self._bm25[doc_id]

    def hybrid_search(self, query: str, k: int = 30, rrf_k: int = 60, doc_id: str | None = None) -> list[dict]:
        """Merge vector ranking and BM25 ranking with Reciprocal Rank Fusion: score = sum(1 / (rrf_k + rank))."""
        bm25, stored = self._bm25_index(doc_id)
        if bm25 is None:  # nothing stored (yet)
            return []
        q_vec = embed_query(query)
        vec = self.search(query, k=k, q_vec=q_vec, doc_id=doc_id)
        scores = bm25.get_scores(_tokens(query))
        bm_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]

        fused, by_key = {}, {}
        for rank, h in enumerate(vec, 1):
            key = (h["source"], h["idx"])
            by_key[key] = h
            fused[key] = fused.get(key, 0) + 1 / (rrf_k + rank)
        for rank, i in enumerate(bm_idx, 1):
            m = stored["metadatas"][i]
            key = (m["source"], m["idx"])
            if key not in by_key:  # BM25-only hit: compute its cosine score so downstream code still has one
                by_key[key] = {"text": stored["documents"][i], "source": m["source"], "page": m["page"], "idx": m["idx"],
                               "score": float(stored["embeddings"][i] @ q_vec)}  # both vectors are normalised, so the dot product is the cosine
            fused[key] = fused.get(key, 0) + 1 / (rrf_k + rank)
        return [by_key[key] for key in sorted(fused, key=fused.get, reverse=True)[:k]]


papers = Corpus(collection)  # the five built-in papers


def search(query: str, k: int = 5, q_vec=None) -> list[dict]:
    return papers.search(query, k, q_vec)


def hybrid_search(query: str, k: int = 30, rrf_k: int = 60) -> list[dict]:
    return papers.hybrid_search(query, k, rrf_k)


def expand(hits: list[dict], window: int = 1) -> list[dict]:
    """Add each hit's neighbouring chunks (same paper, idx +/- window).
    Hits stay in relevance order; inside each group chunks are in reading order."""
    seen, out = set(), []
    for h in hits:
        got = collection.get(
            where={"$and": [{"source": h["source"]}, {"idx": {"$gte": h["idx"] - window}}, {"idx": {"$lte": h["idx"] + window}}]}
        )
        group = sorted(zip(got["metadatas"], got["documents"]), key=lambda x: x[0]["idx"])
        for m, t in group:
            if (m["source"], m["idx"]) not in seen:
                seen.add((m["source"], m["idx"]))
                is_hit = m["idx"] == h["idx"]
                out.append({"text": t, "source": m["source"], "page": m["page"], "idx": m["idx"], "score": h["score"] if is_hit else None})
    return out
