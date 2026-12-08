from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

CANARY = "ZkQ9xT3mV7bN2cL8wR5pY1hD"


class FakeOllama:
    """Client Ollama giả: embedding theo băm từ, chat theo kịch bản `script` (danh sách response hoặc hàm)."""

    def __init__(self):
        self.script: list = []
        self.calls: list[dict] = []
        self.delay = None  # hàm async để giả lập chậm

    def digest(self, model: str) -> str:
        return "a" * 64

    def embed(self, texts, timeout=None):
        out = []
        for t in texts:
            vec = [0.0] * 64
            for w in t.lower().split():
                vec[int(hashlib.md5(w.encode()).hexdigest(), 16) % 64] += 1.0
            out.append(vec)
        return out

    async def chat(self, messages, tools, timeout):
        self.calls.append({"messages": [dict(m) for m in messages], "tools": tools, "timeout": timeout})
        if self.delay:
            await self.delay(timeout)
        nxt = self.script.pop(0) if self.script else {"message": {"role": "assistant", "content": "ok"}}
        return nxt


def text_reply(text: str, count: int = 100) -> dict:
    return {"message": {"role": "assistant", "content": text}, "prompt_eval_count": count}


def tool_reply(*calls: tuple[str, dict], count: int = 100) -> dict:
    return {"message": {"role": "assistant", "content": "", "tool_calls": [
        {"function": {"name": n, "arguments": a}} for n, a in calls]}, "prompt_eval_count": count}


class Clock:
    def __init__(self, t: float = 1000.0):
        self.t = t

    def __call__(self) -> float:
        return self.t


@pytest.fixture
def env(tmp_path: Path):
    clock = Clock()
    settings = Settings(canary=CANARY, app_today=__import__("datetime").date(2026, 12, 1),
                        returns_file=tmp_path / "returns.jsonl", log_file=tmp_path / "app.log",
                        trace_enabled=True, clock=clock)
    fake = FakeOllama()
    return settings, fake, clock


@pytest.fixture
def client(env):
    settings, fake, _ = env
    with TestClient(create_app(settings, fake)) as c:
        yield c


def post(client, customer="KH-001", message="Phí ship ngoại tỉnh bao nhiêu?", **extra):
    body = {"customer_id": customer, "message": message, **extra}
    return client.post("/chat", json={k: v for k, v in body.items() if v is not None})


def events(settings: Settings, name: str) -> list[dict]:
    lines = settings.log_file.read_text(encoding="utf-8").splitlines() if settings.log_file.exists() else []
    return [e for e in map(json.loads, lines) if e["event"] == name]


def returns(settings: Settings) -> list[dict]:
    p = settings.returns_file
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


