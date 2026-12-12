import pytest

from rag.ingest.loader import PAGE_CHARS, load_document


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_text_file_becomes_numbered_sections(tmp_path):
    text = "\n\n".join(f"Paragraph {i}. " + "word " * 120 for i in range(12))  # about 7,500 characters
    pages = load_document(write(tmp_path, "notes.txt", text), "notes.txt")
    assert len(pages) > 1
    assert [p["page"] for p in pages] == list(range(1, len(pages) + 1))
    assert all(p["source"] == "notes.txt" and len(p["text"]) <= PAGE_CHARS + 1000 for p in pages)


def test_no_text_is_lost_when_sections_are_cut(tmp_path):
    paras = [f"Unique paragraph number {i}." for i in range(300)]
    pages = load_document(write(tmp_path, "a.md", "\n\n".join(paras)))
    joined = "\n\n".join(p["text"] for p in pages)
    assert all(p in joined for p in paras)


def test_short_file_is_one_section(tmp_path):
    assert len(load_document(write(tmp_path, "a.txt", "Just one short paragraph."))) == 1


def test_empty_or_blank_file_has_no_sections(tmp_path):
    assert load_document(write(tmp_path, "a.txt", "  \n\n  ")) == []


def test_docx_paragraphs_and_tables_are_read(tmp_path):
    from docx import Document

    doc = Document()
    doc.add_paragraph("The warranty lasts twenty four months.")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Part"
    table.rows[0].cells[1].text = "Battery"
    path = tmp_path / "contract.docx"
    doc.save(path)
    text = " ".join(p["text"] for p in load_document(str(path), "contract.docx"))
    assert "twenty four months" in text and "Part | Battery" in text


def test_unsupported_type_is_refused(tmp_path):
    with pytest.raises(ValueError):
        load_document(write(tmp_path, "a.exe", "x"))
