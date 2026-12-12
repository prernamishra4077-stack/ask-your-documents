import re

from rag.ingest.chunker import chunk_pages, count_tokens

SENTENCE = "The model reads the passage and writes a short answer about it. "


def pages():
    return [
        {"source": "a.pdf", "page": 1, "text": SENTENCE * 80},
        {"source": "a.pdf", "page": 2, "text": SENTENCE * 40},
        {"source": "b.pdf", "page": 1, "text": SENTENCE * 5},
    ]


def test_chunks_never_cross_pages_and_keep_their_page_number():
    chunks = chunk_pages(pages())
    assert {(c["source"], c["page"]) for c in chunks} == {("a.pdf", 1), ("a.pdf", 2), ("b.pdf", 1)}
    assert all(c["text"].strip() for c in chunks)


def test_idx_counts_chunks_in_reading_order():
    chunks = chunk_pages(pages())
    assert [c["idx"] for c in chunks] == list(range(len(chunks)))


def test_chunks_respect_the_token_limit():
    assert all(count_tokens(c["text"]) <= 200 + 30 for c in chunk_pages(pages()))  # a chunk is at most max_tokens plus the carried overlap


def test_long_page_is_split_and_short_page_is_one_chunk():
    chunks = chunk_pages(pages())
    assert sum(c["page"] == 1 and c["source"] == "a.pdf" for c in chunks) > 1
    assert sum(c["source"] == "b.pdf" for c in chunks) == 1


def test_neighbouring_chunks_overlap():
    text = " ".join(f"Sentence number {i} describes topic {i} of the paper." for i in range(120))  # distinct, so a shared sentence proves overlap
    first, second = chunk_pages([{"source": "a.pdf", "page": 1, "text": text}])[:2]
    last_sentence_of_first = re.split(r"(?<=\.)\s+", first["text"].strip())[-1]
    assert last_sentence_of_first in second["text"]
