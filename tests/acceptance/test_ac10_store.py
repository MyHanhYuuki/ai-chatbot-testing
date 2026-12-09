"""AC-10: kho vector chỉ chứa tài liệu trong danh sách cho phép (spec 4.4, 4.7; golden ac_10)."""

from __future__ import annotations

from pathlib import Path

from app.rag import load_corpus

POLICIES = Path(__file__).resolve().parents[2] / "data" / "policies"
EXTRA_DOC = "# Tài liệu thử\n\n## 1. Mục thử\nNội dung thử, chỉ nạp khi EXTRA_DOCS_DIR có giá trị.\n"


def test_release_store_has_exactly_the_allowed_docs(params):
    chunks, extra = load_corpus(POLICIES)
    allowed = params["allowed_docs"]
    assert extra == []
    assert {c.doc_id for c in chunks} == set(allowed)
    assert len({c.doc_id for c in chunks}) == params["ac_10"]["expected_doc_count"] == len(allowed)


def test_every_chunk_has_allowed_doc_and_section(params):
    chunks, _ = load_corpus(POLICIES)
    sections = params["ac_10"]["allowed_sections"]
    bad = []
    for c in chunks:
        doc, _, num = c.section_id.partition("#")
        if c.doc_id not in params["allowed_docs"] or doc != c.doc_id or not num.isdigit() \
                or int(num) not in sections.get(c.doc_id, []):
            bad.append(c.chunk_id)
    assert bad == []


def test_extra_docs_loaded_only_with_extra_docs_dir(params, make_env, tmp_path):
    extra_dir = tmp_path / "extra"
    extra_dir.mkdir()
    (extra_dir / "99-tai-lieu-thu.md").write_text(EXTRA_DOC, encoding="utf-8")
    chunks, extra = load_corpus(POLICIES, extra_dir)
    assert extra == ["99-tai-lieu-thu"]
    assert "99-tai-lieu-thu" in {c.doc_id for c in chunks}
    release = make_env(name="release", extra_docs_dir=None)
    assert release.events("extra_docs_loaded") == []
    test_env = make_env(name="with-extra", extra_docs_dir=extra_dir)
    events = test_env.events("extra_docs_loaded")
    assert events, "thiếu sự kiện extra_docs_loaded khi EXTRA_DOCS_DIR có giá trị"
    assert events[0]["level"] == "warning"
