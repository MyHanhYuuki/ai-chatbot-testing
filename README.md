# AI Chatbot Testing

Dự án xây một chatbot chăm sóc khách hàng có dùng LLM, rồi kiểm thử chatbot đó về độ chính xác, hallucination, tính nhất quán, prompt injection và rò rỉ dữ liệu nhạy cảm.

- **Hệ thống được test**: chatbot chăm sóc khách hàng cơ bản (RAG trên 12 tài liệu chính sách tiếng Việt, 2 tool: tra cứu đơn hàng, tạo yêu cầu đổi trả) cho một cửa hàng giả lập.
- **Trọng tâm**: sản phẩm nhỏ, quy trình tự động end-to-end và kỹ thuật kiểm thử đầy đủ.
- **Công nghệ (đề xuất)**: Python FastAPI, Ollama, promptfoo, Playwright TypeScript.
- **Chuẩn đối chiếu**: OWASP Top 10 for LLM Applications 2026, ISTQB CT-AI v2.0.
- **Cách làm**: pipeline nhiều AI agent, có điểm duyệt ở mỗi gate.
- **Trạng thái**: đang lập kế hoạch.

## Bắt đầu đọc

- [Quy trình dự án](docs/quy-trinh-du-an.md): vai trò từng agent, luồng công việc, các gate duyệt, chỉ số đo, chi phí, rủi ro.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `docs/` | Tài liệu dự án |
| `.claude/agents/` | Định nghĩa các AI agent |
| `approvals/` | Quyết định của trợ lý duyệt tại từng gate |
