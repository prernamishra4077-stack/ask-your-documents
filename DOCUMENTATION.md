# Project Documentation: Ask Your Documents

This document explains what was built, how it changed over time and why, and what technology it uses. For quick setup and API examples, see [README.md](README.md).

---

## 1. What the project is

A question-answering system for your own documents: upload a PDF, Word, text or markdown file and ask about it. Five arXiv papers are built in as ready examples. The project started with only those papers (as "RAG over five arXiv papers"); it was renamed once uploads made it general.

| Built-in paper | Title |
| --- | --- |
| attention | *Attention Is All You Need* |
| bert | *BERT* |
| sentence-bert | *Sentence-BERT* |
| rag | *Retrieval-Augmented Generation* |
| llama2 | *Llama 2* |

You ask a question; it finds the relevant passages, asks an Azure OpenAI model to answer **using only those passages**, and cites them as `[1]`, `[2]`, and so on. When the text does not contain the answer, it says so instead of guessing:

> I don't have enough evidence in the provided documents to answer that.

It also has a web page and a streaming endpoint.

---

## 2. How it works

```
PDF -> parse (page by page) -> chunk (200 tokens) -> embed -> Chroma index
                                                              |
Question -> vector search + BM25 keyword search -> fuse (RRF, top 30)
         -> cross-encoder rerank (top k, default 5)
         -> relevance gate, built-in papers only (refuse if best score < -5.0)
         -> Azure OpenAI answer with citations
         -> (adaptive) retry once with LLM query rewrites if incomplete
```

### 2.1 Indexing (done once, at build time)

1. **Parse.** `pymupdf4llm` turns each PDF page into markdown, which keeps tables and headings. Boilerplate (headers, footers, arXiv stamps) is stripped. Page numbers stay correct, so every citation has an exact page.
2. **Chunk.** Recursive splitting into chunks of about 200 tokens, with up to 30 tokens of sentence overlap. A chunk never crosses a page boundary.
3. **Embed.** `BAAI/bge-small-en-v1.5` turns each chunk into a vector (queries get the model's query prefix).
4. **Store.** Vectors and metadata (`source`, `page`, chunk index) go into a Chroma collection using cosine distance.

### 2.2 Answering a question

1. **Hybrid search.** Vector search finds passages with similar meaning. BM25 finds passages with the same words. Vectors catch paraphrases; BM25 catches exact terms such as `AdamW` or `NSP`.
2. **Fusion.** Reciprocal Rank Fusion (RRF, k=60) merges the two ranked lists into the top 30.
3. **Rerank.** A cross-encoder (`cross-encoder/ms-marco-MiniLM-L-6-v2`) reads the question and each candidate together and re-scores them. The top k (default 5) are kept.
4. **Refusal gate.** If the best rerank score is below **-5.0**, the system refuses without calling the language model. Off-topic questions never reach it, which saves cost and prevents invented answers. Uploaded documents skip this gate (see Stage 18).
5. **Answer.** Azure OpenAI gets the question and the numbered passages, with `temperature=0`, and is told to answer only from them and to cite.
6. **Adaptive retry.** The model is told to append `[[INCOMPLETE]]` when the passages do not fully answer the question. If the answer is marked incomplete, or the model refused although the best evidence scored 0.0 or higher, the system retries **once**, adding two LLM-written rewrites of the question to the search. Questions refused by the gate are never retried.

---

## 3. What we did, in order, and why

### Stage 1: Baseline pipeline
Parsing, chunking, embeddings, Chroma, and a first retrieval check. The parser keeps page numbers because citations are worthless without them.

### Stage 2: Choosing the retrieval strategy
Several strategies were compared on a 12-question retrieval set. Hybrid vector + BM25 with RRF was chosen because each half fixes the other's weakness. The comparison table is in the design document.

### Stage 3: Reranking
A cross-encoder reranker was added on top of the fused list. The larger `bge-reranker-base` was tried as well and **tied** with the small MiniLM model at top 5 on our set, so the larger model was dropped: it bought nothing and cost more time. The model is switchable with `RERANK_MODEL` in `.env`.

### Stage 4: Refusal gate and the cutoff change
At first the cutoff was 0.0. It refused some questions that were in fact answerable (**false refusals**). The cutoff was re-checked against labelled answerable and unanswerable questions and **moved to -5.0**. The system now refuses clearly off-topic questions cheaply and lets borderline ones reach the model, which is told to refuse when evidence is missing.

### Stage 5: Answer generation with citations
The Azure OpenAI call was added with a strict prompt: answer only from the passages, cite `[n]`, and use the exact refusal sentence otherwise. Source lists in the output show paper, page and score.

### Stage 6: Query expansion (rewrites)
Vague, everyday-wording questions ("how does that bidirectional thing work") retrieve badly. The LLM now writes 2 short rewrites; they are searched in parallel with the original and merged. Rewrites are cached in `storage/expansions_cache.json`, so a repeated question costs nothing extra.

Using rewrites on **every** question was too slow (about 2x the time) for about one extra correct answer in 37, and sometimes made short precise questions worse (an AdamW question lost its passage). So:

### Stage 7: Adaptive mode (the default)
Start with the plain search. Retry with rewrites **only** if the answer is marked `[[INCOMPLETE]]`, or the model refused despite good evidence. Result: nearly the accuracy of "always rewrite" at close to plain speed (about 4.5 s and 1,200 tokens per question, against 8 to 10 s and 1,350 tokens for always).

### Stage 8: Dropping the LLM judge
An LLM "judge" that checked every answer for gaps was tried. It found 4 gaps, raised false alarms, and cost about 1,200 extra tokens per question. It was **removed**; the cheap `[[INCOMPLETE]]` marker replaced it.

### Stage 9: Held-out evaluation
The first three question sets had been tuned against, so their scores were optimistic. A fresh **held-out set** (30 answerable and 5 must-refuse questions) was written afterwards and not tuned against. Three of the first "failures" turned out to be **wrong labels of mine**, checked against the PDFs and corrected (H7, H17, HR2), with the correction recorded in `evaluation/heldout_set.json`.

### Stage 10: Rewrite merge fix
When rewrites were merged, they sometimes pushed out the plain search's best passages. Now the **top 3 plain results are always kept** (`reserve=3`) and rewrites fill the rest. The measured effect was inconclusive (rewrites differ on every call), but the change is logically safe, so it was kept.

### Stage 11: FastAPI service
`rag/api.py` exposes the pipeline over HTTP, with request validation, clear status codes, and a limit on simultaneous requests (a semaphore, `MAX_CONCURRENT_REQUESTS`, default 2) so a burst cannot exhaust memory or the Azure quota.

### Stage 12: Streaming
`POST /ask/stream` sends the answer word by word as server-sent events (`status`, `token`, `reset`, `done`). Adaptive mode only knows an answer is incomplete after the last token, so the stream **holds back the final few characters** and the `[[INCOMPLETE]]` marker never reaches the client. If a retry happens, a `reset` event tells the client to discard the first answer. The `done` event always carries the authoritative final answer.

### Stage 13: Docker
A `Dockerfile` (python:3.11-slim, CPU-only PyTorch) with the **models and the index built into the image**, so a container starts without downloading anything. It runs as a non-root user. `.env` is **never** copied into the image; `docker-compose.yml` mounts it read-only at run time.

### Stage 14: A front-end, removed, then rebuilt
A page was first added, then removed when you asked for API endpoints only, then added back with new requirements: ask a question, see the top-k passages, and upload any document.

### Stage 15: Document upload
- `POST /documents` accepts `.pdf`, `.docx`, `.txt`, `.md`. The file is parsed, chunked, embedded and stored in a **separate** Chroma index (`storage/uploads_db`), so the five papers are never touched.
- The `document_id` is the first 12 characters of the SHA-1 of the file's bytes, so uploading the same file twice stores it once.
- `document_id` on `/ask` and `/ask/stream` limits both vector and BM25 search to that document. Without it, a question sees only the papers.
- Text, markdown and Word files have no pages, so they are cut into sections of about 3,000 characters, shown as the "page".
- Limits: 20 MB per file (`MAX_UPLOAD_MB`), 20 stored documents (`MAX_DOCUMENTS`). Scanned PDFs are refused (no text; OCR is not built).
- Uploads live in the `rag_uploads` Docker volume and survive restarts and rebuilds.

### Stage 16: Small-document gate exception
A one-paragraph lease was asked "can i keep a dog there"; the lease says pets are not allowed, yet the gate refused it (score about -10) because the -5.0 cutoff was tuned on the papers. For an uploaded document so small that **all of it already fits in the top k**, the gate protects nothing, so it is skipped and the model decides, under its own "answer only from the text" prompt. Hand checks showed it answered the dog question and still refused questions the document could not answer. Large uploads and the papers kept the gate (changed in Stage 18).

### Stage 17: Tests, README and design doc
70 automated tests, a README, and a longer design document were written.

### Stage 18: No score gate for uploaded documents
On a 17-page uploaded guide (60 chunks), answerable questions scored below the cutoff ("which database does it use" -6.11, "what are the problem solved through this project" -6.41, "summarize this document" -9.73) and were refused without the model seeing them. Off-topic questions scored about -11, too close to separate with a safe cutoff. So the gate now applies only to the five papers. For uploads the model decides, at the price of one model call for an off-topic question.

---

## 4. Problems we hit and how they were fixed

| Problem | Cause | Fix |
| --- | --- | --- |
| Answerable questions refused | Gate cutoff 0.0 too strict | Moved to -5.0, checked on labelled sets |
| "Failures" in the held-out run that were not failures | Wrong labels in my question set | Checked against the PDFs, fixed labels, recorded the fix |
| Rewrites pushed out good plain results | Merge treated all results equally | Always keep the plain top 3 |
| `[[INCOMPLETE]]` would leak into streamed answers | Marker arrives at the end of the stream | Hold back the last characters; send `reset` on retry |
| Container crash loop: `NameError: name 'Path' is not defined` | Two imports missing in `api.py`; my scripted text replacement silently did not apply | Added the imports; added `pyflakes` to the checks (it catches what `py_compile` misses) |
| Docker image missing | Image had been pruned | Rebuilt |
| First rebuild died with a BuildKit EOF | Coincided with the host being almost out of memory | Reran successfully; the index step peaks at about 1.2 GB |
| Uploaded documents falsely refused | Gate cutoff tuned on the papers | No score gate for uploads; the model decides |
| Docker commands failing | `DOCKER_HOST` pointed at a nonexistent podman socket | Run docker with `env -u DOCKER_HOST` |
| Upload tests could pollute real storage | Tests shared the real storage path | `conftest.py` sets `STORAGE_DIR` to a temp folder |
| GitHub push `Repository not found`, then `403` | Repo not yet created, then a token without write permission | Create the empty repo; use a classic token with the `repo` scope |

---

## 5. Results

Answers were checked by keyword; the expected facts were taken from the PDFs.

| Question set | Questions | Result (adaptive) |
| --- | --- | --- |
| Factoid | 12 | 11/12 |
| Synthesis (multi-part) | 9 | 7 to 8 of 9 |
| Casual, everyday wording (+4 refusals) | 16 | 14 to 15 of 16, all refusals correct |
| **Held-out** (not tuned against, +5 refusals) | 30 | **29/30**, all refusals correct |

Speed: about 4.5 s and 1,200 tokens per question (adaptive); plain about 3.9 s.

**How far to trust this:** the first three sets were tuned against, so they flatter the system. The held-out set is the honest one, but with 30 questions one question is 3 percentage points. Rewrites vary on every call, so differences of about one question between runs are noise. Answer quality on uploaded documents was checked by hand on a few small documents, **not measured** on a question set.

---

## 6. API summary

| Endpoint | Purpose |
| --- | --- |
| `GET /` | The web page |
| `POST /ask` | Question in; answer, `refused`, `retried`, `sources` (top k passages), `timings`, `tokens` out. Optional `k` (1 to 10), `mode`, `document_id` |
| `POST /ask/stream` | Same input; server-sent events |
| `POST /documents` | Upload a document (multipart field `file`) |
| `GET /documents` | List uploaded documents |
| `DELETE /documents/{id}` | Remove one |
| `GET /papers` | The built-in papers |
| `GET /health` | Status, counts, model names |
| `GET /docs` | Interactive API documentation |

Errors: 404 unknown document, 413 file too large, 422 bad input or unusable file, 502 Azure call failed, 503 empty index, missing Azure setting, or server busy.

Modes: `adaptive` (default), `plain` (fastest), `always` (rewrites on every question).

---

## 7. Known limitations

- **Tables.** PDF extraction can separate a table's numbers from its column headers. The one held-out miss (RAG accuracy on Natural Questions) is exactly this.
- **Vague answers are not flagged.** `[[INCOMPLETE]]` only fires when the model knows something is missing.
- **Non-deterministic rewrites**, so the "always" mode moves by about a question between runs.
- **Small, tuned evaluation sets.**
- **No authentication.** Anyone who can reach the API can upload and delete documents. Add a login or API key before exposing it beyond your own machine.
- **Scanned PDFs** are refused (no OCR). **Word tables** are read after the paragraphs, not in place.

---

## 8. Technology used

**Language and runtime**
- Python 3.11

**Document processing**
- `pymupdf4llm` (PDF to markdown, page by page)
- `python-docx` (Word files)
- `transformers` tokenizer from the MiniLM model (token-based chunk sizes)

**Retrieval and ranking**
- `BAAI/bge-small-en-v1.5` via `sentence-transformers` (embeddings)
- Chroma (vector database, cosine similarity)
- `rank-bm25` (keyword search)
- Reciprocal Rank Fusion (own implementation)
- `cross-encoder/ms-marco-MiniLM-L-6-v2` (reranker); `bge-reranker-base` tested
- PyTorch (CPU build)

**Language model**
- Azure OpenAI (chat model through the `openai` SDK), `temperature=0`; settings come from `.env`

**Service**
- FastAPI, Uvicorn, Pydantic, `python-multipart` (file uploads)
- Server-sent events for streaming
- Plain HTML, CSS and JavaScript for the web page, no external libraries

**Packaging**
- Docker and Docker Compose (BuildKit pip cache, models and index baked into the image, non-root user, named volumes `rag_cache` and `rag_uploads`)

**Testing and evaluation**
- `pytest` and `httpx` (70 tests, Azure mocked), `pyflakes` for import errors
- Own evaluation scripts in `evaluation/` with JSON question sets and reports

**Tooling**
- Git and GitHub for version control; Claude Code for development; Claude Docs for the design document

---

## 9. Where things are

```
rag/               application: config, llm, pipeline, api, static/ (web page),
                   ingest/ (loader, chunker), retrieval/ (store, uploads, rerank, query_expand, retrieve)
scripts/           build_index.py, export_chunks.py
evaluation/        eval scripts, question sets, reports
tests/             pytest suite
data/              the five PDFs
storage/           generated: index, uploads, rewrite cache (not in git)
Dockerfile, docker-compose.yml, requirements*.txt, pytest.ini
README.md          quick start
DOCUMENTATION.md   this file
```

`.env` holds the Azure settings (`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_API_VERSION`, `AZURE_OPENAI_MODEL`). It is git-ignored and never baked into the image.
