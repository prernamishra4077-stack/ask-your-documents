import argparse
import json
import re

from rag.config import EVAL_SET, REPORTS_DIR
from rag.pipeline import answer, is_refusal
from rag.retrieval import query_expand
from rag.retrieval.retrieve import retrieve

query_expand.USE_CACHE = False  # every rewrite pays its real Azure latency, so the timings are honest

CONFIGS = {"plain": "plain", "always rewrite": "always", "adaptive": "adaptive"}
UNSURE = ("do not", "does not", "don't", "doesn't", "not identify", "no evidence", "cannot")


def clean(text: str) -> str:
    return re.sub(r"\s*_\._\s*", ".", text).lower()  # the PDF text renders "0.1" as "0 _._ 1"; undo that before matching


def matched(groups: list[list[str]], text: str) -> list[bool]:
    t = clean(text)
    return [any(alt.lower() in t for alt in alts) for alts in groups]


def run(item: dict, mode: str) -> dict:
    stats: dict = {}
    res = answer(item["q"], mode=mode, stats=stats)
    refused = is_refusal(res["answer"])
    if "groups" in item:  # answerable: must not refuse and must contain enough of the expected facts
        flags = matched(item["groups"], res["answer"])
        verdict = "PASS" if (not refused and sum(flags) >= item["min"]) else ("REFUSED" if refused else "FAIL")
    else:  # should not be answered: an exact refusal, or an honest "the passages do not say" with none of the forbidden facts
        t = clean(res["answer"])
        honest = any(u in t for u in UNSURE) and not any(f in t for f in item["forbid"])
        verdict = "PASS" if (refused or honest) else "FAIL"
    stats["total_s"] = stats["retrieve_s"] + stats["answer_s"]
    stats["total_tokens"] = stats["rewrite_in"] + stats["rewrite_out"] + stats["answer_in"] + stats["answer_out"]
    return {"id": item["id"], "q": item["q"], "verdict": verdict, "answer": res["answer"], **stats}


def avg(rows: list[dict], field: str) -> float:
    return sum(r[field] for r in rows) / len(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--set", default=str(EVAL_SET), help="question file (default: eval_set.json)")
    parser.add_argument("--answerable", default="casual", help="key holding questions that should be answered")
    parser.add_argument("--refuse", default="casual_refuse", help="key holding questions that should be refused")
    parser.add_argument("--tag", default="casual", help="prefix of the report files")
    args = parser.parse_args()

    data = json.load(open(args.set))
    data["casual"], data["casual_refuse"] = data[args.answerable], data[args.refuse]
    items = data["casual"] + data["casual_refuse"]
    retrieve(items[0]["q"], expand=False)  # warm up the local models so the first question is not unfairly slow

    results = {name: [] for name in CONFIGS}
    for item in items:  # alternate configs per question so Azure's latency drifts hit all of them equally
        for name, mode in CONFIGS.items():
            row = run(item, mode)
            results[name].append(row)
            print(f"{row['id']:4} {name:15} {row['verdict']:8} total {row['total_s']:5.1f}s tokens {row['total_tokens']:5d}{'  (retried with rewrites)' if row['retried'] else ''}", flush=True)
    (REPORTS_DIR / f"eval_{args.tag}_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    n_ans = len(data["casual"])
    lines = ["# Casual-question evaluation\n", "## Summary (averages per question)\n", "| | " + " | ".join(CONFIGS) + " |", "| --- | " + " | ".join("---" for _ in CONFIGS) + " |"]
    cells = {}
    for name, rows in results.items():
        answerable, refuse = rows[:n_ans], rows[n_ans:]
        calls = [r for r in rows if r["answer_s"] > 0]
        cells[name] = {
            "Answerable passed": f"{sum(r['verdict'] == 'PASS' for r in answerable)}/{n_ans}",
            "False refusals": str(sum(r["verdict"] == "REFUSED" for r in answerable)),
            "Refusals correct": f"{sum(r['verdict'] == 'PASS' for r in refuse)}/{len(refuse)}",
            "Questions retried with rewrites": str(sum(r["retried"] for r in rows)),
            "Retrieval seconds (incl. waiting for rewrites)": f"{avg(rows, 'retrieve_s'):.2f}",
            "Answer call seconds (questions that reach the LLM)": f"{avg(calls, 'answer_s'):.2f}",
            "**Total seconds per question**": f"**{avg(rows, 'total_s'):.2f}**",
            "Rewrite tokens (in + out)": f"{avg(rows, 'rewrite_in'):.0f} + {avg(rows, 'rewrite_out'):.0f}",
            "Answer tokens (in + out)": f"{avg(rows, 'answer_in'):.0f} + {avg(rows, 'answer_out'):.0f}",
            "**Total tokens per question**": f"**{avg(rows, 'total_tokens'):.0f}**",
        }
    for label in next(iter(cells.values())):
        lines.append(f"| {label} | " + " | ".join(cells[name][label] for name in CONFIGS) + " |")

    lines.append("\n## Per question\n\n| ID | Question | " + " | ".join(CONFIGS) + " | Seconds | Tokens |\n| --- | --- | " + " | ".join("---" for _ in CONFIGS) + " | --- | --- |")
    for rows in zip(*results.values()):
        flag = " (retried)" if rows[2]["retried"] else ""
        lines.append(f"| {rows[0]['id']} | {rows[0]['q']} | " + " | ".join(r["verdict"] + (flag if r is rows[2] else "") for r in rows) + " | " + " / ".join(f"{r['total_s']:.1f}" for r in rows) + " | " + " / ".join(str(r["total_tokens"]) for r in rows) + " |")

    lines.append("\n## Answers (read these; keyword checks can be fooled)\n")
    for rows in zip(*results.values()):
        lines.append(f"### {rows[0]['id']} {rows[0]['q']}\n")
        for name, r in zip(CONFIGS, rows):
            lines.append(f"**{name} [{r['verdict']}]:** {r['answer']}\n")
    (REPORTS_DIR / f"eval_{args.tag}_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n" + "\n".join(lines[:15]))
    print(f"report: {REPORTS_DIR / f'eval_{args.tag}_report.md'}")


if __name__ == "__main__":
    main()
