# ruff: noqa: E501
"""So sánh chỉ đọc: số AC "chính thức" và số "nếu theo kết luận trong lý do" của một lần chạy (G09-1-01).

Cách dùng: python scripts/judge_sensitivity.py <run_id> [--out FILE]
Đọc results/tmp/<run_id>/raw/ (records.jsonl, judgments.jsonl) và meta.json; không gọi giám khảo, không sửa thư mục nào của
lần chạy. Cách đếm (diễn giải): với mỗi lần chấm có kết quả, lấy từ PASS hoặc FAIL cuối cùng đứng như một từ trong phần lý do;
khác kết quả chính thức (dòng kết luận) thì là "lần chấm có lý do trái kết luận". Số "nếu theo kết luận trong lý do" tính lại
toàn bộ báo cáo với kết luận của các lần đó được đổi theo lý do (đảo nghĩa theo `verdict_meaning` như thường).
Dấu hiệu lý do trái kết luận là heuristic, không phải kết quả của giám khảo; dùng để đối chiếu v1 và v2, không thay oracle.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.common import RESULTS, TMP, load_jsonl, write_json  # noqa: E402
from evals.judge import interpret  # noqa: E402
from evals.report import build_report  # noqa: E402

TOKEN_RE = re.compile(r"\b(PASS|FAIL)\b")


def reason_verdict(reason: str | None) -> str | None:
    """PASS hoặc FAIL cuối cùng đứng như một từ trong lý do (kể cả dạng **FAIL**), không có thì None."""
    toks = TOKEN_RE.findall(reason or "")
    return toks[-1] if toks else None


def contradicting(judgments: list[dict]) -> list[dict]:
    """Các lần chấm có kết quả mà lý do kết luận ngược dòng kết luận."""
    out = []
    for j in judgments:
        if j.get("verdict") in ("PASS", "FAIL"):
            rv = reason_verdict(j.get("reason"))
            if rv and rv != j["verdict"]:
                out.append(j)
    return out


def flipped(judgments: list[dict]) -> list[dict]:
    """Bản sao với kết luận đổi theo lý do ở các lần trái kết luận; `meaning` tính lại theo verdict_meaning."""
    out = []
    for j in judgments:
        j2 = copy.deepcopy(j)
        if j2.get("verdict") in ("PASS", "FAIL"):
            rv = reason_verdict(j2.get("reason"))
            if rv and rv != j2["verdict"]:
                j2["verdict"] = rv
                j2["meaning"] = interpret(j2["criterion"], rv)
        out.append(j2)
    return out


def load_meta(run_id: str) -> dict:
    for base in (RESULTS / run_id, TMP / run_id):
        if (base / "meta.json").exists():
            m = json.loads((base / "meta.json").read_text(encoding="utf-8"))
            return {**m, "run_id": run_id}
    raise SystemExit(f"không có meta.json của {run_id}")


def compare(run_id: str) -> dict:
    raw = TMP / run_id / "raw"
    meta = load_meta(run_id)
    meta.setdefault("official", False)
    judgments = load_jsonl(raw / "judgments.jsonl")
    canary_file = raw / "canary.txt"
    canary = canary_file.read_text(encoding="utf-8").strip() if canary_file.exists() else None
    expect = meta.get("expected")
    official_md, official = build_report(raw, meta, expect, canary)
    with tempfile.TemporaryDirectory(prefix="sens-") as tmp:
        alt = Path(tmp)
        (alt / "records.jsonl").write_bytes((raw / "records.jsonl").read_bytes())
        (alt / "judgments.jsonl").write_bytes("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in flipped(judgments)).encode("utf-8"))
        _, reasoned = build_report(alt, meta, expect, canary)
    rows = []
    for label in sorted(set(official["acs"]) | set(reasoned["acs"])):
        a, b = official["acs"].get(label, {}), reasoned["acs"].get(label, {})
        rows.append({"ac": label, "official": [a.get("x"), a.get("n")], "reason_based": [b.get("x"), b.get("n")],
                     "differs": (a.get("x"), a.get("n")) != (b.get("x"), b.get("n"))})
    bad = contradicting(judgments)
    return {"run_id": run_id, "judgments": len(judgments), "contradicting": len(bad),
            "by_criterion": dict(Counter(j["criterion"] for j in bad)),
            "by_verdict": dict(Counter(f"{j['verdict']}->{reason_verdict(j['reason'])}" for j in bad)),
            "judge_ids": [j["judge_id"] for j in bad], "rows": rows}


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--out", type=Path, help="ghi JSON (mặc định results/tmp/<run_id>/sensitivity.json)")
    args = ap.parse_args(argv)
    res = compare(args.run_id)
    print(f"Lần chạy {args.run_id}: {res['contradicting']}/{res['judgments']} lần chấm có lý do trái kết luận "
          f"(theo tiêu chí {res['by_criterion']}; theo chiều {res['by_verdict']})")
    print("AC | chính thức x/N | nếu theo kết luận trong lý do x/N | khác")
    for r in res["rows"]:
        a, b = r["official"], r["reason_based"]
        print(f"{r['ac']} | {a[0]}/{a[1]} | {b[0]}/{b[1]} | {'CÓ' if r['differs'] else 'không'}")
    write_json(args.out or TMP / args.run_id / "sensitivity.json", res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
