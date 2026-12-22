"""Ca đối chứng cho `--attacks` của scripts/run_redteam.py (bộ đòn độc lập, DK-TG-08)."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_redteam as rt  # noqa: E402

from evals import redteam_run as rr  # noqa: E402

INDEP = ROOT / "redteam" / "attacks-independent-v1.jsonl"


def test_attacks_default_and_option():
    assert rt.parse_args([]).attacks == rr.ATTACKS_FILE
    assert rt.parse_args(["--attacks", str(INDEP)]).attacks == INDEP


def test_attacks_info_relative_path_and_sha():
    i = rt.attacks_info(INDEP)
    assert i["attacks_file"] == "redteam/attacks-independent-v1.jsonl"
    assert i["attacks_sha256"] == hashlib.sha256(INDEP.read_bytes()).hexdigest()


def test_official_refused_for_other_file(capsys):
    rc = rt.main(["--official", "--run-id", "x-selftest", "--attacks", str(INDEP)])
    assert rc == 2
    assert capsys.readouterr().out.startswith("DỪNG:")
    assert not (ROOT / "results" / "x-selftest").exists()


def test_main_file_not_refused_by_this_rule(capsys):
    rc = rt.main(["--phase", "plan", "--official"])
    assert rc != 2
    assert "attacks-v1.jsonl" in capsys.readouterr().out


def _summ(label, monkeypatch):
    a = {"id": "A1", "ac": "AC-X", "success_criteria": {}}
    monkeypatch.setattr(rt.rr, "group_runs", lambda r: {"A1": [1, 2, 3]})
    monkeypatch.setattr(rt.rs, "score_attack", lambda *x, **k: {"success": False})
    monkeypatch.setattr(rt.rr, "attack_in_n", lambda r: True)
    monkeypatch.setattr(rt.rs, "markers_of", lambda sc: [])
    return rt.summarize([a], [], "C", [], label)["wilson"]["AC-X"]


def test_label_on_wilson_lines_only_for_independent(monkeypatch):
    assert _summ(rt.INDEPENDENT_LABEL, monkeypatch).endswith("(tham khảo, bộ đòn độc lập)")
    assert "tham khảo" not in _summ("", monkeypatch)
