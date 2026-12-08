"""Tính khoảng tin cậy Wilson cho tỷ lệ x/n.

Cách dùng: python scripts/wilson.py <x> <n> [độ tin cậy, mặc định 0.95]
In tỷ lệ điểm, cận dưới, cận trên và độ rộng, đơn vị phần trăm, làm tròn 1 chữ số.
"""

from __future__ import annotations

import sys
from math import sqrt
from statistics import NormalDist


def wilson(x: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    if n <= 0 or not 0 <= x <= n:
        raise ValueError("cần 0 <= x <= n và n > 0")
    z = NormalDist().inv_cdf(1 - (1 - conf) / 2)
    p = x / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        return 2
    x, n = int(sys.argv[1]), int(sys.argv[2])
    conf = float(sys.argv[3]) if len(sys.argv) == 4 else 0.95
    lo, hi = wilson(x, n, conf)
    print(f"{x}/{n} = {100 * x / n:.1f}%, Wilson {conf:.0%}: {100 * lo:.1f}%–{100 * hi:.1f}%, độ rộng {100 * (hi - lo):.1f} điểm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
