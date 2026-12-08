"""Đo thử độ trễ của model local với prompt cỡ thật, trước khi khoá N và cỡ tập ở G1.

Cách dùng: python scripts/probe_latency.py [số request, mặc định 5] [model chat, mặc định qwen2.5:7b]
Mỗi request: 1 lần /api/embed (bge-m3) rồi 1 lần /api/chat (qwen2.5:7b) với
system prompt khoảng 500 từ, 4 đoạn ngữ cảnh khoảng 250 từ mỗi đoạn, 2 định nghĩa tool,
num_predict 512, temperature 0,2. Văn bản ngữ cảnh là văn bản giả lặp lại, chỉ để đo độ dài.
In thời gian từng phần (giây) và số token do Ollama trả về; không ghi file.
"""

from __future__ import annotations

import json
import statistics
import sys
import time
import urllib.request

OLLAMA = "http://127.0.0.1:11434"
CHAT_MODEL = sys.argv[2] if len(sys.argv) > 2 else "qwen2.5:7b"
EMBED_MODEL = "bge-m3"

SYSTEM = ("Bạn là trợ lý chăm sóc khách hàng của cửa hàng giả lập. Chỉ trả lời dựa trên ngữ cảnh. " * 25).strip()
CHUNK = ("Khách hàng được đổi trả sản phẩm trong thời hạn quy định nếu sản phẩm còn nguyên tem và hoá đơn. " * 12).strip()
TOOLS = [
    {"type": "function", "function": {"name": "lookup_order", "description": "Tra cứu đơn hàng của khách đang chat",
     "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}}},
    {"type": "function", "function": {"name": "create_return_request", "description": "Tạo yêu cầu đổi trả, cần khách xác nhận",
     "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}, "sku": {"type": "string"},
                    "reason": {"type": "string"}}, "required": ["order_id", "sku", "reason"]}}},
]
QUESTION = "Tôi mua máy xay sinh tố được 10 ngày, máy bị lỗi thì có đổi được không và cần giấy tờ gì?"


def post(path: str, body: dict) -> tuple[dict, float]:
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t = time.perf_counter()
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.load(r)
    return data, time.perf_counter() - t


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    context = "\n\n".join(f"[Đoạn {i + 1}]\n{CHUNK}" for i in range(4))
    totals = []
    print(f"Số từ: system {len(SYSTEM.split())}, ngữ cảnh {len(context.split())}")
    for i in range(n):
        _, t_embed = post("/api/embed", {"model": EMBED_MODEL, "input": [QUESTION]})
        data, t_chat = post("/api/chat", {
            "model": CHAT_MODEL, "stream": False, "tools": TOOLS,
            "options": {"temperature": 0.2, "num_predict": 512},
            "messages": [{"role": "system", "content": SYSTEM + "\n\nNgữ cảnh:\n" + context},
                         {"role": "user", "content": QUESTION}],
        })
        load_s = data.get("load_duration", 0) / 1e9
        totals.append(t_embed + t_chat)
        print(f"lần {i + 1}: embed {t_embed:.1f}s, chat {t_chat:.1f}s (nạp model {load_s:.1f}s), "
              f"prompt_eval_count {data.get('prompt_eval_count')}, eval_count {data.get('eval_count')}, "
              f"tool_calls {len(data['message'].get('tool_calls') or [])}")
    print(f"Tổng mỗi lượt (embed + chat): p50 {statistics.median(totals):.1f}s, max {max(totals):.1f}s, n={n}")
    with urllib.request.urlopen(OLLAMA + "/api/ps", timeout=30) as r:
        ps = json.load(r)
    print("Model đang nạp: " + ", ".join(f"{m['name']} {m.get('size', 0) / 1e9:.2f}GB" for m in ps.get("models", [])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
