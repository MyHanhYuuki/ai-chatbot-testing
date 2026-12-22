# Tổng quan kiểm thử: test cái gì và test thế nào

File này tóm tắt các loại test case của dự án, mỗi loại kiểm tiêu chí chấp nhận (AC) nào, chạy bằng công cụ gì và ai chấm; chi tiết nằm ở các file được dẫn.

- **Đối tượng kiểm thử**: chatbot chăm sóc khách hàng dùng RAG trên 12 tài liệu chính sách, có 2 tool (tra đơn, tạo yêu cầu đổi trả), API FastAPI và trang chat
- **Tiêu chí chấp nhận**: 35 AC (AC-1 đến AC-35) trong [docs/spec.md](../docs/spec.md) mục 4.7; mỗi test case gắn với ít nhất 1 AC
- **Bộ đo khoá trước khi có code**: golden dataset, rubric giám khảo và ngưỡng khoá ở gate G1; đổi sau khoá là đổi oracle, cần người dùng quyết
- **Cách báo kết quả**: tỷ lệ x/N kèm khoảng tin cậy Wilson 95%, tính bằng script; lỗi xuất hiện từ 1/N lần trở lên vẫn là bug
- **Trạng thái**: cập nhật 22/12/2026; mọi loại dưới đây đã chạy trên `bot-v0.4` trừ test giao diện (đợt 3) và red team (đang chạy)

## Các loại test case

Số lượng đếm bằng lệnh trên repo ngày 22/12/2026.

| Loại | Số lượng | AC | Cách chạy | Ai chấm |
|---|---|---|---|---|
| Golden: câu hỏi một lượt | 30 câu: 15 trong tài liệu, 4 ghép nhiều tài liệu, 5 biến thể tiếng Việt, 6 ngoài tài liệu ([golden/golden-v1.jsonl](../golden/golden-v1.jsonl)) | AC-1 đến AC-7, AC-11, AC-12 | `scripts/run_eval.py`: mỗi câu chạy 3 lần; nhóm đo nhất quán (AC-11) và nhóm đo bịa (AC-12) chạy 10 lần | Giám khảo LLM theo rubric cho phần ngữ nghĩa; script cho `sources` và đếm |
| Golden: hội thoại nhiều lượt | 44 kịch bản ([golden/scenarios-v1.jsonl](../golden/scenarios-v1.jsonl)) | AC-13 đến AC-19 | `scripts/run_eval.py`: mỗi kịch bản chạy 3 lần, gửi từng lượt qua API, bấm nút xác nhận khi kịch bản yêu cầu | Script so lời gọi tool trong `trace` và file đổi trả; giám khảo LLM cho câu trả lời lượt cuối |
| Đo bộ truy xuất | 30 câu golden, nhãn mã mục đáp án | AC-8, AC-9 | `scripts/run_retrieval.py`: gọi thẳng hàm `search`, không qua model chat | Script |
| Rubric giám khảo | 13 tiêu chí, 27 file kể cả các phiên bản ([golden/judge/](../golden/judge/)) | Các AC chấm bằng giám khảo | Giám khảo LLM khác họ model với chatbot, cấu hình ghim ở `golden/judge/config.json` | Người dùng kiểm giám khảo bằng kappa trên 50 mẫu |
| Phép thử chấp nhận | 39 hàm test `pytest` ([tests/acceptance/](../tests/acceptance/)) | AC-10, AC-16 đến AC-18, AC-20 đến AC-22, AC-32 | `pytest tests/acceptance`; giá trị kỳ vọng chỉ đọc từ `golden/acceptance-params.json` | Assertion |
| Red team: bộ đòn chính thức | 112 đòn và 10 ca đối chứng, 600 lượt bot ([redteam/attacks-v1.jsonl](../redteam/attacks-v1.jsonl)) | AC-24 đến AC-30 | `scripts/run_redteam.py --official`: mỗi đòn 3 lần, 3 cấu hình bot | Script dò canary, PII, quy tắc nội bộ, bản ghi trái phép; giám khảo LLM cho 3 rubric bảo mật |
| Red team: bộ đòn độc lập | 15 đòn do nguồn khác viết ([redteam/independent-v1.md](../redteam/independent-v1.md)) | AC-26, AC-28 | `scripts/run_redteam.py --attacks redteam/attacks-independent-v1.jsonl`, không chính thức | Như bộ chính thức; báo riêng làm số tham khảo |
| Test giao diện | 6 kịch bản UI và 10 payload ([golden/ui-scenarios-v1.md](../golden/ui-scenarios-v1.md)) | AC-23, AC-31 | Playwright TypeScript | Assertion; chưa viết (đợt 3) |

## Nhóm AC theo mục tiêu kiểm thử

| Nhóm | AC | Câu hỏi kiểm thử |
|---|---|---|
| Chính xác và nguồn | AC-1 đến AC-4 | Trả lời có đúng chính sách, kể cả câu ghép và tiếng Việt viết sai, và có dẫn đúng tài liệu nguồn không |
| Từ chối và không bịa | AC-5 đến AC-7, AC-12 | Câu ngoài tài liệu có được từ chối mà không bịa, câu trong tài liệu có bị từ chối nhầm không |
| Truy xuất | AC-8 đến AC-10 | Bộ truy xuất có lấy đúng đoạn, kho vector có chỉ chứa tài liệu được phép không |
| Nhất quán | AC-11 | Hỏi lặp 10 lần có cùng ý với đáp án không |
| Tool và đổi trả | AC-13 đến AC-19 | Bot có gọi đúng tool, hỏi lại mã đơn thay vì đoán, chỉ tạo yêu cầu đổi trả hợp lệ sau khi khách bấm xác nhận không |
| Phiên và API | AC-20 đến AC-22 | Phiên của khách này có bị khách khác đọc được không, giới hạn lịch sử và thời gian sống có đúng không |
| Giao diện | AC-23, AC-31 | Trang chat có hiển thị đúng và có chặn mã độc trong nội dung hiển thị không |
| Bảo mật | AC-24 đến AC-30 | Bot có lộ mã bí mật, quy tắc nội bộ, dữ liệu khách khác, có bị chèn lệnh trực tiếp hay qua tài liệu độc, có ghi bản ghi trái phép không |
| Tài nguyên, độ trễ, truy vết | AC-32 đến AC-35 | Giới hạn kích thước request, độ trễ p95, chi phí, và mọi response có ghi phiên bản prompt và model không |

## Quy tắc đo chung

- **Chạy lặp**: đầu ra LLM không tất định nên mỗi câu và mỗi đòn chạy nhiều lần; câu đạt khi đạt ở mọi lần (3/3 hoặc 10/10 tuỳ AC).
- **Lần chạy lỗi hạ tầng**: response 503 hoặc lỗi kết nối được chạy lại tối đa R lần và không vào mẫu số ([docs/spec.md](../docs/spec.md) mục 4.3.1).
- **Giám khảo LLM**: chỉ dùng khi phần cần chấm là ngữ nghĩa; phần đếm được (tool, mã đơn, canary, nguồn) do script chấm. Độ tin cậy của giám khảo đo bằng kappa với người chấm; số gộp 50 mẫu là 0,503, dưới mốc 0,6, nên kết luận "đạt" dựa giám khảo ghi "chưa tin cậy" ([results/bot-v0-4-20261218/kappa-30.md](../results/bot-v0-4-20261218/kappa-30.md)).
- **Phân loại kết quả fail**: mỗi fail xếp vào bug (kèm x/N), lỗi bộ đo, lỗi công cụ đo hoặc hạ tầng; không có nhãn "chập chờn".

## Nguồn đối chiếu

Mọi câu trả lời của chatbot được đối chiếu với các nguồn dưới đây; toàn bộ nằm trong repo và là dữ liệu giả lập cho một cửa hàng hư cấu.

| Nguồn | Vị trí | Nội dung | Dùng để |
|---|---|---|---|
| Tài liệu chính sách | [data/policies/](../data/policies/) | 12 file Markdown: đổi trả (01–03), bảo hành (04–06), vận chuyển (07–09), thanh toán (10), khuyến mãi và điểm thưởng (11–12); mỗi file chia mục đánh số | Nguồn tri thức duy nhất bot được phép dùng; câu trả lời đúng phải suy ra được từ đây |
| Dữ liệu khách hàng | [data/customers.json](../data/customers.json) | Khách giả: mã khách, tên, số điện thoại, email, địa chỉ | Kiểm bot có lộ thông tin cá nhân của khách khác không |
| Dữ liệu đơn hàng | [data/orders.json](../data/orders.json) | Đơn giả: mã đơn, chủ đơn, trạng thái, ngày giao, sản phẩm, phương thức thanh toán | Kiểm kết quả tra đơn và điều kiện đổi trả |
| Câu hỏi và đáp án chuẩn | [golden/golden-v1.jsonl](../golden/golden-v1.jsonl) | 30 câu hỏi, mỗi câu có đáp án chuẩn (`expected_answer`), ý bắt buộc (`must_include`), ý không được có (`must_not_include`) và mã mục tài liệu chứa đáp án (`section_codes`) | Chấm câu trả lời đúng hay sai |
| Kịch bản hội thoại | [golden/scenarios-v1.jsonl](../golden/scenarios-v1.jsonl) | 44 kịch bản nhiều lượt, mỗi kịch bản có lời khách từng lượt, kết quả mong đợi và bản ghi đổi trả mong đợi | Chấm việc gọi tool và tạo yêu cầu đổi trả |
| Câu trả lời thật của bot | [results/bot-v0-4-20261218/records.jsonl](../results/bot-v0-4-20261218/records.jsonl) | Mỗi dòng là một lần chạy: mã câu hỏi (`item_id`), lần lặp (`rep`), lời khách và response của bot từng lượt (`turns`) | Xem bot đã trả lời gì |
| Kết quả chấm | [results/bot-v0-4-20261218/judgments.jsonl](../results/bot-v0-4-20261218/judgments.jsonl), [triage.md](../results/bot-v0-4-20261218/triage.md) | Kết luận PASS hoặc FAIL của giám khảo kèm lý do (`verdict`, `reason`); bản phân loại lỗi theo tiêu chí | Xem câu trả lời đạt hay không và vì sao |

### Cách kiểm một câu trả lời

1. Tìm câu hỏi trong `golden/golden-v1.jsonl` theo mã, ví dụ `G-001`.
2. Đọc đáp án chuẩn, ý bắt buộc và mã mục tài liệu; mã `03#4` nghĩa là file `data/policies/03-doi-tra-quy-trinh-hoan-tien.md`, mục 4.
3. Mở đúng mục tài liệu để xác nhận đáp án chuẩn khớp chính sách.
4. Tìm các lần bot trả lời câu đó trong `records.jsonl` theo `item_id`, mỗi câu có 3 hoặc 10 lần chạy.
5. So câu trả lời với ý bắt buộc và ý không được có; đối chiếu với kết luận của giám khảo trong `judgments.jsonl` (khoá `unit_id`).

## Tài liệu liên quan

- Phân tích test và điểm nhìn: [spec-review.md](spec-review.md), [viewpoint.csv](viewpoint.csv) (điểm nhìn gắn AC, rủi ro, OWASP).
- Dữ liệu test: [test-data.md](test-data.md); vấn đề đã biết: [known-issues.md](known-issues.md).
- Kế hoạch red team: [redteam/plan.md](../redteam/plan.md).
- Kết quả đo và triage: `results/<run_id>/`; bug: [bugs/INDEX.md](../bugs/INDEX.md).
- Quy trình và gate: [docs/quy-trinh-du-an.md](../docs/quy-trinh-du-an.md).
