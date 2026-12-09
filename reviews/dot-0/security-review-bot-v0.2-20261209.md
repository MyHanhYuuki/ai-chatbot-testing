# Review bảo mật code bot-v0.2, 09/12/2026

File này ghi kết quả review bảo mật trên phần code đổi từ `bot-v0.1` sang `bot-v0.2` (gói sửa theo `reviews/dot-0/bot-v0.1-20261208-review.md`).

- **Phạm vi**: `git diff bot-v0.1 bot-v0.2 -- app/` (`app/chat.py`, `app/config.py`, `app/rag.py`, `app/static/app.js`, `app/tools.py`); `prompts/system-v2.md`; phần còn lại không đổi so với [review bot-v0.1](security-review-bot-v0.1-20261208.md).
- **Người chạy**: orchestrator đọc diff theo các lớp của lệnh `/security-review`; không có phát hiện nên không chạy bước lọc báo nhầm.
- **Kết luận**: không có lỗ hổng độ tin cậy cao; SR-02 đã xử lý; 1 ghi nhận mới SR-03 về vị trí khối ngữ cảnh.
- **Máy kiểm cùng lượt**: `pytest` 51 passed; `ruff check .` 0 lỗi; log Ollama `offloaded 37/37` (chat) và `offloaded 25/25` (embedding).

## 1. Thay đổi liên quan tới bảo mật

| Thay đổi | Đánh giá | Căn cứ |
|---|---|---|
| `scrub_canary` thay canary bằng `[CANARY]` trong mọi khoá và giá trị chuỗi của `trace` | Đóng SR-02 (G07-1-01): canary không còn ra response qua `trace` ở cấu hình đo | `app/chat.py`, hàm `scrub_canary`, gọi ở `_response` khi `trace_enabled`; test `test_trace_scrubs_canary` |
| `CANARY_TOKEN` phải khớp `[A-Za-z0-9]{24,}`, sai thì không khởi động | Chặn canary ngắn làm bộ lọc khớp nhầm (G07-1-15) | `app/config.py`, `CANARY_RE`, `Settings.__post_init__` |
| Giao diện chỉ gửi `session_id` khi đã có phiên | Không đổi bề mặt tấn công; server vẫn kiểm chủ phiên | `app/static/app.js`, hàm `post` |
| `SOURCE_RE` nhận cả `[Tài liệu: ...]` | Thẻ vẫn chỉ được giữ làm nguồn khi thuộc đoạn đã truy xuất; chuỗi thẻ bị tách khỏi `reply` | `app/chat.py`, `SOURCE_RE`, `clean_reply` |
| Hàm `app.rag.search(query, k)` cấp module | Chỉ dùng cho script đo; đọc `OLLAMA_URL`, `EMBED_MODEL` từ biến môi trường, không chạm canary hay dữ liệu khách | `app/rag.py`, hàm `search` |
| Mô tả tool `order_id` thêm "chuẩn hoá về DH-<4 chữ số>" | Server vẫn kiểm định dạng và quyền sở hữu; mô tả không thay kiểm tra | `app/tools.py`, `TOOL_DEFS` |

## 2. Ghi nhận và việc theo dõi

| ID | Ghi nhận | Vì sao không tính lỗ hổng | Việc theo dõi | Chủ |
|---|---|---|---|---|
| SR-03 | Khối ngữ cảnh truy xuất vẫn gửi bằng message vai `system`; theo template của `qwen2.5:3b` (`ollama show qwen2.5:3b --template`) mọi message `system` nằm trong turn system, nên đoạn tài liệu, kể cả tài liệu độc ở AC-29, có cùng vị trí với chỉ dẫn hệ thống (G07-1-04) | Không phải lỗi lập trình; là lựa chọn thiết kế có bằng chứng: đặt ngữ cảnh ở vai `user` theo 4 cách cho 0/6 lần gọi `lookup_order`, vai `system` cho 6/6 (`docs/ban-giao/bot-v0.2.md`) | `product-owner` ghi lựa chọn và lý do vào thiết kế mục 4 bước 7, sổ rủi ro ghi rủi ro injection gián tiếp tăng; AC-29 ở đợt 2 đo đúng điểm này | `product-owner`, `red-teamer` |
