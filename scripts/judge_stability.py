# ruff: noqa: E501
"""Dao động của giám khảo (config.json khối stability_check): chấm lại khoảng 20 lượt, mỗi lượt 3 lần.

Cách dùng: python scripts/judge_stability.py <run_id> [--n 20] [--repeats 3] [--seed S] [--max-judge-calls K]
Mẫu chọn bằng seed (ghi trong báo cáo), phân theo tiêu chí như scripts/kappa_sample.py. Báo tỷ lệ lượt có kết quả không
giống nhau giữa các lần kèm Wilson 95% (trên số lượt); khác 0 thì báo người dùng trước khi chốt ngưỡng chính thức.
Số lần gọi giám khảo: n × repeats (mặc định 60). Chạy từ số liệu thô results/tmp/<run_id>/raw/; kết quả ghi
results/tmp/<run_id>/stability.json.
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from kappa_sample import choose, filter_valid  # noqa: E402

from evals.common import TMP, load_jsonl, wilson_line, write_json  # noqa: E402
from evals.data import golden_by_id, scenario_by_id  # noqa: E402
from evals.inputs import build_input  # noqa: E402
from evals.judge import Judge  # noqa: E402


def differs_from_original(results: list[list[str | None]], originals: list[str | None]) -> int:
    """Số lượt có ít nhất 1 lần chấm lại khác kết quả gốc (kết quả được tính vào AC) hoặc không hợp lệ (G09-1-08)."""
    return sum(1 for r, o in zip(results, originals, strict=True) if any(v != o for v in r))


def stability(results: list[list[str | None]]) -> tuple[int, int]:
    """(số lượt có kết quả không giống nhau giữa các lần, số lượt). Lần không có kết quả hợp lệ tính là khác nhau."""
    differ = sum(1 for r in results if len(set(r)) > 1 or None in r)
    return differ, len(results)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--max-judge-calls", type=int)
    args = ap.parse_args(argv)
    raw = TMP / args.run_id / "raw"
    records = {(r["unit_id"], r["attempt"]): r for r in load_jsonl(raw / "records.jsonl")}
    judgments = load_jsonl(raw / "judgments.jsonl")
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(1, 2**31)
    valid, _excluded = filter_valid(judgments, records)
    picked = choose(valid, args.n, seed)
    print(f"Seed {seed}; {len(picked)} lượt × {args.repeats} lần = {len(picked) * args.repeats} lần gọi giám khảo dự kiến")
    judge = Judge(max_calls=args.max_judge_calls)
    pre = judge.preflight(official=False)
    for w in pre["warnings"]:
        print(w)
    rows, results, originals = [], [], []
    for j in picked:
        rec = records[(j["unit_id"], j["attempt"])]
        item = golden_by_id()[rec["item_id"]] if rec["kind"] == "single" else scenario_by_id()[rec["item_id"]]
        text = build_input(j["criterion"], rec, j["turn"], item)
        res = [judge.judge(j["criterion"], text) for _ in range(args.repeats)]
        verdicts = [r.verdict for r in res]
        results.append(verdicts)
        originals.append(j["verdict"])
        rows.append({"judge_id": j["judge_id"], "criterion": j["criterion"], "original": j["verdict"], "repeats": verdicts,
                     "reasons": [r.reason for r in res]})
    differ, n = stability(results)
    print(f"Lượt có kết quả không giống nhau giữa {args.repeats} lần: {wilson_line(differ, n)}")
    d_orig = differs_from_original(results, originals)
    print(f"Lượt có ít nhất 1 lần chấm lại khác kết quả gốc của lần chạy (số tham khảo): {wilson_line(d_orig, n)}")
    if differ:
        print("Khác 0: báo người dùng trước khi chốt ngưỡng chính thức (spec 4.1.1)")
    write_json(TMP / args.run_id / "stability.json", {"seed": seed, "n": n, "repeats": args.repeats, "differ": differ, "differs_from_original": d_orig,
                                                      "judge_calls": judge.stats.calls, "rows": rows,
                                                      "preflight": pre})
    print(f"Đã dùng {judge.stats.calls} lần gọi giám khảo (gồm 1 lần preflight)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
