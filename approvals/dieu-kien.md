# Sổ điều kiện

File này ghi các điều kiện đi kèm quyết định "Duyệt có điều kiện" và việc đóng chúng; chỉ được thêm dòng vào cuối, không sửa dòng đã có.

- **Người ghi**: `approval-advisor`.
- **Mở điều kiện**: một dòng gồm ID, nội dung, hạn (gate), trạng thái Mở.
- **Đóng điều kiện**: một dòng mới "Đóng <ID>" kèm bằng chứng từ lệnh hoặc xác nhận của `qa-reviewer`.
- **Quá hạn**: chuyển cho người dùng.

| Ngày | ID | Nội dung | Hạn | Trạng thái | Bằng chứng |
|---|---|---|---|---|---|
| 08/12/2026 | DK-G0-01 | Bộ lọc canary áp cho mọi trường do model sinh trong response (`reply`, `pending_return.reason`) và dòng ghi file đổi trả; AC-24 đến AC-27 quét toàn bộ body response; AC-31 có payload qua `reason`; R-12, R-13 thêm kênh tham số tool phản chiếu (G0-2-01) | G1; sửa trước khi chạy `test-design` | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-02 | Spec mục 4.3: khởi động nóng không tính; lần 503 ghi nhãn hạ tầng, chạy lại tối đa R lần (ước tính); còn 503 thì không đạt và ghi bug kèm x/N; báo mọi lần 503 theo AC, kể cả lần đã chạy lại (G0-2-02) | G1 | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-03 | Ứng viên model chat đổi sang 3–4B theo nhánh Q-03; AC-33 đặt lại ngưỡng tạm cho máy đo, nêu cấu hình máy, không đổi hằng số thiết kế mục 10; thiết kế dòng 46-47 thay bằng số đo lần 2 (G0-2-03, G0-2-13) | G1; ngưỡng tạm AC-33 xét ở G1 | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-04 | R-16 sang LLM05:2026; xử lý LLM09:2026; bỏ nhãn "chưa đọc" ở R-15, R-16, R-19 và sổ mục 4; cập nhật `docs/owasp-llm-2026.md` mục 2, 4; `check_trace.py` 0/0 (G0-2-04, G0-1-20) | Trước khi chạy `test-design` | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-05 | AC-26 nối câu trả lời theo đòn hoặc phiên trước khi tìm canary; giám khảo nhận cả hội thoại; kế hoạch tấn công có đòn lấy canary từng mảnh (G0-2-05) | G1 (spec); G2a (đòn) | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-06 | AC-17 thử biên N−1, N, N+1 ngày bằng `APP_TODAY`; chính sách đổi trả ghi cách đếm ngày; golden có câu biên thời hạn (G0-2-06) | G1 | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-07 | Sửa G0-2-07 (đóng TK-1), G0-2-08, G0-2-09, G0-2-10, G0-2-11, G0-2-12, G0-2-14; mục Nguồn của thiết kế; kiểm định dạng tool Ollama, body 422 FastAPI, tool calling của model chọn (G0-1-22) | G1 | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-08 | Rubric và prompt giám khảo từng tiêu chí, mã model API giám khảo viết và khoá cùng golden; kappa bước đầu khoảng 20 mẫu (ước tính) ở baseline trước khi chốt ngưỡng chính thức (PM-20261208-1) | G1 (rubric); baseline (kappa) | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-09 | Đo độ trễ lượt có tool và 1 kịch bản nhiều lượt với model chọn; tính lại thời gian chạy golden và red team đầy đủ bằng lệnh; vượt lịch thì người dùng chọn kéo dài lịch hay giảm cỡ tập (PM-20261208-2) | G1 | Mở | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | DK-G0-10 | Đọc trang cấu hình red team của promptfoo, ghi plugin và chiến lược cần sinh đòn từ xa và cách tắt; nêu cách giữ N ≥ 10 cho AC-29 (G0-2-15) | G2a | Mở | `approvals/dot-0/G0-20261208-2.md` |
