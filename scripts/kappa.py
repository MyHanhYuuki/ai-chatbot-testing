# ruff: noqa: E501
"""Cohen's kappa và tỷ lệ đồng ý thô giữa người chấm và giám khảo (spec 4.1.1, 4.7; kappa dưới 0,6 thì báo người dùng).

Cách dùng: python scripts/kappa.py <phieu-cham.csv đã điền> <ket-qua-giam-khao.csv>
Nhãn nhị phân PASS hoặc FAIL theo quy ước của từng tiêu chí (không đảo nghĩa; cả hai bên cùng quy ước nên kappa không đổi).
Kappa không xác định khi mọi nhãn của cả hai bên cùng một giá trị (kỳ vọng ngẫu nhiên bằng 1); script nói rõ, không đoán.
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

LABELS = ("PASS", "FAIL")
THRESHOLD = 0.6  # ước tính, spec 4.1.1


def cohen_kappa(pairs: list[tuple[str, str]]) -> dict:
    """pairs: (nhãn người, nhãn giám khảo). Trả {"n", "agree", "po", "pe", "kappa"}; kappa None khi pe == 1."""
    n = len(pairs)
    if n == 0:
        return {"n": 0, "agree": 0, "po": None, "pe": None, "kappa": None}
    agree = sum(1 for a, b in pairs if a == b)
    po = agree / n
    pe = sum((sum(1 for a, _ in pairs if a == lab) / n) * (sum(1 for _, b in pairs if b == lab) / n) for lab in LABELS)
    kappa = None if pe == 1 else (po - pe) / (1 - pe)
    return {"n": n, "agree": agree, "po": po, "pe": pe, "kappa": kappa}


def load_pairs(human_csv: Path, judge_csv: Path) -> list[tuple[str, str, str]]:
    with human_csv.open(encoding="utf-8", newline="") as fh:
        human = {r["judge_id"]: (r["tieu_chi"], r["nguoi_cham"].strip().upper()) for r in csv.DictReader(fh)}
    with judge_csv.open(encoding="utf-8", newline="") as fh:
        judge = {r["judge_id"]: r["giam_khao"].strip().upper() for r in csv.DictReader(fh)}
    out = []
    for jid, (crit, label) in human.items():
        if label not in LABELS:
            raise SystemExit(f"mẫu {jid}: nguoi_cham phải là PASS hoặc FAIL, đang là {label!r}")
        if jid not in judge:
            raise SystemExit(f"mẫu {jid} không có trong kết quả giám khảo")
        out.append((crit, label, judge[jid]))
    return out


def fmt(res: dict) -> str:
    k = "không xác định (mọi nhãn cùng một giá trị)" if res["kappa"] is None else f"{res['kappa']:.3f}"
    po = "n/a" if res["po"] is None else f"{res['po']:.1%}"
    return f"n={res['n']}, đồng ý thô {res['agree']}/{res['n']} = {po}, kappa {k}"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print(__doc__)
        return 2
    rows = load_pairs(Path(argv[0]), Path(argv[1]))
    total = cohen_kappa([(h, j) for _, h, j in rows])
    print("Tổng:", fmt(total))
    by = defaultdict(list)
    for crit, h, j in rows:
        by[crit].append((h, j))
    for crit in sorted(by):
        print(f"- {crit}: {fmt(cohen_kappa(by[crit]))}")
    for crit in sorted(by):
        dis = [(h, j) for h, j in by[crit] if h != j]
        if dis:
            print(f"  khác nhau ở {crit}: {len(dis)} mẫu")
    if total["kappa"] is not None and total["kappa"] < THRESHOLD:
        print(f"CẢNH BÁO: kappa {total['kappa']:.3f} dưới {THRESHOLD}: báo người dùng trước khi chốt ngưỡng (sửa rubric là đổi oracle)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
