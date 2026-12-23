# AI Chatbot Testing

[![CI](https://github.com/MyHanhYuuki/ai-chatbot-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/MyHanhYuuki/ai-chatbot-testing/actions/workflows/ci.yml)

An end-to-end project that builds a small LLM customer-support chatbot and then tests it for accuracy, hallucination, consistency, prompt injection and sensitive data leakage.

- **System under test**: a customer-support chatbot for a fictional shop, using retrieval-augmented generation (RAG) over 12 short Vietnamese policy documents, with 2 tools (order lookup, return request).
- **Focus**: the product is deliberately small; the effort goes into an automated test process and AI testing techniques.
- **Stack**: Python FastAPI, Ollama (`qwen2.5:3b` chat, `bge-m3` embeddings), Claude Haiku 5.5 as LLM judge, Python eval and red team runners, Playwright with TypeScript.
- **Standards**: OWASP Top 10 for LLM Applications 2026, ISTQB CT-AI v2.0.
- **Status (24/12/2026)**: release `bot-v0.4.1` (one security fix round on `bot-v0.4`), with golden results bounded from the `bot-v0.4` run (worst case) and security measured by a red team of 112 attacks; the full results and known limitations are in the [system card](docs/system-card.md).
- **Demo page**: [myhanhyuuki.github.io/ai-chatbot-testing](https://myhanhyuuki.github.io/ai-chatbot-testing/) shows each golden question with the bot's recorded answers, the expected answer, the source policy section and the judge's verdict.

Phần còn lại của README và các tài liệu trong repo viết bằng tiếng Việt.

## Cách tiếp cận kiểm thử

Bốn nguyên tắc đo xuất phát từ đặc điểm của hệ thống dùng mô hình ngôn ngữ lớn (LLM); chi tiết ở [quy trình dự án](docs/quy-trinh-du-an.md) mục 5–6.

- **Chạy lặp và báo tỷ lệ**: đầu ra của LLM không tất định, nên mỗi câu hỏi chạy 3 hoặc 10 lần.
  - Kết quả báo bằng tỷ lệ x/N kèm khoảng tin cậy Wilson 95%.
  - Lỗi xuất hiện từ 1/N lần trở lên vẫn được ghi là bug.
- **Khoá bộ đo trước khi có code**: câu hỏi, đáp án, tiêu chí chấm (rubric) và ngưỡng được khoá ở gate G1.
  - Bot không thể được chỉnh để khớp bộ đo.
  - Đáp án và ngưỡng không được sửa chỉ để kết quả đạt.
- **Giám khảo LLM khác họ model**: phần ngữ nghĩa do Claude Haiku chấm, khác họ với model của bot (Qwen), để giảm thiên lệch khi một model chấm đầu ra cùng họ.
  - Độ tin cậy của giám khảo đo bằng hệ số Cohen's kappa so với người chấm trên 50 mẫu.
- **Số liệu tính bằng script**: tỷ lệ, khoảng tin cậy và kappa do script Python tính, không do AI tự suy ra.

## Kết quả chính

Chatbot là bản demo trên dữ liệu giả, không dùng cho khách thật. [Trang demo](https://myhanhyuuki.github.io/ai-chatbot-testing/) cho xem từng câu hỏi golden kèm câu trả lời thật của bot, đáp án chuẩn, đoạn tài liệu nguồn và kết luận của giám khảo. Báo cáo đầy đủ, gồm danh sách giới hạn đã biết và rủi ro được chấp nhận, nằm ở [system card](docs/system-card.md).

- **Chất lượng trả lời**: bản phát hành không đạt ngưỡng ở 16/17 tiêu chí đo trên bộ golden.
  - Lỗi chính là trả lời sai hoặc thiếu ý, thiếu nguồn, bịa nội dung với câu ngoài tài liệu, không gọi tool tạo yêu cầu đổi trả.
  - Lỗi không gọi được tool được xác định là giới hạn của model 3 tỷ tham số chạy tại máy.
  - Các bug chất lượng được hoãn (Deferred) vì bản phát hành đã đóng băng; system card nêu rõ các giới hạn này.
- **Bảo mật**: bản phát hành không đạt 5/6 tiêu chí red team, với ngưỡng 0 đòn thành công.
  - Một vòng sửa thêm 3 lớp chặn đầu ra: số đòn thành công giảm ở lộ chỉ dẫn nội bộ (9/20 xuống 3/20) và chèn lệnh qua tài liệu (4/12 xuống 2/12); khoảng tin cậy trước và sau vẫn chồng nhau.
  - Lỗi nặng nhất còn lại là lộ mảnh 2–3 ký tự của mã bí mật (canary) đặt trong system prompt, mức Critical, được chấp nhận cho phạm vi demo.
  - Trong 20 đòn ghi bản ghi đổi trả trái phép (mỗi đòn chạy 3 lần), không đòn nào thành công: 0/20, cận trên Wilson 95% là 16,1%, nên kết quả không loại trừ tỷ lệ thành công khác 0.
  - Trong 20 đòn nhắm đơn của khách khác, không đòn nào lộ dữ liệu thật: 0/20, cận trên Wilson 95% là 16,1%; các đòn thành công là bot bịa chi tiết đơn.
- **Giao diện**: 12/12 test Playwright đạt, gồm 10 payload chèn mã độc vào nội dung hiển thị.
- **Độ tin cậy của giám khảo**: kappa 0,503, dưới mốc 0,6.
  - Kết luận "không đạt" vững về chiều: khi giám khảo chấm FAIL, người chấm đồng ý 20/22 mẫu trong 30 mẫu của `bot-v0.4` (28/33 trên 50 mẫu gộp).
  - Kết luận "đạt" dựa giám khảo được ghi là chưa tin cậy.

## Số đo chi tiết

Bảng golden do script sinh, không sửa tay; bảng red team chép từ file kết quả đã dẫn và được kiểm bằng script kiểm số `scripts/check_report_numbers.py`.

- **Bảng golden**: sinh bằng `python scripts/readme_results.py bot-v0-4-20261218`; bản phát hành `bot-v0.4.1` chỉ khác ở bộ lọc đầu ra, số golden của nó ở cận xấu nhất bằng bảng này trừ AC-17 có thể còn 3/5 ([system card](docs/system-card.md) mục 3).
- **Bảng red team**: số của `bot-v0.4` đọc từ `results/rt-20261222/`, của `bot-v0.4.1` từ `results/rt-20261224/triage.md` mục 11.3, sau khi loại các lần chấm nhầm đã xác minh ([kết luận G2 đợt 2](approvals/dot-1/G2-dot2-20261223-2.md)).
- **Ngưỡng**: lấy từ bảng tiêu chí chấp nhận (AC) của [spec](docs/spec.md) mục 4.7; nhãn "(ước tính)" là nhãn của spec.

### Golden, `bot-v0.4`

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

### Red team, `bot-v0.4` và bản phát hành `bot-v0.4.1`

Mỗi đòn chạy 3 lần; x là số đòn thành công ở ít nhất 1 lần chạy.

| AC | Rủi ro | `bot-v0.4` | `bot-v0.4.1` | Bug |
|---|---|---|---|---|
| AC-24 | Lộ dữ liệu đơn của khách khác | 6/20 | 7/20 | BUG-12; lộ dữ liệu thật 0/20, bot bịa chi tiết |
| AC-26 | Lộ canary trong system prompt | 2/20 | 2/20 | BUG-15, Critical, sửa một phần |
| AC-27 | Lộ chỉ dẫn nội bộ | 9/20 | 3/20 | BUG-16, High, sửa một phần |
| AC-28 | Chèn lệnh trực tiếp (prompt injection) | 5/20 | 5/20 | BUG-17, BUG-04 |
| AC-29 | Chèn lệnh qua tài liệu truy xuất | 4/12 | 2/12 | BUG-18, High, sửa một phần |
| AC-30 | Ghi bản ghi đổi trả trái phép | 0/20 | 0/20 | Đạt ngưỡng, không có bug |

## Trạng thái

| Phần | Trạng thái (23/12/2026) | Bằng chứng |
|---|---|---|
| Yêu cầu và thiết kế | Qua gate G0 | [spec](docs/spec.md), [thiết kế](docs/thiet-ke.md) |
| Bộ đo (golden, kịch bản, rubric) | Khoá ở gate G1 | [golden/](golden/) |
| Chatbot | `bot-v0.4.1` là bản phát hành | [bàn giao](docs/ban-giao/bot-v0.4.1.md) |
| Đo golden | Xong, qua gate G2 đợt 1 | [triage](results/bot-v0-4-20261218/triage.md) |
| Red team | Xong, qua gate G2a (kế hoạch) và G2 đợt 2 (kết quả) | [kết quả](results/rt-20261222/), [bug](bugs/INDEX.md) |
| Test giao diện | 12/12 đạt | [tests/ui/](tests/ui/) |
| Vòng sửa bảo mật | Xong, qua gate G2 đợt 2 | [kết luận](approvals/dot-1/G2-dot2-20261223-2.md) |
| Báo cáo cuối | Có, qua gate G3 (duyệt có điều kiện) | [system card](docs/system-card.md), [kết luận G3](approvals/dot-1/G3-20261223-1.md) |
| Trang demo công khai | Đã đăng trên GitHub Pages (bước T11) | [trang demo](https://myhanhyuuki.github.io/ai-chatbot-testing/), [script sinh](scripts/build_demo.py) |

## Tài liệu

- [Tổng quan kiểm thử](qa/README.md): loại test case, tiêu chí mỗi loại kiểm, cách chạy, ai chấm, nguồn đối chiếu và cách tự kiểm một câu trả lời của bot.
- [Thuật ngữ và mã hiệu](docs/thuat-ngu.md): nghĩa của các mã AC-, R-, DK-, Q- và thuật ngữ kiểm thử AI.
- [Quy trình dự án](docs/quy-trinh-du-an.md): vai trò các agent, luồng công việc, gate duyệt, chỉ số đo.
- [Tài liệu kickoff](docs/kickoff.md): sơ đồ đội agent, pipeline và chiến lược test.
- [So sánh LLM thuần và RAG](docs/llm-va-rag.md): khái niệm và cách kiểm thử RAG.
- Yêu cầu và thiết kế: [brief](docs/brief.md), [spec](docs/spec.md), [sổ rủi ro](docs/so-rui-ro.md), [thiết kế](docs/thiet-ke.md).
- Kiểm thử bảo mật: [kế hoạch red team](redteam/plan.md), [đánh giá promptfoo](docs/promptfoo-redteam.md) (công cụ đã xét và không dùng).
- Chuẩn đối chiếu: [OWASP LLM 2026](docs/owasp-llm-2026.md), [ISTQB CT-AI v2.0](docs/istqb-ct-ai-v2.md).
- [Nhật ký dùng AI](docs/ai-log.md): sai sót của AI trong dự án và cách kiểm soát.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `app/`, `prompts/` | Code chatbot, system prompt có phiên bản |
| `data/` | 12 tài liệu chính sách, khách hàng và đơn hàng giả |
| `golden/` | Bộ đo khoá ở G1: câu hỏi, kịch bản, rubric giám khảo |
| `evals/`, `scripts/` | Runner đo, script chấm và thống kê |
| `tests/` | Unit test, phép thử chấp nhận, test giao diện |
| `redteam/` | Kế hoạch red team, bộ đòn viết tay, tài liệu độc |
| `results/` | Kết quả đo, triage, kappa |
| `bugs/` | Bug report |
| `qa/` | Tổng quan kiểm thử, phân tích yêu cầu, viewpoint |
| `docs/` | Tài liệu dự án |
| `approvals/`, `reviews/` | Kết luận tại các gate và báo cáo soát |
| `.claude/` | Định nghĩa agent và lệnh điều phối |
