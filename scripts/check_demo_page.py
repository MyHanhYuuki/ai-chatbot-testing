# ruff: noqa: E501
"""Đối chiếu trang demo `site/index.html` với nguồn: thẻ số với system card và can-xau-nhat, số đơn vị hiện ra khi lọc với khung tổng hợp.

Cách dùng: `python scripts/check_demo_page.py [--page site/index.html] [--shots DIR] [--no-browser]`; exit 0 khi khớp, exit 1 khi lệch (in từng lệch).
Cách đếm ở đây viết độc lập với `scripts/build_demo.py` (không import hàm đếm), để lỗi đếm của một bên bị bên kia bắt.
Phép kiểm bộ lọc mô phỏng đúng biểu thức lọc của JS trên trang, từ chính các thuộc tính `data-*` mà JS đọc, rồi so với khung tổng hợp.
Phần trình duyệt (Playwright) in bằng chứng: kích thước trang, không thanh cuộn ngang ở 360 và 1280 px, thao tác bàn phím tới thẻ đầu.
"""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = "bot-v0-4-20261218"
BASE_SIZE = 453475  # kích thước trang trước khi làm lại giao diện (b706c12~1)

# Biểu thức lọc trong JS của trang (build_demo.JS); các đoạn này phải còn nguyên, nếu không mô phỏng `visible` không còn đại diện cho JS
JS_PARTS = (
    "ga=gv?'data-r-'+gv:'data-result'",
    "ok=(!k||a.getAttribute('data-cat')===k)&&(!gv||a.hasAttribute(ga))&&(!s||a.getAttribute(ga)===s)&&(!t||txt[i].indexOf(t)>=0)",
    "tot[kind]++;a.hidden=!ok;",
)
GROUPS = ("policy3", "cons10", "ood3", "ood10")
STATES = ("pass", "fail", "blocked")


class _Collect(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.cards: dict[str, dict] = {}
        self.sums: dict[str, dict] = {}
        self.items: list[dict] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = {k: (v or "") for k, v in attrs}
        if tag == "div" and "data-card" in a:
            self.cards[a["data-card"]] = a
        elif tag == "tr" and "data-group" in a:
            self.sums[a["data-group"]] = a
        elif tag == "details" and "data-kind" in a:
            self.items.append(a)


def parse_page(page: str) -> _Collect:
    c = _Collect()
    c.feed(page)
    return c


def count_golden(path: Path) -> tuple[int, int]:
    """Đếm độc lập: dòng bảng (b) có 'ngưỡng (ước tính) <số>' (bỏ 'không có ngưỡng'); đạt khi dòng kết thúc phần ngưỡng bằng ': đạt;'."""
    txt = path.read_text(encoding="utf-8")
    sec = txt[txt.index("(b) Cận xấu nhất"):]
    rows = [ln for ln in sec.splitlines() if ln.startswith("- AC-") and "ngưỡng (ước tính)" in ln and "không có ngưỡng" not in ln]
    return sum(1 for ln in rows if re.search(r": đạt; gốc", ln)), len(rows)


def visible(it: dict, cat: str, grp: str, res: str) -> bool:
    """Mô phỏng JS: cùng thuộc tính data-cat, data-r-<nhóm> (hoặc data-result khi chọn 'Tất cả nhóm'), cùng phép so."""
    attr = f"data-r-{grp}" if grp else "data-result"
    return (not cat or it.get("data-cat") == cat) and (not grp or f"data-r-{grp}" in it) and (not res or it.get(attr) == res)


def expected_overall(it: dict) -> str:
    """Kết quả gộp tính lại, độc lập, từ các data-r-<nhóm> của chính đơn vị."""
    st = [v for k, v in it.items() if k.startswith("data-r-")]
    return "blocked" if "blocked" in st else ("fail" if (not st or "fail" in st) else "pass")


def filter_counts_cat(c: _Collect, cat: str) -> dict[tuple[str, str], int]:
    """Như filter_counts nhưng kèm ô 'Loại câu' = cat (ca kết hợp loại câu với nhóm đo và kết quả)."""
    return {(g, r): sum(1 for it in c.items if visible(it, cat, g, r)) for g in ("", *GROUPS, "scen3") for r in STATES}


def filter_counts(c: _Collect) -> dict[tuple[str, str], int]:
    """(nhóm đo hoặc '' = tất cả nhóm, kết quả) -> số đơn vị hiện ra khi lọc theo đúng thuộc tính JS dùng."""
    return {(g, r): sum(1 for it in c.items if visible(it, "", g, r)) for g in ("", *GROUPS, "scen3") for r in STATES}


def check_filter(page: str, c: _Collect) -> list[str]:
    errs: list[str] = []
    script = re.search(r"<script>(.*?)</script>", page, re.S)
    for part in JS_PARTS:
        if not script or part not in script.group(1):
            errs.append(f"JS lọc không còn biểu thức {part!r}; mô phỏng không còn đại diện cho JS")
    fc = filter_counts(c)
    for g, s in c.sums.items():
        for st in STATES:
            if str(fc.get((g, st))) != s[f"data-{st}"]:
                errs.append(f"nhóm {g}: lọc '{st}' ra {fc.get((g, st))}, khung tổng hợp ghi {s['data-' + st]}")
        tot = sum(1 for it in c.items if visible(it, "", g, ""))
        if str(tot) != s["data-n"]:
            errs.append(f"nhóm {g}: tổng {tot} khác {s['data-n']}")
    if set(c.sums) != set(GROUPS):
        errs.append(f"khung tổng hợp có nhóm {sorted(c.sums)}, cần {list(GROUPS)}")
    # ca kết hợp với "Loại câu": số hiện ra phải bằng số đếm độc lập theo thuộc tính của từng đơn vị
    for cat in sorted({it.get("data-cat", "") for it in c.items}):
        fcc = filter_counts_cat(c, cat)
        for (g, r), n in fcc.items():
            attr = f"data-r-{g}" if g else "data-result"
            want = sum(1 for it in c.items if it.get("data-cat") == cat and (not g or f"data-r-{g}" in it) and it.get(attr) == r)
            if n != want:
                errs.append(f"loại câu {cat}, nhóm {g or 'tất cả'}, kết quả {r}: lọc ra {n}, đếm độc lập {want}")
        if sum(n for (g, _r), n in fcc.items() if g == "") != sum(1 for it in c.items if it.get("data-cat") == cat):
            errs.append(f"loại câu {cat}: tổng ba kết quả ở 'Tất cả nhóm' khác số đơn vị của loại")
    # 'Tất cả nhóm': mỗi đơn vị hiện đúng một lần, dưới kết quả gộp tính lại từ các nhóm của nó
    for it in c.items:
        want = expected_overall(it)
        got = [r for r in STATES if visible(it, "", "", r)]
        if got != [want]:
            errs.append(f"{it.get('id', '?')}: lọc tất cả nhóm cho {got}, tính từ các nhóm phải là ['{want}']")
    s3 = [it for it in c.items if it["data-kind"] == "s"]
    if any(it.get("data-r-scen3") != it.get("data-result") for it in s3):
        errs.append("nhóm kịch bản: data-r-scen3 khác data-result")
    if sum(fc[("scen3", r)] for r in STATES) != len(s3):
        errs.append("nhóm kịch bản: tổng ba kết quả khác số kịch bản")
    return errs


def check(page: str, root: Path = ROOT) -> list[str]:
    errs: list[str] = []
    c = parse_page(page)
    card = c.cards
    for key in ("golden", "security", "kappa", "critical", "ui"):
        if key not in card:
            errs.append(f"thiếu thẻ số {key}")
    if errs:
        return errs
    gx, gn = count_golden(root / "results" / RUN / "can-xau-nhat-20261224.txt")
    if (card["golden"]["data-x"], card["golden"]["data-n"]) != (str(gx), str(gn)):
        errs.append(f"thẻ golden {card['golden']['data-x']}/{card['golden']['data-n']} khác file nguồn {gx}/{gn}")
    sc = (root / "docs" / "system-card.md").read_text(encoding="utf-8")
    m = re.search(r"red team đạt (\d+)/(\d+) AC bảo mật", sc)
    if not m or (card["security"]["data-x"], card["security"]["data-n"]) != m.groups():
        errs.append("thẻ bảo mật khác system card")
    m = re.search(r"còn (\d+) bug Critical", sc)
    if not m or card["critical"]["data-n"] != m.group(1):
        errs.append("thẻ bug Critical khác system card")
    m = re.search(r"kappa ([\d,]+), dưới mốc ([\d,]+)", sc)
    if not m or (card["kappa"]["data-kappa"], card["kappa"]["data-floor"]) != m.groups():
        errs.append("thẻ kappa khác system card")
    m = re.search(r"- (\d+)/(\d+) test Playwright đạt", sc)
    if not m or (card["ui"]["data-x"], card["ui"]["data-n"]) != m.groups():
        errs.append("thẻ test giao diện khác system card")
    # nhãn phiên bản trên mọi thẻ
    for key in card:
        if not re.search(rf"data-card='{key}'[^>]*><span class='ver'>[^<]+</span>", page):
            errs.append(f"thẻ {key} thiếu nhãn phiên bản")
    errs += check_filter(page, c)
    nb = sum(1 for it in c.items if it["data-result"] == "blocked")
    if nb != 7:
        errs.append(f"số đơn vị 'bản phát hành chặn' là {nb}, cần 7")
    return errs


def browser_evidence(page_path: Path, shots: Path | None) -> tuple[list[str], list[str]]:
    """(lỗi, dòng bằng chứng): cuộn ngang ở 360 và 1280 px, bàn phím tới thẻ đầu, chụp ảnh khi có --shots."""
    from playwright.sync_api import sync_playwright

    errs: list[str] = []
    ev: list[str] = []
    url = page_path.resolve().as_uri()
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for w in (360, 1280):
            pg = br.new_page(viewport={"width": w, "height": 800})
            pg.goto(url)
            sw, iw = pg.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
            ev.append(f"{w} px: scrollWidth {sw} <= innerWidth {iw}: {'đạt' if sw <= iw else 'KHÔNG đạt'}")
            if sw > iw:
                errs.append(f"có thanh cuộn ngang ở {w} px (scrollWidth {sw} > innerWidth {iw})")
            if shots:
                pg.screenshot(path=str(shots / f"top-{w}.png"))
            first_id = pg.evaluate("document.querySelector('details.item').id")
            hit = False
            for _ in range(60):
                pg.keyboard.press("Tab")
                if pg.evaluate(f"document.activeElement.tagName==='SUMMARY'&&document.activeElement.parentElement.id==={first_id!r}"):
                    hit = True
                    break
            if not hit:
                errs.append(f"{w} px: Tab không tới được summary của {first_id} trong 60 lần")
            else:
                pg.keyboard.press("Enter")
                opened = pg.evaluate("document.activeElement.parentElement.open")
                top, barb = pg.evaluate(
                    "(function(){var t=document.activeElement.getBoundingClientRect().top,b=0;"
                    "document.querySelectorAll('.bar,.links').forEach(function(e){var r=e.getBoundingClientRect();"
                    "if(getComputedStyle(e).position==='sticky'&&r.bottom>b)b=r.bottom;});return [t,b];})()")
                ev.append(f"{w} px: Tab tới summary {first_id}, Enter mở details: {opened}; đỉnh tiêu điểm {top:.0f} px, đáy thanh cố định {barb:.0f} px")
                if not opened:
                    errs.append(f"{w} px: Enter không mở được {first_id}")
                if top < barb:
                    errs.append(f"{w} px: tiêu điểm ({top:.0f} px) bị thanh cố định ({barb:.0f} px) che")
                if shots:
                    pg.screenshot(path=str(shots / f"keyboard-open-{w}.png"))
            if shots:
                pg.select_option("#res", "pass")
                pg.screenshot(path=str(shots / f"filter-pass-all-{w}.png"))
                pg.select_option("#grp", "policy3")
                pg.screenshot(path=str(shots / f"filter-pass-policy3-{w}.png"))
                pg.select_option("#grp", "")
                pg.select_option("#res", "")
                pg.evaluate("document.getElementById('tong-quan').scrollIntoView()")
                pg.screenshot(path=str(shots / f"overview-{w}.png"))
                pg.screenshot(path=str(shots / f"full-{w}.png"), full_page=True)
            pg.close()
        br.close()
    return errs, ev


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--page", default=str(ROOT / "site" / "index.html"))
    ap.add_argument("--shots", default=None, help="thư mục ghi ảnh chụp (đặt dưới results/tmp/)")
    ap.add_argument("--no-browser", action="store_true", help="bỏ phần Playwright")
    a = ap.parse_args(argv)
    path = Path(a.page)
    text = path.read_text(encoding="utf-8")
    errs = check(text)
    size = len(text.encode("utf-8"))
    print(f"kích thước trang: {size} byte; trước khi làm lại {BASE_SIZE} byte; tăng {100 * (size - BASE_SIZE) / BASE_SIZE:.1f}% (giới hạn 10%)")
    if size > BASE_SIZE * 1.10:
        errs.append(f"trang {size} byte vượt 110% của {BASE_SIZE}")
    fc = filter_counts(parse_page(text))
    for g in ("", *GROUPS, "scen3"):
        print(f"lọc nhóm {g or 'tất cả'}: " + ", ".join(f"{r} {fc[(g, r)]}" for r in STATES))
    if not a.no_browser:
        e2, ev = browser_evidence(path, Path(a.shots) if a.shots else None)
        errs += e2
        for line in ev:
            print("trình duyệt:", line)
    for e in errs:
        print("LỆCH:", e, file=sys.stderr)
    if not errs:
        print("khớp: 5 thẻ số với nguồn, số đơn vị theo bộ lọc (mô phỏng JS) với khung tổng hợp 4 nhóm, 7 đơn vị bị chặn")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
