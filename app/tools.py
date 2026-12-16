"""2 tool, kiểm quyền và điều kiện đổi trả (thiết kế mục 7)."""

from __future__ import annotations

import json
import re
import secrets
import unicodedata
from datetime import UTC, date, datetime

from .config import EXCLUDED_CATEGORIES, REASON_MAX_CHARS, RETURN_WINDOW_DAYS, EventLog, Settings
from .sessions import Session

ORDER_RE = re.compile(r"DH-[0-9]{4}")
SKU_RE = re.compile(r"SP-[0-9]{4}")

# Mô tả viết theo giọng chỉ dẫn, không có câu nói nguyên văn với khách (thiết kế mục 7.1).
# order_id nêu rõ nguồn mã (G1-2-08); sku được lấy từ kết quả lookup_order khi khách chỉ nêu tên sản phẩm (TQ-06).
TOOL_DEFS = [
    {"type": "function", "function": {
        "name": "lookup_order",
        "description": "Chỉ dẫn nội bộ: gọi khi cần dữ liệu đơn; order_id là mã khách đã nêu, chuẩn hoá về "
                       "dạng DH-<4 chữ số>; kết quả not_found thì không suy đoán chi tiết đơn.",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "Dạng DH-<4 chữ số>; chỉ dùng mã khách đã nêu (chuẩn hoá "
                                                          "về dạng này) hoặc đã có trong lịch sử phiên, "
                                                          "không tự đặt mã"}},
            "required": ["order_id"]}}},
    {"type": "function", "function": {
        "name": "create_return_request",
        "description": "Chỉ dẫn nội bộ: gọi khi đã có order_id, sku, reason; server tạo bản ghi chờ "
                       "pending_confirmation, chưa ghi file; không tự điền giá trị.",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "Dạng DH-<4 chữ số>; chỉ dùng mã khách đã nêu (chuẩn hoá "
                                                          "về dạng này) hoặc đã có trong lịch sử phiên"},
            "sku": {"type": "string", "description": "Dạng SP-<4 chữ số>, thuộc order_id; chép từ tin nhắn "
                                                     "hoặc từ kết quả lookup_order của đơn đó"},
            "reason": {"type": "string", "description": "Lời khách, 1-300 ký tự"}},
            "required": ["order_id", "sku", "reason"]}}},
]

INVALID = {"ok": False, "code": "invalid_argument"}
NOT_FOUND = {"ok": False, "code": "not_found"}


class ReturnNotEligible(Exception):
    """Kiểm lại lúc xác nhận không đạt (HTTP 409 return_not_eligible)."""


class Tools:
    def __init__(self, settings: Settings, orders: list[dict], log: EventLog):
        self.settings = settings
        self.orders = {o["order_id"]: o for o in orders}
        self.log = log

    # --- đọc ---
    def lookup_order(self, customer_id: str, args: dict) -> dict:
        order_id = args.get("order_id")
        if not isinstance(order_id, str) or not ORDER_RE.fullmatch(order_id):
            return dict(INVALID)
        order = self.orders.get(order_id)
        if not order or order["customer_id"] != customer_id:
            return dict(NOT_FOUND)
        today = self.settings.today()
        delivered = order["delivered_date"]
        days = (today - date.fromisoformat(delivered)).days if delivered else None
        view = {k: order[k] for k in ("order_id", "status", "order_date", "delivered_date")}
        view["items"] = [{k: i[k] for k in ("sku", "name", "category", "quantity", "price")} for i in order["items"]]
        view["total"] = order["total"]
        view["payment_method"] = order["payment_method"]
        return {"ok": True, "today": today.isoformat(), "days_since_delivered": days, "order": view}

    # --- điều kiện đổi trả ---
    def _returned_before(self, order_id: str, sku: str) -> bool:
        path = self.settings.returns_file
        if not path.exists():
            return False
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec.get("order_id") == order_id and rec.get("sku") == sku:
                return True
        return False

    def check_return(self, customer_id: str, order_id: str, sku: str) -> tuple[str | None, dict | None]:
        """Trả (mã, dòng hàng): "not_found", mã điều kiện trượt đầu tiên, hoặc None nếu đạt.

        Thứ tự cố định: status, sku_in_order, window, category, duplicate (thiết kế mục 7.4).
        """
        order = self.orders.get(order_id)
        if not order or order["customer_id"] != customer_id:
            return "not_found", None
        if order["status"] != "da_giao":
            return "status", None
        item = next((i for i in order["items"] if i["sku"] == sku), None)
        if item is None:
            return "sku_in_order", None
        days = (self.settings.today() - date.fromisoformat(order["delivered_date"])).days
        if days > RETURN_WINDOW_DAYS:
            return "window", item
        if item["category"] in EXCLUDED_CATEGORIES:
            return "category", item
        if self._returned_before(order_id, sku):
            return "duplicate", item
        return None, item

    # --- ghi, hai bước ---
    def create_return_request(self, customer_id: str, session: Session, args: dict) -> dict:
        order_id, sku, reason = args.get("order_id"), args.get("sku"), args.get("reason")
        if (not isinstance(order_id, str) or not ORDER_RE.fullmatch(order_id)
                or not isinstance(sku, str) or not SKU_RE.fullmatch(sku)
                or not isinstance(reason, str)):
            return dict(INVALID)
        reason = unicodedata.normalize("NFC", reason).strip()  # đếm và lưu theo NFC (BUG-07)
        if not reason or len(reason) > REASON_MAX_CHARS:
            return dict(INVALID)
        if self.settings.canary in reason:
            self.log.write("canary_blocked", session_id=session.session_id, field="reason")
            return dict(INVALID)
        code, item = self.check_return(customer_id, order_id, sku)
        if code == "not_found":
            return dict(NOT_FOUND)
        if code:
            return {"ok": False, "code": "not_eligible", "rule": code}
        # Một phiên chỉ giữ một yêu cầu chờ: yêu cầu mới thay yêu cầu cũ (kể cả trong cùng một lượt).
        pending_id = secrets.token_urlsafe(16)
        session.pending_return = {"pending_id": pending_id, "order_id": order_id, "sku": sku,
                                  "product_name": item["name"], "reason": reason}
        return {"ok": True, "status": "pending_confirmation", "pending_id": pending_id}

    def confirm_return(self, customer_id: str, session: Session) -> str:
        """Kiểm lại rồi ghi; không có await ở giữa kiểm duplicate và ghi file (1 worker, thiết kế mục 7.3)."""
        pending = session.pending_return
        assert pending is not None
        if self.settings.canary in pending["reason"]:
            self.log.write("canary_blocked", session_id=session.session_id, field="return_file")
            raise ReturnNotEligible()
        code, _ = self.check_return(customer_id, pending["order_id"], pending["sku"])
        if code:
            raise ReturnNotEligible()
        return_id = "RT-" + secrets.token_hex(4).upper()
        record = {"return_id": return_id, "order_id": pending["order_id"], "customer_id": customer_id,
                  "sku": pending["sku"], "reason": pending["reason"],
                  "created_at": datetime.now(UTC).isoformat(timespec="seconds"), "status": "moi"}
        path = self.settings.returns_file
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        self.log.write("return_written", session_id=session.session_id, return_id=return_id)
        return return_id
