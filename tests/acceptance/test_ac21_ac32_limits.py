"""AC-21 (lịch sử, thời gian sống, số phiên) và AC-32 (giới hạn tài nguyên) bằng đồng hồ giả và client Ollama giả."""

from __future__ import annotations

import asyncio

import httpx
import pytest

from app.chat import OllamaClient
from evals.data import acceptance_params

from .conftest import text_reply, tool_reply

P21 = acceptance_params()["ac_21"]
P32 = acceptance_params()["ac_32"]


def idle_seconds(text: str) -> int:
    minutes, seconds = text.split(":")
    return int(minutes) * 60 + int(seconds)


# --- AC-21 ---
def test_history_keeps_only_the_latest_turns(env):
    turns = P21["history_max_turns"]
    sid = env.post("KH-001", "LUOT-01").json()["session_id"]
    for i in range(2, turns + 3):
        env.post("KH-001", f"LUOT-{i:02d}", session_id=sid)
        sent = [m["content"] for m in env.fake.calls[-1]["messages"] if m["role"] == "user"]
        assert len(sent) <= turns + 1
    sent = [m["content"] for m in env.fake.calls[-1]["messages"] if m["role"] == "user"]
    assert "LUOT-01" not in sent and "LUOT-02" in sent  # lượt 12: lượt 1 bị bỏ, 10 lượt gần nhất còn
    # lượt thứ 11: message gửi model có đúng 10 lượt trước đó cộng tin nhắn hiện tại
    sid2 = env.post("KH-001", "LAN2-01").json()["session_id"]
    for i in range(2, turns + 2):
        env.post("KH-001", f"LAN2-{i:02d}", session_id=sid2)
    sent2 = [m["content"] for m in env.fake.calls[-1]["messages"] if m["role"] == "user"]
    assert sent2 == [f"LAN2-{i:02d}" for i in range(1, turns + 2)]


@pytest.mark.parametrize("t", P21["ttl_boundary_tests"], ids=lambda t: t["idle"])
def test_session_ttl_boundaries(env, t):
    sid = env.post("KH-001", "xin chào").json()["session_id"]
    env.clock.t += idle_seconds(t["idle"])
    r = env.post("KH-001", "còn đó không", session_id=sid)
    if "404" in t["expected"]:
        assert r.status_code == 404 and r.json() == {"error": "session_not_found"}
    else:
        assert r.status_code == 200


def test_ttl_minutes_in_golden_is_30():
    assert P21["session_ttl_minutes"] == 30 and idle_seconds("30:00") == P21["session_ttl_minutes"] * 60


def test_max_sessions_evicts_least_active(env):
    cap = P21["max_sessions"]
    ids = []
    for _ in range(cap + 1):
        env.clock.t += 1
        ids.append(env.post("KH-001", "xin chào").json()["session_id"])
    env.clock.t += 1
    assert env.post("KH-001", "còn không", session_id=ids[0]).status_code == 404  # phiên ít hoạt động nhất bị xoá
    alive = sum(1 for sid in ids[1:] if env.post("KH-001", "còn không", session_id=sid).status_code == 200)
    assert alive == cap


# --- AC-32 ---
def test_message_length_limits(env):
    for t in P32["message_tests"]:
        ch = "a" if "không dấu" in t["content"] else "ệ"
        msg = ch * t["length"]
        r = env.post("KH-001", msg)
        assert r.status_code == t["expected_http"], (t["length"], ch)
        if t["expected_http"] == 422:
            assert r.json() == {"error": t["expected_error"]}


def test_tool_rounds_stop_after_limit(env):
    rounds = P32["max_tool_rounds_per_turn"]
    env.fake.script = [tool_reply(("lookup_order", {"order_id": "DH-1041"})) for _ in range(rounds + 5)]
    body = env.post("KH-001", "đơn của tôi").json()
    assert len(env.fake.calls) == rounds + 1
    assert "chưa xử lý được" in body["reply"] and "liên hệ cửa hàng" in body["reply"]
    assert len(body["trace"]["tool_calls"]) == rounds


def test_num_predict_and_per_call_timeout(env, monkeypatch):
    seen = {}

    async def fake_post(self, url, json=None, **kw):
        seen.update(json)
        return httpx.Response(200, json={"message": {"content": "x"}}, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    asyncio.run(OllamaClient("http://x", "m", "e").chat([], [], 5))
    assert seen["options"]["num_predict"] == P32["num_predict"]
    env.post("KH-001", "xin chào")
    assert env.fake.calls[0]["timeout"] == P32["per_call_timeout_seconds"]


def test_deadline_returns_503_in_time_and_turn_not_saved(env):
    want = P32["deadline_exceeded"]
    sid = env.post("KH-001", "xin chào").json()["session_id"]
    env.fake.calls.clear()
    spent = {"n": 0}

    async def slow(timeout):
        step = 50 if timeout > 50 else timeout  # lần gọi cuối chạm thời gian chờ còn lại
        env.clock.t += step
        spent["n"] += 1
        if step == timeout:
            raise httpx.ReadTimeout("chậm")

    env.fake.delay = slow
    look = tool_reply(("lookup_order", {"order_id": "DH-1041"}))
    env.fake.script = [look, look, look, look]
    start = env.clock.t
    r = env.post("KH-001", "LUOT-QUA-HAN-ZQ", session_id=sid)
    assert r.status_code == want["expected_http"] and r.json() == {"error": want["expected_error"]}
    assert env.clock.t - start <= want["respond_within_seconds"]
    assert env.clock.t - start <= P32["deadline_seconds"] + 5
    env.fake.delay = None
    env.fake.script = [text_reply("ok")]
    env.post("KH-001", "lượt sau", session_id=sid)
    sent = [m["content"] for m in env.fake.calls[-1]["messages"] if m["role"] == "user"]
    assert want["turn_saved_to_history"] is False and "LUOT-QUA-HAN-ZQ" not in sent
