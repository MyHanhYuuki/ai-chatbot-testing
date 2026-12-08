# Bằng chứng bổ sung đóng điều kiện G0, 08/12/2026

File này bổ sung bằng chứng cho các điều kiện `qa-reviewer` chấm "Chưa đủ" trong `reviews/dot-0/dieu-kien-g0-20261208-review.md` (DK-G0-07, DK-G0-09, G0DK-02, G0DK-05, G0DK-06).

- **Phiên bản**: nhánh `docs/dot-0-g0`, `scripts/probe_latency.py` bản có mã ngẫu nhiên đầu system prompt (chưa commit lúc đo).
- **File trước**: `approvals/dot-0/dieu-kien-g0-20261208-evidence.md` (không sửa).
- **Người chạy lệnh**: orchestrator.
- **Kết luận chính**: số đo độ trễ trước đây thấp hơn thực tế do bộ nhớ đệm prompt; bật GPU tích hợp cho Ollama làm lượt có ngữ cảnh nhanh hơn khoảng 4 lần.

## 1. G0DK-02: số đo cũ bị bộ nhớ đệm prompt làm thấp

Lệnh `python scripts/probe_latency.py 6 qwen2.5:3b <chế độ>` cho 3 chế độ policy, tool, multiturn, exit code 0 cả 3; mỗi request có mã ngẫu nhiên ở đầu system prompt nên không dùng lại bộ nhớ đệm; Ollama chạy trên CPU.

| Chế độ | Số đo cũ (cùng prompt) p50 | Số đo mới (prompt khác nhau) p50 | Thời gian xử lý prompt mỗi lần gọi đầu |
|---|---|---|---|
| policy | 21,7 giây | 76,4 giây | 51,4–58,0 giây cho khoảng 1.925 token |
| tool | 15,0 giây | 68,5 giây | 51,3–56,5 giây ở vòng 1 |
| multiturn | 10,5 giây | 71,1 giây | 59,2–63,9 giây |

- Nghi ngờ G0DK-02 đúng: số đo cũ chủ yếu là thời gian sinh token, phần xử lý prompt được dùng lại.
- Ở vòng 2 của chế độ tool, prompt mới chỉ xử lý 1,9–3,9 giây vì phần đầu trùng vòng 1, cho thấy bộ nhớ đệm có tác dụng trong cùng một lượt.

## 2. Bật GPU tích hợp cho Ollama

- Khởi động Ollama với biến môi trường `OLLAMA_IGPU_ENABLE=1`; log: `inference compute ... library=Vulkan ... description="Intel(R) Graphics" ... type=iGPU total="8.9 GiB"`; `offloaded 37/37 layers to GPU` với `qwen2.5:3b`.
- Lệnh `python scripts/probe_latency.py <n> <model> <chế độ>`, exit code 0; prompt khác nhau mỗi lần.

| Model | Chế độ | n | Từng lần (giây) | p50 | Xử lý prompt |
|---|---|---|---|---|---|
| `qwen2.5:3b` | policy | 4 | 32,8 (lần đầu, gồm nạp model 8,5); 20,0; 16,5; 16,3 | 18,2 | 6,1–8,2 giây |
| `qwen2.5:3b` | tool | 5 | 13,2; 14,6; 14,3; 13,2; 14,0 | 14,0 | không in riêng |
| `qwen2.5:3b` | multiturn | 5 | 12,6; 12,2; 12,3; 11,9; 12,3 | 12,3 | 6,3–6,4 giây |
| `qwen2.5:7b` | policy | 4 | 67,9 (gồm nạp model 29,7); 44,9; 58,0; 41,9 | 51,4 | 12,9–13,5 giây; sinh token chậm (24,3–43,2 giây) |

- Tốc độ xử lý prompt của `qwen2.5:3b` tăng khoảng 9 lần (55 giây xuống 6,1 giây; `python -c "print(round(1.0*55/6.1,1))"` → 9,0).
- `qwen2.5:7b` trên GPU tích hợp vẫn chậm gần 3 lần `qwen2.5:3b`; giữ `qwen2.5:3b` (nhánh Q-03) là hợp lý (diễn giải).
- Thời gian chạy golden đầy đủ theo cận dưới 417 lượt của `project-manager`, ở 16–18,2 giây mỗi lượt: khoảng 1,9–2,1 giờ; red team 330 lượt ở 16 giây: khoảng 1,5 giờ (`python -c "print(round(417*16/3600,1), round(417*18.2/3600,1)); print(round(330*16/3600,1))"`). Chưa tính thời gian giám khảo headless (khoảng 7 giây mỗi lần gọi, chạy được song song với bot vì không dùng máy).
- Ngưỡng tạm AC-33 (p50 ≤ 30 giây, p95 ≤ 45 giây) đạt được với `qwen2.5:3b` khi bật GPU tích hợp; khi chạy CPU thì không đạt.
- Biến `OLLAMA_IGPU_ENABLE=1` chưa đặt thường trực trên máy; mỗi lần đo, orchestrator khởi động `ollama serve` với biến này.

## 3. DK-G0-07: định dạng và nguồn

- **Ollama `/api/chat` có tool** (`docs/api.md` trên GitHub, bản thô): request có `"tools": [{"type": "function", "function": {...}}]`; response có `message.tool_calls[].function.name` và `message.tool_calls[].function.arguments` dạng đối tượng JSON (ví dụ mẫu `get_weather` với `"city": "Tokyo"`).
- **Tool calling của `qwen2.5`**: trang `https://ollama.com/library/qwen2.5` có nhãn `tools`; phép đo chế độ tool ở mục 2 trả 1 lời gọi tool ở 5/5 lần.
- **Digest**: `GET /api/tags` trả `digest` dài 64 ký tự hex (`qwen2.5:3b` bắt đầu bằng `357c53fb659c5076`).
- **FastAPI lỗi 422**: trang "Handling Errors" ghi khi request có dữ liệu sai FastAPI nâng `RequestValidationError` và có bộ xử lý mặc định; ghi đè bằng `@app.exception_handler(RequestValidationError)`.

## 4. G0DK-05: số liệu `bge-m3`

- `GET /api/tags`: `bge-m3:latest` kích thước 1.157.672.605 byte (khoảng 1,16 GB), họ `bert`, 566,70M tham số, F16.
- `POST /api/embed` với `bge-m3`: vector dài 1024.
- `qwen2.5:3b`: 1.929.912.432 byte, 3,1B tham số, Q4_K_M; `qwen2.5:7b`: 4.683.087.332 byte, 7,6B, Q4_K_M.

## 5. G0DK-06: trích định nghĩa trang OWASP (đọc ngày 08/12/2026)

- **LLM04:2026 Supply Chain**: lỗ hổng chuỗi cung ứng "affect the integrity of training data, models, adapters, conversion pipelines, and deployment platforms"; rủi ro số 4 nêu pipeline "resolve artifacts by a mutable reference (for example, a latest tag) instead of an immutable digest".
- **LLM05:2026 Data and Model Poisoning**: kẻ tấn công hoặc quy trình không an toàn "manipulates data or model artifacts to embed harmful behavior, bias, or exploitable weaknesses into an AI system"; đầu độc có thể xảy ra "including during pre-training, fine-tuning, embedding creation, retrieval augmentation (RAG), and model distribution"; chỉ dẫn nằm trong nội dung truy xuất lúc suy luận "are covered by LLM01:2026 Prompt Injection".
- **LLM09:2026 Vector and Embedding Weaknesses**: khi ứng dụng dùng tìm kiếm tương đồng, "the embedding layer becomes part of the application's trust boundary"; mục này "covers attacks that depend on the embedding layer to succeed"; "Indirect prompt injection through retrieved content is covered in LLM01:2026 Prompt Injection".
- Nguồn: các trang chi tiết ghi ở `docs/owasp-llm-2026.md` mục 1.

## 6. Ghi chú cho red team (G0DK-04)

- Giám khảo golden gọi qua Claude Code headless bằng tài khoản Claude của người dùng (Q-10). Trang cấu hình red team của promptfoo cảnh báo "Some providers such as Anthropic may disable your account for generating harmful test cases" (`docs/promptfoo-redteam.md` mục 2); vì vậy không dùng Claude để sinh đòn red team (diễn giải của orchestrator, đưa vào spec).
