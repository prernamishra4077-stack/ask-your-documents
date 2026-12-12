import json

from rag.config import EVAL_SET, REPORTS_DIR
from rag.pipeline import NO_EVIDENCE, answer

# Words that a correct answer must contain (all of them, case-insensitive).
# An empty list means "no reliable keyword": read the answer yourself.
EXPECTED = {
    "How many layers does BERT base have?": ["12"],
    "How many parameters does BERT large have?": ["340"],
    "Which corpora was BERT pre-trained on?": ["BooksCorpus"],
    "What does BERT's next sentence prediction task do?": [],
    "How many identical layers does the Transformer encoder stack?": ["6"],
    "How many attention heads does the base Transformer use?": ["8"],
    "How much faster is SBERT than BERT at finding the most similar pair in 10,000 sentences?": ["5 seconds"],
    "What is SBERT's default pooling strategy?": ["mean"],
    "What does DPR stand for in the RAG paper?": ["dense passage retriev"],
    "How many tokens was Llama 2 pretrained on?": ["2 trillion"],
    "What range of model sizes does Llama 2 come in?": ["7", "70"],
    "How did Llama 2 change the context length compared with Llama 1?": ["doubl"],
}


def main() -> None:
    data = json.load(open(EVAL_SET))
    rows, report = [], ["# Answer-level evaluation\n"]

    for it in data["answerable"]:
        res = answer(it["q"])
        keys = EXPECTED.get(it["q"], [])
        text = res["answer"]
        if not keys:
            verdict = "CHECK"  # needs a human read
        elif all(k.lower() in text.lower() for k in keys):
            verdict = "PASS"
        else:
            verdict = "FAIL"
        rows.append(("answerable", verdict, it["q"], text))
        cites = ", ".join(f"{s['source']} p.{s['page']}" for s in res["sources"])
        report.append(f"## [{verdict}] {it['q']}\n\n{text}\n\nsources: {cites}\n")

    for kind, qs in [("off-topic", data["out_of_scope"]), ("not in papers", data["on_topic_but_unanswerable"])]:
        for q in qs:
            text = answer(q)["answer"]
            verdict = "PASS" if text.strip().startswith(NO_EVIDENCE[:30]) else "FAIL"
            rows.append((kind, verdict, q, text))
            report.append(f"## [{verdict}] ({kind}) {q}\n\n{text}\n")

    for kind, verdict, q, text in rows:
        print(f"{verdict:5} {kind:13} {q[:70]:70} -> {text[:60]!r}")
    for kind in ("answerable", "off-topic", "not in papers"):
        sub = [r for r in rows if r[0] == kind]
        print(f"{kind:14}: {sum(r[1] == 'PASS' for r in sub)} PASS, {sum(r[1] == 'CHECK' for r in sub)} CHECK, {sum(r[1] == 'FAIL' for r in sub)} FAIL (of {len(sub)})")

    out = REPORTS_DIR / "eval_answers_report.md"
    out.write_text("\n".join(report), encoding="utf-8")
    print(f"full answers + sources: {out}")


if __name__ == "__main__":
    main()
