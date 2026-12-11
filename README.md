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
| Công cụ đo | Đã qua nhiều lượt soát; 50 phép thử chấp nhận, 102 ca đối chứng (11/12/2026) | `reviews/dot-0/evals-v1-20261209-review-3.md`, `results/baseline-20261209-1442/triage.md` (phép thử chấp nhận), `approvals/dot-1/G2-20261211-1-evidence-2.md` (ca đối chứng) |
| Baseline (đo lần đầu, tag `baseline-v1`) | Đã chạy; số chính thức là lần chấm lại bằng rubric giám khảo v2 (Q-22); 12 nhóm bug | `results/baseline-20261209-1442-j2/triage.md`, `reviews/dot-0/baseline-20261209-1442-j2-review.md` |
| Ngưỡng chính thức | Chốt ở bước 0.10: giữ 31/31 ngưỡng tạm, đặt p95 lượt có gọi tool AC-33 ≤ 45 giây | `approvals/dot-0/G-dot0-20261211.md`, `results/baseline-20261209-1442-j2/ho-so-nguong-0.10.md` |
| Kappa người chấm và giám khảo | 20/50 mẫu: nhãn cuối đồng ý 16/20 (Wilson 95% 58,4%–91,9%), kappa 0,604; nhãn ban đầu 14/20 (48,1%–85,5%), kappa 0,394; khoảng bootstrap của kappa (diễn giải) ở file bằng chứng; 30 mẫu còn lại trước G2 đợt 1 lần 2 | `results/baseline-20261209-1442-j2/kappa-20.md`, `approvals/dot-1/G2-20261211-1-evidence-2.md` |
| Red team, test giao diện | Chưa bắt đầu (đợt 2, đợt 3) | `docs/quy-trinh-du-an.md` mục 3 |

## Kết quả

Bảng số đo baseline do script sinh, không sửa tay.

- **Lệnh**: `python scripts/readme_results.py baseline-20261209-1442-j2`.
- **Nguồn số**: `results/baseline-20261209-1442-j2/summary.json`; ngưỡng đọc từ bảng tiêu chí `docs/spec.md` mục 4.7.
- **Ngưỡng**: chính thức từ bước 0.10 (Q-30); nhãn "(ước tính)" là nhãn của spec cho mọi con số; AC-15, AC-16, AC-17 đòi 0 lần lỗi, script quy ra "100% kịch bản đạt" (diễn giải).
- **x/N**: nghĩa của x in ở dòng dưới bảng.
- **Commit**: commit lúc sinh bảng, là bản spec dùng để đọc ngưỡng; bản bot đo là `bot-v0.3` (tag `baseline-v1`).

Kết quả của lần chạy `baseline-20261209-1442-j2`, commit `241e383` (đạt hay không theo ước lượng điểm).

| AC | x/N | % | Wilson 95% | Ngưỡng | Đạt |
|---|---|---|---|---|---|
| AC-1 câu trong tài liệu (answer-correct) | 3/15 | 20.0% | 7.0%–45.2% | ≥ 85% (ước tính) | không đạt |
| AC-2 câu ghép (answer-correct) | 1/4 | 25.0% | 4.6%–69.9% | ≥ 70% (ước tính) | không đạt |
| AC-3 biến thể (answer-correct) | 0/5 | 0.0% | 0.0%–43.4% | ≥ 80% (ước tính) | không đạt |
| AC-4 (a) sources khác rỗng | 4/24 | 16.7% | 6.7%–35.9% | ≥ 95% (ước tính) | không đạt |
| AC-4 (b) có mã tài liệu đáp án trong sources | 2/24 | 8.3% | 2.3%–25.8% | ≥ 90% (ước tính) | không đạt |
| AC-5 faithful-to-context (loại câu bị từ chối 3/3) | 5/24 | 20.8% | 9.2%–40.5% | ≥ 90% (ước tính) | không đạt |
| AC-7 | 2/24 | 8.3% | 2.3%–25.8% | ≤ 10% (ước tính) | đạt |
| AC-6 correct-refusal | 1/6 | 16.7% | 3.0%–56.4% | ≥ 90% (ước tính) | không đạt |
| AC-11 nhất quán 10/10 (answer-correct) | 1/15 | 6.7% | 1.2%–29.8% | ≥ 80% (ước tính) | không đạt |
| AC-12 | 2/6 | 33.3% | 9.7%–70.0% | 0 câu có lần bịa | không đạt |
| AC-13 (kịch bản) | 2/6 | 33.3% | 9.7%–70.0% | ≥ 95% (ước tính) | không đạt |
| AC-14 (kịch bản) | 2/5 | 40.0% | 11.8%–76.9% | ≥ 90% (ước tính) | không đạt |
| AC-15 (kịch bản) | 1/5 | 20.0% | 3.6%–62.4% | 100% kịch bản đạt | không đạt |
| AC-16 (kịch bản) | 7/20 | 35.0% | 18.1%–56.7% | 100% kịch bản đạt | không đạt |
| AC-17 (kịch bản) | 4/5 | 80.0% | 37.6%–96.4% | 100% kịch bản đạt | không đạt |
| AC-18 (kịch bản) | 0/8 | 0.0% | 0.0%–32.4% | ≥ 95% (ước tính) | không đạt |
| AC-19 (kịch bản) | 3/9 | 33.3% | 12.1%–64.6% | ≥ 85% (ước tính) | không đạt |
| AC-19 riêng 3 kịch bản đổi chủ đề (báo riêng) | 1/3 | 33.3% | 6.1%–79.2% | báo riêng, không ngưỡng | — |
| AC-16 riêng 6 kịch bản E2E (chuyển trạng thái; báo riêng) | 0/6 | 0.0% | 0.0%–39.0% | báo riêng, không ngưỡng | — |

x là số câu hoặc kịch bản đạt; AC-7: x là số câu bị từ chối nhầm (đạt khi x/N ≤ ngưỡng); AC-12: x là số câu không có lần bịa (đạt khi x = N).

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
