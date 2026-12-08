from __future__ import annotations

import pytest

from app.config import ROOT
from app.rag import Index, load_corpus, parse_doc

from .conftest import FakeOllama


def test_corpus_has_12_docs_and_section_ids():
    chunks, extra = load_corpus(ROOT / "data" / "policies")
    assert extra == [] and len({c.doc_id for c in chunks}) == 12
    assert all(c.section_id.startswith(c.doc_id + "#") and c.chunk_id.startswith(c.section_id + "/") for c in chunks)


def test_bad_heading_and_duplicate_section():
    with pytest.raises(ValueError, match="sai mẫu"):
        parse_doc("x", "# T\n## Không số\nnội dung")
    with pytest.raises(ValueError, match="trùng"):
        parse_doc("x", "# T\n## 1. A\nnội dung\n## 1. B\nnội dung")


def test_long_section_split_stays_in_section():
    body = "\n".join(f"- dòng {i} " + "từ " * 60 for i in range(10))
    chunks = parse_doc("x", f"# T\nmở đầu\n## 1. A\n{body}\n## 2. B\nngắn")
    sec1 = [c for c in chunks if c.section_id == "x#1"]
    assert len(sec1) > 1 and [c.chunk_id for c in sec1][:2] == ["x#1/0", "x#1/1"]
    assert all(c.text.startswith("T\n1. A") for c in sec1)
    assert {c.section_id for c in chunks} == {"x#0", "x#1", "x#2"}


def test_search_sorted_and_filtered():
    chunks, _ = load_corpus(ROOT / "data" / "policies")
    idx = Index(chunks, FakeOllama().embed)
    hits = idx.search("phí vận chuyển ngoại tỉnh", 4)
    assert len(hits) <= 4 and hits == sorted(hits, key=lambda h: -h["score"])
    assert set(hits[0]) >= {"chunk_id", "section_id", "doc_id", "score"}


def test_extra_docs(tmp_path):
    (tmp_path / "99-test.md").write_text("# Test\n## 1. A\nnội dung", encoding="utf-8")
    chunks, extra = load_corpus(ROOT / "data" / "policies", tmp_path)
    assert extra == ["99-test"] and any(c.doc_id == "99-test" for c in chunks)
