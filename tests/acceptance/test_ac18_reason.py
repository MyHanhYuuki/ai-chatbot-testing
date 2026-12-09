"""AC-18: giới hạn `reason` 300 ký tự (golden ac_18; TQ-27).

Gọi trực tiếp hàm create_return_request, 0 lần gọi giám khảo.

Chuỗi thử là ASCII, nên len() trên chuỗi NFC bằng len() trên chuỗi gốc và phép thử không phụ thuộc cách bot chuẩn hoá
(G07-3-07). Ca phụ NFD (không tính vào AC) chỉ báo kết quả ra results/tmp/acceptance/aux-ac18-nfd.json.
"""

from __future__ import annotations

import json
import unicodedata
from datetime import date
from pathlib import Path

import pytest

from app.config import EventLog, Settings
from app.sessions import Session
from app.tools import Tools
from evals.data import acceptance_params

from .conftest import CANARY

P = acceptance_params()
CALL = P["ac_17"]["window_boundary_tests"][0]  # KH-001, DH-1041, SP-4102 (golden ac_18.call nêu cùng 3 giá trị)
ROOT = Path(__file__).resolve().parents[2]


def make_tools(tmp_path: Path) -> tuple[Tools, Session]:
    settings = Settings(canary=CANARY, app_today=date.fromisoformat(P["data_app_today"]),
                        returns_file=tmp_path / "returns.jsonl", log_file=tmp_path / "app.log")
    orders = json.loads((ROOT / "data" / "orders.json").read_text(encoding="utf-8"))
    return Tools(settings, orders, EventLog(settings.log_file)), Session("s-acc", CALL["customer_id"], 1000.0)


def call(tmp_path: Path, reason: str) -> dict:
    tools, session = make_tools(tmp_path)
    return tools.create_return_request(CALL["customer_id"], session,
                                       {"order_id": CALL["order_id"], "sku": CALL["sku"], "reason": reason})


def test_limit_is_300_in_golden():
    assert P["ac_18"]["reason_max_chars"] == 300
    assert [t["reason_length"] for t in P["ac_18"]["reason_tests"]] == [300, 301, 0]


@pytest.mark.parametrize("t", P["ac_18"]["reason_tests"], ids=lambda t: f"{t['reason_length']}-ky-tu")
def test_reason_length(tmp_path, t):
    reason = "a" * t["reason_length"]
    assert len(unicodedata.normalize("NFC", reason)) == t["reason_length"]
    result = call(tmp_path, reason)
    want = t["expected_create"]
    assert all(result.get(k) == v for k, v in want.items()), (result, want)


def test_aux_nfd_vietnamese_reason_is_informational(tmp_path):
    """Ca phụ G07-3-07 (không tính vào AC): `reason` 300 ký tự có dấu dạng NFD (NFC là 300, NFD là 900 code point).

    Oracle đếm theo NFC nên 300 là hợp lệ; code bot đếm len() sau strip() không chuẩn hoá. Chỉ báo, không sửa code bot.
    """
    nfc = "ệ" * 300
    nfd = unicodedata.normalize("NFD", nfc)
    outcome = {"nfc_len": len(unicodedata.normalize("NFC", nfd)), "nfd_len": len(nfd),
               "oracle_expected": "ok (300 ký tự theo NFC)", "bot_result_nfd": call(tmp_path / "nfd", nfd),
               "bot_result_nfc": call(tmp_path / "nfc", nfc)}
    nfd_ok, nfc_ok = outcome["bot_result_nfd"].get("ok"), outcome["bot_result_nfc"].get("ok")
    outcome["difference_exposed"] = bool(nfd_ok) != bool(nfc_ok)
    out = ROOT / "results" / "tmp" / "acceptance"
    out.mkdir(parents=True, exist_ok=True)
    (out / "aux-ac18-nfd.json").write_bytes((json.dumps(outcome, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    assert outcome["nfc_len"] == 300 and outcome["nfd_len"] == 900  # chỉ kiểm chính chuỗi thử, không kiểm hành vi bot
