# ruff: noqa: E501
"""Đối chiếu trang demo `site/index.html` với nguồn: thẻ số với system card và can-xau-nhat, số câu đạt khi lọc với khung tổng hợp.

Cách dùng: `python scripts/check_demo_page.py [--page site/index.html]`; exit 0 khi khớp, exit 1 khi lệch (in từng lệch).
Cách đếm ở đây viết độc lập với `scripts/build_demo.py` (không import hàm đếm), để lỗi đếm của một bên bị bên kia bắt.
"""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = "bot-v0-4-20261218"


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
        elif tag == "li" and "data-group" in a:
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
    for key, a in card.items():
        if not re.search(rf"data-card='{key}'[^>]*><span class='ver'>[^<]+</span>", page):
            errs.append(f"thẻ {key} thiếu nhãn phiên bản")
        _ = a
    # lọc so với khung tổng hợp: mỗi nhóm, số đơn vị có data-r-<nhóm> = pass phải bằng data-pass ở khung tổng hợp
    for g, s in c.sums.items():
        for st in ("pass", "fail", "blocked"):
            n = sum(1 for it in c.items if it["data-kind"] == "q" and it.get(f"data-r-{g}") == st)
            if str(n) != s[f"data-{st}"]:
                errs.append(f"nhóm {g}: lọc '{st}' ra {n}, khung tổng hợp ghi {s['data-' + st]}")
        tot = sum(1 for it in c.items if it["data-kind"] == "q" and f"data-r-{g}" in it)
        if str(tot) != s["data-n"]:
            errs.append(f"nhóm {g}: tổng {tot} khác {s['data-n']}")
    if len(c.sums) != 4:
        errs.append(f"khung tổng hợp có {len(c.sums)} nhóm, cần 4")
    nb = sum(1 for it in c.items if it["data-result"] == "blocked")
    if nb != 7:
        errs.append(f"số đơn vị 'bản phát hành chặn' là {nb}, cần 7")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--page", default=str(ROOT / "site" / "index.html"))
    a = ap.parse_args(argv)
    errs = check(Path(a.page).read_text(encoding="utf-8"))
    for e in errs:
        print("LỆCH:", e, file=sys.stderr)
    if not errs:
        print("khớp: 5 thẻ số với nguồn, số đơn vị theo bộ lọc với khung tổng hợp 4 nhóm, 7 đơn vị bị chặn")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
