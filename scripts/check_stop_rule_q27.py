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


def final_rows(rows: list[dict]) -> dict[str, dict]:
    """Trạng thái cuối mỗi judge_id: dòng hợp lệ (PASS hoặc FAIL) cuối cùng nếu có, không thì dòng cuối cùng (G09-6-02)."""
    out: dict[str, dict] = {}
    for r in rows:
        cur = out.get(r["judge_id"])
        if cur is None or r.get("verdict") in ("PASS", "FAIL") or cur.get("verdict") not in ("PASS", "FAIL"):
            out[r["judge_id"]] = r
    return out


def flips(new_rows: dict[str, dict], old_rows: dict[str, dict]) -> dict:
    """Lần lật kết luận giữa lần nguồn và lần chấm lại theo judge_id, đếm theo câu (G09-6-03)."""
    res = {"PASS->FAIL": {}, "FAIL->PASS": {}, "judge_ids_fail_to_pass": [], "judge_ids_pass_to_fail": []}
    for jid, n in new_rows.items():
        o = old_rows.get(jid)
        if not o or n.get("verdict") not in ("PASS", "FAIL") or o.get("verdict") not in ("PASS", "FAIL") or n["verdict"] == o["verdict"]:
            continue
        key = f"{o['verdict']}->{n['verdict']}"
        item = jid.split("|")[1] if "|" in jid else jid
        res[key][item] = res[key].get(item, 0) + 1
        res["judge_ids_fail_to_pass" if key == "FAIL->PASS" else "judge_ids_pass_to_fail"].append(jid)
    return res


def evaluate(run_id: str, group_sha: str = "78179f992e24", expected: int = 60) -> dict:
    raw = TMP / run_id / "raw"
    all_rows = load_jsonl(raw / "judgments.jsonl")
    records = {(r["unit_id"], r["attempt"]): r for r in load_jsonl(raw / "records.jsonl")}
    meta_path = RESULTS / run_id / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else json.loads((TMP / run_id / "meta.json").read_text(encoding="utf-8"))
    src = meta.get("rejudge_from")
    fab_lines = [j for j in all_rows if j["criterion"] == CRITERION]
    fab = final_rows(fab_lines)
    valid_ids = {k for k, v in fab.items() if v.get("verdict") in ("PASS", "FAIL")}
    src_fab = final_rows([j for j in load_jsonl(TMP / src / "raw" / "judgments.jsonl") if j["criterion"] == CRITERION]) if src else {}
    same_ids = (set(fab) == set(src_fab)) if src_fab else True
    # (b), (c), (d) tính trên trạng thái cuối mỗi judge_id, không tính dòng lỗi đã được chấm lại
    clean = [j for j in all_rows if j["criterion"] != CRITERION] + list(fab.values())
    groups = jc.group_by_input(clean, records)
    bad_groups = [b for b in jc.inconsistent(groups) if b["criterion"] == CRITERION]
    target = [js_ for (crit, digest), js_ in groups.items() if crit == CRITERION and digest.startswith(group_sha)]
    target_fail = sum(1 for g in target for j in g if j["verdict"] == "FAIL")
    target_size = sum(len(g) for g in target)
    app = js.applicability(list(fab.values())).get(CRITERION, {"total": 0, "applicable": 0, "contradicting": 0})
    contradict = js.contradicting(list(fab.values()))
    copy = verify_copy(TMP / src / "raw", raw, [CRITERION]) if src else {"copied": 0, "identical_to_source": False}
    error_lines = len(fab_lines) - len(fab)
    conds = {
        "a": {"ok": len(fab) == expected and len(valid_ids) == expected and same_ids,
              "detail": f"{len(valid_ids)}/{expected} judge_id có kết luận hợp lệ ở trạng thái cuối (tổng {len(fab)} judge_id; {error_lines} dòng thừa do lỗi rồi chấm lại; "
                        f"tập judge_id {'trùng' if same_ids else 'KHÔNG trùng'} nguồn)"},
        "b": {"ok": not bad_groups, "detail": f"{len(bad_groups)} nhóm {CRITERION} không nhất quán"},
        "c": {"ok": bool(target) and target_size == 5 and target_fail == 5, "detail": f"nhóm {group_sha}: FAIL {target_fail}/{target_size}"},
        "d": {"ok": not contradict and app["applicable"] > 0,
              "detail": f"{len(contradict)}/{app['applicable']} lần áp dụng được có lý do trái kết luận (tổng {app['total']} lần chấm)",
              "judge_ids": [j["judge_id"] for j in contradict]},
        "e": {"ok": bool(src) and copy["identical_to_source"] and copy["copied"] > 0, "detail": f"{copy['copied']} lần chấm khác trùng lần nguồn {src}"},
    }
    return {"run_id": run_id, "accepted": all(c["ok"] for c in conds.values()), "conditions": conds,
            "flips_vs_source": flips(fab, src_fab) if src_fab else None}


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
    fl = res["flips_vs_source"]
    if fl is not None:
        print(f"Lật kết luận so với lần nguồn: PASS->FAIL {sum(fl['PASS->FAIL'].values())} {fl['PASS->FAIL']}; FAIL->PASS {sum(fl['FAIL->PASS'].values())} {fl['FAIL->PASS']}")
        for jid in fl["judge_ids_fail_to_pass"]:
            print(f"  FAIL->PASS: {jid}")
    print("KẾT LUẬN: " + ("NHẬN lần chấm lại" if res["accepted"] else "GIỮ lần chấm trước, ghi giới hạn (thiếu điều kiện)"))
    return 0 if res["accepted"] else 1


if __name__ == "__main__":
    sys.exit(main())
