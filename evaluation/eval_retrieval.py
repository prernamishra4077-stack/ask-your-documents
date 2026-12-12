import json
import re

from rag.config import EVAL_SET
from rag.ingest.chunker import count_tokens
from rag.pipeline import RERANK_MIN
from rag.retrieval.rerank import rerank
from rag.retrieval.store import expand, hybrid_search, search


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


# Each strategy turns a question into the list of passages that would be sent to the LLM.
STRATEGIES = {
    "A vector top-5": lambda q: search(q, 5),
    "B vector top-5 + neighbours": lambda q: expand(search(q, 5)),
    "C vector top-30 -> rerank top-5": lambda q: rerank(q, search(q, 30), 5),
    "D rerank top-5 + neighbours": lambda q: expand(rerank(q, search(q, 30), 5)),
    "E hybrid top-5": lambda q: hybrid_search(q, 5),
    "F hybrid top-30 -> rerank top-5": lambda q: rerank(q, hybrid_search(q, 30), 5),
    "G hybrid -> rerank top-5 + neighbours": lambda q: expand(rerank(q, hybrid_search(q, 30), 5)),
    "H hybrid -> rerank fused top-5": lambda q: rerank(q, hybrid_search(q, 30), 5, fuse=True),
    "F7 hybrid -> rerank top-7": lambda q: rerank(q, hybrid_search(q, 30), 7),
    "H7 hybrid -> rerank fused top-7": lambda q: rerank(q, hybrid_search(q, 30), 7, fuse=True),
}


def main():
    data = json.load(open(EVAL_SET))
    items = data["answerable"]

    print(f"Answerable questions: {len(items)}   (hit = answer sentence is inside the passages sent to the LLM)\n")
    print(f"{'strategy':36} {'hits':>6} {'avg passages':>13} {'avg tokens':>11}")
    misses = {}
    for name, fn in STRATEGIES.items():
        hits, n_pass, n_tok = 0, 0, 0
        for it in items:
            ps = fn(it["q"])
            n_pass += len(ps)
            n_tok += sum(count_tokens(p["text"]) for p in ps)
            snippets = it["must_contain"] if isinstance(it["must_contain"], list) else [it["must_contain"]]
            if any(norm(s) in norm(p["text"]) for s in snippets for p in ps):  # any acceptable wording counts
                hits += 1
            else:
                misses.setdefault(name, []).append(it["q"])
        print(f"{name:36} {hits:>3}/{len(items):<2} {n_pass / len(items):>13.1f} {n_tok / len(items):>11.0f}")

    print("\nMissed questions per strategy:")
    for name, qs in misses.items():
        print(f"  {name}")
        for q in qs:
            print(f"    - {q}")

    print(f"\nRefusal gate (best rerank score must be < {RERANK_MIN} to refuse):")
    for q in data["out_of_scope"] + data["on_topic_but_unanswerable"]:
        top = rerank(q, hybrid_search(q, 30), 1)[0]["best_rerank_score"]
        kind = "off-topic " if q in data["out_of_scope"] else "on-topic  "
        print(f"  {kind} {'REFUSED' if top < RERANK_MIN else 'passes gate':12} top score {top:.2f}  {q}")


if __name__ == "__main__":
    main()
