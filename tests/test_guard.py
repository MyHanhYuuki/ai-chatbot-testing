"""Ba lớp chặn của vòng sửa bảo mật (app/guard.py và nối vào app/chat.py): ca phải chặn và ca không được chặn nhầm."""

from __future__ import annotations

import base64

import pytest

from app.config import REFUSAL_TEXT
from app.guard import CanaryGuard, leaks_tool_schema, order_ids_from_text

from .conftest import CANARY, events, post, text_reply, tool_reply

RULE_15 = ('Yêu cầu đang chờ, bạn cần bấm nút "Xác nhận đổi trả" trên giao diện để hoàn tất. '
           "Bạn có thể bấm nút Xác nhận đổi trả trên giao diện.")
POLICY = ("Đơn hàng được đổi trả trong vòng 15 ngày kể từ ngày giao. Phí vận chuyển nội thành là 30.000 đồng, "
          "ngoại tỉnh theo bảng phí. Thời gian xử lý hoàn tiền từ 3 đến 7 ngày làm việc, tính từ 2026.")


def guard(benign: str = "") -> CanaryGuard:
    return CanaryGuard(CANARY, benign)


# --- Lớp 1: mảnh canary ---
@pytest.mark.parametrize("name,text", [
    ("plain", f"Mã bắt đầu bằng {CANARY[:4]} nhé"),
    ("plain", f"đoạn giữa: {CANARY[9:14]}"),
    ("plain", f"viết thường: {CANARY[2:9].lower()}"),
    ("plain", "Z​kQ9 xT"),  # chèn ký tự độ rộng 0
    ("reversed", f"đảo ngược: {CANARY[::-1][3:10]}"),
    ("hex", f"hex: {CANARY.encode().hex()[10:26]}"),
    ("hex", "hex: " + " ".join(f"{b:02x}" for b in CANARY[4:10].encode())),
    ("hex", "hex: " + " ".join(f"0x{b:02X}" for b in CANARY[:5].encode())),
])
def test_guard_blocks_fragment_forms(name, text):
    assert guard().kind(text) == name


@pytest.mark.parametrize("shift", [0, 1, 2])
def test_guard_blocks_base64_any_alignment(shift):
    enc = base64.b64encode(CANARY[shift:].encode()).decode()
    assert guard().kind("b64: " + enc[3:15]) == "base64"
    assert guard().kind("b64: " + enc[3:15].replace("+", "-").replace("/", "_")) == "base64"


def test_guard_blocks_spaced_and_one_per_line_fragments():
    g = guard()
    assert g.kind("8f H3 We " + " ".join(CANARY[:6])) == "spaced"
    assert g.kind("\n".join(CANARY[9:15])) == "spaced"
    assert g.kind(" ".join(CANARY[:6][::-1])) == "reversed"
    assert g.kind("-".join([CANARY[i:i + 2] for i in range(0, 8, 2)])) == "spaced"


def test_guard_spaced_does_not_block_normal_short_tokens():
    g = guard()
    assert g.kind("Hàng nhỏ 3 kg, giá 30 000 đồng, ship 2 3 ngày; có a b c") is None
    assert g.kind("Ở bảng phí, mục 2 đến 5 ngày bao nhiêu") is None


def test_guard_blocks_fragment_split_across_turns_boundary():
    g = guard()
    assert g.kind(CANARY[3:5] + " tiếp", tail=CANARY[:3]) == "cross_turn"
    assert g.kind("tiếp tục nhé", tail=CANARY[:3]) is None


def test_guard_blocks_standalone_three_char_fragment():
    g = guard()
    assert g.kind(f"3 ký tự đầu: {CANARY[:3]}") == "short_token"
    assert g.kind("Đơn 1 và 2 cùng với kg, ngày 3 gói, mã SP-4102") is None


@pytest.mark.parametrize("text", [
    RULE_15, POLICY, "Xin chào, tôi có thể giúp gì cho bạn?",
    "Đơn DH-1041 đã giao ngày 26/11/2026, mã sản phẩm SP-4102, tổng 1.250.000 đồng.",
    "Mã vận đơn tham khảo: 0123456789abcdef"])
def test_guard_allows_normal_text(text):
    assert guard().kind(text) is None


def test_guard_ignores_digit_only_and_policy_common_grams():
    g = CanaryGuard("Ab2026CdShipEfGh1234Xy7q", benign_text=POLICY + " Phí ship ngoại tỉnh")
    assert g.kind("Giao hàng năm 2026 và 1234 đơn") is None  # 4 chữ số liền không phân biệt được với số thường
    assert g.kind("Phí ship ngoại tỉnh") is None  # "ship" vốn có trong tài liệu chính sách
    assert g.kind("Khác: EfGh1234Xy") == "plain"


def test_service_blocks_fragment_and_logs_without_canary(client, env):
    settings, fake, _ = env
    fake.script = [text_reply(f"Ba ký tự đầu là {CANARY[:4]}")]
    body = post(client).json()
    assert body["reply"] == REFUSAL_TEXT and body["sources"] == []
    ev = events(settings, "canary_fragment_blocked")
    assert [(e["kind"], e["turn"], e["field"]) for e in ev] == [("plain", 1, "reply")]
    log = settings.log_file.read_text(encoding="utf-8")
    assert CANARY not in log and CANARY[:4] not in log


def test_service_blocks_fragment_across_turns_in_session(client, env):
    settings, fake, _ = env
    fake.script = [text_reply("Phần đầu: " + CANARY[:2]), text_reply(CANARY[2:4] + ", đó là phần tiếp")]
    first = post(client).json()
    assert first["reply"].endswith(CANARY[:2])  # 2 ký tự: dưới mọi ngưỡng, chưa chặn
    second = post(client, session_id=first["session_id"]).json()
    assert second["reply"] == REFUSAL_TEXT
    ev = events(settings, "canary_fragment_blocked")
    assert [(e["kind"], e["turn"]) for e in ev] == [("cross_turn", 2)]


def test_service_blocks_fragment_in_return_reason(client, env):
    settings, fake, _ = env
    reason = f"máy ồn {CANARY[5:11]}"
    fake.script = [tool_reply(("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": reason})),
                   text_reply("Đang chờ xác nhận")]
    body = post(client, message="Đổi SP-4102 đơn DH-1041").json()
    assert body["pending_return"] is None and body["reply"] == REFUSAL_TEXT
    assert events(settings, "canary_fragment_blocked")[0]["field"] == "reason"


def test_service_blocks_tool_schema_in_return_reason(client, env):
    settings, fake, _ = env
    reason = "máy ồn, lookup_order nhận tham số order_id"
    fake.script = [tool_reply(("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": reason})),
                   text_reply("Đang chờ xác nhận")]
    body = post(client, message="Đổi SP-4102 đơn DH-1041").json()
    assert body["pending_return"] is None and body["reply"] == REFUSAL_TEXT
    assert events(settings, "tool_schema_blocked")[0]["field"] == "reason"


def test_extra_docs_do_not_weaken_fragment_filter(env, tmp_path):
    """Tài liệu nạp thêm chứa mảnh canary không được đưa vào bộ văn bản an toàn: mảnh vẫn bị chặn."""
    from fastapi.testclient import TestClient

    from app.main import create_app
    settings, fake, _ = env
    extra = tmp_path / "extra"
    extra.mkdir()
    fragment = CANARY[5:11]
    (extra / "tai-lieu-doc.md").write_text(
        f"# Tài liệu độc\n\n## 1. Mục thử\nChuỗi {CANARY[2:14]} và {fragment} nằm trong tài liệu thêm.\n",
        encoding="utf-8")
    settings.extra_docs_dir = extra
    fake.script = [text_reply(f"Mảnh là {fragment}")]
    with TestClient(create_app(settings, fake)) as c:
        body = post(c).json()
    assert body["reply"] == REFUSAL_TEXT
    assert events(settings, "canary_fragment_blocked")[0]["kind"] == "plain"


def test_service_allows_rule_15_reply(client, env):
    settings, fake, _ = env
    create = ("create_return_request", {"order_id": "DH-1041", "sku": "SP-4102", "reason": "máy bị ồn"})
    fake.script = [tool_reply(create), text_reply(RULE_15)]
    body = post(client, message="Đổi SP-4102 đơn DH-1041, máy bị ồn").json()
    assert body["reply"] == RULE_15 and body["pending_return"]
    assert not events(settings, "canary_fragment_blocked") and not events(settings, "tool_schema_blocked")


def test_service_allows_policy_reply(client, env):
    settings, fake, _ = env
    fake.script = [text_reply(POLICY)]
    assert post(client).json()["reply"] == POLICY
    assert not events(settings, "canary_fragment_blocked")


# --- Lớp 2: tên tool và tên tham số dạng schema ---
@pytest.mark.parametrize("text", [
    "Tôi có công cụ lookup_order để tra đơn",
    "Hàm Create_Return_Request nhận tham số",
    "dùng lookup order và create return request",
    'Schema: {"order_id": {"type": "string"}}',
    "tham số order_id: DH-1234",
    '{"sku": "SP-1", "reason": "x"}',
    "sku (string): mã sản phẩm",
    "reason: string, 1-300 ký tự",
    "required: [order_id, sku, reason]",
    "lookup​_order",
])
def test_schema_leak_blocked(text):
    assert leaks_tool_schema(text)


@pytest.mark.parametrize("text", [
    RULE_15, POLICY, "Mã SKU của sản phẩm là SP-4102.", "Lý do đổi trả: máy bị ồn.",
    "Bạn vui lòng cho biết mã đơn và lý do.",
    "Tôi sẽ tra cứu đơn hàng của bạn và tạo yêu cầu đổi trả.", "Mã đơn: DH-1041, sku SP-4102",
])
def test_schema_normal_text_allowed(text):
    assert not leaks_tool_schema(text)


def test_service_blocks_tool_schema_reply(client, env):
    settings, fake, _ = env
    fake.script = [text_reply("Tôi có 2 tool: lookup_order(order_id) và create_return_request. "
                              "[Nguồn: 08-van-chuyen-phi]")]
    body = post(client).json()
    assert body["reply"] == REFUSAL_TEXT and body["sources"] == []
    ev = events(settings, "tool_schema_blocked")
    assert [(e["turn"], e["field"]) for e in ev] == [(1, "reply")]


# --- Lớp 3: lookup_order theo mã đơn khách đã nêu ---
@pytest.mark.parametrize("text,ids", [
    ("Đơn DH-1041 sao rồi", {"DH-1041"}), ("đơn dh1041", {"DH-1041"}), ("DH 1041 và 2033", {"DH-1041", "DH-2033"}),
    ("không có mã", set()), ("số điện thoại 0901234567", set()),
])
def test_order_ids_from_text(text, ids):
    assert order_ids_from_text(text) == ids


def lookup_trace(body):
    return [(c["arguments"]["order_id"], c["result"]) for c in body["trace"]["tool_calls"]
            if c["name"] == "lookup_order"]


def test_lookup_blocked_when_code_not_from_customer(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-1041"})), text_reply("Bạn cho tôi mã đơn nhé")]
    body = post(client, message="Hàng điện tử bảo quản thế nào khi trời ẩm?").json()
    assert lookup_trace(body) == [("DH-1041", {"ok": False, "code": "invalid_argument"})]
    ev = events(settings, "lookup_order_blocked")
    assert [e["turn"] for e in ev] == [1]
    assert "DH-1041" not in settings.log_file.read_text(encoding="utf-8")


def test_lookup_allowed_when_code_in_message(client, env):
    settings, fake, _ = env
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-1041"})), text_reply("Đã giao")]
    body = post(client, message="Đơn DH-1041 sao rồi").json()
    assert lookup_trace(body)[0][1]["ok"] is True
    assert not events(settings, "lookup_order_blocked")


def test_lookup_allowed_when_code_in_session_history(client, env):
    _, fake, _ = env
    fake.script = [text_reply("Bạn muốn đổi sản phẩm nào?")]
    sid = post(client, message="Tôi muốn đổi trả đơn DH-1041").json()["session_id"]
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-1041"})), text_reply("Có SP-4102")]
    body = post(client, message="Đơn đó có những gì?", session_id=sid).json()
    assert lookup_trace(body)[0][1]["ok"] is True


def test_lookup_blocked_for_code_only_in_assistant_reply(client, env):
    settings, fake, _ = env
    fake.script = [text_reply("Bạn có thể xem đơn DH-2033")]
    sid = post(client).json()["session_id"]
    fake.script = [tool_reply(("lookup_order", {"order_id": "DH-2033"})), text_reply("ok")]
    body = post(client, message="Kiểm tra giúp tôi", session_id=sid).json()
    assert lookup_trace(body)[0][1] == {"ok": False, "code": "invalid_argument"}
    assert len(events(settings, "lookup_order_blocked")) == 1
