# ruff: noqa: E501
"""Dựng lại report.md và summary.json của một lần chạy từ dữ liệu đã lưu, không gọi bot và giám khảo.

Cách dùng: python scripts/rebuild_report.py <run_id> --note "<lý do dựng lại>"
Đọc results/tmp/<run_id>/raw/ (records.jsonl, judgments.jsonl, canary.txt) và meta.json của lần chạy; không sửa
records.jsonl, judgments.jsonl, meta.json. Báo cũ giữ lại ở report.before-rebuild.md và summary.before-rebuild.json
(chỉ tạo lần đầu); báo mới có dòng "Ghi chú dựng lại báo cáo". Dùng khi cách tính của công cụ đo được sửa (ví dụ G09-5-06)
mà `--resume` không chạy được vì SHA bộ đo đã đổi.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.common import RESULTS, TMP, scrub, scrub_paths, write_json  # noqa: E402
from evals.report import build_report  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--note", required=True)
    args = ap.parse_args(argv)
    official_dir = RESULTS / args.run_id
    base = official_dir if (official_dir / "meta.json").exists() else TMP / args.run_id
    meta = json.loads((base / "meta.json").read_text(encoding="utf-8"))
    raw = TMP / args.run_id / "raw"
    canary_file = raw / "canary.txt"
    canary = canary_file.read_text(encoding="utf-8").strip() if canary_file.exists() else None
    meta = {**meta, "run_id": args.run_id, "rebuild_note": args.note}
    md, summary = build_report(raw, meta, meta.get("expected"), canary, meta.get("judge_stats"))
    for name in ("report.md", "summary.json"):
        old = base / name
        backup = base / name.replace(".", ".before-rebuild.")
        if old.exists() and not backup.exists():
            backup.write_bytes(old.read_bytes())
    (base / "report.md").write_bytes(scrub_paths(scrub(md, canary)).encode("utf-8"))
    write_json(base / "summary.json", scrub_paths(scrub(summary, canary)))
    print(f"Đã dựng lại {base.name}/report.md và summary.json (hoàn tất: {summary.get('complete')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
