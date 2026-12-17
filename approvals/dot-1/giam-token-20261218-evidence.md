# Bằng chứng tag thử không chạy được với runner, 18/12/2026

File này ghi lệnh và kết quả kiểm việc runner đo không nhận tag thử dạng `bot-v0.4-rc1`, làm căn cứ cho DK-TK-04.

- **Điều kiện**: DK-TK-04 (thay DK-KH-01 (1))
- **Commit đang đo**: `ef688ce` (`main`)
- **Người chạy**: orchestrator
- **Kết luận**: tag thử không dùng được; runner đọc số phiên bản sau `v0.` bằng `int`

## Lệnh và kết quả
- Lệnh: `.venv/Scripts/python -c "from evals.run import handover_expectation; handover_expectation('bot-v0.4-rc1')"`
- Exit code: 1
- Lỗi: `ValueError: invalid literal for int() with base 10: '4-rc1'`
- Vị trí: `evals/run.py` hàm `handover_expectation`, dòng `nums = int(tag.rsplit("v0.", 1)[1])`

## Hệ quả
- Không chạy được thăm dò B-05 trước tag `bot-v0.4` bằng runner hiện có.
- Số B-05 lấy từ lần đo golden đầy đủ `bot-v0.4` theo luật ở DK-TK-04.
- Việc sửa cách đọc tag giao `script-gen`, không chặn DK-TK-04.
