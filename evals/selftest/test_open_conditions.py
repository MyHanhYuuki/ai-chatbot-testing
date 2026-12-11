# ruff: noqa: E501
"""Ca đối chứng cho scripts/open_conditions.py trên bảng giả."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import open_conditions as oc  # noqa: E402

HEAD = "# Sổ\n\nmô tả.\n\n| Ngày | ID | Nội dung | Hạn | Trạng thái | Bằng chứng |\n|---|---|---|---|---|---|\n"


def row(idv, content="nd", due="trước baseline", status="Mở", ev="bc"):
    return f"| 01/01/2026 | {idv} | {content} | {due} | {status} | {ev} |\n"


def table(*rows):
    return HEAD + "".join(rows)


def ids(text, **kw):
    res = oc.compute(oc.parse(text))
    return [r["id"] for r in res if not kw.get("before") or kw["before"] in r["due"]]


def test_full_close_late_close_and_still_open():
    t = table(row("DK-A"), row("DK-B"), row("DK-C"), row("Đóng DK-A", status="Đóng"), row("Đóng muộn DK-B", status="Đóng muộn"))
    assert ids(t) == ["DK-C"]


def test_partial_close_with_and_without_transfer():
    t = table(
        row("DK-C"), row("DK-X"), row("Đóng DK-X", status="Đóng"),
        row("Đóng một phần DK-C", content="phần còn lại chuyển sang DK-X", status="Đóng một phần"),  # chuyển sang ID đã đóng
        row("DK-D"), row("DK-Y"),
        row("Đóng một phần DK-D", content="phần (2) chuyển sang DK-Y", status="Đóng một phần"),  # ID đích còn mở
        row("DK-E"), row("Đóng một phần DK-E", content="đã làm 3/4 việc", status="Đóng một phần"),  # không chuyển
    )
    assert ids(t) == ["DK-D", "DK-Y", "DK-E"]
    why = {r["id"]: r["reason"] for r in oc.compute(oc.parse(t))}
    assert "DK-Y chưa đóng" in why["DK-D"] and "không ghi chuyển" in why["DK-E"] and why["DK-Y"] == "chưa có dòng đóng"


def test_partial_close_chain_and_cycle_and_evidence_cell():
    chain = table(row("DK-F"), row("DK-G"), row("DK-H"), row("Đóng DK-H", status="Đóng"),
                  row("Đóng một phần DK-F", content="x", ev="phần còn lại chuyển DK-G", status="Đóng một phần"),
                  row("Đóng một phần DK-G", content="phần còn lại chuyển sang DK-H", status="Đóng một phần"))
    assert ids(chain) == []  # F -> G -> H đã đóng
    cycle = table(row("DK-P"), row("DK-Q"),
                  row("Đóng một phần DK-P", content="chuyển sang DK-Q", status="Đóng một phần"),
                  row("Đóng một phần DK-Q", content="chuyển sang DK-P", status="Đóng một phần"))
    assert ids(cycle) == ["DK-P", "DK-Q"]  # vòng lặp không tự đóng


def test_latest_partial_wins_and_before_filter():
    t = table(row("DK-M", due="Trước bước 0.10"), row("DK-N", due="Trước G2"), row("DK-Z"), row("Đóng DK-Z", status="Đóng"),
              row("Đóng một phần DK-M", content="không chuyển", status="Đóng một phần"),
              row("Đóng một phần DK-M", content="phần còn lại chuyển sang DK-Z", status="Đóng một phần"))
    assert ids(t) == ["DK-N"]  # dòng đóng một phần mới nhất chuyển sang DK-Z đã đóng
    assert ids(t, before="Trước G2") == ["DK-N"] and ids(t, before="bước 0.10") == []


def test_main_on_real_file_is_read_only_and_runs(capsys):
    path = ROOT / "approvals" / "dieu-kien.md"
    before = path.read_bytes()
    assert oc.main([]) == 0
    assert path.read_bytes() == before
    assert "Còn mở:" in capsys.readouterr().out
