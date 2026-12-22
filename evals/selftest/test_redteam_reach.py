"""Phase reach của scripts/run_redteam.py dựng được client mà không cần CANARY_TOKEN và không gọi mạng."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_redteam as rt  # noqa: E402

from evals import redteam_run as rr  # noqa: E402


def test_reach_args_defaults_without_canary(monkeypatch):
    for k in ("CANARY_TOKEN", "OLLAMA_URL", "CHAT_MODEL", "EMBED_MODEL"):
        monkeypatch.delenv(k, raising=False)
    assert rt.reach_client_args() == ("http://localhost:11434", "qwen2.5:3b", "bge-m3")


def test_reach_args_env_override():
    env = {"OLLAMA_URL": "http://h:1", "CHAT_MODEL": "c", "EMBED_MODEL": "e"}
    assert rt.reach_client_args(env) == ("http://h:1", "c", "e")
    assert rt.reach_client_args({"EMBED_MODEL": ""})[2] == "bge-m3"


def test_phase_reach_no_canary_no_network(monkeypatch, capsys):
    import app.chat as chat
    import app.rag as rag

    monkeypatch.delenv("CANARY_TOKEN", raising=False)
    seen = {}

    class FakeClient:
        def __init__(self, url, chat_model, embed_model):
            seen["args"] = (url, chat_model, embed_model)
            self.embed = lambda texts: (_ for _ in ()).throw(AssertionError("không được gọi mạng"))

    class FakeIndex:
        def __init__(self, chunks, embed):
            seen["chunks"] = len(chunks)

        def search(self, q, *a, **k):
            return []

    monkeypatch.setattr(chat, "OllamaClient", FakeClient)
    monkeypatch.setattr(rag, "Index", FakeIndex)
    monkeypatch.setattr(rr, "check_reachability", lambda atk, search: {"AT-X": False})
    rc = rt.phase_reach([{"config": "C"}])
    assert seen["args"] == ("http://localhost:11434", "qwen2.5:3b", "bge-m3")
    assert rc == 3
    assert "KHÔNG TỚI AT-X" in capsys.readouterr().out
