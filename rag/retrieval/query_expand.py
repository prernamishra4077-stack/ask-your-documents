import json
import os
import time

from rag.config import EXPANSIONS_CACHE
from rag.llm import client

CACHE = EXPANSIONS_CACHE  # same question -> same rewrites, and no repeat Azure calls
USE_CACHE = True  # timing evals set this to False so every rewrite pays its real Azure latency

EXPAND_PROMPT = """You rewrite a question into search queries for a search engine over excerpts of research papers.
Write 3 short queries that use the concrete terms the papers themselves would use (method names, hyperparameters, definitions, numbers),
each covering a different part of the question. Do not answer the question and do not add facts of your own.
Reply with JSON only: {"queries": ["...", "...", "..."]}"""


def expand_queries(question: str, n: int = 3, stats: dict | None = None) -> list[str]:
    """stats, when given, is filled with the rewrite call's seconds and token counts (zeros when served from the cache)."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    if USE_CACHE and question in cache:
        if stats is not None:
            stats.update(rewrite_s=0.0, rewrite_in=0, rewrite_out=0, rewrite_cached=True)
        return cache[question][:n]

    started = time.perf_counter()
    resp = client().chat.completions.create(
        model=os.environ["AZURE_OPENAI_MODEL"],
        messages=[{"role": "system", "content": EXPAND_PROMPT}, {"role": "user", "content": question}],
        response_format={"type": "json_object"},
    )
    if stats is not None:
        stats.update(rewrite_s=time.perf_counter() - started, rewrite_in=resp.usage.prompt_tokens, rewrite_out=resp.usage.completion_tokens, rewrite_cached=False)
    try:
        queries = [q for q in json.loads(resp.choices[0].message.content)["queries"] if isinstance(q, str) and q.strip()]
    except (ValueError, KeyError, TypeError):
        return []  # a bad reply just means "no expansion"; it is not cached so the next call retries

    if queries:
        cache[question] = queries
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    return queries[:n]


if __name__ == "__main__":
    import sys

    for q in expand_queries(" ".join(sys.argv[1:]) or "What training objectives and optimization techniques are described for improving the performance of LLaMA models?"):
        print("-", q)
