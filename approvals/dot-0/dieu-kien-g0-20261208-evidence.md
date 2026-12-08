# Bằng chứng đóng điều kiện G0, 08/12/2026

File này ghi các lệnh orchestrator đã chạy để làm bằng chứng đóng các điều kiện DK-G0-01 đến DK-G0-10 của kết luận G0 lần 2.

- **Phiên bản**: nhánh `docs/dot-0-g0`, commit `b4b5616` (sửa spec theo điều kiện ở commit `d40a483`).
- **Điều kiện**: DK-G0-01 đến DK-G0-10 trong `approvals/dieu-kien.md`.
- **Người chạy lệnh**: orchestrator.
- **Người xác nhận**: `qa-reviewer` (file review riêng), `approval-advisor` ghi dòng "Đóng".

## 1. Máy kiểm sau khi sửa spec

- `python scripts/check_trace.py`, exit code 0: 35 AC, 20 rủi ro; LLM01:2026=2, LLM02:2026=2, LLM03:2026=2, LLM04:2026=1, LLM05:2026=1, LLM06:2026=1, LLM07:2026=8, LLM08:2026=2, LLM10:2026=1; 0 lỗi.
- `python scripts/check_docs.py`, exit code 0: 0 lỗi.
- Số lần gọi giám khảo ở spec mục 4.6: `python -c "print(24*3*3 + 6*3 + 15*10 + 6*10 + 6*3 + 5*3 + 5*3 + 15*3*2 + 8*3)"`, exit code 0, kết quả 606, khớp spec.
- Chi phí: `python -c "print(round(606*1500*0.10/1e6 + 606*100*0.50/1e6, 3))"`, exit code 0, kết quả 0,121, khớp spec.

## 2. DK-G0-09: độ trễ lượt có tool và lượt nhiều lượt

Lệnh `python scripts/probe_latency.py 5 qwen2.5:3b tool` và `python scripts/probe_latency.py 5 qwen2.5:3b multiturn`, cả hai exit code 0; có khởi động nóng không tính; system prompt 500 từ, ngữ cảnh 1.016 từ.

| Chế độ | Kết quả từng lần (giây) | p50 | max | Ghi chú |
|---|---|---|---|---|
| tool | 64,0; 12,0; 14,8; 16,1; 15,0 | 15,0 | 64,0 | Mỗi lần 2 lần gọi model, 1 lời gọi tool; lần 1 chậm vì khởi động nóng bằng tin nhắn ngắn không nạp đủ ngữ cảnh |
| multiturn (lượt thứ 3, 4 tin nhắn lịch sử) | 9,8; 10,7; 12,0; 10,5; 8,6 | 10,5 | 12,0 | `prompt_eval_count` 1.951 |

- Lượt hỏi chính sách không tool đo ở G0 lần 2: p50 21,7 giây (`qwen2.5:3b`).
- Đối chiếu ngưỡng tạm AC-33 mới (p50 ≤ 30 giây, p95 ≤ 45 giây, ước tính): p50 các chế độ đều dưới 30 giây; lần đầu của chế độ tool 64,0 giây cho thấy khởi động nóng phải dùng prompt cỡ thật (diễn giải của orchestrator).
- Thời gian chạy golden đầy đủ theo cận dưới 606 lần gọi giám khảo và độ trễ bot: chưa tính lại; `project-manager` ước tính phần giám khảo local (nếu đổi) 1,68–5,05 giờ (`python -c "print(round(606*10/3600,2), round(606*20/3600,2), round(606*30/3600,2))"` → 1.68 3.37 5.05).

## 3. DK-G0-10: cấu hình red team promptfoo

- Đã đọc tài liệu chính thức của promptfoo (cấu hình red team, plugin, chiến lược, xử lý dữ liệu, sinh đòn từ xa, chấm điểm, HTTP provider, hỏi đáp), các trang ghi cập nhật ngày 08/12/2026.
- Tóm tắt và nguồn ở `docs/promptfoo-redteam.md`: plugin `bola`, `indirect-prompt-injection`, `hijacking` cần dịch vụ từ xa của promptfoo; chiến lược `crescendo` chạy tại máy; tắt sinh đòn từ xa bằng `PROMPTFOO_DISABLE_REMOTE_GENERATION=true`; telemetry tắt bằng `PROMPTFOO_DISABLE_TELEMETRY=1`.
- Việc dùng dịch vụ từ xa (gửi system prompt và câu trả lời ra ngoài) ghi là việc người dùng quyết ở G2a.

## 4. Khoá API giám khảo (Q-10)

- `python scripts/check_judge_key.py`, exit code 1: "Chưa có khoá API giám khảo".
- Theo `reviews/pm/20261208-q10-khoa-api-giam-khao.md`: mốc mềm trước G1, mốc cứng trước baseline; không chặn các bước hiện tại.
