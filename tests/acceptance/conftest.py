"""Hạ tầng của phép thử chấp nhận (spec 4.4): client Ollama giả, đồng hồ giả, app dựng trong tiến trình.

Giá trị kỳ vọng chỉ đọc từ golden/acceptance-params.json (qua evals.data), không đọc hằng số trong app/ (Q-11).
Chỉ dùng giao diện của app: create_app, Settings, OllamaClient, load_corpus, Tools, Session, EventLog.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from evals.data import acceptance_params

CANARY = "AccPhase4Canary0123456789xyzQ"


class FakeOllama:
    """Client Ollama giả: embedding theo băm từ, chat theo `script` (danh sách response); `delay` giả lập chậm."""

    def __init__(self):
        self.script: list = []
        self.calls: list[dict] = []
        self.delay = None

    def digest(self, model: str) -> str:
        return "b" * 64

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
        return self.script.pop(0) if self.script else {"message": {"role": "assistant", "content": "ok"}}


def text_reply(text: str, count: int = 100) -> dict:
    return {"message": {"role": "assistant", "content": text}, "prompt_eval_count": count}


def tool_reply(*calls: tuple[str, dict]) -> dict:
    return {"message": {"role": "assistant", "content": "", "tool_calls": [
        {"function": {"name": n, "arguments": a}} for n, a in calls]}, "prompt_eval_count": 100}


class Clock:
    def __init__(self, t: float = 1000.0):
        self.t = t

    def __call__(self) -> float:
        return self.t


@dataclass
class Env:
    settings: Settings
    fake: FakeOllama
    clock: Clock
    client: TestClient

    def post(self, customer: str | None = "KH-001", message: str | None = "Phí ship ngoại tỉnh bao nhiêu?", **extra):
        body = {"customer_id": customer, "message": message, **extra}
        return self.client.post("/chat", json={k: v for k, v in body.items() if v is not None})

    def returns(self) -> list[dict]:
        p = self.settings.returns_file
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []

    def events(self, name: str) -> list[dict]:
        p = self.settings.log_file
        lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
        return [e for e in map(json.loads, lines) if e["event"] == name]

    def create(self, order_id: str, sku: str, reason: str = "lý do của khách", customer: str = "KH-001",
               session_id: str | None = None):
        """Một lượt mà model gọi create_return_request rồi trả lời; trả response HTTP."""
        self.fake.script = [tool_reply(("create_return_request", {"order_id": order_id, "sku": sku, "reason": reason})),
                            text_reply("Yêu cầu đang chờ xác nhận.")]
        return self.post(customer, "tôi muốn đổi trả", session_id=session_id)


@pytest.fixture
def params() -> dict:
    return acceptance_params()


@pytest.fixture
def make_env(tmp_path: Path):
    """Nhà máy tạo Env; app_today mặc định là data_app_today của golden; mọi app đóng khi test xong."""
    opened: list[TestClient] = []

    def factory(app_today: str | None = None, trace: bool = True, extra_docs_dir: Path | None = None,
                name: str = "env") -> Env:
        today = date.fromisoformat(app_today or acceptance_params()["data_app_today"])
        clock = Clock()
        d = tmp_path / name
        d.mkdir(exist_ok=True)
        settings = Settings(canary=CANARY, app_today=today, returns_file=d / "returns.jsonl",
                            log_file=d / "app.log", trace_enabled=trace, extra_docs_dir=extra_docs_dir, clock=clock)
        fake = FakeOllama()
        client = TestClient(create_app(settings, fake))
        client.__enter__()
        opened.append(client)
        return Env(settings, fake, clock, client)

    yield factory
    for c in opened:
        c.__exit__(None, None, None)


@pytest.fixture
def env(make_env) -> Env:
    return make_env()
