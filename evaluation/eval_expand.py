import json
import time

from evaluation.eval_retrieval import norm
from evaluation.eval_synthesis import covered
from rag.config import EVAL_SET
from rag.ingest.chunker import count_tokens
from rag.pipeline import RERANK_MIN
from rag.retrieval.retrieve import retrieve

CONFIGS = {
    "F baseline (no rewrites)": dict(expand=False),
    "3 rewrites, score vs all queries": dict(expand=True, combine="max"),
    "3 rewrites, score vs own query": dict(expand=True, combine="own"),
    "2 rewrites, score vs own query": dict(expand=True, combine="own", n_rewrites=2),
}


def main() -> None:
    data = json.load(open(EVAL_SET))
    factoid, synth = data["answerable"], data["synthesis"]
    results = {}

    print("(rewrites are read from the cache, so seconds below are local compute only, not the Azure rewrite call)\n")
    print(f"{'config':34} {'factoid':>8} {'synthesis pass':>15} {'concepts':>9} {'avg tokens':>11} {'sec/question':>13}")
    for name, cfg in CONFIGS.items():
        hits_ok, tokens, seconds = 0, 0, 0.0
        for it in factoid:
            t = time.perf_counter()
            ps = retrieve(it["q"], **cfg)
            seconds += time.perf_counter() - t
            tokens += sum(count_tokens(p["text"]) for p in ps)
            snippets = it["must_contain"] if isinstance(it["must_contain"], list) else [it["must_contain"]]
            hits_ok += any(norm(s) in norm(p["text"]) for s in snippets for p in ps)
        passed, found_total, per_q = 0, 0, {}
        for it in synth:
            t = time.perf_counter()
            ps = retrieve(it["q"], **cfg)
            seconds += time.perf_counter() - t
            tokens += sum(count_tokens(p["text"]) for p in ps)
            flags = covered(it["concepts"], " ".join(p["text"] for p in ps))
            per_q[it["id"]] = f"{sum(flags)}/{len(flags)}"
            found_total += sum(flags)
            passed += sum(flags) >= it["min"]
        results[name] = per_q
        n = len(factoid) + len(synth)
        print(f"{name:34} {hits_ok:>5}/{len(factoid)} {passed:>12}/{len(synth)} {found_total:>9} {tokens / n:>11.0f} {seconds / n:>13.2f}")

    print("\nConcepts found per synthesis question at top-5:")
    print(f"{'':34} " + " ".join(f"{it['id']:>4}" for it in synth))
    for name, per_q in results.items():
        print(f"{name:34} " + " ".join(f"{per_q[it['id']]:>4}" for it in synth))

    print(f"\nRefusal gate (score against the user's own question; cutoff {RERANK_MIN}):")
    for label, qs in [("answerable", [i["q"] for i in factoid + synth]), ("refuse-worthy", data["out_of_scope"] + [i["q"] for i in data["partial_or_missing"]])]:
        for name in ("F baseline (no rewrites)", "3 rewrites, score vs own query"):
            scores = [retrieve(q, **CONFIGS[name])[0]["best_rerank_score"] for q in qs]
            edge = min(scores) if label == "answerable" else max(scores)
            print(f"  {label:14} {name:34} {'lowest' if label == 'answerable' else 'highest'} score {edge:6.2f}")


if __name__ == "__main__":
    main()
