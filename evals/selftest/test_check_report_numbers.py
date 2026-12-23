"""Ca đối chứng cho scripts/check_report_numbers.py: số sai phải báo lệch, số đúng không báo."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_report_numbers as crn  # noqa: E402


def test_selftest_function_passes():
    assert crn.selftest() == 0


def test_wrong_wilson_in_card_is_reported_and_exit_one():
    card = "### 4.1 A\n| AC | 6/20 = 30,0% (14,5%–59,9%) | 7/20 |\n"
    info, bad = crn.run(card, "", {"4.1": ["s"]}, {"s": "6/20 7/20"}.get)
    assert len(bad) == 1 and "b ghi 59.9%" in bad[0]


def test_xn_missing_from_source_is_reported():
    card = "### 6.1 A\n| BUG | 5/12 lần chạy | 99/100 |\n"
    _, bad = crn.run(card, "", {"6.1": ["s"]}, {"s": "5/12"}.get)
    assert len(bad) == 1 and "99/100" in bad[0]
