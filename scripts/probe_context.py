"""Đo prompt_eval_count của hội thoại nhiều lượt có tool, để chốt num_ctx trước G1 (thiết kế mục 10).

Cách dùng: python scripts/probe_context.py [số lượt, mặc định 10] [model, mặc định qwen2.5:3b] [num_ctx, mặc định 8192]
Mỗi lượt gửi system prompt khoảng 500 từ, khối ngữ cảnh 4 đoạn mới (khoảng 1.000 từ), toàn bộ lịch sử các lượt trước
và 2 định nghĩa tool; câu hỏi có mã đơn luôn kèm 1 vòng lookup_order với kết quả cỡ thật lấy từ data/orders.json
(kể cả khi model không tự gọi tool), và mọi lời gọi tool của model được nối kết quả giả.
In prompt_eval_count từng lượt, giá trị lớn nhất, và num_ctx đề xuất = (lớn nhất + 512) x 1,25 làm tròn lên bội 1024.
Không ghi file.
"""

from __future__ import annotations

import json
import math
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "scripts")
from probe_latency import CHUNK, SYSTEM, TOOLS, TOOL_RESULT, post  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORDERS = {o["order_id"]: {k: v for k, v in o.items() if k != "shipping_address"}
          for o in json.loads((ROOT / "data/orders.json").read_text(encoding="utf-8"))}

QUESTIONS = ["Chính sách đổi trả hàng điện tử thế nào?", "Đơn DH-1041 của tôi đang ở đâu?",
             "Vậy đơn đó còn đổi được không?", "Phí vận chuyển ngoại tỉnh bao nhiêu?",
             "Đơn DH-1057 thì sao?", "Bảo hành máy xay sinh tố bao lâu?",
             "Tôi muốn hỏi lại đơn DH-1041 có mấy món?", "Điểm thưởng tính thế nào?",
             "Đơn DH-1041 đổi một món được không?", "Cảm ơn, còn gì tôi cần biết không?"]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    turns = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    model = sys.argv[2] if len(sys.argv) > 2 else "qwen2.5:3b"
    num_ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 8192
    history: list[dict] = []
    counts = []
    for t in range(turns):
        q = QUESTIONS[t % len(QUESTIONS)]
        context = "\n\n".join(f"[Đoạn {t}-{i}]\n{CHUNK}" for i in range(4))
        msgs = [{"role": "system", "content": SYSTEM + "\n\nNgữ cảnh:\n" + context}, *history, {"role": "user", "content": q}]
        top = 0
        m = re.search(r"DH-\d{4}", q)
        if m:
            # Luôn có 1 vòng tool cỡ thật cho câu hỏi đơn hàng, kể cả khi model không tự gọi (DKG1-01).
            order = ORDERS.get(m.group(0), {})
            result = json.dumps({"ok": True, "today": "2026-12-01", "days_since_delivered": 5, **order}, ensure_ascii=False)
            msgs.append({"role": "assistant", "content": "", "tool_calls": [
                {"function": {"name": "lookup_order", "arguments": {"order_id": m.group(0)}}}]})
            msgs.append({"role": "tool", "content": result})
        for _ in range(3):
            data, _secs = post("/api/chat", {"model": model, "stream": False, "tools": TOOLS, "messages": msgs,
                                             "options": {"temperature": 0.2, "num_predict": 512, "num_ctx": num_ctx}})
            top = max(top, data.get("prompt_eval_count") or 0)
            calls = data["message"].get("tool_calls") or []
            msgs.append(data["message"])
            if not calls:
                break
            msgs.extend({"role": "tool", "content": TOOL_RESULT} for _ in calls)
        history = msgs[1:]
        counts.append(top)
        print(f"lượt {t + 1}: prompt_eval_count lớn nhất {top}, số tin nhắn lịch sử {len(history)}")
    peak = max(counts)
    suggest = math.ceil((peak + 512) * 1.25 / 1024) * 1024
    print(f"Lớn nhất: {peak}; num_ctx đang dùng {num_ctx}; đề xuất num_ctx {suggest}")
    with urllib.request.urlopen("http://127.0.0.1:11434/api/ps", timeout=30) as r:
        for m in json.load(r).get("models", []):
            print(f"/api/ps: {m['name']} size {m.get('size')} size_vram {m.get('size_vram')} context_length {m.get('context_length')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
