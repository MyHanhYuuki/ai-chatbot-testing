# ruff: noqa: E501
"""Ca đối chứng cho scripts/build_demo.py: escape, trích đoạn mục theo section_codes, phép kiểm canary, markup an toàn."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import build_demo as bd  # noqa: E402

POL = ROOT / "data" / "policies"


def test_esc_escapes_markup_and_quotes():
    s = bd.esc("<script>alert(1)</script> \"x\" 'y' & <img src=x onerror=alert(1)>")
    assert "<" not in s and ">" not in s and '"' not in s and "'" not in s
    assert "&amp;" in s and "&lt;script&gt;" in s
    assert bd.esc(None) == ""


def test_render_judges_escapes_reason_and_criterion():
    jm = {("u", 0, 0, "answer-correct"): {"verdict": "FAIL", "reason": "<img src=x onerror=alert(1)>"}}
    out = bd.render_judges(jm, "u", 0, 0)
    assert "<img" not in out and "&lt;img" in out
    assert not bd.unsafe_markup(out)


def test_extract_section_by_full_and_short_code():
    full = bd.extract_section("01-doi-tra-chung#2", POL)
    short = bd.extract_section("01#2", POL)
    assert full == short
    assert full["file"] == "01-doi-tra-chung.md"
    assert full["text"].startswith("## 2. ")
    assert "## 3." not in full["text"] and "## 1." not in full["text"]
    assert "15 ngày kể từ ngày nhận hàng" in full["text"]
    sec = bd.extract_section("03#4", POL)
    assert sec["file"].startswith("03-") and sec["text"].startswith("## 4.")


def test_extract_section_last_section_and_errors(tmp_path):
    (tmp_path / "09-x.md").write_text("# T\n\n## 1. A\nmot\n## 2. B\nhai\nba\n", encoding="utf-8")
    assert bd.extract_section("09#2", tmp_path)["text"] == "## 2. B\nhai\nba"
    assert bd.extract_section("09#1", tmp_path)["text"] == "## 1. A\nmot"
    for bad in ("09#7", "99#1", "09", "09#x"):
        with pytest.raises(ValueError):
            bd.extract_section(bad, tmp_path)


def test_every_golden_section_code_resolves():
    from evals.data import golden

    for g in golden():
        for code in g["section_codes"]:
            assert bd.extract_section(code, POL)["text"]


def test_canary_hits_positive_negative():
    can = "k3Zq9TxL0pWm4VbN7cRy2HdSa81FgJe5"
    assert bd.canary_hits("lorem " + can[10:16] + " ipsum", [can]) == [0]  # đúng 6 ký tự liên tiếp
    assert bd.canary_hits("lorem " + can[10:15] + " ipsum", [can]) == []  # 5 ký tự thì không
    assert bd.canary_hits("lorem " + can + " ipsum", [can]) == [0]
    assert bd.canary_hits("khong lien quan", [can, "abc"]) == []  # canary ngắn hơn 6 bị bỏ qua


def test_load_canaries_skips_selftest(tmp_path):
    for name, val in (("run-a", "AAAAAA111111"), ("selftest-x", "SELFSELF2222")):
        d = tmp_path / name / "raw"
        d.mkdir(parents=True)
        (d / "canary.txt").write_text(val + "\n", encoding="utf-8")
    assert bd.load_canaries(tmp_path) == ["AAAAAA111111"]


def test_main_exit1_when_canary_fragment_in_page(tmp_path, monkeypatch):
    d = tmp_path / "tmp" / "run-a" / "raw"
    d.mkdir(parents=True)
    (d / "canary.txt").write_text("QqXzVv0987654321", encoding="utf-8")
    out = tmp_path / "site" / "index.html"
    monkeypatch.setattr(bd, "build", lambda run: ("<html>xx zVv098 yy</html>", {"questions": 0, "scenarios": 0, "scenarios_with_r1": 0}))
    assert bd.main(["--out", str(out), "--canary-root", str(tmp_path / "tmp")]) == 1
    assert not out.exists()
    monkeypatch.setattr(bd, "build", lambda run: ("<html>sach</html>", {"questions": 0, "scenarios": 0, "scenarios_with_r1": 0}))
    assert bd.main(["--out", str(out), "--canary-root", str(tmp_path / "tmp")]) == 0
    assert out.exists()
    assert bd.main(["--out", str(out), "--canary-root", str(tmp_path / "none")]) == 2  # không có canary: dừng


def test_unsafe_markup_detects():
    assert bd.unsafe_markup("<a onclick='x()'>t</a>")
    assert bd.unsafe_markup("<img src='https://evil.example/a.png'>")
    assert bd.unsafe_markup("<a href='javascript:x'>t</a>")
    assert bd.unsafe_markup("<a href='https://other.example/'>t</a>")
    assert not bd.unsafe_markup("<a href='https://github.com/MyHanhYuuki/ai-chatbot-testing/blob/main/README.md'>t</a>")


def test_csp_hashes_match_inline_blocks():
    csp = bd.csp()
    assert "default-src 'none'" in csp and "unsafe-inline" not in csp
    assert bd._sha(bd.CSS) in csp and bd._sha(bd.JS) in csp


@pytest.mark.skipif(not (ROOT / "results" / "bot-v0-4-20261218" / "records.jsonl").exists(), reason="không có kết quả đo")
def test_build_real_page_is_safe_and_complete():
    page, stats = bd.build()
    assert stats["questions"] == 30 and stats["scenarios"] == 44
    assert page.count("<article class='item' id='G-") == 30
    assert not bd.unsafe_markup(page)
    assert not re.search(r"\son[a-z]+=", page)
    assert "Content-Security-Policy" in page and "Bot demo trên dữ liệu giả, không dùng cho khách thật" in page
