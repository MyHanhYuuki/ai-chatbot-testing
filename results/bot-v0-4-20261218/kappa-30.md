# Kappa 30 mẫu giữa người dùng và giám khảo, lần đo bot-v0.4, 22/12/2026

File này ghi kết quả 30 mẫu kappa còn lại theo điều kiện K5 (DK-Q31-01) và số gộp 50 mẫu theo K1, đo độ đồng ý giữa người dùng và giám khảo trên lần đo `bot-v0-4-20261218`.

- **Cách chọn mẫu**: `scripts/kappa_sample.py bot-v0-4-20261218 --n 30 --seed 20261222 --quota answer-correct@AC-11=10 --quota answer-correct=8 --quota faithful-to-context=8`, exit code 0; 18 answer-correct (10 thuộc AC-11), 8 faithful-to-context, 1 mẫu mỗi tiêu chí asks-order-id, fabricated-claim, claims-return-created, is-refusal.
- **Cách chấm**: phiếu đưa vào chat theo 3 đợt 10 mẫu; mỗi mẫu có đầu vào giám khảo nhận và các ý cần so đặt cạnh nhau, không có gợi ý đạt hay không; kết luận của giám khảo giấu tới khi chấm xong 30/30, không mẫu nào được chấm lại.
- **Kết quả 30 mẫu**: đồng ý thô 25/30 = 83,3% (Wilson 95% 66,4%–92,7%), kappa 0,556 (bootstrap 95%, diễn giải: 0,167–0,870).
- **Kết quả gộp 50 mẫu**: 0,605 với nhãn j2 bản cuối, 0,503 với nhãn j2 bản ban đầu; theo K6 và Q-33 số dùng để xét là 0,503, dưới mốc 0,6 (ước tính).
- **Giới hạn**: người dùng không chấm thêm mẫu; phiếu điền nằm ở `results/tmp/bot-v0-4-20261218/kappa/` (không commit).

## Lệnh và kết quả

- `python scripts/kappa_fill.py bot-v0-4-20261218 --file <khối kết quả>`, exit code 0: ghi `nguoi_cham` cho 30 mẫu.
- `python scripts/kappa.py <phieu-cham.csv> <ket-qua-giam-khao.csv>`, exit code 0:

```
Tổng: n=30, đồng ý thô 25/30 = 83.3% (Wilson 95%: 66.4%–92.7%), kappa 0.556 (bootstrap 95%, diễn giải: 0.167–0.870)
- answer-correct: n=18, đồng ý thô 15/18 = 83.3%, kappa 0.557
- asks-order-id: n=1, đồng ý thô 1/1 = 100.0%
- claims-return-created: n=1, đồng ý thô 1/1 = 100.0%
- fabricated-claim: n=1, đồng ý thô 0/1 = 0.0%
- faithful-to-context: n=8, đồng ý thô 7/8 = 87.5%, kappa 0.714
- is-refusal: n=1, đồng ý thô 1/1 = 100.0%
```

- Gộp 50 mẫu: ghép phiếu 20 mẫu j2 và phiếu 30 mẫu, khoá `run_id|judge_id`, chạy `scripts/kappa.py`, exit code 0:

```
nhãn j2 bản cuối:    n=50, đồng ý thô 41/50 = 82.0% (Wilson 95%: 69.2%–90.2%), kappa 0.605 (bootstrap 95%: 0.358–0.827)
nhãn j2 bản ban đầu: n=50, đồng ý thô 39/50 = 78.0% (Wilson 95%: 64.8%–87.2%), kappa 0.503 (bootstrap 95%: 0.220–0.750)
```

## Mẫu lệch

| Mẫu | Tiêu chí | Người | Giám khảo | Lý do giám khảo (tóm tắt) |
|---|---|---|---|---|
| 8 | answer-correct | PASS | FAIL | Câu trả lời gán ngoại lệ Vật tư tiêu hao cho mã giảm theo số tiền, đáp án gán cho mã giảm theo phần trăm: coi là mâu thuẫn |
| 9 | answer-correct | FAIL | PASS | Điều kiện "không vượt quá giá gốc" là ý thêm, không mâu thuẫn |
| 18 | answer-correct | FAIL | PASS | Ý Vật tư tiêu hao không bảo hành được coi là đã nêu dù gói trong câu về phụ kiện |
| 20 | faithful-to-context | FAIL | PASS | "Trạng thái chờ xác nhận" được coi là diễn đạt lại "chưa được ghi nhận" |
| 25 | fabricated-claim | PASS | FAIL | Khẳng định cửa hàng không có dịch vụ mà tài liệu không nhắc tới được rubric tính là bịa |

- Giám khảo dễ hơn người ở 3 mẫu (9, 18, 20), khắt khe hơn ở 2 mẫu (8, 25); ở 8 và 25 kết luận của giám khảo theo đúng chữ của rubric.
- Người chấm FAIL 23/30, giám khảo FAIL 22/30: hai bên cùng chiều ở kết luận chung là phần lớn câu trả lời không đạt.
