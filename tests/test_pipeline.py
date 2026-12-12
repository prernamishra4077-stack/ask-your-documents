from types import SimpleNamespace

import pytest

from rag import pipeline
from rag.pipeline import INCOMPLETE, NO_EVIDENCE, answer, answer_stream, is_refusal


def hits(best=5.0, n=3):
    return [{"source": "p.pdf", "page": i + 1, "text": f"passage {i + 1}", "idx": i, "rerank_score": best - i, "best_rerank_score": best} for i in range(n)]


class FakeLLM:
    """Replaces the Azure client: returns the queued answers in order, for both normal and streamed calls."""

    def __init__(self, *texts):
        self.texts, self.calls = list(texts), 0
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, stream=False, **kwargs):
        text = self.texts[self.calls]
        self.calls += 1
        usage = SimpleNamespace(prompt_tokens=100, completion_tokens=10)
        if not stream:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))], usage=usage)
        pieces = [text[i : i + 7] for i in range(0, len(text), 7)]  # arrives in small pieces, like a real stream
        chunks = [SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=p))], usage=None) for p in pieces]
        return iter(chunks + [SimpleNamespace(choices=[], usage=usage)])


doc_ids = []  # the document each retrieval was limited to


@pytest.fixture
def setup(monkeypatch):
    """setup(llm_texts, best=5.0) -> records which passes asked for query rewrites."""
    def _setup(*texts, best=5.0):
        expands = []
        doc_ids.clear()

        def fake_retrieve(question, k=5, expand=False, stats=None, doc_id=None):
            expands.append(expand)
            doc_ids.append(doc_id)
            return hits(best)

        llm = FakeLLM(*texts)
        monkeypatch.setattr(pipeline, "retrieve", fake_retrieve)
        monkeypatch.setattr(pipeline, "client", lambda: llm)
        return expands, llm

    return _setup


def test_is_refusal():
    assert is_refusal(NO_EVIDENCE)
    assert is_refusal("  " + NO_EVIDENCE)
    assert not is_refusal("BERT base has 12 layers. [1]")


def test_gate_refuses_without_calling_the_llm(setup):
    expands, llm = setup("never used", best=-6.0)
    res = answer("what is the capital of australia?", mode="adaptive")
    assert res["answer"] == NO_EVIDENCE and res["sources"] == [] and not res["retried"]
    assert llm.calls == 0 and expands == [False]  # a gate refusal is never retried with rewrites


def test_marker_is_stripped_from_the_answer(setup):
    setup(f"Part of it. [1]\n{INCOMPLETE}")
    assert INCOMPLETE not in answer("q?", mode="plain")["answer"]


def test_plain_never_retries(setup):
    expands, llm = setup(f"Partial. [1]\n{INCOMPLETE}")
    assert not answer("q?", mode="plain")["retried"] and expands == [False] and llm.calls == 1


def test_always_rewrites_once(setup):
    expands, _ = setup("Full answer. [1]")
    assert not answer("q?", mode="always")["retried"] and expands == [True]


def test_adaptive_keeps_a_complete_answer_without_retry(setup):
    expands, llm = setup("Complete. [1]")
    res = answer("q?", mode="adaptive")
    assert res["answer"] == "Complete. [1]" and not res["retried"] and llm.calls == 1


def test_adaptive_retries_an_incomplete_answer_and_uses_the_retry(setup):
    expands, _ = setup(f"Half. [1]\n{INCOMPLETE}", "Whole answer. [2]")
    res = answer("q?", mode="adaptive")
    assert res["retried"] and res["answer"] == "Whole answer. [2]" and expands == [False, True]


def test_a_retry_that_refuses_does_not_replace_a_partial_answer(setup):
    _, _ = setup(f"Half. [1]\n{INCOMPLETE}", NO_EVIDENCE)
    res = answer("q?", mode="adaptive")
    assert res["retried"] and res["answer"] == "Half. [1]"


def test_adaptive_retries_a_refusal_when_the_evidence_score_is_decent(setup):
    expands, _ = setup(NO_EVIDENCE, "Found it. [1]", best=2.0)
    res = answer("q?", mode="adaptive")
    assert res["retried"] and res["answer"] == "Found it. [1]" and expands == [False, True]


def test_adaptive_accepts_a_refusal_when_the_evidence_score_is_low(setup):
    expands, llm = setup(NO_EVIDENCE, best=-2.0)
    res = answer("q?", mode="adaptive")
    assert not res["retried"] and is_refusal(res["answer"]) and llm.calls == 1


def test_stats_add_up_across_a_retry(setup):
    setup(f"Half. [1]\n{INCOMPLETE}", "Whole. [1]")
    stats = {}
    answer("q?", mode="adaptive", stats=stats)
    assert stats["answer_in"] == 200 and stats["answer_out"] == 20 and stats["retried"]


def run_stream(question="q?", mode="adaptive"):
    return list(answer_stream(question, mode=mode))


def test_stream_tokens_add_up_to_the_final_answer_and_never_show_the_marker(setup):
    text = "BERT base has 12 layers, 768 hidden units and 12 attention heads. [1]"
    setup(text + "\n" + INCOMPLETE)
    events = run_stream(mode="plain")
    shown = "".join(e["text"] for e in events if e["type"] == "token")
    done = events[-1]
    assert done["type"] == "done" and done["answer"] == text
    assert shown.strip() == text and "[[" not in shown


def test_stream_short_answer_is_still_delivered(setup):
    setup("Yes. [1]")  # shorter than the hold-back window, so it only appears at the end
    events = run_stream(mode="plain")
    assert "".join(e["text"] for e in events if e["type"] == "token").strip() == "Yes. [1]"


def test_stream_sends_a_reset_before_the_retry(setup):
    setup(f"Half of it, written out in some detail. [1]\n{INCOMPLETE}", "The whole answer is here now. [2]")
    types = [e["type"] for e in run_stream()]
    assert types[0] == "status" and "reset" in types and types[-1] == "done"
    assert types.index("reset") < len(types) - 1


def test_stream_final_event_keeps_the_partial_answer_when_the_retry_refuses(setup):
    setup(f"Half of it, written out in some detail. [1]\n{INCOMPLETE}", NO_EVIDENCE)
    done = run_stream()[-1]
    assert done["answer"].startswith("Half of it") and done["retried"]


def test_stream_gate_refusal_has_no_tokens(setup):
    setup(best=-6.0)
    events = run_stream("what is the capital of australia?")
    assert [e["type"] for e in events] == ["status", "done"] and is_refusal(events[-1]["answer"])


def test_document_id_reaches_every_retrieval_including_the_retry(setup):
    setup(f"Half. [1]\n{INCOMPLETE}", "Whole. [1]")
    answer("q?", mode="adaptive", doc_id="abc123")
    assert doc_ids == ["abc123", "abc123"]


def test_no_document_id_means_the_built_in_papers(setup):
    setup("Complete. [1]")
    answer("q?", mode="plain")
    assert doc_ids == [None]


def test_stream_passes_the_document_id(setup):
    setup("Complete answer for the document. [1]")
    list(answer_stream("q?", mode="plain", doc_id="abc123"))
    assert doc_ids == ["abc123"]


def test_gate_is_skipped_when_a_small_uploaded_document_is_entirely_in_the_context(setup):
    expands, llm = setup("The document says pets are not allowed. [1]", best=-8.0)  # 3 passages came back, k is 5: that is the whole document
    res = answer("can i keep a dog?", mode="plain", doc_id="abc123")
    assert llm.calls == 1 and "pets" in res["answer"]


def test_gate_still_applies_to_a_large_uploaded_document(setup):
    _, llm = setup("never used", best=-8.0)
    res = answer("what is the capital of australia?", k=3, mode="plain", doc_id="abc123")  # 3 of 3 slots filled: the document is bigger than the context
    assert llm.calls == 0 and is_refusal(res["answer"])


def test_gate_still_applies_to_the_built_in_papers_whatever_the_size(setup):
    _, llm = setup("never used", best=-8.0)
    assert answer("what is the capital of australia?", mode="plain")["answer"] == NO_EVIDENCE and llm.calls == 0


def test_stream_gate_is_skipped_for_a_small_uploaded_document(setup):
    _, llm = setup("The document says pets are not allowed. [1]", best=-8.0)
    done = list(answer_stream("can i keep a dog?", mode="plain", doc_id="abc123"))[-1]
    assert llm.calls == 1 and "pets" in done["answer"]
