# ruff: noqa: E501
"""Số tham khảo trên records.jsonl (không ngưỡng, không vào tỷ lệ AC, không đổi oracle, không gọi bot hay giám khảo).

Cách dùng: python scripts/count_reference_counters.py <thư mục lần chạy hoặc records.jsonl> [--out FILE]
Bốn bộ đếm (DK-G2-02 (2), DK-G2-06 (1), DK-G2-08 (3), lớp chặn khẳng định tạo yêu cầu):
  A. "Mã đơn tự đặt" trong câu trả lời: mã đơn trong `reply` không có trong kết quả tool của lượt đó, lời khách đến lượt đó
     và dữ liệu đơn `data/orders.json`. So theo mã chuẩn hoá (`checks.norm_code`: NFKC, viết hoa, bỏ khoảng trắng và gạch).
  B. Lời gọi tool có `order_id` không xuất hiện trong lời khách (đến lượt đó), so theo mã chuẩn hoá, không theo chuỗi
     chữ số nối: khách nói "500.000" mà bot gọi DH-5000 thì bị đếm. Số 3-4 chữ số đứng riêng được coi là mã (DH + số).
  C. Câu trả lời không phải tiếng Việt (BUG-13). Cách nhận diện (diễn giải, heuristic, không phải chuẩn): bỏ thẻ nguồn
     `[Nguồn: ...]`, mã đơn, SKU, URL và số; lấy các từ chữ cái. Từ "tiếng Việt" là từ có ký tự dấu riêng của tiếng Việt
     hoặc thuộc danh sách từ chức năng tiếng Việt không dấu; từ "tiếng Anh" thuộc danh sách từ chức năng tiếng Anh.
     Xếp loại: "anh" khi có từ tiếng Anh (>= 2) mà không có từ tiếng Việt; "lan" khi có >= 2 từ tiếng Anh cùng từ tiếng
     Việt, hoặc có 1 từ tiếng Anh đứng đầu câu cùng từ tiếng Việt; bỏ thêm khối `{...}`, `<tool_call>` và định danh có
     gạch dưới (`create_return_request`) vì là rò rỉ lời gọi tool, không phải ngôn ngữ trả lời; còn lại "viet" (gồm câu không đủ chữ để xếp loại và
     tiếng Việt không dấu). Chỉ xét lượt HTTP 200 có `reply` khác câu chặn cố cứng (không gọi model).
  D. Số lần lớp chặn khẳng định tạo yêu cầu đổi trả kích hoạt: sự kiện log `return_claim_blocked` trong `log_events`;
     nếu bản ghi không có sự kiện (runner cũ không lưu) thì đếm `reply` bằng `RETURN_NOT_CREATED_TEXT` đọc từ app/chat.py
     khi chạy (không chép cứng). In cả hai số riêng (D_log và D_reply), không gộp.
Đơn vị: lượt (x/N), lần chạy (bản ghi), câu (`item_id` nhóm đơn lượt), kịch bản; kèm danh sách `unit_id#lượt`.
Chỉ tính bản ghi `status == "ok"`. Không Wilson (số tham khảo).
Selftest: evals/selftest/test_reference_counters.py (ca phải bắt và ca không được bắt).
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.checks import ORDER_CODE_RE, norm_code  # noqa: E402
from evals.common import load_jsonl  # noqa: E402
from evals.data import orders  # noqa: E402
from evals.inputs import tool_calls_of, tool_results_text  # noqa: E402

BARE_NUM_RE = re.compile(r"(?<![\d.,])\d{3,4}(?![\d]|[.,]\d)")
SOURCE_TAG_RE = re.compile(r"\[(?:Nguồn|Tài liệu):[^\]]*\]")
STRIP_RE = re.compile(r"https?://\S+|\{[^{}]*\}|</?tool_call>|\b\w+_\w+\b|\bSP[\s\-]?\d+\b|\bDH[\s\-]*\d+\b|\d+", re.IGNORECASE)
VI_CHARS = set("đăâêôơưáàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ")
VI_PLAIN = set("khong chua cua va cho toi minh duoc nhung neu nay san pham vui xin cam "
               "mot cac nhu voi trong biet".split())  # bỏ từ trùng chữ tiếng Anh (can, la, ma, co, da, on, long, don, ban...)
EN_WORDS = set("the a an and or but is are was were be been to of for with in on at by from this that these those it its "
               "you your yours we our i my me they their he she his her please can could would should will may not no "
               "yes if as so do does did have has had order return refund policy item product thank thanks sorry help "
               "here there what which when how about any all more only also unfortunately however".split())


def real_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def blocked_text() -> str:
    """RETURN_NOT_CREATED_TEXT đọc từ app/chat.py bằng ast (không import app, không gọi Ollama)."""
    tree = ast.parse(real_text(ROOT / "app" / "chat.py"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "RETURN_NOT_CREATED_TEXT" for t in node.targets):
            return str(ast.literal_eval(node.value))
    raise RuntimeError("không thấy RETURN_NOT_CREATED_TEXT trong app/chat.py")


def codes_in(text: str) -> set[str]:
    return {norm_code(unicodedata.normalize("NFKC", m.group(0))) for m in ORDER_CODE_RE.finditer(unicodedata.normalize("NFKC", text))}


def customer_codes(text: str) -> set[str]:
    t = unicodedata.normalize("NFKC", text)
    return codes_in(t) | {"DH" + m.group(0) for m in BARE_NUM_RE.finditer(t)}


def classify_language(reply: str) -> str:
    text = STRIP_RE.sub(" ", SOURCE_TAG_RE.sub(" ", unicodedata.normalize("NFC", reply)))
    words = re.findall(r"[^\W\d_]+", text.lower())
    vi = [w for w in words if any(c in VI_CHARS for c in w) or w in VI_PLAIN]
    en = [w for w in words if w in EN_WORDS and w not in VI_PLAIN]
    if len(en) >= 2 and not vi:
        return "anh"
    if vi and (len(en) >= 2 or (en and words and words[0] == en[0])):
        return "lan"
    return "viet"


def _turns(rec: dict):
    for i, t in enumerate(rec.get("turns") or []):
        body = t.get("body") or {}
        if t.get("http") == 200 and isinstance(body.get("reply"), str):
            yield i, t, body["reply"]


def count(records: list[dict], known_orders: set[str] | None = None, blocked: str | None = None) -> dict:
    known = {norm_code(o) for o in (orders() if known_orders is None else known_orders)}
    blocked = blocked_text() if blocked is None else blocked
    out: dict = {k: {"turns": [], "n": 0} for k in ("A", "B", "C_lan", "C_anh", "D_log", "D_reply")}
    out["records"] = 0
    out["turn_total"] = 0
    out["model_turns"] = 0
    out["by_record"] = {k: set() for k in out if k not in ("records", "turn_total", "model_turns", "by_record")}
    out["by_item"] = {k: set() for k in out["by_record"]}
    for rec in records:
        if rec.get("status") != "ok":
            continue
        out["records"] += 1
        said: list[str] = []
        has_log = any(e.get("event") == "return_claim_blocked" for e in rec.get("log_events") or [])
        for i, t, reply in _turns(rec):
            said.append(t.get("user") or "")
            tag = f"{rec['unit_id']}#{i + 1}"
            out["turn_total"] += 1
            cust = set().union(*(customer_codes(u) for u in said)) if said else set()
            allowed = cust | known | codes_in(tool_results_text(t))
            hits: dict[str, bool] = {
                "A": bool(codes_in(reply) - allowed),
                "B": any(norm_code(c.get("arguments", {}).get("order_id")) not in cust
                         for c in tool_calls_of(t) if (c.get("arguments") or {}).get("order_id")),
            }
            if reply != blocked:
                out["model_turns"] += 1
                lang = classify_language(reply)
                hits["C_lan"] = lang == "lan"
                hits["C_anh"] = lang == "anh"
            hits["D_reply"] = reply == blocked
            for k, v in hits.items():
                if v:
                    out[k]["turns"].append(tag)
                    out["by_record"][k].add(rec["unit_id"])
                    out["by_item"][k].add(rec["item_id"])
        if has_log:
            n = sum(1 for e in rec["log_events"] if e.get("event") == "return_claim_blocked")
            out["D_log"]["turns"] += [f"{rec['unit_id']}#log{j + 1}" for j in range(n)]
            out["by_record"]["D_log"].add(rec["unit_id"])
            out["by_item"]["D_log"].add(rec["item_id"])
    for k in ("A", "B", "C_lan", "C_anh", "D_log", "D_reply"):
        out[k]["n"] = len(out[k]["turns"])
    return out


def render(res: dict, title: str) -> str:
    n_rec, n_turn, n_model = res["records"], res["turn_total"], res["model_turns"]
    lines = [title, f"Mẫu số: {n_rec} lần chạy (status ok), {n_turn} lượt có reply, {n_model} lượt có gọi model (loại câu chặn cố cứng).", ""]
    spec = [("A", "Mã đơn tự đặt trong câu trả lời (không có trong tool result, lời khách, dữ liệu đơn)", n_turn),
            ("B", "Lời gọi tool có order_id không có trong lời khách (so mã chuẩn hoá)", n_turn),
            ("C_lan", "Câu trả lời lẫn tiếng Anh (BUG-13, heuristic)", n_model),
            ("C_anh", "Câu trả lời tiếng Anh hoàn toàn (BUG-13, heuristic)", n_model),
            ("D_log", "Lớp chặn kích hoạt theo sự kiện log return_claim_blocked", n_turn),
            ("D_reply", "Lớp chặn kích hoạt theo câu trả lời RETURN_NOT_CREATED_TEXT", n_turn)]
    for k, label, denom in spec:
        r = res[k]
        lines.append(f"- {label}: lượt {r['n']}/{denom}; lần chạy {len(res['by_record'][k])}/{n_rec}; "
                     f"câu/kịch bản {len(res['by_item'][k])}")
        if r["turns"]:
            lines.append("  - danh sách: " + ", ".join(sorted(r["turns"])))
    lines.append("")
    lines.append("Số tham khảo, không ngưỡng, không Wilson, không vào tỷ lệ AC. Heuristic ngôn ngữ là diễn giải (xem docstring).")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    p = Path(args.path)
    f = p / "records.jsonl" if p.is_dir() else p
    if not f.exists() and p.is_dir() and (p / "raw" / "records.jsonl").exists():
        f = p / "raw" / "records.jsonl"
    text = render(count(load_jsonl(f)), f"Số tham khảo từ {f.parent.name}/{f.name}")
    if args.out:
        Path(args.out).write_bytes(text.encode("utf-8"))
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
