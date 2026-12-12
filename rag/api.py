import json
import logging
import os
import threading
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Literal

import openai
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from rag.config import MAX_UPLOAD_MB
from rag.pipeline import answer, answer_stream, is_refusal
from rag.retrieval import rerank, store, uploads
from rag.retrieval.retrieve import retrieve

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(name)s: %(message)s")  # uvicorn only configures its own loggers
log = logging.getLogger("rag-api")
MAX_CONCURRENT = int(os.getenv("MAX_CONCURRENT_REQUESTS", "2"))  # each request uses the CPU for search and rerank, so don't run many at once
QUEUE_TIMEOUT_S = float(os.getenv("REQUEST_QUEUE_TIMEOUT_S", "60"))
_slots = threading.BoundedSemaphore(MAX_CONCURRENT)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000, examples=["how many layers does bert base have?"])
    mode: Literal["plain", "always", "adaptive"] = Field(
        "adaptive", description="plain: no query rewrites. always: rewrites on every question. adaptive: plain first, rewrites only when the answer is incomplete."
    )
    k: int = Field(5, ge=1, le=10, description="How many top-ranked passages are sent to the LLM and returned as sources.")
    document_id: str | None = Field(None, description="Ask about this uploaded document only (see POST /documents). Omit to ask about the five built-in papers.")
    include_passage_text: bool = Field(False, description="Return the full text of each cited passage.")


class Source(BaseModel):
    n: int = Field(description="The [n] used for citations in the answer.")
    source: str
    page: int
    score: float = Field(description="Cross-encoder relevance score (higher is more relevant).")
    text: str | None = None


class Timings(BaseModel):
    retrieve_s: float
    rewrite_s: float = Field(description="Time of the Azure rewrite call; runs alongside the local search, so it is part of retrieve_s.")
    answer_s: float
    total_s: float

class Tokens(BaseModel):
    rewrite_in: int
    rewrite_out: int
    answer_in: int
    answer_out: int
    total: int


class AskResponse(BaseModel):
    answer: str
    refused: bool = Field(description="True when the system says it does not have enough evidence.")
    retried: bool = Field(description="True when adaptive mode retried the question with query rewrites.")
    sources: list[Source]
    timings: Timings
    tokens: Tokens


class DocumentInfo(BaseModel):
    document_id: str = Field(description="Pass this as document_id to /ask to question this document.")
    filename: str
    pages: int = Field(description="Pages of a PDF; for text and Word files, sections of about 3,000 characters.")
    chunks: int


class UploadResult(DocumentInfo):
    already_uploaded: bool = Field(description="True when the same file was uploaded before; nothing new was stored.")
    seconds: float


class PaperInfo(BaseModel):
    source: str
    chunks: int
    pages: int


class Health(BaseModel):
    status: str
    chunks: int
    papers: int
    embedding_model: str
    reranker: str
    uploaded_documents: int = 0


def _paper_summary() -> list[dict]:
    papers: dict[str, dict] = {}
    for m in store.collection.get(include=["metadatas"])["metadatas"]:
        p = papers.setdefault(m["source"], {"chunks": 0, "pages": set()})
        p["chunks"] += 1
        p["pages"].add(m["page"])
    return [{"source": s, "chunks": v["chunks"], "pages": len(v["pages"])} for s, v in sorted(papers.items())]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.chunks = store.collection.count()
    app.state.papers = _paper_summary() if app.state.chunks else []
    if app.state.chunks:
        retrieve("warm up", expand=False)  # builds the BM25 index now instead of during the first request
        log.info("ready: %d chunks from %d papers", app.state.chunks, len(app.state.papers))
    else:
        log.warning("the index is empty; run `python store.py` before asking questions")
    yield


app = FastAPI(
    title="RAG over five arXiv papers",
    description="Ask questions about Attention Is All You Need, BERT, Sentence-BERT, RAG and Llama 2. "
    "Answers cite numbered passages; when the papers do not contain the answer the system says so.",
    version="1.0.0",
    lifespan=lifespan,
)


STATIC = Path(__file__).parent / "static"


@app.get("/", include_in_schema=False)
def root():
    return FileResponse(STATIC / "index.html")  # the web page; the API docs are at /docs


@contextmanager
def request_slot():
    """Searching, reranking and embedding use the CPU, so only MAX_CONCURRENT requests run at once; the others wait."""
    if not _slots.acquire(timeout=QUEUE_TIMEOUT_S):
        raise HTTPException(503, "the server is busy, try again in a moment")
    try:
        yield
    finally:
        _slots.release()


def _check_document(document_id: str | None) -> None:
    if document_id and not uploads.exists(document_id):
        raise HTTPException(404, f"no uploaded document with id {document_id}")


@app.get("/health", response_model=Health)
def health():
    if not app.state.chunks:
        raise HTTPException(503, "the index is empty; run `python store.py`")
    return Health(status="ok", chunks=app.state.chunks, papers=len(app.state.papers), embedding_model=store.MODEL_NAME, reranker=rerank.RERANK_MODEL, uploaded_documents=len(uploads.list_documents()))


@app.get("/papers", response_model=list[PaperInfo])
def papers():
    """The papers that are indexed, with chunk and page counts."""
    return app.state.papers


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    if not app.state.chunks and not req.document_id:
        raise HTTPException(503, "the index is empty; run `python -m scripts.build_index`")
    _check_document(req.document_id)
    with request_slot():
        stats: dict = {}
        try:
            res = answer(req.question.strip(), k=req.k, mode=req.mode, stats=stats, doc_id=req.document_id)
        except openai.OpenAIError as e:
            log.exception("model call failed")
            raise HTTPException(502, f"the language model call failed ({type(e).__name__})") from e
        except KeyError as e:  # os.environ[...] in rag.py: an Azure setting is missing
            if not str(e.args[0]).startswith("AZURE_"):
                raise  # a real bug, not a missing setting
            raise HTTPException(503, f"missing setting: {e.args[0]}") from e

    total_s = stats["retrieve_s"] + stats["answer_s"]
    refused = is_refusal(res["answer"])
    log.info("mode=%s refused=%s retried=%s total=%.1fs", req.mode, refused, res["retried"], total_s)
    return AskResponse(
        answer=res["answer"],
        refused=refused,
        retried=res["retried"],
        sources=[Source(**{**s, "text": s["text"] if req.include_passage_text else None}) for s in res["sources"]],
        timings=Timings(retrieve_s=round(stats["retrieve_s"], 2), rewrite_s=round(stats["rewrite_s"], 2), answer_s=round(stats["answer_s"], 2), total_s=round(total_s, 2)),
        tokens=Tokens(
            rewrite_in=stats["rewrite_in"],
            rewrite_out=stats["rewrite_out"],
            answer_in=stats["answer_in"],
            answer_out=stats["answer_out"],
            total=stats["rewrite_in"] + stats["rewrite_out"] + stats["answer_in"] + stats["answer_out"],
        ),
    )


def _sse(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


@app.post("/ask/stream")
def ask_stream(req: AskRequest):
    """Same as /ask, but streams server-sent events: status, token, reset, then done (full answer, sources with text, timings, tokens)."""
    if not app.state.chunks and not req.document_id:
        raise HTTPException(503, "the index is empty; run `python -m scripts.build_index`")
    _check_document(req.document_id)
    if not _slots.acquire(timeout=QUEUE_TIMEOUT_S):
        raise HTTPException(503, "the server is busy, try again in a moment")

    def events():
        try:
            stats: dict = {}
            for event in answer_stream(req.question.strip(), k=req.k, mode=req.mode, stats=stats, doc_id=req.document_id):
                if event["type"] == "done":
                    total_s = stats["retrieve_s"] + stats["answer_s"]
                    event = {
                        "type": "done",
                        "answer": event["answer"],
                        "refused": is_refusal(event["answer"]),
                        "retried": event["retried"],
                        "sources": event["sources"],
                        "timings": {"retrieve_s": round(stats["retrieve_s"], 2), "answer_s": round(stats["answer_s"], 2), "total_s": round(total_s, 2)},
                        "tokens": {"total": stats["rewrite_in"] + stats["rewrite_out"] + stats["answer_in"] + stats["answer_out"]},
                    }
                    log.info("stream mode=%s refused=%s retried=%s total=%.1fs", req.mode, event["refused"], event["retried"], total_s)
                yield _sse(event)
        except openai.OpenAIError as e:
            log.exception("model call failed")
            yield _sse({"type": "error", "message": f"the language model call failed ({type(e).__name__})"})
        except KeyError as e:
            if not str(e.args[0]).startswith("AZURE_"):
                raise
            yield _sse({"type": "error", "message": f"missing setting: {e.args[0]}"})
        finally:
            _slots.release()

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.post("/documents", response_model=UploadResult)
def upload_document(file: UploadFile = File(description="A .pdf, .txt, .md or .docx file")):
    """Upload a document and ask questions about it: pass the returned document_id to /ask or /ask/stream."""
    data = file.file.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"the file is larger than {MAX_UPLOAD_MB} MB")
    with request_slot():
        try:
            result = uploads.add_document(file.filename, data)
        except uploads.UploadError as e:
            raise HTTPException(422, str(e)) from e
    log.info("uploaded %s: %d chunks in %.1fs (already stored: %s)", result["filename"], result["chunks"], result["seconds"], result["already_uploaded"])
    return result


@app.get("/documents", response_model=list[DocumentInfo])
def list_documents():
    """The documents uploaded so far."""
    return uploads.list_documents()


@app.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: str):
    if not uploads.delete_document(document_id):
        raise HTTPException(404, f"no uploaded document with id {document_id}")
