# Bằng chứng lần 4: ngữ cảnh của giám khảo headless, 08/12/2026

File này ghi phép thử orchestrator chạy để kiểm nghi ngờ trong G0DK2-01 (`reviews/dot-0/dieu-kien-g0-20261208-review-2.md`): giám khảo gọi qua Claude Code headless có bị nạp thêm ngữ cảnh lạ hay không.

- **Phiên bản Claude Code CLI**: 2.1.339 (`claude --version`).
- **Thư mục chạy**: thư mục nháp ngoài repo, không có `CLAUDE.md`.
- **Model**: `claude-haiku-5-5` (trường `modelUsage` của kết quả JSON).
- **Kết luận**: nghi ngờ đúng; cấu hình MCP của người dùng nạp thêm khoảng 10.000 token vào ngữ cảnh giám khảo, tắt được bằng `--strict-mcp-config`.

## 1. Phép thử

Lệnh `claude -p --model claude-haiku-5-5 --no-session-persistence --output-format json --tools "" [tuỳ chọn] --system-prompt "Bạn là giám khảo. Chỉ trả lời PASS hoặc FAIL." "Đáp án: 7 ngày. Bot: 7 ngày. Chấm."`, exit code 0 cả 2 lần.

| Tuỳ chọn thêm | Kết quả | `input_tokens` | `cache_creation_input_tokens` |
|---|---|---|---|
| không | PASS | 2 | 11.002 |
| `--strict-mcp-config` | PASS | 2 | 752 |

- Lần thử đầu tiên (trước đó, không có `--strict-mcp-config`) ghi 802 token tạo bộ nhớ đệm, nên lượng ngữ cảnh lạ thay đổi theo trạng thái kết nối MCP của máy.
- Phần còn lại khoảng 750 token là ngữ cảnh tối thiểu của Claude Code cộng system prompt và câu hỏi (diễn giải).

## 2. Đề xuất ghim đường gọi giám khảo (đưa vào spec mục 4.1.1 trước G1)

- Tuỳ chọn bắt buộc: `--strict-mcp-config`, `--tools ""`, `--disable-slash-commands`, `--no-session-persistence`, `--output-format json`, `--model claude-haiku-5-5`, chạy từ thư mục nháp ngoài repo.
- Ghi phiên bản Claude Code CLI vào `golden/judge/config.json`; trước mỗi lần chạy chính thức so phiên bản và kiểm `cache_creation_input_tokens` của 1 lần gọi mẫu không vượt khoảng 1.000 token cộng độ dài rubric (ngưỡng ước tính).
- Đường headless không đặt được temperature; ghi là giới hạn đã biết, đo ổn định của giám khảo bằng cách chấm lặp một mẫu nhỏ (diễn giải).
