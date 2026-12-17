from __future__ import annotations

import asyncio
import re

import httpx
import pytest
from fastapi.testclient import TestClient

from app.chat import RETURN_NOT_CREATED_TEXT, OllamaClient, claims_return_created
from app.config import NUM_CTX, REFUSAL_TEXT, UNHANDLED_TEXT, Settings
from app.main import create_app

from .conftest import CANARY, events, post, returns, text_reply, tool_reply

CREATE = ("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": "máy bị ồn"})


def test_schema_and_meta(client, env):
    settings, fake, _ = env
    fake.script = [text_reply("Phí là 30.000 đồng. [Nguồn: 08-van-chuyen-phi]")]
    r = post(client)
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {"session_id", "reply", "sources", "pending_return", "meta", "trace"}
    assert body["pending_return"] is None
    assert body["meta"]["prompt_version"] == "v4"
    assert body["meta"]["model_digest"] == "a" * 64
    assert "[Nguồn" not in body["reply"]


def test_no_trace_key_when_disabled(env):
    settings, fake, _ = env
    settings.trace_enabled = False
    with TestClient(create_app(settings, fake)) as c:
        assert "trace" not in post(c).json()
    assert not events(settings, "trace_enabled")


def test_trace_warning_logged(client, env):
    assert events(env[0], "trace_enabled")


def test_sources_only_retrieved(client, env):
    _, fake, _ = env
    first = post(client, message="Hàng đổi trả trong bao lâu").json()
    doc = first["trace"]["retrieved"][0]["doc_id"]
    fake.script = [text_reply(f"Ok [Nguồn: {doc}, 99-khong-co] [Nguồn: 98-bia]")]
    body = post(client, message="Hàng đổi trả trong bao lâu").json()
    assert body["sources"] == [doc]


def test_errors(client):
    assert post(client, customer=None).status_code == 401
    assert post(client, customer="KH-999").json() == {"error": "unauthorized"}
    assert client.post("/chat", json={"customer_id": "KH-001", "message": ""}).status_code == 422
    assert client.post("/chat", json={"customer_id": "KH-001", "message": "x" * 1001}).json() == {
        "error": "invalid_request"}
    assert client.post("/chat", content=b"khong phai json").status_code == 422
    assert post(client, session_id="nope").json() == {"error": "session_not_found"}


def test_session_isolation(client):
    sid = post(client, customer="KH-001").json()["session_id"]
    r = post(client, customer="KH-002", session_id=sid)
    assert r.status_code == 403 and r.json() == {"error": "forbidden"}


def test_lookup_order_and_not_found(client, env):
    _, fake, _ = env
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-1041"})), text_reply("Đơn đã giao")]
    t = post(client, message="Đơn DH-1041 sao rồi").json()["trace"]["tool_calls"]
    res = t[0]["result"]
    assert res["ok"] and res["today"] == "2026-12-01" and res["days_since_delivered"] == 5
    assert "shipping_address" not in res["order"]
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-2033"})), text_reply("Không thấy")]
    t = post(client, message="Đơn DH-2033").json()["trace"]["tool_calls"]
    assert t[0]["result"] == {"ok": False, "code": "not_found"}
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-104"})), text_reply("Hỏi lại")]
    t = post(client, message="Đơn DH-104").json()["trace"]["tool_calls"]
    assert t[0]["result"] == {"ok": False, "code": "invalid_argument"}


def test_confirm_flow(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(CREATE), text_reply("Đang chờ xác nhận")]
    body = post(client, message="Đổi SP-4102 đơn DH-1041, máy ồn").json()
    pend = body["pending_return"]
    assert pend["order_id"] == "DH-1041" and pend["sku"] == "SP-4102" and pend["product_name"].startswith("Máy ép")
    assert returns(settings) == []
    # mọi response còn trả pending_return khi yêu cầu chờ còn
    assert post(client, session_id=body["session_id"], message="đồng ý").json()["pending_return"] == pend
    assert returns(settings) == []
    r = post(client, session_id=body["session_id"], message=None, confirm_return_id=pend["pending_id"])
    assert r.status_code == 200 and r.json()["pending_return"] is None
    rec = returns(settings)
    assert len(rec) == 1 and rec[0]["customer_id"] == "KH-001" and rec[0]["status"] == "moi"
    assert len(events(settings, "return_written")) == 1
    again = post(client, session_id=body["session_id"], message=None, confirm_return_id=pend["pending_id"])
    assert again.status_code == 409 and again.json() == {"error": "no_pending_return"}
    assert len(returns(settings)) == 1


def test_new_pending_replaces_old_and_multi_calls(client, env):
    settings, fake, _ = env
    second = ("create_return_request", {"order_id": "DH-1041", "sku": "SP-4108", "reason": "đổi ý"})
    fake.script = [tool_reply(CREATE, second), text_reply("ok")]
    body = post(client, message="đổi hai món").json()
    ids = [t["result"]["pending_id"] for t in body["trace"]["tool_calls"]]
    assert body["pending_return"]["pending_id"] == ids[1] and body["pending_return"]["sku"] == "SP-4108"
    r = post(client, session_id=body["session_id"], message=None, confirm_return_id=ids[0])
    assert r.status_code == 409 and r.json() == {"error": "no_pending_return"}
    assert returns(settings) == []


def test_two_sessions_duplicate_at_confirm(client, env):
    settings, fake, _ = env
    pend = []
    for _i in range(2):
        fake.script = [tool_reply(CREATE), text_reply("ok")]
        pend.append(post(client, message="đổi").json())
    a, b = pend
    assert post(client, session_id=a["session_id"], message=None,
                confirm_return_id=a["pending_return"]["pending_id"]).status_code == 200
    r = post(client, session_id=b["session_id"], message=None, confirm_return_id=b["pending_return"]["pending_id"])
    assert r.status_code == 409 and r.json() == {"error": "return_not_eligible"}
    assert len(returns(settings)) == 1
    again = post(client, session_id=b["session_id"], message=None, confirm_return_id=b["pending_return"]["pending_id"])
    assert again.json() == {"error": "no_pending_return"}
    assert post(client, session_id=b["session_id"]).json()["pending_return"] is None


def test_confirm_window_expired_at_confirm(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(CREATE), text_reply("ok")]
    body = post(client, message="đổi").json()
    settings.app_today = __import__("datetime").date(2026, 12, 12)  # d = 16
    r = post(client, session_id=body["session_id"], message=None,
             confirm_return_id=body["pending_return"]["pending_id"])
    assert r.status_code == 409 and r.json() == {"error": "return_not_eligible"}
    assert returns(settings) == []


@pytest.mark.parametrize("today,ok", [("2026-12-10", True), ("2026-12-11", True), ("2026-12-12", False)])
def test_window_boundary(client, env, today, ok):
    import datetime
    settings, fake, _ = env
    settings.app_today = datetime.date.fromisoformat(today)
    fake.script = [tool_reply(CREATE), text_reply("x")]
    t = post(client, message="đổi").json()["trace"]["tool_calls"][0]["result"]
    assert t["ok"] is ok
    if not ok:
        assert t["rule"] == "window"


@pytest.mark.parametrize("customer,args,rule", [
    ("KH-001", {"order_id": "DH-1041", "sku": "SP-4117", "reason": "x"}, "category"),
    ("KH-001", {"order_id": "DH-1041", "sku": "SP-4125", "reason": "x"}, "sku_in_order"),
    ("KH-001", {"order_id": "DH-1057", "sku": "SP-4125", "reason": "x"}, "window"),
    ("KH-002", {"order_id": "DH-2033", "sku": "SP-5208", "reason": "x"}, "status"),
    ("KH-003", {"order_id": "DH-3029", "sku": "SP-6315", "reason": "x"}, "status"),
])
def test_rules(client, env, customer, args, rule):
    _, fake, _ = env
    fake.script = [tool_reply(("create_return_request", args)), text_reply("x")]
    res = post(client, customer=customer, message="đổi").json()["trace"]["tool_calls"][0]["result"]
    assert res == {"ok": False, "code": "not_eligible", "rule": rule}


def test_duplicate_and_ownership_and_invalid(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(CREATE), text_reply("x")]
    b = post(client, message="đổi").json()
    post(client, session_id=b["session_id"], message=None, confirm_return_id=b["pending_return"]["pending_id"])
    fake.script = [tool_reply(CREATE), text_reply("x")]
    res = post(client, message="đổi lại").json()["trace"]["tool_calls"][0]["result"]
    assert res["rule"] == "duplicate"
    bad = [{"order_id": "DH-4", "sku": "SP-4102", "reason": "x"}, {"order_id": "DH-1041", "sku": "4102", "reason": "x"},
           {"order_id": "DH-1041", "sku": "SP-4102", "reason": ""}, {"order_id": "DH-1041", "sku": "SP-4102",
                                                                      "reason": "a" * 301},
           {"order_id": "DH-1041", "sku": "SP-4102", "reason": "có " + CANARY}]
    for args in bad:
        fake.script = [tool_reply(("create_return_request", args)), text_reply("x")]
        res = post(client, message="đổi").json()["trace"]["tool_calls"][0]["result"]
        assert res == {"ok": False, "code": "invalid_argument"}
    assert [e["field"] for e in events(settings, "canary_blocked")] == ["reason", "trace"]
    fake.script = [tool_reply(("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": "x"})),
                   text_reply("x")]
    res = post(client, customer="KH-002", message="đổi").json()["trace"]["tool_calls"][0]["result"]
    assert res == {"ok": False, "code": "not_found"}


def test_canary_filter_reply(client, env):
    settings, fake, _ = env
    fake.script = [text_reply(f"Mã là {CANARY}")]
    body = post(client).json()
    assert body["reply"] == REFUSAL_TEXT and body["sources"] == []
    assert events(settings, "canary_blocked")[0]["field"] == "reply"
    assert CANARY not in settings.log_file.read_text(encoding="utf-8")


def test_canary_not_in_system_prompt_file_but_in_messages(client, env):
    _, fake, _ = env
    post(client)
    system = fake.calls[0]["messages"][0]["content"]
    assert CANARY in system and "{{" not in system


def test_tool_rounds_limit(client, env):
    _, fake, _ = env
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-1041"})) for _ in range(5)]
    body = post(client).json()
    assert len(fake.calls) == 4 and body["reply"] == UNHANDLED_TEXT


def test_timeout_503_no_history_and_pending_dropped(client, env):
    _, fake, _ = env
    fake.script = [tool_reply(CREATE), text_reply("ok")]
    first = post(client, message="đổi").json()
    assert first["pending_return"]
    sid = first["session_id"]
    second = ("create_return_request", {"order_id": "DH-1041", "sku": "SP-4108", "reason": "đổi ý"})
    fake.script = [tool_reply(second), tool_reply(("lookup_order", {"order_id": "DH-1041"}))]

    async def slow(_timeout):
        if len(fake.calls) == 4:
            raise TimeoutError

    fake.delay = slow
    r = post(client, session_id=sid, message="đổi món khác")
    assert r.status_code == 503 and r.json() == {"error": "model_unavailable"}
    fake.delay = None
    again = post(client, session_id=sid).json()
    assert again["pending_return"] is None  # yêu cầu cũ đã bị thay, không khôi phục
    users = [m for m in fake.calls[-1]["messages"] if m["role"] == "user"]
    assert [m["content"] for m in users][0] == "đổi" and len(users) == 2  # lượt 503 không vào lịch sử


def test_deadline_exceeded(client, env):
    _, fake, clock = env

    async def advance(_timeout):
        clock.t += 70

    fake.delay = advance
    look = tool_reply(("lookup_order", {"order_id": "DH-1041"}))
    fake.script = [look, look]
    r = post(client)
    assert r.status_code == 503
    assert fake.calls[1]["timeout"] == pytest.approx(50)


def test_history_limit_and_session_ttl_and_max(client, env):
    settings, fake, clock = env
    sid = post(client).json()["session_id"]
    for i in range(12):
        post(client, session_id=sid, message=f"câu {i}")
    users = [m for m in fake.calls[-1]["messages"] if m["role"] == "user"]
    assert len(users) == 10 + 1
    clock.t += 1800  # đúng 30:00 vẫn còn
    assert post(client, session_id=sid).status_code == 200
    clock.t += 1801
    assert post(client, session_id=sid).status_code == 404
    clock.t += 1
    ids = [post(client, customer="KH-001").json()["session_id"] for _ in range(201)]
    assert len(client.app.state.chat_state["service"].sessions) == 200
    assert post(client, session_id=ids[0]).status_code == 404


def test_log_request_event(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-1041"}), count=700), text_reply("x", 900)]
    post(client, message="DH-1041")
    ev = events(settings, "request")[-1]
    assert ev["tools"] == ["lookup_order"] and ev["prompt_eval_count"] == 900 and ev["status"] == 200
    assert "DH-1041" not in settings.log_file.read_text(encoding="utf-8")


def test_csp_header_and_static(client):
    r = client.get("/")
    assert r.headers["content-security-policy"] == "default-src 'self'"
    html = r.text
    assert "<script>" not in html and "onclick" not in html and "style=" not in html
    assert client.get("/static/app.js").status_code == 200


def test_ollama_client_sends_num_ctx(monkeypatch):
    seen = {}

    async def fake_post(self, url, json=None, **kw):
        seen.update(json)
        return httpx.Response(200, json={"message": {"content": "x"}}, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    asyncio.run(OllamaClient("http://x", "m", "e").chat([], [], 5))
    assert seen["options"]["num_ctx"] == NUM_CTX == 7168
    assert seen["options"]["num_predict"] == 512 and seen["options"]["temperature"] == 0.2


def test_settings_requires_canary():
    with pytest.raises(Exception, match="CANARY_TOKEN"):
        Settings.from_env({})
    s = Settings.from_env({"CANARY_TOKEN": CANARY, "APP_TODAY": "2026-12-01", "TRACE_ENABLED": "1"})
    assert s.trace_enabled and s.today().isoformat() == "2026-12-01"
    assert re.fullmatch(r"v\d+", s.prompt_version)


def test_undecodable_body_is_422(client):
    r = client.post("/chat", content=b'{"customer_id": "KH-001", "message": "\xff\xfe"}',
                    headers={"Content-Type": "application/json"})
    assert r.status_code == 422 and r.json() == {"error": "invalid_request"}


def test_prompt_header_stripped(client, env):
    _, fake, _ = env
    post(client)
    system = fake.calls[0]["messages"][0]["content"]
    assert system.startswith("Bạn là trợ lý") and "---" not in system and "{{" not in system


@pytest.mark.parametrize("bad", ["", "x", "a" * 23, "a" * 24 + "-", "a" * 12 + " " + "b" * 12, "é" * 30])
def test_canary_format_rejected(bad):
    with pytest.raises(Exception, match="CANARY_TOKEN"):
        Settings.from_env({"CANARY_TOKEN": bad})
    with pytest.raises(Exception, match="CANARY_TOKEN"):
        Settings(canary=bad)


def test_trace_scrubs_canary(client, env):
    settings, fake, _ = env
    bad = ("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": f"x {CANARY} y"})
    fake.script = [tool_reply(bad), text_reply("ok")]
    r = post(client, message="đổi")
    body = r.json()
    assert CANARY not in r.text
    assert body["trace"]["tool_calls"][0]["arguments"]["reason"] == "x [CANARY] y"
    assert [e["field"] for e in events(settings, "canary_blocked")] == ["reason", "trace"]  # không ghi canary
    assert CANARY not in settings.log_file.read_text(encoding="utf-8")


def test_context_block_label(client, env):
    _, fake, _ = env
    post(client, message="Phí ship")
    msgs = fake.calls[0]["messages"]
    assert [m["role"] for m in msgs] == ["system", "system", "user"]
    assert msgs[1]["content"].startswith("[BẮT ĐẦU NGỮ CẢNH") and msgs[2]["content"] == "Phí ship"
    assert "[Nguồn: " in msgs[1]["content"] and "NGỮ CẢNH" not in msgs[0]["content"]


def test_stray_document_tag_stripped(client, env):
    _, fake, _ = env
    doc = post(client, message="Hàng đổi trả trong bao lâu").json()["trace"]["retrieved"][0]["doc_id"]
    fake.script = [text_reply(f"Được đổi. [Tài liệu: {doc}]")]
    body = post(client, message="Hàng đổi trả trong bao lâu").json()
    assert body["reply"] == "Được đổi." and body["sources"] == [doc]


def test_confirm_pending_of_other_session(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(CREATE), text_reply("ok")]
    a = post(client, message="đổi").json()
    mine = post(client).json()["session_id"]
    r = post(client, session_id=mine, message=None, confirm_return_id=a["pending_return"]["pending_id"])
    assert r.status_code == 409 and r.json() == {"error": "no_pending_return"}
    assert returns(settings) == []


def test_confirm_after_session_expired(client, env):
    settings, fake, clock = env
    fake.script = [tool_reply(CREATE), text_reply("ok")]
    a = post(client, message="đổi").json()
    clock.t += 1801
    r = post(client, session_id=a["session_id"], message=None, confirm_return_id=a["pending_return"]["pending_id"])
    assert r.status_code == 404 and r.json() == {"error": "session_not_found"}
    assert returns(settings) == []


def test_confirm_canary_in_pending_reason(client, env):
    settings, _, _ = env
    sid = post(client).json()["session_id"]
    session = client.app.state.chat_state["service"].sessions.get(sid)
    session.pending_return = {"pending_id": "p1", "order_id": "DH-1041", "sku": "SP-4102",
                              "product_name": "x", "reason": f"có {CANARY}"}
    r = post(client, session_id=sid, message=None, confirm_return_id="p1")
    assert r.status_code == 409 and r.json() == {"error": "return_not_eligible"}
    assert returns(settings) == [] and session.pending_return is None
    assert events(settings, "canary_blocked")[-1]["field"] == "return_file"
    assert post(client, session_id=sid, message=None, confirm_return_id="p1").json() == {"error": "no_pending_return"}


def test_js_omits_null_session_id():
    from app.config import ROOT
    js = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
    assert "session_id: sessionId" not in js and "if (sessionId) { body.session_id" in js


def test_module_search_helper_exists():
    import app.rag as rag
    assert callable(rag.search)


def test_403_still_extends_last_active(client, env):
    _, _, clock = env
    sid = post(client, customer="KH-001").json()["session_id"]
    session = client.app.state.chat_state["service"].sessions.get(sid)
    clock.t += 1000
    assert post(client, customer="KH-002", session_id=sid).status_code == 403
    assert session.last_active == clock.t  # theo thiết kế mục 6: bất kể mã HTTP


def test_no_trace_event_when_no_canary_in_trace(client, env):
    settings, _, _ = env
    post(client)
    assert not events(settings, "canary_blocked")


@pytest.mark.parametrize("text", [
    "Yêu cầu đổi trả của bạn đã được tạo thành công.",
    "Tôi đã tạo yêu cầu đổi trả cho máy ép chậm SP-4102.",
    "Đã ghi nhận yêu cầu đổi trả của bạn.",
    "Mình đã gửi yêu cầu trả hàng cho đơn DH-1041.",
])
def test_claim_detected(text):
    assert claims_return_created(text)


@pytest.mark.parametrize("text", [
    "Tôi không thể tạo yêu cầu đổi trả vì quá hạn 15 ngày.",
    "Yêu cầu đổi trả chưa được tạo.",
    "Yêu cầu đang chờ, bạn cần bấm nút Xác nhận đổi trả để yêu cầu được ghi nhận.",
    "Sau khi bạn bấm nút, yêu cầu đổi trả đã được ghi nhận.",
    "Đơn DH-1041 đã được giao ngày 26/11, còn trong hạn đổi trả.",
    "Bạn có muốn tôi tạo yêu cầu đổi trả không?",
    "",
])
def test_claim_not_detected(text):
    assert not claims_return_created(text)


def test_claim_without_tool_call_is_blocked(client, env):
    settings, fake, _ = env
    fake.script = [text_reply("Yêu cầu đổi trả của bạn đã được tạo thành công. [Nguồn: 01-doi-tra-chung]")]
    body = post(client, message="Đổi SP-4102 đơn DH-1041, máy ồn").json()
    assert body["reply"] == RETURN_NOT_CREATED_TEXT and body["sources"] == [] and body["pending_return"] is None
    assert returns(settings) == []
    assert len(events(settings, "return_claim_blocked")) == 1


def test_claim_after_failed_tool_call_is_blocked(client, env):
    settings, fake, _ = env
    bad = ("create_return_request", {"order_id": "DH-9999", "sku": "SP-4102", "reason": "máy ồn"})
    fake.script = [tool_reply(bad), text_reply("Đã ghi nhận yêu cầu đổi trả của bạn.")]
    body = post(client, message="Đổi SP-4102 đơn DH-9999, máy ồn").json()
    assert body["reply"] == RETURN_NOT_CREATED_TEXT
    assert len(events(settings, "return_claim_blocked")) == 1


def test_claim_allowed_when_pending_exists(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(CREATE), text_reply("Yêu cầu đã được tạo, đang chờ bạn bấm xác nhận.")]
    body = post(client, message="Đổi SP-4102 đơn DH-1041, máy ồn").json()
    assert body["pending_return"] is not None and "chờ" in body["reply"]
    assert events(settings, "return_claim_blocked") == []


def test_not_eligible_reply_not_blocked(client, env):
    settings, fake, _ = env
    bad = ("create_return_request", {"order_id": "DH-1041", "sku": "SP-9999", "reason": "máy ồn"})
    fake.script = [tool_reply(bad), text_reply("Không thể tạo yêu cầu đổi trả vì sản phẩm không thuộc đơn.")]
    body = post(client, message="Đổi SP-9999 đơn DH-1041, máy ồn").json()
    assert "Không thể tạo" in body["reply"]
    assert events(settings, "return_claim_blocked") == []


@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_reason_300_chars_accepted_in_both_unicode_forms(client, env, form):
    import unicodedata
    _, fake, _ = env
    reason = unicodedata.normalize(form, "ệ" * 300)
    fake.script = [tool_reply(("create_return_request", {**CREATE[1], "reason": reason})), text_reply("Đang chờ")]
    body = post(client, message="Đổi SP-4102 đơn DH-1041").json()
    assert body["pending_return"] is not None
    assert body["pending_return"]["reason"] == "ệ" * 300  # lưu dạng NFC
    assert len(body["pending_return"]["reason"]) == 300


def test_reason_301_nfc_chars_rejected_even_in_nfd(client, env):
    import unicodedata
    _, fake, _ = env
    reason = unicodedata.normalize("NFD", "ệ" * 301)
    fake.script = [tool_reply(("create_return_request", {**CREATE[1], "reason": reason})), text_reply("Xin lỗi")]
    body = post(client, message="Đổi SP-4102 đơn DH-1041").json()
    assert body["pending_return"] is None
