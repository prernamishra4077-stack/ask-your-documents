"""Uploads with the real embedding model, into a temporary index (see conftest.py)."""

import pytest

from rag.retrieval import uploads
from rag.retrieval.uploads import UploadError, add_document

COOKING = ("The sourdough starter must be fed every twelve hours with equal parts flour and water. " * 3 + "\n\n"
           "Bake the loaf at 230 degrees Celsius for forty minutes inside a preheated dutch oven.").encode()
GARDEN = ("Tomato seedlings should be planted outdoors only after the last spring frost has passed. " * 3 + "\n\n"
          "Water the beds deeply twice a week rather than lightly every day to encourage deep roots.").encode()


@pytest.fixture(autouse=True)
def empty_index():
    for d in uploads.list_documents():
        uploads.delete_document(d["document_id"])
    yield


def test_upload_search_and_scoping():
    cooking = add_document("bread.txt", COOKING)
    garden = add_document("plants.txt", GARDEN)
    assert cooking["document_id"] != garden["document_id"] and cooking["chunks"] >= 1

    hits = uploads.corpus.hybrid_search("how hot should the oven be for the loaf", k=5, doc_id=cooking["document_id"])
    assert hits and all(h["source"] == "bread.txt" for h in hits)  # nothing from the other document leaks in
    assert "230 degrees" in " ".join(h["text"] for h in hits)

    hits = uploads.corpus.hybrid_search("when should tomatoes go outside", k=5, doc_id=garden["document_id"])
    assert all(h["source"] == "plants.txt" for h in hits) and "frost" in hits[0]["text"]


def test_same_file_twice_is_stored_once():
    first = add_document("bread.txt", COOKING)
    second = add_document("copy-of-bread.txt", COOKING)
    assert second["already_uploaded"] and second["document_id"] == first["document_id"]
    assert len(uploads.list_documents()) == 1


def test_list_and_delete():
    doc = add_document("bread.txt", COOKING)
    assert uploads.exists(doc["document_id"])
    assert uploads.list_documents()[0]["filename"] == "bread.txt"
    assert uploads.delete_document(doc["document_id"]) and not uploads.exists(doc["document_id"])
    assert uploads.corpus.hybrid_search("sourdough", k=5, doc_id=doc["document_id"]) == []
    assert not uploads.delete_document(doc["document_id"])


def test_search_sees_a_document_uploaded_after_an_earlier_search():
    first = add_document("bread.txt", COOKING)
    uploads.corpus.hybrid_search("sourdough", k=5, doc_id=first["document_id"])  # builds and caches the keyword index
    second = add_document("plants.txt", GARDEN)
    assert uploads.corpus.hybrid_search("tomato frost", k=5, doc_id=second["document_id"])


def test_a_path_in_the_file_name_is_ignored():
    assert add_document("../../etc/passwd.txt", COOKING)["filename"] == "passwd.txt"


@pytest.mark.parametrize("name,data,message", [("a.exe", b"x", "unsupported"), ("a.txt", b"", "empty"), ("a.txt", b"   \n\n  ", "no text"), ("a.pdf", b"not a pdf", "could not read")])
def test_unusable_files_are_refused_with_a_clear_message(name, data, message):
    with pytest.raises(UploadError, match=message):
        add_document(name, data)


def test_the_document_limit(monkeypatch):
    monkeypatch.setattr(uploads, "MAX_DOCUMENTS", 1)
    add_document("bread.txt", COOKING)
    with pytest.raises(UploadError, match="limit"):
        add_document("plants.txt", GARDEN)
    assert add_document("bread-again.txt", COOKING)["already_uploaded"]  # a duplicate is not a new document
