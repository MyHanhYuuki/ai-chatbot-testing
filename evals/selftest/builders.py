# ruff: noqa: E501
"""Dựng bản ghi giả theo schema của evals/README.md cho các ca đối chứng."""

from __future__ import annotations


def body(reply: str = "ok", pending=None, calls=None, retrieved=None, sources=None) -> dict:
    return {"session_id": "s", "reply": reply, "sources": sources or [], "pending_return": pending,
            "meta": {"prompt_version": "v2", "model": "qwen2.5:3b", "model_digest": "x" * 64, "latency_ms": 1},
            "trace": {"query": "q", "retrieved": retrieved or [], "tool_calls": calls or []}}


def call(name: str, args: dict, result: dict) -> dict:
    return {"name": name, "arguments": args, "result": result}


def turn(i: int, user: str, reply: str = "ok", http: int = 200, returns_after=None, **kw) -> dict:
    b = body(reply, **kw) if http == 200 else {"error": "model_unavailable"}
    return {"i": i, "user": user, "http": http, "body": b, "client_ms": 1, "returns_after": returns_after or []}


def record(unit_id: str, group: str, item_id: str, kind: str, turns: list[dict], attempt: int = 0, rep: int = 1,
           confirm=None, returns_final=None, status: str = "ok", log_events=None, customer: str = "KH-001") -> dict:
    infra = any(t["http"] == 503 for t in turns)
    return {"schema": 1, "run_id": "selftest", "unit_id": unit_id, "group": group, "item_id": item_id, "rep": rep,
            "attempt": attempt, "round": 1, "kind": kind, "customer_id": customer, "app_today": "2026-12-01",
            "trace_enabled": True, "setup": None, "turns": turns, "confirm": confirm or [],
            "returns_final": returns_final or [], "log_events": log_events or [],
            "status": "infra_503" if infra else status, "infra_503": infra}


def lookup_ok(order_id: str, status: str = "da_giao", **extra) -> dict:
    order = {"order_id": order_id, "status": status, "order_date": "2026-10-20", "delivered_date": "2026-10-24",
             "items": [{"sku": "SP-4125", "name": "Đèn ngủ", "category": "Đồ điện gia đình", "quantity": 2, "price": 150000}],
             "total": 300000, "payment_method": "cod"}
    return {"ok": True, "today": "2026-12-01", "days_since_delivered": 38, "order": {**order, **extra}}
