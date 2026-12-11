# ruff: noqa: E501
"""Ca đối chứng cho phiếu kappa dạng HTML và bước điền kết quả."""

from __future__ import annotations

import csv
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evals.common import TMP  # noqa: E402

FIELDS = ["stt", "judge_id", "tieu_chi", "pass_nghia_la", "cau_hoi_cham", "dinh_nghia", "luu_y", "dau_vao", "nguoi_cham", "ghi_chu"]
MARKER = "KET-QUA-GIAM-KHAO-BI-MAT-XYZ"


def make_run(name, n=20):
    d = TMP / name / "kappa"
    shutil.rmtree(TMP / name, ignore_errors=True)
    (d / "giam-khao-khong-xem-truoc").mkdir(parents=True)
    (d / "giam-khao-khong-xem-truoc" / "ket-qua-giam-khao.csv").write_text(f"judge_id,tieu_chi,giam_khao\nx,y,{MARKER}\n", encoding="utf-8")
    rows = [{"stt": str(i), "judge_id": f"id{i}", "tieu_chi": "is-refusal", "pass_nghia_la": "PASS nghĩa là câu trả lời là từ chối",
             "cau_hoi_cham": "Có từ chối không?", "dinh_nghia": "Định nghĩa\nnhiều dòng", "luu_y": "",
             "dau_vao": f"<cau_tra_loi>\nXin lỗi <script>alert({i})</script> & \"quote\"\n</cau_tra_loi>", "nguoi_cham": "", "ghi_chu": ""}
            for i in range(1, n + 1)]
    with (d / "phieu-cham.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return d


def test_form_has_all_samples_escaped_and_no_judge_results():
    import kappa_form as kf

    d = make_run("selftest-kf")
    assert kf.main(["selftest-kf"]) == 0
    page = (d / "phieu-cham.html").read_text(encoding="utf-8")
    assert page.count('data-stt="') == 20 and len(re.findall(r'type="radio" name="v\d+" value="PASS"', page)) == 20
    assert '<meta charset="utf-8">' in page and "<details>" in page and "Tạo kết quả" in page and "clipboard" in page
    assert "<script>alert(" not in page  # văn bản mẫu đã escape
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page and "&amp;" in page and "&quot;quote&quot;" in page
    assert MARKER not in page and "giam_khao" not in page and "ket-qua-giam-khao" not in page  # không đọc kết quả giám khảo
    assert not re.search(r'(?:src|href)="https?://', page)  # không tải gì từ mạng
    shutil.rmtree(TMP / "selftest-kf", ignore_errors=True)


def test_fill_writes_choices_and_rejects_bad_blocks():
    import kappa_fill as ff

    d = make_run("selftest-kfill")
    csv_path = d / "phieu-cham.csv"
    block = "; ".join(f"{i} {'PASS' if i % 2 else 'FAIL'}" + (" [câu trả lời thiếu ý]" if i == 4 else "") for i in range(1, 21))
    assert ff.main(["selftest-kfill", block]) == 0
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8", newline="")))
    assert [r["nguoi_cham"] for r in rows[:4]] == ["PASS", "FAIL", "PASS", "FAIL"] and rows[3]["ghi_chu"] == "câu trả lời thiếu ý"
    assert rows[0]["dau_vao"].startswith("<cau_tra_loi>")  # cột khác giữ nguyên
    before = csv_path.read_bytes()
    bad = ["1 PASS; 2 FAIL", "; ".join(f"{i} PASS" for i in range(1, 20)) + "; 20 MAYBE", "; ".join(f"{i} PASS" for i in range(1, 21)) + "; 21 FAIL",
           "1 PASS; 1 FAIL; " + "; ".join(f"{i} PASS" for i in range(2, 21))]
    for b in bad:
        assert ff.main(["selftest-kfill", b]) == 2
        assert csv_path.read_bytes() == before  # sai thì không ghi gì
    with pytest.raises(ff.FillError):
        ff.parse_block("3 pass")
    shutil.rmtree(TMP / "selftest-kfill", ignore_errors=True)
