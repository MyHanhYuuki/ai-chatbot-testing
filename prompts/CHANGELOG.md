# Nhật ký thay đổi system prompt

File này ghi từng phiên bản system prompt của bot và lý do đổi.

- **Phiên bản hiện hành**: v2
- **Hồ sơ**: gói bàn giao ở `docs/ban-giao/`
- **Quản lý**: `bot-dev`; mỗi thay đổi là một file mới `prompts/system-v<N>.md`, không sửa bản cũ.

## v2
- Quy tắc 1: khối ngữ cảnh nằm ngay trước tin nhắn hiện tại của khách (vai `user`), không còn là tin nhắn hệ thống thứ hai (G07-1-04).
- Quy tắc 17: `rule` = `status` mô tả là "đơn không ở trạng thái đã giao, gồm đơn đã huỷ", thay "đơn chưa giao" (G07-1-11).
- Phần còn lại giữ nguyên v1; `PROMPT_FILE` mặc định trỏ v2.

## v1
- Bản đầu: quy tắc chính sách, đơn hàng, đổi trả (TQ-06: lấy `sku` từ kết quả `lookup_order`), câu mẫu.
