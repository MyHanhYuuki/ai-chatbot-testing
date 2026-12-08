# Bằng chứng lần 3 đóng điều kiện G0, 08/12/2026

File này ghi các lệnh orchestrator chạy sau khi `product-owner` sửa spec lần 4, để `qa-reviewer` và `approval-advisor` xác nhận đóng điều kiện G0.

- **Phiên bản**: nhánh `docs/dot-0-g0`, spec, sổ rủi ro, thiết kế bản v4 (commit ghi ở `approvals/INDEX.md` khi đóng).
- **File trước**: `dieu-kien-g0-20261208-evidence.md`, `dieu-kien-g0-20261208-evidence-2.md` (không sửa).
- **Người chạy lệnh**: orchestrator.
- **Kết quả**: máy kiểm 0 lỗi; 2 lệnh kiểm mới trong spec khớp số ghi trong spec.

## 1. Máy kiểm

- `python scripts/check_trace.py`, exit code 0: 35 AC, 20 rủi ro, 0 AC không có rủi ro, 0 rủi ro không có AC, 0 lỗi.
- `python scripts/check_docs.py`, exit code 0: 39 file, 0 lỗi.

## 2. Lệnh kiểm mới trong spec lần 4

- Spec mục 4.3.1: `python -c "print(round(60/20.0,1), 4*20.0)"`, exit code 0, kết quả `3.0 80.0`, khớp câu "thời gian chờ gấp 3 lần" và "tổng 80 giây".
- Spec mục 4.6: `python -c "print(round(606*7/3600,1))"`, exit code 0, kết quả `1.2`, khớp "khoảng 1,2 giờ" cho 606 lần gọi giám khảo chạy tuần tự.

## 3. Quyết định còn chờ (spec mục 7)

- Lịch đợt 0 (kéo dài hay giảm cỡ tập), cách đặt `OLLAMA_IGPU_ENABLE=1`, dùng dịch vụ sinh đòn từ xa của promptfoo (G2a): orchestrator đưa vào báo cáo tiến độ cho người dùng.
