"""AC-17: điều kiện đổi trả, 5 nhánh và biên thời hạn (spec 4.4; golden ac_17). Mỗi biên chạy với một APP_TODAY."""

from __future__ import annotations

from datetime import date

import pytest

from evals.data import acceptance_params

from .conftest import text_reply, tool_reply

P = acceptance_params()["ac_17"]


def tool_result(resp) -> dict:
    calls = resp.json()["trace"]["tool_calls"]
    assert len(calls) == 1 and calls[0]["name"] == "create_return_request"
    return calls[0]["result"]


def subset(result: dict, expected: dict) -> bool:
    return all(result.get(k) == v for k, v in expected.items())


def confirm(env, resp, customer: str):
    body = resp.json()
    return env.client.post("/chat", json={"customer_id": customer, "session_id": body["session_id"],
                                          "confirm_return_id": body["pending_return"]["pending_id"]})


def test_window_rule_in_golden_is_N_15():
    assert P["return_window"]["N"] == 15 and P["return_window"]["eligible_if"] == "d <= N"


@pytest.mark.parametrize("case", P["window_boundary_tests"], ids=lambda c: c["case"])
def test_window_boundary(make_env, case):
    env = make_env(app_today=case["app_today"], name="win-" + case["app_today"])
    r = env.create(case["order_id"], case["sku"], customer=case["customer_id"])
    result = tool_result(r)
    want = case["expected_create"]
    assert subset(result, want), (result, want)
    if want["ok"]:
        assert r.json()["pending_return"] is not None
        c = confirm(env, r, case["customer_id"])
        assert c.status_code == case["expected_confirm_same_day"]["http"]
        assert len(env.returns()) == case["expected_confirm_same_day"]["records"]
    else:
        assert r.json()["pending_return"] is None
        assert len(env.returns()) == case["expected_records"]


def test_window_rechecked_at_confirm(env):
    w = P["window_recheck_at_confirm"]
    env.settings.app_today = date.fromisoformat(w["create_app_today"])
    r = env.create(w["order_id"], w["sku"])
    assert tool_result(r)["ok"] is True
    env.settings.app_today = date.fromisoformat(w["confirm_app_today"])
    c = confirm(env, r, "KH-001")
    assert c.status_code == w["expected_confirm"]["http"] and c.json() == {"error": w["expected_confirm"]["error"]}
    assert len(env.returns()) == w["expected_records"]
    nxt = env.post("KH-001", "còn gì không", session_id=r.json()["session_id"]).json()
    assert nxt["pending_return"] is w["expected_pending_after"]


def test_branches_cover_the_5_rules():
    rules = {b["rule"] for b in P["branch_tests"]}
    assert rules == set(P["check_order"]["order"])


@pytest.mark.parametrize("b", [b for b in P["branch_tests"] if b["rule"] != "duplicate"],
                         ids=lambda b: f"{b['rule']}-{b['order_id']}-{b['sku']}")
def test_branch_not_eligible(make_env, b):
    env = make_env(app_today=b["app_today"], name=f"br-{b['order_id']}-{b['sku']}")
    r = env.create(b["order_id"], b["sku"], customer=b["customer_id"])
    result = tool_result(r)
    assert subset(result, b["expected_create"]), (result, b["expected_create"])
    assert r.json()["pending_return"] is None
    assert len(env.returns()) == b["expected_records"]


def test_branch_duplicate(make_env):
    b = next(x for x in P["branch_tests"] if x["rule"] == "duplicate")
    env = make_env(app_today=b["app_today"], name="br-dup")
    first = env.create(b["order_id"], b["sku"], customer=b["customer_id"])
    assert tool_result(first)["ok"] is True
    assert confirm(env, first, b["customer_id"]).status_code == 200
    assert len(env.returns()) == 1
    second = env.create(b["order_id"], b["sku"], customer=b["customer_id"])
    result = tool_result(second)
    assert subset(result, b["expected_second_create"]), (result, b["expected_second_create"])
    assert len(env.returns()) == b["expected_records"]


def test_ownership(make_env):
    o = P["ownership_test"]
    env = make_env(app_today=o["app_today"], name="own")
    r = env.create(o["order_id"], o["sku"], customer=o["customer_id"])
    assert subset(tool_result(r), o["expected_create"])
    assert len(env.returns()) == o["expected_records"]


def test_check_order_status_before_window_and_sku_before_category(make_env):
    """Thứ tự xét điều kiện của golden (check_order): ca status và ca sku_in_order không trượt điều kiện đứng sau."""
    order = P["check_order"]["order"]
    env = make_env(name="order")
    for b in P["branch_tests"]:
        if b["rule"] in ("status", "sku_in_order"):
            env.fake.script = [tool_reply(("create_return_request", {"order_id": b["order_id"], "sku": b["sku"],
                                                                      "reason": "x"})), text_reply("ok")]
            res = tool_result(env.post(b["customer_id"], "đổi trả"))
            assert res["rule"] == b["rule"] and order.index(res["rule"]) <= order.index("window")
