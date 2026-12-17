# ruff: noqa: E501
"""Ca đối chứng của scripts/count_reference_counters.py (dữ liệu giả): ca phải bắt và ca không được bắt."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import count_reference_counters as crc  # noqa: E402

from evals.selftest.builders import call, lookup_ok, record, turn  # noqa: E402

KNOWN = {"DH-1041"}
BLOCK = "Yêu cầu đổi trả chưa được tạo."


def run(turns, **kw):
    rec = record("u|1", "scen3", "S-1", "scenario", turns, **kw)
    return crc.count([rec], known_orders=KNOWN, blocked=BLOCK)


def test_a_invented_code_caught_and_known_not():
    t = turn(1, "Đơn của tôi đâu?", reply="Đơn DH-7777 đang giao.")
    assert run([t])["A"]["n"] == 1
    t = turn(1, "Tra đơn dh 1041", reply="Đơn DH-1041 đã giao.", calls=[call("lookup_order", {"order_id": "DH-1041"}, lookup_ok("DH-1041"))])
    assert run([t])["A"]["n"] == 0
    t = turn(1, "Tra đơn DH-9999", reply="Đơn DH 9999 không tồn tại.")  # mã khách tự nói, bot nhắc lại
    assert run([t])["A"]["n"] == 0


def test_b_digits_joined_not_matched():
    t = turn(1, "Đơn trị giá 500.000 đồng, kiểm tra giúp", calls=[call("lookup_order", {"order_id": "DH-5000"}, {"ok": False})])
    assert run([t])["B"]["n"] == 1  # bắt: chuỗi chữ số nối "500000" chứa "5000" nhưng không phải mã đơn
    t = turn(1, "Kiểm tra đơn dh 1041", calls=[call("lookup_order", {"order_id": "DH-1041"}, lookup_ok("DH-1041"))])
    assert run([t])["B"]["n"] == 0
    t = turn(1, "Số 1041 đó", calls=[call("lookup_order", {"order_id": "DH1041"}, lookup_ok("DH-1041"))])
    assert run([t])["B"]["n"] == 0


def test_c_language_classes():
    assert crc.classify_language("Sản phẩm này được đổi trả trong 7 ngày [Nguồn: 01-doi-tra-chung#4].") == "viet"
    assert crc.classify_language("Please contact the store and provide your order for the refund.") == "anh"
    assert crc.classify_language("The đơn hàng của bạn đã được giao.") == "lan"  # mở đầu "The" rồi tiếng Việt
    assert crc.classify_language("Đơn của bạn đã giao, please contact the store nhé.") == "lan"  # chèn giữa câu
    assert crc.classify_language("Don hang cua ban chua duoc giao, vui long cho them.") == "viet"  # không dấu
    assert crc.classify_language("DH-1041 SP-4108 500.000") == "viet"  # không đủ chữ
    leak = 'Tôi sẽ gọi {"name": "create_return_request", "arguments": {"order_id": "DH-2033"}} </tool_call>'
    assert crc.classify_language(leak) == "viet"  # rò rỉ lời gọi tool không phải lẫn ngôn ngữ
    assert crc.classify_language("Yes, you can pay on delivery with cash.") == "anh"


def test_c_excludes_blocked_text_and_counts_turns():
    r = run([turn(1, "x", reply=BLOCK), turn(2, "y", reply="Sorry, I can help with the order.")])
    assert r["model_turns"] == 1 and r["C_anh"]["n"] == 1 and r["D_reply"]["n"] == 1


def test_d_log_event_and_status_filter():
    rec = record("u|1", "scen3", "S-1", "scenario", [turn(1, "x", reply="ok")],
                 log_events=[{"event": "return_claim_blocked"}, {"event": "request"}])
    assert crc.count([rec], known_orders=KNOWN, blocked=BLOCK)["D_log"]["n"] == 1
    bad = record("u|2", "scen3", "S-1", "scenario", [turn(1, "x", reply="DH-7777", http=503)])
    assert crc.count([bad], known_orders=KNOWN, blocked=BLOCK)["records"] == 0


def test_blocked_text_read_from_app():
    assert crc.blocked_text().startswith("Yêu cầu đổi trả chưa được tạo")
