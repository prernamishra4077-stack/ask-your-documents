import re
from collections import Counter
from pathlib import Path

import pymupdf4llm


def _shape(line: str) -> str:
    """A line with its digits masked, so 'Page 3' and 'Page 4' count as the same running header."""
    return re.sub(r"\d+", "#", line.strip())


def _clean(text: str, repeated: set[str]) -> str:
    lines = [l for l in text.splitlines() if _shape(l) not in repeated]
    lines = [l for l in lines if "|" in l or re.search(r"\w", l) or not l.strip()]  # drop lines like ``` or ---
    nonempty = [i for i, l in enumerate(lines) if l.strip()]
    for i in nonempty[-1:] + nonempty[:1]:  # a bare number as the first or last line of a page is a page number
        if re.fullmatch(r"\d{1,3}", lines[i].strip()):
            lines[i] = ""
    return "\n".join(lines).strip()


def load_pdf(path: str) -> list[dict]:
    """Return one dict per page: {"text": cleaned markdown, "source": file name, "page": 1-based number}."""
    texts = [p["text"] for p in pymupdf4llm.to_markdown(path, page_chunks=True)]
    seen = Counter(s for t in texts for s in {_shape(l) for l in t.splitlines() if l.strip()})
    # short non-table lines that repeat on many pages are running headers / footers
    repeated = {s for s, n in seen.items() if n >= max(3, 0.4 * len(texts)) and len(s) < 100 and "|" not in s}

    source = Path(path).name
    pages = [{"text": _clean(t, repeated), "source": source, "page": i} for i, t in enumerate(texts, start=1)]
    return [p for p in pages if p["text"]]


PAGE_CHARS = 3000  # text and Word files have no pages, so they are cut into sections of about this size
SUPPORTED = {".pdf", ".txt", ".md", ".docx"}


def _sections(text: str, source: str) -> list[dict]:
    """Cut plain text into pseudo-pages on paragraph boundaries, so every chunk still has a section number to cite."""
    pages, current = [], ""
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if current and len(current) + len(para) > PAGE_CHARS:
            pages.append(current)
            current = ""
        current = (current + "\n\n" + para).strip()
    if current:
        pages.append(current)
    return [{"text": t, "source": source, "page": i} for i, t in enumerate(pages, start=1)]


def _docx_text(path: str) -> str:
    from docx import Document  # imported here so the rest of the project works without python-docx

    doc = Document(path)
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:  # tables are added after the paragraphs (their exact position in the file is not kept)
        parts += [" | ".join(cell.text.strip() for cell in row.cells) for row in table.rows]
    return "\n\n".join(p for p in parts if p.strip())


def load_document(path: str, name: str | None = None) -> list[dict]:
    """Like load_pdf, for any supported file type (.pdf, .txt, .md, .docx). name is what citations show."""
    suffix = Path(path).suffix.lower()
    name = name or Path(path).name
    if suffix == ".pdf":
        pages = load_pdf(path)
        return [{**p, "source": name} for p in pages]
    if suffix in (".txt", ".md"):
        return _sections(Path(path).read_text(encoding="utf-8", errors="replace"), name)
    if suffix == ".docx":
        return _sections(_docx_text(path), name)
    raise ValueError(f"unsupported file type {suffix!r}; use one of {sorted(SUPPORTED)}")


if __name__ == "__main__":
    from rag.config import DATA_DIR

    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        pages = load_pdf(str(pdf))
        print(f"{pdf.name}: {len(pages)} pages")
    print(pages[1]["text"][:300])
