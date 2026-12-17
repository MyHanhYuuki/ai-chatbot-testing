# Giảm token điều phối đợt 1: kết luận gộp, 18/12/2026

File này ghi kết luận đề xuất của approval-advisor theo uỷ quyền Q-24 cho 4 đề xuất giảm token trong `reviews/pm/20261218-soat-token.md`.

- **Kết luận đề xuất**: Duyệt có điều kiện cả 4 mục, theo uỷ quyền Q-24 (PM đã soát trước ở file review trên)
- **Bằng chứng đã đọc**: `reviews/pm/20261218-soat-token.md` mục 1–4; `approvals/dieu-kien.md` dòng 136 (DK-KH-01); `CLAUDE.md`
- **Độ chắc chắn**: Trung bình; mục 4 dựa trên lời orchestrator báo ValueError, chưa có file evidence
- **Xem lại ngẫu nhiên nên ưu tiên**: mục 1 (đổi quy tắc duyệt) và mục 4 (đổi cách thực hiện DK-KH-01 (1))

## Kết luận từng mục
| Mục | Kết luận đề xuất | Lý do | Điều kiện / hạn |
|---|---|---|---|
| 1. Việc nhỏ ghi 1 dòng sổ | Duyệt có điều kiện | Tiết kiệm lớn nhất; ghi dòng cuối sổ hợp lệ theo "Hồ sơ duyệt"; oracle, phạm vi, bảo mật vẫn đi lượt đầy đủ | DK-TK-01 |
| 2. Bỏ PM bước 5, gộp bước 11 vào 10 | Duyệt có điều kiện | Bước 11 là đổi oracle (DK-Q25-02) nên vẫn có PM và advisor; chỉ gộp lượt, không bỏ soát | DK-TK-02 |
| 3. `qa-reviewer` lượt 2 dùng sonnet kèm diff | Duyệt có điều kiện | Lượt 2 chỉ soát phần đã sửa; lượt đầu giữ opus | DK-TK-03 |
| 4. DK-KH-01 (1): bỏ thăm dò, lấy số từ golden đầy đủ `bot-v0.4` | Duyệt có điều kiện | Tag thử không chạy được với runner hiện tại; luật bỏ commit B-05 (fe8d093) giữ đúng mục đích của (1): số chỉ dùng để giữ hay bỏ B-05, không sửa prompt theo số golden | DK-TK-04; DK-KH-01 (1) đóng bằng dòng thay thế, (2) giữ nguyên |

## Ghi chú điều kiện
- DK-TK-01: không áp dụng cho việc trong danh sách loại trừ ở dòng sổ; dòng sổ phải nêu tiêu chí đã thoả; vẫn báo người dùng mục "Đã áp dụng theo uỷ quyền" và vẫn vào tập `pick_review.py`.
- DK-TK-04: "xấu hơn j2" là tỷ lệ đạt (x/N) thấp hơn j2 trên cùng nhóm câu, tính bằng script, kèm Wilson.
- Lỗi đọc tag `v0.<số>` bằng `int` trong `handover_expectation`: orchestrator ghi thành việc của `script-gen`, không chặn mục 4.

## Cần người dùng quyết
Không có; mọi mục áp dụng theo uỷ quyền Q-24, người dùng đảo được.

## Khối thêm vào cuối `approvals/dieu-kien.md`
```
| 18/12/2026 | DK-TK-01 | Việc nhỏ (không đổi oracle, phạm vi, ngân sách; không hạ mức hay bác phát hiện; không bảo mật, pháp lý, công khai; không do advisor đề xuất; không phải điều kiện quá hạn): advisor ghi 1 dòng `dieu-kien.md` hoặc `q-and-a.md` cột chốt "theo uỷ quyền Q-24", nêu tiêu chí đã thoả, bỏ PM soát trước và file kết luận riêng; sửa `CLAUDE.md`, quy trình mục 4.2 và `orchestrator.md` cùng commit; theo uỷ quyền Q-24 | trước khi dùng cách ghi 1 dòng lần đầu | Mở | `approvals/dot-1/giam-token-20261218.md` |
| 18/12/2026 | DK-TK-02 | Bỏ PM bước 5 và PM cuối đợt 2 riêng; gộp bước 11 (DK-Q25-02, đổi rubric) vào lượt PM và advisor bước 10, file kết luận bước 10 có dòng riêng cho DK-Q25-02; sửa `orchestrator.md:44` và quy trình mục 3 cùng commit; theo uỷ quyền Q-24 | bước 5 | Mở | `approvals/dot-1/giam-token-20261218.md` |
| 18/12/2026 | DK-TK-03 | `qa-reviewer` lượt 2 chạy sonnet kèm diff; dùng opus khi diff chạm oracle, golden, bảo mật hoặc khi xác minh phát hiện Nghiêm trọng; theo uỷ quyền Q-24 | lượt 2 kế tiếp | Mở | `approvals/dot-1/giam-token-20261218.md` |
| 18/12/2026 | DK-TK-04 | Thay DK-KH-01 (1): bỏ thăm dò trước tag; file evidence ghi lệnh tag thử, exit code và ValueError trước khi gắn `bot-v0.4`; lấy số B-05 (AC-6/AC-12 trên G-026..G-030) và AC-7 từ đo golden đầy đủ `bot-v0.4`; nếu x/N thấp hơn j2 thì bỏ commit fe8d093 ở `bot-v0.5`, xét ở G2 đợt 1 lần 2; không sửa prompt theo số golden; DK-KH-01 (2) giữ nguyên; theo uỷ quyền Q-24 | (evidence) trước tag `bot-v0.4`; (luật) G2 đợt 1 lần 2 | Mở | `approvals/dot-1/giam-token-20261218.md` |
| 18/12/2026 | Đóng DK-KH-01 (1) | Thay bằng DK-TK-04; runner không chạy được tag thử (lời orchestrator, evidence theo DK-TK-04) | | Đóng (thay thế) | `approvals/dot-1/giam-token-20261218.md` |
```

## Khối thêm vào cuối `approvals/INDEX.md`
```
| 18/12/2026 | Giảm token (ngoài gate) | 1 | Duyệt có điều kiện 4/4, theo uỷ quyền Q-24 | 0 | `approvals/dot-1/giam-token-20261218.md` |
```
