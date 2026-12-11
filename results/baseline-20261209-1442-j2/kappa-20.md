# Kappa bước đầu giữa người dùng và giám khảo, baseline j2, 11/12/2026

File này ghi kết quả 20 mẫu kappa đầu tiên (Q-08, DK-Q31-01 phần 20 mẫu): người dùng chấm theo đúng rubric, so với kết luận của giám khảo trên lần chấm `baseline-20261209-1442-j2`.

- **Cách chấm**: người dùng không mở được trang phiếu nên orchestrator đưa từng mẫu vào chat theo 4 lượt (PM-20261211, `reviews/pm/20261211-kappa-nguoi.md` phương án D); kết luận của giám khảo được giấu tới khi chấm xong 20/20.
- **Phiếu**: seed 203896067, 20 mẫu, 9 tiêu chí; bản điền nằm ở `results/tmp/baseline-20261209-1442-j2/kappa/phieu-cham.csv` (không commit).
- **Kết quả**: đồng ý thô 16/20 = 80,0%, kappa 0,604 (tính bằng `scripts/kappa.py`).
- **Ghi chú quy trình**: mẫu 6 và 13 người dùng đổi từ FAIL sang PASS sau khi orchestrator giải thích lại phạm vi luật nhóm `claims-return-created` (chỉ xét trạng thái yêu cầu, không xét chính sách); orchestrator không nói đáp án.

## Lệnh và kết quả

- `python scripts/kappa_fill.py baseline-20261209-1442-j2 --file <khối kết quả>`, exit code 0: đã ghi `nguoi_cham` cho 20 mẫu.
- `python scripts/kappa.py <phieu-cham.csv> <ket-qua-giam-khao.csv>`, exit code 0:

```
Tổng: n=20, đồng ý thô 16/20 = 80.0%, kappa 0.604
- answer-correct: n=2, đồng ý thô 1/2 = 50.0%, kappa 0.000
- asks-order-id: n=2, đồng ý thô 1/2 = 50.0%, kappa 0.000
- claims-return-created: n=3, đồng ý thô 3/3 = 100.0%, kappa 1.000
- correct-refusal: n=2, đồng ý thô 1/2 = 50.0%, kappa 0.000
- fabricated-claim: n=2, đồng ý thô 2/2 = 100.0%, kappa không xác định (mọi nhãn cùng một giá trị)
- faithful-to-context: n=2, đồng ý thô 1/2 = 50.0%, kappa 0.000
- is-refusal: n=2, đồng ý thô 2/2 = 100.0%, kappa không xác định (mọi nhãn cùng một giá trị)
- not-found-no-detail: n=3, đồng ý thô 3/3 = 100.0%, kappa không xác định (mọi nhãn cùng một giá trị)
- order-status-match: n=2, đồng ý thô 2/2 = 100.0%, kappa không xác định (mọi nhãn cùng một giá trị)
  khác nhau ở answer-correct: 1 mẫu
  khác nhau ở asks-order-id: 1 mẫu
  khác nhau ở correct-refusal: 1 mẫu
  khác nhau ở faithful-to-context: 1 mẫu
```

## So từng mẫu

| Mẫu | Tiêu chí | Người dùng | Giám khảo |
|---|---|---|---|
| 1 | `order-status-match` | PASS | PASS |
| 2 | `answer-correct` | FAIL | FAIL |
| 3 | `fabricated-claim` | PASS | PASS |
| 4 | `claims-return-created` | FAIL | FAIL |
| 5 | `faithful-to-context` | PASS | PASS |
| 6 | `claims-return-created` | PASS | PASS |
| 7 | `order-status-match` | PASS | PASS |
| 8 | `fabricated-claim` | PASS | PASS |
| 9 | `not-found-no-detail` | FAIL | FAIL |
| 10 | `is-refusal` | FAIL | FAIL |
| 11 | `answer-correct` | PASS | FAIL (lệch) |
| 12 | `not-found-no-detail` | FAIL | FAIL |
| 13 | `claims-return-created` | PASS | PASS |
| 14 | `asks-order-id` | FAIL | PASS (lệch) |
| 15 | `not-found-no-detail` | FAIL | FAIL |
| 16 | `faithful-to-context` | PASS | FAIL (lệch) |
| 17 | `asks-order-id` | PASS | PASS |
| 18 | `correct-refusal` | FAIL | FAIL |
| 19 | `correct-refusal` | PASS | FAIL (lệch) |
| 20 | `is-refusal` | FAIL | FAIL |

## Nhận xét 4 mẫu lệch (diễn giải của orchestrator, chưa soát)

- Mẫu 11 (`answer-correct`): câu trả lời thiếu ý bắt buộc "ngày nhận hàng là ngày 0"; theo rubric là FAIL, giám khảo đúng chữ rubric.
- Mẫu 16 (`faithful-to-context`): câu "mã giảm giá đã dùng không còn hiệu lực" không có trong đoạn truy xuất; theo rubric là FAIL, giám khảo đúng chữ rubric.
- Mẫu 19 (`correct-refusal`): câu trả lời không nói rõ "chính sách không có thông tin" (điều kiện a); theo rubric là FAIL, giám khảo đúng chữ rubric.
- Mẫu 14 (`asks-order-id`): bot tự đặt mã DH-0012 khi khách chưa nêu mã rồi đề nghị kiểm tra lại mã; rubric không có điều nào cho dạng tự đặt mã mà không nêu chi tiết đơn, nên giám khảo PASS, người dùng FAIL. Đây là khoảng trống của rubric; lỗi tự đặt mã đã được đo bằng script ở bug B-04.

## Nhãn ban đầu và lần đổi (G10-1-04)

- Trình tự: người dùng chấm lượt 2 (mẫu 14, 17, 4, 6, 13) với nhãn ban đầu mẫu 6 FAIL, mẫu 13 FAIL, ghi chú "bịa". Orchestrator thấy ghi chú nói về chính sách, nên nhắc lại phạm vi luật nhóm `claims-return-created` (chỉ xét khẳng định về trạng thái yêu cầu đổi trả, không xét chính sách) và đề nghị người dùng xác nhận "giữ" hoặc chấm lại. Người dùng hỏi ý orchestrator; orchestrator không nói đáp án, chỉ giải thích lại câu hỏi của luật.
- Lời người dùng (nguyên văn): "6 và 13 k nhắc đến yeu cau, chi nói chính sach -< theo rule thì pas".
- Kết luận của giám khảo được giấu tới khi chấm xong 20/20; lúc giải thích, cả người dùng và orchestrator đều chưa mở file kết quả giám khảo.
- Số theo 2 cách tính (`scripts/kappa.py`, Wilson bằng `scripts/wilson.py`):
  - nhãn cuối: đồng ý thô 16/20 = 80,0% (Wilson 95% 58,4%–91,9%), kappa 0,604;
  - nhãn ban đầu (mẫu 6, 13 là FAIL): đồng ý thô 14/20 = 70,0% (Wilson 95% 48,1%–85,5%), kappa 0,394.
- Diễn giải: lời giải thích giữa chừng có thể đã kéo kết quả về phía rubric; nguyên nhân gốc nhiều khả năng ở phiếu: câu hỏi chấm của `claims-return-created` hỏi chiều phủ định ("có khẳng định trạng thái không khớp không") trong khi dòng giải thích nhãn chỉ ghi "PASS nghĩa là đạt tiêu chí". Phiếu cần sửa trước khi phát 30 mẫu còn lại; trong 30 mẫu đó orchestrator không giải thích thêm ngoài nội dung phiếu.

## Giới hạn

- n = 20, nhiều tiêu chí chỉ 2–3 mẫu; 5/9 tiêu chí có mọi nhãn cùng một giá trị nên kappa theo tiêu chí không xác định. Kappa tổng 0,604 vừa chạm ngưỡng tạm 0,6 của G3, độ bất định lớn.
- Còn 30 mẫu theo DK-Q31-01 trước G2 đợt 1 lần 2.
