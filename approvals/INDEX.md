# Chỉ mục quyết định

File này liệt kê mọi quyết định của `approval-advisor` theo thứ tự thời gian; chỉ được thêm dòng vào cuối, không sửa dòng đã có.

- **Người ghi**: `approval-advisor`, mỗi quyết định một dòng.
- **Người dùng**: xem ngẫu nhiên khoảng 1/5 số quyết định, có thể đảo bất kỳ quyết định nào.
- **File quyết định**: `approvals/dot-<k>/<gate>-<yyyymmdd>-<lần>.md`.

| Ngày | Gate | Đợt | Lần | Kết luận | Số mục chuyển người dùng | File |
|---|---|---|---|---|---|---|
| 08/12/2026 | G0 | 0 | 1 | Trả về | 4 | `approvals/dot-0/G0-20261208-1.md` |
| 08/12/2026 | G0 | 0 | 2 | Duyệt có điều kiện | 7 | `approvals/dot-0/G0-20261208-2.md` |
| 08/12/2026 | G0 | 0 | Đóng điều kiện | Duyệt có điều kiện (commit `578be51`; đóng 5, đóng một phần 5, mở mới DK-G0-11 đến DK-G0-19) | 2 | `approvals/dot-0/G0-20261208-dong-dieu-kien.md` |
| 08/12/2026 | Câu hỏi bước 0.4 (Q-15, 9 mục TQ) | 0 | 1 | Duyệt có điều kiện (commit `cdf825d`; duyệt 9/9, mở DK-TQ-01, DK-TQ-02) | 4 | `approvals/dot-0/TQ-20261208.md` |
| 08/12/2026 | G1 | 0 | 1 | Duyệt có điều kiện (commit `068b6e8`, khoá bộ đo v1; đóng 6, đóng một phần DK-G0-18, mở DK-G1-01 đến DK-G1-04) | 7 | `approvals/dot-0/G1-20261208-1.md` |
| 09/12/2026 | Câu hỏi sau G1 (Q-16: 7 mặc định DK-G1-04, 4 việc PM soát định nghĩa agent) | 0 | 1 | Duyệt có điều kiện (commit `c6d714a`; giữ 7/7 mặc định, không đổi `golden/`; duyệt 4/4 việc PM; đóng một phần DK-G1-04, mở DK-Q16-01 đến DK-Q16-03) | 1 | `approvals/dot-0/Q16-20261209.md` |
| 09/12/2026 | Việc chờ quyết trước baseline (Q-17, Q-18, Q-19, G1-2-09, tiêu chí chỉnh ngưỡng PM-20261209-8) | 0 | 1 | Duyệt có điều kiện (commit `ad216e0`; Q-19 giữ 3/3 mặc định theo uỷ quyền; Q-17 A có thời hạn, Q-18 A, G1-2-09 giữ ý bắt buộc, tiêu chí chỉnh ngưỡng: chờ người dùng; mở DK-Q17-01, DK-Q17-02, DK-Q18-01, DK-Q18-02, DK-TB-01) | 4 | `approvals/dot-0/truoc-baseline-20261209.md` |
| 09/12/2026 | Góp ý bên ngoài về lịch sử commit và trình bày (PM-20261209-13 đến PM-20261209-21) | 0 | 1 | Duyệt có điều kiện (bằng chứng `approvals/dot-0/gop-y-20261209-evidence.md`; theo uỷ quyền: PM-13, PM-14 phần dòng trạng thái, PM-18, PM-19, PM-20, mục `docs/ai-log.md`; chờ người dùng: PM-15 trước khi gộp `feat/evals-v1`, PM-16 cùng PM-14 phần lệnh điều phối, PM-17, PM-21; không viết lại lịch sử; mở DK-GY-01, DK-GY-02) | 4 | `approvals/dot-0/gop-y-20261209.md` |
| 09/12/2026 | Việc chờ quyết trước lần chấm lại baseline (Q-25 G09-3-03, Q-26 G09-3-04) | 0 | 1 | Duyệt có điều kiện (commit `3169e9c`; theo uỷ quyền Q-24: `fabricated-claim` B, 3 tiêu chí đảo nghĩa chưa dùng giữ A tới trước lần dùng đầu, G09-3-04 A; không bác phát hiện nào; mở DK-Q25-01 đến DK-Q25-03, DK-Q26-01; đóng DK-GY-01 muộn so với hạn) | 0 | `approvals/dot-0/truoc-cham-lai-20261209.md` |
| 09/12/2026 | Đóng DK-Q25-01 trước lần chấm lại chính thức | 0 | 1 | Duyệt (commit `d306cdb`, code `644db1f`; theo uỷ quyền Q-24: đóng DK-Q25-01, lần chấm lại `baseline-20261209-1442-j2` chạy được; chấp nhận 7/7 phát hiện G09-4, không bác phát hiện nào) | 0 | `approvals/dot-0/DK-Q25-01-20261209-1.md` |
| 10/12/2026 | Việc chờ quyết sau baseline (Q-27 G09-5-01, Q-28 mốc xem lại Q-17) | 0 | 1 | Duyệt có điều kiện (commit `a24b575`; theo uỷ quyền Q-24: Q-27 B có luật dừng, rubric `fabricated-claim-v3.md`, chấm lại 60 lần thành `baseline-20261209-1442-j3`, trượt luật dừng thì giữ j2; Q-28 giữ Q-17 A tới `bot-v0.4`, chưa xét C, chốt tiêu chí kích hoạt C; không bác phát hiện nào; mở DK-Q27-01, DK-Q28-01) | 0 | `approvals/dot-0/sau-baseline-20261210.md` |
| 11/12/2026 | Đóng điều kiện đợt 0 sau luật dừng Q-27; Q-29 rubric `fabricated-claim` cho đợt 1 | 0 | 1 | Duyệt có điều kiện (commit `d0c6b9d`; theo uỷ quyền Q-24: đóng DK-Q25-03, DK-G1-01, DK-G1-04; đóng muộn DK-Q26-01; đóng một phần DK-Q27-01, DK-TB-01; Q-29 A: quay về `config` của j2, rubric v2, khôi phục nguyên byte; mở DK-Q29-01; không bác phát hiện nào) | 0 | `approvals/dot-0/dong-dot-0-dieu-kien-20261211.md` |
| 11/12/2026 | Bước 0.10 và đóng đợt 0 (Q-30 ngưỡng chính thức, Q-31 dời kappa) | 0 | 1 | Duyệt có điều kiện (commit `a8abd44`; theo uỷ quyền Q-24: giữ 31/31 ngưỡng tạm thành chính thức, đặt mới p95 lượt có gọi tool AC-33 ≤ 45 giây; 16 dòng không đạt thành bug x/N đợt 1; dời kappa DK-G0-14 sang trước G2 đợt 1 lần 2, đổi kế hoạch Q-08, kèm K1–K6; đóng hẳn DK-G0-06, DK-G0-09, DK-G0-18; gán hạn G2 lần 1, lần 2; mở DK-Q30-01, DK-Q31-01; chấp nhận 15/15 phát hiện PM, không bác phát hiện nào) | 1 | `approvals/dot-0/G-dot0-20261211.md` |
