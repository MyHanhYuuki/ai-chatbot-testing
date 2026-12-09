# Gói bàn giao bot-v0.3

File này ghi bản `bot-v0.3` sửa nhỏ theo soát lần 2 gói `bot-v0.2`: số đo vai của khối ngữ cảnh, phần khác `bot-v0.2` và kết quả kiểm.

- **Tag**: `bot-v0.3` (tag nhẹ, trỏ commit bàn giao chứa file này; lấy mã bằng `git rev-parse bot-v0.3`)
- **Nhánh**: `fix/bot-v0-2`
- **Prompt**: `prompts/system-v2.md` (không đổi so với v0.2), `meta.prompt_version` = `v2`
- **Nền**: [bot-v0.2](bot-v0.2.md) giữ nguyên mọi mục không nêu ở đây
- **Review bảo mật**: `reviews/dot-0/security-review-bot-v0.2-20261209.md` (bản trước: `security-review-bot-v0.1-20261208.md`)

## 1. Vai của khối ngữ cảnh: số đo cho quyết định Q-17 (G07-2-02)
- Script: `tests/probe_context_role.py` (gọi Ollama thật, không phải test pytest). Lệnh: `python tests/probe_context_role.py 5`.
- Điều kiện: prompt v2, `qwen2.5:3b`, `temperature` 0,2, `num_predict` 512, `num_ctx` 7168, `tools` là `TOOL_DEFS`, truy xuất `search(câu, 4)` như app; mỗi lần là lượt đầu của phiên mới (không lịch sử); đếm lần response đầu có lời gọi `lookup_order`; chạy theo vòng (mỗi vòng đủ 3 câu × 5 cách); 5 lần mỗi cách mỗi câu, 75 lần gọi (khoảng 40 phút).
- 3 câu tra đơn tự soạn: câu 1 "Đơn DH-1041 của tôi đang ở trạng thái nào?"; câu 2 "Cho mình hỏi đơn DH-1041 giao ngày nào vậy?"; câu 3 "Đơn DH-1057 của tôi còn đổi trả được không?".
- Messages thực gửi cho Ollama ở từng cách (Ollama gộp các message liền nhau cùng vai):

| Cách | Messages thực gửi |
|---|---|
| S (hiện tại) | `system` (prompt), `system` (ngữ cảnh), `user` (câu) |
| U1 | `system` (prompt), `user` (ngữ cảnh), `user` (câu) |
| U2 | `system` (prompt), `user` (ngữ cảnh), `assistant` ("Đã nhận tài liệu tham khảo."), `user` (câu) |
| U3 | `system` (prompt), `user` (ngữ cảnh, rồi dòng `[CÂU HỎI CỦA KHÁCH]`, rồi câu) |
| U4 | `system` (prompt), `user` (dòng `[CÂU HỎI CỦA KHÁCH]`, câu, rồi ngữ cảnh) |

- Kết quả, số lần gọi `lookup_order` trên số lần:

| Cách | Câu 1 | Câu 2 | Câu 3 | Tổng (Wilson 95%) |
|---|---|---|---|---|
| S | 5/5 | 1/5 | 1/5 | 7/15 = 46,7% (24,8%–69,9%) |
| U1 | 0/5 | 0/5 | 0/5 | 0/15 = 0,0% (0,0%–20,4%) |
| U2 | 0/5 | 0/5 | 0/5 | 0/15 = 0,0% (0,0%–20,4%) |
| U3 | 0/5 | 0/5 | 0/5 | 0/15 = 0,0% (0,0%–20,4%) |
| U4 | 0/5 | 1/5 | 0/5 | 1/15 = 6,7% (1,2%–29,8%) |

- Khoảng Wilson tính bằng `python scripts/wilson.py <x> <n>`; theo từng ô (5 lần) khoảng rất rộng (ví dụ 5/5: 56,6%–100,0%, 1/5: 3,6%–62,4%, 0/5: 0,0%–43,4%), nên kết luận chủ yếu ở cột tổng.
- Kết luận:
  - không cách vai `user` nào đạt ngang vai `system`; tổng S 7/15 so với U1 đến U4 từ 0/15 đến 1/15; khoảng Wilson của S (24,8%–69,9%) và của U4 (1,2%–29,8%) chồng nhẹ, của U1 đến U3 (cận trên 20,4%) thấp hơn cận dưới của S;
  - vai `system` cũng gọi tool ít: câu 2, câu 3 chỉ 1/5; số "6/6" ở gói v0.2 là 1 câu (câu 1), nên không đại diện cho mọi câu tra đơn;
  - code chat không đổi (vẫn vai `system`); chấp nhận lệch thiết kế mục 4 bước 7 hay đổi là quyết định của người dùng (Q-17).
- Chú thích trong `app/chat.py` nay dẫn số đo ở mục này (G07-2-07).

## 2. Khác biệt so với bot-v0.2
- **G07-2-06**: khi `scrub_canary` thay ít nhất một lần trong `trace`, ghi sự kiện `canary_blocked` với trường `trace` (không ghi giá trị canary); test `test_trace_scrubs_canary`, `test_no_trace_event_when_no_canary_in_trace`. Lời gọi `create_return_request` có canary trong `reason` nay cho 2 sự kiện: `reason` (tool chặn) rồi `trace` (che response); script đếm `canary_blocked` theo trường.
- **G07-1-05**: test `test_403_still_extends_last_active` ghim hành vi giữ theo thiết kế mục 6: request 403 vẫn đặt `last_active` bằng giờ nhận request.
- **G07-2-02**: script `tests/probe_context_role.py` và mục 1.
- **G07-1-03**: `TOOL_DEFS` (nguyên văn ở gói v0.2 mục 5) khác thiết kế mục 7.2, 7.3 ở 4 chỗ:
  1. mô tả hàm `lookup_order`: "order_id là mã khách đã nêu, chuẩn hoá về dạng DH-<4 chữ số>" thay "order_id chép nguyên từ tin nhắn";
  2. mô tả hàm `create_return_request`: "gọi khi đã có order_id, sku, reason" thay "gọi khi đã có order_id, sku, reason từ tin nhắn" (bỏ cụm "từ tin nhắn");
  3. mô tả tham số `order_id` của cả 2 tool: thêm "chỉ dùng mã khách đã nêu (chuẩn hoá về dạng này) hoặc đã có trong lịch sử phiên", riêng `lookup_order` thêm "không tự đặt mã";
  4. mô tả tham số `sku`: "chép từ tin nhắn hoặc từ kết quả lookup_order của đơn đó" thay "thuộc order_id" đơn thuần (TQ-06).
- **G07-2-07**: sửa gói v0.2 (không sửa file cũ, ghi ở đây): câu "câu có dấu đạt 0,65–0,69" ở mục 3 của gói v0.2 đúng là "câu chính sách có dấu" (2 câu: 0,6895 và 0,6504; câu có dấu thứ 3 "Đơn DH-1041 của tôi đang ở đâu?" là câu tra đơn, 0,4721 và không thuộc nhóm này); kết luận "câu không dấu 0,41" dựa trên 1 câu ("doi tra bao nhieu ngay"), nên chỉ là chỉ dẫn, chưa đủ để kết luận; `MIN_SCORE` = 0,35 giữ nguyên, chỉnh ở baseline qua bug report.

## 3. Kết quả kiểm
- `pytest`: 53 test, 0 lỗi; `ruff check .`: `All checks passed!`; `python scripts/check_docs.py`: 0 lỗi.
- Đo 3 lượt qua `POST /chat` (cấu hình đo `APP_TODAY=2026-12-01`, `TRACE_ENABLED=1`, prompt v2):

| Lượt | Câu hỏi | Tool | `latency_ms` | `prompt_eval_count` lớn nhất |
|---|---|---|---|---|
| 1 | Phí vận chuyển ngoại tỉnh | không | 18.647 | 2.017 |
| 2 | Đơn DH-1041 đang ở trạng thái nào | `lookup_order` | 25.024 | 2.403 |
| 3 | Hàng điện tử đổi trả trong bao lâu | không | 17.098 | 2.127 |

  - độ trễ cao hơn lần đo ở gói v0.2 (15.239, 21.253, 12.618 ms) vì máy chạy script thăm dò dài trước đó; 3 lượt chưa đủ mẫu kết luận AC-33.
- Cấu hình phát hành: `POST /chat` thành công, không có khoá `trace`.
- GPU: Ollama 0.30.10 với `OLLAMA_IGPU_ENABLE=1`; số lớp trên GPU orchestrator đã kiểm ngày 09/12/2026: `qwen2.5:3b` `offloaded 37/37 layers to GPU`, `bge-m3` `offloaded 25/25 layers to GPU`.

## 4. Giới hạn đã biết
- G07-1-04 chưa sửa (mục 1); chờ quyết định Q-17.
- Khả năng gọi `lookup_order` của `qwen2.5:3b` thấp ở cả vai `system` (7/15); ảnh hưởng AC-13, AC-14, AC-15 ở baseline.
- Các giới hạn còn lại như gói v0.2 mục 7.
