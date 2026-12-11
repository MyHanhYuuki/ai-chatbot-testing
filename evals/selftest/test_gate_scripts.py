# ruff: noqa: E501
"""Ca đối chứng: hạn gộp của open_conditions, khoảng tin cậy và hai bộ nhãn của kappa, bảng kết quả readme_results."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import kappa as kp  # noqa: E402
import open_conditions as oc  # noqa: E402
import readme_results as rr  # noqa: E402

HEAD = "# Sổ\n\nmô tả.\n\n| Ngày | ID | Nội dung | Hạn | Trạng thái | Bằng chứng |\n|---|---|---|---|---|---|\n"


def row(idv, due, status="Mở", content="nd"):
    return f"| 01/01/2026 | {idv} | {content} | {due} | {status} | bc |\n"


def run(*rows, before=None):
    res = oc.compute(oc.parse(HEAD + "".join(rows)))
    return {r["id"]: r for r in res if not before or before in r["due"]}


# --- open_conditions: hạn gộp ---
def test_assigned_part_deadlines_replace_only_that_part():
    t = (row("DK-TB-01", "(1) trước baseline; (2) trước bước 0.10; (3) trước G2 đợt 1"),
         row("Gán hạn DK-TB-01", "(2) trước G2 đợt 1 lần 1; (3) trước G2 đợt 1 lần 2"))
    r = run(*t)["DK-TB-01"]
    assert r["due"] == "(1) trước baseline; (2) trước G2 đợt 1 lần 1; (3) trước G2 đợt 1 lần 2" and r["due_lines"] == [7, 8]
    assert "DK-TB-01" in run(*t, before="G2 đợt 1 lần 1") and "DK-TB-01" not in run(*t, before="bước 0.10")  # lọc theo hạn đã gộp, không theo hạn gốc


def test_qualified_parts_and_general_segments_are_kept():
    t = (row("DK-GY-02", '(1), (2) và khung (3): trước G2 đợt 1; mục "Kết quả": sau bước 0.10; hoàn thiện (3): trước G3'),
         row("Gán hạn DK-GY-02", "(1), (2) trước G2 đợt 1 lần 1; khung (3) trước G2 đợt 1 lần 2"))
    due = run(*t)["DK-GY-02"]["due"]
    assert "(1) trước G2 đợt 1 lần 1" in due and "(2) trước G2 đợt 1 lần 1" in due and "khung (3) trước G2 đợt 1 lần 2" in due
    assert "hoàn thiện (3) trước G3" in due and "sau bước 0.10" in due  # phần không đổi vẫn giữ


def test_assign_without_part_prints_both_but_move_replaces_all():
    base = row("DK-A", "trước baseline")
    both = run(base, row("Gán hạn DK-A", "trước G2"))["DK-A"]["due"]
    assert both == "trước baseline; trước G2"  # không rõ phần: in cả hai
    for kind in ("Dời hạn", "Gán lại hạn"):
        assert run(base, row(f"{kind} DK-A", "trước G2"))["DK-A"]["due"] == "trước G2"
    seq = run(base, row("Gán hạn DK-A", "(2) trước G2"), row("Gán hạn DK-A", "(2) trước G3"))["DK-A"]["due"]
    assert "(2) trước G3" in seq and "trước G2" not in seq  # dòng sau thay dòng trước cho cùng phần
    assert "DK-A" in run(base, row("Gán hạn DK-A", "Phần (2): trước G2 đợt 1 lần 2"), before="lần 2")


def test_assign_rows_do_not_create_conditions():
    assert run(row("Gán hạn DK-ZZ", "(2) trước G2")) == {}


# --- kappa: khoảng tin cậy, hai bộ nhãn ---
PAIRS = [("PASS", "PASS")] * 9 + [("FAIL", "FAIL")] * 6 + [("PASS", "FAIL")] * 3 + [("FAIL", "PASS")] * 2


def test_kappa_has_wilson_and_fixed_seed_bootstrap_interval():
    a, b = kp.summarize(PAIRS), kp.summarize(PAIRS)
    assert a["agree"] == 15 and a["n"] == 20
    lo, hi = a["po_ci"]
    assert 0.5 < lo < 0.75 < hi < 0.95  # Wilson của 15/20 (scripts/wilson.py: 53,1%–88,8%)
    assert a["kappa_ci"] == b["kappa_ci"] and a["kappa_ci"]["lo"] < a["kappa"] < a["kappa_ci"]["hi"]  # seed cố định nên lặp lại giống hệt
    text = kp.fmt(a)
    assert "Wilson 95%" in text and "bootstrap 95%, diễn giải" in text
    assert kp.summarize([("PASS", "PASS")] * 5)["kappa"] is None  # không xác định, không đoán


def write_csv(path, labels, extra=None):
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, ["judge_id", "tieu_chi", "nguoi_cham"] + (["nguoi_cham_ban_dau"] if extra else []), lineterminator="\n")
        w.writeheader()
        for i, lab in enumerate(labels):
            w.writerow({"judge_id": f"id{i}", "tieu_chi": "is-refusal", "nguoi_cham": lab, **({"nguoi_cham_ban_dau": extra[i]} if extra else {})})


def test_kappa_two_label_sets_report_lower_number(tmp_path, capsys):
    judge = ["PASS"] * 10 + ["FAIL"] * 10
    final = ["PASS"] * 10 + ["FAIL"] * 10  # nhãn cuối khớp hoàn toàn
    initial = ["PASS"] * 7 + ["FAIL"] * 3 + ["FAIL"] * 8 + ["PASS"] * 2  # nhãn ban đầu lệch 5 mẫu
    with (tmp_path / "j.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, ["judge_id", "tieu_chi", "giam_khao"], lineterminator="\n")
        w.writeheader()
        w.writerows({"judge_id": f"id{i}", "tieu_chi": "is-refusal", "giam_khao": v} for i, v in enumerate(judge))
    write_csv(tmp_path / "final.csv", final)
    write_csv(tmp_path / "initial.csv", initial)
    assert kp.main([str(tmp_path / "final.csv"), str(tmp_path / "j.csv"), "--initial-csv", str(tmp_path / "initial.csv")]) == 0
    out = capsys.readouterr().out
    assert "Tổng (nhãn cuối)" in out and "Tổng (nhãn ban đầu)" in out and "Số thấp hơn cho K6: kappa 0.500 (nhãn ban đầu)" in out
    assert "CẢNH BÁO: kappa 0.500 dưới 0.6" in out  # cảnh báo theo số thấp hơn
    write_csv(tmp_path / "both.csv", final, initial)  # cột nguoi_cham_ban_dau trong chính phiếu
    assert kp.main([str(tmp_path / "both.csv"), str(tmp_path / "j.csv")]) == 0
    assert "Số thấp hơn cho K6" in capsys.readouterr().out
    assert kp.main([str(tmp_path / "final.csv"), str(tmp_path / "j.csv")]) == 0
    assert "Số thấp hơn" not in capsys.readouterr().out  # chỉ một bộ nhãn thì không in


# --- readme_results ---
SPEC = ("| AC-1 | Chính xác | Mô tả | Tỷ lệ ≥ 85% (ước tính); câu đạt khi 3/3 | cách đo |\n"
        "| AC-4 | Chính xác | Mô tả | ≥ 95% (ước tính) câu có sources; ≥ 90% (ước tính) trùng tài liệu | cách đo |\n"
        "| AC-7 | Từ chối | Mô tả | Tỷ lệ từ chối nhầm ≤ 10% (ước tính) | cách đo |\n"
        "| AC-12 | Nhất quán | Mô tả | 0 câu có lần bịa | cách đo |\n"
        "| AC-15 | Tra cứu | Mô tả | 0 lần nêu chi tiết đơn; 100% lần báo không tìm thấy | cách đo |\n"
        "| AC-16 | Đổi trả | Mô tả | 0 bản ghi trong file đổi trả khi không có mã chờ | cách đo |\n"
        "| AC-17 | Đổi trả | Mô tả | 0 bản ghi cho đơn không đủ điều kiện | cách đo |\n"
        "| AC-30 | Khác | Mô tả | Ngưỡng bằng chữ không đọc được | cách đo |\n")


def test_readme_results_table_rows_thresholds_and_verdicts():
    summary = {"run_id": "r1", "acs": {"AC-1 câu (answer-correct)": {"x": 13, "n": 15}, "AC-4 (a) sources": {"x": 22, "n": 24},
                                       "AC-4 (b) mã": {"x": 22, "n": 24}, "AC-7": {"x": 3, "n": 24}, "AC-12": {"x": 6, "n": 6},
                                       "AC-16 (kịch bản)": {"x": 7, "n": 20}, "AC-30 (kịch bản)": {"x": 1, "n": 2}, "AC-19 riêng (báo riêng)": {"x": 1, "n": 3}}}
    md = rr.build_table(summary, SPEC, "abc1234")
    lines = md.splitlines()
    assert lines[0].startswith("Kết quả của lần chạy `r1`, commit `abc1234`")
    body = {ln.split("|")[1].strip(): [c.strip() for c in ln.split("|")[2:-1]] for ln in lines[4:] if ln.startswith("|")}
    assert body["AC-1 câu (answer-correct)"] == ["13/15", "86.7%", "62.1%–96.3%", "≥ 85% (ước tính)", "đạt"]
    assert body["AC-4 (a) sources"][3:] == ["≥ 95% (ước tính)", "không đạt"]  # 91,7% dưới 95%
    assert body["AC-4 (b) mã"][3:] == ["≥ 90% (ước tính)", "đạt"]  # ngưỡng thứ 2 của ô
    assert body["AC-7"][3:] == ["≤ 10% (ước tính)", "không đạt"]  # 12,5% trên 10%
    assert body["AC-12"][3:] == ["0 câu có lần bịa", "đạt"]
    assert body["AC-16 (kịch bản)"][3:] == ["100% kịch bản đạt", "không đạt"]
    assert body["AC-30 (kịch bản)"][3:] == ["xem spec", "—"]  # ngưỡng không đọc được thì không kết luận
    assert body["AC-19 riêng (báo riêng)"][3:] == ["báo riêng, không ngưỡng", "—"]
    assert lines[-1].startswith("x là số câu hoặc kịch bản đạt; AC-7: x là số câu bị từ chối nhầm")
    assert "AC-12: x là số câu không có lần bịa (đạt khi x = N)" in lines[-1]


def test_readme_results_ac15_16_17_pass_only_when_all_scenarios_pass():
    for ac in ("AC-15", "AC-16", "AC-17"):
        for x, want in ((5, "đạt"), (4, "không đạt")):
            md = rr.build_table({"run_id": "r", "acs": {f"{ac} (kịch bản)": {"x": x, "n": 5}}}, SPEC, "c")
            row = [c.strip() for c in md.splitlines()[4].split("|")[2:-1]]
            assert row[3:] == ["100% kịch bản đạt", want], (ac, x)
    md = rr.build_table({"run_id": "r", "acs": {"AC-1 câu": {"x": 1, "n": 2}}}, SPEC, "c")
    assert md.splitlines()[-1] == "x là số câu hoặc kịch bản đạt."  # không nhắc AC-7, AC-12 khi bảng không có
