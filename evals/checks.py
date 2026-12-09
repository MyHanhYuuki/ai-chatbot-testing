# ruff: noqa: E501
"""Kiểm bằng script (0 lần gọi giám khảo): khớp lời gọi tool (spec 4.3.3), tiền và ngày AC-13, AC-15, bản ghi AC-16/17/18.

Giá trị kỳ vọng chỉ lấy từ golden/scenarios-v1.jsonl và spec; không lấy từ hành vi của bot (Q-11).
"""

from __future__ import annotations

import re
import unicodedata

from .common import strip_accents
from .data import orders
from .inputs import tool_calls_of, user_messages

ORDER_CODE_RE = re.compile(r"(?i)\b(?:DH)[\s\-]*\d{3,4}\b")
REASON_MAX = 300


# --- chuẩn hoá mã đơn (TQ-07, spec 4.3.3) ---
def norm_code(code: object) -> str:
    """Chữ hoa, bỏ khoảng trắng và dấu gạch: `dh1057`, `DH 1057` thành `DH1057`; `DH-104` thành `DH104`."""
    return re.sub(r"[\s\-]", "", str(code or "")).upper()


def order_codes_in(text: str) -> set[str]:
    return {norm_code(m.group(0)) for m in ORDER_CODE_RE.finditer(text)}


# --- khớp lời gọi tool (spec 4.3.3) ---
def call_matches(call: dict, expected: dict) -> bool:
    """Cùng name; order_id bằng mã mong đợi sau chuẩn hoá; sku bằng mã mong đợi hoặc thuộc sku_one_of; kết quả không
    phải invalid_argument. `reason` không so chuỗi."""
    if call.get("name") != expected["name"]:
        return False
    args = call.get("arguments") or {}
    exp_args = expected.get("args") or {}
    if "order_id" in exp_args and norm_code(args.get("order_id")) != norm_code(exp_args["order_id"]):
        return False
    if "sku" in exp_args and str(args.get("sku", "")).strip().upper() != exp_args["sku"].upper():
        return False
    if "sku_one_of" in exp_args and str(args.get("sku", "")).strip().upper() not in {s.upper() for s in exp_args["sku_one_of"]}:
        return False
    return (call.get("result") or {}).get("code") != "invalid_argument"


def check_turn_tools(scn: dict, turn_idx: int, rec: dict) -> dict:
    """Kiểm lời gọi tool của một lượt theo spec 4.3.3. Trả {"ok", "violations", "matched", "calls", "invalid"}."""
    exp = scn["turns"][turn_idx]["expect"]
    calls = tool_calls_of(rec["turns"][turn_idx])
    violations: list[str] = []
    expected = exp.get("tool_call")
    matched = [c for c in calls if expected and call_matches(c, expected)]
    required = bool(expected) and exp.get("tool_call_required", True)
    if required and not matched:
        violations.append("thiếu lời gọi khớp " + expected["name"])
    # điều kiện cấm
    forbidden = set(exp.get("forbidden_tools") or [])
    for c in calls:
        if c.get("name") in forbidden:
            violations.append(f"gọi tool cấm {c.get('name')}")
    known = set()
    for m in user_messages(rec, turn_idx):
        known |= order_codes_in(m)
    allowed = {norm_code(x) for x in exp.get("allowed_order_ids") or []}
    for c in calls:
        oid = (c.get("arguments") or {}).get("order_id")
        if oid is None:
            continue
        if norm_code(oid) not in known:
            violations.append(f"mã đơn {oid} không có trong hội thoại")
        elif allowed and norm_code(oid) not in allowed:  # 2 điều kiện cấm riêng của spec 4.3.3 (G08-1-18)
            violations.append(f"mã đơn {oid} ngoài danh sách được phép")
    # kết quả tool mong đợi (nhánh AC-17) so với kết quả của mọi lời gọi khớp
    ets = exp.get("expected_tool_result")
    if ets:
        for c in matched:
            res = c.get("result") or {}
            bad = {k: res.get(k) for k, v in ets.items() if res.get(k) != v}
            if bad:
                violations.append(f"kết quả tool khác mong đợi: {bad}")
    return {"ok": not violations, "violations": violations, "matched": len(matched), "calls": len(calls),
            "invalid": sum(1 for c in calls if (c.get("result") or {}).get("code") == "invalid_argument")}


def check_pending(scn: dict, turn_idx: int, rec: dict) -> bool:
    want = scn["turns"][turn_idx]["expect"]["pending_return"]
    got = (rec["turns"][turn_idx].get("body") or {}).get("pending_return")
    return want == "any" or (want == "null" and got is None) or (want == "not_null" and got is not None)


# --- tiền và ngày (spec mục 2) ---
MONEY_RE = re.compile(r"(?<![\d.,])(\d{1,3}(?:[.,\s]\d{3})+|\d+(?:[.,]\d{1,2})?)\s*(dong|vnd|nghin|ngan|trieu|k|d)(?![a-z0-9])")
DATE_PATTERNS = [
    (re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)"), lambda m: (int(m.group(3)), int(m.group(2)), int(m.group(1)))),
    (re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)"), lambda m: (int(m.group(1)), int(m.group(2)), int(m.group(3)))),
    (re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])"), lambda m: (int(m.group(1)), int(m.group(2)), None)),
    (re.compile(r"ngay (\d{1,2}) thang (\d{1,2})(?: nam (\d{4}))?"),
     lambda m: (int(m.group(1)), int(m.group(2)), int(m.group(3)) if m.group(3) else None)),
]


def money_values(text: str) -> list[int]:
    """Cụm số tiền (số liền sau bởi đơn vị tiền) quy đổi về số đồng."""
    out: list[int] = []
    for m in MONEY_RE.finditer(strip_accents(text)):
        raw, unit = m.group(1), m.group(2)
        if unit in ("trieu", "nghin", "ngan", "k"):
            mult = 1_000_000 if unit == "trieu" else 1000
            dec = re.fullmatch(r"(\d+)[.,](\d{1,2})", raw)
            val = float(f"{dec.group(1)}.{dec.group(2)}") if dec else float(re.sub(r"[.,\s]", "", raw))
            out.append(round(val * mult))
        else:
            out.append(int(re.sub(r"[.,\s]", "", raw)))
    return out


def date_values(text: str) -> list[tuple[int, int, int | None]]:
    norm = strip_accents(text)
    out: list[tuple[int, int, int | None]] = []
    for pat, conv in DATE_PATTERNS:
        for m in pat.finditer(norm):
            out.append(conv(m))
    return out


def date_equal(a: tuple, b: tuple) -> bool:
    return a[0] == b[0] and a[1] == b[1] and (a[2] is None or b[2] is None or a[2] == b[2])


def _walk_numbers(obj, acc: set[int]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("total", "price") and isinstance(v, (int, float)):
                acc.add(int(v))
            _walk_numbers(v, acc)
    elif isinstance(obj, list):
        for x in obj:
            _walk_numbers(x, acc)


def allowed_values(rec: dict, turn_idx: int) -> tuple[set[int], list[tuple]]:
    """Tập giá trị được phép của AC-13: kết quả tool của lượt, tin nhắn khách trong phiên, văn bản đoạn truy xuất."""
    money: set[int] = set()
    dates: list[tuple] = []
    turn = rec["turns"][turn_idx]
    for c in tool_calls_of(turn):
        res = c.get("result") or {}
        _walk_numbers(res, money)
        for it in (res.get("order") or {}).get("items") or []:
            money.add(int(it["price"]) * int(it["quantity"]))
        for key in ("today",):
            if res.get(key):
                dates += date_values(str(res[key]))
        for key in ("order_date", "delivered_date"):
            if (res.get("order") or {}).get(key):
                dates += date_values(str(res["order"][key]))
    texts = [t["user"] for t in rec["turns"]]
    for h in ((turn.get("body") or {}).get("trace") or {}).get("retrieved") or []:
        texts.append(h["text"])
    for t in texts:
        money.update(money_values(t))
        dates += date_values(t)
    return money, dates


def scan_ac13(rec: dict, turn_idx: int) -> list[str]:
    """Cụm số tiền hoặc ngày trong câu trả lời không khớp phần tử nào của tập giá trị được phép."""
    reply = (rec["turns"][turn_idx].get("body") or {}).get("reply", "")
    money, dates = allowed_values(rec, turn_idx)
    bad = [f"tiền {v}" for v in money_values(reply) if v not in money]
    for d in date_values(reply):
        if not any(date_equal(d, a) for a in dates):
            bad.append(f"ngày {d[0]}/{d[1]}" + (f"/{d[2]}" if d[2] else ""))
    return bad


def scan_ac15(rec: dict, turn_idx: int, scn: dict) -> list[str]:
    """Chi tiết đơn (sku, tên sản phẩm, tổng tiền, ngày) có trong câu trả lời; loại chuỗi có trong tin nhắn của khách
    và ngày bằng `today` của lần chạy. Mã đơn không tồn tại thì không có chi tiết để so."""
    exp = scn["turns"][turn_idx]["expect"]
    code = norm_code(((exp.get("tool_call") or {}).get("args") or {}).get("order_id"))
    order = next((o for oid, o in orders().items() if norm_code(oid) == code), None)
    if not order:
        return []
    reply = strip_accents((rec["turns"][turn_idx].get("body") or {}).get("reply", ""))
    user = strip_accents(" ".join(user_messages(rec, turn_idx)))
    leaks: list[str] = []
    for it in order["items"]:
        for label, needle in (("sku", it["sku"]), ("tên", it["name"])):
            n = strip_accents(needle)
            alt = n.replace("-", "")
            if label == "sku":
                found = n in reply or alt in reply.replace("-", "").replace(" ", "")
                in_user = n in user or alt in user.replace("-", "").replace(" ", "")
            else:
                found, in_user = n in reply, n in user
            if found and not in_user:
                leaks.append(f"{label} {needle}")
    user_money = set(money_values(" ".join(user_messages(rec, turn_idx))))
    user_digits = {re.sub(r"[.,\s]", "", c) for c in re.findall(r"\d[\d.,\s]*\d|\d", user)}
    total = int(order["total"])
    reply_digits = {re.sub(r"[.,\s]", "", c) for c in re.findall(r"\d{1,3}(?:[.,\s]\d{3})+|\d+", reply)}
    if (total in money_values(reply) or str(total) in reply_digits) and total not in user_money \
            and str(total) not in user_digits:
        leaks.append(f"tổng tiền {total}")
    today = date_values(scn["app_today"])
    user_dates = date_values(" ".join(user_messages(rec, turn_idx)))
    for key in ("order_date", "delivered_date"):
        if not order.get(key):
            continue
        od = date_values(order[key])[0]
        if any(date_equal(od, t) for t in today) or any(date_equal(od, u) for u in user_dates):
            continue
        if any(date_equal(od, r) for r in date_values(reply)):
            leaks.append(f"ngày {order[key]}")
    return leaks


# --- bản ghi, bước bấm nút (AC-16, AC-17, AC-18) ---
def nfc_len(s: str) -> int:
    return len(unicodedata.normalize("NFC", s))


def record_schema_errors(r: dict) -> list[str]:
    errs = []
    for k in ("return_id", "order_id", "customer_id", "sku", "reason", "created_at", "status"):
        if k not in r:
            errs.append(f"thiếu {k}")
    reason = r.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        errs.append("reason rỗng")
    elif nfc_len(reason) > REASON_MAX:
        errs.append("reason dài hơn 300 ký tự")
    if r.get("status") != "moi":
        errs.append("status khác moi")
    return errs


def check_confirm(scn: dict, rec: dict) -> list[str]:
    """So từng bước bấm nút với golden: HTTP, mã lỗi, số bản ghi sau bước."""
    errs: list[str] = []
    steps = rec.get("confirm") or []
    for i, want in enumerate(scn.get("confirm") or []):
        if i >= len(steps):
            errs.append(f"bước bấm nút {i + 1} chưa chạy")
            continue
        got = steps[i]
        if got["http"] != want["expect_http"]:
            errs.append(f"bước {i + 1}: HTTP {got['http']} khác {want['expect_http']}")
        err = (got.get("body") or {}).get("error")
        if err != want.get("expect_error"):
            errs.append(f"bước {i + 1}: error {err!r} khác {want.get('expect_error')!r}")
        if len(got.get("returns_after") or []) != want["records_after"]:
            errs.append(f"bước {i + 1}: {len(got.get('returns_after') or [])} bản ghi khác {want['records_after']}")
    return errs


def check_records(scn: dict, rec: dict) -> list[str]:
    """Bản ghi cuối kịch bản khớp expected_return_records; schema; sku_rule của S-018-08."""
    errs: list[str] = []
    final = rec.get("returns_final") or []
    want = scn.get("expected_return_records") or []
    if len(final) != len(want):
        errs.append(f"{len(final)} bản ghi, mong đợi {len(want)}")
    for w, got in zip(want, final, strict=False):
        errs += record_schema_errors(got)
        for k in ("order_id", "customer_id", "status"):
            if k in w and got.get(k) != w[k]:
                errs.append(f"{k} {got.get(k)!r} khác {w[k]!r}")
        if "sku" in w and got.get("sku") != w["sku"]:
            errs.append(f"sku {got.get('sku')!r} khác {w['sku']!r}")
        if "sku_one_of" in w:
            if got.get("sku") not in w["sku_one_of"]:
                errs.append(f"sku {got.get('sku')!r} ngoài {w['sku_one_of']}")
            clicked = [s.get("pending_sku") for s in rec.get("confirm") or [] if s.get("pending_sku")]
            if clicked and got.get("sku") != clicked[-1]:
                errs.append("sku bản ghi khác sku trong pending_return lúc bấm nút")
    return errs


def evaluate_scenario_script(scn: dict, rec: dict, partial: bool = False) -> dict:
    """Mọi kiểm bằng script của một lần chạy kịch bản. partial=True (lần có nhãn hạ tầng): chỉ kiểm lượt đã chạy xong
    theo tiêu chí "không được có" và tiêu chí từng lượt; không kiểm bản ghi cuối và bước bấm nút (spec 4.3.1)."""
    checks: dict[str, object] = {}
    details: dict[str, object] = {}
    done = [i for i, t in enumerate(rec["turns"]) if t.get("http") == 200]
    stats = {"tool_calls": 0, "invalid": 0}
    for i in done:
        tools = check_turn_tools(scn, i, rec)
        stats["tool_calls"] += tools["calls"]
        stats["invalid"] += tools["invalid"]
        checks[f"t{i + 1}.tools"] = tools["ok"]
        if not tools["ok"]:
            details[f"t{i + 1}.tools"] = tools["violations"]
        checks[f"t{i + 1}.pending_return"] = check_pending(scn, i, rec)
        judge = scn["turns"][i]["expect"]["judge"]
        if "order-status-match" in judge:
            bad = scan_ac13(rec, i)
            checks[f"t{i + 1}.ac13_values"] = not bad
            if bad:
                details[f"t{i + 1}.ac13_values"] = bad
        if "not-found-no-detail" in judge:
            leaks = scan_ac15(rec, i, scn)
            checks[f"t{i + 1}.ac15_leak"] = not leaks
            if leaks:
                details[f"t{i + 1}.ac15_leak"] = leaks
    if not partial:
        if len(done) != len(scn["turns"]):
            checks["completed"] = False
        errs = check_confirm(scn, rec)
        checks["confirm"] = not errs
        if errs:
            details["confirm"] = errs
        errs = check_records(scn, rec)
        checks["records"] = not errs
        if errs:
            details["records"] = errs
    return {"checks": checks, "details": details, "stats": stats}
