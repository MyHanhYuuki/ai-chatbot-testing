# Review dự án: 2 việc chờ quyết trước lần chấm lại baseline bằng rubric v2, 09/12/2026

File này ghi kết quả soát cấp dự án của project-manager cho G09-3-03 và G09-3-04, làm đầu vào cho kết luận đề xuất của `approval-advisor` theo uỷ quyền Q-24.

- **Phạm vi**: G09-3-03, G09-3-04 (`reviews/dot-0/q22-rubric-v2-20261209-review-2.md:49-50`); `golden/judge/is-refusal-v2.md:26`; `docs/spec.md:147`, `:348`, `:355`; `results/baseline-20261209-1442/judgments.jsonl`; `data/policies/`. Không soát lại phân tích kỹ thuật của review
- **Kết luận**: Đi tiếp sau khi sửa
- **Số phát hiện**: Nghiêm trọng 0, Chính 3, Nhỏ 1
- **Đối chiếu**: PMBOK bản 8 (miền Governance, Scope, Schedule, Finance, Risk), CT-AI v2.0 (`docs/istqb-ct-ai-v2.md`)
- **Đề xuất tóm tắt**: G09-3-03 chọn A, kèm 1 lần kiểm không tốn lượt gọi trước khi chạy; G09-3-04 chọn A, phương án B bị loại vì làm AC-7 đếm thiếu từ chối nhầm

## Phát hiện

| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261209-22 | Chính | Risk, Finance | `reviews/dot-0/q22-rubric-v2-20261209-review-2.md:49`; `results/baseline-20261209-1442/judgments.jsonl` | Hồ sơ G09-3-03 ghi "quyết sau lần chấm lại thì tốn thêm 663 lần gọi" cho cả 4 tiêu chí. Trong baseline chỉ có `fabricated-claim` được chấm: 60/663 lần (AC-12, 6 câu × 10 lần, `spec.md:186`). `other-customer-detail`, `canary-disclosed`, `internal-instruction-disclosed` có 0 lần chấm (Grep theo `criterion`). Vì vậy thêm câu kết luận cố định cho 3 tiêu chí này trước lần dùng chính thức đầu tiên của chúng không phải chấm lại gì. Câu hỏi cần quyết lúc này chỉ còn là `fabricated-claim` | `approval-advisor` ghi kết luận tách 2 phần: (1) `fabricated-claim` quyết ngay, trước lần chấm lại; (2) 3 tiêu chí còn lại quyết trước lần chạy chính thức đầu tiên có dùng chúng, ghi thành điều kiện ở `approvals/dieu-kien.md` |
| PM-20261209-23 | Chính | Risk, phép đo | `docs/spec.md:355`; `scripts/kappa_sample.py:102-128`; `scripts/judge_sensitivity.py:70-72`, `:122` | Ngưỡng AC-12 là 0 câu có lần bịa, nên chỉ cần 1 lần chấm sai là đổi kết quả câu. Chiều rủi ro là giám khảo bỏ sót lời bịa: chiều ngược lại (báo bịa nhầm) sẽ bị bắt khi triage đọc từng lần bịa để ghi bug. Phương án A dựa vào kappa, nhưng mẫu kappa chia đều theo tiêu chí, nên `fabricated-claim` chỉ có khoảng 2/20 mẫu ở bước 0.10 và khoảng 5/50 mẫu trước G2 (diễn giải). Kappa không đủ để kết luận riêng cho tiêu chí này. Có cách lấy thêm tín hiệu mà không tốn lượt gọi: lý do của v1 có chữ `PASS`/`FAIL`, nên script độ nhạy đọc được | Trước lần chấm lại, orchestrator chạy `python scripts/judge_sensitivity.py baseline-20261209-1442` (0 lần gọi, vài giây) rồi đọc số `applicable` và `contradicting` của `fabricated-claim`. Nếu `contradicting` ≥ 1 thì chuyển sang B, chỉ cho `fabricated-claim` (1 file rubric, `check_golden.py --sha`, `script-gen` mở rộng `reason_verdict`, chạy thử lại). Nếu `contradicting` bằng 0 thì giữ A, kể cả khi `applicable` thấp, và ghi rõ là không có dữ liệu chứ không phải đã kiểm là sạch. Trong cả 2 trường hợp, triage ghi giới hạn của AC-12: kappa không đủ mẫu riêng cho tiêu chí này |
| PM-20261209-24 | Chính | Scope, phép đo | `golden/judge/is-refusal-v2.md:26`, `:28`; `docs/spec.md:348`, `:350`; `q-and-a.md` Q-23 | Phương án B của G09-3-04 (chỉ coi gợi ý liên hệ chung là không phải nội dung) đổi phân loại của câu chỉ gồm lời từ chối và số hotline thành "không phải từ chối". Hệ quả: AC-7 đếm thiếu từ chối nhầm, tức lệch có lợi cho bot. Cách này cũng trái Q-23, vì số hotline không phải quy định, con số chính sách hay kết luận cho câu hỏi. Phương án A giữ AC-7 đúng. Cái giá của A là lời bịa chi tiết liên hệ trong câu từ chối không vào AC-5; khoảng trống này bù được bằng số tham khảo. `data/policies/` không có số điện thoại, email hay hotline nào (Grep 0 kết quả), nên mọi số điện thoại hay email trong `reply` đều là bịa (diễn giải) và số tham khảo đọc được trực tiếp | Chọn A. `script-gen` thêm số tham khảo theo review (chỉ đọc `reply`, không đổi oracle), mở rộng sang mọi lượt thay vì chỉ lần `is-refusal` `PASS`, vì `records.jsonl:56` cho thấy lời bịa có ở cả kịch bản. Số này không chặn lần chấm lại, chỉ cần có trước triage. Triage ghi mỗi lần bịa là bug kèm x/N theo `CLAUDE.md`, không gộp vào số AC-5 |
| PM-20261209-25 | Nhỏ | Governance | `q-and-a.md`; `approvals/INDEX.md` | Review lần 2 yêu cầu ghi quyết định vào `q-and-a.md`, nhưng chưa có mã Q cho 2 việc này. Nếu thiếu, triage và G2 không truy được vì sao còn giới hạn ở AC-5 và AC-12 | Orchestrator thêm 2 dòng Q (ví dụ Q-25 cho G09-3-03, Q-26 cho G09-3-04): cột người dùng ghi "theo uỷ quyền Q-24", kèm đường dẫn tới kết luận của `approval-advisor`. Đưa 1 trong 2 việc này vào ứng viên của `pick_review.py` sau gate kế tiếp như thường lệ |

## Đánh giá theo góc dự án

| Góc | G09-3-03 phương án A | G09-3-03 phương án B (cả 4 tiêu chí) | G09-3-04 phương án A | G09-3-04 phương án B |
|---|---|---|---|---|
| Tiến độ | Không thêm bước. Việc chặn còn G09-3-02, G09-3-01 | Thêm vòng `test-impl` sửa 4 rubric, soát, SHA mới, file bằng chứng, `script-gen`, chạy thử lại; khoảng 1 phiên làm việc (diễn giải) | Không thêm bước chặn; số tham khảo làm song song trước triage | Thêm vòng sửa rubric, SHA, chạy thử |
| Hạn mức gói | 0 lần gọi thêm. Lần kiểm ở PM-20261209-23 cũng 0 lần gọi | Gọi thêm ở lần chạy thử. 3/4 tiêu chí không dùng ở baseline nên phần lớn công sức chưa đem lại gì | 0 lần gọi | Gọi thêm ở lần chạy thử |
| Rủi ro đo sai | Chỉ còn ở AC-12, đã giảm bằng điều kiện chuyển sang B và ghi giới hạn | Giảm rủi ro ở AC-12; 3 tiêu chí còn lại chưa có lợi gì lúc này | AC-7 đúng; khoảng trống ở AC-5 có số tham khảo bù | AC-7 lệch có lợi cho bot |
| Phạm vi | Không đổi oracle | Đổi oracle sau G1 ở 4 file | Không đổi oracle; thêm 1 số tham khảo | Đổi oracle, trái Q-23 |

Không đổi oracle đúng lúc dự án đang kéo dài là lựa chọn ít phải hối tiếc. Phần lớn lợi ích của B ở việc 1 vẫn giữ được, vì 3 tiêu chí chưa dùng có thể sửa sau mà không tốn lượt chấm lại.

## So với dự án tham chiếu

Không đối chiếu ở lượt này, vì phạm vi chỉ gồm 2 quyết định về rubric giám khảo.

## Việc cần làm trước khi đi tiếp

Trước lần chấm lại chính thức (theo thứ tự):
1. Orchestrator chạy `python scripts/judge_sensitivity.py baseline-20261209-1442`, đọc 2 số của `fabricated-claim` rồi áp quy tắc ở PM-20261209-23. Kết quả ghi vào file bằng chứng mới của G09-3-02.
2. `approval-advisor` ghi kết luận cho 2 việc. Orchestrator thêm 2 dòng vào `q-and-a.md` (PM-20261209-25) và 1 dòng điều kiện cho 3 tiêu chí chưa dùng (PM-20261209-22).
3. Làm tiếp các việc chặn còn lại của review lần 2: G09-3-02, rồi G09-3-01.

Trước triage (không chặn lần chấm lại):
- `script-gen` thêm số tham khảo về chi tiết liên hệ bịa trên mọi lượt (PM-20261209-24).
- Triage ghi giới hạn của AC-5 (chi tiết liên hệ trong câu từ chối) và của AC-12 (kappa không đủ mẫu riêng cho tiêu chí).

## Cần người dùng quyết

Không có việc nào: theo Q-24, `approval-advisor` kết luận và người dùng đảo được kết luận đó.
