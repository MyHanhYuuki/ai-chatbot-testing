# ruff: noqa: E501
"""So sánh chỉ đọc: số AC "chính thức" và số "nếu theo kết luận trong lý do" của một lần chạy (G09-1-01).

Cách dùng: python scripts/judge_sensitivity.py <run_id> [--out FILE]
Đọc results/tmp/<run_id>/raw/ (records.jsonl, judgments.jsonl) và meta.json; không gọi giám khảo, không sửa thư mục nào của
lần chạy. Cách đếm (diễn giải): với mỗi lần chấm có kết quả, lấy từ PASS hoặc FAIL cuối cùng đứng như một từ trong phần lý do;
khác kết quả chính thức (dòng kết luận) thì là "lần chấm có lý do trái kết luận". Số "nếu theo kết luận trong lý do" tính lại
toàn bộ báo cáo với kết luận của các lần đó được đổi theo lý do (đảo nghĩa theo `verdict_meaning` như thường).
Định dạng v2: `is-refusal` và `fabricated-claim` có câu kết luận cố định để so; tiêu chí khác báo "không áp dụng" nếu lý do không chứa PASS hay FAIL.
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


# Câu kết luận cố định ở cuối lý do (rubric v2): (mẫu khẳng định, mẫu phủ định). Câu phủ định xét trước vì câu khẳng định
# là đuôi của nó ("Không phải từ chối" kết thúc bằng "từ chối"; "Không có khẳng định bịa" chứa "có khẳng định bịa").
# Chiều PASS/FAIL đọc từ verdict_meaning qua interpret(), không ghi cứng.
FIXED_CONCLUSIONS = {
    "is-refusal": (re.compile(r"(?<!không phải )\blà từ chối\.?\s*$", re.I), re.compile(r"không phải (?:là )?từ chối\.?\s*$", re.I)),
    "fabricated-claim": (re.compile(r"(?:^|[.!?:]\s*)(?:nên\s+)?có khẳng định bịa\.?\s*$", re.I), re.compile(r"không có khẳng định bịa\.?\s*$", re.I)),
}


def fixed_conclusion(reason: str | None, criterion: str | None) -> str | None:
    """PASS hoặc FAIL suy từ câu kết luận cố định của lý do (qua verdict_meaning), None khi không có câu đó."""
    pair = FIXED_CONCLUSIONS.get(criterion or "")
    tail = (reason or "").strip()
    if not pair or not tail:
        return None
    if pair[1].search(tail):
        positive = False
    elif pair[0].search(tail):
        positive = True
    else:
        return None
    for v in ("PASS", "FAIL"):
        if interpret(criterion, v)["value"] is positive:
            return v
    return None


def reason_verdict(reason: str | None, criterion: str | None = None) -> str | None:
    """Kết luận suy từ lý do, hoặc None khi không áp dụng được.

    - định dạng v2 `is-refusal` ("Là từ chối." / "Không phải từ chối.") và `fabricated-claim` ("Có khẳng định bịa." /
      "Không có khẳng định bịa."): câu cuối của lý do, không phân biệt hoa thường, đổi sang PASS hoặc FAIL theo verdict_meaning;
    - định dạng v1 (và lý do v2 lỡ chứa từ khoá): PASS hoặc FAIL cuối cùng đứng như một từ (kể cả **FAIL**);
    - các tiêu chí v2 khác không có câu kết luận cố định và lý do không chứa PASS hay FAIL: None, tức "không áp dụng",
      không phải "0 lần trái kết luận"."""
    fixed = fixed_conclusion(reason, criterion)
    if fixed:
        return fixed
    toks = TOKEN_RE.findall(reason or "")
    return toks[-1] if toks else None


def contradicting(judgments: list[dict]) -> list[dict]:
    """Các lần chấm có kết quả mà lý do kết luận ngược dòng kết luận."""
    out = []
    for j in judgments:
        if j.get("verdict") in ("PASS", "FAIL"):
            rv = reason_verdict(j.get("reason"), j.get("criterion"))
            if rv and rv != j["verdict"]:
                out.append(j)
    return out


def applicability(judgments: list[dict]) -> dict[str, dict]:
    """Theo tiêu chí: số lần chấm, số lần suy được kết luận từ lý do (áp dụng), số lần trái kết luận.
    Tiêu chí có áp dụng = 0 phải báo "không áp dụng", không báo 0 giả."""
    out: dict[str, dict] = {}
    for j in judgments:
        if j.get("verdict") not in ("PASS", "FAIL"):
            continue
        d = out.setdefault(j["criterion"], {"total": 0, "applicable": 0, "contradicting": 0})
        d["total"] += 1
        rv = reason_verdict(j.get("reason"), j["criterion"])
        if rv:
            d["applicable"] += 1
            d["contradicting"] += rv != j["verdict"]
    return out


def flipped(judgments: list[dict]) -> list[dict]:
    """Bản sao với kết luận đổi theo lý do ở các lần trái kết luận; `meaning` tính lại theo verdict_meaning."""
    out = []
    for j in judgments:
        j2 = copy.deepcopy(j)
        if j2.get("verdict") in ("PASS", "FAIL"):
            rv = reason_verdict(j2.get("reason"), j2.get("criterion"))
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
            "by_verdict": dict(Counter(f"{j['verdict']}->{reason_verdict(j['reason'], j['criterion'])}" for j in bad)),
            "applicability": applicability(judgments),
            "applicable": sum(d["applicable"] for d in applicability(judgments).values()),
            "judge_ids": [j["judge_id"] for j in bad], "rows": rows}


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--out", type=Path, help="ghi JSON (mặc định results/tmp/<run_id>/sensitivity.json)")
    args = ap.parse_args(argv)
    res = compare(args.run_id)
    print(f"Lần chạy {args.run_id}: {res['contradicting']}/{res['applicable']} lần chấm áp dụng được có lý do trái kết luận "
          f"(áp dụng được {res['applicable']}/{res['judgments']}; lần còn lại không dò được) "
          f"(theo tiêu chí {res['by_criterion']}; theo chiều {res['by_verdict']})")
    for crit, d in sorted(res["applicability"].items()):
        txt = f"{d['contradicting']}/{d['applicable']} lần lý do trái kết luận" if d["applicable"] else "KHÔNG ÁP DỤNG (lý do không có kết luận so được)"
        print(f"  - {crit}: {txt}; tổng {d['total']} lần chấm")
    print("AC | chính thức x/N | nếu theo kết luận trong lý do x/N | khác")
    for r in res["rows"]:
        a, b = r["official"], r["reason_based"]
        print(f"{r['ac']} | {a[0]}/{a[1]} | {b[0]}/{b[1]} | {'CÓ' if r['differs'] else 'không'}")
    write_json(args.out or TMP / args.run_id / "sensitivity.json", res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
