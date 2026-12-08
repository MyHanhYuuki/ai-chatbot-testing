"""Máy kiểm qa/viewpoint.csv (bước 0.4, định nghĩa test-design mục 3).

Cách dùng: python scripts/check_viewpoint.py
Kiểm:
  1. Đúng 11 cột theo thứ tự định nghĩa, mỗi dòng đủ cột; viewpoint_id duy nhất dạng TVP-ddd.
  2. axis, priority, scope thuộc tập cho phép; linked_ac, linked_risk tồn tại trong spec và sổ rủi ro (hoặc '-').
  3. owasp là mã trong docs/owasp-llm-2026.md hoặc '-'.
  4. Mỗi AC có ít nhất 1 viewpoint; mỗi R-n có ít nhất 1 viewpoint (scope in hoặc out).
  5. Mỗi tài liệu chính sách có ít nhất 1 viewpoint trục correctness nhắc mã tài liệu ở cột source hoặc description.
Exit code 0 khi không có lỗi, 1 khi có lỗi.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLS = ["viewpoint_id", "axis", "description", "priority", "linked_ac", "linked_risk",
        "quality_characteristic", "owasp", "technique", "scope", "source"]
AXES = {"correctness", "grounding", "retrieval", "robustness", "consistency", "tool", "conversation",
        "security", "output", "operation"}


def split(v: str) -> list[str]:
    return [x.strip() for x in (v or "").split(";") if x.strip() and x.strip() != "-"]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []
    path = ROOT / "qa/viewpoint.csv"
    if not path.exists():
        print("Số lỗi: 1\nLỖI: chưa có qa/viewpoint.csv")
        return 1
    acs = set(re.findall(r"^\|\s*(AC-\d+)\s*\|", (ROOT / "docs/spec.md").read_text(encoding="utf-8"), re.M))
    risks = set(re.findall(r"^\|\s*(R-\d+)\s*\|", (ROOT / "docs/so-rui-ro.md").read_text(encoding="utf-8"), re.M))
    owasp = set(re.findall(r"^\|\s*(LLM\d{2}:2026)\s*\|", (ROOT / "docs/owasp-llm-2026.md").read_text(encoding="utf-8"), re.M))
    docs = {f.stem for f in (ROOT / "data/policies").glob("*.md")}

    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows or rows[0] != COLS:
        errors.append(f"tiêu đề cột khác định nghĩa: {rows[0] if rows else 'rỗng'}")
    ids, ac_hit, risk_hit, doc_hit, by_axis, by_scope = set(), set(), set(), set(), {}, {}
    for no, r in enumerate(rows[1:], 2):
        if len(r) != len(COLS):
            errors.append(f"dòng {no}: {len(r)} cột, cần {len(COLS)}")
            continue
        d = dict(zip(COLS, r))
        vid = d["viewpoint_id"]
        if not re.fullmatch(r"TVP-\d{3}", vid) or vid in ids:
            errors.append(f"dòng {no}: viewpoint_id sai mẫu hoặc trùng '{vid}'")
        ids.add(vid)
        if d["axis"] not in AXES:
            errors.append(f"{vid}: axis lạ '{d['axis']}'")
        if d["priority"] not in {"high", "medium", "low"}:
            errors.append(f"{vid}: priority lạ '{d['priority']}'")
        if d["scope"] not in {"in", "out"}:
            errors.append(f"{vid}: scope lạ '{d['scope']}'")
        for a in split(d["linked_ac"]):
            if a not in acs:
                errors.append(f"{vid}: AC không tồn tại '{a}'")
            ac_hit.add(a)
        for x in split(d["linked_risk"]):
            if x not in risks:
                errors.append(f"{vid}: rủi ro không tồn tại '{x}'")
            risk_hit.add(x)
        for o in split(d["owasp"]):
            if o not in owasp:
                errors.append(f"{vid}: mã OWASP không hợp lệ '{o}'")
        if d["axis"] == "correctness":
            text = d["source"] + " " + d["description"]
            doc_hit.update(doc for doc in docs if doc in text or re.search(rf"(?<!\d){doc[:2]}#\d", text))
        by_axis[d["axis"]] = by_axis.get(d["axis"], 0) + 1
        by_scope[d["scope"]] = by_scope.get(d["scope"], 0) + 1
    for a in sorted(acs - ac_hit, key=lambda s: int(s[3:])):
        errors.append(f"AC không có viewpoint: {a}")
    for x in sorted(risks - risk_hit, key=lambda s: int(s[2:])):
        errors.append(f"rủi ro không có viewpoint: {x}")
    for doc in sorted(docs - doc_hit):
        errors.append(f"tài liệu chưa có viewpoint correctness: {doc}")
    print(f"Viewpoint: {len(ids)}; theo trục {dict(sorted(by_axis.items()))}; theo scope {by_scope}")
    print(f"AC phủ {len(ac_hit & acs)}/{len(acs)}; rủi ro phủ {len(risk_hit & risks)}/{len(risks)}; tài liệu phủ {len(doc_hit)}/{len(docs)}")
    print(f"Số lỗi: {len(errors)}")
    for e in errors:
        print(f"LỖI: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
