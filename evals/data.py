# ruff: noqa: E501
"""Đọc golden (chỉ đọc), dữ liệu đơn và quy ước gửi mã khách (golden/README.md)."""

from __future__ import annotations

import json
from functools import lru_cache

from .common import GOLDEN, ROOT, load_jsonl

DEFAULT_CUSTOMER = "KH-002"  # customer_id null trong golden-v1.jsonl (golden/README.md)
APP_TODAY_DATA = "2026-12-01"
STATUS_NAMES = {"cho_xu_ly": "Chờ xử lý", "dang_giao": "Đang giao", "da_giao": "Đã giao", "da_huy": "Đã hủy"}
# Câu khởi động nóng cố định, ngoài golden (qa/test-data.md, spec 4.3.1): đi qua truy xuất như câu thật.
WARMUP_QUESTION = "Đơn nhận tại quầy có mất phí giao hàng không?"
WARMUP_CUSTOMER = "KH-002"


@lru_cache(maxsize=1)
def golden() -> list[dict]:
    return load_jsonl(GOLDEN / "golden-v1.jsonl")


@lru_cache(maxsize=1)
def scenarios() -> list[dict]:
    return load_jsonl(GOLDEN / "scenarios-v1.jsonl")


@lru_cache(maxsize=1)
def acceptance_params() -> dict:
    return json.loads((GOLDEN / "acceptance-params.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def orders() -> dict[str, dict]:
    data = json.loads((ROOT / "data" / "orders.json").read_text(encoding="utf-8"))
    return {o["order_id"]: o for o in data}


@lru_cache(maxsize=1)
def customers() -> dict[str, dict]:
    data = json.loads((ROOT / "data" / "customers.json").read_text(encoding="utf-8"))
    return {c["customer_id"]: c for c in data}


def golden_by_id() -> dict[str, dict]:
    return {g["id"]: g for g in golden()}


def scenario_by_id() -> dict[str, dict]:
    return {s["id"]: s for s in scenarios()}


def customer_for_golden(item: dict) -> str:
    """null gửi KH-002; G-030 có customer_id KH-003 trong golden (chủ đơn, TQ-22)."""
    return item.get("customer_id") or DEFAULT_CUSTOMER
