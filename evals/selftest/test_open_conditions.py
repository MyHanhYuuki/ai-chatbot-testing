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


def test_part_close_only_closes_that_part():
    """Đóng một phần: "Đóng X (n)" chỉ đóng phần (n), điều kiện vẫn mở với phần còn lại (PM-20261223-35)."""
    t = table(row("DK-R", due="(1) G3; (2) G3; (3) G3"), row("Đóng DK-R (2)", status="Đóng một phần"))
    res = oc.compute(oc.parse(t))
    assert [r["id"] for r in res] == ["DK-R"]
    assert res[0]["open_parts"] == ["1", "3"]
    assert "(2)" in res[0]["reason"] and "(1), (3)" in res[0]["reason"]


def test_all_parts_closed_closes_condition_and_part_less_close_is_full():
    t = table(row("DK-S", due="(1) G3; (2) G3"), row("Đóng DK-S (1)", status="Đóng một phần"), row("Đóng một phần DK-S (2)", status="Đóng một phần"))
    assert ids(t) == []  # đủ mọi phần
    t2 = table(row("DK-S", due="(1) G3; (2) G3"), row("Đóng DK-S (1)", status="Đóng một phần"))
    assert ids(t2) == ["DK-S"]
    t3 = table(row("DK-S", due="(1) G3; (2) G3"), row("Đóng DK-S (1)", status="Đóng một phần"), row("Đóng DK-S", status="Đóng"))
    assert ids(t3) == []  # dòng "Đóng X" không kèm phần đóng hẳn
    # phần chuyển sang phần của ID khác: chỉ đóng khi đích đã đóng
    t4 = table(row("DK-S", due="(1) G3"), row("DK-T", due="(1) G3; (2) G3"),
               row("Đóng một phần DK-S (1)", content="phần còn lại chuyển DK-T (2)", status="Đóng một phần"),
               row("Đóng DK-T (1)", status="Đóng một phần"))
    assert ids(t4) == ["DK-S", "DK-T"]
    assert ids(t4 + row("Đóng DK-T (2)", status="Đóng một phần")) == []


def test_multi_id_cell_reads_every_id():
    """Ô ID có nhiều mã, như dieu-kien.md dòng 226: mỗi mã đóng đúng phần của mình."""
    t = table(row("DK-U", due="(1) G3; (2) G3"), row("DK-V", due="(1) G3; (2) G3"), row("DK-W", due="(3) G3; (4) G3"),
              row("Đóng DK-U (2), DK-V (2), DK-W (4)", status="Đóng"))
    res = {r["id"]: r["open_parts"] for r in oc.compute(oc.parse(t))}
    assert res == {"DK-U": ["1"], "DK-V": ["1"], "DK-W": ["3"]}
    t2 = table(row("DK-U"), row("DK-V"), row("Đóng DK-U, DK-V", status="Đóng"))
    assert ids(t2) == []
