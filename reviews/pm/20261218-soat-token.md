# Review dự án: chi phí token Claude Code của kế hoạch còn lại, 18/12/2026

File này ghi các bước và thói quen tốn token Claude Code trong kế hoạch 19 bước và cách điều phối hiện nay, kèm đề xuất làm nhẹ mà không đụng quy tắc Kiểm thử AI hay hồ sơ duyệt chỉ thêm mới.

- **Phạm vi**: `reviews/pm/20261218-ke-hoach-con-lai.md`; `approvals/dot-1/ke-hoach-con-lai-20261218.md`; `.claude/commands/orchestrator.md`; `CLAUDE.md`; `docs/quy-trinh-du-an.md` mục 4.2; trường `model` của `.claude/agents/*.md`
- **Kết luận**: Đi tiếp sau khi sửa (cần 1 lượt `approval-advisor` gộp, mục cuối)
- **Căn cứ mức token**: diễn giải từ phiên điều phối (80–130 nghìn token mỗi lượt PM hoặc advisor); chưa đo bằng lệnh
- **Không cắt**: oracle khoá ở G1, báo x/N kèm Wilson bằng script, tách quyền dev/QA, kappa người, `approvals/` chỉ thêm mới

## 1. Bước và thói quen tốn token
| # | Bước / thói quen | Mức (diễn giải) | Đề xuất | Rủi ro nếu cắt |
|---|---|---|---|---|
| 1 | Mọi "việc do trợ lý đề xuất" (mục 4.2) đi PM soát rồi advisor ghi file riêng | Cao | Việc nhỏ (không đổi oracle, không đổi phạm vi, không hạ mức phát hiện, không bảo mật): advisor ghi 1 dòng `dieu-kien.md` hoặc `q-and-a.md` cột chốt, bỏ lượt PM và bỏ file kết luận riêng | Ít người soát chéo; giảm bằng xem lại ngẫu nhiên vẫn giữ |
| 2 | Quyết định rải rác, mỗi cái 1 lượt advisor | Cao | Dồn vào hàng chờ, 1 lượt advisor ở mốc kế tiếp (bước 5, 10, 12, 15, 19); chỉ gọi riêng khi việc chặn đường găng | Chậm quyết vài giờ |
| 3 | PM soát ở bước 5, 10, 11, 19 cộng "cuối mỗi đợt" (`orchestrator.md:44`) | Cao | PM chỉ ở bước 10 và 19; bỏ PM ở bước 5 (Q-17 lần 2 giữ nguyên trạng); gộp bước 11 (DK-Q25-02, đổi rubric) vào lượt PM và advisor của bước 10; không thêm PM cuối đợt 2, gộp vào 19 | Bước 11 là đổi oracle nên vẫn có PM và advisor, chỉ gộp lượt |
| 4 | Agent đọc toàn bộ sổ (`dieu-kien.md` trên 100 dòng, `INDEX.md`, `q-and-a.md`) mỗi lượt | Cao | Script in điều kiện còn Mở và dòng liên quan theo ID (đề xuất `scripts/open_conditions.py`); lời giao việc nêu số dòng cần đọc; agent vẫn đọc trực tiếp file gốc, chỉ đọc đúng đoạn | Bỏ sót điều kiện liên quan; giảm bằng script lọc theo bước |
| 5 | Agent làm lâu bị đứt rồi chạy lại từ đầu | Trung bình–cao | Chia việc nhỏ (1 đầu ra mỗi lần giao); khi giao lại nêu file đã có theo `git status` và chỉ phần còn thiếu | Không đáng kể |
| 6 | `qa-reviewer` (opus) nhiều lượt: bước 5, 10, 12, 13, 19 và lượt 2 | Trung bình | Giữ lượt đầu; lượt 2 "chỉ phần thay đổi" giao kèm diff và chạy model rẻ hơn (sonnet); bước 13 soát kèm bước 12 nếu code chấm đòn xong trước G2a | Lượt 2 bỏ sót; phát hiện Nghiêm trọng vẫn soát bằng opus |
| 7 | File evidence và báo tiến độ do agent soạn | Thấp–trung bình | Orchestrator sinh bằng script (lệnh, exit code, kết quả rút gọn) | Không |
| 8 | Bước 17 system card và README | Trung bình | Bảng số và mục "Kết quả" sinh bằng script; `product-owner` chỉ viết phần chữ | Không |
| 9 | Thăm dò B-05 trước tag (DK-KH-01 (1)) bằng script mới | Trung bình | Xem mục 2 | Xem mục 2 |

## 2. Thăm dò B-05 trước tag `bot-v0.4`
- Phương án orchestrator (bỏ thăm dò, lấy số từ golden đầy đủ `ood10` × 10): đỡ 1 script và 1 lượt `script-gen`.
- Rủi ro: nếu B-05 làm tụt AC-7 hoặc câu chính sách, chỉ biết sau 4–4,5 giờ máy; phải gỡ commit B-05, gói `bot-v0.5`, đo golden đầy đủ lần 2 (thêm khoảng 4 giờ máy, 1 vòng triage). Đây chính là điều DK-KH-01 (1) muốn tránh.
- Phương án rẻ hơn, giữ điều kiện: gắn tag thử (ví dụ `bot-v0.4-rc1`) sau `/security-review`, chạy `run_eval.py` không `--official` (ghi `results/tmp/`) với `only` G-026 đến G-030 và 3 câu AC-7, lặp 3; tốt thì gắn `bot-v0.4` cùng commit. Không cần code mới; `bot-dev` chỉ nhận x/N.
- Lệnh orchestrator kiểm trước: `python scripts/run_eval.py --help` (có `--only`, `--reps`, chấp nhận tag thử không).
- Runner không hỗ trợ thì nhận phương án orchestrator, kèm luật: B-05 hoặc AC-7 xấu hơn j2 thì bỏ commit B-05 ở G2 lần 2, không sửa prompt tiếp theo số golden.
- Cần advisor kết luận vì đổi cách thực hiện DK-KH-01 (1); gộp vào lượt dưới.

## 3. Top 3 tiết kiệm nhiều nhất
1. Việc nhỏ theo Q-24: 1 dòng sổ, bỏ PM soát trước và file kết luận riêng (đề xuất 1).
2. Gộp quyết định vào lượt advisor ở mốc; PM chỉ ở bước 10 và 19; gộp bước 11 vào bước 10 (đề xuất 2, 3).
3. Script lọc sổ và lời giao việc nêu đúng đoạn cần đọc; giao lại sau đứt chỉ phần thiếu (đề xuất 4, 5).

## 4. Cần `approval-advisor` kết luận (1 lượt gộp)
- Tiêu chí "việc nhỏ" và cách ghi 1 dòng sổ thay file riêng (đổi quy tắc dự án, mục 4.2).
- Bỏ PM ở bước 5, gộp bước 11 vào bước 10, không có PM cuối đợt 2 riêng (sửa `orchestrator.md:44`, quy trình mục 3 cùng commit).
- `qa-reviewer` lượt 2 chạy sonnet kèm diff.
- DK-KH-01 (1): tag thử cộng runner không chính thức, hoặc phương án orchestrator kèm luật bỏ commit B-05.
- Đề xuất 4, 5, 7, 8 orchestrator tự làm, không cần kết luận (không đổi quy tắc hay oracle).
