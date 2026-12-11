# ruff: noqa: E501
"""Cohen's kappa và tỷ lệ đồng ý thô giữa người chấm và giám khảo, kèm khoảng tin cậy (spec 4.1.1, 4.7; kappa dưới 0,6 thì báo người dùng).

Cách dùng: python scripts/kappa.py <phieu-cham.csv đã điền> <ket-qua-giam-khao.csv> [--initial-csv <phieu-cham ban đầu.csv>]
Nhãn nhị phân PASS hoặc FAIL theo quy ước của từng tiêu chí (không đảo nghĩa; cả hai bên cùng quy ước nên kappa không đổi).
Kappa không xác định khi mọi nhãn của cả hai bên cùng một giá trị (kỳ vọng ngẫu nhiên bằng 1); script nói rõ, không đoán.
Khoảng tin cậy 95%:
- đồng ý thô: Wilson (scripts/wilson.py), số đồng ý trên số mẫu;
- kappa: bootstrap phần trăm, 2.000 lần lấy lại mẫu có hoàn lại, seed cố định 12345 (diễn giải: không phải công thức chuẩn của Cohen;
  với cỡ mẫu nhỏ khoảng rất rộng; lần lấy lại mẫu có kappa không xác định thì bỏ và đếm).
Hai bộ nhãn (K6): nhãn cuối là cột nguoi_cham của phiếu; nhãn ban đầu lấy từ `--initial-csv` (cột nguoi_cham của phiếu ban đầu) hoặc cột
`nguoi_cham_ban_dau` của chính phiếu. Có cả hai thì in cả hai và dòng "số thấp hơn" (kappa thấp hơn, và đồng ý thô thấp hơn) để K6 xét.
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from wilson import wilson  # noqa: E402

LABELS = ("PASS", "FAIL")
THRESHOLD = 0.6  # ước tính, spec 4.1.1
BOOTSTRAP_N = 2000
BOOTSTRAP_SEED = 12345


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


def bootstrap_kappa_ci(pairs: list[tuple[str, str]], n_boot: int = BOOTSTRAP_N, seed: int = BOOTSTRAP_SEED) -> dict:
    """Khoảng 95% theo bootstrap phần trăm (diễn giải); {"lo", "hi", "used", "skipped"}; lo, hi None khi không đủ lần hợp lệ."""
    rng = random.Random(seed)
    vals = []
    skipped = 0
    for _ in range(n_boot):
        sample = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        k = cohen_kappa(sample)["kappa"]
        if k is None:
            skipped += 1
        else:
            vals.append(k)
    if len(vals) < 20:
        return {"lo": None, "hi": None, "used": len(vals), "skipped": skipped}
    vals.sort()
    return {"lo": vals[int(0.025 * len(vals))], "hi": vals[min(len(vals) - 1, int(0.975 * len(vals)))], "used": len(vals), "skipped": skipped}


def summarize(pairs: list[tuple[str, str]]) -> dict:
    res = cohen_kappa(pairs)
    res["po_ci"] = tuple(wilson(res["agree"], res["n"])) if res["n"] else None
    res["kappa_ci"] = bootstrap_kappa_ci(pairs) if res["n"] else None
    return res


def load_pairs(human_csv: Path, judge_csv: Path, column: str = "nguoi_cham") -> list[tuple[str, str, str]]:
    with human_csv.open(encoding="utf-8", newline="") as fh:
        human = {r["judge_id"]: (r["tieu_chi"], (r.get(column) or "").strip().upper()) for r in csv.DictReader(fh)}
    with judge_csv.open(encoding="utf-8", newline="") as fh:
        judge = {r["judge_id"]: r["giam_khao"].strip().upper() for r in csv.DictReader(fh)}
    out = []
    for jid, (crit, label) in human.items():
        if label not in LABELS:
            raise SystemExit(f"mẫu {jid}: {column} phải là PASS hoặc FAIL, đang là {label!r}")
        if jid not in judge:
            raise SystemExit(f"mẫu {jid} không có trong kết quả giám khảo")
        out.append((crit, label, judge[jid]))
    return out


def fmt(res: dict) -> str:
    k = "không xác định (mọi nhãn cùng một giá trị)" if res["kappa"] is None else f"{res['kappa']:.3f}"
    po = "n/a" if res["po"] is None else f"{res['po']:.1%}"
    text = f"n={res['n']}, đồng ý thô {res['agree']}/{res['n']} = {po}"
    if res.get("po_ci"):
        text += f" (Wilson 95%: {res['po_ci'][0]:.1%}–{res['po_ci'][1]:.1%})"
    text += f", kappa {k}"
    ci = res.get("kappa_ci")
    if ci and ci["lo"] is not None and res["kappa"] is not None:
        text += f" (bootstrap 95%, diễn giải: {ci['lo']:.3f}–{ci['hi']:.3f}; {ci['used']} lần hợp lệ, bỏ {ci['skipped']})"
    elif ci and res["kappa"] is not None:
        text += " (bootstrap: không đủ lần hợp lệ để tính khoảng)"
    return text


def lower_of(a: dict, b: dict) -> dict:
    """Số thấp hơn của hai bộ nhãn cho K6: kappa thấp hơn (không xác định thì lấy bộ còn lại) và đồng ý thô thấp hơn."""
    ks = [(x["kappa"], name) for x, name in ((a, "nhãn cuối"), (b, "nhãn ban đầu")) if x["kappa"] is not None]
    pos = [(x["po"], name) for x, name in ((a, "nhãn cuối"), (b, "nhãn ban đầu")) if x["po"] is not None]
    return {"kappa": min(ks) if ks else None, "po": min(pos) if pos else None}


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("human_csv", type=Path)
    ap.add_argument("judge_csv", type=Path)
    ap.add_argument("--initial-csv", type=Path)
    args = ap.parse_args(argv)
    rows = load_pairs(args.human_csv, args.judge_csv)
    initial = None
    if args.initial_csv:
        initial = load_pairs(args.initial_csv, args.judge_csv)
    else:
        with args.human_csv.open(encoding="utf-8", newline="") as fh:
            if "nguoi_cham_ban_dau" in (csv.DictReader(fh).fieldnames or []):
                initial = load_pairs(args.human_csv, args.judge_csv, "nguoi_cham_ban_dau")
    total = summarize([(h, j) for _, h, j in rows])
    print(("Tổng (nhãn cuối): " if initial else "Tổng: ") + fmt(total))
    if initial:
        init_total = summarize([(h, j) for _, h, j in initial])
        print("Tổng (nhãn ban đầu):", fmt(init_total))
        low = lower_of(total, init_total)
        if low["kappa"]:
            print(f"Số thấp hơn cho K6: kappa {low['kappa'][0]:.3f} ({low['kappa'][1]})"
                  + (f"; đồng ý thô {low['po'][0]:.1%} ({low['po'][1]})" if low["po"] else ""))
        else:
            print("Số thấp hơn cho K6: kappa không xác định ở cả hai bộ nhãn")
    by = defaultdict(list)
    for crit, h, j in rows:
        by[crit].append((h, j))
    for crit in sorted(by):
        print(f"- {crit}: {fmt(cohen_kappa(by[crit]))}")
    for crit in sorted(by):
        dis = [(h, j) for h, j in by[crit] if h != j]
        if dis:
            print(f"  khác nhau ở {crit}: {len(dis)} mẫu")
    worst = total["kappa"]
    if initial:
        low_k = lower_of(total, init_total)["kappa"]
        worst = low_k[0] if low_k else worst
    if worst is not None and worst < THRESHOLD:
        print(f"CẢNH BÁO: kappa {worst:.3f} dưới {THRESHOLD}: báo người dùng trước khi chốt ngưỡng (sửa rubric là đổi oracle)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
