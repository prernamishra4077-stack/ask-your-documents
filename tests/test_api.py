import httpx
import openai
import pytest
from fastapi.testclient import TestClient

from rag import api
from rag.pipeline import NO_EVIDENCE

SOURCES = [{"n": 1, "source": "bert.pdf", "page": 3, "score": 7.5, "text": "BERT base has 12 layers."}]
STATS = {"retrieve_s": 0.5, "rewrite_s": 0, "answer_s": 1.5, "rewrite_in": 0, "rewrite_out": 0, "answer_in": 900, "answer_out": 20}


calls = []  # the document id each /ask call was limited to


@pytest.fixture
def client(monkeypatch):
    calls.clear()
    api.app.state.chunks = 1007
    api.app.state.papers = [{"source": "bert.pdf", "chunks": 200, "pages": 16}]

    def fake_answer(question, k=5, mode="adaptive", stats=None, doc_id=None):
        calls.append(doc_id)
        stats.update(STATS)
        return {"answer": "BERT base has 12 layers. [1]", "sources": SOURCES, "retried": False}

    monkeypatch.setattr(api, "answer", fake_answer)
    return TestClient(api.app)  # no `with`: the start-up warm-up that loads the models is skipped


def ask(client, **body):
    return client.post("/ask", json={"question": "how many layers does bert base have?", **body})


def test_health_and_papers(client):
    assert client.get("/health").json()["chunks"] == 1007
    assert client.get("/papers").json()[0]["source"] == "bert.pdf"


def test_health_is_503_when_the_index_is_empty(client):
    api.app.state.chunks = 0
    assert client.get("/health").status_code == 503


def test_root_serves_the_web_page(client):
    r = client.get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"] and "Ask Your Documents" in r.text


@pytest.mark.parametrize("body", [{"question": "hi"}, {"question": "x" * 1001}, {"question": "valid question", "k": 0}, {"question": "valid question", "mode": "turbo"}])
def test_bad_input_is_422(client, body):
    assert client.post("/ask", json=body).status_code == 422


def test_ask_returns_answer_sources_timings_and_tokens(client):
    body = ask(client).json()
    assert body["answer"].startswith("BERT base") and not body["refused"] and not body["retried"]
    assert body["timings"]["total_s"] == 2.0 and body["tokens"]["total"] == 920
    assert body["sources"][0]["text"] is None  # passage text is opt-in


def test_ask_can_include_passage_text(client):
    assert ask(client, include_passage_text=True).json()["sources"][0]["text"] == "BERT base has 12 layers."


def test_refusal_is_flagged(client, monkeypatch):
    monkeypatch.setattr(api, "answer", lambda q, k=5, mode="adaptive", stats=None, doc_id=None: (stats.update(STATS), {"answer": NO_EVIDENCE, "sources": [], "retried": False})[1])
    assert ask(client).json()["refused"] is True


def test_openai_error_is_502(client, monkeypatch):
    def boom(*a, **k):
        raise openai.APIConnectionError(request=httpx.Request("POST", "https://example.invalid"))

    monkeypatch.setattr(api, "answer", boom)
    assert ask(client).status_code == 502


def test_missing_azure_setting_is_503_and_other_key_errors_are_not_hidden(client, monkeypatch):
    monkeypatch.setattr(api, "answer", lambda *a, **k: (_ for _ in ()).throw(KeyError("AZURE_OPENAI_ENDPOINT")))
    assert "AZURE_OPENAI_ENDPOINT" in ask(client).json()["detail"]
    monkeypatch.setattr(api, "answer", lambda *a, **k: (_ for _ in ()).throw(KeyError("something_else")))
    with pytest.raises(KeyError):
        TestClient(api.app).post("/ask", json={"question": "valid question"})


def test_busy_server_is_503(client, monkeypatch):
    import threading

    monkeypatch.setattr(api, "_slots", threading.BoundedSemaphore(1))
    api._slots.acquire()
    monkeypatch.setattr(api, "QUEUE_TIMEOUT_S", 0.05)
    assert ask(client).status_code == 503


def test_slot_is_released_after_a_request(client):
    ask(client)
    ask(client)
    ask(client)  # more requests than MAX_CONCURRENT: only possible if each one gives its slot back


def sse_events(response):
    import json

    return [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]


def test_stream_returns_events_ending_with_done(client, monkeypatch):
    def fake_stream(question, k=5, mode="adaptive", stats=None, doc_id=None):
        calls.append(doc_id)
        yield {"type": "status", "message": "Searching the papers..."}
        yield {"type": "token", "text": "BERT base has 12 layers. [1]"}
        stats.update(STATS)
        yield {"type": "done", "answer": "BERT base has 12 layers. [1]", "sources": SOURCES, "retried": False, "stats": STATS}

    monkeypatch.setattr(api, "answer_stream", fake_stream)
    r = client.post("/ask/stream", json={"question": "how many layers does bert base have?"})
    events = sse_events(r)
    assert r.headers["content-type"].startswith("text/event-stream")
    assert [e["type"] for e in events] == ["status", "token", "done"]
    assert events[-1]["timings"]["total_s"] == 2.0 and events[-1]["sources"][0]["text"]  # streaming clients get the passage text too


def test_stream_reports_model_errors_as_an_event(client, monkeypatch):
    def broken(*a, **k):
        raise openai.APIConnectionError(request=httpx.Request("POST", "https://example.invalid"))
        yield

    monkeypatch.setattr(api, "answer_stream", broken)
    events = sse_events(client.post("/ask/stream", json={"question": "valid question"}))
    assert events[-1]["type"] == "error"
    client.post("/ask/stream", json={"question": "valid question"})  # and the slot was released


DOC = {"document_id": "abc123def456", "filename": "report.pdf", "pages": 3, "chunks": 9}


def test_upload_returns_the_document_id(client, monkeypatch):
    monkeypatch.setattr(api.uploads, "add_document", lambda name, data: {**DOC, "filename": name, "already_uploaded": False, "seconds": 1.2})
    r = client.post("/documents", files={"file": ("report.pdf", b"%PDF fake", "application/pdf")})
    assert r.status_code == 200 and r.json()["document_id"] == "abc123def456" and r.json()["filename"] == "report.pdf"


def test_upload_problems_are_422(client, monkeypatch):
    def refuse(name, data):
        raise api.uploads.UploadError("unsupported file type .exe")

    monkeypatch.setattr(api.uploads, "add_document", refuse)
    r = client.post("/documents", files={"file": ("virus.exe", b"x")})
    assert r.status_code == 422 and "unsupported" in r.json()["detail"]


def test_too_large_upload_is_413(client, monkeypatch):
    monkeypatch.setattr(api, "MAX_UPLOAD_MB", 0)
    assert client.post("/documents", files={"file": ("a.txt", b"x")}).status_code == 413


def test_upload_without_a_file_is_422(client):
    assert client.post("/documents").status_code == 422


def test_list_and_delete_documents(client, monkeypatch):
    monkeypatch.setattr(api.uploads, "list_documents", lambda: [DOC])
    assert client.get("/documents").json()[0]["filename"] == "report.pdf"
    monkeypatch.setattr(api.uploads, "delete_document", lambda doc_id: doc_id == DOC["document_id"])
    assert client.delete("/documents/abc123def456").status_code == 204
    assert client.delete("/documents/nope").status_code == 404


def test_ask_about_an_uploaded_document_passes_its_id(client, monkeypatch):
    monkeypatch.setattr(api.uploads, "exists", lambda doc_id: True)
    assert ask(client, document_id="abc123def456").status_code == 200
    assert calls == ["abc123def456"]


def test_ask_about_an_unknown_document_is_404(client, monkeypatch):
    monkeypatch.setattr(api.uploads, "exists", lambda doc_id: False)
    assert ask(client, document_id="nope").status_code == 404 and calls == []


def test_ask_without_a_document_uses_the_built_in_papers(client):
    ask(client)
    assert calls == [None]


def test_an_uploaded_document_can_be_asked_about_even_if_the_built_in_index_is_empty(client, monkeypatch):
    api.app.state.chunks = 0
    monkeypatch.setattr(api.uploads, "exists", lambda doc_id: True)
    assert ask(client, document_id="abc123def456").status_code == 200
    assert ask(client).status_code == 503


def test_stream_about_an_uploaded_document_passes_its_id(client, monkeypatch):
    def fake_stream(question, k=5, mode="adaptive", stats=None, doc_id=None):
        calls.append(doc_id)
        stats.update(STATS)
        yield {"type": "done", "answer": "From the document. [1]", "sources": SOURCES, "retried": False, "stats": STATS}

    monkeypatch.setattr(api, "answer_stream", fake_stream)
    monkeypatch.setattr(api.uploads, "exists", lambda doc_id: doc_id == "abc123def456")
    ok = client.post("/ask/stream", json={"question": "valid question", "document_id": "abc123def456"})
    assert ok.status_code == 200 and calls == ["abc123def456"]
    assert client.post("/ask/stream", json={"question": "valid question", "document_id": "nope"}).status_code == 404
