# Bằng chứng cho kết luận TQ bước 0.4, 08/12/2026

File này ghi 5 lệnh orchestrator chạy theo mục "Ảnh hưởng chi phí và thời gian" của `approvals/dot-0/TQ-20261208.md`.

- **Phiên bản**: nhánh `docs/dot-0-g0`, sau commit `cdf825d`.
- **Người chạy lệnh**: orchestrator.
- **Kết quả**: cả 5 lệnh exit code 0, khớp số trong file kết luận.

## Kết quả

| Lệnh | Kết quả | Ý nghĩa |
|---|---|---|
| `python -c "print(24*3*3 + 6*3 + 15*10 + 6*10 + 6*3 + 5*3 + 5*3 + 20*3*2 + 8*3 + 9*3)"` | 663 | Số lần gọi giám khảo mỗi lần chạy golden đầy đủ |
| `python -c "print(round(663*1500*0.10/1e6 + 663*100*0.50/1e6, 3))"` | 0.133 | Chi phí đường dự phòng khoá API (USD) |
| `python -c "n=1*3*2+2*3*3+1*3*2+1*3*3; print(n, round(n*16/60,1), round(n*18.2/60,1))"` | 39 10.4 11.8 | Lượt bot thêm và phút thêm |
| `python -c "print(663-606, round(57*7/60,1))"` | 57 6.7 | Lần gọi giám khảo thêm và phút thêm |
| `python -c "import math; print(math.ceil(round(8*.95,6)), math.ceil(round(9*.85,6)))"` | 8 8 | Số kịch bản đạt tối thiểu của AC-18 và AC-19 mới |
