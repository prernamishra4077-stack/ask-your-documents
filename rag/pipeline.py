import os
import time

from rag.llm import client
from rag.retrieval.retrieve import retrieve

RERANK_MIN = -5.0  # measured: answerable questions scored >= -4.1 (casual and multi-part ones are lowest), off-topic ones <= -5.6 or refused by the prompt
NO_EVIDENCE = "I don't have enough evidence in the provided papers to answer that."
INCOMPLETE = "[[INCOMPLETE]]"  # the model appends this when the passages answer only part of the question; answer() strips it
RETRY_REFUSED_MIN = 0.0  # adaptive mode also retries an LLM refusal when the best evidence score is this high: right topic, probably wrong wording

SYSTEM_PROMPT = f"""You answer questions using ONLY the numbered context passages provided.
- Cite the passages you use like [1] or [2][3].
- If the passages do not contain the answer, reply exactly: {NO_EVIDENCE}
- Never use outside knowledge.
- Quote numbers and names exactly as the passages write them. Do not calculate, convert or combine figures that the passages do not state themselves (for example, do not work out "N times faster" from two timings).
- If the passages leave a main part of the question unanswered, give the part they do answer, say what is missing, and end your reply with the exact line {INCOMPLETE}
- If the passages answer the main question and only a minor detail is missing, answer it and mention that detail in a sentence, but do not add the {INCOMPLETE} line.
- Prefer a passage that states or defines the fact directly over one that only mentions it in passing."""

def is_refusal(text: str) -> bool:
    return text.strip().startswith(NO_EVIDENCE[:30])


def _search(question: str, k: int, expand: bool, doc_id: str | None) -> tuple[list[dict], float, dict]:
    """Retrieval half of one pass. Returns (hits, best evidence score, stats with seconds/tokens of the steps so far)."""
    stats: dict = {}
    started = time.perf_counter()
    hits = retrieve(question, k=k, expand=expand, stats=stats, doc_id=doc_id)  # hybrid top-30 (+ 2 LLM query rewrites when expand) -> cross-encoder top-k
    stats["retrieve_s"] = time.perf_counter() - started  # includes waiting for the rewrite call, which runs alongside the local search
    for key in ("rewrite_s", "rewrite_in", "rewrite_out"):
        stats.setdefault(key, 0)
    stats.update(answer_s=0.0, answer_in=0, answer_out=0)
    best = hits[0]["best_rerank_score"] if hits else float("-inf")
    return hits, best, stats


def _messages(question: str, hits: list[dict]) -> list[dict]:
    context = "\n\n".join(f"[{i}] ({h['source']} p.{h['page']})\n{h['text']}" for i, h in enumerate(hits, 1))
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]


def _sources(hits: list[dict]) -> list[dict]:
    return [{"n": i, "source": h["source"], "page": h["page"], "score": round(h["rerank_score"], 2), "text": h["text"]} for i, h in enumerate(hits, 1)]


def _gate_closed(best: float, hits: list[dict], k: int, doc_id: str | None) -> bool:
    """True when the evidence is too weak to even ask the LLM. The gate is skipped for a small uploaded document:
    when fewer than k passages came back, all of the document is already in the context, so there is nothing to filter."""
    whole_document = bool(doc_id) and 0 < len(hits) < k
    return best < RERANK_MIN and not whole_document


def _gated(best: float) -> dict:  # nothing relevant was found, so the LLM is not even called
    return {"answer": NO_EVIDENCE, "sources": [], "incomplete": False, "best": best}


def _attempt(question: str, k: int, expand: bool, doc_id: str | None = None) -> tuple[dict, dict]:
    """One retrieve + answer pass. Returns (result, stats); stats holds seconds and token counts per step."""
    hits, best, stats = _search(question, k, expand, doc_id)
    if _gate_closed(best, hits, k, doc_id):
        return _gated(best), stats

    started = time.perf_counter()
    resp = client().chat.completions.create(
        model=os.environ["AZURE_OPENAI_MODEL"],  # for Azure this is the *deployment* name
        # temperature=0,
        messages=_messages(question, hits),
    )
    stats.update(answer_s=time.perf_counter() - started, answer_in=resp.usage.prompt_tokens, answer_out=resp.usage.completion_tokens)
    text = resp.choices[0].message.content
    return {"answer": text.replace(INCOMPLETE, "").strip(), "incomplete": INCOMPLETE in text, "best": best, "sources": _sources(hits)}, stats


HOLD_BACK = len(INCOMPLETE) + 4  # while streaming, keep the last characters back so a trailing [[INCOMPLETE]] marker is never shown


def _attempt_stream(question: str, k: int, expand: bool, doc_id: str | None = None):
    """Like _attempt, but a generator: yields {"type": "token", "text": ...} events and returns (result, stats)."""
    hits, best, stats = _search(question, k, expand, doc_id)
    if _gate_closed(best, hits, k, doc_id):
        return _gated(best), stats

    started = time.perf_counter()
    stream = client().chat.completions.create(
        model=os.environ["AZURE_OPENAI_MODEL"],
        messages=_messages(question, hits),
        stream=True,
        stream_options={"include_usage": True},  # the last chunk carries the token counts
    )
    text, sent, usage = "", 0, None
    for chunk in stream:
        usage = chunk.usage or usage
        if not chunk.choices or not chunk.choices[0].delta.content:
            continue
        text += chunk.choices[0].delta.content
        if len(text) - HOLD_BACK > sent:
            yield {"type": "token", "text": text[sent : len(text) - HOLD_BACK]}
            sent = len(text) - HOLD_BACK
    visible = text.replace(INCOMPLETE, "").rstrip()
    if len(visible) > sent:
        yield {"type": "token", "text": visible[sent:]}
    stats.update(answer_s=time.perf_counter() - started, answer_in=usage.prompt_tokens if usage else 0, answer_out=usage.completion_tokens if usage else 0)
    return {"answer": visible.strip(), "incomplete": INCOMPLETE in text, "best": best, "sources": _sources(hits)}, stats


def answer(question: str, k: int = 5, mode: str = "adaptive", stats: dict | None = None, doc_id: str | None = None) -> dict:
    """mode="plain":    hybrid search + rerank, one LLM call.
    mode="always":   query rewrites on every question.
    mode="adaptive": plain first. The question is retried with rewrites only if the answer says it is missing
                     information, or the LLM refused although the evidence score is >= RETRY_REFUSED_MIN. A gate refusal
                     is never retried, and weak evidence (off-topic questions) never pays for a rewrite.
    stats, when given, is filled with the summed seconds and token counts of every pass.
    doc_id: answer from this uploaded document only (None = the five built-in papers)."""
    result, total = _attempt(question, k, expand=(mode == "always"), doc_id=doc_id)
    total["retried"] = False
    refused_on_topic = is_refusal(result["answer"]) and result["best"] >= RETRY_REFUSED_MIN
    if mode == "adaptive" and (result["incomplete"] or refused_on_topic):
        retry, extra = _attempt(question, k, expand=True, doc_id=doc_id)
        for key in ("retrieve_s", "rewrite_s", "rewrite_in", "rewrite_out", "answer_s", "answer_in", "answer_out"):
            total[key] += extra[key]
        total["retried"] = True
        if not is_refusal(retry["answer"]):  # a retry that found nothing must not replace a partial answer
            result = retry
    if stats is not None:
        stats.update(total)
    return {"answer": result["answer"], "sources": result["sources"], "retried": total["retried"]}


def answer_stream(question: str, k: int = 5, mode: str = "adaptive", stats: dict | None = None, doc_id: str | None = None):
    """Same decisions as answer(), as a generator of events: status, token, reset (a retry starts: clear the text so far)
    and a final done event whose answer is authoritative (a retry that finds nothing keeps the first, partial answer)."""
    yield {"type": "status", "message": "Searching the papers..."}
    result, total = yield from _attempt_stream(question, k, expand=(mode == "always"), doc_id=doc_id)
    total["retried"] = False
    if mode == "adaptive" and (result["incomplete"] or (is_refusal(result["answer"]) and result["best"] >= RETRY_REFUSED_MIN)):
        yield {"type": "reset", "message": "The first answer looked incomplete, searching again with rewritten queries..."}
        retry, extra = yield from _attempt_stream(question, k, expand=True, doc_id=doc_id)
        for key in ("retrieve_s", "rewrite_s", "rewrite_in", "rewrite_out", "answer_s", "answer_in", "answer_out"):
            total[key] += extra[key]
        total["retried"] = True
        if not is_refusal(retry["answer"]):
            result = retry
    if stats is not None:
        stats.update(total)
    yield {"type": "done", "answer": result["answer"], "sources": result["sources"], "retried": total["retried"], "stats": total}


if __name__ == "__main__":
    import sys

    result = answer(" ".join(sys.argv[1:]) or "How many layers does BERT base have?")
    print(result["answer"])
    for s in result["sources"]:
        print(f"\n[{s['n']}] {s['source']} p.{s['page']} (rerank score {s['score']})\n{s['text']}")
