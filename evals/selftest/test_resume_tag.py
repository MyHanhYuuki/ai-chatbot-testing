"""Ca đối chứng: --resume lấy bot_tag đã lưu; handover_expectation nhận hậu tố -rcN."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evals.common import TMP  # noqa: E402
from evals.run import handover_expectation  # noqa: E402


def test_handover_accepts_rc_suffix_and_rejects_invalid_tag():
    assert handover_expectation("bot-v0.3-rc1") == handover_expectation("bot-v0.3")
    for bad in ("bot-v1.0", "bot-v0.x", "v0.3", "bot-v0.3-beta", ""):
        with pytest.raises(ValueError, match="bot tag không hợp lệ"):
            handover_expectation(bad)


def test_resume_uses_saved_bot_tag_and_stops_on_mismatch(monkeypatch):
    import run_eval

    d = TMP / "selftest-resume-tag"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    meta = {"groups": ["policy3"], "seed": 1, "app_today": "2026-12-01", "bot_tag": "bot-v0.4"}
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    seen: list = []
    real = run_eval.RunContext

    def spy(*a, **k):
        seen.append(a[9])
        return real(*a, **k)

    monkeypatch.setattr(run_eval, "RunContext", spy)
    base = ["--resume", "selftest-resume-tag", "--phase", "plan"]
    try:
        assert run_eval.main(base) == 0
        assert seen == ["bot-v0.4"]  # không rơi về mặc định bot-v0.3
        assert run_eval.main([*base, "--bot-tag", "bot-v0.4"]) == 0
        assert run_eval.main([*base, "--bot-tag", "bot-v0.3"]) == 2  # khác giá trị đã lưu thì dừng
    finally:
        shutil.rmtree(d, ignore_errors=True)
