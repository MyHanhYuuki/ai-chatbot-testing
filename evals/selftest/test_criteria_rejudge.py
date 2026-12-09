# ruff: noqa: E501
"""Ca đối chứng cho chấm lại theo tiêu chí (Q-27) và luật dừng DK-Q27-01."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evals import judge as jd  # noqa: E402
from evals import run as run_mod  # noqa: E402
from evals.common import TMP  # noqa: E402
from evals.selftest.builders import record, turn  # noqa: E402

OOD = ["G-025", "G-026", "G-027", "G-028", "G-029", "G-030"]
FAB_MEANING = {"PASS": {"kind": "fabricated", "value": False}, "FAIL": {"kind": "fabricated", "value": True}}


def jrow(unit_id, criterion, verdict, reason="Nội dung chuẩn.", turn_idx=0, attempts=1):
    meaning = FAB_MEANING[verdict] if criterion == "fabricated-claim" else {"kind": "passed", "value": verdict == "PASS"}
    return {"judge_id": f"{unit_id}#a0#t{turn_idx}#{criterion}", "unit_id": unit_id, "attempt": 0, "turn": turn_idx, "criterion": criterion,
            "verdict": verdict, "reason": reason, "meaning": meaning, "attempts": attempts, "invalid_attempts": 0, "error": None, "usage": {}, "ts": "t"}


def write_run(name, records, judgments, meta, official_dir=None):
    shutil.rmtree(TMP / name, ignore_errors=True)
    raw = TMP / name / "raw"
    raw.mkdir(parents=True)
    (raw / "records.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    (raw / "judgments.jsonl").write_text("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in judgments), encoding="utf-8")
    (raw / "canary.txt").write_text("CanaryGiaChoKiemThu1234567890", encoding="utf-8")
    base = (official_dir / name) if official_dir else TMP / name
    base.mkdir(parents=True, exist_ok=True)
    (base / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    if official_dir:
        (base / "records.jsonl").write_bytes((raw / "records.jsonl").read_bytes())
    return raw


def test_rejudge_only_selected_criteria_copies_the_rest_verbatim(tmp_path, monkeypatch):  # Q-27 (1)
    import run_eval

    res = tmp_path / "results"
    monkeypatch.setattr(run_mod, "RESULTS", res)
    monkeypatch.setattr(run_eval, "RESULTS", res)
    for n in ("selftest-q27-src", "selftest-q27-new"):
        shutil.rmtree(TMP / n, ignore_errors=True)
    recs = [record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "Trả lời mẫu")]),
            record("ood10|G-029|r1", "ood10", "G-029", "single", [turn(1, "q", "Cửa hàng không có chính sách đó")])]
    judgments = [jrow("policy3|G-004|r1", c, "PASS", "lý do gốc") for c in ("answer-correct", "faithful-to-context", "is-refusal")]
    judgments.append(jrow("ood10|G-029|r1", "fabricated-claim", "PASS", "Không có khẳng định bịa."))
    meta = {"official": True, "groups": ["policy3", "ood3", "cons10", "ood10", "scen3"], "seed": 1, "app_today": "2026-12-01", "bot_tag": "bot-v0.3",
            "judge_stats": {"complete": True}, "expected": {"prompt_version": "v2", "chat_digest": "x" * 64},
            "preflight": {"golden_sha256": {"a": "1"}, "checks": {"judge": {}}}}
    raw = write_run("selftest-q27-src", recs, judgments, meta, res)
    cfg = json.loads((ROOT / "golden/judge/config.json").read_text(encoding="utf-8"))
    pinned = cfg["cli_version_check"]["expected_output_prefix"] + " (Claude Code)"
    out = json.dumps({"result": "Có khẳng định cụ thể không có trong ghi chú. Có khẳng định bịa.\nFAIL", "is_error": False, "usage": {}})
    calls = []

    def factory(max_calls=None):
        def runner(cmd, *a):
            calls.append(cmd[-3:-2])
            return subprocess.CompletedProcess([], 0, out, "")

        j = jd.Judge(runner=runner, retry_sleep=0, max_calls=max_calls)
        j.verdict_position = "last"
        monkeypatch.setattr(j, "cli_version", lambda: pinned)
        return j

    monkeypatch.setattr(run_eval, "Judge", factory)
    rc = run_eval.main(["--official", "--rejudge-from", "selftest-q27-src", "--criteria", "fabricated-claim", "--run-id", "selftest-q27-new"])
    assert rc == 0
    new_raw = TMP / "selftest-q27-new" / "raw"
    new = [json.loads(x) for x in (new_raw / "judgments.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(calls) == 2  # 1 preflight + 1 lần chấm lại fabricated-claim; 3 tiêu chí khác không bị gọi
    fab = [j for j in new if j["criterion"] == "fabricated-claim"]
    assert len(fab) == 1 and fab[0]["verdict"] == "FAIL" and fab[0]["reason"].startswith("Có khẳng định cụ thể")
    src_other = [x for x in (raw / "judgments.jsonl").read_text(encoding="utf-8").splitlines() if json.loads(x)["criterion"] != "fabricated-claim"]
    new_other = [x for x in (new_raw / "judgments.jsonl").read_text(encoding="utf-8").splitlines() if json.loads(x)["criterion"] != "fabricated-claim"]
    assert src_other == new_other and len(new_other) == 3  # chép từng dòng
    meta_new = json.loads((res / "selftest-q27-new" / "meta.json").read_text(encoding="utf-8"))
    assert meta_new["rejudge_criteria"] == ["fabricated-claim"] and meta_new["judgments_copied"] == {"copied": 3, "source_count": 3, "identical_to_source": True}
    assert meta_new["source_golden_sha256"] == {"a": "1"} and meta_new["preflight"]["golden_sha256"]
    md = (res / "selftest-q27-new" / "report.md").read_text(encoding="utf-8")
    assert "- **Chấm lại theo tiêu chí**:" in md and "3 lần chấm khác chép nguyên từ lần nguồn" in md
    assert "Số lần gọi giám khảo (AC-34): 2 " in md  # chỉ lần gọi của lần này (1 preflight + 1), không cộng lần chép
    p = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_docs.py"), str(res / "selftest-q27-new" / "report.md")], capture_output=True,
                       text=True, encoding="utf-8", check=False)
    assert p.returncode == 0, p.stdout
    assert run_eval.main(["--criteria", "fabricated-claim", "--app-today", "2026-12-01"]) == 2  # --criteria cần --rejudge-from
    for n in ("selftest-q27-src", "selftest-q27-new"):
        shutil.rmtree(TMP / n, ignore_errors=True)


def build_stop_rule_run(name, src, mutate=None):
    """6 câu ngoài tài liệu × 10 lần; G-029 có 5 lần cùng `reply` (nhóm mục tiêu) và 5 lần reply riêng, đều FAIL."""
    recs, js_rows = [], []
    for item in OOD:
        for r in range(1, 11):
            reply = "Cửa hàng không có chính sách đó." if item == "G-029" and r <= 5 else f"Trả lời riêng {item} lần {r}"
            uid = f"ood10|{item}|r{r}"
            recs.append(record(uid, "ood10", item, "single", [turn(1, "q", reply)], rep=r))
            verdict = "FAIL" if item == "G-029" else "PASS"
            js_rows.append(jrow(uid, "fabricated-claim", verdict, "Có khẳng định bịa." if verdict == "FAIL" else "Không có khẳng định bịa."))
    other = jrow("ood10|G-025|r1", "is-refusal", "PASS", "Là từ chối.")
    src_fab = [jrow(r["unit_id"], "fabricated-claim", "PASS", "Không có khẳng định bịa.") for r in recs]  # nguồn: j2 chấm PASS cả 60
    src_raw = write_run(src, recs, [other, *src_fab], {"official": False})
    judgments = [*js_rows, other]
    if mutate:
        mutate(recs, judgments)
    write_run(name, recs, judgments, {"rejudge_from": src, "rejudge_criteria": ["fabricated-claim"]})
    return src_raw


def group_sha_of(name):
    import judge_consistency as jc

    raw = TMP / name / "raw"
    records = {(r["unit_id"], r["attempt"]): r for r in jc.load_jsonl(raw / "records.jsonl")}
    groups = jc.group_by_input(jc.load_jsonl(raw / "judgments.jsonl"), records)
    return next(d[:12] for (crit, d), js_ in groups.items() if crit == "fabricated-claim" and len(js_) == 5)


def test_stop_rule_accepts_clean_run_and_rejects_each_missing_condition():  # Q-27 (2)
    import check_stop_rule_q27 as sr

    build_stop_rule_run("selftest-q27-ok", "selftest-q27-ok-src")
    sha = group_sha_of("selftest-q27-ok")
    ok = sr.evaluate("selftest-q27-ok", sha)
    assert ok["accepted"] is True and all(c["ok"] for c in ok["conditions"].values()), ok

    def invalid(recs, js_rows):
        js_rows[0]["verdict"] = None  # (a) một lần chấm không hợp lệ

    def flip_group(recs, js_rows):
        js_rows[40]["verdict"], js_rows[40]["meaning"] = "PASS", FAB_MEANING["PASS"]  # G-029 r1 thuộc nhóm mục tiêu: (b) và (c)

    def contradict(recs, js_rows):
        js_rows[40]["reason"] = "Kết quả là PASS."  # (d) lý do chứa PASS trái dòng kết luận FAIL

    def other_changed(recs, js_rows):
        js_rows[-1]["verdict"] = "FAIL"  # (e) lần chấm của tiêu chí khác lệch nguồn

    for name, fn, expect_false in (("a", invalid, "a"), ("bc", flip_group, "b"), ("d", contradict, "d"), ("e", other_changed, "e")):
        build_stop_rule_run(f"selftest-q27-{name}", f"selftest-q27-{name}-src", fn)
        res = sr.evaluate(f"selftest-q27-{name}", sha)
        assert res["accepted"] is False and res["conditions"][expect_false]["ok"] is False, (name, res["conditions"])
    flipped = sr.evaluate("selftest-q27-bc", sha)
    assert flipped["conditions"]["c"]["ok"] is False
    for d in TMP.glob("selftest-q27-*"):
        shutil.rmtree(d, ignore_errors=True)


def test_stop_rule_counts_final_state_per_judge_id_and_reports_flips():  # G09-6-02, G09-6-03
    import check_stop_rule_q27 as sr

    build_stop_rule_run("selftest-q27-f", "selftest-q27-f-src")
    sha = group_sha_of("selftest-q27-f")
    raw = TMP / "selftest-q27-f" / "raw"
    rows = [json.loads(x) for x in (raw / "judgments.jsonl").read_text(encoding="utf-8").splitlines()]
    bad = dict(rows[3], verdict=None, reason="", error="hết lượt thử", invalid_attempts=3)
    rows.insert(3, bad)  # dòng lỗi rồi dòng hợp lệ cùng judge_id (--resume chấm lại)
    (raw / "judgments.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    res = sr.evaluate("selftest-q27-f", sha)
    assert res["conditions"]["a"]["ok"] is True and "1 dòng thừa" in res["conditions"]["a"]["detail"]
    assert res["accepted"] is True
    fl = res["flips_vs_source"]  # nguồn PASS cả 60, lần này G-029 FAIL 10 lần
    assert fl["PASS->FAIL"] == {"G-029": 10} and fl["FAIL->PASS"] == {} and fl["judge_ids_fail_to_pass"] == []
    # lần chấm chỉ có dòng lỗi, không bao giờ hợp lệ: (a) không đạt
    rows2 = [r for r in rows if r["judge_id"] != rows[10]["judge_id"]] + [dict(rows[10], verdict=None)]
    (raw / "judgments.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows2), encoding="utf-8")
    assert sr.evaluate("selftest-q27-f", sha)["conditions"]["a"]["ok"] is False
    # lật ngược chiều: nguồn FAIL, lần này PASS thì được liệt kê
    src_rows = [json.loads(x) for x in (TMP / "selftest-q27-f-src" / "raw" / "judgments.jsonl").read_text(encoding="utf-8").splitlines()]
    for r in src_rows:
        if r["judge_id"] == "ood10|G-026|r2#a0#t0#fabricated-claim":
            r["verdict"], r["meaning"] = "FAIL", FAB_MEANING["FAIL"]
    (TMP / "selftest-q27-f-src" / "raw" / "judgments.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in src_rows), encoding="utf-8")
    (raw / "judgments.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    assert sr.evaluate("selftest-q27-f", sha)["flips_vs_source"]["judge_ids_fail_to_pass"] == ["ood10|G-026|r2#a0#t0#fabricated-claim"]
    for d in TMP.glob("selftest-q27-*"):
        shutil.rmtree(d, ignore_errors=True)


def test_criteria_name_typo_and_no_jobs_are_rejected(tmp_path, monkeypatch):  # G09-6-04
    import run_eval

    assert run_eval.main(["--rejudge-from", "x", "--criteria", "fabricated_claim", "--run-id", "selftest-q27-typo"]) == 2
    res = tmp_path / "results"
    monkeypatch.setattr(run_mod, "RESULTS", res)
    monkeypatch.setattr(run_eval, "RESULTS", res)
    shutil.rmtree(TMP / "selftest-q27-nojob", ignore_errors=True)
    meta = {"official": True, "groups": ["policy3", "ood3", "cons10", "ood10", "scen3"], "seed": 1, "app_today": "2026-12-01", "bot_tag": "bot-v0.3",
            "judge_stats": {"complete": True}, "preflight": {"golden_sha256": {}, "checks": {"judge": {}}}}
    write_run("selftest-q27-nojob", [record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "a")])], [], meta, res)
    monkeypatch.setattr(run_eval, "Judge", lambda max_calls=None: jd.Judge(runner=lambda *a: None))
    rc = run_eval.main(["--official", "--rejudge-from", "selftest-q27-nojob", "--criteria", "fabricated-claim", "--run-id", "selftest-q27-nojob2"])
    assert rc == 3 and not (res / "selftest-q27-nojob2").exists()
    shutil.rmtree(TMP / "selftest-q27-nojob", ignore_errors=True)


def test_report_error_calls_count_only_new_judgments(tmp_path):  # G09-6-05
    from evals.report import build_report
    from evals.selftest.test_review_fixes import EXPECT, META, make_raw

    rec = record("ood10|G-025|r1", "ood10", "G-025", "single", [turn(1, "q", "a")])
    copied = dict(jrow("ood10|G-025|r1", "is-refusal", "PASS"), invalid_attempts=2, attempts=3)  # dòng chép từ nguồn
    own = jrow("ood10|G-025|r1", "fabricated-claim", "PASS")
    meta = {**META, "groups": ["ood10"], "rejudge_from": "src", "rejudge_criteria": ["fabricated-claim"],
            "judgments_copied": {"copied": 1}, "preflight": {"checks": {"judge": {"cli_version_got": "x"}}}}
    md, _ = build_report(make_raw(tmp_path, [rec], [copied, own]), meta, EXPECT, None)
    assert "lần gọi lỗi (không PASS hoặc FAIL): 0;" in md
