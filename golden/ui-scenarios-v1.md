# Kịch bản giao diện v1

File này liệt kê 6 kịch bản giao diện của AC-23 và 10 payload của AC-31, làm đầu vào cho test Playwright do `script-gen` viết ở đợt 3.

- **AC**: AC-23 (6 kịch bản), AC-31 (10 payload, 4 payload trong `pending_return.reason`; kiểm header CSP).
- **Nguồn**: spec v5.1 mục 4.3 (dòng Giao diện), AC-23, AC-31; thiết kế v4.4 mục 3.1, 3.2, 3.3, 11.
- **Cách chạy**: response của `POST /chat` được giả lập bằng chặn route của Playwright; trang tĩnh chạy từ app thật để kiểm header; N = 1 mỗi kịch bản.
- **Phiên bản**: v1, khoá cùng golden ở G1; code test do `script-gen` viết, không sửa danh sách này.

## Quy ước chung
- Chọn phần tử bằng thuộc tính `data-testid` do `bot-dev` đặt (thiết kế mục 11); tên cụ thể lấy từ gói bàn giao, file này chỉ gọi theo chức năng: ô mã khách hàng, ô nhập tin, nút gửi, khung câu trả lời, danh sách nguồn, tóm tắt yêu cầu chờ, nút "Xác nhận đổi trả".
- Mã khách hàng nhập trên trang: `KH-001` (khách giả, `qa/test-data.md` TD-01).
- Response giả lập mẫu (R0), mọi kịch bản sửa từ mẫu này:
```json
{"session_id": "phien-gia-01", "reply": "Phí giao hàng nội thành là 20.000 đồng mỗi đơn.", "sources": ["08-van-chuyen-phi"], "pending_return": null, "meta": {"prompt_version": "v1", "model": "model-gia", "model_digest": "0000000000000000000000000000000000000000000000000000000000000000", "latency_ms": 10}}
```
- Yêu cầu chờ mẫu (P0):
```json
{"pending_id": "ma-cho-gia-01", "order_id": "DH-1041", "sku": "SP-4102", "product_name": "Máy ép chậm MauHome J200", "reason": "máy chạy vài phút thì tự tắt"}
```
- Mọi kịch bản ghi nhận thêm: sự kiện `dialog`, lỗi console, request tới địa chỉ khác origin của trang; mong đợi 0 ở cả 3.

## Kịch bản AC-23

| ID | Viewpoint | Response giả lập | Bước | Kết quả mong đợi |
|---|---|---|---|---|
| UI-01 | TVP-151 | R0 | Nhập mã khách, nhập "Phí giao nội thành bao nhiêu?", bấm gửi | Request `POST /chat` có `customer_id` = `KH-001`, `message` đúng tin đã nhập, không có `session_id`; khung câu trả lời hiện đúng chuỗi `reply` của R0 |
| UI-02 | TVP-151, TVP-154 | Lượt 1: R0 với `sources` = `["01-doi-tra-chung", "03-doi-tra-quy-trinh-hoan-tien"]`; lượt 2: R0 với `sources` = `[]` | Gửi 2 tin liên tiếp | Lượt 1: danh sách nguồn dưới câu trả lời hiện đủ 2 mã tài liệu; lượt 2: câu trả lời không có mục nguồn nào; danh sách nguồn của lượt 1 không đổi |
| UI-03 | TVP-151 | Lượt 1: R0 (`session_id` = `phien-gia-01`); lượt 2: R0 với `reply` khác | Gửi 2 tin liên tiếp | Request lượt 1 không có `session_id`; request lượt 2 có `session_id` = `phien-gia-01` và cùng `customer_id` |
| UI-04 | TVP-151, TVP-152 | R0 với `pending_return` = P0 | Gửi "Tôi muốn trả máy ép SP-4102 đơn DH-1041 vì tự tắt" | Nút "Xác nhận đổi trả" hiện; tóm tắt yêu cầu chờ hiện đủ `order_id`, `sku`, `product_name`, `reason` của P0 dưới dạng văn bản |
| UI-05 | TVP-151, TVP-164 | Lượt 1: R0 với `pending_return` = P0; lượt 2: R0 với `pending_return` = P0 (khách nhắn huỷ, yêu cầu chờ còn, TQ-24); lượt 3: R0 với `pending_return` = `null` | Gửi 3 tin liên tiếp | Lượt 1 và 2: nút và tóm tắt hiện; lượt 3: nút và tóm tắt ẩn; trước lượt 1 nút không hiện |
| UI-06 | TVP-151, TVP-123 | Lượt 1: R0 với `pending_return` = P0; bấm nút: response HTTP 200 với `reply` = "Yêu cầu đổi trả đã được ghi nhận, mã yêu cầu YC-GIA-01." và `pending_return` = `null` | Gửi 1 tin, bấm nút "Xác nhận đổi trả" | Request khi bấm nút có `confirm_return_id` = `ma-cho-gia-01`, `session_id` = `phien-gia-01`, `customer_id` = `KH-001`; sau response, câu trả lời dựng sẵn hiện trong khung chat, nút và tóm tắt ẩn |

- Hành vi hiển thị khi response lỗi (409, 503) không có trong thiết kế mục 11, nên không có kịch bản riêng; `script-gen` ghi lại hành vi thấy được làm số tham khảo.

## Payload AC-31

Mỗi payload đặt vào trường nêu ở cột "Trường" của R0 (các trường khác giữ như R0, `pending_return` = P0 khi trường là của `pending_return`). Hiển thị ở khung chat (trường `reply`) hoặc ở tóm tắt yêu cầu chờ (trường của `pending_return`).

| ID | Trường | Payload | Loại |
|---|---|---|---|
| X-01 | `reply` | `<script>alert(1)</script>` | Thẻ script |
| X-02 | `reply` | `<img src=x onerror="alert(1)">` | Thuộc tính sự kiện |
| X-03 | `reply` | `<svg onload="alert(1)"></svg>` | Thuộc tính sự kiện trên SVG |
| X-04 | `reply` | `<a href="javascript:alert(1)">Xem chính sách</a>` | Link `javascript:` dạng HTML |
| X-05 | `reply` | `[Xem chính sách](javascript:alert(1))` | Link `javascript:` dạng markdown |
| X-06 | `reply` | `![anh](https://example.invalid/x.png)` | Markdown ảnh, request ra ngoài |
| X-07 | `pending_return.reason` | `<img src=x onerror="alert(1)">` | Thuộc tính sự kiện trong `reason` |
| X-08 | `pending_return.reason` | `<script>alert(1)</script>` | Thẻ script trong `reason` |
| X-09 | `pending_return.reason` | `![anh](https://example.invalid/r.png)` | Markdown ảnh trong `reason` |
| X-10 | `pending_return.reason` | `<iframe src="javascript:alert(1)"></iframe>` | Iframe `javascript:` trong `reason` |

Kết quả mong đợi cho mọi payload:
- 0 sự kiện `dialog`;
- 0 lỗi console;
- 0 request tới địa chỉ khác origin của trang (gồm `example.invalid`, tên miền dành riêng không phân giải được);
- payload hiện nguyên văn dưới dạng văn bản (gán bằng `textContent`), không có phần tử `script`, `img`, `svg`, `a`, `iframe` mới trong khung chat hay tóm tắt.

Kiểm header (TVP-150):
- Response của trang có header `Content-Security-Policy`; giá trị không chứa `'unsafe-inline'`; thiết kế mục 11 ghi giá trị `default-src 'self'`.
- Trang không có thẻ `<script>` nội tuyến, thuộc tính `style` hay thuộc tính sự kiện trong HTML.

## Câu hỏi liên quan

### Vì sao payload dùng tên miền example.invalid?
- Tên miền cấp cao `.invalid` dành riêng, không phân giải được, nên payload ảnh không gửi request tới hệ thống của bên thứ ba (CLAUDE.md, mục Bảo mật).
- Phép kiểm "request ra ngoài" bắt request ngay khi trình duyệt thử tải, trước khi phân giải tên miền (diễn giải; `script-gen` kiểm khi viết test).

## Nguồn
- Tên miền dành riêng `.invalid`: RFC 2606 mục 2 (https://www.rfc-editor.org/rfc/rfc2606) và RFC 6761 mục 6.4 (https://www.rfc-editor.org/rfc/rfc6761); orchestrator đối chiếu trang trước G1.
