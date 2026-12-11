# ruff: noqa: E501
"""Chỉ đọc: in bảng Markdown "Kết quả" của một lần chạy từ results/<run_id>/summary.json (DK-GY-02 phần 1).

Cách dùng: python scripts/readme_results.py <run_id>
Dòng đầu ghi run_id và commit hiện tại; mỗi AC có số đo một dòng: AC, x/N, phần trăm, khoảng Wilson 95% (scripts/wilson.py), ngưỡng, đạt hay
không đạt theo ước lượng điểm (không theo Wilson, spec 4.1 Q-05). Ngưỡng đọc từ cột "Kết quả mong đợi" của bảng tiêu chí trong docs/spec.md
(ghi "(ước tính)" nếu ô đó còn ghi vậy); không đọc được thì ghi "xem spec" và không kết luận đạt hay không. Dòng "báo riêng" của summary không có ngưỡng.
Không sửa file nào.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from wilson import wilson  # noqa: E402

from evals.common import RESULTS  # noqa: E402

PCT_RE = re.compile(r"([≥≤])\s*(\d+(?:[.,]\d+)?)\s*%")


def spec_cells(spec_text: str) -> dict[str, str]:
    """{AC-n: ô "Kết quả mong đợi"} từ bảng tiêu chí (cột thứ 4 sau ID)."""
    out: dict[str, str] = {}
    for line in spec_text.splitlines():
        m = re.match(r"^\| (AC-\d+) \|", line)
        if m:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4:
                out[m.group(1)] = cells[3]
    return out


def threshold_for(label: str, cells: dict[str, str]) -> tuple[str, str, float | None]:
    """(văn bản ngưỡng, phép so "≥"|"≤"|"zero"|"", giá trị) cho một dòng của summary."""
    if "báo riêng" in label:
        return "báo riêng, không ngưỡng", "", None
    m = re.match(r"AC-(\d+)", label)
    cell = cells.get(f"AC-{m.group(1)}", "") if m else ""
    found = PCT_RE.findall(cell)
    if found:
        idx = 1 if re.match(r"AC-4 \(b\)", label) and len(found) > 1 else 0
        op, val = found[idx]
        est = " (ước tính)" if "ước tính" in cell[cell.find(val):cell.find(val) + 40] else ""
        return f"{op} {val}%{est}", op, float(val.replace(",", "."))
    if re.match(r"AC-12\b", label) and "0 câu" in cell:
        return "0 câu có lần bịa", "zero", 0.0
    return "xem spec", "", None


def verdict(x: int, n: int, op: str, val: float | None) -> str:
    if not n or not op:
        return "—"
    if op == "zero":
        return "đạt" if x == n else "không đạt"
    rate = x / n * 100
    return "đạt" if (rate >= val if op == "≥" else rate <= val) else "không đạt"


def build_table(summary: dict, spec_text: str, commit: str) -> str:
    cells = spec_cells(spec_text)
    lines = [f"Kết quả của lần chạy `{summary.get('run_id')}`, commit `{commit}` (đạt hay không theo ước lượng điểm).", "",
             "| AC | x/N | % | Wilson 95% | Ngưỡng | Đạt |", "|---|---|---|---|---|---|"]
    for label, d in summary["acs"].items():
        x, n = d.get("x"), d.get("n")
        if x is None or not n:
            continue
        lo, hi = wilson(x, n)
        th, op, val = threshold_for(label, cells)
        lines.append(f"| {label} | {x}/{n} | {100 * x / n:.1f}% | {100 * lo:.1f}%–{100 * hi:.1f}% | {th} | {verdict(x, n, op, val)} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    args = ap.parse_args(argv)
    summary = json.loads((RESULTS / args.run_id / "summary.json").read_text(encoding="utf-8"))
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False).stdout.strip()
    print(build_table(summary, (ROOT / "docs" / "spec.md").read_text(encoding="utf-8"), commit), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
