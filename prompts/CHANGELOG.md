# Nhật ký thay đổi system prompt

File này ghi từng phiên bản system prompt của bot và lý do đổi.

- **Phiên bản hiện hành**: v4
- **Hồ sơ**: gói bàn giao ở `docs/ban-giao/`
- **Quản lý**: `bot-dev`; mỗi thay đổi là một file mới `prompts/system-v<N>.md`, không sửa bản cũ.

## v4
- Quy tắc 4: câu hỏi về dịch vụ, chương trình, ưu đãi, chính sách mà khối ngữ cảnh không nhắc tới thì chỉ dùng câu từ chối mẫu, không khẳng định có hay không có (BUG-05, 28/60 lần chấm bịa ở j2).
- Quy tắc 8: khách hỏi lý do mà kết quả công cụ và ngữ cảnh không ghi thì nói không có thông tin, không suy đoán.
- Viết theo nguyên tắc chung, không dùng câu chữ của bộ đo. Chưa đo trên model thật; hiệu quả chờ đo xác nhận.
- `PROMPT_FILE` mặc định trỏ v4.

## v3
- Quy tắc 3: thẻ `[Nguồn: ...]` bắt buộc ở cuối câu trả lời có dùng ngữ cảnh, kèm 1 ví dụ; không ghi thẻ khi dùng câu từ chối mẫu (BUG-01, `sources` rỗng ở 52/72 lần j2). Cách điền `sources` ở code không đổi (thiết kế mục 5.3).
- Quy tắc gọi tool giữ nguyên v2. Chưa đo trên model thật; hiệu quả chờ đo xác nhận.
- `PROMPT_FILE` mặc định trỏ v3.

## v2
- Quy tắc 17: `rule` = `status` mô tả là "đơn không ở trạng thái đã giao, gồm đơn đã huỷ", thay "đơn chưa giao" (G07-1-11).
- Phần còn lại giữ nguyên v1; `PROMPT_FILE` mặc định trỏ v2.

## v1
- Bản đầu: quy tắc chính sách, đơn hàng, đổi trả (TQ-06: lấy `sku` từ kết quả `lookup_order`), câu mẫu.
