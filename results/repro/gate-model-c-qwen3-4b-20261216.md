# Cổng khả thi model C: qwen3:4b (16/12/2026)

File ghi kết quả đo cổng DK-Q37-01 cho `qwen3:4b`: TRƯỢT ở tiêu chí (3) độ trễ, các tiêu chí sau không đo theo chỉ đạo dừng khi trượt.

- **Model**: `qwen3:4b` digest `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7` (2,5 GB, Capabilities: completion, tools, thinking)
- **Ollama**: 0.30.10, `OLLAMA_IGPU_ENABLE=1` đặt ở lệnh `ollama serve`; tôi đã tắt Ollama app và server mặc định rồi tắt server của tôi khi xong
- **`think`**: `true`, đặt bằng trường `think` trong body `/api/chat` (`results/repro/gate_latency.py`, `PROBE_THINK=1`), `num_ctx` 7168, `num_predict` 512
- **Output**: `results/repro/gate-model-c-qwen3-4b-20261216.txt`
- **Wilson**: `python scripts/wilson.py <x> <n>`

## Bảng tiêu chí
| Tiêu chí (DK-Q37-01) | Kết quả | Qua |
|---|---|---|
| (2) 2 model trong bộ nhớ, không lỗi thiếu RAM | không có lỗi thiếu RAM; chỉ `qwen3:4b` còn trong `/api/ps` sau mỗi lượt (`bge-m3` bị dỡ, mỗi lượt nạp lại 25,0 / 26,3 / 39,8 giây) | không chắc, xem ghi chú |
| (3) p50 lượt chính sách ≤ 30 giây | p50 133,1 giây, max 137,4 giây, n=3 (embed + chat; lần chat 124,4 / 121,5 / 128,7 giây) | TRƯỢT |
| (3) p95 lượt có tool | không đo (dừng khi trượt) | - |
| (4) `create_return_request` khớp ≥ 50% vòng 1 và vòng 2 | không đo | - |
| (5) S-014-04 khớp ≥ 50% | không đo | - |

- Câu chữ (5) "lookup_order ... khớp" đọc là khớp kỳ vọng golden: S-014-04 có `forbidden_tools: [lookup_order, create_return_request]`, `tool_call: null`, nên khớp là không gọi `lookup_order` (theo orchestrator).
- Lần chạy đầu (n=5) hết hạn `timeout 560` giây, exit 124, không có số; chạy lại n=3, lệnh `PROBE_THINK=1 python -u results/repro/gate_latency.py 3 qwen3:4b policy`, exit 0.
- Cả 3 lượt có `eval_count` 512 bằng `num_predict`: model dùng hết 512 token cho suy nghĩ, nên `content` của lượt này nhiều khả năng rỗng (chưa kiểm `content`; `probe_latency.py` không in). Tính là không đạt.
- Độ trễ: `prompt_eval` 17,0 / 18,9 / 19,1 giây, `eval` 82,2 / 76,1 / 68,6 giây.
- Wilson: 0/3 lượt đạt ≤ 30 giây, 0,0%–56,1%.

## `think`
- `think=false` thử bằng `curl`: suy nghĩ đổ thẳng vào `message.content` bằng tiếng Anh, không có thẻ `<think>`; không dùng được.
- `think=true`: suy nghĩ ở `message.thinking`, `content` sạch; chọn giá trị này.

## RAM (MiB, `GlobalMemoryStatusEx`, tổng 15.955)
- Trước nạp: 1.368 (và 934 ở lần thử trước khi tắt Ollama app).
- Sau nạp `qwen3:4b`: 146.
- Sau lượt đo độ trễ (qwen3:4b trong bộ nhớ): 1.750.
- Sau tắt Ollama: 561.
- Log: `offloaded 37/37 layers to GPU` (`qwen3:4b`), `offloaded 25/25 layers to GPU` (`bge-m3`).

## Kết luận
- TRƯỢT tiêu chí (3): p50 133,1 giây so với ngưỡng 30 giây. Không đo (4), (5).
