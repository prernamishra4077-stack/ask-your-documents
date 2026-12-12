import re

from transformers import AutoTokenizer

# Loaded once at import time: loading a tokenizer reads files from disk, too slow to repeat per call.
tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")


def count_tokens(text: str) -> int:
    return len(tokenizer.encode(text, add_special_tokens=False))


def hard_split(text: str, max_tokens: int) -> list[str]:
    """Last resort for text with no spaces (e.g. table rows): cut every max_tokens tokens."""
    offsets = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
    return [
        text[offsets[i][0] : offsets[min(i + max_tokens, len(offsets)) - 1][1]]
        for i in range(0, len(offsets), max_tokens)
    ]


def split_units(text: str, max_tokens: int) -> list[str]:
    """Break text into pieces that each fit in max_tokens: paragraph -> sentence -> word window."""
    units = []
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if count_tokens(para) <= max_tokens:
            units.append(para)
            continue
        for sent in re.split(r"(?<=[.!?])\s+", para):
            if count_tokens(sent) <= max_tokens:
                units.append(sent)
                continue
            words, window = sent.split(), []
            for w in words:
                if count_tokens(w) > max_tokens:
                    if window:
                        units.append(" ".join(window))
                        window = []
                    units.extend(hard_split(w, max_tokens))
                    continue
                if window and count_tokens(" ".join(window + [w])) > max_tokens:
                    units.append(" ".join(window))
                    window = []
                window.append(w)
            if window:
                units.append(" ".join(window))
    return units


def overlap_tail(units: list[str], overlap: int) -> str:
    """Text to repeat at the start of the next chunk, never more than `overlap` tokens:
    the last whole sentences that fit; if even the last sentence is too long, only its last words."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n\s*\n", "\n\n".join(units)) if s.strip()]
    tail = []
    for s in reversed(sentences):
        if count_tokens(" ".join([s] + tail)) > overlap:
            break
        tail.insert(0, s)
    if tail:
        return " ".join(tail)
    words = sentences[-1].split() if sentences else []
    taken = []
    for w in reversed(words):
        if count_tokens(" ".join([w] + taken)) > overlap:
            break
        taken.insert(0, w)
    return " ".join(taken)


def chunk_page(text: str, max_tokens: int, overlap: int) -> list[str]:
    chunks, cur, cur_tokens, has_new = [], [], 0, False
    for unit in split_units(text, max_tokens):
        n = count_tokens(unit)
        if cur and cur_tokens + n > max_tokens:
            chunks.append("\n\n".join(cur))
            tail = overlap_tail(cur, overlap)
            t = count_tokens(tail) if tail else 0
            if t + n > max_tokens:  # no room for the overlap next to this unit
                tail, t = "", 0
            cur, cur_tokens, has_new = ([tail] if tail else []), t, False
        cur.append(unit)
        cur_tokens += n
        has_new = True
    if cur and has_new:
        chunks.append("\n\n".join(cur))
    return chunks


def chunk_pages(pages: list[dict], max_tokens: int = 200, overlap: int = 30) -> list[dict]:
    """Chunks never cross a page, so every chunk keeps a correct page number.
    idx counts chunks in reading order within the paper, so neighbours are idx-1 / idx+1."""
    chunks = []
    for p in pages:
        for c in chunk_page(p["text"], max_tokens, overlap):
            chunks.append({"text": c, "source": p["source"], "page": p["page"], "idx": len(chunks)})
    return chunks


if __name__ == "__main__":
    from rag.config import DATA_DIR
    from rag.ingest.loader import load_pdf

    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        chunks = chunk_pages(load_pdf(str(pdf)))
        sizes = [count_tokens(c["text"]) for c in chunks]
        print(f"{pdf.name}: {len(chunks)} chunks, max {max(sizes)} tokens, avg {sum(sizes)//len(sizes)}")
