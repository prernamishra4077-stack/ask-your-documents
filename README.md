# Ask the Papers: a RAG system over five arXiv papers

Ask questions about *Attention Is All You Need*, *BERT*, *Sentence-BERT*, *RAG* and *Llama 2*. Answers cite numbered passages, and when the papers don't contain the answer the system says so instead of guessing:

> I don't have enough evidence in the provided papers to answer that.

It ships as a FastAPI service with a small web page, a streaming endpoint, and a Docker image. You can also **upload your own document** (PDF, Word, text or markdown) and ask questions about that instead of the papers.

## How it works

```mermaid
flowchart LR
    Q[Question] --> V[Vector search<br/>bge-small, Chroma]
    Q --> B[BM25 keyword search]
    V --> F[Reciprocal Rank Fusion<br/>top 30]
    B --> F
    F --> R[Cross-encoder rerank<br/>MiniLM, top 5]
    R --> G{Best score >= -5?}
    G -- no --> N[Refuse: no LLM call]
    G -- yes --> L[Azure OpenAI answer<br/>with citations]
    L --> M{Marked incomplete,<br/>or refused with score >= 0?}
    M -- yes --> X[Retry once with LLM query rewrites]
    M -- no --> A[Answer]
    X --> A
```

| Stage | Choice | Why |
| --- | --- | --- |
| Parsing | `pymupdf4llm` page by page, boilerplate stripped | keeps tables and headings; page numbers stay correct for citations |
| Chunking | recursive, 200 tokens, up to 30 tokens of sentence overlap, never across pages | every chunk has an exact page |
| Embeddings | `BAAI/bge-small-en-v1.5` (with query prefix) in Chroma, cosine | small and fast on CPU, good retrieval quality |
| Retrieval | vector + BM25, fused with Reciprocal Rank Fusion | vectors catch paraphrase, BM25 catches exact terms like `AdamW` or `NSP` |
| Rerank | `cross-encoder/ms-marco-MiniLM-L-6-v2`, top 5 | `bge-reranker-base` tied it at top 5 on our set, so the larger model bought nothing there |
| Refusal gate | best rerank score below -5.0 means no LLM call (built-in papers only) | cheap, and an off-topic question never reaches the model |
| Query rewrites | only when the answer is marked `[[INCOMPLETE]]`, or the LLM refused on a topic the evidence matches | rewrites on every question cost about 2x the time for about one extra correct answer in 37 |

The longer story, including what was tried and dropped, is in the design document.

## Run it

You need an Azure OpenAI deployment. Put these in a `.env` file in the project root (it is kept out of the Docker image and mounted read-only at run time):

```
AZURE_OPENAI_ENDPOINT=...
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_API_VERSION=...
AZURE_OPENAI_MODEL=<your deployment name>
```

**Docker** (the models and the index are built into the image):

```bash
docker compose up --build
```

Open <http://localhost:8000> for the web page or <http://localhost:8000/docs> for the interactive API documentation. If port 8000 is taken: `HOST_PORT=8001 docker compose up --build`.

The image is about 3 GB and building it needs a few GB of free memory (Docker Desktop's default limit is enough; the index step peaks at about 1.2 GB). Uploaded documents are kept in the `rag_uploads` volume, so they survive restarts and rebuilds.

**Locally:**

```bash
pip install -r requirements.txt
python -m scripts.build_index      # parse, chunk, embed, store
uvicorn rag.api:app
```

## API

| Endpoint | What it does |
| --- | --- |
| `GET /` | the web page: pick the papers or an uploaded document, ask, see the answer and the top k passages |
| `POST /ask` | question in, JSON out: `answer`, `refused`, `retried`, `sources` (the top `k` passages, best first), `timings`, `tokens`. Optional `k` (1 to 10), `mode`, `document_id` |
| `POST /ask/stream` | same input, as server-sent events: `status`, `token`, `reset` (a retry starts), `done` |
| `POST /documents` | upload a `.pdf`, `.docx`, `.txt` or `.md` file (multipart field `file`); returns its `document_id` |
| `GET /documents` | the uploaded documents |
| `DELETE /documents/{document_id}` | remove an uploaded document |
| `GET /papers` | the built-in papers with chunk and page counts |
| `GET /health` | status, chunk count, model names |

```bash
curl -s localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question": "how many layers does bert base have?"}'
```

Ask about your own document:

```bash
curl -s -F "file=@lease.pdf" localhost:8000/documents
# {"document_id": "9b4a5ad6ba26", "filename": "lease.pdf", "pages": 4, "chunks": 11, ...}

curl -s localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question": "what is the late fee?", "document_id": "9b4a5ad6ba26", "k": 3}'
```

Without `document_id` a question goes to the five papers; with it, only to that document (the two are never mixed). `mode` is `adaptive` (default), `plain` (fastest) or `always` (rewrites on every question). Errors: 404 unknown `document_id`, 413 file too large, 422 bad input or an unusable file, 502 the model call failed, 503 empty index, missing Azure setting, or server busy.

How uploads work: the file is parsed, cut into 200-token chunks (PDF pages keep their page number; text and Word files are cut into sections of about 3,000 characters, which citations show as the page), embedded with the same model and stored in a separate index, so the built-in papers are never touched. Uploading the same file twice stores it once. Limits: `MAX_UPLOAD_MB` (default 20) and `MAX_DOCUMENTS` (default 20).

## Results

Four question sets, answers checked by keyword (every question's expected facts were taken from the PDFs):

| Set | Questions | Result (adaptive) |
| --- | --- | --- |
| Factoid | 12 | 11/12 |
| Synthesis (multi-part) | 9 | 7 to 8 of 9, depending on the run |
| Casual, everyday wording (+4 that must be refused) | 16 | 14 to 15 of 16, all refusals correct |
| **Held-out** (written afterwards, not tuned against; +5 refusals) | 30 | **29/30**, all refusals correct |

Speed and cost per question (adaptive): about 4.5 s and 1,200 tokens. Plain is about 3.9 s; rewrites on every question about 8 to 10 s and 1,350 tokens.

How much to trust these numbers:

- The first three sets were tuned against, so they are optimistic. The held-out set is the honest one, but it is small: one question is 3 percentage points.
- Keyword checks can be fooled in both directions. Three "failures" in the first held-out run were wrong labels of mine (checked against the PDFs and corrected, with the correction written into `evaluation/heldout_set.json`); the numbers above use the corrected labels.
- Rewrites differ on every call, so the `always` mode moves by about one question between runs. Comparisons smaller than that are noise.

## Known limitations

- **Tables.** PDF extraction interleaves tables, so a table's numbers can end up in a different chunk from its column headers. The held-out miss ("how accurate is RAG on Natural Questions") is exactly this: the right chunk is retrieved, but the model can't tell what `44.5` is.
- **Vague answers are never flagged.** The `[[INCOMPLETE]]` marker only fires when the model knows something is missing. A retrieval miss that leaves the model confidently half-right goes unnoticed.
- **Short, precise questions can get worse with rewrites** (an AdamW question lost its passage in `always` mode). Adaptive avoids most of this by starting plain, and the top 3 plain results are always kept.
- **Uploads.** The API has no login, so anyone who can reach it can upload and delete documents: put it behind authentication before exposing it beyond your own machine. Scanned PDFs have no text and are refused (they need OCR first). Word files lose the position of tables (tables are read after the paragraphs). The refusal gate's cutoff was tuned on the five papers and does not fit other documents, so it is not applied to uploads: the model reads the top k passages and refuses if they don't contain the answer (an off-topic question therefore costs one model call). Answer quality on uploads has been checked by hand on a few small documents, not measured on a question set.
- The refusal sentence says "provided papers" even for an uploaded document.

## Project layout

```
rag/               the application
  config.py        paths and settings (loads .env)
  pipeline.py      gate, prompt, adaptive retry, streaming
  api.py           FastAPI app: ask, stream, upload
  static/          the web page
  ingest/          PDF loading and chunking
  retrieval/       store (Chroma + BM25), uploads, rerank, query rewrites, retrieve
scripts/           build_index.py, export_chunks.py
evaluation/        eval scripts, question sets (eval_set.json, heldout_set.json), reports
tests/             pytest suite (Azure is mocked)
data/              the five PDFs
storage/           generated: Chroma index, uploaded documents, chunk dumps, rewrite cache
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

70 tests cover the chunker, the document loader, uploads (real embeddings into a temporary index), the pipeline's decisions (gate, marker, retry rules, streaming) and the API (validation, errors, streaming, upload, delete). No Azure calls are made.

Evaluations call Azure and take a few minutes:

```bash
python -m evaluation.eval_casual --set evaluation/heldout_set.json --answerable answerable --refuse refuse --tag heldout
python -m evaluation.eval_synthesis --answers
```
