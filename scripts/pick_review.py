"""Chọn ngẫu nhiên 1 kết luận trong approvals/INDEX.md để người dùng xem lại.

Cách dùng: python scripts/pick_review.py [seed]
Không truyền seed thì dùng ngày hiện tại (YYYYMMDD) làm seed, để cùng ngày chọn lại ra cùng kết quả.
In dòng được chọn và số dòng kết luận đã có.
"""

from __future__ import annotations

import datetime
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\|\s*\d{2}/\d{2}/\d{4}\s*\|")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    rows = [l for l in (ROOT / "approvals/INDEX.md").read_text(encoding="utf-8").splitlines() if ROW.match(l)]
    if not rows:
        print("Chưa có kết luận nào.")
        return 1
    seed = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().strftime("%Y%m%d")
    pick = random.Random(seed).choice(rows)
    print(f"Số kết luận: {len(rows)}; seed: {seed}")
    print(f"Chọn: {pick}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
