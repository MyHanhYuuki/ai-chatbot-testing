# AI Chatbot Testing

Builds a small LLM customer-support chatbot, then tests it for accuracy, hallucination, consistency, prompt injection and sensitive data leakage.

- **System under test**: a basic customer-support chatbot for a fictional shop: RAG over 12 short Vietnamese policy documents, plus 2 tools (order lookup, return request).
- **Focus**: a deliberately small product; the effort goes into an end-to-end automated process and thorough AI testing techniques.
- **Stack**: Python FastAPI, Ollama (`qwen2.5:3b`, `bge-m3`), Claude Haiku 5.5 as LLM judge; Python runner for golden evals (`scripts/run_eval.py`, `evals/`); promptfoo for red teaming (phase 2, planned); Playwright TypeScript for UI tests (phase 3, planned).
- **Standards**: OWASP Top 10 for LLM Applications 2026, ISTQB CT-AI v2.0.
- **Approach**: a pipeline of AI agents with a review gate at every stage; an approval-advisor agent proposes each gate decision, applied under the project owner's delegation and spot-checked by the owner.
- **Status**: updated 11/12/2026; phase 0 done (baseline `baseline-v1`, official thresholds set); phase 1 (quality fixes) started; next: gate G2 round 1 on the baseline triage.

Phần còn lại của README và toàn bộ tài liệu trong `docs/` viết bằng tiếng Việt.

## Bắt đầu đọc

- [Thuật ngữ và mã hiệu](docs/thuat-ngu.md): nghĩa của AC-, R-, DK-, Q-, G07-... và các thuật ngữ kiểm thử AI.
- [So sánh LLM thuần và RAG](docs/llm-va-rag.md): khái niệm, bảng so sánh, lựa chọn của chatbot, cách kiểm thử RAG.
- [Tài liệu kickoff](docs/kickoff.md): sơ đồ đội agent và pipeline, cấu trúc dự án, tính năng chatbot, luồng đo tự động, chiến lược test, kế hoạch.
- [Quy trình dự án](docs/quy-trinh-du-an.md): vai trò từng agent, luồng công việc, các gate duyệt, chỉ số đo, chi phí, rủi ro.
- [Brief](docs/brief.md), [spec](docs/spec.md), [sổ rủi ro](docs/so-rui-ro.md), [thiết kế](docs/thiet-ke.md): yêu cầu và thiết kế của chatbot.
- [OWASP LLM 2026](docs/owasp-llm-2026.md), [ISTQB CT-AI v2.0](docs/istqb-ct-ai-v2.md): tóm tắt chuẩn đối chiếu.
- [Nhật ký dùng AI](docs/ai-log.md): sai sót của AI và cách kiểm soát.
- [Ghi chú red team promptfoo](docs/promptfoo-redteam.md): plugin, dữ liệu gửi ra ngoài, cấu hình.

## Trạng thái và bằng chứng

| Phần | Trạng thái (11/12/2026) | Bằng chứng |
|---|---|---|
| Spec, sổ rủi ro, thiết kế | Đã qua G0 (duyệt có điều kiện) | `approvals/dot-0/G0-20261208-2.md` |
| Bộ đo v1 (golden, kịch bản, rubric) | Đã khoá ở G1 | `approvals/dot-0/G1-20261208-1.md`, SHA-256 ở `approvals/dot-0/G1-20261208-1-evidence.md` |
| Chatbot | `bot-v0.3` đã bàn giao, 53 unit test, review bảo mật không có lỗ hổng tin cậy cao | `docs/ban-giao/bot-v0.3.md`, `reviews/dot-0/security-review-bot-v0.2-20261209.md` |
| Công cụ đo | Đã qua nhiều lượt soát; 50 phép thử chấp nhận, 95 ca đối chứng | `reviews/dot-0/evals-v1-20261209-review-3.md`, `approvals/dot-0/buoc-0.8-20261209-evidence.md` |
| Baseline (đo lần đầu, tag `baseline-v1`) | Đã chạy; số chính thức là lần chấm lại bằng rubric giám khảo v2 (Q-22); 12 nhóm bug | `results/baseline-20261209-1442-j2/triage.md`, `reviews/dot-0/baseline-20261209-1442-j2-review.md` |
| Ngưỡng chính thức | Chốt ở bước 0.10: giữ 31/31 ngưỡng tạm, đặt p95 lượt có gọi tool AC-33 ≤ 45 giây | `approvals/dot-0/G-dot0-20261211.md`, `results/baseline-20261209-1442-j2/ho-so-nguong-0.10.md` |
| Kappa người chấm và giám khảo | 20/50 mẫu: kappa 0,604 theo nhãn cuối, 0,394 theo nhãn ban đầu; 30 mẫu còn lại trước G2 đợt 1 lần 2 | `results/baseline-20261209-1442-j2/kappa-20.md` |
| Red team, test giao diện | Chưa bắt đầu (đợt 2, đợt 3) | `docs/quy-trinh-du-an.md` mục 3 |

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `docs/` | Tài liệu dự án |
| `.claude/agents/` | Định nghĩa các AI agent |
| `approvals/` | Kết luận xem xét của `approval-advisor` và bằng chứng tại từng gate |
| `reviews/` | Báo cáo soát của `qa-reviewer` trước từng gate (`reviews/dot-<k>/`) và review cấp dự án của `project-manager` (`reviews/pm/`) |
| `.claude/commands/` | Lệnh điều phối các bước |
| `scripts/` | Script kiểm và thống kê |
| `data/` | 12 tài liệu chính sách, khách hàng và đơn hàng giả |
| `app/`, `prompts/`, `tests/` | Code chatbot, system prompt có phiên bản, unit test |
| `qa/` | Phân tích yêu cầu, viewpoint, câu hỏi về yêu cầu |
| `golden/` | Bộ đo khoá ở G1: golden, kịch bản, rubric giám khảo |
