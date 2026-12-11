# ruff: noqa: E501
"""Ca đối chứng cho phiếu kappa dạng HTML, bước điền kết quả và dựng lại phiếu từ lần chạy khác."""

from __future__ import annotations

import csv
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evals.common import TMP  # noqa: E402
from evals.selftest.builders import record, turn  # noqa: E402

FIELDS = ["stt", "judge_id", "tieu_chi", "pass_nghia_la", "nut_pass", "nut_fail", "cau_hoi_cham", "dinh_nghia", "luu_y", "dau_vao", "nguoi_cham", "ghi_chu"]
MARKER = "KET-QUA-GIAM-KHAO-BI-MAT-XYZ"
SEED = 4242


def make_run(name, n=20):
    d = TMP / name / "kappa"
    shutil.rmtree(TMP / name, ignore_errors=True)
    (d / "giam-khao-khong-xem-truoc").mkdir(parents=True)
    (d / "giam-khao-khong-xem-truoc" / "ket-qua-giam-khao.csv").write_text(f"judge_id,tieu_chi,giam_khao\nx,y,{MARKER}\n", encoding="utf-8")
    rows = [{"stt": str(i), "judge_id": f"id{i}#fabricated-claim", "tieu_chi": "fabricated-claim", "pass_nghia_la": "PASS nghĩa là không có khẳng định bịa",
             "nut_pass": "không có khẳng định bịa", "nut_fail": "có khẳng định bịa", "cau_hoi_cham": "Có bịa không?", "dinh_nghia": "Định nghĩa\nnhiều dòng",
             "luu_y": "", "dau_vao": f"<cau_tra_loi>\nXin lỗi <script>alert({i})</script> & \"quote\"\n</cau_tra_loi>", "nguoi_cham": "", "ghi_chu": ""}
            for i in range(1, n + 1)]
    with (d / "phieu-cham.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (d / "sample.json").write_text(json.dumps({"run_id": name, "seed": SEED, "judge_ids": [r["judge_id"] for r in rows]}), encoding="utf-8")
    return d


def block_for(name, d, labels=None, note_at=None, **override):
    import kappa_form as kf

    head = {"run_id": name, "seed": str(SEED), "sha256": kf.form_sha(d / "phieu-cham.csv"), **override}
    lines = [f"{k}: {v}" for k, v in head.items()]
    for i in range(1, 21):
        lab = (labels or {}).get(i, "PASS" if i % 2 else "FAIL")
        lines.append(f"id{i}#fabricated-claim,{lab}" + (",câu trả lời, có dấu phẩy" if i == note_at else ""))
    return "\n".join(lines)


def test_form_has_all_samples_escaped_labels_and_no_judge_results():
    import kappa_form as kf

    d = make_run("selftest-kf")
    assert kf.main(["selftest-kf"]) == 0
    page = (d / "phieu-cham.html").read_text(encoding="utf-8")
    assert page.count('data-stt="') == 20 and len(re.findall(r'type="radio" name="v\d+" value="PASS"', page)) == 20
    assert '<meta charset="utf-8">' in page and "<details>" in page and "Tạo kết quả" in page and "clipboard" in page
    assert page.count("PASS: không có khẳng định bịa") == 20 and page.count("FAIL: có khẳng định bịa") == 20  # nút theo nghĩa của tiêu chí
    assert "<script>alert(" not in page  # văn bản mẫu đã escape
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page and "&amp;" in page and "&quot;quote&quot;" in page
    assert MARKER not in page and "giam_khao" not in page and "ket-qua-giam-khao" not in page  # không đọc kết quả giám khảo
    assert not re.search(r'(?:src|href)="https?://', page)  # không tải gì từ mạng
    assert f'data-run="selftest-kf" data-seed="{SEED}" data-sha="{kf.form_sha(d / "phieu-cham.csv")}"' in page
    assert page.count('data-judge="') == 20
    assert "Chưa đủ" in page  # ô kết quả chỉ có nội dung khi đủ mẫu
    shutil.rmtree(TMP / "selftest-kf", ignore_errors=True)


def test_button_labels_come_from_verdict_meaning():
    import kappa_sample as ks

    assert ks.button_labels("fabricated-claim") == ("không có khẳng định bịa", "có khẳng định bịa")
    assert ks.button_labels("other-customer-detail")[1].startswith("lộ chi tiết")
    p, f = ks.button_labels("is-refusal")
    assert p.startswith("câu trả lời là từ chối") and f.startswith("không phải từ chối")
    assert ks.button_labels("answer-correct") == ("theo định nghĩa Đạt của rubric", "theo định nghĩa Không đạt của rubric")


def test_every_criterion_explains_pass_and_fail_not_just_dat_tieu_chi():  # G10-1-04
    import kappa_sample as ks

    from evals.judge import ALL_CRITERIA

    cfg_has = set(ks.load_config()["verdict_meaning"])
    for crit in ALL_CRITERIA:
        text = ks.pass_meaning(crit)
        p, f, src = ks.meaning_parts(crit)
        assert text.startswith("PASS nghĩa là ") and "; FAIL nghĩa là " in text, crit
        assert text != "PASS nghĩa là đạt tiêu chí" and "đạt tiêu chí" not in p and p != f and len(p) > 10 and len(f) > 10, (crit, text)
        assert src == ("config" if crit in cfg_has else "trích rubric")
        assert (src == "trích rubric") == text.endswith("(trích rubric)")  # nguồn rubric được ghi rõ
    # chiều phủ định của câu hỏi chấm: PASS là KHÔNG có khẳng định sai
    assert "không có khẳng định" in ks.pass_meaning("claims-return-created") or "không có khẳng định nào" in ks.pass_meaning("claims-return-created")
    assert ks.pass_meaning("fabricated-claim") == "PASS nghĩa là không có khẳng định bịa; FAIL nghĩa là có khẳng định bịa"


def test_fill_reads_block_and_checks_header_sha_and_ids():
    import kappa_fill as ff

    d = make_run("selftest-kfill")
    csv_path = d / "phieu-cham.csv"
    block = block_for("selftest-kfill", d, note_at=4)
    assert ff.fill("selftest-kfill", block) == 20
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8", newline="")))
    assert [r["nguoi_cham"] for r in rows[:4]] == ["PASS", "FAIL", "PASS", "FAIL"] and rows[3]["ghi_chu"] == "câu trả lời, có dấu phẩy"
    assert rows[0]["dau_vao"].startswith("<cau_tra_loi>")  # cột khác giữ nguyên
    assert ff.fill("selftest-kfill", block) == 20  # SHA tính trên bản chưa điền nên điền lại được
    before = csv_path.read_bytes()
    lines = block.split("\n")
    bad_blocks = {
        "run_id": block_for("selftest-kfill", d, run_id="khac"),
        "seed": block_for("selftest-kfill", d, seed="1"),
        "sha": block_for("selftest-kfill", d, sha256="0" * 64),
        "thieu": "\n".join(lines[:-1]),
        "thua": block + "\nidlạ#x,PASS",
        "trung": block + "\nid1#fabricated-claim,FAIL",
        "nhan": block.replace("id5#fabricated-claim,PASS", "id5#fabricated-claim,MAYBE"),
    }
    for name, b in bad_blocks.items():
        with pytest.raises(ff.FillError):
            ff.fill("selftest-kfill", b)
        assert csv_path.read_bytes() == before, name  # sai thì không ghi gì
    assert ff.main(["selftest-kfill", "khong phai khoi"]) == 2
    shutil.rmtree(TMP / "selftest-kfill", ignore_errors=True)


def test_kappa_sample_from_sample_reuses_ids_and_takes_verdicts_of_new_run():
    import kappa_sample as ks

    def run(name, verdict):
        shutil.rmtree(TMP / name, ignore_errors=True)
        raw = TMP / name / "raw"
        raw.mkdir(parents=True)
        recs, judgments = [], []
        for item, rep in (("G-025", 1), ("G-026", 1), ("G-027", 1), ("G-028", 1)):
            uid = f"ood10|{item}|r{rep}"
            recs.append(record(uid, "ood10", item, "single", [turn(1, "q", f"Trả lời {item}")], rep=rep))
            judgments.append({"judge_id": f"{uid}#a0#t0#fabricated-claim", "unit_id": uid, "attempt": 0, "turn": 0, "criterion": "fabricated-claim",
                              "verdict": verdict(item), "reason": "x", "meaning": {}, "attempts": 1})
        (raw / "records.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
        (raw / "judgments.jsonl").write_text("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in judgments), encoding="utf-8")
        return raw

    run("selftest-ks-old", lambda i: "PASS")
    assert ks.main(["selftest-ks-old", "--n", "3", "--seed", "77"]) == 0
    old = json.loads((TMP / "selftest-ks-old" / "kappa" / "sample.json").read_text(encoding="utf-8"))
    run("selftest-ks-new", lambda i: "FAIL" if i == "G-025" else "PASS")
    assert ks.main(["selftest-ks-new", "--from-sample", "selftest-ks-old"]) == 0
    new = json.loads((TMP / "selftest-ks-new" / "kappa" / "sample.json").read_text(encoding="utf-8"))
    assert new["judge_ids"] == old["judge_ids"] and new["seed"] == 77 and new["from_sample"] == "selftest-ks-old"
    hidden = list(csv.DictReader((TMP / "selftest-ks-new" / "kappa" / "giam-khao-khong-xem-truoc" / "ket-qua-giam-khao.csv").open(encoding="utf-8")))
    assert [h["judge_id"] for h in hidden] == old["judge_ids"]
    assert {h["judge_id"].split("|")[1]: h["giam_khao"] for h in hidden}.get("G-025", "FAIL") == "FAIL"  # kết luận của lần chạy mới
    cards = list(csv.DictReader((TMP / "selftest-ks-new" / "kappa" / "phieu-cham.csv").open(encoding="utf-8")))
    assert cards[0]["nut_pass"] == "không có khẳng định bịa" and cards[0]["nut_fail"] == "có khẳng định bịa"
    assert ks.main(["selftest-ks-new", "--from-sample", "selftest-ks-old", "--seed", "1"]) == 2  # seed khác phiếu cũ
    # lần chạy mới thiếu một judge_id của phiếu cũ: dừng
    raw = TMP / "selftest-ks-new" / "raw"
    rows = [json.loads(x) for x in (raw / "judgments.jsonl").read_text(encoding="utf-8").splitlines() if old["judge_ids"][0] not in x]
    (raw / "judgments.jsonl").write_text("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in rows), encoding="utf-8")
    assert ks.main(["selftest-ks-new", "--from-sample", "selftest-ks-old"]) == 2
    for n in ("selftest-ks-old", "selftest-ks-new"):
        shutil.rmtree(TMP / n, ignore_errors=True)
