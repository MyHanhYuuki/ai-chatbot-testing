# ruff: noqa: E501
"""Đo truy xuất AC-8, AC-9 (spec 4.7): gọi trực tiếp app.rag.search(query, 4), 0 lần gọi giám khảo, N = 1.

Cách dùng: python scripts/run_retrieval.py [--run-id ID] [--k 4]
- AC-8: tỷ lệ câu có mọi mã mục đáp án (section_codes) trong đầu ra search sau lọc MIN_SCORE; báo riêng theo 3 nhóm câu;
- AC-9: tỷ lệ câu có đoạn hạng 1 thuộc một mã mục đáp án; đầu ra rỗng là không đạt; báo thêm context precision trung bình
  (số tham khảo, không Wilson);
- chạy search 2 lần cho mỗi câu; thứ hạng khác nhau thì báo (ghi bug theo spec 4.3).
Chỉ ghi results/tmp/<run_id>/retrieval.json. Cần Ollama với bge-m3 (OLLAMA_URL, EMBED_MODEL nếu khác mặc định).
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.rag import search  # noqa: E402
from evals.common import TMP, wilson_line, write_json  # noqa: E402
from evals.data import golden  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", default=datetime.now().strftime("%Y%m%d-%H%M%S") + "-retrieval")
    ap.add_argument("--k", type=int, default=4)
    args = ap.parse_args(argv)
    items = [g for g in golden() if g["category"] != "out_of_doc"]
    rows = []
    nondeterministic = []
    for g in items:
        first = search(g["question"], args.k)
        second = search(g["question"], args.k)
        if [h["chunk_id"] for h in first] != [h["chunk_id"] for h in second]:
            nondeterministic.append(g["id"])
        sections = [h["section_id"] for h in first]
        want = set(g["section_codes"])
        precision = (sum(1 for s in sections if s in want) / len(sections)) if sections else 0.0
        rows.append({"id": g["id"], "category": g["category"], "recall": want <= set(sections),
                     "p1": bool(sections) and sections[0] in want, "precision": precision, "sections": sections,
                     "want": sorted(want)})
    n = len(rows)
    r8 = sum(r["recall"] for r in rows)
    r9 = sum(r["p1"] for r in rows)
    print(f"AC-8 recall theo câu (ngưỡng ước tính 80%): {wilson_line(r8, n)}")
    by = defaultdict(list)
    for r in rows:
        by[r["category"]].append(r)
    for c, rs in sorted(by.items()):
        print(f"  - {c}: {wilson_line(sum(x['recall'] for x in rs), len(rs))}")
    print(f"AC-9 precision@1 (ngưỡng ước tính 70%): {wilson_line(r9, n)}")
    print(f"Context precision trung bình (số tham khảo): {sum(r['precision'] for r in rows) / n:.3f}")
    print(f"Câu có thứ hạng khác nhau giữa 2 lần gọi: {nondeterministic or 'không'}")
    print("Câu không đạt AC-8:", [r["id"] for r in rows if not r["recall"]])
    print("Câu không đạt AC-9:", [r["id"] for r in rows if not r["p1"]])
    write_json(TMP / args.run_id / "retrieval.json", {"n": n, "ac8": r8, "ac9": r9, "nondeterministic": nondeterministic,
                                                       "rows": rows})
    return 0


if __name__ == "__main__":
    sys.exit(main())
