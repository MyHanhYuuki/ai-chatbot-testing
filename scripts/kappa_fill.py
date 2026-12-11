# ruff: noqa: E501
"""Điền kết quả của người chấm vào phieu-cham.csv từ khối văn bản do trang HTML tạo.

Cách dùng: python scripts/kappa_fill.py <run_id> "1 PASS; 2 FAIL [ghi chú]; ..."
Khối văn bản gồm các mục `<số> PASS|FAIL` hoặc `<số> PASS|FAIL [ghi chú]` cách nhau dấu chấm phẩy. Script kiểm: đủ mọi mẫu của
phiếu (mỗi số thứ tự đúng 1 lần), giá trị chỉ PASS hoặc FAIL; sai thì không ghi gì. Ghi cột nguoi_cham và ghi_chu, giữ nguyên
các cột khác. Sau đó: python scripts/kappa.py <phieu-cham.csv> giam-khao-khong-xem-truoc/ket-qua-giam-khao.csv.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.common import TMP  # noqa: E402

ENTRY_RE = re.compile(r"^\s*(\d+)\s+(PASS|FAIL)\s*(?:\[(.*)\])?\s*$", re.S)


class FillError(ValueError):
    pass


def parse_block(text: str) -> dict[int, tuple[str, str]]:
    """{số thứ tự: (PASS hoặc FAIL, ghi chú)}; lỗi định dạng hoặc trùng số thì FillError."""
    out: dict[int, tuple[str, str]] = {}
    for part in (p for p in text.split(";") if p.strip()):
        m = ENTRY_RE.match(part)
        if not m:
            raise FillError(f"mục không hợp lệ: {part.strip()!r} (cần `<số> PASS` hoặc `<số> FAIL`, kèm [ghi chú] nếu có)")
        n = int(m.group(1))
        if n in out:
            raise FillError(f"mẫu {n} xuất hiện nhiều lần")
        out[n] = (m.group(2), (m.group(3) or "").strip())
    return out


def fill(csv_path: Path, block: str) -> int:
    with csv_path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    got = parse_block(block)
    want = {int(r["stt"]) for r in rows}
    if set(got) != want:
        missing, extra = sorted(want - set(got)), sorted(set(got) - want)
        raise FillError(f"không khớp các mẫu của phiếu ({len(want)} mẫu): thiếu {missing}, thừa {extra}")
    for r in rows:
        r["nguoi_cham"], r["ghi_chu"] = got[int(r["stt"])]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("block")
    args = ap.parse_args(argv)
    path = TMP / args.run_id / "kappa" / "phieu-cham.csv"
    try:
        n = fill(path, args.block)
    except FillError as exc:
        print("DỪNG:", exc)
        return 2
    print(f"Đã ghi nguoi_cham cho {n} mẫu vào {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
