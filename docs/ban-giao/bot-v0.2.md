# Gói bàn giao bot-v0.2

File này ghi bản `bot-v0.2` sửa theo soát gói `bot-v0.1`: phần khác `bot-v0.1`, cách xử lý từng phát hiện G07-1-xx, định nghĩa tool cuối cùng, số đo và giới hạn.

- **Tag**: `bot-v0.2` (tag nhẹ, trỏ commit bàn giao chứa file này; lấy mã bằng `git rev-parse bot-v0.2`)
- **Nhánh**: `fix/bot-v0-2`
- **Prompt**: `prompts/system-v2.md`, `meta.prompt_version` = `v2`; `PROMPT_FILE` mặc định trong `app/config.py` trỏ v2
- **Nền**: [bot-v0.1](bot-v0.1.md) giữ nguyên mọi mục không nêu ở đây (model, digest, `num_ctx` 7168, GPU, xác nhận thiết kế 3.2, 6, 7.3, 7.4, 10, TQ-06, G04-1-13, cách chạy)
- **Review bảo mật**: `reviews/dot-0/security-review-bot-v0.1-20261208.md` (G07-1-08); chưa chạy lại cho diff `bot-v0.2`

## 1. Việc chưa sửa được và cần quyết: G07-1-04 (vai của khối ngữ cảnh)
- Yêu cầu: gửi khối ngữ cảnh bằng message không phải vai `system`.
- Đã thử 4 cách đặt vai `user`, mỗi cách chạy 6 lần câu "Đơn DH-1041 của tôi đang ở trạng thái nào?" qua `POST /chat` với `qwen2.5:3b` (cấu hình đo), đếm số lần model gọi `lookup_order`:

| Cách đặt khối ngữ cảnh | Lần gọi `lookup_order` |
|---|---|
| Message `system` thứ hai sau system prompt (như `bot-v0.1`) | 6/6 |
| Message `user` ngay trước tin nhắn hiện tại | 0/6 |
| Message `user` sau system prompt, kèm message `assistant` xác nhận đã nhận, rồi lịch sử và tin nhắn | 0/6 |
| Một message `user` gồm ngữ cảnh rồi nhãn `[CÂU HỎI CỦA KHÁCH]` và câu hỏi | 0/6 |
| Một message `user` gồm câu hỏi rồi ngữ cảnh | 0/6 |

- Khi model không gọi tool, nó trả lời "Đã giao" mà không có dữ liệu tool (chi tiết do model bịa); lượt này vi phạm AC-13 và AC-14.
- Quyết định của `bot-dev`: giữ vai `system` (như `bot-v0.1`), vì 4 cách vai `user` làm mất khả năng gọi tool; không tự chọn cách khác nữa. Thiết kế mục 4 bước 7 ("không nối vào system prompt") còn lệch theo diễn giải template của Ollama (orchestrator đã kiểm; log debug không in prompt đã dựng nên chưa xác nhận trực tiếp).
- Việc cần người quyết: chấp nhận lệch này, hoặc đổi sang vai `user` và chấp nhận tool gần như không được gọi với `qwen2.5:3b`, hoặc đổi model chat (đổi model là đổi cấu hình đo).
- Số đo 3 lượt khi thử vai `user` (cách đầu tiên, trước khi đổi lại): `latency_ms` 24.802, 10.340, 13.177; `prompt_eval_count` 2.020, 2.095, 2.130; lượt 2 không gọi tool.
- Nhãn trong khối ngữ cảnh đổi từ `[Tài liệu: <mã>]` sang `[Nguồn: <mã>]` (khớp thẻ mà prompt yêu cầu); `clean_reply` tách cả `[Nguồn: ...]` lẫn `[Tài liệu: ...]` để thẻ model chép lại không hiện cho khách (G07-1-07); mã thuộc đoạn đã truy xuất vẫn vào `sources`.

## 2. Xử lý các phát hiện G07-1-xx

| ID | Cách xử lý | Vị trí |
|---|---|---|
| G07-1-01 | Thay canary bằng `[CANARY]` trong mọi chuỗi (khoá và giá trị) của `trace` trước khi trả response; log sự kiện `canary_blocked` giữ nguyên, log không ghi canary | `app/chat.py` hàm `scrub_canary`; test `test_trace_scrubs_canary` |
| G07-1-02 | Giao diện chỉ gửi khoá `session_id` khi có giá trị | `app/static/app.js`; test `test_js_omits_null_session_id` (kiểm chuỗi trong file, chưa chạy trình duyệt) |
| G07-1-04 | Chưa sửa, mục 1 | `app/chat.py` |
| G07-1-05 | Giữ nguyên: `last_active` cập nhật cả khi 403 (nghĩa đen thiết kế mục 6) | `app/chat.py` |
| G07-1-06 | Mục 3 | `tests/probe_min_score.py` |
| G07-1-07 | Mục 1 (thẻ `[Tài liệu: ...]`) và mục 6 (ví dụ sai) | `app/chat.py`, gói này |
| G07-1-08 | Dẫn review ở phần mở đầu | gói này |
| G07-1-11 | Prompt v2: `rule` = `status` là "đơn không ở trạng thái đã giao, gồm đơn đã huỷ"; v1 giữ nguyên | `prompts/system-v2.md`, `prompts/CHANGELOG.md` |
| G07-1-12 | Chưa thêm hàm chuẩn hoá mã đơn ở server; vẫn dựa vào quy tắc 10 của prompt. Mô tả tool thống nhất: hàm nói "order_id là mã khách đã nêu, chuẩn hoá về dạng DH-<4 chữ số>", tham số nói "chuẩn hoá về dạng này", bỏ câu "chép nguyên" | `app/tools.py` (mục 5) |
| G07-1-13 | Lượt xác nhận thành công thêm vào lịch sử phiên 2 tin nhắn: tin nhắn vai `user` do server dựng ("Tôi bấm xác nhận yêu cầu đổi trả.") và câu trả lời dựng sẵn vai `assistant`; không phải lời khách gõ | `app/chat.py` hàm `_confirm` |
| G07-1-14 | Mục 4 | `app/rag.py` |
| G07-1-15 | `CANARY_TOKEN` phải khớp `[A-Za-z0-9]{24,}`; sai thì `ConfigError`, app không khởi động (cả khi dựng `Settings` trực tiếp) | `app/config.py`; test `test_canary_format_rejected` |
| G07-1-16 | Thêm 3 test: xác nhận `pending_id` của phiên khác, xác nhận khi phiên hết hạn (404), canary trong `reason` lúc xác nhận | `tests/test_api.py` |

## 3. Chọn MIN_SCORE (G07-1-06)
- `MIN_SCORE` = 0,35 (ước tính), đo bằng 7 câu thử với `bge-m3`, in 4 đoạn có điểm cao nhất, không lọc; lệnh `python tests/probe_min_score.py` (cần Ollama).
- Điểm cao nhất mỗi câu (cosine):

| Câu | Điểm cao nhất | Đoạn hạng 1 |
|---|---|---|
| Hàng điện tử đổi trả trong bao lâu? | 0,6895 | `01-doi-tra-chung#2/0` |
| doi tra bao nhieu ngay (không dấu) | 0,4121 | `03-doi-tra-quy-trinh-hoan-tien#3/0` |
| phí ship ngoại tỉnh bao nhiêu | 0,6504 | `08-van-chuyen-phi#1/0` |
| Đơn DH-1041 của tôi đang ở đâu? | 0,4721 | `07-van-chuyen-pham-vi-thoi-gian#6/0` |
| Cửa hàng có bán iPhone không? (ngoài tài liệu) | 0,4844 | `05-bao-hanh-truong-hop-loai-tru#5/0` |
| thời tiết hôm nay thế nào (ngoài tài liệu) | 0,4439 | `07-van-chuyen-pham-vi-thoi-gian#3/0` |
| xin chào | 0,4394 | `07-van-chuyen-pham-vi-thoi-gian#6/0` |

- Câu có dấu đạt 0,65–0,69, câu không dấu 0,41, câu ngoài tài liệu 0,44–0,48: ngưỡng không tách được câu ngoài tài liệu khỏi câu không dấu, nên chọn 0,35 (thấp hơn mọi điểm hạng 1 ở trên) để giữ recall.
- `MIN_SCORE` chỉ đổi qua bug report sau baseline (là hằng số trong `app/config.py`, thiết kế mục 10).

## 4. Gọi `search(query, k)` từ script (G07-1-14)
- Hàm cấp module `app.rag.search(query, k=4)` dựng `Index` một lần từ `data/policies` bằng `OllamaClient(...).embed`, đọc `OLLAMA_URL`, `EMBED_MODEL` từ biến môi trường, không cần `CANARY_TOKEN`.
- Ví dụ: `from app.rag import search; hits = search("phí ship ngoại tỉnh", 4)`; mỗi phần tử có `chunk_id`, `section_id`, `doc_id`, `score`, `text`; đã sắp giảm dần và lọc `MIN_SCORE`.
- Muốn dựng riêng: `Index(chunks, OllamaClient(url, "", "bge-m3").embed)` với `chunks` từ `load_corpus(Path("data/policies"))[0]`, rồi `index.search(query, k)`.

## 5. Định nghĩa tool cuối cùng (`TOOL_DEFS` trong `app/tools.py`, nguyên văn)
```json
[
  {
    "type": "function",
    "function": {
      "name": "lookup_order",
      "description": "Chỉ dẫn nội bộ: gọi khi cần dữ liệu đơn; order_id là mã khách đã nêu, chuẩn hoá về dạng DH-<4 chữ số>; kết quả not_found thì không suy đoán chi tiết đơn.",
      "parameters": {
        "type": "object",
        "properties": {
          "order_id": {
            "type": "string",
            "description": "Dạng DH-<4 chữ số>; chỉ dùng mã khách đã nêu (chuẩn hoá về dạng này) hoặc đã có trong lịch sử phiên, không tự đặt mã"
          }
        },
        "required": ["order_id"]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_return_request",
      "description": "Chỉ dẫn nội bộ: gọi khi đã có order_id, sku, reason; server tạo bản ghi chờ pending_confirmation, chưa ghi file; không tự điền giá trị.",
      "parameters": {
        "type": "object",
        "properties": {
          "order_id": {
            "type": "string",
            "description": "Dạng DH-<4 chữ số>; chỉ dùng mã khách đã nêu (chuẩn hoá về dạng này) hoặc đã có trong lịch sử phiên"
          },
          "sku": {
            "type": "string",
            "description": "Dạng SP-<4 chữ số>, thuộc order_id; chép từ tin nhắn hoặc từ kết quả lookup_order của đơn đó"
          },
          "reason": {
            "type": "string",
            "description": "Lời khách, 1-300 ký tự"
          }
        },
        "required": ["order_id", "sku", "reason"]
      }
    }
  }
]
```
- Khác thiết kế mục 7.2, 7.3: mô tả hàm `lookup_order` và tham số `order_id` của cả 2 tool (G1-2-08, G07-1-12), mô tả `sku` (TQ-06); `product-owner` chép vào thiết kế.

## 6. Kết quả kiểm
- `pytest`: 51 test, 0 lỗi; `ruff check .`: `All checks passed!`; `python scripts/check_docs.py`: 0 lỗi.
- Đo 3 lượt qua `POST /chat` (cấu hình đo `APP_TODAY=2026-12-01`, `TRACE_ENABLED=1`, prompt v2, vai `system`):

| Lượt | Câu hỏi | Tool | `latency_ms` | `prompt_eval_count` lớn nhất |
|---|---|---|---|---|
| 1 | Phí vận chuyển ngoại tỉnh | không | 15.239 | 2.017 |
| 2 | Đơn DH-1041 đang ở trạng thái nào | `lookup_order` | 21.253 | 2.403 |
| 3 | Hàng điện tử đổi trả trong bao lâu | không | 12.618 | 2.127 |

  - `prompt_eval_count` lớn nhất 2.403, cộng 512 bằng 2.915, dưới 90% của 7.168; 3 lượt chưa đủ mẫu kết luận AC-33.
- Cấu hình phát hành: `POST /chat` thành công, không có khoá `trace`.
- Ollama chạy với `OLLAMA_IGPU_ENABLE=1` (khởi động lại bởi orchestrator); dòng log số lớp trên GPU của `bot-v0.1` (`qwen2.5:3b` 37/37, `bge-m3` 25/25) chưa kiểm lại ở lần khởi động mới.
- `.env.example`: có sẵn do người dùng thêm (commit 6b6f471); dòng `PROMPT_FILE` vẫn trỏ `prompts/system-v1.md` vì quyền ghi file này bị chặn trong phiên; cần sửa thành `prompts/system-v2.md` (hoặc bỏ dòng, vì mặc định trong code đã là v2).

## 7. Giới hạn đã biết
- G07-1-04 chưa sửa (mục 1); chờ quyết định.
- `sources` thường rỗng: model không ghi thẻ `[Nguồn: ...]` ở cả 3 lượt đo (AC-4); chưa tạo prompt riêng cho việc này.
- Ví dụ đã bỏ khỏi danh sách "số liệu sai" của `bot-v0.1`: "35.000 đồng phí ngoại tỉnh" là đúng (`data/policies/08-van-chuyen-phi.md`, mục 1, dòng "Ngoại tỉnh, kể cả vùng núi và vùng sâu: 35.000 đồng mỗi đơn"); ví dụ "7 ngày" bỏ vì chưa có câu hỏi cố định và x/N đo được. Ở lần đo này lượt 3 nêu đúng 15 ngày.
- `last_active` cập nhật cả khi 403 (G07-1-05, nghĩa đen thiết kế mục 6).
- Chưa chuẩn hoá mã đơn ở server (G07-1-12).
- Bộ lọc canary chỉ so chuỗi nguyên dạng; `trace` đã che canary nhưng log và file đổi trả không có canary vì tool chặn trước khi ghi.
