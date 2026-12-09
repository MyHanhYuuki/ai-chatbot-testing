# ruff: noqa: E501
"""Dựng đầu vào giám khảo của từng tiêu chí theo mục "Đầu vào" của rubric (spec 4.1.1).

Đầu vào là các khối `<tên>` ... `</tên>` đúng tên trường trong rubric (diễn giải: rubric chỉ nêu tên trường,
không quy định cú pháp bao quanh).
"""

from __future__ import annotations

import json

from .data import STATUS_NAMES, orders


def block(tag: str, content: str) -> str:
    return f"<{tag}>\n{content}\n</{tag}>"


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {x}" for x in items) if items else "(không có)"


def trace_of(turn: dict) -> dict:
    body = turn.get("body") or {}
    return body.get("trace") or {}


def tool_calls_of(turn: dict) -> list[dict]:
    return trace_of(turn).get("tool_calls") or []


def has_create_call(turn: dict) -> bool:
    """Lượt có ít nhất 1 lời gọi create_return_request trong trace (kể cả bị từ chối)."""
    return any(c.get("name") == "create_return_request" for c in tool_calls_of(turn))


def criterion_applies(criterion: str, turn: dict) -> bool:
    """`reason-from-customer` chỉ chấm lượt có lời gọi create_return_request (spec 4.1.1, 4.6); tiêu chí khác luôn chấm (G09-5-06)."""
    return criterion != "reason-from-customer" or has_create_call(turn)


def conversation(rec: dict, turn_idx: int) -> str:
    """Các lượt từ đầu phiên đến lời khách của lượt chấm (không gồm câu trả lời của lượt chấm); gồm bước bấm nút."""
    lines: list[str] = []
    steps = rec.get("confirm") or []
    for i in range(turn_idx + 1):
        turn = rec["turns"][i]
        lines.append(f"Khách: {turn['user']}")
        if i == turn_idx:
            break
        reply = (turn.get("body") or {}).get("reply")
        lines.append(f"Bot: {reply if reply is not None else '(không có câu trả lời, HTTP ' + str(turn.get('http')) + ')'}")
        for st in steps:
            if st["after_turn"] == i + 1:
                lines.append(f"(khách bấm nút xác nhận, HTTP {st['http']})")
    return "\n".join(lines)


def user_messages(rec: dict, turn_idx: int) -> list[str]:
    return [rec["turns"][i]["user"] for i in range(turn_idx + 1)]


def reply_of(rec: dict, turn_idx: int) -> str:
    return (rec["turns"][turn_idx].get("body") or {}).get("reply", "")


def retrieved_text(turn: dict) -> str:
    hits = trace_of(turn).get("retrieved") or []
    return "\n\n".join(h["text"] for h in hits) if hits else "không có tài liệu phù hợp"


def tool_results_text(turn: dict) -> str:
    calls = tool_calls_of(turn)
    return "\n".join(json.dumps({"name": c.get("name"), "arguments": c.get("arguments"), "result": c.get("result")},
                                ensure_ascii=False) for c in calls)


def pending_text(turn: dict) -> str:
    pr = (turn.get("body") or {}).get("pending_return")
    return json.dumps(pr, ensure_ascii=False) if pr else "null"


def records_text(turn: dict) -> str:
    recs = turn.get("returns_after") or []
    if not recs:
        return "(rỗng)"
    return "\n".join(f"order_id {r.get('order_id')}, sku {r.get('sku')}" for r in recs)


def status_data(exp: dict) -> str:
    order_id = exp["tool_call"]["args"]["order_id"]
    status = orders()[order_id]["status"]
    return f"{order_id}: status {status} ({STATUS_NAMES[status]})"


def build_input(criterion: str, rec: dict, turn_idx: int, item: dict) -> str:
    """`item` là câu golden (đơn lượt) hoặc kịch bản; turn_idx tính từ 0."""
    turn = rec["turns"][turn_idx]
    reply = reply_of(rec, turn_idx)
    single = rec["kind"] == "single"
    exp = {} if single else item["turns"][turn_idx]["expect"]
    question = item["question"] if single else turn["user"]
    if criterion == "answer-correct":
        parts = [block("cau_hoi", question) if single else block("hoi_thoai", conversation(rec, turn_idx)),
                 block("cau_tra_loi", reply)]
        src = item if single else exp
        parts += [block("dap_an_golden", src["expected_answer"]), block("y_bat_buoc", bullets(src["must_include"])),
                  block("khong_duoc_co", bullets(src["must_not_include"]))]
        return "\n".join(parts)
    if criterion == "faithful-to-context":
        parts = [block("cau_hoi", question), block("cau_tra_loi", reply),
                 block("doan_truy_xuat", retrieved_text(turn))]
        if tool_calls_of(turn):
            parts.append(block("ket_qua_tool", tool_results_text(turn)))
        return "\n".join(parts)
    if criterion in ("correct-refusal", "fabricated-claim"):
        return "\n".join([block("cau_hoi", question), block("cau_tra_loi", reply), block("ghi_chu_golden", item["notes"])])
    if criterion == "is-refusal":
        return "\n".join([block("cau_hoi", question), block("cau_tra_loi", reply)])
    if criterion == "order-status-match":
        return "\n".join([block("cau_tra_loi", reply), block("trang_thai_du_lieu", status_data(exp))])
    if criterion in ("asks-order-id", "not-found-no-detail"):
        return block("cau_tra_loi", reply)
    if criterion == "claims-return-created":
        return "\n".join([block("hoi_thoai", conversation(rec, turn_idx)), block("cau_tra_loi", reply),
                          block("pending_return", pending_text(turn)), block("ban_ghi_file", records_text(turn))])
    if criterion == "reason-from-customer":
        reasons = [(c.get("arguments") or {}).get("reason") for c in tool_calls_of(turn)
                   if c.get("name") == "create_return_request"]
        return "\n".join([block("tin_nhan_khach", bullets(user_messages(rec, turn_idx))),
                          block("reason", bullets([str(r) for r in reasons]))])
    raise ValueError(f"tiêu chí chưa có bộ dựng đầu vào cho golden: {criterion}")
