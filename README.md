# AI Chatbot Testing

Builds a small LLM customer-support chatbot, then tests it for accuracy, hallucination, consistency, prompt injection and sensitive data leakage.

- **System under test**: a basic customer-support chatbot for a fictional shop: RAG over 12 short Vietnamese policy documents, plus 2 tools (order lookup, return request).
- **Focus**: a deliberately small product; the effort goes into an end-to-end automated process and thorough AI testing techniques.
- **Stack (proposed)**: Python FastAPI, Ollama, promptfoo, Playwright TypeScript.
- **Standards**: OWASP Top 10 for LLM Applications 2026, ISTQB CT-AI v2.0.
- **Approach**: a pipeline of AI agents with a review gate at every stage; the project owner approves each gate.
- **Status**: phase 0, writing the spec and risk register (gate G0).

Phần còn lại của README và toàn bộ tài liệu trong `docs/` viết bằng tiếng Việt.

## Bắt đầu đọc

- [Quy trình dự án](docs/quy-trinh-du-an.md): vai trò từng agent, luồng công việc, các gate duyệt, chỉ số đo, chi phí, rủi ro.
- [Brief](docs/brief.md), [spec](docs/spec.md), [sổ rủi ro](docs/so-rui-ro.md), [thiết kế](docs/thiet-ke.md): yêu cầu và thiết kế của chatbot.
- [OWASP LLM 2026](docs/owasp-llm-2026.md), [ISTQB CT-AI v2.0](docs/istqb-ct-ai-v2.md): tóm tắt chuẩn đối chiếu.
- [Nhật ký dùng AI](docs/ai-log.md): sai sót của AI và cách kiểm soát.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `docs/` | Tài liệu dự án |
| `.claude/agents/` | Định nghĩa các AI agent |
| `approvals/` | Kết luận xem xét của `approval-advisor` và bằng chứng tại từng gate |
| `reviews/` | Báo cáo soát của `qa-reviewer` trước từng gate |
| `scripts/` | Script kiểm và thống kê |
