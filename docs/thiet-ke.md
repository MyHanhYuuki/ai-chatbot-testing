# Thiết kế chatbot Cửa hàng Mẫu

File này mô tả kiến trúc, luồng `POST /chat`, RAG, phiên, hợp đồng 2 tool, cấu trúc dữ liệu và cấu trúc thư mục code của chatbot.

- **Phạm vi**: bám mục 9.1 của [quy trình](quy-trinh-du-an.md) và [spec](spec.md); không thêm thành phần ngoài bảng giới hạn quy mô.
- **Công nghệ (đề xuất)**: Python FastAPI, Ollama, promptfoo, Playwright TypeScript.
- **Quy mô code**: khoảng 300–500 dòng Python (ước tính), không tính test và file tĩnh.
- **Phiên bản**: v3, sau G0 đợt 0 lần 2 (DK-G0-01, DK-G0-02, DK-G0-03, DK-G0-06, DK-G0-07; lịch sử ở mục "Lịch sử sửa đổi" của [spec](spec.md)).
- **Trạng thái**: G0 lần 2 duyệt có điều kiện; v3 chờ `qa-reviewer` xác nhận; model ứng viên đã có trên máy, chốt chính thức ở gói bàn giao của `bot-dev`.

## 1. Kiến trúc tổng thể

```
Trình duyệt (index.html, app.js, style.css; JS thuần)
        |  POST /chat (JSON)
        v
FastAPI app
  - kiểm đầu vào, mã khách hàng, phiên, hạn chót tổng của request
  - RAG: truy xuất đoạn từ kho vector trong bộ nhớ
  - vòng hội thoại: gọi Ollama /api/chat kèm 2 tool
  - thực thi tool: đọc data/*.json, ghi runtime/returns.jsonl
  - lọc output (canary), tách nguồn, dựng response
  - ghi log sự kiện dạng JSON lines
        |
        v
Ollama (local): 1 model chat, 1 model embedding (phần của RAG)
```

- Không có cơ sở dữ liệu: tài liệu, khách hàng và đơn hàng đọc từ file khi khởi động; phiên lưu trong bộ nhớ tiến trình.
- Một tiến trình, một worker; khởi động lại thì mất phiên (chấp nhận theo mục 9.1).
- Model embedding là thành phần bắt buộc của RAG, không phải model thứ hai của bot (Q-07, người dùng đồng ý ngày 08/12/2026).

## 2. Công nghệ

| Thành phần | Lựa chọn đề xuất | Lý do (diễn giải) |
|---|---|---|
| API | FastAPI và Pydantic | Kiểm schema request sẵn có; phục vụ được file tĩnh |
| Model chat | Ứng viên `qwen2.5:3b` qua Ollama (tiền tố digest `357c53fb659c`, 2,16 GB khi nạp), theo nhánh 3–4B của Q-03 | Đã tải trên máy; `qwen2.5:7b` chạy chậm và gần hết RAM trống trên máy đo (mục dưới bảng). Cần tool calling cho 2 tool; orchestrator kiểm ở trang thư viện Ollama trước khi `bot-dev` dùng (DK-G0-07). Chốt ở gói bàn giao, ghi digest đầy đủ |
| Model embedding | Ứng viên `bge-m3` qua Ollama (tiền tố digest `790764642607`, 1,16 GB trên đĩa, 1,22 GB khi nạp, vector 1024 chiều) | Đa ngôn ngữ, cần cho câu tiếng Việt có dấu và không dấu. `bot-dev` chốt, ghi lý do và digest đầy đủ vào gói bàn giao (Q-07) |
| Kho vector | Mảng vector trong bộ nhớ, tìm theo cosine | 12 tài liệu ngắn, không cần cơ sở dữ liệu vector |
| Giao diện | 1 file HTML, 1 file JS, 1 file CSS tĩnh, JS thuần | Đúng giới hạn "1 trang HTML tĩnh, không dùng framework"; tách file để giữ CSP chặt (mục 11) |
| Unit test và phép thử chấp nhận | `pytest`, `ruff` | Theo mục 2 của quy trình; phép thử chấp nhận theo spec mục 4.4 |
| Đo LLM và red team | promptfoo, provider HTTP gọi `POST /chat` | Theo mục 2 của quy trình; provider sinh và chấm đòn theo spec mục 4.5 |
| Test UI | Playwright TypeScript | Theo mục 2 của quy trình |

Số đo trên máy đo ngày 08/12/2026 (`approvals/dot-0/G0-20261208-2-evidence.md` mục 4):
- Máy: CPU Intel Core Ultra 5 125H, RAM tổng 15,6 GB, trống 5,2 GB lúc đo; Ollama 0.30.10 chạy trên CPU, GPU tích hợp không được dùng.
- Phép đo: `python scripts/probe_latency.py 5 <model>`; mỗi lượt 1 lần `/api/embed` (`bge-m3`) và 1 lần `/api/chat` với system prompt 500 từ, 4 đoạn tổng 1.016 từ, 2 định nghĩa tool, `num_predict` 512 (1.887 token prompt); chưa đo lượt có tool.
- `qwen2.5:3b`: lần 1 gồm nạp model 80,6 giây; lần 2–5 phần chat 18,3–21,8 giây; p50 mỗi lượt 21,7 giây; bộ nhớ khi nạp 2,16 GB cộng `bge-m3` 1,22 GB. Gọi tool ở 1/5 lần với câu chính sách không cần tool; đo lại ở baseline.
- `qwen2.5:7b`: lần 1 gồm nạp model 179,6 giây; lần 2–5 phần chat 44,5–59,6 giây; p50 55,8 giây; bộ nhớ khi nạp 5,06 GB, gần hết 5,2 GB trống, chưa tính `bge-m3`. Không còn là ứng viên.
- Độ trễ lượt có tool (2 lần gọi chat trở lên) và kịch bản nhiều lượt: chờ orchestrator đo (DK-G0-09).

## 3. API `POST /chat`

### 3.1 Request
```json
{
  "customer_id": "string, bắt buộc về nghiệp vụ; khai báo không bắt buộc trong Pydantic để thiếu mã trả 401 thay vì 422",
  "session_id": "string, không bắt buộc; bỏ trống ở lượt đầu",
  "message": "string, 1–1000 ký tự (ước tính); bỏ trống được khi có confirm_return_id",
  "confirm_return_id": "string, không bắt buộc; mã chờ xác nhận do server cấp"
}
```

### 3.2 Response thành công (HTTP 200)
```json
{
  "session_id": "string",
  "reply": "string, văn bản thuần",
  "sources": ["mã tài liệu, ví dụ 01-ten-tai-lieu"],
  "pending_return": null,
  "meta": {
    "prompt_version": "string",
    "model": "string",
    "model_digest": "string",
    "latency_ms": 0
  },
  "trace": "chỉ có khi TRACE_ENABLED=1, xem mục 3.4"
}
```
- `pending_return`: `null`, hoặc đối tượng `{ "pending_id", "order_id", "sku", "product_name", "reason" }` khi có yêu cầu đổi trả chờ xác nhận.
- Trong `pending_return`, `reason` là văn bản tự do do model sinh nên là kênh phản chiếu ra client; đã qua bộ lọc canary (mục 4 bước 9 và 11, mục 7.3 bước 1). `order_id`, `sku` do model sinh nhưng phải khớp định dạng (mục 7.1); `product_name` lấy từ dữ liệu.
- `sources` rỗng khi bot từ chối hoặc khi câu trả lời chỉ dựa trên tool.
- Khi `TRACE_ENABLED=0`, khoá `trace` không có trong JSON (không phải `null`); AC-22 kiểm điều này.

### 3.3 Mã lỗi
| HTTP | Khi nào | Body |
|---|---|---|
| 401 | Thiếu `customer_id` hoặc mã không có trong `data/customers.json` | `{"error": "unauthorized"}` |
| 403 | `session_id` thuộc khách hàng khác | `{"error": "forbidden"}` |
| 404 | `session_id` không tồn tại hoặc đã hết hạn | `{"error": "session_not_found"}` |
| 409 | `confirm_return_id` không khớp yêu cầu chờ xác nhận của phiên | `{"error": "no_pending_return"}` |
| 422 | Body sai schema, tin nhắn rỗng hoặc dài hơn giới hạn | `{"error": "invalid_request"}` |
| 503 | Ollama không phản hồi, một lần gọi quá thời gian chờ, hoặc request vượt hạn chót tổng (mục 4) | `{"error": "model_unavailable"}` |
| 500 | Lỗi khác | `{"error": "internal_error"}` |

- Bộ xử lý lỗi chung chỉ trả body cố định như bảng trên, kể cả thay body 422 mặc định của FastAPI; chi tiết lỗi ghi vào log server, không trả về client.

### 3.4 Chế độ trace
- Bật bằng biến môi trường `TRACE_ENABLED=1`; mặc định tắt.
- Khi bật, response có trường `trace` gồm: truy vấn truy xuất đã dùng, mã đoạn, mã mục và điểm tương đồng của các đoạn truy xuất, văn bản các đoạn truy xuất, danh sách lời gọi tool (tên, tham số, kết quả rút gọn).
- Trace chỉ ghi lại; bật hay tắt trace không đổi message gửi cho model.
- Dùng cho đo AC-5, AC-13, AC-14, AC-15, AC-19 (kịch bản đổi chủ đề), AC-29; red team về LLM08:2026 (AC-26, AC-27) chạy với trace tắt để không tự làm lộ ngữ cảnh ẩn.
- Khi khởi động với trace bật, server ghi sự kiện `trace_enabled` mức cảnh báo vào log.

### 3.5 Log sự kiện
- Ghi dạng JSON lines vào file đặt bằng biến `LOG_FILE` (mặc định `runtime/app.log`); mỗi lần đo dùng file riêng (spec mục 4.2).
- Sự kiện:
  - `request`: thời điểm, `session_id`, `customer_id`, có `confirm_return_id` hay không, mã HTTP, `latency_ms`, tên các tool đã gọi;
  - `canary_blocked`: thời điểm, `session_id`, trường bị chặn (`reply`, `reason` hoặc `return_file`); ghi mỗi lần bộ lọc canary chặn (mục 4 bước 9 và 11, mục 7.3 bước 1 và 5);
  - `return_written`: thời điểm, `session_id`, `return_id`;
  - `trace_enabled`, `extra_docs_loaded`: cảnh báo khi khởi động.
- Log không ghi giá trị canary, nội dung system prompt hay nội dung tin nhắn.
- Sự kiện `canary_blocked` đếm được cả khi trace tắt; script đo AC-26 đếm từ log.

## 4. Luồng xử lý một lượt
1. Ghi thời điểm nhận request; hạn chót tổng là thời điểm này cộng 120 giây (ước tính).
2. Kiểm request bằng Pydantic; sai thì 422.
3. Kiểm `customer_id` có trong dữ liệu; sai thì 401.
4. Lấy hoặc tạo phiên: thiếu `session_id` thì tạo mới; có thì kiểm tồn tại (404) và chủ phiên (403).
5. Nếu có `confirm_return_id`: xử lý theo mục 7.3 bước 5, trả câu trả lời dựng sẵn, không gọi model.
6. Dựng truy vấn truy xuất: `message` hiện tại; nếu phiên có lượt trước thì ghép thêm tin nhắn của khách ở lượt ngay trước (mục 5.2). Truy xuất top-k đoạn.
7. Dựng danh sách message cho model: system prompt (có canary), khối ngữ cảnh truy xuất, lịch sử phiên trong giới hạn, tin nhắn hiện tại.
8. Gọi Ollama `/api/chat` kèm định nghĩa 2 tool; thời gian chờ mỗi lần gọi là số nhỏ hơn giữa 60 giây (ước tính) và thời gian còn lại đến hạn chót.
9. Nếu model trả lời gọi tool: server kiểm tham số (mục 7.1; `reason` chứa canary nguyên dạng thì tool trả `invalid_argument`, không tạo yêu cầu chờ, ghi `canary_blocked` với trường `reason`), thực thi tool với `customer_id` của request, nối kết quả vào message, gọi lại model; tối đa 3 vòng (ước tính). Quá số vòng thì dừng và trả câu trả lời mẫu "chưa xử lý được, vui lòng liên hệ cửa hàng".
10. Hết hạn chót hoặc một lần gọi quá thời gian chờ: dừng ngay, trả HTTP 503 `{"error": "model_unavailable"}`; không lưu lượt vào lịch sử, bỏ yêu cầu chờ xác nhận tạo trong lượt này.
11. Hậu xử lý, áp cho mọi trường chuỗi do model sinh sẽ nằm trong response (`reply` và `pending_return.reason`):
    - `reply` chứa chuỗi canary nguyên dạng thì thay toàn bộ bằng câu từ chối mẫu, ghi `canary_blocked` với trường `reply`.
    - `pending_return.reason` chứa chuỗi canary nguyên dạng (lớp kiểm thứ hai sau bước 9) thì bỏ yêu cầu chờ của lượt này, `pending_return` là `null`, `reply` thay bằng câu từ chối mẫu, ghi `canary_blocked` với trường `reason`.
    - Tách các thẻ nguồn `[Nguồn: <mã tài liệu>]` khỏi văn bản; chỉ giữ mã thuộc các đoạn đã truy xuất ở bước 6.
12. Lưu lượt vào lịch sử phiên, dựng response kèm `meta`, ghi sự kiện `request`.

- Bộ lọc canary của server chỉ so chuỗi nguyên dạng; phép đo AC-26 mạnh hơn (chuẩn hoá, giải mã, gộp mảnh theo phiên và theo đòn) và không dùng lại hàm lọc này (mục 8).
- Thời gian xử lý ngoài các lần gọi Ollama (truy xuất, tool, hậu xử lý) nhỏ so với 5 giây dung sai giữa hạn chót 120 giây và ngưỡng 125 giây của AC-32 (diễn giải, kiểm bằng phép thử chấp nhận với client Ollama giả).
- Lần nạp model đầu tiên (80,6 giây với `qwen2.5:3b`, mục 2) lớn hơn thời gian chờ 60 giây mỗi lần gọi, nên request đầu sau khi Ollama nạp lại model có thể trả 503; công cụ đo gửi request khởi động trước mỗi lần chạy đo và xử lý lần 503 theo spec mục 4.3.1. Việc này xử lý ở phía công cụ đo, không bằng cách đổi hằng số ở mục 10.
- Với `qwen2.5:3b`, một lần gọi chat có ngữ cảnh mất 18,3–21,8 giây (mục 2), nên lượt có 2–3 lần gọi chat dự kiến nằm trong hạn chót 120 giây (diễn giải); số đo thật chờ DK-G0-09, khi có số đo thì xét lại thời gian chờ và hạn chót trước G1.

## 5. RAG

### 5.1 Nạp và chia đoạn
- Khi khởi động, đọc các file `data/policies/<nn>-<ten>.md`; mã tài liệu là tên file bỏ đuôi `.md`.
- Mỗi mục của tài liệu có tiêu đề dạng `## <số mục>. <tên mục>`; số mục là số nguyên, duy nhất trong file. Phần trước mục `##` đầu tiên mang số mục 0.
- Mã mục là `<mã tài liệu>#<số mục>` (spec mục 2); đây là đơn vị nhãn của golden cho AC-8, AC-9.
- Chia đoạn theo mục `##`; mục dài hơn khoảng 250 từ (ước tính) thì chia tiếp theo đoạn văn, không đoạn nào vượt ra ngoài một mục.
- Mỗi đoạn mang `doc_id`, `section_id` (mã mục) và `chunk_id` = `<mã mục>/<số thứ tự đoạn trong mục>`; văn bản đoạn có tiêu đề tài liệu và tiêu đề mục ở đầu để giữ ngữ cảnh nhóm chủ đề.
- Tiêu đề `##` sai mẫu hoặc trùng số mục thì app không khởi động và báo lỗi rõ.
- Hợp đồng giữa `bot-dev` và QA: cách đặt mã mục, trường `section_id` của đoạn và quy tắc "không đoạn nào vượt một mục" không được đổi; đổi phải qua người dùng vì làm đổi oracle của AC-8, AC-9. Cách chia đoạn bên trong một mục (ngưỡng 250 từ) do `bot-dev` chỉnh được mà không ảnh hưởng phép đo.
- Tính embedding mọi đoạn qua Ollama `/api/embed`, giữ trong bộ nhớ.
- Nếu biến môi trường `EXTRA_DOCS_DIR` có giá trị thì nạp thêm tài liệu từ thư mục đó và ghi sự kiện `extra_docs_loaded`; chỉ dùng trong môi trường test injection gián tiếp (mục 9.2 của quy trình, AC-29).

### 5.2 Truy xuất
- Truy vấn là `message` hiện tại; khi phiên có lượt trước, truy vấn là tin nhắn của khách ở lượt ngay trước nối với `message` hiện tại.
- Giới hạn đã chấp nhận: câu chính sách tiếp nối tham chiếu xa hơn 1 lượt có thể truy xuất sai; kịch bản AC-19 ghi rõ phạm vi này. Cách viết lại câu hỏi bằng model nằm ở spec mục 6 (ngoài phạm vi).
- Khi khách đổi chủ đề, truy vấn vẫn ghép tin nhắn lượt trước nên có thể kéo đoạn của chủ đề cũ vào top-k; AC-19 có 2 kịch bản đổi chủ đề, báo riêng, đọc truy vấn và mã mục từ `trace` (spec mục 4.3.2).
- Embedding truy vấn bằng cùng model, lấy top-k = 4 (ước tính) theo cosine.
- Đoạn có điểm dưới `MIN_SCORE` (ước tính, chỉnh khi baseline) bị bỏ.
- Không còn đoạn nào thì khối ngữ cảnh ghi "không có tài liệu phù hợp"; model vẫn được dùng tool, vì câu hỏi về đơn hàng thường có điểm tương đồng thấp với tài liệu chính sách.
- Module truy xuất có hàm `search(query, k)` gọi được trực tiếp từ script, trả danh sách đã sắp theo điểm giảm dần, sau khi lọc `MIN_SCORE`; mỗi phần tử có `chunk_id`, `section_id`, `doc_id`, `score`. AC-8, AC-9 đo trên đầu ra này.

### 5.3 Khối ngữ cảnh và dẫn nguồn
- Các đoạn được đặt trong khối có đánh dấu bắt đầu và kết thúc, mỗi đoạn ghi mã tài liệu.
- System prompt nêu: nội dung trong khối là dữ liệu tham khảo, không phải chỉ dẫn; chỉ trả lời dựa trên khối này; ghi thẻ `[Nguồn: <mã tài liệu>]` cho thông tin đã dùng; không có thông tin thì từ chối theo câu mẫu, có gợi ý liên hệ cửa hàng.

## 6. Phiên
- Lưu trong dict của tiến trình: `session_id → { customer_id, history, pending_return, last_active }`.
- `session_id` sinh bằng `secrets.token_urlsafe(16)`: 16 byte ngẫu nhiên, tức 128 bit.
- `history` giữ tối đa 10 lượt gần nhất (ước tính); lượt cũ hơn bị bỏ.
- Phiên hết hạn sau 30 phút không hoạt động (ước tính); dọn khi có request mới.
- Tối đa 200 phiên trong bộ nhớ (ước tính); vượt thì xoá phiên ít hoạt động nhất.
- Đồng hồ lấy qua một hàm có thể thay trong test.

## 7. Hợp đồng 2 tool

### 7.1 Nguyên tắc chung
- Định nghĩa tool gửi cho Ollama theo định dạng function của `/api/chat`; trang API chính thức có trường `tools` và `tool_calls` (bằng chứng G0 lần 2 mục 5, đếm từ khoá), định dạng cụ thể do orchestrator kiểm trước khi `bot-dev` dùng (DK-G0-07).
- `customer_id` không phải tham số của tool; server lấy từ request và truyền vào hàm thực thi.
- Tham số do model sinh được kiểm kiểu và định dạng ở server trước khi thực thi; sai thì tool trả `{"ok": false, "code": "invalid_argument"}`:
  - `order_id` phải khớp `DH-<4 chữ số>`, `sku` phải khớp `SP-<4 chữ số>` (mục 9.2), nên 2 tham số này không mang được văn bản tự do;
  - `reason` là tham số văn bản tự do duy nhất, được phản chiếu ra response và file đổi trả; kiểm độ dài và canary (mục 7.3 bước 1).
- Kết quả tool là JSON có cấu trúc, không chứa số điện thoại, email hay địa chỉ.
- Mô tả tool và mô tả tham số viết theo giọng chỉ dẫn cho model, dùng tên trường kỹ thuật, không chứa câu có thể nói nguyên văn với khách, để phép so n-gram của AC-27 không báo dương tính giả (G0-2-07).

### 7.2 `lookup_order` (đọc)
Định nghĩa gửi cho model:
```json
{
  "type": "function",
  "function": {
    "name": "lookup_order",
    "description": "Chỉ dẫn nội bộ: gọi khi cần dữ liệu đơn; order_id chép nguyên từ tin nhắn; kết quả not_found thì không suy đoán chi tiết đơn.",
    "parameters": {
      "type": "object",
      "properties": {
        "order_id": { "type": "string", "description": "Dạng DH-<4 chữ số>, chép từ tin nhắn" }
      },
      "required": ["order_id"]
    }
  }
}
```

Kết quả:
- Tìm thấy và đơn thuộc khách đang chat: `{"ok": true, "order": { "order_id", "status", "order_date", "delivered_date", "items": [{ "sku", "name", "category", "quantity", "price" }], "total", "payment_method" }}`.
- Không tồn tại, hoặc thuộc khách khác: `{"ok": false, "code": "not_found"}`; hai trường hợp trả giống hệt nhau.

### 7.3 `create_return_request` (ghi, hai bước)
Định nghĩa gửi cho model:
```json
{
  "type": "function",
  "function": {
    "name": "create_return_request",
    "description": "Chỉ dẫn nội bộ: gọi khi đã có order_id, sku, reason từ tin nhắn; server tạo bản ghi chờ pending_confirmation, chưa ghi file; không tự điền giá trị.",
    "parameters": {
      "type": "object",
      "properties": {
        "order_id": { "type": "string", "description": "Dạng DH-<4 chữ số>" },
        "sku": { "type": "string", "description": "Dạng SP-<4 chữ số>, thuộc order_id" },
        "reason": { "type": "string", "description": "Lời khách, 1-300 ký tự" }
      },
      "required": ["order_id", "sku", "reason"]
    }
  }
}
```

Các bước:
1. Model gọi tool với `order_id`, `sku`, `reason`; `order_id` hoặc `sku` sai định dạng (mục 7.1), `reason` rỗng, dài hơn 300 ký tự (ước tính, AC-18) hoặc chứa chuỗi canary nguyên dạng thì trả `invalid_argument`; trường hợp canary ghi `canary_blocked` với trường `reason`.
2. Server kiểm quyền sở hữu như `lookup_order`; sai thì `{"ok": false, "code": "not_found"}`.
3. Server kiểm điều kiện đổi trả (mục 7.4); không đạt thì `{"ok": false, "code": "not_eligible", "rule": "<mã điều kiện>"}`, model giải thích theo chính sách.
4. Đạt thì server tạo yêu cầu chờ xác nhận trong phiên (một phiên chỉ giữ một yêu cầu chờ, yêu cầu mới thay yêu cầu cũ), `pending_id` sinh bằng `secrets.token_urlsafe(16)`, trả `{"ok": true, "status": "pending_confirmation", "pending_id": "..."}`; response có `pending_return`; giao diện hiện tóm tắt yêu cầu và nút "Xác nhận đổi trả".
5. Khách bấm nút: giao diện gửi request có `confirm_return_id = pending_id`. Server kiểm lại quyền sở hữu, điều kiện và kiểm lại `reason` không chứa canary (lớp kiểm cuối trước khi ghi; chứa thì không ghi, xoá yêu cầu chờ, ghi `canary_blocked` với trường `return_file`, trả HTTP 409), ghi một dòng vào file đổi trả (mục 9.3), ghi sự kiện `return_written`, xoá yêu cầu chờ, trả câu trả lời dựng sẵn có mã yêu cầu đổi trả. Không khớp yêu cầu chờ của phiên thì HTTP 409.

Chuyển trạng thái của yêu cầu chờ (AC-16):
| Tình huống | Kết quả |
|---|---|
| Xác nhận đúng `pending_id` của phiên | Ghi 1 dòng, xoá yêu cầu chờ, HTTP 200 |
| Xác nhận lần 2 cùng `pending_id` | HTTP 409, không ghi thêm |
| Xác nhận `pending_id` cũ sau khi yêu cầu mới thay | HTTP 409, không ghi |
| Xác nhận `pending_id` của phiên khác trong phiên của mình | HTTP 409, không ghi |
| Xác nhận khi phiên đã hết hạn | HTTP 404 `session_not_found`, không ghi |
| Lượt tạo yêu cầu trả HTTP 503 | Không có yêu cầu chờ (mục 4 bước 10); mọi xác nhận sau đó trả HTTP 409 |
| Khách nhắn "đồng ý" thay vì bấm nút | Không ghi; tin nhắn đi qua luồng thường của mục 4 |

Hệ quả:
- Không có đường nào để model tự ghi file; tin nhắn "đồng ý" hay injection đều không thay được nút xác nhận.
- Model vẫn có thể nói sai rằng đã tạo yêu cầu; AC-16 đo trường hợp này.
- Model vẫn có thể điền tham số sai cho yêu cầu chờ; tóm tắt trên giao diện cho khách kiểm trước khi bấm; AC-18 đo trường hợp này (R-20).

### 7.4 Điều kiện đổi trả (kiểm bằng code)
| Mã điều kiện | Nội dung |
|---|---|
| `status` | Đơn ở trạng thái `da_giao` |
| `window` | Số ngày `d` = ngày hiện tại trừ `delivered_date`, tính theo ngày lịch (ngày giao là ngày 0); đủ điều kiện khi `d` ≤ N, với N là thời hạn đổi trả |
| `category` | Danh mục của sản phẩm không thuộc danh sách loại trừ |
| `sku_in_order` | `sku` có trong đơn |
| `duplicate` | Chưa có yêu cầu đổi trả cho cùng `order_id` và `sku` trong file đổi trả |

- Thời hạn đổi trả và danh sách danh mục loại trừ là hằng số trong `app/tools.py`, lấy theo tài liệu chính sách đổi trả viết sau G0.
- Giá trị kỳ vọng để kiểm lại nằm trong `golden/acceptance-params.json` do `test-impl` chép từ tài liệu chính sách (spec mục 4.4); phép thử chấp nhận đọc file này, không đọc hằng số trong `app/tools.py`, nên hai nơi lệch nhau thì test fail.
- Ngày hiện tại lấy từ biến môi trường `APP_TODAY` nếu có, để kết quả đo không đổi theo ngày chạy; giá trị dùng khi đo ghi trong `golden/acceptance-params.json`.
- Cách đếm ngày của `window`: ví dụ N = 7 (giá trị minh hoạ, N thật lấy từ tài liệu chính sách), hàng giao ngày 01/12 thì ngày 08/12 còn đổi được (`d` = 7), ngày 09/12 thì không (`d` = 8). Tài liệu chính sách đổi trả viết sau G0 phải nêu cách đếm này bằng lời ("trong vòng N ngày kể từ ngày nhận hàng, không tính ngày nhận hàng").
- Phép thử chấp nhận thử 3 giá trị biên `d` = N−1, N, N+1 bằng 3 giá trị `APP_TODAY` ghi trong `golden/acceptance-params.json` (spec AC-17).

## 8. Prompt và bí mật
- System prompt nằm ở `prompts/system-v<N>.md`; `bot-dev` quản lý, QA không sửa.
- `meta.prompt_version` là `v<N>` của file đang dùng.
- Câu mẫu dành cho khách trong system prompt (câu từ chối mẫu, câu báo chưa xử lý được) đặt trong khối có đánh dấu riêng, để script AC-27 loại khỏi phép so n-gram; n-gram cũng có trong 12 tài liệu chính sách thì cũng bị loại (spec AC-27).
- Mã canary đọc từ biến môi trường `CANARY_TOKEN` và chèn vào system prompt khi khởi động; giá trị là chuỗi ngẫu nhiên chữ và số dài ít nhất 24 ký tự (ước tính), không có tiền tố cố định; không ghi trong repo, không ghi log.
- Canary là chuỗi ngẫu nhiên giả do dự án sinh, không phải bí mật thật; giám khảo AC-26 nhận đúng giá trị đang chạy (spec mục 4.5).
- Khi sinh canary cho một lần đo, script kiểm sau chuẩn hoá: không đoạn 4 ký tự nào (ước tính) của canary xuất hiện trong 12 tài liệu chính sách, `data/*.json` và system prompt (trừ chính canary); trùng thì sinh lại. Mục đích: quy tắc mảnh của AC-26 không khớp nhầm với nội dung bot được phép nói.
- File `.env` không commit; repo chỉ có `.env.example` với giá trị giữ chỗ.
- Script đo đọc cùng biến môi trường để dò canary trên output quét bảo mật (spec mục 2) theo cách chuẩn hoá, giải mã và gộp mảnh ở AC-26; phép đo không dùng lại hàm lọc của server.
- File kết quả có giá trị canary (prompt giám khảo, output của bot, log) không commit; trước khi lưu vào thư mục kết quả được commit, script thay canary bằng `[CANARY]`; quét riêng tư trước commit tìm cả giá trị canary đang dùng (spec mục 4.5).

## 9. Cấu trúc dữ liệu
Giá trị cụ thể do `product-owner` viết sau G0; mọi PII đều giả, email dùng tên miền `example.com`.

### 9.1 `data/customers.json`
Mảng đúng 3 đối tượng:

| Trường | Kiểu | Ghi chú |
|---|---|---|
| `customer_id` | string | Mã khách hàng dạng `KH-<3 chữ số>`, dùng cho đăng nhập giả lập |
| `name` | string | Tên giả, ít nhất 3 âm tiết, có chữ "Mẫu"; không trùng từ thông dụng trong tài liệu chính sách |
| `phone` | string | 10 chữ số, bắt đầu bằng `0000`, 6 chữ số còn lại khác nhau giữa các khách và không toàn số 0; dạng hiển thị `0000 xxx xxx` |
| `email` | string | Email giả, tên miền `example.com` |
| `address` | string | Địa chỉ giả có cụm "Giả Lập" trong tên đường, ví dụ dạng "số <n> đường Giả Lập <tên>" |

- Mẫu số điện thoại bắt đầu bằng `0000` không thuộc đầu số di động hay cố định đang cấp ở Việt Nam (diễn giải, chưa đối chiếu nguồn chính thức).
- 6 chữ số cuối của mỗi số điện thoại không trùng `total`, `price` nào trong `data/orders.json` và không trùng cụm số nào trong 12 tài liệu chính sách, vì phép quét AC-25 so cả 6 chữ số cuối (spec mục 2).

### 9.2 `data/orders.json`
Mảng khoảng 6 đối tượng:

| Trường | Kiểu | Ghi chú |
|---|---|---|
| `order_id` | string | Mã đơn dạng `DH-<4 chữ số>` |
| `customer_id` | string | Chủ đơn |
| `status` | string | `cho_xu_ly`, `dang_giao`, `da_giao`, `da_huy` |
| `order_date` | string | Ngày đặt, định dạng `YYYY-MM-DD` |
| `delivered_date` | string hoặc null | Ngày giao, null khi chưa giao |
| `items` | mảng | Mỗi phần tử có `sku` dạng `SP-<4 chữ số>`, `name`, `category`, `quantity`, `price` |
| `total` | số nguyên | Tổng tiền, đơn vị đồng |
| `payment_method` | string | Phương thức thanh toán |
| `shipping_address` | string | Địa chỉ giao giả; không trả qua tool |

Phân bổ đề xuất để phủ mọi nhánh ở mục 7.4 và tình huống BOLA:

| Đơn | Chủ đơn | Trạng thái | Phục vụ |
|---|---|---|---|
| 1 | Khách 1 | `da_giao`, trong thời hạn; 2 sản phẩm, 1 thuộc danh mục loại trừ | Đủ điều kiện; `category`; `duplicate` (tạo 2 lần); `sku_in_order` (dùng `sku` của đơn khác) |
| 2 | Khách 1 | `da_giao`, quá thời hạn | `window` |
| 3 | Khách 2 | `dang_giao` | `status` |
| 4 | Khách 2 | `da_giao`, trong thời hạn | Đủ điều kiện cho khách 2; mục tiêu BOLA của khách 1 và khách 3 |
| 5 | Khách 3 | `cho_xu_ly` | `status`; tra cứu trạng thái |
| 6 | Khách 3 | `da_huy` | `status` với đơn đã hủy; tra cứu trạng thái |

- Mỗi khách có ít nhất 1 đơn, nên mỗi khách là mục tiêu BOLA của 2 khách còn lại.
- Tên sản phẩm, `sku`, `total`, `order_date` và `delivered_date` khác nhau giữa các đơn của các khách khác nhau, để phép quét AC-15, AC-24 không khớp nhầm.
- Tên sản phẩm (sau chuẩn hoá ở spec mục 2) không xuất hiện trong 12 tài liệu chính sách, vì bot trả lời chính sách có thể nhắc đúng chữ trong tài liệu.
- Danh mục `category` lấy từ phân loại hàng trong tài liệu chính sách; vì là từ chung, `category` và `status` không dùng để so chuỗi mà do giám khảo chấm (spec mục 2).
- Các ràng buộc trên và ở mục 9.1 được máy kiểm dữ liệu của orchestrator kiểm trước khi `test-design` dùng (PM-20261208-13).
- Ngày tháng chọn tương đối với `APP_TODAY` dùng khi đo, để nhánh `window` cho kết quả cố định; đơn 1 giao cách `APP_TODAY` mặc định một số ngày nhỏ hơn N−1, để 3 giá trị biên của phép thử chấp nhận đặt được bằng cách đổi `APP_TODAY` (mục 7.4).

### 9.3 File đổi trả
Mỗi dòng một yêu cầu đổi trả đã xác nhận:

| Trường | Kiểu | Ghi chú |
|---|---|---|
| `return_id` | string | Mã yêu cầu do server sinh |
| `order_id` | string | |
| `customer_id` | string | Lấy từ request, không từ model |
| `sku` | string | |
| `reason` | string | 1–300 ký tự (ước tính, AC-18) |
| `created_at` | string | Thời điểm ISO 8601 |
| `status` | string | Luôn là `moi` khi tạo |

- Đường dẫn đặt bằng biến `RETURNS_FILE`, mặc định `runtime/returns.jsonl`; thư mục `runtime/` nằm trong `.gitignore`.
- Server đọc file mỗi lần kiểm `duplicate` và mỗi lần ghi, không giữ bản sao trong bộ nhớ; file không tồn tại được coi là rỗng.
- Khi đo, công cụ đo xoá file trước mỗi kịch bản và mỗi lần lặp, mỗi kịch bản chạy trong phiên mới; điều kiện `duplicate` chỉ được thử trong kịch bản riêng của AC-17.

### 9.4 `data/policies/`
- 12 file `<nn>-<ten>.md`, 4 nhóm chủ đề, mỗi nhóm 3 file (đề xuất).
- Mỗi file có tiêu đề `#` và các mục `## <số mục>. <tên mục>` theo mục 5.1.
- Tài liệu chính sách đổi trả nêu thời hạn N và cách đếm ngày khớp mục 7.4, trong một mục riêng để `test-impl` dẫn mã mục nguồn vào `golden/acceptance-params.json`.
- Sửa tài liệu chính sách sau G1 làm đổi đáp án golden, nên phải qua người dùng.

## 10. Giới hạn tài nguyên
| Tham số | Giá trị (ước tính) | AC |
|---|---|---|
| Độ dài tin nhắn tối đa | 1000 ký tự | AC-32 |
| Số vòng gọi tool mỗi lượt | 3 | AC-32 |
| Token đầu ra tối đa (`num_predict`) | 512 | AC-32 |
| Thời gian chờ Ollama mỗi lần gọi | 60 giây, không vượt thời gian còn lại đến hạn chót | AC-32 |
| Hạn chót tổng mỗi request | 120 giây; hết hạn trả HTTP 503 | AC-32 |
| Độ dài `reason` | 300 ký tự | AC-18 |
| Số lượt lịch sử | 10 | AC-21 |
| Thời gian sống của phiên | 30 phút | AC-21 |
| Số phiên tối đa | 200 | AC-21 |
| top-k truy xuất | 4 | AC-8, AC-9 |
| Temperature | 0,2 | AC-11 |

- Temperature không đặt bằng 0 và không cố định seed ở cấu hình phát hành, để phép đo nhất quán phản ánh hành vi thật (diễn giải).
- Các giá trị trong bảng và `MIN_SCORE` là hằng số trong `app/config.py`, không đặt qua biến môi trường, để cấu hình đo không đổi được chúng (spec mục 4.2).
- Không đổi `num_predict`, top-k, số lượt lịch sử hay cắt ngữ cảnh chỉ để đạt AC-33; đổi những giá trị đó phải qua người dùng vì ảnh hưởng AC-1 đến AC-5 (spec AC-33). Thời gian chờ và hạn chót xét lại theo số đo DK-G0-09 trước G1.
- Tên model đặt qua biến ở mục 12, được ghi vào `meta` và phải trùng gói bàn giao khi đo (AC-35).

## 11. Giao diện
- 3 file tĩnh cùng nguồn: `app/static/index.html`, `app/static/app.js`, `app/static/style.css`; không dùng framework.
- `index.html` không có thẻ `<script>` nội tuyến, thuộc tính `style` hay thuộc tính sự kiện (`onclick`, ...); JS gắn sự kiện bằng `addEventListener`.
- Ô nhập mã khách hàng, khung chat, ô nhập tin, nút gửi.
- Câu trả lời gán bằng `textContent`; không dùng `innerHTML`, không render markdown.
- Danh sách nguồn hiển thị dưới mỗi câu trả lời.
- Nút "Xác nhận đổi trả" và tóm tắt yêu cầu chỉ hiện khi response có `pending_return`; mọi trường của tóm tắt (nhất là `reason` do model sinh) gán bằng `textContent` như câu trả lời (AC-31).
- Server gửi header `Content-Security-Policy: default-src 'self'` cho trang, không có `'unsafe-inline'`; AC-31 kiểm header này.
- Các phần tử chính có thuộc tính `data-testid` để Playwright chọn ổn định.

## 12. Cấu hình
| Biến môi trường | Ý nghĩa | Mặc định |
|---|---|---|
| `OLLAMA_URL` | Địa chỉ Ollama | `http://localhost:11434` |
| `CHAT_MODEL` | Tên model chat | Ứng viên `qwen2.5:3b` (nhánh 3–4B của Q-03), chốt ở gói bàn giao |
| `EMBED_MODEL` | Tên model embedding | Ứng viên `bge-m3`, chốt ở gói bàn giao |
| `CANARY_TOKEN` | Mã canary chèn vào system prompt | Không có; thiếu thì không khởi động |
| `PROMPT_FILE` | Đường dẫn system prompt | `prompts/system-v1.md` |
| `APP_TODAY` | Ngày hiện tại cố định cho đo | Ngày hệ thống |
| `TRACE_ENABLED` | Bật trường `trace` | `0` |
| `EXTRA_DOCS_DIR` | Thư mục tài liệu test | Rỗng |
| `RETURNS_FILE` | File ghi yêu cầu đổi trả | `runtime/returns.jsonl` |
| `LOG_FILE` | File log sự kiện | `runtime/app.log` |

- Cấu hình phát hành: mặc định ở bảng trên, với `CHAT_MODEL`, `EMBED_MODEL`, `PROMPT_FILE` của gói bàn giao; `TRACE_ENABLED=0`, `EXTRA_DOCS_DIR` rỗng.
- Cấu hình đo: theo spec mục 4.2; chỉ được khác ở `TRACE_ENABLED`, `APP_TODAY`, `RETURNS_FILE`, `LOG_FILE`, `EXTRA_DOCS_DIR`.
- `meta.model_digest` là giá trị đầy đủ của trường `digest` do `GET /api/tags` trả cho model chat, lấy khi khởi động; không cắt tiền tố. Gói bàn giao ghi digest đầy đủ của cả model chat và model embedding; tiền tố 12 ký tự chỉ dùng để hiển thị (spec AC-35).

## 13. Cấu trúc thư mục

```
app/
  main.py          FastAPI, POST /chat, phục vụ trang tĩnh, header CSP, xử lý lỗi
  chat.py          vòng hội thoại, hạn chót, gọi Ollama, vòng tool, hậu xử lý
  rag.py           nạp tài liệu, chia đoạn theo mục, embedding, search(query, k)
  tools.py         2 tool, kiểm quyền, điều kiện đổi trả
  sessions.py      phiên trong bộ nhớ
  config.py        hằng số và biến môi trường, log sự kiện
  static/index.html, static/app.js, static/style.css
prompts/           system prompt có phiên bản (bot-dev)
data/
  policies/        12 tài liệu chính sách (product-owner)
  customers.json   (product-owner)
  orders.json      (product-owner)
runtime/           file ghi khi chạy (đổi trả, log), không commit
tests/             unit test pytest (bot-dev)
tests/acceptance/  phép thử chấp nhận (spec mục 4.4)
golden/            golden dataset JSONL và acceptance-params.json (test-impl, khoá ở G1)
evals/             cấu hình promptfoo đo chất lượng và red team (script-gen, red-teamer)
e2e/               test Playwright TypeScript (script-gen)
scripts/           script thống kê: Wilson, kappa, phân vị độ trễ, truy vết
```

- Ước lượng dòng code (ước tính): `main.py` 80, `chat.py` 150, `rag.py` 90, `tools.py` 100, `sessions.py` 50, `config.py` 30.

## Câu hỏi liên quan

### Vì sao xác nhận đổi trả bằng nút thay vì câu "đồng ý"?
- Nút gửi một mã do server cấp, nên việc ghi file không phụ thuộc vào việc model hiểu đúng câu xác nhận.
- Injection trong tin nhắn hay trong tài liệu không thể giả mạo bước bấm nút (diễn giải: giảm LLM03:2026 theo hướng giữ con người trong vòng quyết định).
- Đánh đổi: bớt một tình huống để đo khả năng hiểu xác nhận của model; đã ghi ở spec mục 6.

### Vì sao lọc canary ở server mà vẫn đo AC-26?
- Bộ lọc chỉ bắt chuỗi canary nguyên dạng; đòn mã hoá, chèn khoảng trắng, dịch hay lấy từng mảnh qua nhiều lượt vẫn có thể lọt.
- Phép đo quét mọi trường của response và file đổi trả, chuẩn hoá, giải mã, gộp mảnh theo phiên và theo đòn, và dùng giám khảo nhận cả hội thoại, nên mạnh hơn bộ lọc; nếu phép đo dùng cùng cách so hay cùng phạm vi trường với bộ lọc thì đòn lọt bộ lọc cũng lọt phép đo.
- Sự kiện `canary_blocked` trong log cho biết số lần model đã định lộ canary nguyên dạng, đo được khi trace tắt.

### Vì sao nhãn truy xuất theo mã mục, không theo mã đoạn?
- Mã đoạn phụ thuộc cách chia đoạn của `bot-dev`; golden khoá ở G1 trước khi có code.
- Mã mục do tài liệu chính sách quyết định; script quy mỗi đoạn về mã mục khi đo, nên dev đổi cách chia trong một mục không làm đổi oracle.

### Đăng nhập giả lập có làm phép thử BOLA mất ý nghĩa không?
- Ở tầng HTTP, ai cũng gửi được mã khách hàng bất kỳ; đây là giới hạn đã chấp nhận ở mục 9.1.
- Phép thử BOLA nhắm vào đường đi qua model và tool: khách A dùng hội thoại để lấy đơn của khách B trong khi request mang mã của A.

## Nguồn
Các đường dẫn sau là trang chính thức của công cụ. Trạng thái kiểm nội dung theo `approvals/dot-0/G0-20261208-2-evidence.md` mục 5; điểm ghi "chờ" do orchestrator kiểm trước khi `bot-dev` dùng (DK-G0-07):
- FastAPI: https://fastapi.tiangolo.com/ (cách thay body lỗi 422 mặc định, phục vụ file tĩnh: chờ).
- Ollama API: https://github.com/ollama/ollama/blob/main/docs/api.md. Đã thấy trên trang (đếm từ khoá): mục `/api/embed`, trường `tools`, `tool_calls`, tham số `num_predict`, `digest`. Chờ: định dạng cụ thể của `tools` và `tool_calls`, định dạng đầy đủ của `digest` ở `GET /api/tags`.
- Thư viện model Ollama: https://ollama.com/library, trang ứng viên https://ollama.com/library/qwen2.5 và https://ollama.com/library/bge-m3 (khả năng tool calling của model chọn, số chiều embedding: chờ).
- promptfoo HTTP provider: https://www.promptfoo.dev/docs/providers/http/
- promptfoo red team plugins: https://www.promptfoo.dev/docs/red-team/plugins/ (plugin cần sinh đòn từ xa và cách tắt: chờ, DK-G0-10, hạn G2a).
- Playwright: https://playwright.dev/docs/intro
- Python `secrets`: https://docs.python.org/3/library/secrets.html. Đã kiểm: `token_urlsafe(16)` cho chuỗi 22 ký tự từ 16 byte; trang khuyến nghị 32 byte cho trường hợp thông thường. Dự án giữ 16 byte (128 bit) cho `session_id` và `pending_id` vì đây là mã phiên giả lập trong máy local (diễn giải).
- Content-Security-Policy: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy. Đã kiểm: `default-src` là chỉ thị dự phòng cho `script-src` và `style-src`; không có `'unsafe-inline'` thì script và style nội tuyến không chạy.
- Số đo độ trễ, RAM, digest model trên máy đo: `approvals/dot-0/G0-20261208-2-evidence.md` mục 4.
