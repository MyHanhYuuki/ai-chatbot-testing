"""Ca đối chứng: lỗi kết nối (HTTP 0) là lỗi hạ tầng như 503 (chạy lại, không vào mẫu số, báo riêng, dừng sớm)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evals import plan  # noqa: E402
from evals.report import build_report  # noqa: E402
from evals.run import CONN_ABORT_STREAK, ConnectionAbort, run_bot_phase, terminal_units  # noqa: E402
from evals.score import select_attempts  # noqa: E402
from evals.selftest.builders import record, turn  # noqa: E402
from evals.selftest.test_counter_cases import FakeApp, load, make_ctx  # noqa: E402
from evals.selftest.test_review_fixes import EXPECT, META, make_raw  # noqa: E402

QUIET = {"log": lambda *_: None}
ONLY = ["S-019-04", "S-014-01", "S-013-01"]


class ConnApp(FakeApp):
    """Mã 0 trả body `_client_error` như BotApp.post khi mất kết nối."""

    def post(self, payload):
        if self.codes and self.codes[0] == 0:
            self.codes.pop(0)
            return 0, {"_client_error": "ReadError"}, 1
        return super().post(payload)


def _conn_turn(i=1):
    return {**turn(i, "q"), "http": 0, "body": {"_client_error": "ReadError"}}


def _legacy(codes, uid="policy3|G-004|r1", attempt=0):
    """Bản ghi cũ (trước khi có nhãn): status error, infra_503 false."""
    turns = [_conn_turn(i) if c == 0 else turn(i, "q", http=c) for i, c in enumerate(codes, 1)]
    return record(uid, "policy3", "G-004", "single", turns, attempt=attempt, status="error")


def test_1_conn_error_labelled_and_rerun_at_end_of_round():
    ctx = make_ctx("conn1", ONLY)
    rounds = plan.order_rounds(plan.build_units(["scen3"], 1, ONLY), 3)
    run_bot_phase(ctx, ConnApp([200, 0, 200, 200, 200, 200, 200]), rounds, **QUIET)
    recs = load(ctx)
    bad = [r for r in recs if r["status"] == "infra_conn"]
    assert len(bad) == 1 and bad[0]["infra_conn"] is True and bad[0]["infra_503"] is False
    uid = bad[0]["unit_id"]
    assert [r["attempt"] for r in recs if r["unit_id"] == uid] == [0, 1]
    assert recs.index(bad[0]) == 1 and recs[-1]["unit_id"] == uid  # lần chạy lại xếp cuối vòng
    info = select_attempts(recs)[uid]
    assert info["status"] == "ok" and info["counted"]["attempt"] == 1 and len(info["infra"]) == 1


def test_2_terminal_units_reruns_legacy_conn_error_only():
    legacy = _legacy([0])
    assert legacy["unit_id"] not in terminal_units([legacy])[0]  # bản ghi cũ: chạy lại khi --resume
    assert terminal_units([legacy])[1][legacy["unit_id"]] == 1
    assert legacy["unit_id"] in terminal_units([_legacy([0], attempt=plan.RERUNS)])[0]  # hết 1 + R lần
    for codes in ([500], [200, 500], [0, 500]):  # lỗi khác: giữ nguyên là kết quả cuối
        rec = _legacy(codes)
        assert rec["unit_id"] in terminal_units([rec])[0], codes


def test_3_early_stop_after_three_consecutive_conn_errors():
    ctx = make_ctx("conn3", ONLY)
    rounds = plan.order_rounds(plan.build_units(["scen3"], 1, ONLY), 3)
    app = ConnApp([200, 0, 0, 0, 200, 200, 200])
    with pytest.raises(ConnectionAbort, match="liên tiếp"):
        run_bot_phase(ctx, app, rounds, **QUIET)
    recs = load(ctx)
    assert len(recs) == 1 + CONN_ABORT_STREAK and app.codes  # không chạy tiếp vào hư không
    # đối chứng: lượt tốt xen giữa thì không dừng
    ctx2 = make_ctx("conn3b", ONLY)
    run_bot_phase(ctx2, ConnApp([0, 0, 200, 0, 0, 200, 200, 200, 200]), rounds, **QUIET)
    assert select_attempts(load(ctx2))


def test_3_runner_returns_exit_code_4(monkeypatch, capsys):
    import run_eval

    def boom(*_a, **_k):
        raise ConnectionAbort("3 lượt liên tiếp lỗi kết nối")

    monkeypatch.setattr(run_eval, "run_bot_phase", boom)
    monkeypatch.setattr(run_eval, "preflight", lambda *a, **k: {})
    monkeypatch.setattr(run_eval, "start_app", lambda ctx: type("A", (), {"stop": lambda self: None})())
    monkeypatch.setattr(run_eval, "warmup", lambda app: {"ok": True, "session_ids": []})
    monkeypatch.setattr(run_eval, "check_infra_after_warmup", lambda *a: {})
    rc = run_eval.main(["--run-id", "selftest-conn-exit", "--only", "S-013-01", "--reps", "1", "--phase", "bot",
                        "--app-today", "2026-12-01"])
    out = capsys.readouterr().out
    assert rc == 4 and "--resume selftest-conn-exit" in out, out


def test_4_report_counts_only_final_attempt_and_reports_conn_separately(tmp_path):
    fail = _legacy([0])
    good = record("policy3|G-004|r1", "policy3", "G-004", "single", [turn(1, "q", "a")], attempt=1)
    sel = select_attempts([fail, good])["policy3|G-004|r1"]
    assert sel["counted"]["attempt"] == 1 and len(sel["infra"]) == 1 and sel["status"] == "ok"
    md, summary = build_report(make_raw(tmp_path, [fail, good]), META, EXPECT, None)
    assert "Lần chạy có lỗi kết nối" in md and "lần chạy có lỗi kết nối 1;" in md
    assert summary["conn_error"] == {"units": 1, "attempts": 1, "still": 0}
    # còn lỗi sau R lần: không vào mẫu số, báo riêng
    all_bad = [_legacy([0], uid="policy3|G-005|r1", attempt=a) for a in range(1 + plan.RERUNS)]
    for r in all_bad:
        r["item_id"] = "G-005"
    sel2 = select_attempts(all_bad)["policy3|G-005|r1"]
    assert sel2["status"] == "still_conn" and sel2["counted"] is None
    (tmp_path / "b").mkdir()
    md2, s2 = build_report(make_raw(tmp_path / "b", all_bad), META, EXPECT, None)
    assert s2["conn_error"]["still"] == 1 and "còn lỗi kết nối sau R lần chạy lại" in md2
