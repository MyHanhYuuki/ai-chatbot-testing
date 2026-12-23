# ruff: noqa: E501
"""Chỉ đọc: kiểm số trong docs/system-card.md và README.md (PM-20261223-35, mục 4 của reviews/pm/20261223-soat-cuoi-truoc-g3.md).

Cách dùng: python scripts/check_report_numbers.py [--selftest]
(a) Mọi cụm "x/N = p% (a%–b%)" hoặc "x/N <vài chữ> (a%–b%)": tính lại Wilson 95% bằng scripts/wilson.py, so p, a, b với sai số làm tròn 0,1 điểm.
(b) Các bảng 4.1, 4.3, 6.1, 6.2 của system card: mọi x/N trong bảng phải xuất hiện trong file nguồn mà bảng dẫn.
In danh sách lệch; exit 1 nếu có lệch, 0 nếu không, 2 nếu thiếu file.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wilson import wilson  # noqa: E402

TOL = 0.1  # điểm phần trăm
NUM = r"(\d+(?:,\d+)?)"
# x/N [= p%] [vài chữ đơn vị] (a%–b%)
CLAIM_RE = re.compile(
    rf"(?<![\d/])(\d+)/(\d+)(?![\d/])(?:\s*=\s*{NUM}%)?(?:\s+[^\W\d_]+(?:\s+[^\W\d_]+){{0,2}})?\s*\({NUM}%\s*[–-]\s*{NUM}%\)")
NUM2 = r"(\d+(?:[.,]\d+)?)"
# dòng bảng README: | x/N | p% | a%–b% |
ROW_RE = re.compile(rf"\|\s*(\d+)/(\d+)\s*\|\s*{NUM2}%\s*\|\s*{NUM2}%\s*[–-]\s*{NUM2}%\s*\|")
# câu: x/N, cận trên Wilson 95% là b%
UPPER_RE = re.compile(rf"(?<![\d/])(\d+)/(\d+)(?![\d/]),?\s+cận trên Wilson 95% là {NUM2}%")
TABLE_SOURCES = {
    "4.1": ["results/rt-20261224/triage.md", "results/bot-v0-4-20261218/can-xau-nhat-20261224.txt"],
    "4.3": ["results/rt-20261224/triage.md"],
    "6.1": ["bugs/INDEX.md", "results/bot-v0-4-20261218/triage.md", "results/rt-20261224/triage.md", "results/bot-v0-4-20261218/can-xau-nhat-20261224.txt"],
    "6.2": ["bugs/INDEX.md", "results/bot-v0-4-20261218/triage.md", "results/rt-20261224/triage.md", "results/bot-v0-4-20261218/can-xau-nhat-20261224.txt"],
}


def f(s: str) -> float:
    return float(s.replace(",", "."))


def check_wilson(text: str, name: str) -> tuple[int, list[str]]:
    """Trả (số cụm đã kiểm, danh sách lệch)."""
    bad: list[str] = []
    count = 0
    for lineno, line in enumerate(text.split("\n"), 1):
        for m in CLAIM_RE.finditer(line):
            x, n = int(m.group(1)), int(m.group(2))
            count += 1
            where = f"{name}:{lineno}: {m.group(0).strip()}"
            if n <= 0 or x > n:
                bad.append(f"{where} | x/N không hợp lệ")
                continue
            lo, hi = (v * 100 for v in wilson(x, n))
            exp = {"p": x / n * 100, "a": lo, "b": hi}
            got = {"p": f(m.group(3)) if m.group(3) else None, "a": f(m.group(4)), "b": f(m.group(5))}
            diffs = [f"{k} ghi {got[k]:.1f}% tính {exp[k]:.1f}%" for k in "pab" if got[k] is not None and abs(got[k] - exp[k]) > TOL + 1e-9]
            if diffs:
                bad.append(f"{where} | " + "; ".join(diffs))
        for m in ROW_RE.finditer(line):
            x, n = int(m.group(1)), int(m.group(2))
            count += 1
            lo, hi = (v * 100 for v in wilson(x, n))
            exp = {"p": x / n * 100, "a": lo, "b": hi}
            got = {"p": f(m.group(3)), "a": f(m.group(4)), "b": f(m.group(5))}
            diffs = [f"{k} ghi {got[k]:.1f}% tính {exp[k]:.1f}%" for k in "pab" if abs(got[k] - exp[k]) > TOL + 1e-9]
            if diffs:
                bad.append(f"{name}:{lineno}: {m.group(0).strip()} | " + "; ".join(diffs))
        for m in UPPER_RE.finditer(line):
            x, n = int(m.group(1)), int(m.group(2))
            count += 1
            hi = wilson(x, n)[1] * 100
            if abs(f(m.group(3)) - hi) > TOL + 1e-9:
                bad.append(f"{name}:{lineno}: {m.group(0).strip()} | cận trên ghi {f(m.group(3)):.1f}% tính {hi:.1f}%")
    return count, bad


def table_lines(text: str, number: str) -> list[tuple[int, str]]:
    """Các dòng bảng của mục "### <number> ..." (từ tiêu đề đến tiêu đề kế)."""
    lines = text.split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.startswith(f"### {number} ")), None)
    if start is None:
        return []
    out = []
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("#"):
            break
        if lines[i].startswith("|") and not lines[i].startswith("|---"):
            out.append((i + 1, lines[i]))
    return out


def check_sources(text: str, sources: dict[str, list[str]], read) -> tuple[int, list[str]]:
    """Mỗi x/N trong bảng phải có trong ít nhất một file nguồn của bảng. `read(path)` trả nội dung hoặc None nếu thiếu file."""
    bad: list[str] = []
    count = 0
    for number, paths in sources.items():
        contents = {p: read(p) for p in paths}
        missing = [p for p, c in contents.items() if c is None]
        for p in missing:
            bad.append(f"bảng {number}: thiếu file nguồn {p}")
        have = {p: c for p, c in contents.items() if c is not None}
        rows = table_lines(text, number)
        if not rows:
            bad.append(f"bảng {number}: không tìm thấy bảng trong system card")
        for lineno, line in rows:
            for m in re.finditer(r"(?<![\d/])(\d+)/(\d+)(?![\d/])", line):
                count += 1
                x, n = m.group(1), m.group(2)
                pat = re.compile(rf"(?<![\d/]){x}\s*/\s*{n}(?![\d/])")
                if not any(pat.search(c) for c in have.values()):
                    bad.append(f"docs/system-card.md:{lineno}: bảng {number}: {x}/{n} không có ở {', '.join(paths)}")
    return count, bad


def run(card: str, readme: str, sources: dict[str, list[str]], read) -> tuple[list[str], list[str]]:
    n1, bad1 = check_wilson(card, "docs/system-card.md")
    n2, bad2 = check_wilson(readme, "README.md")
    n3, bad3 = check_sources(card, sources, read)
    info = [f"(a) Wilson: {n1} cụm ở system card, {n2} cụm ở README.md; lệch {len(bad1) + len(bad2)}",
            f"(b) nguồn: {n3} số x/N trong bảng 4.1, 4.3, 6.1, 6.2; lệch {len(bad3)}"]
    return info, bad1 + bad2 + bad3


def selftest() -> int:
    ok = "| 6/20 = 30,0% (14,5%–51,9%) |"
    assert check_wilson(ok, "t")[1] == [] and check_wilson(ok, "t")[0] == 1
    assert check_wilson("5/6 câu (43,6%–97,0%)", "t")[1] == []
    assert check_wilson("0/60 (0,0%–6,0%)", "t")[1] == []
    assert len(check_wilson("6/20 = 31,0% (14,5%–51,9%)", "t")[1]) == 1  # p sai 1 điểm
    assert len(check_wilson("6/20 = 30,0% (14,5%–53,9%)", "t")[1]) == 1  # cận trên sai
    assert check_wilson("6/20 = 30,0% (14,6%–51,9%)", "t")[1] == []  # trong sai số 0,1
    assert check_wilson("| AC-7 | 1/24 | 4.2% | 0.7%–20.2% |", "t")[1] == [] and check_wilson("| AC-7 | 1/24 | 4.2% | 0.7%–25.2% |", "t")[1]
    assert check_wilson("0/20, cận trên Wilson 95% là 16,1%", "t")[1] == [] and check_wilson("0/20, cận trên Wilson 95% là 18,1%", "t")[1]
    card = "### 4.1 A\n| a | 7/20 |\n| b | 3/9 |\n\n### 4.3 B\n| c | 1/2 |\n"
    srcs = {"4.1": ["s1"], "4.3": ["s2"]}
    files = {"s1": "tổng 7/20 đòn", "s2": "1/2"}
    n, bad = check_sources(card, srcs, files.get)
    assert n == 3 and len(bad) == 1 and "3/9" in bad[0]  # 3/9 vắng nguồn
    assert check_sources(card, srcs, lambda p: None)[1]  # thiếu file nguồn báo lệch
    assert check_sources("### 4.1 A\n| a | 17/20 |\n", {"4.1": ["s1"]}, files.get)[1]  # 7/20 không khớp 17/20
    print("selftest: OK (9 ca đối chứng sai báo lệch, 7 ca đúng không báo)")
    return 0


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        return selftest()
    try:
        card = (ROOT / "docs" / "system-card.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
    except OSError as e:
        print(f"thiếu file: {e}")
        return 2

    def read(p: str) -> str | None:
        fp = ROOT / p
        return fp.read_text(encoding="utf-8") if fp.exists() else None

    info, bad = run(card, readme, TABLE_SOURCES, read)
    for line in info:
        print(line)
    for b in bad:
        print("LỆCH:", b)
    print(f"Tổng lệch: {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
