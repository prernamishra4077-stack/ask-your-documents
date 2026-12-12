import json
import re
import sys

from rag.config import EVAL_SET, REPORTS_DIR
from rag.pipeline import NO_EVIDENCE, RERANK_MIN, answer
from rag.retrieval.rerank import rerank
from rag.retrieval.store import hybrid_search


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower().replace("’", "'")


def covered(concepts: list[list[str]], text: str) -> list[bool]:
    """One flag per concept: True if any acceptable wording appears in the text."""
    t = norm(text)
    return [any(norm(alt) in t for alt in alts) for alts in concepts]


def retrieval_check(items: list[dict], k_small: int = 5, k_big: int = 8) -> None:
    """No LLM involved: how many concepts appear in the passages we would send?"""
    print(f"Retrieval coverage (concepts found in the passages; needed = 'min')\n")
    print(f"{'id':4} {'need':>4} {'k=' + str(k_small):>5} {'k=' + str(k_big):>5}  missing at k={k_small}")
    for it in items:
        hits = rerank(it["q"], hybrid_search(it["q"], k=30), k=k_big)
        small = covered(it["concepts"], " ".join(h["text"] for h in hits[:k_small]))
        big = covered(it["concepts"], " ".join(h["text"] for h in hits))
        missing = [alts[0] for alts, ok in zip(it["concepts"], small) if not ok]
        print(f"{it['id']:4} {it['min']:>4} {sum(small):>3}/{len(small)} {sum(big):>3}/{len(big)}  {missing}")


def answer_check(items: list[dict], extra: list[dict]) -> None:
    """Calls Azure through answer(). Writes the full answers for a human read."""
    report = ["# Synthesis evaluation\n"]
    for it in items:
        res = answer(it["q"])
        flags = covered(it["concepts"], res["answer"])
        verdict = "PASS" if sum(flags) >= it["min"] else "FAIL"
        found = [alts[0] for alts, ok in zip(it["concepts"], flags) if ok]
        print(f"{verdict:4} {it['id']:4} concepts {sum(flags)}/{len(flags)} (need {it['min']})  {it['q'][:60]}")
        report.append(f"## [{verdict}] {it['id']} {it['q']}\n\nconcepts found: {found}\n\n{res['answer']}\n")
    for it in extra:
        res = answer(it["q"])
        refused = res["answer"].strip().startswith(NO_EVIDENCE[:30])
        print(f"CHECK {it['id']:4} {'refused' if refused else 'answered'}  {it['q'][:60]}")
        report.append(f"## [CHECK] {it['id']} {it['q']}\n\nnote: {it['note']}\n\n{res['answer']}\n")
    out = REPORTS_DIR / "eval_synthesis_report.md"
    out.write_text("\n".join(report), encoding="utf-8")
    print(f"full answers: {out}")


if __name__ == "__main__":
    data = json.load(open(EVAL_SET))
    retrieval_check(data["synthesis"])
    print(f"\n(refusal gate: best rerank score must be >= {RERANK_MIN})")
    if "--answers" in sys.argv:  # costs Azure calls, so it is opt-in
        print()
        answer_check(data["synthesis"], data["partial_or_missing"])
