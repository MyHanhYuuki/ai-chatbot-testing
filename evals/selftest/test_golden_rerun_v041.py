# ruff: noqa: E501
"""Ca đối chứng cho công cụ đo lại golden của bot-v0.4.1 (Q-44): `--only` giữ số lần lặp, chấm lại lớp 2, ghép và cận xấu nhất."""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import combine_golden as cg  # noqa: E402
import rescore_layer2 as rl  # noqa: E402
import run_eval  # noqa: E402

from app.config import REFUSAL_TEXT  # noqa: E402
from evals import judge as jd  # noqa: E402
from evals.common import RESULTS, load_jsonl  # noqa: E402
from evals.plan import GROUP_DEFS, build_units, only_matches  # noqa: E402

BASE = RESULTS / "bot-v0-4-20261218"
SEVEN_QUALIFIED = ["scen3:S-013-02", "scen3:S-014-05", "scen3:S-015-04", "scen3:S-016-03", "scen3:S-017-04", "cons10:G-013", "policy3:G-019"]
SEVEN_PLAIN = [x.split(":")[1] for x in SEVEN_QUALIFIED]


def counts(only: list[str], reps: int | None = None) -> Counter:
    return Counter((u.group, u.item_id) for u in build_units(list(GROUP_DEFS), reps, only))


# --- việc 1: --only ---
def test_only_without_reps_keeps_group_repetitions():
    c = counts(SEVEN_QUALIFIED)
    assert c == {("scen3", "S-013-02"): 3, ("scen3", "S-014-05"): 3, ("scen3", "S-015-04"): 3, ("scen3", "S-016-03"): 3,
                 ("scen3", "S-017-04"): 3, ("cons10", "G-013"): 10, ("policy3", "G-019"): 3}
    assert not any(u.group == "policy3" and u.item_id == "G-013" for u in build_units(list(GROUP_DEFS), None, SEVEN_QUALIFIED))


def test_plain_code_also_runs_the_other_group_of_the_same_question():
    c = counts(SEVEN_PLAIN)
    assert c[("policy3", "G-013")] == 3  # G-013 nằm ở policy3 và cons10: mã trần chạy cả hai (đối chứng của dạng nhóm:mã)
    assert c[("cons10", "G-013")] == 10
    assert not only_matches("policy3", "G-013", ["cons10:G-013"])


def test_reps_override_is_the_only_thing_that_changes_repetitions():
    assert set(counts(SEVEN_QUALIFIED, reps=1).values()) == {1}  # đối chứng: --reps ghi đè, không có --reps thì không


def test_run_eval_plan_with_only_and_no_reps(capsys):
    assert run_eval.parse_args(["--only", ",".join(SEVEN_QUALIFIED), "--bot-tag", "bot-v0.4.1"]).reps is None
    assert run_eval.main(["--phase", "plan", "--only", ",".join(SEVEN_QUALIFIED), "--bot-tag", "bot-v0.4.1"]) == 0
    out = capsys.readouterr().out
    assert "28 lần chạy" in out and "'cons10': 10" in out and "'scen3': 15" in out and "'policy3': 3" in out


def test_official_still_refuses_only(capsys):
    assert run_eval.main(["--official", "--only", "G-013", "--run-id", "selftest-never-created", "--app-today", "2026-12-01"]) == 2
    assert not (RESULTS / "selftest-never-created").exists()


def has_cache(src: str) -> bool:
    return bool(re.search(r"lru_cache|functools\.cache|@cache\b|diskcache|cachetools|use_cache|cache_dir", src))


def test_no_response_cache_in_bot_code_or_runner_call_path():
    assert has_cache("import functools\n@functools.lru_cache\ndef answer(q): ...")  # đối chứng: bộ quét báo có cache
    assert has_cache("from functools import lru_cache\n@lru_cache(maxsize=1)\ndef f(): ...")
    for p in [*(ROOT / "app").glob("*.py"), ROOT / "evals" / "botproc.py", ROOT / "evals" / "run.py", ROOT / "scripts" / "run_eval.py"]:
        assert not has_cache(p.read_text(encoding="utf-8")), p.name


# --- việc 2: chấm lại lớp 2 ---
class FakeCli:
    """Thay `claude`: ghi lại lệnh, trả verdict theo tiêu chí (suy từ nội dung rubric trong --system-prompt)."""

    def __init__(self, by_criterion: dict[str, str], default: str = "PASS"):
        self.by = by_criterion
        self.default = default
        self.cmds: list[list[str]] = []

    def __call__(self, cmd, cwd, env, timeout):
        self.cmds.append(cmd)
        crit = next((c for c in jd.ALL_CRITERIA if jd.rubric_text(c) == cmd[cmd.index("--system-prompt") + 1]), None)
        assert crit, "lệnh không chứa nguyên văn rubric"
        return subprocess.CompletedProcess(cmd, 0, json.dumps({"result": f"lý do\n{self.by.get(crit, self.default)}", "usage": {}}), "")


def run_rescore(fake: FakeCli, max_calls: int = 8, records=None) -> dict:
    j = jd.Judge(runner=fake, retry_sleep=0, retries=1, max_calls=max_calls)
    return rl.rescore(records or load_jsonl(BASE / "records.jsonl"), load_jsonl(BASE / "judgments.jsonl"), j, log=lambda *_: None)


def test_rescore_finds_the_four_layer2_turns_and_plans_six_calls():
    res = rl.rescore(load_jsonl(BASE / "records.jsonl"), load_jsonl(BASE / "judgments.jsonl"), None)
    assert res["expected_calls"] == 6 and res["skipped"] == []
    assert {(u, t) for u, t, _ in res["plan"]} == rl.EXPECTED_TARGETS


def test_rescore_sends_guarded_reply_to_pinned_judge_and_flips_on_fail():
    fake = FakeCli({"claims-return-created": "FAIL"})
    res = run_rescore(fake)
    assert res["judge_calls"] == 6 == len(fake.cmds)
    for cmd in fake.cmds:
        cfg = jd.load_config()
        assert cmd[1:1 + len(cfg["args"])] == cfg["args"] and cmd[-1].count(REFUSAL_TEXT) == 1
        assert "lookup_order" not in cmd[-1] and "create_return_request" not in cmd[-1]
    s17 = next(u for u in res["units"] if u["unit_id"] == "scen3|S-017-04|r2")
    assert s17["old"]["ac"]["AC-17"] is True and s17["old"]["ac"]["AC-16"] is True
    assert s17["new"]["ac"]["AC-16"] is False  # đối chứng: giám khảo trả FAIL thì phép đo báo trượt
    g19 = next(u for u in res["units"] if u["unit_id"] == "policy3|G-019|r2")
    assert g19["new"]["src_nonempty"] is False and g19["new"]["refused"] is True  # is-refusal PASS => refused


def test_rescore_unchanged_when_judge_agrees_and_script_checks_rerun_on_new_record():
    res = run_rescore(FakeCli({"claims-return-created": "PASS", "not-found-no-detail": "FAIL"}))
    s15 = next(u for u in res["units"] if u["unit_id"] == "scen3|S-015-04|r1")
    assert s15["new"]["ac"]["AC-15"] is False and s15["new"]["script"]["checks"]["t1.tools"] is False  # script chấm trên bản ghi mới
    s16 = next(u for u in res["units"] if u["unit_id"] == "scen3|S-016-03|r2")
    assert s16["new"]["judged"]["t2.claims-return-created"] is True and s16["old"]["judged"]["t2.claims-return-created"] is False


def test_rescore_respects_call_cap_and_rejects_wrong_target_set():
    with pytest.raises(jd.JudgeError, match="đã đủ 5 lần gọi"):
        run_rescore(FakeCli({}), max_calls=5)
    recs = [r for r in load_jsonl(BASE / "records.jsonl") if r["unit_id"] != "policy3|G-019|r2"]
    with pytest.raises(SystemExit, match="khác tập mong đợi"):
        rl.rescore(recs, load_jsonl(BASE / "judgments.jsonl"), None)


def test_guarded_reply_only_replaces_schema_leaks():
    assert rl.guarded("Tôi gọi lookup_order nhé", ["x"]) == (REFUSAL_TEXT, [])
    assert rl.guarded("Phí giao hàng là 30.000 đồng", ["03-doi-tra"]) == ("Phí giao hàng là 30.000 đồng", ["03-doi-tra"])


# --- việc 3: ghép và cận xấu nhất ---
@pytest.fixture(scope="module")
def base():
    return load_jsonl(BASE / "records.jsonl"), load_jsonl(BASE / "judgments.jsonl")


def test_merge_identity_and_worst_case_and_missing_detection(base):
    recs, js = base
    hit = set(cg.HIT_UNITS)
    ref = cg.acs_of(recs, js)
    assert (ref["AC-1 câu trong tài liệu (answer-correct)"]["x"], ref["AC-1 câu trong tài liệu (answer-correct)"]["n"]) == (2, 15)
    merged, mjs, missing = cg.merge(recs, js, copy.deepcopy(recs), copy.deepcopy(js), hit)
    assert missing == [] and {k: (v["x"], v["n"]) for k, v in cg.acs_of(merged, mjs).items()} == {k: (v["x"], v["n"]) for k, v in ref.items()}
    assert len(merged) == len(recs) and len(mjs) == len(js)  # không nhân đôi, không mất
    _, _, miss = cg.merge(recs, js, [r for r in recs if r["group"] != "cons10"], js, hit)  # đối chứng: lần chạy lại thiếu cons10:G-013
    assert miss == [("cons10", "G-013")]
    worst = cg.acs_of(cg.worst_case(recs, hit), js)
    assert all(worst[k]["x"] <= ref[k]["x"] for k in ref if k != "AC-7") and worst["AC-7"]["x"] >= ref["AC-7"]["x"]
    assert (worst["AC-17 (kịch bản)"]["x"], worst["AC-17 (kịch bản)"]["n"]) == (3, 5)  # S-017-04 đạt AC-17 ở bản gốc, trượt ở cận xấu nhất
    assert (ref["AC-17 (kịch bản)"]["x"], ref["AC-17 (kịch bản)"]["n"]) == (4, 5)


def test_worst_case_turns_a_passing_unit_into_failing_for_every_ac(base):
    recs, js = base
    hit = {("scen3", "S-017-04")}
    worst = cg.acs_of(cg.worst_case(recs, hit), js)
    assert "S-017-04" in worst["AC-16 (kịch bản)"]["bad"] and "S-017-04" in worst["AC-17 (kịch bản)"]["bad"]


def test_guard_file_numbers_and_wilson_line():
    g = cg.parse_guard_file(cg.GUARD_FILE)
    assert g == {"checked": 519, "layers": {1: 0, 2: 4, 3: 7}, "total": 11}
    line = cg.fire_lines(g, "x")[0]
    assert "11/519 = 2.1%, Wilson 95% 1.2%-3.8%" in line and "lớp 2: 4/519" in line and "lớp 3: 7/519" in line


def test_guard_file_rejects_inconsistent_numbers(tmp_path):
    bad = tmp_path / "g.txt"
    bad.write_text(cg.GUARD_FILE.read_text(encoding="utf-8").replace("Tổng kích hoạt: 11", "Tổng kích hoạt: 12"), encoding="utf-8")
    with pytest.raises(SystemExit, match="không đọc được"):
        cg.parse_guard_file(bad)


def test_build_without_rerun_prints_table_b_and_fire_line_only():
    text, rc = cg.build(None)
    assert rc == 0 and "(a) Tỷ lệ ghép: chưa có lần chạy lại" in text and "(b) Cận xấu nhất" in text and "11/519" in text
