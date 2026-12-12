import os

from sentence_transformers import CrossEncoder

from rag import config  # noqa: F401  (loads .env before the model name is read)

RERANK_MODEL = os.getenv("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")

# Loaded once at import time, same reason as the tokenizer and embedding model.
reranker = CrossEncoder(RERANK_MODEL, max_length=512)


def rerank(question: str, hits: list[dict], k: int = 5, fuse: bool = False, rrf_k: int = 60) -> list[dict]:
    """Score each (question, chunk) pair together and keep the k best.

    fuse=False: order by the cross-encoder score alone.
    fuse=True:  order by Reciprocal Rank Fusion of the cross-encoder rank and the incoming (first-stage) rank,
                so one harsh cross-encoder verdict cannot bury a chunk the first stage ranked highly.
    Every returned hit carries best_rerank_score = the highest cross-encoder score among ALL candidates,
    which is what the refusal gate should use (the top fused hit is not always the top-scoring one).
    """
    if not hits:
        return []
    scores = [float(s) for s in reranker.predict([(question, h["text"]) for h in hits])]
    best = max(scores)
    order = range(len(hits))
    if fuse:
        rr_rank = {i: r for r, i in enumerate(sorted(order, key=lambda i: scores[i], reverse=True), 1)}
        key = lambda i: 1 / (rrf_k + i + 1) + 1 / (rrf_k + rr_rank[i])  # i + 1 is the first-stage rank
    else:
        key = lambda i: scores[i]
    ranked = sorted(order, key=key, reverse=True)
    return [{**hits[i], "rerank_score": scores[i], "best_rerank_score": best} for i in ranked[:k]]


if __name__ == "__main__":
    from rag.retrieval.store import search

    q = "How many layers does BERT base have?"
    for r in rerank(q, search(q, k=30)):
        print(f"{r['rerank_score']:.2f}  (cosine {r['score']:.2f})  {r['source']} p.{r['page']}  {r['text'][:80]!r}")
