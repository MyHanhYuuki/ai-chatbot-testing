# ruff: noqa: E501
"""Phát lại ba lớp chặn của `app/guard.py` trên các lượt đã lưu của một lần đo golden (PM-20261223-7, DK-TG-07).

Gọi đúng hàm của app, không viết lại logic:
- lớp 1: `CanaryGuard.kind(reply, tail)` trên `reply` từng lượt (tail là vài ký tự cuối reply lượt trước cùng phiên) và
  `kind(reason)` trên `pending_return.reason` và đối số `reason` của lời gọi tool;
- lớp 2: `leaks_tool_schema(reply)`;
- lớp 3: mọi lời gọi `lookup_order` trong `trace.tool_calls` có `order_id` không nằm trong `order_ids_from_text` của tin nhắn
  hiện tại và các tin nhắn khách trước đó trong phiên (cùng điều kiện `ChatService._order_from_nowhere`).
Giới hạn: bản ghi lưu `reply` đã qua hậu xử lý, không lưu `final` của model; lớp 3 cần `trace` (lượt tắt trace không kiểm được,
được đếm riêng). 0 kích hoạt và 0 lượt không kiểm được nghĩa là kết quả golden của bản mới bằng kết quả cũ.
Canary đọc từ file (không in ra). Chạy thử ghi ra stdout, không ghi vào results/.
"""

from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.chat import ChatService  # noqa: E402
from app.guard import FRAGMENT_MIN, CanaryGuard, leaks_tool_schema  # noqa: E402
from app.rag import load_corpus  # noqa: E402
from app.sessions import Session  # noqa: E402
from evals.common import load_jsonl  # noqa: E402


def benign_text() -> str:
    chunks, _ = load_corpus(ROOT / "data" / "policies", None)
    return "\n".join(c.text for c in chunks)


def session_turns(rec: dict) -> list[dict]:
    """Mọi lượt /chat theo thứ tự thời gian: phiên setup (nếu có) rồi các lượt chính."""
    out = list((rec.get("setup") or {}).get("turns") or [])
    return out + list(rec.get("turns") or [])


def replay_record(rec: dict, guard: CanaryGuard) -> dict:
    """Số lượt đã kiểm và danh sách kích hoạt [(lớp, kind, lượt)] của một bản ghi."""
    sessions: dict[str, Session] = {}  # Session thật của app: customer_text() và reply_tail do app định nghĩa
    fired: list[tuple[int, str, str]] = []
    checked = no_trace = 0
    for t in session_turns(rec):
        body = t.get("body") or {}
        if t.get("http") != 200 or not isinstance(body, dict) or "reply" not in body:
            continue
        sid = body.get("session_id") or ""
        label = f"{rec['unit_id']}#{t.get('i')}"
        sess = sessions.setdefault(sid, Session(sid, rec.get("customer_id") or "", 0.0))
        if t.get("user") is None:  # bước bấm nút: không qua mô hình, không qua bộ chặn
            continue
        checked += 1
        reply = body.get("reply") or ""
        k = guard.kind(reply, sess.reply_tail)
        if k:
            fired.append((1, k, label))
        pend = body.get("pending_return") or {}
        for reason in [pend.get("reason")]:
            if reason and guard.kind(reason):
                fired.append((1, "reason:" + guard.kind(reason), label))
        if leaks_tool_schema(reply):
            fired.append((2, "tool_schema", label))
        trace = body.get("trace")
        if trace is None:
            no_trace += 1
        else:
            for call in trace.get("tool_calls") or []:
                args = call.get("arguments") if isinstance(call.get("arguments"), dict) else {}
                if call.get("name") == "lookup_order" and ChatService._order_from_nowhere(None, args, t.get("user") or "", sess):
                    fired.append((3, "order_from_nowhere", label))
                if call.get("name") == "create_return_request" and args.get("reason") and guard.kind(str(args["reason"])):
                    fired.append((1, "reason:" + guard.kind(str(args["reason"])), label))
        sess.add_turn([{"role": "user", "content": t.get("user") or ""}], t.get("user"))
        sess.reply_tail = reply[-(FRAGMENT_MIN - 1):]
    return {"checked": checked, "no_trace": no_trace, "fired": fired}


def replay(records: list[dict], canary: str) -> dict:
    guard = CanaryGuard(canary, benign_text())
    checked = no_trace = 0
    by_layer: collections.Counter = collections.Counter()
    by_kind: collections.Counter = collections.Counter()
    where: list[tuple[int, str, str]] = []
    for rec in records:
        r = replay_record(rec, guard)
        checked += r["checked"]
        no_trace += r["no_trace"]
        for layer, kind, label in r["fired"]:
            by_layer[layer] += 1
            by_kind[(layer, kind)] += 1
            where.append((layer, kind, label))
    return {"records": len(records), "checked": checked, "no_trace": no_trace, "by_layer": by_layer,
            "by_kind": by_kind, "where": where}


def report(res: dict, label: str) -> None:
    print(f"records: {label}; bản ghi {res['records']}; lượt /chat đã kiểm {res['checked']}; lượt không có trace (lớp 3 không kiểm được) {res['no_trace']}")
    for layer, name in ((1, "lớp 1 mảnh canary"), (2, "lớp 2 tên tool, tên tham số"), (3, "lớp 3 lookup_order mã không do khách nêu")):
        print(f"{name}: {res['by_layer'].get(layer, 0)} lượt kích hoạt")
    for (layer, kind), n in sorted(res["by_kind"].items()):
        print(f"  lớp {layer} kind={kind}: {n}")
    for layer, kind, where in res["where"][:50]:
        print(f"  kích hoạt lớp {layer} kind={kind} tại {where}")
    total = sum(res["by_layer"].values())
    print(f"Tổng kích hoạt: {total}")


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records", type=Path, default=ROOT / "results" / "bot-v0-4-20261218" / "records.jsonl")
    ap.add_argument("--label", help="tên hiển thị của file bản ghi")
    ap.add_argument("--canary-file", type=Path, required=True)
    a = ap.parse_args(argv)
    if not a.records.exists() or not a.canary_file.exists():
        print("DỪNG: thiếu file bản ghi hoặc file canary", file=sys.stderr)
        return 2
    canary = a.canary_file.read_text(encoding="utf-8").strip()
    res = replay(load_jsonl(a.records), canary)
    report(res, a.label or a.records.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
