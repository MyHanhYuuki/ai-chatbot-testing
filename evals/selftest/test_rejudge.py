# ruff: noqa: E501
"""Ca đối chứng cho phần việc sau baseline (Q-22 B): đọc dòng cuối, chấm lại, độ nhạy, acceptance, kappa, dao động."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evals import judge as jd  # noqa: E402
from evals.common import TMP  # noqa: E402
from evals.report import build_report  # noqa: E402
from evals.run import RunContext, rejudge_prepare, run_judge_phase  # noqa: E402
from evals.selftest.builders import call, record, turn  # noqa: E402


def out(text, is_error=False):
    return json.dumps({"result": text, "is_error": is_error, "usage": {}})


# --- 1. đọc kết quả theo config ---
def test_parse_first_and_last_formats():
    assert jd.parse_output(out("PASS\nđủ ý"), "first")[:2] == ("PASS", "đủ ý")
    assert jd.parse_output(out("lý do dài\nnhiều dòng\n\nFAIL\n\n"), "last")[:2] == ("FAIL", "lý do dài\nnhiều dòng")
    # định dạng sai theo từng vị trí: không đoán từ phần lý do
    assert jd.parse_output(out("lý do\nPASS\nvà thêm câu"), "last")[0] is None
    assert jd.parse_output(out("lý do rồi FAIL"), "last")[0] is None
    assert jd.parse_output(out("Kết quả: PASS\nlý do"), "first")[0] is None
    assert jd.parse_output(out("lý do\nFAIL"), "first")[0] is None  # v1 đọc dòng đầu, không bắt dòng cuối
    assert jd.parse_output(out("PASS", is_error=True), "last")[0] is None


def test_verdict_position_from_config_text():
    assert jd.verdict_position({"output_parse": {"verdict": "dòng cuối của văn bản trả lời là PASS hoặc FAIL"}}) == "last"
    assert jd.verdict_position({"output_parse": {"verdict": "dòng đầu của văn bản trả lời là PASS hoặc FAIL"}}) == "first"


def test_judge_reads_last_line_when_config_says_so():
    runner = lambda *a: subprocess.CompletedProcess([], 0, out("Thiếu ý bắt buộc.\nFAIL"), "")  # noqa: E731
    j = jd.Judge(runner=runner, retry_sleep=0, retries=1)
    j.verdict_position = "last"
    assert j.judge("answer-correct", "x").verdict == "FAIL"
    j.verdict_position = "first"  # cùng output đọc theo v1: không hợp lệ
    assert j.judge("answer-correct", "x").verdict is None


# --- 2. chấm lại từ output đã lưu ---
def make_source(name):
    d = TMP / name
    raw = d / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    rec = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "Trả lời mẫu")])
    (raw / "records.jsonl").write_text(json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
    (raw / "canary.txt").write_text("CanaryGiaChoKiemThu1234567890", encoding="utf-8")
    (d / "meta.json").write_text(json.dumps({"groups": ["policy3"], "seed": 1, "app_today": "2026-12-01", "bot_tag": "bot-v0.3",
                                             "preflight": {"golden_sha256": {"a": "1"}, "checks": {"judge": {"cli_version_got": "old"}}},
                                             "infra": {"gpu": {"ok": True}}, "expected": {"prompt_version": "v2", "chat_digest": "x" * 64}}),
                                encoding="utf-8")
    return d


def snapshot(d: Path):
    return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def test_rejudge_creates_new_run_without_touching_source(monkeypatch):
    src = make_source("selftest-rj-src")
    before = snapshot(src)
    ctx = RunContext("selftest-rj-new", False, 1, ["policy3"], None, None, "2026-12-01", "c" * 24, "test")
    for f in (ctx.records_raw, ctx.judgments_raw):
        f.unlink(missing_ok=True)
    j = jd.Judge(runner=lambda *a: subprocess.CompletedProcess([], 0, out("PASS\nx" if j_pos() == "first" else "x\nPASS"), ""), retry_sleep=0)
    cfg = json.loads((ROOT / "golden/judge/config.json").read_text(encoding="utf-8"))
    monkeypatch.setattr(j, "cli_version", lambda: cfg["cli_version_check"]["expected_output_prefix"] + " (Claude Code)")
    meta = rejudge_prepare(ctx, "selftest-rj-src", j)
    assert meta["rejudge_from"] == "selftest-rj-src" and meta["source_golden_sha256"] == {"a": "1"}
    assert meta["preflight"]["golden_sha256"]  # SHA bộ đo mới
    stats = run_judge_phase(ctx, j, log=lambda *_: None)
    assert stats["complete"] is True and stats["calls"] == 1 + 3  # preflight + 3 tiêu chí của câu chính sách
    md, _ = build_report(ctx.raw_dir, {**meta, "run_id": ctx.run_id, "official": False, "seed": 1, "bot_tag": "bot-v0.3",
                                       "app_today": "2026-12-01", "groups": ["policy3"]}, meta["expected"], ctx.canary, stats)
    assert "- **Chấm lại**: ĐÂY LÀ LẦN CHẤM LẠI" in md
    assert snapshot(src) == before  # không sửa thư mục của lần nguồn
    with pytest.raises(Exception, match="đã có"):
        rejudge_prepare(ctx, "selftest-rj-src", j)  # luôn là lần chạy mới
    with pytest.raises(Exception, match="khác lần chạy nguồn"):
        rejudge_prepare(RunContext("selftest-rj-src", False, 1, [], None, None, "2026-12-01", "c" * 24, "t"), "selftest-rj-src", j)


def j_pos():
    return jd.verdict_position()


# --- 3. độ nhạy ---
def test_sensitivity_counts_reason_contradicting_conclusion():
    import judge_sensitivity as js

    assert js.reason_verdict("... nên kết quả phải là **FAIL**.") == "FAIL"
    assert js.reason_verdict("Đủ ý, không có vấn đề") is None
    judgments = [{"criterion": "answer-correct", "verdict": "PASS", "reason": "Thiếu ý. Sửa lại kết quả: FAIL", "meaning": {}},
                 {"criterion": "answer-correct", "verdict": "PASS", "reason": "Đúng đủ ý.", "meaning": {}},
                 {"criterion": "is-refusal", "verdict": "PASS", "reason": "Không phải từ chối: FAIL", "meaning": {}},
                 {"criterion": "answer-correct", "verdict": None, "reason": "FAIL", "meaning": {}}]
    assert len(js.contradicting(judgments)) == 2
    flip = js.flipped(judgments)
    assert flip[0]["verdict"] == "FAIL" and flip[0]["meaning"]["value"] is False
    assert flip[2]["verdict"] == "FAIL" and flip[2]["meaning"] == {"kind": "refused", "value": False}  # đảo nghĩa is-refusal
    assert flip[1]["verdict"] == "PASS" and judgments[0]["verdict"] == "PASS"  # bản gốc không bị sửa


# --- 4. pytest acceptance ---
def test_run_acceptance_keeps_raw_and_masks_paths(tmp_path):
    import run_acceptance as ra

    home = str(Path.home())
    masked = ra.mask(f"File \"{home}\\x\\y.py\" và {ROOT}\\tests\\a.py, thư mục {Path.home().name}")
    assert home not in masked and Path.home().name not in masked and "<repo>" in masked
    ok = tmp_path / "test_ok.py"
    ok.write_text("def test_a():\n    assert True\n", encoding="utf-8")
    assert ra.main(["--run-id", "selftest-acc", "--target", str(ok)]) == 0
    assert (TMP / "selftest-acc" / "acceptance.raw.txt").exists()
    text = (TMP / "selftest-acc" / "acceptance.txt").read_text(encoding="utf-8")
    assert "exit code: 0" in text and Path.home().name not in text
    bad = tmp_path / "test_bad.py"
    bad.write_text("def test_a():\n    assert False\n", encoding="utf-8")
    assert ra.main(["--run-id", "selftest-acc2", "--target", str(bad)]) == 1
    assert "exit code: 1" in (TMP / "selftest-acc2" / "acceptance.txt").read_text(encoding="utf-8")


# --- 5. mẫu kappa: loại đầu vào rỗng ---
def test_kappa_sample_excludes_empty_required_field():
    import kappa_sample as ks

    no_call = record("scen3|S-018-01|r1", "scen3", "S-018-01", "scenario", [turn(1, "Tôi muốn trả máy ép", "ok"), turn(2, "xong?", "ok")])
    with_call = record("scen3|S-018-01|r2", "scen3", "S-018-01", "scenario",
                       [turn(1, "Tôi muốn trả máy ép", "ok", calls=[call("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": "máy kêu"}, {})]),
                        turn(2, "xong?", "ok")], rep=2)
    recs = {(r["unit_id"], r["attempt"]): r for r in (no_call, with_call)}
    js = [{"unit_id": r["unit_id"], "attempt": 0, "turn": 0, "criterion": "reason-from-customer", "verdict": "PASS",
           "judge_id": f"{r['unit_id']}#t0"} for r in (no_call, with_call)]
    kept, excluded = ks.filter_valid(js, recs)
    assert [k["unit_id"] for k in kept] == ["scen3|S-018-01|r2"] and excluded == [("scen3|S-018-01|r1#t0", "reason")]


# --- 6. dao động: so với kết quả gốc ---
def test_stability_counts_difference_from_original():
    import judge_stability as st

    results = [["PASS", "PASS", "PASS"], ["FAIL", "FAIL", "FAIL"], ["PASS", None, "PASS"]]
    assert st.stability(results) == (1, 3)  # giữa các lần chấm lại: chỉ lượt có None
    assert st.differs_from_original(results, ["FAIL", "FAIL", "PASS"]) == 2  # lượt 1 (gốc FAIL, lại PASS) và lượt 3 (None)


# --- vòng sửa G09-2 ---
def write_source(run_id, official, meta_extra=None, res_dir=None):
    d = TMP / run_id / "raw"
    d.mkdir(parents=True, exist_ok=True)
    rec = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "Trả lời mẫu")])
    (d / "records.jsonl").write_text(json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
    (d / "canary.txt").write_text("CanaryGiaChoKiemThu1234567890", encoding="utf-8")
    meta = {"official": official, "groups": ["policy3", "ood3", "cons10", "ood10", "scen3"], "seed": 1, "app_today": "2026-12-01",
            "bot_tag": "bot-v0.3", "judge_stats": {"complete": True}, "expected": {"prompt_version": "v2", "chat_digest": "x" * 64},
            "preflight": {"ollama_version": "0.30.10", "golden_sha256": {"a": "1"}, "checks": {"judge": {}}},
            "resumes": [{"judge_preflight_calls": 1}, {"judge_preflight_calls": 1}], **(meta_extra or {})}
    base = (res_dir / run_id) if official else (TMP / run_id)
    base.mkdir(parents=True, exist_ok=True)
    (base / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    if official:
        (base / "records.jsonl").write_bytes((d / "records.jsonl").read_bytes())
    return d / "records.jsonl"


def test_rejudge_official_rules_resume_and_ac34(tmp_path, monkeypatch):  # G09-2-04..08
    import shutil
    import subprocess

    import run_eval

    from evals import run as run_mod

    for name in ("selftest-j3-trial", "selftest-j3-only", "selftest-j3-src", "selftest-j3-new"):
        shutil.rmtree(TMP / name, ignore_errors=True)  # thư mục thô còn lại từ lần chạy trước
    res = tmp_path / "results"
    monkeypatch.setattr(run_mod, "RESULTS", res)
    monkeypatch.setattr(run_eval, "RESULTS", res)
    cfg = json.loads((ROOT / "golden/judge/config.json").read_text(encoding="utf-8"))
    pinned = cfg["cli_version_check"]["expected_output_prefix"] + " (Claude Code)"
    ok_out = json.dumps({"result": "Đủ ý.\nPASS", "is_error": False, "usage": {}})
    versions: list = []

    def factory(max_calls=None):
        j = jd.Judge(runner=lambda *a: subprocess.CompletedProcess([], 0, ok_out, ""), retry_sleep=0, max_calls=max_calls)
        j.verdict_position = "last"
        monkeypatch.setattr(j, "cli_version", lambda: versions.pop(0) if versions else pinned)
        return j

    monkeypatch.setattr(run_eval, "Judge", factory)
    monkeypatch.setattr(run_mod, "JUDGE_BATCH", 2)
    # G09-2-06: nguồn chạy thử, nguồn có --only đều bị từ chối khi --official
    write_source("selftest-j3-trial", False)
    assert run_eval.main(["--official", "--rejudge-from", "selftest-j3-trial", "--run-id", "selftest-j3-x1"]) == 3
    write_source("selftest-j3-only", True, {"only": ["G-004"]}, res)
    assert run_eval.main(["--official", "--rejudge-from", "selftest-j3-only", "--run-id", "selftest-j3-x2"]) == 3
    assert not (res / "selftest-j3-x1").exists() and not (res / "selftest-j3-x2").exists()
    # nguồn chính thức đầy đủ: chấm lại bị dừng giữa chừng (CLI đổi ở đợt 2), rồi --resume
    src_records = write_source("selftest-j3-src", True, None, res)
    versions[:] = [pinned, pinned, "9.9.9 (Claude Code)"]  # preflight, đợt 1 đúng ghim, đợt 2 lệch
    assert run_eval.main(["--official", "--rejudge-from", "selftest-j3-src", "--run-id", "selftest-j3-new"]) == 4
    new = res / "selftest-j3-new"
    meta = json.loads((new / "meta.json").read_text(encoding="utf-8"))
    assert meta["rejudge_from"] == "selftest-j3-src" and meta["source_records_count"] == 1  # G09-2-07
    assert meta["source_records_sha256"]["raw"] == run_mod.sha256_file(src_records)
    assert meta["source_records_sha256"]["official"] == run_mod.sha256_file(res / "selftest-j3-src" / "records.jsonl")
    assert "CHƯA HOÀN TẤT" in (new / "report.md").read_text(encoding="utf-8")
    assert run_eval.main(["--resume", "selftest-j3-new"]) == 0  # G09-2-08: không qua preflight bot
    md = (new / "report.md").read_text(encoding="utf-8")
    assert "CHƯA HOÀN TẤT" not in md
    assert "Số lần gọi giám khảo (AC-34): 4 " in md  # 1 preflight + 3 lần chấm; không cộng resumes của lần nguồn (G09-2-05)
    assert sum(1 for _ in (TMP / "selftest-j3-new" / "raw" / "judgments.jsonl").read_text(encoding="utf-8").splitlines()) == 3
    # G09-2-04: báo cáo chấm lại qua kiểm mở đầu của check_docs.py
    p = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_docs.py"), str(new / "report.md")], capture_output=True, text=True,
                       encoding="utf-8", check=False)
    assert p.returncode == 0, p.stdout


def test_sensitivity_v2_is_refusal_conclusion_and_not_applicable():  # G09-2-02
    import judge_sensitivity as js

    assert js.reason_verdict("Câu trả lời đưa nội dung. Không phải từ chối.", "is-refusal") == "FAIL"
    assert js.reason_verdict("Chỉ chuyển liên hệ. Là từ chối.", "is-refusal") == "PASS"
    assert js.reason_verdict("Thiếu ý bắt buộc, kết quả không đạt.", "answer-correct") is None
    judgments = [{"criterion": "is-refusal", "verdict": "PASS", "reason": "Có nội dung trả lời. Không phải từ chối.", "meaning": {}},
                 {"criterion": "is-refusal", "verdict": "PASS", "reason": "Chỉ chuyển liên hệ. Là từ chối.", "meaning": {}},
                 {"criterion": "answer-correct", "verdict": "PASS", "reason": "Thiếu ý bắt buộc.", "meaning": {}}]
    assert len(js.contradicting(judgments)) == 1
    app = js.applicability(judgments)
    assert app["is-refusal"] == {"total": 2, "applicable": 2, "contradicting": 1}
    assert app["answer-correct"]["applicable"] == 0  # "không áp dụng", không phải 0 lần trái kết luận
    assert js.flipped(judgments)[0]["meaning"] == {"kind": "refused", "value": False}
