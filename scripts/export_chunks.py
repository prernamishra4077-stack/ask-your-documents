"""Write every chunk of every paper to storage/chunks/ as markdown, to check by eye whether chunks are meaningful.

    python -m scripts.export_chunks
"""

import shutil

from rag.config import CHUNKS_DIR, DATA_DIR
from rag.ingest.chunker import chunk_pages, count_tokens
from rag.ingest.loader import load_pdf

OUT = CHUNKS_DIR


def flags(text: str, n_tokens: int) -> list[str]:
    """Cheap heuristics for chunks that are probably vague. A flag is a hint to read it, not a verdict."""
    found = []
    body = text.replace(" ", "").replace("\n", "")
    if n_tokens < 40:
        found.append("tiny")
    if body and sum(c.isdigit() for c in body) / len(body) > 0.4 or "<br>" in text:
        found.append("table/number-heavy")
    if text.lstrip()[:1].islower():
        found.append("starts mid-sentence")
    return found


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)  # always rebuilt from the PDFs, never edited by hand
    OUT.mkdir(parents=True)
    report =["# Chunk report\n", "Flags are heuristics: open the paper file and read the flagged chunks.\n"]

    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        chunks = chunk_pages(load_pdf(str(pdf)))
        sizes = [count_tokens(c["text"]) for c in chunks]
        lines = [f"# {pdf.name}: {len(chunks)} chunks\n"]
        flagged = {}
        for c, n in zip(chunks, sizes):
            f = flags(c["text"], n)
            for name in f:
                flagged.setdefault(name, []).append(c["idx"])
            tag = f"  FLAGS: {', '.join(f)}" if f else ""
            lines.append(f"## idx {c['idx']} | page {c['page']} | {n} tokens{tag}\n\n{c['text']}\n\n---\n")
        (OUT / f"{pdf.stem}.md").write_text("\n".join(lines), encoding="utf-8")

        report.append(f"\n## {pdf.name}")
        report.append(f"- chunks: {len(chunks)}, tokens min/avg/max: {min(sizes)}/{sum(sizes) // len(sizes)}/{max(sizes)}")
        for name, idxs in flagged.items():
            report.append(f"- {name}: {len(idxs)} chunks (idx {', '.join(map(str, idxs[:15]))}{' ...' if len(idxs) > 15 else ''})")

    (OUT / "_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.md')))} files to {OUT}/")


if __name__ == "__main__":
    main()
