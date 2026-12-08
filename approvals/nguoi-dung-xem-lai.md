# Sổ người dùng xem lại kết luận

File này ghi những lần người dùng xem lại một kết luận đề xuất của `approval-advisor` và lời đảo (nếu có); chỉ được thêm dòng vào cuối, không sửa dòng đã có.

- **Người ghi**: orchestrator, ghi nguyên văn lời của người dùng.
- **Cách chọn**: `python scripts/pick_review.py` chọn ngẫu nhiên 1 kết luận trong `approvals/INDEX.md` sau mỗi gate.
- **Mục tiêu**: người dùng xem khoảng 1/5 số kết luận.
- **Khi người dùng đảo**: ghi dòng mới ở đây, rồi `approval-advisor` ghi kết luận mới theo lời đảo.

| Ngày | Kết luận được xem | Cách chọn | Người dùng giữ / đảo | Lời người dùng (nguyên văn) |
|---|---|---|---|---|
