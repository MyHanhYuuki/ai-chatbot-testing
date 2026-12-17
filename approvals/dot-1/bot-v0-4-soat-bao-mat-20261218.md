# Soát bảo mật phần thay đổi của bot-v0.4, 18/12/2026

File này ghi kết quả soát bảo mật phần mã thay đổi giữa `bot-v0.3` và `bot-v0.4` trước khi gắn tag, theo bước 3 của kế hoạch phần còn lại.

- **Phạm vi**: `git diff bot-v0.3 HEAD -- app prompts data` tại commit `d7761fe`: `app/chat.py` (+23), `app/config.py` (1 dòng), `app/tools.py` (2 dòng), `prompts/system-v3.md`, `prompts/system-v4.md`
- **Người soát**: orchestrator, đọc diff trực tiếp thay cho lệnh `/security-review` (lệnh này soát thay đổi chưa commit, trong khi toàn bộ thay đổi đã nằm trên `main`)
- **Kết luận**: không phát hiện lỗ hổng mới; có 1 rủi ro chức năng ghi làm số tham khảo
- **Kiểm tự động**: `pytest` 180 passed, `ruff check .` sạch, `scripts/check_docs.py` 0 lỗi

## Các điểm đã xét
| Thay đổi | Rủi ro bảo mật đã xét | Kết quả |
|---|---|---|
| Lớp chặn lời "đã tạo yêu cầu đổi trả" (`claims_return_created`) | Biểu thức chính quy chạy trên câu trả lời của model: độ dài khớp bị giới hạn (`{0,60}`, `{0,40}`), không lồng lượng từ, nên không có nguy cơ chạy quá lâu (ReDoS) | Đạt |
| Lớp chặn ghi log `return_claim_blocked` | Log chỉ ghi `session_id`, không ghi nội dung câu trả lời hay dữ liệu khách | Đạt |
| Thứ tự lớp chặn so với lọc canary | Lớp chặn chạy sau lọc canary và thay câu trả lời bằng câu cố định, không đưa lại nội dung đã lọc | Đạt |
| Chuẩn hoá NFC cho `reason` | Chuẩn hoá chạy trước kiểm canary; canary là chuỗi ASCII nên NFC không làm lọt canary; giới hạn 300 ký tự áp sau chuẩn hoá | Đạt |
| Prompt v3, v4 | Chỉ đổi quy tắc trích nguồn và quy tắc từ chối câu ngoài tài liệu; không thêm thông tin nội bộ hay mã bí mật | Đạt |

## Rủi ro chức năng ghi nhận
- Sau khi khách bấm xác nhận và yêu cầu đã được tạo, `pending_return` trở về rỗng; nếu ở lượt sau model nhắc lại "yêu cầu đã được tạo" thì lớp chặn có thể thay nhầm câu đúng.
- Rủi ro này không ảnh hưởng bảo mật; số lần chặn được đếm bằng `scripts/count_reference_counters.py` ở lần đo golden đầy đủ và xét ở triage.
