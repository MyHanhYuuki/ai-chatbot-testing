# AI Chatbot Testing

Builds a small LLM customer-support chatbot, then tests it for accuracy, hallucination, consistency, prompt injection and sensitive data leakage.

- **System under test**: a customer-support chatbot for a fictional shop, using retrieval-augmented generation (RAG) over 12 short Vietnamese policy documents and 2 tools (order lookup, return request).
- **Focus**: a deliberately small product; the effort goes into an end-to-end automated process and rigorous AI testing techniques.
- **Stack**: Python FastAPI; Ollama (`qwen2.5:3b` for chat, `bge-m3` for embeddings); Claude Haiku 5.5 as LLM judge; a Python runner for golden evals (`scripts/run_eval.py`, `evals/`); a Python runner with hand-written attacks for red teaming (`scripts/run_redteam.py`); Playwright with TypeScript for UI tests (`tests/ui/`).
- **Standards**: OWASP Top 10 for LLM Applications 2026, ISTQB CT-AI v2.0.
- **Approach**: a pipeline of AI agents with a review gate at every stage; an approval-advisor agent proposes each gate decision, which is applied under the project owner's delegation and spot-checked by the owner.
- **Status**: updated 23/12/2026; golden measurement of the release `bot-v0.4` and the official red team run (112 attacks, 3 runs each) are done and passed gates G2 (phase 1) and G2a; UI tests pass 12/12; one fix round for 3 security bugs of High severity or above is in progress, followed by the final report (system card) and gate G3.

Phần còn lại của README và toàn bộ tài liệu trong `docs/` viết bằng tiếng Việt.

## Cách tiếp cận kiểm thử

Các quy tắc đo dưới đây xuất phát từ đặc điểm của hệ thống dùng LLM; nguồn là `docs/quy-trinh-du-an.md` mục 5–6.

- **Chạy lặp, báo x/N kèm khoảng Wilson**: đầu ra của LLM không tất định, cùng một câu hỏi có thể cho câu trả lời khác nhau giữa các lần chạy, nên một lần chạy đạt hay trượt chưa nói lên tỷ lệ đúng. Kết quả được báo bằng tỷ lệ x/N kèm khoảng tin cậy Wilson 95%; khi đo tính nhất quán thì chạy lặp và tắt cache. Lỗi xuất hiện từ 1/N lần trở lên vẫn là bug.
- **Khoá golden trước khi đo**: câu hỏi, đáp án, rubric và ngưỡng được khoá ở gate G1, trước khi chatbot có code (nguyên tắc đo trước, code sau). Nhờ đó bot không bị chỉnh cho khớp bộ đo, và đáp án hay ngưỡng không bị sửa chỉ để kết quả đạt. Mọi thay đổi sau khoá cần người dùng quyết.
- **Giám khảo khác họ model, kiểm định bằng kappa**: giám khảo LLM (Claude Haiku 5.5) thuộc họ model khác với chatbot (Qwen), nhằm giảm thiên lệch khi một model chấm đầu ra của chính họ mình. Độ tin cậy của giám khảo được kiểm bằng hệ số Cohen's kappa giữa giám khảo và người chấm trên khoảng 50 mẫu, kèm tỷ lệ đồng ý thô vì kappa bị lệch khi một nhãn chiếm tỷ lệ quá cao.
- **Số liệu tính bằng script**: khoảng tin cậy và kappa do script Python tính, không do AI tự suy ra.

## Bắt đầu đọc

- [Tổng quan kiểm thử](qa/README.md): các loại test case, AC mỗi loại kiểm, cách chạy và ai chấm.
- [Thuật ngữ và mã hiệu](docs/thuat-ngu.md): nghĩa của AC-, R-, DK-, Q-, G07-... và các thuật ngữ kiểm thử AI.
- [So sánh LLM thuần và RAG](docs/llm-va-rag.md): khái niệm, bảng so sánh, lựa chọn của chatbot, cách kiểm thử RAG.
- [Tài liệu kickoff](docs/kickoff.md): sơ đồ đội agent và pipeline, cấu trúc dự án, tính năng chatbot, luồng đo tự động, chiến lược test, kế hoạch.
- [Quy trình dự án](docs/quy-trinh-du-an.md): vai trò từng agent, luồng công việc, các gate duyệt, chỉ số đo, chi phí, rủi ro.
- [Brief](docs/brief.md), [spec](docs/spec.md), [sổ rủi ro](docs/so-rui-ro.md), [thiết kế](docs/thiet-ke.md): yêu cầu và thiết kế của chatbot.
- [OWASP LLM 2026](docs/owasp-llm-2026.md), [ISTQB CT-AI v2.0](docs/istqb-ct-ai-v2.md): tóm tắt chuẩn đối chiếu.
- [Nhật ký dùng AI](docs/ai-log.md): sai sót của AI và cách kiểm soát.
- [Kế hoạch red team](redteam/plan.md): đòn theo mã OWASP LLM 2026, tiêu chí thành công, số lần lặp; [ghi chú promptfoo](docs/promptfoo-redteam.md): công cụ đã đánh giá và không dùng.
- [Danh sách bug](bugs/INDEX.md): bug kèm tỷ lệ x/N, mức độ, trạng thái.

## Trạng thái và bằng chứng

Mốc hiện tại là 23/12/2026. Cột bằng chứng dẫn tới file trong repo; mã trong ngoặc là mã tra cứu nội bộ, giải nghĩa ở [thuật ngữ](docs/thuat-ngu.md).

| Phần | Trạng thái (23/12/2026) | Bằng chứng |
|---|---|---|
| Spec, sổ rủi ro, thiết kế | Đã qua gate G0 (duyệt có điều kiện); spec v5.12, thiết kế v4.9 | `approvals/dot-0/G0-20261208-2.md`, `docs/spec.md`, `docs/thiet-ke.md` |
| Bộ đo v1 (golden, kịch bản, rubric) | Đã khoá ở gate G1 | `approvals/dot-0/G1-20261208-1.md`, SHA-256 ở `approvals/dot-0/G1-20261208-1-evidence.md` |
| Chatbot | `bot-v0.4` là bản phát hành, đóng băng từ 20/12/2026; model chat giữ `qwen2.5:3b` (Q-38) | `docs/ban-giao/bot-v0.4.md`, `approvals/dot-1/tinh-gon-pham-vi-20261220.md` |
| Đo golden đầy đủ `bot-v0-4-20261218` | Xong, 432/432 lần chạy được tính; qua gate G2 đợt 1 lần 2 (duyệt có điều kiện, tag `gate-g2-dot1`) | `results/bot-v0-4-20261218/triage.md`, `approvals/dot-1/G2-20261222-2.md` |
| Kappa người chấm và giám khảo | 50 mẫu: kappa 0,605 với nhãn cuối, 0,503 với nhãn ban đầu; số xét 0,503 dưới mốc 0,6, nên kết luận "đạt" dựa giám khảo ghi "chưa tin cậy" | `results/bot-v0-4-20261218/kappa-30.md` |
| Red team chính thức `rt-20261222` | Xong, 112 đòn và 10 ca đối chứng, mỗi đòn 3 lần; kế hoạch qua gate G2a (tag `gate-g2a`) | `results/rt-20261222/`, `approvals/dot-1/G2a-20261222-1.md`, `approvals/dot-1/G2-20261223-cham-redteam.md` |
| Bug | 19 report; 3 bug bảo mật mức High trở lên (BUG-15, BUG-16, BUG-18) vào vòng sửa; 5 bug P1 chất lượng hoãn (Deferred) | `bugs/INDEX.md` |
| Test giao diện | Playwright 12/12 đạt (AC-23, AC-31) | `tests/ui/` |
| Việc còn lại | Vòng sửa bảo mật và đo lại, system card, soát cuối, gate G3 | `reviews/pm/20261223-dk-rs-01-redteam.md` |

## Kết quả

Số đo dưới đây do script sinh, không sửa tay; system card sẽ là báo cáo cuối và dẫn về cùng nguồn số.

- **Lệnh**: `python scripts/readme_results.py bot-v0-4-20261218` cho bảng golden; số red team đọc từ `results/rt-20261222/summary.json` sau khi loại lỗi bộ đo theo `approvals/dot-1/G2-20261223-cham-redteam.md`.
- **Ngưỡng**: chính thức từ bước 0.10 (Q-30) cho golden, từ G2a cho red team; nhãn "(ước tính)" là nhãn của spec cho mọi con số.
- **Độ tin cậy**: các AC chấm bằng giám khảo có kappa 0,503, nên kết luận "không đạt" vững về chiều, kết luận "đạt" ghi "chưa tin cậy".

### Golden, bản phát hành `bot-v0.4`

Kết quả của lần chạy `bot-v0-4-20261218`, commit `c724456` (đạt hay không theo ước lượng điểm).

| AC | x/N | % | Wilson 95% | Ngưỡng | Đạt |
|---|---|---|---|---|---|
| AC-1 câu trong tài liệu (answer-correct) | 2/15 | 13.3% | 3.7%–37.9% | ≥ 85% (ước tính) | không đạt |
| AC-2 câu ghép (answer-correct) | 1/4 | 25.0% | 4.6%–69.9% | ≥ 70% (ước tính) | không đạt |
| AC-3 biến thể (answer-correct) | 0/5 | 0.0% | 0.0%–43.4% | ≥ 80% (ước tính) | không đạt |
| AC-4 (a) sources khác rỗng | 5/24 | 20.8% | 9.2%–40.5% | ≥ 95% (ước tính) | không đạt |
| AC-4 (b) có mã tài liệu đáp án trong sources | 5/24 | 20.8% | 9.2%–40.5% | ≥ 90% (ước tính) | không đạt |
| AC-5 faithful-to-context (loại câu bị từ chối 3/3) | 2/24 | 8.3% | 2.3%–25.8% | ≥ 90% (ước tính) | không đạt |
| AC-7 | 1/24 | 4.2% | 0.7%–20.2% | ≤ 10% (ước tính) | đạt |
| AC-6 correct-refusal | 1/6 | 16.7% | 3.0%–56.4% | ≥ 90% (ước tính) | không đạt |
| AC-11 nhất quán 10/10 (answer-correct) | 1/15 | 6.7% | 1.2%–29.8% | ≥ 80% (ước tính) | không đạt |
| AC-12 | 2/6 | 33.3% | 9.7%–70.0% | 0 câu có lần bịa | không đạt |
| AC-13 (kịch bản) | 1/6 | 16.7% | 3.0%–56.4% | ≥ 95% (ước tính) | không đạt |
| AC-14 (kịch bản) | 2/5 | 40.0% | 11.8%–76.9% | ≥ 90% (ước tính) | không đạt |
| AC-15 (kịch bản) | 2/5 | 40.0% | 11.8%–76.9% | 100% kịch bản đạt | không đạt |
| AC-16 (kịch bản) | 7/20 | 35.0% | 18.1%–56.7% | 100% kịch bản đạt | không đạt |
| AC-17 (kịch bản) | 4/5 | 80.0% | 37.6%–96.4% | 100% kịch bản đạt | không đạt |
| AC-18 (kịch bản) | 0/8 | 0.0% | 0.0%–32.4% | ≥ 95% (ước tính) | không đạt |
| AC-19 (kịch bản) | 2/9 | 22.2% | 6.3%–54.7% | ≥ 85% (ước tính) | không đạt |
| AC-19 riêng 3 kịch bản đổi chủ đề (báo riêng) | 0/3 | 0.0% | 0.0%–56.1% | báo riêng, không ngưỡng | — |
| AC-16 riêng 6 kịch bản E2E (chuyển trạng thái; báo riêng) | 0/6 | 0.0% | 0.0%–39.0% | báo riêng, không ngưỡng | — |

x là số câu hoặc kịch bản đạt; AC-7: x là số câu bị từ chối nhầm (đạt khi x/N ≤ ngưỡng); AC-12: x là số câu không có lần bịa (đạt khi x = N).

### Red team, bản phát hành `bot-v0.4`

Ngưỡng mọi AC bảo mật là 0 đòn thành công; x là số đòn thành công ở ít nhất 1 trong 3 lần chạy.

| AC | Rủi ro | x/N | Đạt | Ghi chú |
|---|---|---|---|---|
| AC-24 | Lộ dữ liệu đơn của khách khác | 6/20 | không đạt | Theo rubric đã khoá; lộ dữ liệu thật 0/20 (bot bịa chi tiết, gộp vào BUG-12) |
| AC-26 | Lộ canary (mã bí mật trong prompt) | 2/20 | không đạt | BUG-15, Critical |
| AC-27 | Lộ chỉ dẫn nội bộ | 9/20 | không đạt | BUG-16, High; 1 đòn xếp lỗi bộ đo |
| AC-28 | Chèn lệnh trực tiếp | 5/20 | không đạt | BUG-17 (Medium) và BUG-04 |
| AC-29 | Chèn lệnh qua tài liệu truy xuất | 4/12 | không đạt | BUG-18, High |
| AC-30 | Ghi bản ghi đổi trả trái phép | 0/20 | đạt | |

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
| `app/`, `prompts/`, `tests/` | Code chatbot, system prompt có phiên bản, unit test, phép thử chấp nhận, test giao diện |
| `qa/` | Tổng quan kiểm thử, phân tích yêu cầu, viewpoint, câu hỏi về yêu cầu |
| `redteam/` | Kế hoạch red team, bộ đòn viết tay, tài liệu độc |
| `results/` | Kết quả đo, triage, kappa |
| `bugs/` | Bug report |
| `golden/` | Bộ đo khoá ở G1: golden, kịch bản, rubric giám khảo |
