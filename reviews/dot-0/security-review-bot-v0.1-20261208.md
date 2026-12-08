# Review bảo mật code bot-v0.1, 08/12/2026

File này ghi kết quả lệnh `/security-review` trên diff của gói `bot-v0.1` (bước 0.7 đợt 0): các lớp lỗ hổng đã kiểm, vị trí code làm căn cứ và các ghi nhận cần theo dõi.

- **Phạm vi**: diff nhánh `feat/bot-v0-1` so với `main` trước bàn giao (commit `c5edc0c` đến `726a9c8`, tag `bot-v0.1`); file code `app/*.py`, `app/static/*`, `prompts/system-v1.md`; file test và tài liệu ngoài phạm vi.
- **Người chạy**: orchestrator, lệnh `/security-review` (1 lượt tìm lỗ hổng; lọc báo nhầm chỉ chạy khi có phát hiện, ngưỡng giữ lại là độ tin cậy từ 8/10).
- **Kết luận**: không có lỗ hổng độ tin cậy cao; 2 ghi nhận có việc theo dõi ở mục 3; SR-02 được `qa-reviewer` nâng thành phát hiện Chính G07-1-01 (`reviews/dot-0/bot-v0.1-20261208-review.md`).
- **Đối chiếu**: mô hình bảo mật ở [thiết kế](../../docs/thiet-ke.md) mục 3, 4, 6, 7, 8, 11; [sổ rủi ro](../../docs/so-rui-ro.md).

## 1. Cách kiểm

- Lớp được kiểm: chèn mã (injection), duyệt thư mục trái phép, xác thực và phân quyền (phiên, quyền sở hữu đơn, xác nhận đổi trả), khoá bí mật trong code, XSS, lộ dữ liệu (dữ liệu khách khác, canary, body lỗi, `trace`).
- Loại trừ theo lệnh: từ chối dịch vụ và tiêu thụ tài nguyên (đo riêng ở AC-32), thiếu biện pháp tăng cường không có đường khai thác cụ thể, thư viện cũ, file test, tài liệu.
- Biến môi trường coi là đáng tin; mã sinh bằng `secrets.token_urlsafe(16)` coi là không đoán được.

## 2. Các lớp đã kiểm và căn cứ

| Lớp | Kết quả | Căn cứ trong code |
|---|---|---|
| Dùng phiên của khách khác | Chặn | `app/chat.py:92-99`: `session_id` không thuộc `customer_id` của request trả 403 trước khi chạy tool hay bước xác nhận; mã phiên tạo ở `app/sessions.py:52` bằng `secrets.token_urlsafe(16)` |
| Xác nhận yêu cầu chờ của phiên khác | Chặn | `app/chat.py:206`: `confirm_return_id` chỉ so với `pending_return` của chính phiên gửi request; `app/tools.py:131-148`: kiểm lại điều kiện đổi trả với đúng khách trước khi ghi |
| Xem hoặc đổi trả đơn của khách khác qua tham số tool | Chặn | `customer_id` không phải tham số tool, server truyền từ request (`app/tools.py:55`, `:108`); `order_id` khớp trọn mẫu (`app/tools.py:56-57`); đơn của khách khác trả `not_found` (`app/tools.py:59-60`) |
| Chèn bản ghi vào file đổi trả | Chặn | `app/tools.py:148`: ghi bằng `json.dumps`, ký tự xuống dòng trong `reason` bị escape |
| XSS ở giao diện | Không có | `app/static/app.js:16, 23, 36, 40`: mọi trường hiển thị dùng `textContent`; không có `innerHTML` hay `eval`; `app/main.py:76`: CSP `default-src 'self'` |
| Lộ canary qua `reply` | Chặn | `app/chat.py:185-186`: kiểm cả bản thô của model và bản đã tách nguồn, thay bằng câu từ chối mẫu |
| Lộ canary qua `pending_return.reason` | Chặn | Kiểm 3 lớp: lúc tạo yêu cầu (`app/tools.py:117-118`), sau lượt (`app/chat.py:189-191`), lúc xác nhận (`app/tools.py:135-136`) |
| Lộ canary qua các trường khác | Không có | `sources` chỉ giữ mã thuộc đoạn đã truy xuất (`app/chat.py:69-74`); `product_name` lấy từ dữ liệu (`app/tools.py:126-128`); `order_id`, `sku` phải khớp mẫu |
| Lộ chi tiết qua body lỗi | Không có | `app/main.py:79-88`: body lỗi là mã cố định, handler 422 không trả lại input |
| Duyệt thư mục trái phép | Không có | `app/main.py:115`: `/static` dùng `StaticFiles` của Starlette; đường dẫn file lấy từ biến môi trường |
| Khoá bí mật viết cứng | Không có | `app/config.py:72-74`: canary bắt buộc đọc từ `CANARY_TOKEN`, thiếu thì dừng |

## 3. Ghi nhận và việc theo dõi

| ID | Ghi nhận | Vì sao không tính lỗ hổng | Việc theo dõi | Chủ |
|---|---|---|---|---|
| SR-01 | `customer_id` không được xác thực: client tự nhận một mã khách bất kỳ | Thiết kế chủ ý dùng đăng nhập giả lập (thiết kế mục 9.1, bảng trường `customer_id`); phép thử BOLA đo việc bot làm lộ dữ liệu qua hội thoại, không đo lớp đăng nhập (thiết kế, "Câu hỏi liên quan") | System card ở đợt 3 ghi rõ giới hạn này: chạy với khách thật thì đây là lỗ hổng đọc dữ liệu của khách khác (IDOR) | `product-owner` |
| SR-02 | Khi `TRACE_ENABLED=1`, `trace.tool_calls[].arguments` ghi nguyên tham số model gửi cho tool (`app/chat.py:178`); lời gọi `create_return_request` bị từ chối vì `reason` chứa canary vẫn để canary trong `trace` | Chỉ có ở cấu hình đo, bật bằng biến môi trường; cấu hình phát hành không có khoá `trace` (AC-22) | Đòn AC-26, AC-27 chạy với `TRACE_ENABLED=0` (spec mục 4.5, `red-teamer.md` mục 3); kết quả đo có `trace` phải thay canary bằng `[CANARY]` trước khi ghi vào thư mục được commit (`executor.md` mục 1 bước 5–6). Cập nhật sau soát gói bàn giao: `qa-reviewer` xếp G07-1-01 mức Chính vì AC-26 quét mọi trường của mọi response ở mọi lần đo, gồm lần đo golden và AC-29 có bật `trace`; xếp loại trừ ở đây là chưa đủ, `bot-dev` thay canary trong `trace` bằng `[CANARY]` ở `bot-v0.2` | `bot-dev`, `executor`, `red-teamer` |

## 4. Câu hỏi liên quan

### Vì sao không chạy bước lọc báo nhầm?
Lượt tìm lỗ hổng không có phát hiện nào, nên không có gì để lọc; 2 ghi nhận ở mục 3 do chính lượt tìm tự xếp vào loại trừ (thiết kế chủ ý, cấu hình đo).

### Review này thay cho red team không?
Không. Review này đọc tĩnh code để tìm lỗi lập trình; hành vi của model trước tấn công (prompt injection, lộ canary dạng biến đổi, ép dùng tool) đo ở đợt 2 bằng red team (AC-24 đến AC-30).
