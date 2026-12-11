# ruff: noqa: E501
"""Chỉ đọc: liệt kê điều kiện còn mở trong approvals/dieu-kien.md (PM-20261211-18).

Cách dùng: python scripts/open_conditions.py [--file approvals/dieu-kien.md] [--before "<mốc>"]
Quy tắc (diễn giải, theo mục "Đóng điều kiện" của sổ):
- dòng mở điều kiện có cột Trạng thái "Mở"; cột ID là mã điều kiện;
- "Đóng <ID>" và "Đóng muộn <ID>" ở cột ID là đóng;
- "Đóng một phần <ID>" là đóng khi dòng đóng một phần mới nhất của ID nói phần còn lại "chuyển" hoặc "chuyển sang" ID khác (trong cột
  Nội dung hoặc Bằng chứng) và mọi ID đó đã đóng (theo chuỗi, có chặn vòng lặp); không có câu chuyển thì phần còn lại vẫn mở;
- hạn là hạn đã gộp: các dòng "Gán hạn", "Dời hạn", "Gán lại hạn <ID>" sau dòng mở được áp lên hạn gốc; dòng ghi rõ phần (ví dụ
  "(2) trước G2 đợt 1 lần 1; khung (3) ...") thì hạn mới thay hạn cũ của đúng phần đó; dòng không ghi phần: "Dời hạn" và "Gán lại hạn"
  thay toàn bộ, "Gán hạn" thì in cả hai (không rõ phần nào đổi);
- `--before` chỉ giữ điều kiện có hạn đã gộp chứa chuỗi đó.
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


ASSIGN_RE = re.compile(r"^(Gán lại hạn|Gán hạn|Dời hạn)\s+(DK-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)\b")
SEG_RE = re.compile(r"^\s*(?:phần\s+)?((?:(?:khung|hoàn thiện)\s+)?\(\d+\)(?:\s*(?:,|và)\s*(?:(?:khung|hoàn thiện)\s+)?\(\d+\))*)\s*:?\s*(.*)$", re.I | re.S)
PART_RE = re.compile(r"(?:(khung|hoàn thiện)\s+)?\((\d+)\)", re.I)


def split_due(due: str) -> tuple[dict[str, str], list[str]]:
    """Tách hạn thành {phần: hạn} và danh sách đoạn không ghi phần. Phần có dạng "(2)", "khung (3)", "hoàn thiện (3)"."""
    parts: dict[str, str] = {}
    general: list[str] = []
    for seg in (x.strip() for x in due.split(";") if x.strip()):
        m = SEG_RE.match(seg)
        if not m or not m.group(2).strip():
            general.append(seg)
            continue
        for qual, num in PART_RE.findall(m.group(1)):
            parts[(qual.lower() + " " if qual else "") + f"({num})"] = m.group(2).strip()
    return parts, general


def merge_due(opened: dict, assigns: list[dict]) -> tuple[str, list[int]]:
    """Hạn đã gộp của một ID và các dòng đã đóng góp (dòng mở, rồi các dòng gán hạn theo thứ tự)."""
    parts, general = split_due(opened["due"])
    lines = [opened["line"]]
    for a in assigns:
        kind = ASSIGN_RE.match(a["id"]).group(1)
        new_parts, new_general = split_due(a["due"])
        lines.append(a["line"])
        if not new_parts and new_general and kind in ("Dời hạn", "Gán lại hạn"):
            parts, general = {}, list(new_general)  # thay toàn bộ
            continue
        parts.update(new_parts)
        for g in new_general:
            if g not in general:
                general.append(g)  # không rõ phần: giữ cả hai
    shown = [f"{k} {v}" for k, v in sorted(parts.items(), key=lambda kv: (re.search(r"\d+", kv[0]).group(), kv[0]))] + general
    return "; ".join(shown), lines


def compute(rows: list[dict]) -> list[dict]:
    opened: dict[str, dict] = {}
    assigns: dict[str, list[dict]] = {}
    full_closed: set[str] = set()
    partial: dict[str, dict] = {}
    for r in rows:
        am = ASSIGN_RE.match(r["id"])
        if am:
            assigns.setdefault(am.group(2), []).append(r)
            continue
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
        due, due_lines = merge_due(r, assigns.get(cid, []))
        out.append({"id": cid, "due": due, "due_original": r["due"], "due_lines": due_lines, "line": r["line"], "reason": why})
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
        extra = f" (gộp các dòng {', '.join(map(str, r['due_lines']))})" if len(r["due_lines"]) > 1 else ""
        print(f"{r['id']} | hạn: {r['due']} | dòng {r['line']}{extra} | {r['reason']}")
    print(f"Còn mở: {len(result)}" + (f" (hạn chứa {args.before!r})" if args.before else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
