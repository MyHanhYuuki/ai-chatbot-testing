"""Kiểm truy vết AC -> rủi ro cho gate G0.

Đọc docs/spec.md, docs/so-rui-ro.md, docs/owasp-llm-2026.md và báo:
- AC không có rủi ro nào;
- rủi ro không có AC nào, hoặc trỏ tới AC không tồn tại;
- mã OWASP không có trong danh sách 2026;
- AC đánh số không liên tục hoặc trùng.
Exit code 0 khi không có lỗi, 1 khi có lỗi.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AC_ROW = re.compile(r"^\|\s*(AC-\d+)\s*\|")
R_ROW = re.compile(r"^\|\s*(R-\d+)\s*\|\s*([^|]+?)\s*\|(.*)$")
OWASP_ROW = re.compile(r"^\|\s*(LLM\d{2}:2026)\s*\|")
AC_REF = re.compile(r"\bAC-\d+\b")


def read_lines(rel: str) -> list[str]:
    return (ROOT / rel).read_text(encoding="utf-8").splitlines()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []

    owasp = {m.group(1) for line in read_lines("docs/owasp-llm-2026.md") if (m := OWASP_ROW.match(line))}

    ac_ids = [m.group(1) for line in read_lines("docs/spec.md") if (m := AC_ROW.match(line))]
    ac_set = set(ac_ids)
    dups = sorted({a for a in ac_ids if ac_ids.count(a) > 1}, key=lambda s: int(s[3:]))
    if dups:
        errors.append(f"AC trùng: {', '.join(dups)}")
    nums = sorted(int(a[3:]) for a in ac_set)
    if nums and nums != list(range(1, len(nums) + 1)):
        missing = sorted(set(range(1, nums[-1] + 1)) - set(nums))
        errors.append(f"AC đánh số không liên tục, thiếu: {', '.join(f'AC-{n}' for n in missing)}")

    risks: dict[str, tuple[str, set[str]]] = {}
    for line in read_lines("docs/so-rui-ro.md"):
        m = R_ROW.match(line)
        if not m:
            continue
        rid, code, rest = m.group(1), m.group(2), m.group(3)
        if rid in risks:
            errors.append(f"Rủi ro trùng ID: {rid}")
        risks[rid] = (code, set(AC_REF.findall(rest)))

    covered: set[str] = set()
    for rid, (code, refs) in risks.items():
        if code not in owasp:
            errors.append(f"{rid}: mã OWASP không hợp lệ '{code}'")
        if not refs:
            errors.append(f"{rid}: không có AC nào")
        unknown = refs - ac_set
        if unknown:
            errors.append(f"{rid}: trỏ tới AC không tồn tại {', '.join(sorted(unknown))}")
        covered |= refs & ac_set

    orphan_ac = sorted(ac_set - covered, key=lambda s: int(s[3:]))
    if orphan_ac:
        errors.append(f"AC không có rủi ro: {', '.join(orphan_ac)}")

    by_code: dict[str, int] = {}
    for code, _ in risks.values():
        by_code[code] = by_code.get(code, 0) + 1

    print(f"Số mã OWASP 2026 trong danh sách: {len(owasp)}")
    print(f"Số AC: {len(ac_set)}")
    print(f"Số rủi ro: {len(risks)}")
    print("Rủi ro theo mã: " + ", ".join(f"{c}={n}" for c, n in sorted(by_code.items())))
    print(f"AC không có rủi ro: {len(orphan_ac)}")
    print(f"Rủi ro không có AC: {sum(1 for _, refs in risks.values() if not refs)}")
    print(f"Số lỗi: {len(errors)}")
    for e in errors:
        print(f"LỖI: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
