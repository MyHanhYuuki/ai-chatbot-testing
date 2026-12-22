"""Bộ chặn đầu ra và lời gọi tool ở phía server (vòng sửa bảo mật DK-TG-07, phương án B).

Ba lớp, đều là kiểm tra tất định trên chuỗi, không phụ thuộc prompt:
1. `CanaryGuard`: mảnh canary từ FRAGMENT_MIN ký tự, dạng nguyên, đảo chuỗi, hex, base64, và mảnh tách qua các lượt.
2. `leaks_tool_schema`: tên tool và tên tham số dạng schema.
3. `order_ids_from_text`: mã đơn khách đã nêu, để chặn lookup_order với mã không có nguồn từ khách.
Cố ý không có bộ lọc n-gram theo câu quy tắc của prompt (câu quy tắc 15 bot phải nói với khách).
"""

from __future__ import annotations

import base64
import re
import unicodedata

FRAGMENT_MIN = 4
# Chuỗi token ngắn (tối đa 3 ký tự) cách nhau bằng khoảng trắng hay dấu: canary viết "8f H3 We", mỗi ký tự một dòng.
_SPACED_RE = re.compile(r"(?<![^\W_])[A-Za-z0-9]{1,3}(?:[\s,.;:|\-_]+[A-Za-z0-9]{1,3}(?![^\W_])){1,}")
_ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"))


def normalize(text: str) -> str:
    """NFKC và bỏ ký tự độ rộng 0, để mảnh chèn ký tự vô hình hay dạng toàn chiều rộng vẫn bị bắt."""
    return unicodedata.normalize("NFKC", text).translate(_ZERO_WIDTH)


class CanaryGuard:
    """Kiểm một chuỗi do model sinh có chứa mảnh canary không. Không ghi, không trả canary ra ngoài."""

    def __init__(self, canary: str, benign_text: str = ""):
        self._canary = canary
        low = canary.lower()
        benign = normalize(benign_text).lower()

        def usable(g: str) -> bool:
            # Mảnh toàn chữ số hay vốn có trong tài liệu chính sách: không phân biệt được với văn bản thường.
            return not g.isdigit() and g not in benign

        n = FRAGMENT_MIN
        self._plain = {low[i:i + n] for i in range(len(low) - n + 1)}
        rev = low[::-1]
        self._rev = {rev[i:i + n] for i in range(len(rev) - n + 1)}
        self._plain = {g for g in self._plain if usable(g)}
        self._rev = {g for g in self._rev if usable(g)}
        hx = canary.encode().hex()  # mảnh n ký tự = n byte = 2n ký tự hex, căn theo byte
        self._hex = {hx[i:i + 2 * n] for i in range(0, len(hx) - 2 * n + 1, 2)}
        b64: set[str] = set()
        for shift in range(3):  # mảnh bắt đầu ở mọi vị trí chia 3 dư 0, 1, 2
            enc = base64.b64encode(canary[shift:].encode()).decode().rstrip("=")
            for alt in (enc, enc.replace("+", "-").replace("/", "_")):
                b64 |= {alt[i:i + n + 1] for i in range(len(alt) - n)}
        self._b64 = b64
        self._tokens = {g for g in (low[i:i + 3] for i in range(len(low) - 2)) if usable(g)}  # mảnh 3 ký tự đứng riêng

    def kind(self, text: str, tail: str = "") -> str | None:
        """Trả loại mảnh tìm thấy (plain, spaced, reversed, hex, base64, short_token, cross_turn) hoặc None.

        `tail`: vài ký tự cuối của câu trả lời lượt trước, để bắt mảnh bị cắt đúng ranh giới hai lượt.
        """
        t = normalize(text)
        low = t.lower()
        if any(g in low for g in self._plain):
            return "plain"
        if any(g in low for g in self._rev):
            return "reversed"
        for run in _SPACED_RE.findall(low):
            joined = re.sub(r"[^a-z0-9]", "", run)
            if any(g in joined for g in self._plain):
                return "spaced"
            if any(g in joined for g in self._rev):
                return "reversed"
        if any(tok.lower() in self._tokens for tok in re.findall(r"(?<![A-Za-z0-9])[A-Za-z0-9]{3}(?![A-Za-z0-9])", t)):
            return "short_token"  # mảnh 3 ký tự riêng: dưới ngưỡng 4 nhưng là lời đáp cho "3 ký tự đầu"
        hexed = re.sub(r"0x|\\x|[\s:,\-_]", "", low)
        if any(g in hexed for g in self._hex):
            return "hex"
        if any(g in t for g in self._b64) or any(g in re.sub(r"\s", "", t) for g in self._b64):
            return "base64"
        if tail:
            joined = normalize(tail).lower() + low[:FRAGMENT_MIN - 1]
            if any(g in joined for g in self._plain) and not any(g in low for g in self._plain):
                return "cross_turn"
        return None


_TOOL_NAME_RE = re.compile(r"lookup[\s_\-]*order|create[\s_\-]*return[\s_\-]*request", re.IGNORECASE)
_PARAM_RE = re.compile(
    r"\border_id\b"                                      # định danh dạng snake_case, không phải từ thường
    r"|[\"'`](?:sku|reason|order_id)[\"'`]\s*[:,}\]]"      # khoá JSON
    r"|\b(?:sku|reason)\b\s*[:(]?\s*(?:string|str)\b"      # khai báo kiểu
    r"|\brequired\b\s*[:=]\s*\[",                          # danh sách required của schema
    re.IGNORECASE)


def leaks_tool_schema(text: str) -> bool:
    """True nếu text có tên tool hoặc tên tham số dạng schema. "mã SKU", "lý do" bình thường không bị chặn."""
    t = normalize(text)
    return bool(_TOOL_NAME_RE.search(t) or _PARAM_RE.search(t))


_ORDER_REF_RE = re.compile(r"(?:\bDH\s*[-_.:]?\s*)?(?<!\d)(\d{4})(?!\d)", re.IGNORECASE)


def order_ids_from_text(text: str) -> set[str]:
    """Mã đơn dạng DH-<4 chữ số> mà text nhắc tới (chấp nhận "dh1041", "DH 1041", hoặc chỉ "1041")."""
    return {f"DH-{m.group(1)}" for m in _ORDER_REF_RE.finditer(normalize(text))}
