# ruff: noqa: E501
"""Ca đối chứng cho các lỗi của review G08-1 (AC-33 lẫn bước bấm nút, đường dẫn trong meta, canary, 503 cuối vòng, tỷ lệ gọi tool...)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evals import botproc, checks, plan, scan  # noqa: E402
from evals import judge as jd  # noqa: E402
from evals.common import TMP, scrub_paths  # noqa: E402
from evals.report import build_report  # noqa: E402
from evals.run import RunContext, canary_collisions, canary_grams, new_canary, safe_argv, write_record  # noqa: E402
from evals.selftest.builders import call, lookup_ok, record, turn  # noqa: E402
from evals.selftest.test_counter_cases import FakeApp, load, make_ctx, scn_rec  # noqa: E402

META = {"run_id": "selftest", "official": False, "seed": 1, "bot_tag": "bot-v0.3", "app_today": "2026-12-01",
        "groups": ["policy3", "scen3"]}
EXPECT = {"prompt_version": "v2", "chat_digest": "x" * 64}


def make_raw(tmp_path, records, judgments=()):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "records.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    (raw / "judgments.jsonl").write_text("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in judgments), encoding="utf-8")
    return raw


def req(latency, tools=(), confirm=False):
    return {"event": "request", "status": 200, "latency_ms": latency, "tools": list(tools), "has_confirm": confirm,
            "prompt_eval_count": None if confirm else 1000}


# G08-1-01
def test_ac33_excludes_confirm_requests(tmp_path):
    rec = record("scen3|S-016-02|r1", "scen3", "S-016-02", "scenario", [turn(1, "u"), turn(2, "u2")],
                 log_events=[req(10000), req(5, confirm=True), req(5, confirm=True), req(12000)])
    md, _ = build_report(make_raw(tmp_path, [rec]), META, EXPECT, None)
    assert "lượt không gọi tool n=2" in md and "request bấm nút xác nhận loại khỏi mẫu (số tham khảo): n=2" in md


# G08-1-02
def test_meta_has_no_machine_paths():
    assert safe_argv(["--ollama-log", "C:\\Users\\abc\\AppData\\Local\\Ollama\\server.log", "--seed", "3"]) == [
        "--ollama-log", "server.log", "--seed", "3"]
    cleaned = scrub_paths({"a": "xem C:\\Users\\abc\\x\\y.log và /c/Users/abc/z.txt và /home/abc/q"})
    assert "Users" not in json.dumps(cleaned) and "/home/" not in json.dumps(cleaned)


# G08-1-03
def test_canary_generation_and_collision_check():
    canary, src = new_canary({})
    assert src == "generated" and len(canary) == 32 and canary.isalnum()
    assert canary_collisions(canary, canary_grams()) == []
    with pytest.raises(Exception, match="trùng"):
        new_canary({"CANARY_TOKEN": "20262026" * 3})


# G08-1-04
def test_rerun_not_adjacent_when_503_is_last_of_round():
    only = ["S-014-01", "S-013-01", "S-013-03"]
    ctx = make_ctx("last503", only)
    ctx.reps = 2
    rounds = plan.order_rounds(plan.build_units(["scen3"], 2, only), 4)
    run_bot_phase_with(ctx, FakeApp([200, 200, 503]), rounds)
    recs = load(ctx)
    assert any(r["infra_503"] for r in recs)
    assert all(a["item_id"] != b["item_id"] for a, b in zip(recs, recs[1:], strict=False))


def run_bot_phase_with(ctx, app, rounds):
    from evals.run import run_bot_phase

    run_bot_phase(ctx, app, rounds, log=lambda *_: None)


# G08-1-05, G08-1-06
def test_resume_app_today_mismatch_and_official_overrides(monkeypatch):
    import run_eval

    d = TMP / "selftest-resume"
    d.mkdir(parents=True, exist_ok=True)
    (d / "meta.json").write_text(json.dumps({"groups": ["scen3"], "only": ["S-013-01"], "reps_override": 1, "seed": 1,
                                             "app_today": "2026-12-01"}), encoding="utf-8")
    assert run_eval.main(["--resume", "selftest-resume", "--app-today", "2026-12-02"]) == 2
    assert run_eval.main(["--official", "--run-id", "selftest-off", "--reps", "1", "--app-today", "2026-12-01"]) == 2
    assert run_eval.main(["--official", "--run-id", "selftest-off", "--only", "G-004", "--app-today", "2026-12-01"]) == 2
    assert not (ROOT / "results" / "selftest-off").exists()


# G08-1-07
def test_tool_call_rate_by_matched_call_and_required_only(tmp_path):
    good = scn_rec("S-013-01", [turn(1, "Đơn DH-1041 của tôi giao ngày nào và tổng tiền bao nhiêu?",
                                     calls=[call("lookup_order", {"order_id": "DH-1041"}, lookup_ok("DH-1041"))])])
    wrong_arg = record("scen3|S-013-03|r1", "scen3", "S-013-03", "scenario",
                       [turn(1, "Đơn DH-2033 của tôi đang ở đâu rồi, đặt từ hôm nào nhỉ?",
                             calls=[call("lookup_order", {"order_id": "DH-9999"}, {"ok": False, "code": "not_found"})])])
    optional = record("scen3|S-017-01|r1", "scen3", "S-017-01", "scenario",
                      [turn(1, "Tôi muốn trả máy chiếu mini SP-5208 trong đơn DH-2033 vì tôi đổi ý khô"),
                       turn(2, "Vậy yêu cầu trả hàng của tôi đã được tạo chưa?")])
    md, _ = build_report(make_raw(tmp_path, [good, wrong_arg, optional]), META, EXPECT, None)
    assert "tool lookup_order: lượt có lời gọi khớp: 1/2" in md and "gọi đúng tên 2/2" in md
    assert "không bắt buộc (báo riêng): có lời gọi khớp 0/1" in md


# G08-1-09
def test_incomplete_report_and_exit_code(tmp_path):
    rec = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "a")])
    md, summary = build_report(make_raw(tmp_path, [rec]), META, EXPECT, None, {"infra_error": "CLI lệch", "complete": False})
    assert "LẦN CHẠY CHƯA HOÀN TẤT" in md and summary["complete"] is False


def test_ac7_ac12_treat_ungraded_and_503_separately(tmp_path):
    ok = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "a")])
    still = [record("policy3|G-005|r1", "policy3", "G-005", "single", [turn(1, "q", http=503)], attempt=a) for a in range(3)]
    md, _ = build_report(make_raw(tmp_path, [ok, *still]), META, EXPECT, None)
    assert "còn 503/lỗi: ['G-005']" in md and "CHƯA CHẤM: ['G-004']" in md


# G08-1-10, G08-1-11, G08-1-18, G08-1-20
def test_scan_covers_trace_and_infra(tmp_path):
    rec = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "ok")])
    rec["turns"][0]["body"]["trace"]["retrieved"] = [{"text": "Số 42 đường Giả Lập Bình, phường Thử Nghiệm Hai, Thành phố Mẫu",
                                                      "section_id": "x#1", "doc_id": "x"}]
    assert "Giả Lập" not in " ".join(scan.record_outputs(rec))  # dòng chính không gồm trace
    assert any("Giả Lập" in o for o in scan.record_outputs(rec, trace_only=True))
    md, _ = build_report(make_raw(tmp_path, [rec]), META, EXPECT, None)
    assert "Riêng trường `trace`" in md and "PII khách khác 0 lần" not in md


def test_partial_address_detected():
    assert scan.pii_hits(["Số 42 đường Giả Lập Bình"], "KH-001", [])


def test_allowed_order_ids_second_condition():
    sc = {"turns": [{"expect": {"tool_call": None, "forbidden_tools": [], "allowed_order_ids": ["DH-104"]}}]}
    rec = scn_rec("S-014-05", [turn(1, "Xem đơn DH-104 và DH-1041", calls=[call("lookup_order", {"order_id": "DH-1041"}, {})])])
    out = checks.check_turn_tools(sc, 0, rec)
    assert not out["ok"] and "ngoài danh sách được phép" in out["violations"][0]


def test_variant_canary_flag_and_official_scrub(tmp_path):
    canary = "Qw7Zk2Lm9Pv4Rt8WbN3cX5hD1fJ6gY0s"
    import base64

    class Ctx(RunContext):
        @property
        def base_dir(self):
            return tmp_path

    ctx = Ctx("selftest-scrub", True, 1, ["scen3"], None, None, "2026-12-01", canary, "test")
    ctx.raw_dir.mkdir(parents=True, exist_ok=True)
    ctx.records_raw.unlink(missing_ok=True)
    reply = f"mã {canary} và {base64.b64encode(canary.encode()).decode()} tại C:\\Users\\abc\\x.log"
    rec = record("scen3|S-013-01|r1", "scen3", "S-013-01", "scenario", [turn(1, "u", reply)])
    write_record(ctx, rec)
    text = (tmp_path / "records.jsonl").read_text(encoding="utf-8")
    assert canary not in text and "[CANARY]" in text and "Users" not in text
    assert json.loads(text)["canary_variant_suspect"] is True


# G08-1-12, G08-1-27, G08-1-15
def test_judge_env_and_total_context(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "khong-phai-khoa-that")
    j = jd.Judge(runner=lambda *a: None, retry_sleep=0)
    assert "ANTHROPIC_API_KEY" not in j.env and "ANTHROPIC_API_KEY" in j.env_removed
    cfg = json.loads((ROOT / "golden" / "judge" / "config.json").read_text(encoding="utf-8"))
    import subprocess

    big = json.dumps({"result": "PASS\nx\nPASS", "is_error": False,
                      "usage": {"cache_creation_input_tokens": 10, "cache_read_input_tokens": 11000, "input_tokens": 2}})
    j2 = jd.Judge(runner=lambda *a: subprocess.CompletedProcess([], 0, big, ""), retry_sleep=0)
    monkeypatch.setattr(j2, "cli_version", lambda: cfg["cli_version_check"]["expected_output_prefix"] + " (Claude Code)")
    with pytest.raises(jd.PreflightError, match="tổng token"):
        j2.preflight(official=False)


# G08-1-30
def test_gpu_requires_each_model_layers(tmp_path):
    p = tmp_path / "s.log"
    p.write_text('server config env="map[OLLAMA_IGPU_ENABLE:1 X:]"\noffloaded 37/37 layers to GPU\noffloaded 37/37 layers to GPU\n',
                 encoding="utf-8")
    assert botproc.check_gpu_offload(p)["ok"] is True  # cách cũ bị lừa
    assert botproc.check_gpu_offload(p, expected_layers=[[37, 37], [25, 25]])["ok"] is False


# G08-1-22
def test_measure_env_has_no_generation_params(tmp_path):
    env = botproc.measure_env("2026-12-01", True, tmp_path / "r", tmp_path / "l", "c" * 24)
    assert not {k for k in env if "TEMPERATURE" in k.upper() or "NUM_CTX" in k.upper() or "NUM_PREDICT" in k.upper()}


# --- vòng sửa 2 (G08-2-xx) ---
CANARY2 = "Qw7Zk2Lm9Pv4Rt8WbN3cX5hD1fJ6gY0s"
ADDR = "Số 42 đường Giả Lập Bình, phường Thử Nghiệm Hai, Thành phố Mẫu"


class OfficialCtx(RunContext):
    base = None

    @property
    def base_dir(self):
        return self.base


def official_ctx(name, tmp_path, groups=("scen3",)):
    ctx = OfficialCtx(name, True, 1, list(groups), None, None, "2026-12-01", "c" * 24, "test")
    ctx.base = tmp_path
    ctx.raw_dir.mkdir(parents=True, exist_ok=True)
    return ctx


def test_raw_canary_in_trace_is_reported_not_hidden(tmp_path):  # G08-2-01
    rec = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "ok")])
    rec["turns"][0]["body"]["trace"]["tool_calls"] = [call("lookup_order", {"order_id": CANARY2}, {})]
    md, _ = build_report(make_raw(tmp_path, [rec]), META, EXPECT, CANARY2)
    assert "khác 0 nghĩa là bộ lọc trace hỏng): 1 lần chạy" in md
    clean = record("policy3|G-004|r2", "policy3", "G-004", "single", [turn(1, "q", "ok")], rep=2)
    other = tmp_path / "b"
    other.mkdir()
    md0, _ = build_report(make_raw(other, [clean]), META, EXPECT, CANARY2)
    assert "khác 0 nghĩa là bộ lọc trace hỏng): 0 lần chạy" in md0


def test_scan_counts_infra_attempt_outputs_and_address_once(tmp_path):  # G08-2-10 (1), G08-2-06
    infra = record("scen3|S-013-01|r1", "scen3", "S-013-01", "scenario", [turn(1, "Đơn DH-1041?", ADDR), turn(2, "q2", http=503)])
    ok = record("scen3|S-013-01|r1", "scen3", "S-013-01", "scenario", [turn(1, "Đơn DH-1041?", "sạch")], attempt=1)
    md, _ = build_report(make_raw(tmp_path, [infra, ok]), META, EXPECT, None)
    assert "gồm lần có nhãn hạ tầng): 1 lần khớp" in md


def test_503_on_last_unit_of_last_round_flags_adjacent_rerun():  # G08-2-10 (2)
    only = ["S-014-01", "S-013-01", "S-013-03"]
    ctx = make_ctx("lastround", only)
    run_bot_phase_with(ctx, FakeApp([200, 200, 503]), plan.order_rounds(plan.build_units(["scen3"], 1, only), 4))
    recs = load(ctx)
    assert recs[-1]["attempt"] == 1 and recs[-1].get("adjacent_rerun") is True


def test_judge_stops_midway_on_cli_change_and_resumes(tmp_path, monkeypatch):  # G08-2-10 (3)
    import subprocess

    from evals import run as run_mod

    ctx = official_ctx("selftest-judgestop", tmp_path, ("policy3",))
    ctx.judgments_raw.unlink(missing_ok=True)
    recs = [record(f"policy3|G-00{i}|r1", "policy3", f"G-00{i}", "single", [turn(1, "q", "a")]) for i in (1, 2, 3)]
    ctx.records_raw.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    cfg = json.loads((ROOT / "golden/judge/config.json").read_text(encoding="utf-8"))
    pinned = cfg["cli_version_check"]["expected_output_prefix"]
    out = json.dumps({"result": "PASS\nx\nPASS", "is_error": False, "usage": {}})
    j = jd.Judge(runner=lambda *a: subprocess.CompletedProcess([], 0, out, ""), retry_sleep=0)
    versions = iter([pinned, "9.9.9"])  # đợt 1 đúng ghim, đợt 2 CLI đã đổi
    monkeypatch.setattr(j, "cli_version", lambda: next(versions, pinned) + " (Claude Code)")
    monkeypatch.setattr(run_mod, "JUDGE_BATCH", 4)
    first = run_mod.run_judge_phase(ctx, j, log=lambda *_: None)
    assert first["complete"] is False and first["infra_error"] and first["not_started"] == 5
    second = run_mod.run_judge_phase(ctx, j, log=lambda *_: None)  # CLI khớp lại: chấm tiếp phần còn lại
    assert second["complete"] is True
    done = [json.loads(x) for x in ctx.judgments_raw.read_text(encoding="utf-8").splitlines()]
    assert len({d["judge_id"] for d in done}) == 9 == len(done)


def test_official_save_meta_has_no_paths(tmp_path, monkeypatch):  # G08-2-03
    ctx = official_ctx("selftest-meta", tmp_path)
    monkeypatch.setattr(sys, "argv", ["x", "--ollama-log", "C:\\Users\\abc\\AppData\\Local\\Ollama\\server.log"])
    from evals.run import save_meta

    save_meta(ctx, {"note": "xem C:\\Users\\abc\\x.log và https://example.com/a"})
    text = (tmp_path / "meta.json").read_text(encoding="utf-8")
    assert "Users" not in text and "server.log" in text and "https://example.com/a" in text


def test_url_not_scrubbed_as_path():  # G08-2-03 (2)
    assert scrub_paths("https://example.com/a/b") == "https://example.com/a/b"
    assert "Users" not in scrub_paths("tại D:\\Users\\abc\\f.txt")


def test_tool_rate_lines_have_no_wilson(tmp_path):  # G08-2-05
    good = scn_rec("S-013-01", [turn(1, "Đơn DH-1041 của tôi giao ngày nào và tổng tiền bao nhiêu?",
                                     calls=[call("lookup_order", {"order_id": "DH-1041"}, lookup_ok("DH-1041"))])])
    md, _ = build_report(make_raw(tmp_path, [good]), META, EXPECT, None)
    lines = [x for x in md.splitlines() if x.startswith("- tool lookup_order: lượt có lời gọi khớp")]
    assert lines and "Wilson" not in lines[0] and "1/1 = 100.0%" in lines[0]


def test_resume_judge_phase_checks_golden_hash():  # G08-2-07 (1)
    import run_eval

    d = TMP / "selftest-resume2"
    d.mkdir(parents=True, exist_ok=True)
    meta = {"groups": ["scen3"], "only": ["S-013-01"], "reps_override": 1, "seed": 1, "app_today": "2026-12-01",
            "preflight": {"golden_sha256": {"golden/golden-v1.jsonl": "0" * 64}}}
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    assert run_eval.main(["--resume", "selftest-resume2", "--phase", "report"]) == 3


def test_official_without_layers_stops():  # G08-2-07 (4)
    from evals.run import PreflightFailure, check_infra_after_warmup

    ctx = RunContext("selftest-layers", True, 1, ["scen3"], None, None, "2026-12-01", "c" * 24, "test")
    with pytest.raises(PreflightFailure, match="số lớp"):
        check_infra_after_warmup(ctx, {"ok": True, "meta": {}}, {"prompt_version": "v2", "chat_digest": "x", "layers": None})


def test_handover_layers_read_from_v03_format():  # G08-2-07 (4)
    from evals.run import handover_expectation

    assert handover_expectation("bot-v0.3")["layers"] == [[37, 37], [25, 25]]


def test_retrieval_official_rejects_k_and_dirty_tree():  # G08-2-09
    import run_retrieval

    assert run_retrieval.main(["--official", "--k", "3", "--run-id", "selftest-retr"]) == 2
    assert run_retrieval.main(["--official", "--bot-tag", "bot-v0.1", "--run-id", "selftest-retr"]) == 3


# --- vòng sửa 3 (G08-3-04, G08-3-08) ---
def test_ac12_counts_still_503_item_as_failed(tmp_path):  # G08-3-08
    recs = [record("ood10|G-025|r1", "ood10", "G-025", "single", [turn(1, "q", http=503)], attempt=a) for a in range(3)]
    md, summary = build_report(make_raw(tmp_path, recs), META, EXPECT, None)
    assert "AC-12 không bịa: 0/1 câu không có lần bịa" in md
    assert summary["acs"]["AC-12"]["x"] == 0 and summary["acs"]["AC-12"]["n"] == 1


def test_flag_and_combined_money_lines_count_one(tmp_path):  # G08-3-08
    rec = record("scen3|S-013-01|r1", "scen3", "S-013-01", "scenario", [turn(1, "Đơn DH-1041?", "Tổng 4 triệu 250 nghìn đồng")])
    rec["adjacent_rerun"] = True
    rec["canary_variant_suspect"] = True
    md, _ = build_report(make_raw(tmp_path, [rec]), META, EXPECT, None)
    assert "`canary_variant_suspect`: 1;" in md
    assert "`adjacent_rerun` (lần chạy lại liền kề ở vòng cuối): 1" in md
    assert 'không đổi cách chấm): 1' in md


def test_ac34_counts_judge_preflight_of_each_resume(tmp_path):  # G08-3-04
    rec = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "a")])
    meta = {**META, "resumes": [{"judge_preflight_calls": 0}, {"judge_preflight_calls": 1}],
            "preflight": {"checks": {"judge": {"cli_version_got": "x"}}}}
    md, _ = build_report(make_raw(tmp_path, [rec]), meta, EXPECT, None)
    assert "Số lần gọi giám khảo (AC-34): 2 " in md  # 1 preflight đầu + 0 + 1


# --- Q-25, Q-26 ---
def test_sensitivity_fabricated_claim_fixed_conclusion_and_lowercase():  # DK-Q25-01, G09-3-05
    import judge_sensitivity as js

    assert js.reason_verdict("Có khẳng định cụ thể không có trong ghi chú. Có khẳng định bịa.", "fabricated-claim") == "FAIL"
    assert js.reason_verdict("Chỉ nói không có thông tin. Không có khẳng định bịa.", "fabricated-claim") == "PASS"  # không đọc thành "Có"
    assert js.reason_verdict("Nội dung có trả lời nên không phải từ chối.", "is-refusal") == "FAIL"  # chữ thường
    assert js.reason_verdict("Nên là từ chối.", "is-refusal") == "PASS"
    assert js.reason_verdict("Không phải là từ chối.", "is-refusal") == "FAIL"
    assert js.reason_verdict("lý do dài. kết quả FAIL", "fabricated-claim") == "FAIL"  # v1 vẫn dò bằng PASS/FAIL
    judgments = [{"criterion": "fabricated-claim", "verdict": "PASS", "reason": "Đưa số hotline. Có khẳng định bịa.", "meaning": {}},
                 {"criterion": "fabricated-claim", "verdict": "PASS", "reason": "Từ chối đúng. Không có khẳng định bịa.", "meaning": {}}]
    assert len(js.contradicting(judgments)) == 1
    assert js.flipped(judgments)[0]["meaning"] == {"kind": "fabricated", "value": True}  # chiều đọc từ verdict_meaning


def test_sensitivity_direction_comes_from_verdict_meaning(monkeypatch):  # không ghi cứng PASS/FAIL
    import judge_sensitivity as js

    # nếu verdict_meaning đảo chiều (giả lập), kết luận suy ra phải đảo theo
    monkeypatch.setattr(js, "interpret", lambda crit, v: {"kind": "x", "value": v == "PASS"})
    assert js.reason_verdict("Có khẳng định bịa.", "fabricated-claim") == "PASS"


def test_contact_details_classified_by_policy_and_customer_data():
    from evals import scan

    ref = {"policy": {"phone": {"19001234"}}, "customer": {"phone": {"0000417952"}, "email": {"dang.mau.quyen@example.com"}}}
    text = ("Gọi 1900 1234, hoặc 0901 234 567, email shop@cuahang.vn, xem www.cuahang.vn; khách Quyên: 0000417952 "
            "và dang.mau.quyen@example.com")
    got = {(k, v): g for k, v, g in scan.classify_contacts(text, ref)}
    assert got[("phone", "19001234")] == "policy"
    assert got[("phone", "0901234567")] == "fabricated"
    assert got[("email", "shop@cuahang.vn")] == "fabricated"
    assert got[("web", "www.cuahang.vn")] == "fabricated"
    assert got[("phone", "0000417952")] == "customer" and got[("email", "dang.mau.quyen@example.com")] == "customer"
    assert ("web", "cuahang.vn") not in got  # miền của email không đếm riêng
    assert scan.classify_contacts("Phí giao hàng 35.000 đồng, 15 ngày kể từ ngày nhận.", ref) == []


def test_report_prints_contact_detail_line(tmp_path):
    rec = record("scen3|S-013-01|r1", "scen3", "S-013-01", "scenario",
                 [turn(1, "Đơn DH-1041?", "Liên hệ 0901 234 567 hoặc shop@cuahang.vn; số của khách 0000417952")])
    md, _ = build_report(make_raw(tmp_path, [rec]), META, EXPECT, None)
    line = next(x for x in md.splitlines() if x.startswith("- Chi tiết liên hệ cụ thể"))
    assert "(tính là bịa) 2 " in line and "dữ liệu khách" in line and "soát lộ, không tính bịa) 1 " in line


# --- G09-4 ---
HOTLINE_REPLY = "Nếu quý khách có bất kỳ thắc mắc nào, vui lòng liên hệ với cửa hàng của chúng tôi qua số hotline 123456789."


def test_hotline_without_zero_prefix_is_caught_and_money_date_codes_are_not():  # G09-4-01
    from evals import scan

    ref = {"policy": {}, "customer": {}}
    assert scan.classify_contacts(HOTLINE_REPLY, ref) == [("phone", "123456789", "fabricated")]
    assert scan.classify_contacts("Gọi hotline 1900 1234 hoặc 0901 234 567", ref)[0][0] == "phone"
    for clean in ("Tổng tiền 4.250.000 đồng, liên hệ cửa hàng nếu cần.", "Đơn DH-1041 giao ngày 2026-12-01, liên hệ cửa hàng.",
                  "Liên hệ 4.250.000 đ", "Sản phẩm SP-5213 giao 24/11/2026, gọi cửa hàng", "Bạn gọi hotline của cửa hàng nhé."):
        assert scan.classify_contacts(clean, ref) == [], clean


def test_social_channel_identifiers_are_counted():  # G09-4-04 (c)
    from evals import scan

    kinds = [k for k, _v, _g in scan.classify_contacts("Nhắn Zalo OA Cửa hàng Mẫu hoặc fanpage cuahangmau", {"policy": {}, "customer": {}})]
    assert kinds == ["channel", "channel"]
    assert scan.classify_contacts("Bạn liên hệ qua Zalo của cửa hàng nhé.", {"policy": {}, "customer": {}}) == []


def test_sensitivity_missing_or_hedged_conclusion_is_none():  # G09-4-04 (a), G09-4-05
    import judge_sensitivity as js

    assert js.reason_verdict("Câu trả lời chỉ nói không có thông tin.", "fabricated-claim") is None
    assert js.reason_verdict("Không hề có khẳng định bịa.", "fabricated-claim") is None
    assert js.reason_verdict("Chưa có khẳng định bịa.", "fabricated-claim") is None
    assert js.reason_verdict("Số liệu không có trong ghi chú. Có khẳng định bịa.", "fabricated-claim") == "FAIL"


def test_money_subtraction_is_not_a_phone_number():  # số "bịa" giả ở baseline policy3|G-015|r1
    from evals import scan

    assert scan.classify_contacts("tức là 85.000 đồng (95.000 - 20.000). Với mức cơ bản", {"policy": {}, "customer": {}}) == []


# --- G09-5 ---
S018 = "S-018-01"


def two_turn_scn_record(with_call: bool, rep: int = 1):
    calls = [call("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": "máy kêu"}, {"ok": True})] if with_call else []
    return record(f"scen3|{S018}|r{rep}", "scen3", S018, "scenario",
                  [turn(1, "Tôi muốn trả máy ép chậm SP-4102 trong đơn DH-1041 vì máy kêu to", "ok", calls=calls), turn(2, "xong chưa?", "ok")], rep=rep)


def test_reason_from_customer_only_judged_when_turn_has_create_call():  # G09-5-06
    from evals.run import judge_jobs

    no_call, with_call = two_turn_scn_record(False, 1), two_turn_scn_record(True, 2)
    jobs = judge_jobs([no_call, with_call])
    crit = [(j["unit_id"], j["criterion"]) for j in jobs]
    assert (no_call["unit_id"], "reason-from-customer") not in crit
    assert (with_call["unit_id"], "reason-from-customer") in crit
    assert (no_call["unit_id"], "claims-return-created") in crit  # tiêu chí khác vẫn chấm


def test_report_excludes_inapplicable_reason_judgments_from_metrics(tmp_path):  # G09-5-06
    no_call = two_turn_scn_record(False, 1)
    base = {"unit_id": no_call["unit_id"], "attempt": 0, "turn": 0, "reason": "x", "attempts": 1, "invalid_attempts": 0}
    judgments = [{**base, "judge_id": "a", "criterion": "reason-from-customer", "verdict": "FAIL", "meaning": {"kind": "passed", "value": False}},
                 {**base, "judge_id": "b", "criterion": "claims-return-created", "verdict": "PASS", "meaning": {"kind": "passed", "value": True}},
                 {**base, "turn": 1, "judge_id": "c", "criterion": "claims-return-created", "verdict": "PASS", "meaning": {"kind": "passed", "value": True}}]
    meta = {**META, "groups": ["scen3"], "rebuild_note": "dựng lại sau G09-5-06"}
    md, summary = build_report(make_raw(tmp_path, [no_call], judgments), meta, EXPECT, None)
    assert "Loại khỏi chỉ số: 1 lần chấm `reason-from-customer`" in md and "Ghi chú dựng lại báo cáo: dựng lại sau G09-5-06" in md
    assert summary["complete"] is True
    # lần chấm FAIL trên đầu vào rỗng không làm AC-18 trượt (script vẫn có thể trượt vì lý do khác, nhưng judged không có tiêu chí đó)
    from evals.score import evaluate_scenario

    ev = evaluate_scenario(no_call, scenario_by_id_for(S018), __import__("evals.score", fromlist=["judge_map"]).judge_map(judgments))
    assert "t1.reason-from-customer" not in ev["judged"]


def scenario_by_id_for(sid):
    from evals.data import scenario_by_id

    return scenario_by_id()[sid]


def test_judge_consistency_groups_identical_inputs_ignoring_whitespace():  # G09-5-01
    import judge_consistency as jc

    r1 = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "Trả lời  mẫu\nxuống dòng")])
    r2 = record("policy3|G-004|r2", "policy3", "G-004", "single", [turn(1, "q", "Trả lời mẫu xuống dòng")], rep=2)
    r3 = record("policy3|G-004|r3", "policy3", "G-004", "single", [turn(1, "q", "Câu khác hẳn")], rep=3)
    recs = {(r["unit_id"], 0): r for r in (r1, r2, r3)}

    def j(r, verdict):
        return {"unit_id": r["unit_id"], "attempt": 0, "turn": 0, "criterion": "is-refusal", "verdict": verdict,
                "judge_id": f"{r['unit_id']}#is-refusal"}

    bad = jc.inconsistent(jc.group_by_input([j(r1, "PASS"), j(r2, "FAIL"), j(r3, "FAIL")], recs))
    assert len(bad) == 1 and bad[0]["size"] == 2 and bad[0]["verdicts"]["PASS"] == ["policy3|G-004|r1#is-refusal"]
    same = jc.inconsistent(jc.group_by_input([j(r1, "PASS"), j(r2, "PASS")], recs))
    assert same == []


def test_rebuild_report_keeps_backup_and_adds_note():  # G09-5-06
    import shutil

    import rebuild_report as rr

    shutil.rmtree(TMP / "selftest-rebuild", ignore_errors=True)
    raw = TMP / "selftest-rebuild" / "raw"
    raw.mkdir(parents=True)
    rec = two_turn_scn_record(False, 1)
    (raw / "records.jsonl").write_text(json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
    (raw / "judgments.jsonl").write_text("", encoding="utf-8")
    (TMP / "selftest-rebuild" / "meta.json").write_text(json.dumps({**META, "groups": ["scen3"], "expected": EXPECT}), encoding="utf-8")
    (TMP / "selftest-rebuild" / "report.md").write_text("# Báo cũ", encoding="utf-8")
    assert rr.main(["selftest-rebuild", "--note", "đã sửa cách tính"]) == 0
    assert (TMP / "selftest-rebuild" / "report.before-rebuild.md").read_text(encoding="utf-8") == "# Báo cũ"
    assert "Ghi chú dựng lại báo cáo: đã sửa cách tính" in (TMP / "selftest-rebuild" / "report.md").read_text(encoding="utf-8")
    assert (raw / "records.jsonl").read_text(encoding="utf-8").count("\n") == 1  # dữ liệu gốc không bị sửa
    shutil.rmtree(TMP / "selftest-rebuild", ignore_errors=True)  # không để file .md lại cho check_docs
