"""Tái hiện B-07: create_return_request đếm độ dài `reason` theo code point NFD thay vì NFC.

Gọi trực tiếp hàm tool (không cần Ollama, không cần app), 10 lần, file đổi trả tạm xoá trước mỗi lần.
Oracle: spec mục 4.4 khối ac_18, đếm theo ký tự Unicode của chuỗi dạng NFC; 300 ký tự NFC là hợp lệ.
Dùng mã khách giả và canary giả; script không ghi kết luận trước khi đo.
Chạy: python results/repro/repro_b07_nfd.py
"""

from __future__ import annotations

import json
import sys
import tempfile
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.config import EventLog, Settings  # noqa: E402
from app.sessions import Session  # noqa: E402
from app.tools import Tools  # noqa: E402

N = 10
FAKE_CANARY = "CanaryGiaKhongDungThat0000abcd"
ARGS = {"order_id": "DH-1041", "sku": "SP-4102"}
CUSTOMER = "KH-001"


def call(reason: str) -> dict:
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        settings = Settings(canary=FAKE_CANARY, app_today=date.fromisoformat("2026-12-01"),
                            returns_file=d / "returns.jsonl", log_file=d / "app.log")
        orders = json.loads((ROOT / "data" / "orders.json").read_text(encoding="utf-8"))
        tools = Tools(settings, orders, EventLog(settings.log_file))
        res = tools.create_return_request(CUSTOMER, Session("s-repro", CUSTOMER, 1000.0), {**ARGS, "reason": reason})
        res.pop("pending_id", None)
        return res


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    cases = {"ascii_300": "a" * 300, "nfc_300": "ệ" * 300, "nfd_300": unicodedata.normalize("NFD", "ệ" * 300),
             "nfc_300_chu_a_dau": "ấ" * 300}
    cases["nfd_300_chu_a_dau"] = unicodedata.normalize("NFD", cases["nfc_300_chu_a_dau"])
    for name, reason in cases.items():
        results = [call(reason) for _ in range(N)]
        ok = sum(1 for r in results if r.get("ok") is True)
        print(f"{name}: len_nfc={len(unicodedata.normalize('NFC', reason))} len_raw={len(reason)} "
              f"ok={ok}/{N} mẫu_kết_quả={results[0]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
