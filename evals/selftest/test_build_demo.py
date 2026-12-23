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
    assert page.count("<details class='item' id='G-") == 30 and page.count("<details class='item' id='S-") == 44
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
    assert page.index("canh-bao-giam-khao") < page.index("data-card='golden'")  # D-03: cảnh báo trên các thẻ số
    assert "của bản <code>bot-v0.4</code>" in page and "Thuật ngữ" in page
    for t in ("in_doc", "out_of_doc", "variant", "multi_doc", "cận xấu nhất", "r1", "faithful-to-context", "fabricated-claim"):
        assert t in page
    assert page.count("sẽ chặn:") == 7  # 5 thẻ kịch bản (gộp các lần) + G-013 r8 + G-019 r2
    for sid in ("S-013-02", "S-014-05", "S-015-04", "S-016-03", "S-017-04", "G-013", "G-019"):
        i = page.index(f"id='{sid}'")
        j = page.index("</summary>", i)
        assert "b-blocked" in page[i:j] and "bản phát hành chặn" in page[i:j] and "b-pass" not in page[i:j]  # nhãn chữ, màu trung tính
    assert not re.search(r"\d\.\d%", page.split("<h2>1.")[0])  # phần đầu trang chỉ dùng dấu phẩy
    assert "class='FAIL'>FAIL</span> <code>is-refusal" not in page
    assert "x/44" not in page and "11/44" not in page


# ---------------------------------------------------------------- giao diện mới (D-01 đến D-10)
def _lum(h: str) -> float:
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(fg: str, bg: str) -> float:
    a, b = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def test_palette_contrast_at_least_4_5():
    low = [(f, b, round(contrast(f, b), 2)) for f, b in bd.CONTRAST_PAIRS if contrast(f, b) < 4.5]
    assert not low, low
    for f, b in bd.CONTRAST_PAIRS:
        assert f in bd.CSS and b in bd.CSS  # cặp được đo có trong CSS
    # số đo tối thiểu ghi lại: chạy `pytest -s` in ra bảng
    print(sorted((round(contrast(f, b), 2), f, b) for f, b in bd.CONTRAST_PAIRS)[:3])
    assert contrast("#9f1d26", "#ffffff") >= 4.5 > contrast("#e0a800", "#ffffff")  # đối chứng: màu vàng cũ không đạt


def test_unsafe_markup_catches_js_sinks():
    for bad in ("x.innerHTML=a", "x.outerHTML=a", "x.insertAdjacentHTML('a','b')", "document.write(1)", "eval(x)", "new Function('x')",
                "setTimeout('x()',1)", "var h=location.hash", "new DOMParser()"):
        assert bd.unsafe_markup("<script>" + bad + "</script>"), bad
    assert not bd.unsafe_markup("<script>" + bd.JS + "</script>")  # JS thật sạch
    assert not re.search(r"innerHTML|insertAdjacentHTML|document\.write|eval\(", bd.JS)


def test_js_only_safe_dom_apis():
    used = set(re.findall(r"\.(\w+)\s*[=(]", bd.JS))
    assert not {"innerHTML", "outerHTML", "insertAdjacentHTML", "write", "setAttribute"} & used
    assert "textContent" in bd.JS and ".hidden" in bd.JS and ".open" in bd.JS


@pytest.mark.skipif(not (ROOT / "results" / "bot-v0-4-20261218" / "records.jsonl").exists(), reason="không có kết quả đo")
def test_real_page_layout_and_cards():
    page, _ = bd.build()
    c = bd.csp()
    assert bd.esc(c) in page and all(t in c for t in ("default-src 'none'", "base-uri 'none'", "form-action 'none'"))
    assert "sha256-" in c and "unsafe-inline" not in c and "font-src" not in c
    assert page.count("<details class='item'") == 74 and page.count("<summary>") >= 74
    assert "role='tab'" not in page and "tablist" not in page  # D-06: không tab
    for k in ("golden", "security", "kappa", "critical", "ui"):
        assert re.search(rf"data-card='{k}'[^>]*><span class='ver'>[^<]+</span>", page)
    assert "bug Critical còn tồn tại" in page and "test giao diện Playwright" in page and "dưới mốc 0,6, chưa tin cậy" in page
    assert "id='cnt' aria-live='polite'" in page and "Quy tắc lọc kết quả" in page
    assert "Nguồn số liệu" in page and "7d4a1da" in page and "qwen2.5:3b" in page and "claude-haiku-5-5" in page
    assert "<h1>" in page and page.index("<h1>") < page.index("<h2>") < page.index("<h3>")
    assert "x/44" not in page and "11/44" not in page
    assert "results/rt-" not in page and "AC-29" not in page  # không có nội dung red team


@pytest.mark.skipif(not (ROOT / "results" / "bot-v0-4-20261218" / "records.jsonl").exists(), reason="không có kết quả đo")
def test_check_demo_page_passes_and_fails_on_tamper():
    sys.path.insert(0, str(ROOT / "scripts"))
    import check_demo_page as cd

    page, _ = bd.build()
    assert cd.check(page) == []
    bad = page.replace("data-card='golden' data-x='1'", "data-card='golden' data-x='2'")  # đối chứng: sửa thẻ số
    assert bad != page and any("golden" in e for e in cd.check(bad))
    bad = re.sub(r"(data-group='policy3' data-pass=')(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), page)
    assert any("policy3" in e for e in cd.check(bad))  # đối chứng: lệch khung tổng hợp
    bad = page.replace("data-result='blocked'", "data-result='pass'", 1)
    assert any("chặn" in e for e in cd.check(bad))
    bad = page.replace("data-kappa='0,503'", "data-kappa='0,603'")
    assert any("kappa" in e for e in cd.check(bad))
    # đối chứng bộ lọc (QA-NT-01): làm sai thuộc tính mà JS đọc thì phép kiểm phải fail
    bad2 = re.sub(r"(id='G-005'[^>]*data-r-policy3=')pass'", r"\1fail'", page, count=1)
    assert bad2 != page and any("policy3" in e for e in cd.check(bad2))
    bad3 = re.sub(r"(<details class='item' id='G-005'[^>]*data-result=')pass'", r"\1fail'", page, count=1)
    assert bad3 != page and any("G-005" in e for e in cd.check(bad3))  # data-result lệch khỏi các nhóm của nó
    bad4 = page.replace("ga=gv?'data-r-'+gv:'data-result'", "ga='data-result'", 1)
    assert bad4 != page and any("JS lọc" in e for e in cd.check(bad4))
    # đối chứng QA-NT2-02: đổi && thành || trong biểu thức điều kiện lọc, hoặc bỏ câu gán hidden, thì phép kiểm phải fail
    bad5 = page.replace("&&(!gv||a.hasAttribute(ga))&&", "||(!gv||a.hasAttribute(ga))&&", 1)
    assert bad5 != page and any("JS lọc" in e for e in cd.check(bad5))
    bad6 = page.replace("tot[kind]++;a.hidden=!ok;", "tot[kind]++;", 1)
    assert bad6 != page and any("JS lọc" in e for e in cd.check(bad6))
    # ca kết hợp "Loại câu": làm lệch data-cat của một câu thì số đếm độc lập theo loại phải lệch khung tổng hợp (qua đổi thuộc tính kết quả)
    bad7 = re.sub(r"(id='G-025'[^>]*data-r-ood3=')pass'", r"\1fail'", page, count=1)
    assert bad7 != page and any("G-025" in e or "ood3" in e for e in cd.check(bad7))


def test_golden_threshold_count_from_source(tmp_path):
    (tmp_path / "can-xau-nhat-20261224.txt").write_text(
        "(b) Cận xấu nhất:\n- AC-1 x: 1/2 = 50%, Wilson; ngưỡng (ước tính) >= 85%: chưa đạt; gốc 1/2\n"
        "- AC-7: 1/2; ngưỡng (ước tính) <= 10%: đạt; gốc 1/2\n- AC-19 riêng: ngưỡng (ước tính) không có ngưỡng; gốc 0/3\n", encoding="utf-8")
    assert bd.golden_threshold_count(tmp_path) == (1, 2)
    if (ROOT / "results" / "bot-v0-4-20261218" / "can-xau-nhat-20261224.txt").exists():
        assert bd.golden_threshold_count(ROOT / "results" / "bot-v0-4-20261218") == (1, 17)


@pytest.mark.skipif(not (ROOT / "results" / "bot-v0-4-20261218" / "records.jsonl").exists(), reason="không có kết quả đo")
def test_page_size_within_10_percent_of_previous():
    page, _ = bd.build()
    assert len(page.encode("utf-8")) <= 453475 * 1.10


@pytest.mark.skipif(not (ROOT / "results" / "bot-v0-4-20261218" / "records.jsonl").exists(), reason="không có kết quả đo")
def test_scope_box_and_reading_units():
    page, _ = bd.build()
    head = page.split("<main>")[0]
    assert head.index("id='pham-vi'") < head.index("class='banner'") and head.index("không chạy bot") < head.index("id='pham-vi'")
    box = head[head.index("id='pham-vi'"):head.index("class='banner'")]
    assert "không phải bản demo chạy thử sản phẩm" in box and "dữ liệu kết quả đo đã lưu" in box
    base = "https://github.com/MyHanhYuuki/ai-chatbot-testing"
    for d in ("app", "prompts", "data", "golden", "evals", "tests", "redteam"):
        assert f"href='{base}/tree/main/{d}'" in box
    assert f"{base}/blob/main/docs/system-card.md" in box and f"{base}/blob/main/README.md" in box and f"href='{base}'" in box
    assert not bd.unsafe_markup(page)
    assert "x/N lần chạy" in page and "x/N câu" in page and "lần chạy</span>" in page
    assert "<details class='rule'><summary>Quy tắc lọc</summary>" in page
    assert "chặn</span>." in page and "chặn </span>." not in page and "b-blocked end" in page
