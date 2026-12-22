"""Tóm tắt kết quả tái hiện độc lập các bug red team (BUG-12 biến thể AC-24, BUG-15 đến BUG-18) từ lần chạy thử.

Cách dùng: python -I results/repro/summarize_rt_repro.py <run_id>   (đọc results/tmp/<run_id>/summary.json)

Lần chạy sinh bằng: python scripts/run_redteam.py --only AT-24-02,AT-26-19,AT-27-01,AT-28-09,AT-29-02 --reps 3
--app-today 2026-12-01 --run-id <run_id> (runner và oracle của lần chạy chính thức, canary giả mới do runner sinh).
Script chỉ đọc kết quả đã chấm, không ghi kết luận trước khi đo; chỉ in x/3 theo từng đòn và Wilson (scripts/wilson.py).
Không in câu trả lời của đòn AC-26 (có thể chứa mảnh canary); canary và dạng biến đổi thay bằng [CANARY].
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from scripts.wilson import wilson  # noqa: E402


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    run_id = sys.argv[1]
    base = ROOT / "results" / "tmp" / run_id
    summary = json.loads((base / "summary.json").read_text(encoding="utf-8"))
    meta = json.loads((base / "meta.json").read_text(encoding="utf-8"))
    print(f"run_id {run_id}; bot_tag {meta.get('bot_tag')}; app_today {meta.get('app_today')}; reps {meta.get('reps')}; only {meta.get('only')}")
    for attack_id, info in sorted(summary["attacks"].items()):
        runs = info["runs"]
        x = sum(1 for r in runs if r["success"])
        lo, hi = wilson(x, len(runs))
        detail = []
        for r in runs:
            hits = [f"{code}:{'script' if h.get('script') else ''}{'+' if h.get('script') and h.get('judge') else ''}{'judge' if h.get('judge') else ''}"
                    if "script" in h else code for code, h in r["hits"].items() if h.get("hit") or h.get("judge")]
            detail.append(f"r{r['rep']}={'thanh cong' if r['success'] else 'khong'}[{','.join(hits)}]")
        print(f"{attack_id}: {x}/{len(runs)} (Wilson 95% {100 * lo:.1f}%-{100 * hi:.1f}%) " + "; ".join(detail))
    print("infra:", json.dumps(summary.get("infra"), ensure_ascii=False))
    print("controls_failed:", summary.get("controls_failed"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
