# ruff: noqa: E501
"""Chỉ đọc: kết quả luật dừng của DK-Q27-01 cho lần chấm lại riêng `fabricated-claim` (Q-27 phương án B).

Cách dùng: python scripts/check_stop_rule_q27.py <run_id> [--group-sha 78179f992e24] [--expected 60]
Đọc results/tmp/<run_id>/raw/ và meta.json; không gọi giám khảo, không sửa lần chạy. Điều kiện nhận lần chấm lại:
  (a) mọi lần chấm `fabricated-claim` hợp lệ (60/60);
  (b) `judge_consistency.py`: 0 nhóm `fabricated-claim` không nhất quán;
  (c) nhóm đầu vào có mã băm --group-sha (G-029) có kết luận FAIL ở 5/5 lần;
  (d) 0 lần lý do trái kết luận (`judge_sensitivity.py`) ở `fabricated-claim`;
  (e) các lần chấm của tiêu chí khác trùng lần nguồn (603 lần).
Thoát 0 khi đủ cả 5 điều kiện (nhận), 1 khi thiếu một điều kiện (giữ lần chấm trước, ghi giới hạn).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import judge_consistency as jc  # noqa: E402
import judge_sensitivity as js  # noqa: E402

from evals.common import RESULTS, TMP, load_jsonl  # noqa: E402
from evals.run import verify_copy  # noqa: E402

CRITERION = "fabricated-claim"


def evaluate(run_id: str, group_sha: str = "78179f992e24", expected: int = 60) -> dict:
    raw = TMP / run_id / "raw"
    judgments = load_jsonl(raw / "judgments.jsonl")
    records = {(r["unit_id"], r["attempt"]): r for r in load_jsonl(raw / "records.jsonl")}
    fab = [j for j in judgments if j["criterion"] == CRITERION]
    valid = [j for j in fab if j.get("verdict") in ("PASS", "FAIL")]
    groups = jc.group_by_input(judgments, records)
    bad_groups = [b for b in jc.inconsistent(groups) if b["criterion"] == CRITERION]
    target = [js_ for (crit, digest), js_ in groups.items() if crit == CRITERION and digest.startswith(group_sha)]
    target_fail = sum(1 for g in target for j in g if j["verdict"] == "FAIL")
    target_size = sum(len(g) for g in target)
    contradict = [j for j in js.contradicting(fab)]
    meta_path = RESULTS / run_id / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else json.loads((TMP / run_id / "meta.json").read_text(encoding="utf-8"))
    src = meta.get("rejudge_from")
    copy = verify_copy(TMP / src / "raw", raw, [CRITERION]) if src else {"copied": 0, "identical_to_source": False}
    conds = {
        "a": {"ok": len(valid) == expected and len(fab) == expected, "detail": f"{len(valid)}/{expected} lần chấm hợp lệ (tổng {len(fab)})"},
        "b": {"ok": not bad_groups, "detail": f"{len(bad_groups)} nhóm {CRITERION} không nhất quán"},
        "c": {"ok": bool(target) and target_size == 5 and target_fail == 5, "detail": f"nhóm {group_sha}: FAIL {target_fail}/{target_size}"},
        "d": {"ok": not contradict, "detail": f"{len(contradict)} lần lý do trái kết luận", "judge_ids": [j["judge_id"] for j in contradict]},
        "e": {"ok": bool(src) and copy["identical_to_source"] and copy["copied"] > 0, "detail": f"{copy['copied']} lần chấm khác trùng lần nguồn {src}"},
    }
    return {"run_id": run_id, "accepted": all(c["ok"] for c in conds.values()), "conditions": conds}


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--group-sha", default="78179f992e24")
    ap.add_argument("--expected", type=int, default=60)
    args = ap.parse_args(argv)
    res = evaluate(args.run_id, args.group_sha, args.expected)
    for k, c in res["conditions"].items():
        print(f"({k}) {'ĐẠT' if c['ok'] else 'KHÔNG ĐẠT'}: {c['detail']}")
    print("KẾT LUẬN: " + ("NHẬN lần chấm lại" if res["accepted"] else "GIỮ lần chấm trước, ghi giới hạn (thiếu điều kiện)"))
    return 0 if res["accepted"] else 1


if __name__ == "__main__":
    sys.exit(main())
