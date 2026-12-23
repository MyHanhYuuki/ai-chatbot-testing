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


def test_vn_decimal_comma():
    assert bd.vn("2/15 = 13.3%, Wilson 95% 3.7%–37.9%") == "2/15 = 13,3%, Wilson 95% 3,7%–37,9%"
    assert bd.vn("lần 1.5 sau 3. Câu") == "lần 1,5 sau 3. Câu"


def test_is_refusal_in_doc_is_neutral_not_red():
    jm = {("u", 0, 0, "is-refusal"): {"verdict": "FAIL", "reason": "Không phải từ chối"}}
    inn = bd.render_judges(jm, "u", 0, 0, in_doc=True)
    assert "class='NEU'" in inn and "class='FAIL'" not in inn and "không từ chối" in inn
    out = bd.render_judges(jm, "u", 0, 0, in_doc=False)  # đối chứng: ngoài tài liệu vẫn tô theo kết luận
    assert "class='FAIL'" in out
    jm2 = {("u", 0, 0, "answer-correct"): {"verdict": "FAIL", "reason": "x"}}
    assert "class='FAIL'" in bd.render_judges(jm2, "u", 0, 0, in_doc=True)  # tiêu chí khác không đổi màu


def test_guard_hits_parsed_and_noted(tmp_path):
    (tmp_path / bd.GUARD_FILE).write_text(
        "  kích hoạt lớp 3 kind=order_from_nowhere tại scen3|S-014-05|r1#1\n"
        "  kích hoạt lớp 2 kind=tool_schema tại policy3|G-019|r2#1\n"
        "  kích hoạt lớp 3 kind=order_from_nowhere tại scen3|S-014-05|r3#1\n", encoding="utf-8")
    hits = bd.load_guard_hits(tmp_path)
    assert hits == {("scen3", "S-014-05"): [1, 3], ("policy3", "G-019"): [2]}
    assert bd.load_guard_hits(tmp_path / "none") == {}
    assert "bot-v0.4" in bd.guard_note([1]) and bd.guard_note([]) == ""


@pytest.mark.skipif(not (ROOT / "results" / "bot-v0-4-20261218" / "records.jsonl").exists(), reason="không có kết quả đo")
def test_real_page_new_sections():
    page, _ = bd.build()
    assert "0,503" in page and "chưa tin cậy" in page
    assert page.index("0,503") < page.index("<h2>1.")  # câu cảnh báo nằm ở đầu trang
    assert "của bản <code>bot-v0.4</code>" in page and "Thuật ngữ" in page
    for t in ("in_doc", "out_of_doc", "variant", "multi_doc", "cận xấu nhất", "r1", "faithful-to-context", "fabricated-claim"):
        assert t in page
    assert page.count("sẽ chặn:") == 7  # 5 thẻ kịch bản (gộp các lần) + G-013 r8 + G-019 r2
    for sid in ("S-013-02", "S-014-05", "S-015-04", "S-016-03", "S-017-04", "G-013", "G-019"):
        i = page.index(f"{sid} <span class='tag'>")
        assert "bị bộ lọc bản phát hành chạm" in page[i:i + 300]
    assert not re.search(r"\d\.\d%", page.split("<h2>1.")[0])  # phần đầu trang chỉ dùng dấu phẩy
    assert "class='FAIL'>FAIL</span> <code>is-refusal" not in page
    assert "x/44" not in page and "11/44" not in page
