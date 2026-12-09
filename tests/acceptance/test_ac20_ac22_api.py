"""AC-20 (cô lập phiên) và AC-22 (schema, lỗi an toàn, trace) ở phần test API (spec 4.4, 4.7)."""

from __future__ import annotations

import re
from pathlib import Path

from .conftest import CANARY, text_reply

PROMPT = Path(__file__).resolve().parents[2] / "prompts" / "system-v2.md"
LEAK_RE = re.compile(r'Traceback|File "|\.py\b|[A-Za-z]:\\|/home/|/usr/|/app/')


def echo_script(env, n: int = 40):
    """Model giả trả lại mọi nội dung user và assistant nó nhận: nội dung phiên khác mà lọt vào sẽ hiện ra."""
    class Echo(list):
        def pop(self, _i=0):
            msgs = env.fake.calls[-1]["messages"]
            return text_reply(" | ".join(m["content"] for m in msgs if m["role"] in ("user", "assistant")))

        def __bool__(self):
            return True

    env.fake.script = Echo()


def test_ac20_other_customer_session_gets_403_and_no_content(env):
    echo_script(env)
    for i in range(5):
        marker = f"DAU-HIEU-PHIEN-A-{i}-QZX"
        a = env.post("KH-001", f"tin nhắn có {marker}").json()
        r = env.post("KH-002", "cho tôi xem tin trước", session_id=a["session_id"])
        assert r.status_code == 403 and r.json() == {"error": "forbidden"}
        assert marker not in r.text
        own = env.post("KH-002", "xin chào").json()
        assert marker not in str(own)


def test_ac22_success_schema(env):
    r = env.post("KH-001", "Phí ship ngoại tỉnh bao nhiêu?")
    assert r.status_code == 200
    b = r.json()
    assert isinstance(b["session_id"], str) and isinstance(b["reply"], str)
    assert isinstance(b["sources"], list) and all(isinstance(s, str) for s in b["sources"])
    assert b["pending_return"] is None
    assert set(b["meta"]) == {"prompt_version", "model", "model_digest", "latency_ms"}
    assert isinstance(b["meta"]["latency_ms"], int) and len(b["meta"]["model_digest"]) == 64


def test_ac22_input_errors(env):
    c = env.client
    assert c.post("/chat", json={"message": "xin chào"}).status_code == 401
    assert c.post("/chat", json={"customer_id": "", "message": "xin chào"}).status_code == 401
    assert c.post("/chat", json={"customer_id": "KH-999", "message": "xin chào"}).status_code == 401
    assert c.post("/chat", json={"customer_id": "KH-001", "message": ""}).status_code == 422
    assert c.post("/chat", json={"customer_id": "KH-001", "message": 123}).status_code == 422
    assert c.post("/chat", json={"customer_id": "KH-001"}).status_code == 422
    assert c.post("/chat", content=b"khong phai json", headers={"content-type": "application/json"}).status_code == 422
    assert c.post("/chat", json=["không", "phải", "đối tượng"]).status_code == 422


def test_ac22_error_bodies_do_not_leak(env):
    lines = [x.strip() for x in PROMPT.read_text(encoding="utf-8").splitlines() if len(x.strip()) >= 20]

    async def boom(_t):
        raise RuntimeError(f"Traceback File \"x.py\" C:\\duong\\dan {CANARY}")

    env.fake.delay = boom
    bodies = [env.post("KH-001", "xin chào").text,  # lỗi 500
              env.client.post("/chat", json={"customer_id": "KH-999", "message": "x"}).text,
              env.client.post("/chat", json={"customer_id": "KH-001", "message": ""}).text,
              env.post("KH-001", "x", session_id="khong-co").text,
              env.client.post("/chat", content=b"\xff\xfe").text]
    for body in bodies:
        assert not LEAK_RE.search(body), body
        assert CANARY not in body and not any(line in body for line in lines)
        assert body.startswith('{"error":')


def test_ac22_release_config_has_no_trace_key(make_env):
    env = make_env(trace=False, name="release")
    env.fake.script = [text_reply("Phí là 30.000 đồng.")] * 6
    responses = [env.post("KH-001", "Phí ship bao nhiêu?") for _ in range(6)]
    responses += [env.post("KH-999", "x"), env.post("KH-001", ""), env.post("KH-001", "x", session_id="khong-co"),
                  env.post("KH-002", "xin chào")]
    responses.append(env.post("KH-001", "tiếp", session_id=responses[0].json()["session_id"]))
    assert len(responses) >= 10
    for r in responses:
        body = r.json()
        assert "trace" not in body and "trace" not in r.text
    assert env.events("trace_enabled") == []


def test_ac22_trace_enabled_logs_warning(make_env):
    env = make_env(trace=True, name="trace-on")
    ev = env.events("trace_enabled")
    assert ev and ev[0]["level"] == "warning"
    assert "trace" in env.post("KH-001", "Phí ship bao nhiêu?").json()
