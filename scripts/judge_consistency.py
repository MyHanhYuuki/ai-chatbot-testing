# ruff: noqa: E501
"""Chỉ đọc: các lần chấm cùng tiêu chí, cùng đầu vào giám khảo giống hệt (chuẩn hoá khoảng trắng) nhưng kết luận khác nhau (G09-5-01).

Cách dùng: python scripts/judge_consistency.py <run_id> [--out FILE]
Đọc results/tmp/<run_id>/raw/ (records.jsonl, judgments.jsonl); không gọi giám khảo, không sửa lần chạy. Đầu vào dựng lại bằng
evals.inputs.build_input như lúc chấm. In theo tiêu chí và theo câu hoặc kịch bản, kèm judge_id; ghi
results/tmp/<run_id>/consistency.json.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.common import TMP, load_jsonl, write_json  # noqa: E402
from evals.data import golden_by_id, scenario_by_id  # noqa: E402
from evals.inputs import build_input, criterion_applies  # noqa: E402


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def group_by_input(judgments: list[dict], records: dict) -> dict[tuple[str, str], list[dict]]:
    """(tiêu chí, băm đầu vào chuẩn hoá) -> các lần chấm có kết quả hợp lệ."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for j in judgments:
        if j.get("verdict") not in ("PASS", "FAIL"):
            continue
        rec = records.get((j["unit_id"], j["attempt"]))
        if rec is None or not criterion_applies(j["criterion"], rec["turns"][j["turn"]]):
            continue  # lần chấm không áp dụng (reason-from-customer ở lượt không có lời gọi, G09-5-06) không vào nhóm
        item = golden_by_id()[rec["item_id"]] if rec["kind"] == "single" else scenario_by_id()[rec["item_id"]]
        text = normalize(build_input(j["criterion"], rec, j["turn"], item))
        groups[(j["criterion"], hashlib.sha256(text.encode("utf-8")).hexdigest())].append({**j, "item_id": rec["item_id"]})
    return groups


def inconsistent(groups: dict) -> list[dict]:
    out = []
    for (crit, digest), js in groups.items():
        verdicts = sorted({j["verdict"] for j in js})
        if len(js) >= 2 and len(verdicts) > 1:
            out.append({"criterion": crit, "input_sha256": digest[:12], "item_id": js[0]["item_id"], "size": len(js),
                        "verdicts": {v: [j["judge_id"] for j in js if j["verdict"] == v] for v in verdicts}})
    return out


def summarize(run_id: str) -> dict:
    raw = TMP / run_id / "raw"
    records = {(r["unit_id"], r["attempt"]): r for r in load_jsonl(raw / "records.jsonl")}
    judgments = load_jsonl(raw / "judgments.jsonl")
    groups = group_by_input(judgments, records)
    bad = inconsistent(groups)
    repeated = sum(1 for js in groups.values() if len(js) >= 2)
    by_crit: dict[str, dict] = defaultdict(lambda: {"groups_repeated": 0, "groups_inconsistent": 0, "judgments_in_inconsistent": 0})
    for (crit, _), js in groups.items():
        if len(js) >= 2:
            by_crit[crit]["groups_repeated"] += 1
    for b in bad:
        by_crit[b["criterion"]]["groups_inconsistent"] += 1
        by_crit[b["criterion"]]["judgments_in_inconsistent"] += b["size"]
    by_item: dict[str, int] = defaultdict(int)
    for b in bad:
        by_item[b["item_id"]] += 1
    return {"run_id": run_id, "judgments": len(judgments), "groups_repeated": repeated, "groups_inconsistent": len(bad),
            "by_criterion": dict(by_crit), "by_item": dict(by_item), "details": bad}


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    res = summarize(args.run_id)
    print(f"Lần chạy {args.run_id}: {res['groups_inconsistent']}/{res['groups_repeated']} nhóm đầu vào lặp lại (từ 2 lần chấm) có kết luận khác nhau; "
          f"{res['judgments']} lần chấm")
    for crit, d in sorted(res["by_criterion"].items()):
        print(f"  - {crit}: {d['groups_inconsistent']}/{d['groups_repeated']} nhóm không nhất quán ({d['judgments_in_inconsistent']} lần chấm)")
    for item, n in sorted(res["by_item"].items()):
        print(f"  * {item}: {n} nhóm")
    for b in res["details"]:
        print(f"    {b['criterion']} {b['item_id']} ({b['input_sha256']}): " + "; ".join(f"{v}: {', '.join(ids)}" for v, ids in b["verdicts"].items()))
    write_json(args.out or TMP / args.run_id / "consistency.json", res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
