"""Parse, chunk, embed and store every PDF in data/. Safe to rerun: chunks already stored are skipped.

    python -m scripts.build_index
"""

from rag.retrieval.store import index_pdfs, search

if __name__ == "__main__":
    index_pdfs()
    for q in ["How many layers does BERT base have?", "What is the capital of France?"]:
        print(f"\nQ: {q}")
        for r in search(q, k=3):
            print(f"  {r['score']:.2f}  {r['source']} p.{r['page']}  {r['text'][:90]!r}")
