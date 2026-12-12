from concurrent.futures import ThreadPoolExecutor

from rag.retrieval.query_expand import expand_queries
from rag.retrieval.rerank import rerank
from rag.retrieval import uploads
from rag.retrieval.store import papers


def _key(hit: dict) -> tuple:
    return (hit["source"], hit["idx"])


def retrieve(question: str, k: int = 5, expand: bool = False, combine: str = "own", per_query: int = 15, n_rewrites: int = 2, reserve: int = 3, stats: dict | None = None, doc_id: str | None = None) -> list[dict]:
    """Hybrid search -> cross-encoder rerank, optionally with LLM-rewritten extra queries.

    expand=False is strategy F: hybrid top-30 for the question, reranked, top k.
    expand=True adds the top `per_query` hybrid hits of each rewritten query to the candidate pool, then
      combine="own":      each candidate is scored only against the queries that found it (fewest cross-encoder calls)
      combine="max":      every candidate is scored against the question and every rewrite
      combine="original": every candidate is scored against the user's own question only
    The rewrite is an Azure call, so it runs in a thread while the local search for the question itself runs.
    reserve: the question's own top `reserve` hits are always kept, so rewrites can add evidence but never push it out.
    doc_id: search only this uploaded document (None = the five built-in papers).
    best_rerank_score is always the best score of the question's own 30 candidates against the question, so the
    refusal gate cannot be raised by a rewrite (an off-topic question gets off-topic rewrites).
    """
    def hybrid_search(query: str, k: int) -> list[dict]:
        return (uploads.corpus if doc_id else papers).hybrid_search(query, k=k, doc_id=doc_id)

    with ThreadPoolExecutor(max_workers=1) as executor:
        pending = executor.submit(expand_queries, question, n_rewrites, stats) if expand else None
        base = hybrid_search(question, k=30)
        if not base:
            return []
        base_scored = rerank(question, base, k=len(base))
        rewrites = pending.result() if pending else []

    per_query_hits = {question: base}
    for q in rewrites:
        per_query_hits.setdefault(q, hybrid_search(q, k=per_query))

    pool = {}
    for hits in per_query_hits.values():
        for h in hits:
            pool.setdefault(_key(h), h)

    final = {}

    def keep_best(scored: list[dict]) -> None:
        for h in scored:
            final[_key(h)] = max(final.get(_key(h), float("-inf")), h["rerank_score"])

    if combine == "own":
        for q, hits in per_query_hits.items():
            keep_best(base_scored if q == question else rerank(q, hits, k=len(hits)))
    else:
        everything = list(pool.values())
        for q in [question] if combine == "original" else list(per_query_hits):
            keep_best(rerank(q, everything, k=len(everything)))

    guaranteed = [_key(h) for h in base_scored[:reserve]] if rewrites else []
    rest = [key for key in sorted(final, key=final.get, reverse=True) if key not in guaranteed]
    ranked = sorted(guaranteed + rest[: k - len(guaranteed)], key=final.get, reverse=True)
    return [{**pool[key], "rerank_score": final[key], "best_rerank_score": base_scored[0]["rerank_score"]} for key in ranked]
