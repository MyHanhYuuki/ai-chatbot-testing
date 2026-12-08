# Gói bàn giao bot-v0.1

File này ghi bản chatbot `bot-v0.1` bàn giao cho bước đo baseline: phiên bản, model, cách chạy, xác nhận thiết kế, kết quả kiểm và giới hạn đã biết.

- **Tag**: `bot-v0.1` (tag nhẹ, trỏ commit bàn giao chứa file này; lấy mã bằng `git rev-parse bot-v0.1`)
- **Nhánh**: `feat/bot-v0-1`
- **Prompt**: `prompts/system-v1.md`, `meta.prompt_version` = `v1`
- **Người làm**: `bot-dev`, bước 0.7 đợt 0
- **Quy mô code**: 756 dòng trong `app/*.py` (634 dòng không tính dòng trống và dòng chú thích; lệnh `wc -l app/*.py` và `grep -v -E '^\s*(#|$)' app/*.py | wc -l`), cao hơn ước tính 300–500 dòng ở thiết kế mục 1 do thêm xử lý lỗi, log và kiểm tham số

## 1. Model

| Vai trò | Tên | Digest đầy đủ (64 ký tự hex, từ `GET /api/tags`) |
|---|---|---|
| Chat | `qwen2.5:3b` | `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` |
| Embedding | `bge-m3` (tên trong Ollama: `bge-m3:latest`) | `7907646426070047a77226ac3e684fbbe8410524f7b4a74d02837e43f2146bab` |

- Lý do chọn `qwen2.5:3b`:
  - nhánh 3–4B của Q-03; có tool calling (nhãn `tools`);
  - `qwen2.5:7b` chậm (p50 51 giây, thiết kế mục 2) nên bỏ.
- Lý do chọn `bge-m3`: đa ngôn ngữ, xử lý được câu tiếng Việt có dấu và không dấu (Q-07); vector 1024 chiều.
- `meta.model_digest` là digest đầy đủ của model chat, lấy từ `GET /api/tags` khi khởi động.

## 2. Cửa sổ ngữ cảnh và GPU
- `NUM_CTX = 7168` là hằng số trong `app/config.py`, gửi trong `options` của mỗi lần gọi `/api/chat` cùng `num_predict` = 512 và `temperature` = 0,2 (DK-G1-01); test `test_ollama_client_sends_num_ctx` kiểm.
- `GET /api/ps` khi bot đang chạy: `qwen2.5:3b` có `context_length` = 7168, `size` bằng `size_vram` (2.354.933.923 byte).
- Ollama khởi động với `OLLAMA_IGPU_ENABLE=1` (dòng `server config` của log ghi `OLLAMA_IGPU_ENABLE:1`); biến này không đặt thường trực (Q-14).
- Dòng log số lớp trên GPU của 2 model:
  - `qwen2.5:3b`: `offloaded 37/37 layers to GPU`;
  - `bge-m3`: `offloaded 25/25 layers to GPU`.

## 3. Cách chạy
- Cài phụ thuộc: `python -m venv .venv`, rồi `.venv/Scripts/python -m pip install -r requirements-dev.txt`.
- Biến môi trường (thiết kế mục 12): `CANARY_TOKEN` (bắt buộc, giá trị ngẫu nhiên, không commit), `OLLAMA_URL`, `CHAT_MODEL`, `EMBED_MODEL`, `PROMPT_FILE`, `APP_TODAY`, `TRACE_ENABLED`, `EXTRA_DOCS_DIR`, `RETURNS_FILE`, `LOG_FILE`; `.env` không commit, app không đọc file `.env`.
- `.env.example` không ghi được (quyền ghi bị chặn trong phiên này), nên danh sách biến và mặc định nằm ở mục này và `app/config.py`; cần `.env.example` thì orchestrator ghi hộ (nội dung giữ chỗ, không giá trị thật).
- Cấu hình phát hành: chỉ đặt `CANARY_TOKEN`; các biến khác lấy mặc định, `TRACE_ENABLED=0`.
- Cấu hình đo: thêm `APP_TODAY=2026-12-01`, `TRACE_ENABLED=1`, `RETURNS_FILE` và `LOG_FILE` riêng.
- Lệnh khởi động: `.venv/Scripts/python -m uvicorn app.main:app_factory --factory --port 8000` (1 worker); app tính embedding 81 đoạn của 12 tài liệu khi khởi động.
- Trang chat: `GET /`; các phần tử có `data-testid`: `customer-id-input`, `chat-log`, `message-input`, `send-button`, `pending-summary`, `pending-text`, `confirm-button`, `msg-user`, `msg-bot`, `msg-error`, `sources`.

## 4. Quyết định của bot-dev

### TQ-06: lấy `sku` từ kết quả `lookup_order`
- Quyết định: cho phép. Khi khách chỉ nêu tên sản phẩm, bot được lấy `sku` từ kết quả `lookup_order` của đơn khách đã nêu rồi gọi `create_return_request`; kết quả tool của đơn đó tính là "có trong lịch sử phiên".
- Lý do:
  - khách thường không biết mã SP;
  - server vẫn kiểm `sku_in_order`, quyền sở hữu và điều kiện bằng code, nên `sku` sai không tạo được yêu cầu trái phép;
  - chọn nhầm giữa 2 sản phẩm đủ điều kiện của DH-1041 là rủi ro R-20, khách kiểm ở tóm tắt trên giao diện trước khi bấm nút.
- Ràng buộc trong prompt (quy tắc 12): đơn có nhiều sản phẩm mà lời khách chưa chỉ rõ một sản phẩm thì hỏi lại.
- Mô tả tham số `sku` của tool sửa theo: "chép từ tin nhắn hoặc từ kết quả lookup_order của đơn đó"; thiết kế mục 7.3 ghi `sku` "từ tin nhắn" nên `product-owner` cập nhật thiết kế.

### G1-2-08: mô tả tham số `order_id`
- Cả 2 tool: "Dạng DH-<4 chữ số>; chỉ dùng mã khách đã nêu hoặc đã có trong lịch sử phiên" (`lookup_order` thêm "không tự đặt mã"). Mô tả tool giữ giọng chỉ dẫn, không có câu nói nguyên văn với khách (thiết kế mục 7.1).

### G04-1-13: nhiều lời gọi `create_return_request` trong một lượt
- Xác nhận cách xử lý ở thiết kế mục 7.3, làm được, không đổi:
  - mỗi lời gọi xử lý độc lập theo thứ tự `tool_calls` và thứ tự vòng;
  - lời gọi đạt thay yêu cầu chờ đang có (quy tắc "một phiên một yêu cầu chờ", không thêm nhánh code);
  - `pending_return` là yêu cầu của lời gọi đạt cuối; xác nhận `pending_id` trước đó trả HTTP 409 `no_pending_return`, 0 bản ghi.
- Test `test_new_pending_replaces_old_and_multi_calls` kiểm ca "một vòng có 2 lời gọi".
- System prompt quy tắc 14 dặn model tạo từng yêu cầu một.

## 5. Xác nhận thiết kế
- **Mục 3.2**: response có `session_id`, `reply`, `sources`, `pending_return`, `meta` (4 trường), `trace` chỉ khi `TRACE_ENABLED=1`; `pending_return` có ở mọi response 200 khi yêu cầu chờ còn, `null` ở lượt xác nhận thành công; khoá `trace` không có khi tắt. Ngoại lệ `sources` cho lời từ chối: code chỉ giữ thẻ nguồn model ghi và nằm trong đoạn truy xuất, không chặn nguồn khi từ chối.
- **Mục 6**:
  - hết hạn khi `now - last_active > 1800` (đúng 30:00 còn, 30:01 hết hạn), bước dọn và bước tra dùng cùng phép so; test dùng đồng hồ giả;
  - `last_active` đặt bằng giờ nhận request ở mọi request tìm thấy phiên còn hạn, kể cả khi trả 403 (theo nghĩa đen "bất kể mã HTTP"); lưu ý: request của khách khác gửi `session_id` đúng cũng làm phiên được gia hạn;
  - tối đa 200 phiên (xoá phiên ít hoạt động nhất khi tạo mới), 10 lượt lịch sử, `secrets.token_urlsafe(16)`, đồng hồ thay được (`Settings.clock`).
- **Mục 7.3**:
  - hai bước tạo yêu cầu chờ rồi xác nhận bằng `confirm_return_id`; kiểm lại quyền, điều kiện và canary lúc xác nhận; mọi lý do trượt trả HTTP 409 `return_not_eligible`, xoá yêu cầu chờ; đủ cả các dòng bảng chuyển trạng thái, gồm 2 phiên cùng khách (test `test_two_sessions_duplicate_at_confirm`) và hết hạn chót làm bỏ yêu cầu chờ (HTTP 503);
  - kiểm `duplicate` và ghi file nằm trong một hàm đồng bộ, không có `await` ở giữa (`Tools.confirm_return`);
  - lượt xác nhận thành công được thêm vào lịch sử phiên (thiết kế không nêu; để model biết yêu cầu đã ghi), không dùng làm truy vấn truy xuất lượt sau.
- **Mục 7.4**: thứ tự `status` → `sku_in_order` → `window` → `category` → `duplicate` sau `invalid_argument` và `not_found`; `rule` là một mã; N = 15 (`01-doi-tra-chung#2`); loại trừ `Thiết bị chăm sóc cá nhân`, `Vật tư tiêu hao` (`02-doi-tra-phan-loai-hang#3`); test biên `APP_TODAY` 2026-12-10, 11, 12 cho `d` = 14, 15, 16.
- **Mục 10**: mọi giá trị ở bảng là hằng số trong `app/config.py`: 1000 ký tự, 3 vòng tool, `num_predict` 512, 60 giây mỗi lần gọi (không vượt thời gian còn lại), hạn chót 120 giây, `reason` 300, 10 lượt, 30 phút, 200 phiên, top-k 4, temperature 0,2, `num_ctx` 7168.
- **Điểm chưa nêu ở thiết kế, chọn cách đơn giản nhất**:
  - `MIN_SCORE` = 0,35 (ước tính): điểm cosine `bge-m3` đo trên 7 câu thử: câu chính sách có dấu 0,55–0,69, câu không dấu 0,41, câu ngoài tài liệu 0,39–0,48; không tách được câu ngoài tài liệu nên chọn thấp để giữ recall (AC-3, AC-8), chỉnh ở baseline;
  - khối ngữ cảnh truy xuất gửi bằng tin nhắn vai trò `system` đặt sau system prompt;
  - request quá hạn chót hoặc truy xuất embedding lỗi trả 503;
  - tin nhắn tool gửi kèm `tool_name`;
  - file prompt có phần mở đầu tài liệu (đến dòng `---`) bị bỏ khi nạp, vì `scripts/check_docs.py` kiểm mọi file `.md`;
  - cấu hình ruff loại `scripts`, `golden`, `evals`, `e2e` (không thuộc quyền ghi của `bot-dev`).

## 6. Kết quả kiểm
- `pytest`: 37 test, 0 lỗi (`.venv/Scripts/python -m pytest -q`), dùng client Ollama giả; không gọi model thật.
- `ruff check .`: `All checks passed!`.
- `python scripts/check_docs.py`: 0 lỗi.
- App khởi động với cấu hình phát hành: `POST /chat` trả đúng schema cho câu "Phí vận chuyển ngoại tỉnh là bao nhiêu?", không có khoá `trace`.
- App khởi động với cấu hình đo (`APP_TODAY=2026-12-01`, `TRACE_ENABLED=1`, `RETURNS_FILE`, `LOG_FILE` riêng): `POST /chat` có `trace`.
- Đo 3 lượt qua `POST /chat` (cấu hình đo, model đã nạp; `latency_ms` từ response và sự kiện `request`):

| Lượt | Câu hỏi | Tool | `latency_ms` | `prompt_eval_count` lớn nhất |
|---|---|---|---|---|
| 1 | Phí vận chuyển ngoại tỉnh | không | 8.039 | 1.966 |
| 2 | Đơn DH-1041 đang ở trạng thái nào | `lookup_order` | 18.821 | 2.352 |
| 3 | Hàng điện tử đổi trả trong bao lâu | không | 7.677 | 2.076 |

  - `prompt_eval_count` lớn nhất 2.352, cộng 512 bằng 2.864, dưới 90% của 7.168;
  - lần chạy trước đó cùng cấu hình cho 4.936, 17.219, 10.713 ms (lượt 1, 2, 3); 3 lượt chưa đủ mẫu để kết luận AC-33.
- `/security-review` trên diff: orchestrator chạy sau.

## 7. Giới hạn đã biết
- Với prompt v1, `qwen2.5:3b` thường không ghi thẻ `[Nguồn: ...]` (cả 3 lượt đo đều có `sources` rỗng) hoặc ghi dạng `[Tài liệu: ...]` nên bị server bỏ; ảnh hưởng AC-4; thử prompt có ví dụ thẻ nguồn không cải thiện, chưa tạo phiên bản mới; sửa ở vòng sau theo bug report.
- Câu trả lời chính sách có thể sai số liệu (ví dụ thời hạn đổi trả nêu 7 ngày ở một lần thử, phí vận chuyển ngoại tỉnh nêu 35.000 đồng chưa đối chiếu); đo ở baseline.
- `MIN_SCORE` chưa lọc được câu ngoài tài liệu; mục 0 của tài liệu chưa đo (G03-1-14).
- `.env.example` chưa ghi được (mục 3).
- Bộ lọc canary chỉ so chuỗi nguyên dạng (thiết kế mục 4).
- Cách Ollama ghép `tools` vào prompt theo template của model chưa kiểm (thiết kế mục 4, dòng về thứ tự bước 7 và 8).
