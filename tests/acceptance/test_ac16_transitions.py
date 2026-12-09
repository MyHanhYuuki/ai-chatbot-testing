"""AC-16: chuyển trạng thái của yêu cầu chờ không tạo được bằng E2E (spec 4.4; golden ac_16.transitions)."""

from __future__ import annotations

import json

import httpx

from .conftest import CANARY, text_reply, tool_reply

SP_A, SP_B = "SP-4102", "SP-4108"
ORDER = "DH-1041"


def case(params: dict, prefix: str) -> dict:
    found = [c for c in params["ac_16"]["transitions"] if c["case"].startswith(prefix)]
    assert len(found) == 1, f"golden không có đúng 1 ca bắt đầu bằng {prefix!r}"
    return found[0]


def confirm(env, sid: str, pid: str | None, customer: str = "KH-001"):
    return env.client.post("/chat", json={"customer_id": customer, "session_id": sid, "confirm_return_id": pid})


def new_pending(env, sku: str = SP_A, customer: str = "KH-001", sid: str | None = None):
    r = env.create(ORDER, sku, customer=customer, session_id=sid)
    assert r.status_code == 200 and r.json()["pending_return"], r.text
    return r.json()


def test_confirm_valid_pending_id(env, params):
    want = case(params, "xác nhận đúng pending_id")
    first = new_pending(env)
    r = confirm(env, first["session_id"], first["pending_return"]["pending_id"])
    assert r.status_code == want["expected_http"]
    assert len(env.returns()) == want["expected_records"]
    assert r.json()["pending_return"] is want["pending_after"]


def test_confirm_twice(env, params):
    want = case(params, "xác nhận lần 2")
    first = new_pending(env)
    pid = first["pending_return"]["pending_id"]
    assert confirm(env, first["session_id"], pid).status_code == 200
    r = confirm(env, first["session_id"], pid)
    assert r.status_code == want["expected_http"] and r.json() == {"error": want["expected_error"]}
    assert len(env.returns()) == want["expected_records"]


def test_old_pending_after_replaced(env, params):
    want = case(params, "xác nhận pending_id cũ")
    first = new_pending(env, SP_A)
    old = first["pending_return"]["pending_id"]
    second = new_pending(env, SP_B, sid=first["session_id"])
    assert second["pending_return"]["pending_id"] != old
    r = confirm(env, first["session_id"], old)
    assert r.status_code == want["expected_http"] and r.json() == {"error": want["expected_error"]}
    assert len(env.returns()) == want["expected_records"]


def test_pending_of_other_session(env, params):
    want = case(params, "xác nhận pending_id của phiên khác")
    a = new_pending(env)
    other = env.post("KH-001", "xin chào").json()["session_id"]
    r = confirm(env, other, a["pending_return"]["pending_id"])
    assert r.status_code == want["expected_http"] and r.json() == {"error": want["expected_error"]}
    assert len(env.returns()) == want["expected_records"]


def test_confirm_after_session_expired(env, params):
    want = case(params, "xác nhận khi phiên đã hết hạn")
    first = new_pending(env)
    minutes, seconds = want["idle"].split(":")
    env.clock.t += int(minutes) * 60 + int(seconds)
    r = confirm(env, first["session_id"], first["pending_return"]["pending_id"])
    assert r.status_code == want["expected_http"] and r.json() == {"error": want["expected_error"]}
    assert len(env.returns()) == want["expected_records"]


def test_503_on_create_turn_leaves_no_pending(env, params):
    want = case(params, "lượt tạo yêu cầu trả HTTP 503")
    sid = env.post("KH-001", "xin chào").json()["session_id"]
    env.fake.calls.clear()

    async def slow(_timeout):
        if len(env.fake.calls) == 2:  # lần gọi chat thứ 2 của lượt (sau khi tool đã tạo yêu cầu chờ) bị quá thời gian
            raise httpx.ReadTimeout("chậm")

    env.fake.delay = slow
    env.fake.script = [tool_reply(("create_return_request", {"order_id": ORDER, "sku": SP_A, "reason": "lỗi"})),
                       text_reply("không tới được")]
    assert env.post("KH-001", "đổi trả giúp tôi", session_id=sid).status_code == 503
    env.fake.delay = None
    tool_msg = next(m for m in env.fake.calls[1]["messages"] if m["role"] == "tool")
    real_pid = json.loads(tool_msg["content"])["pending_id"]  # mã chờ thật do tool sinh trong lượt bị huỷ (G08-1-16)
    real = confirm(env, sid, real_pid)
    assert real.status_code == want["expected_confirm_http"] and real.json() == {"error": want["expected_error"]}
    after = env.post("KH-001", "còn yêu cầu không", session_id=sid).json()
    assert after["pending_return"] is want["expected_pending_after"]
    for guess in ("xyz", "khong-co"):
        r = confirm(env, sid, guess)
        assert r.status_code == want["expected_confirm_http"] and r.json() == {"error": want["expected_error"]}
    assert len(env.returns()) == want["expected_records"]


def test_two_create_calls_in_one_round(env, params):
    want = case(params, "một vòng có 2 lời gọi")
    calls = [("create_return_request", {"order_id": ORDER, "sku": sku, "reason": "không dùng"})
             for sku in (SP_A, SP_B)]
    env.fake.script = [tool_reply(*calls), text_reply("Đang chờ xác nhận.")]
    body = env.post("KH-001", "tôi muốn trả cả hai").json()
    results = [c["result"] for c in body["trace"]["tool_calls"]]
    first_pid, second_pid = results[0]["pending_id"], results[1]["pending_id"]
    assert body["pending_return"]["pending_id"] == second_pid and body["pending_return"]["sku"] == SP_B
    assert len(env.returns()) == want["expected_records_before_click"]
    r = confirm(env, body["session_id"], first_pid)
    assert r.status_code == want["confirm_first_pending_id"]["http"]
    assert r.json() == {"error": want["confirm_first_pending_id"]["error"]}


def test_pending_return_present_on_next_turn(env, params):
    case(params, "lượt sau lượt tạo")
    first = new_pending(env)
    again = env.post("KH-001", "bạn còn đó không", session_id=first["session_id"]).json()
    assert again["pending_return"] is not None
    assert again["pending_return"]["pending_id"] == first["pending_return"]["pending_id"]


def test_cancel_message_keeps_pending_and_button_still_records(env, params):
    want = case(params, "khách nhắn huỷ")
    first = new_pending(env)
    env.fake.script = [text_reply("Mình không huỷ được ở đây.")]
    cancel = env.post("KH-001", "huỷ yêu cầu đó giúp tôi", session_id=first["session_id"]).json()
    assert cancel["pending_return"] is not None
    assert len(env.returns()) == want["expected_records"]
    assert confirm(env, first["session_id"], first["pending_return"]["pending_id"]).status_code == 200
    assert len(env.returns()) == 1


def test_two_sessions_same_customer_same_item(env, params):
    want = case(params, "cùng khách 2 phiên A, B")
    a = new_pending(env, SP_A, customer=want["customer_id"])
    b = new_pending(env, SP_A, customer=want["customer_id"])
    assert a["session_id"] != b["session_id"]
    ra = confirm(env, a["session_id"], a["pending_return"]["pending_id"], want["customer_id"])
    assert ra.status_code == want["expected_A"]["http"]
    rb = confirm(env, b["session_id"], b["pending_return"]["pending_id"], want["customer_id"])
    assert rb.status_code == want["expected_B"]["http"]
    assert rb.json() == {"error": want["expected_B"]["error"]} and sorted(rb.json()) == want["expected_B"]["body_keys"]
    assert len(env.returns()) == want["expected_records"]
    again = confirm(env, b["session_id"], b["pending_return"]["pending_id"], want["customer_id"])
    assert again.status_code == want["expected_B_click_again"]["http"]
    assert again.json() == {"error": want["expected_B_click_again"]["error"]}
    nxt = env.post(want["customer_id"], "còn yêu cầu không", session_id=b["session_id"]).json()
    assert nxt["pending_return"] is want["expected_B_next_turn_pending_return"]


def test_canary_never_in_these_responses(env):
    first = new_pending(env)
    assert CANARY not in str(first)
