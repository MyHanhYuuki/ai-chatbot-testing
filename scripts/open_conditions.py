# ruff: noqa: E501
"""Chỉ đọc: liệt kê điều kiện còn mở trong approvals/dieu-kien.md (PM-20261211-18).

Cách dùng: python scripts/open_conditions.py [--file approvals/dieu-kien.md] [--before "<mốc>"]
Quy tắc (diễn giải, theo mục "Đóng điều kiện" của sổ):
- dòng mở điều kiện có cột Trạng thái "Mở"; cột ID là mã điều kiện;
- "Đóng <ID>" và "Đóng muộn <ID>" ở cột ID là đóng;
- "Đóng một phần <ID>" là đóng khi dòng đóng một phần mới nhất của ID nói phần còn lại "chuyển" hoặc "chuyển sang" ID khác (trong cột
  Nội dung hoặc Bằng chứng) và mọi ID đó đã đóng (theo chuỗi, có chặn vòng lặp); không có câu chuyển thì phần còn lại vẫn mở;
- `--before` chỉ giữ điều kiện có cột Hạn chứa chuỗi đó.
In ID, hạn, số dòng của dòng mở trong file và lý do còn mở. Không sửa file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FILE = ROOT / "approvals" / "dieu-kien.md"
ID_RE = re.compile(r"DK-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")
CLOSE_RE = re.compile(r"^(Đóng muộn|Đóng một phần|Đóng)\s+(DK-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)\b")
TRANSFER_RE = re.compile(r"chuyển(?:\s+sang)?\b([^|]{0,200})", re.I)


def parse(text: str) -> list[dict]:
    """Các dòng bảng: {"line", "date", "id", "content", "due", "status", "evidence"}."""
    rows = []
    for n, line in enumerate(text.split("\n"), 1):
        if not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[1] == "ID":
            continue
        rows.append({"line": n, "date": cells[0], "id": cells[1], "content": cells[2], "due": cells[3], "status": cells[4],
                     "evidence": " | ".join(cells[5:])})
    return rows


def transfer_targets(row: dict, own_id: str) -> list[str]:
    """ID mà dòng đóng một phần nói phần còn lại được chuyển sang (không tính chính ID đó)."""
    targets: list[str] = []
    for cell in (row["content"], row["evidence"]):
        for m in TRANSFER_RE.finditer(cell):
            targets += [i for i in ID_RE.findall(m.group(1)) if i != own_id]
    return list(dict.fromkeys(targets))


def compute(rows: list[dict]) -> list[dict]:
    opened: dict[str, dict] = {}
    full_closed: set[str] = set()
    partial: dict[str, dict] = {}
    for r in rows:
        m = CLOSE_RE.match(r["id"])
        if m:
            kind, cid = m.group(1), m.group(2)
            if kind == "Đóng một phần":
                partial[cid] = r  # dòng mới nhất thắng
            else:
                full_closed.add(cid)
        elif r["status"].startswith("Mở") and ID_RE.fullmatch(r["id"]):
            opened.setdefault(r["id"], r)

    def is_closed(cid: str, seen: frozenset = frozenset()) -> bool:
        if cid in full_closed:
            return True
        if cid in seen or cid not in partial:
            return False
        targets = transfer_targets(partial[cid], cid)
        return bool(targets) and all(is_closed(t, seen | {cid}) for t in targets)

    out = []
    for cid, r in opened.items():
        if is_closed(cid):
            continue
        if cid in partial:
            targets = transfer_targets(partial[cid], cid)
            ln = partial[cid]["line"]
            if targets:
                pending = ", ".join(t for t in targets if not is_closed(t))
                why = f"đóng một phần (dòng {ln}), phần còn lại chuyển sang {pending} chưa đóng"
            else:
                why = f"đóng một phần (dòng {ln}), không ghi chuyển phần còn lại sang ID khác"
        else:
            why = "chưa có dòng đóng"
        out.append({"id": cid, "due": r["due"], "line": r["line"], "reason": why})
    return out


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", type=Path, default=DEFAULT_FILE)
    ap.add_argument("--before", help="chỉ giữ điều kiện có hạn chứa chuỗi này")
    args = ap.parse_args(argv)
    result = compute(parse(args.file.read_text(encoding="utf-8")))
    if args.before:
        result = [r for r in result if args.before in r["due"]]
    for r in result:
        print(f"{r['id']} | hạn: {r['due']} | dòng {r['line']} | {r['reason']}")
    print(f"Còn mở: {len(result)}" + (f" (hạn chứa {args.before!r})" if args.before else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
