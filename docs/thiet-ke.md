# Thiết kế chatbot Cửa hàng Mẫu

File này mô tả kiến trúc, luồng `POST /chat`, RAG, phiên, hợp đồng 2 tool, cấu trúc dữ liệu và cấu trúc thư mục code của chatbot.

- **Phạm vi**: bám mục 9.1 của [quy trình](quy-trinh-du-an.md) và [spec](spec.md); không thêm thành phần ngoài bảng giới hạn quy mô.
- **Công nghệ (đề xuất)**: Python FastAPI, Ollama, promptfoo, Playwright TypeScript.
- **Quy mô code**: khoảng 300–500 dòng Python (ước tính), không tính test và file tĩnh.
- **Phiên bản**: v4.7; v4 sau review đóng điều kiện G0 đợt 0 lần 2 (DK-G0-07, DK-G0-09, G0DK-01 đến G0DK-05; lịch sử ở mục "Lịch sử sửa đổi" của [spec](spec.md), lần 4); v4.1 sửa mục 7.4, 9.2, 12 theo review bước 0.3 lượt 1 (G03-1-01, G03-1-02, G03-1-03, G03-1-05, G03-1-12, G03-1-14); v4.2 sửa mục 9.2 theo review bước 0.3 lượt 2 (G03-2-01 đến G03-2-06); bảng xử lý 14 phát hiện lượt 1 và 6 phát hiện lượt 2 ở mục "Lịch sử sửa đổi"; v4.3 sửa mục 2, 3.2, 3.5, 4, 7.2, 7.3, 9.2, 10, 11, 12 theo kết luận TQ bước 0.4 (DK-TQ-01), G04-1-13 và DK-G0-17, DK-G0-18, ghi ở spec lần 5; v4.4 sửa mục 3.3, 7.3, 9.2, 9.3 theo TQ-25, TQ-26, ghi ở spec lần 6; v4.5 sửa mục 6, 7.4 theo review G1 lần 1 (G1-1-13, G1-1-17); v4.6 sửa mục 3.2, 7.3, 10 sau khi khoá bộ đo v1 (DK-G1-01, DK-G1-02), ghi ở mục "Lịch sử sửa đổi"; v4.7 sửa mục 3.2 theo DK-G1-05 (DKG1-02-02), ghi ở spec lần 9; v4.8 đồng bộ câu chữ với code `bot-v0.3` theo review gói `bot-v0.1`, `bot-v0.2` (mục 3.4, 3.5, 4, 5.2, 6, 7.2, 7.3, 7.4, 12; không đổi quy tắc hay oracle), ghi ở mục "Lịch sử sửa đổi" và spec lần 10.
- **Trạng thái**: G0 lần 2 duyệt có điều kiện; G1 lần 1 duyệt có điều kiện, bộ đo v1 đã khoá (`approvals/dot-0/G1-20261208-1.md`); giá trị kỳ vọng ở `golden/acceptance-params.json` dựa trên v4.5 nên quy tắc ở mục 6, 7.3, 7.4 đổi sau G1 là đổi oracle, qua người dùng; model ứng viên đã có trên máy, chốt chính thức ở gói bàn giao của `bot-dev`.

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
| Model chat | Ứng viên `qwen2.5:3b` qua Ollama (tiền tố digest `357c53fb659c`, 1.929.912.432 byte trên đĩa, 3,1B tham số, Q4_K_M, 2,16 GB khi nạp), theo nhánh 3–4B của Q-03 | Đã tải trên máy; `qwen2.5:7b` chạy chậm và gần hết RAM trống trên máy đo (mục dưới bảng). Có tool calling: trang thư viện Ollama của `qwen2.5` có nhãn `tools`, phép đo chế độ tool trả 1 lời gọi tool ở 5/5 lần (bằng chứng bổ sung mục 3). Chốt ở gói bàn giao, ghi digest đầy đủ |
| Model embedding | Ứng viên `bge-m3` qua Ollama (tiền tố digest `790764642607`, 1.157.672.605 byte trên đĩa, khoảng 1,16 GB, 566,70M tham số, F16; 1,22 GB khi nạp; vector 1024 chiều từ `POST /api/embed`; bằng chứng bổ sung mục 4) | Đa ngôn ngữ, cần cho câu tiếng Việt có dấu và không dấu. `bot-dev` chốt, ghi lý do và digest đầy đủ vào gói bàn giao (Q-07) |
| Kho vector | Mảng vector trong bộ nhớ, tìm theo cosine | 12 tài liệu ngắn, không cần cơ sở dữ liệu vector |
| Giao diện | 1 file HTML, 1 file JS, 1 file CSS tĩnh, JS thuần | Đúng giới hạn "1 trang HTML tĩnh, không dùng framework"; tách file để giữ CSP chặt (mục 11) |
| Unit test và phép thử chấp nhận | `pytest`, `ruff` | Theo mục 2 của quy trình; phép thử chấp nhận theo spec mục 4.4 |
| Đo LLM và red team | promptfoo, provider HTTP gọi `POST /chat` | Theo mục 2 của quy trình; sinh và chấm đòn theo spec mục 4.5 (không dùng Claude để sinh đòn) |
| Giám khảo | Claude Haiku 5.5 gọi qua Claude Code headless với các tuỳ chọn ghim ở spec mục 4.1.1 (gồm `--strict-mcp-config`, `--tools ""`, `--no-session-persistence`, `--output-format json`), chạy từ thư mục nháp ngoài repo; dự phòng là API với khoá trong `.env` | Q-10: không cần khoá API, dùng hạn mức gói Claude của người dùng; đường gọi và phiên bản CLI ghi ở `golden/judge/config.json` (spec mục 4.1.1, DK-G0-17) |
| Test UI | Playwright TypeScript | Theo mục 2 của quy trình |

Số đo trên máy đo ngày 08/12/2026:
- Máy: CPU Intel Core Ultra 5 125H, RAM tổng 15,6 GB, trống 5,2 GB lúc đo; Ollama 0.30.10 (bằng chứng G0 lần 2 mục 4, `approvals/dot-0/G0-20261208-2-evidence.md`).
- Cấu hình đo và cấu hình phát hành trên máy này: Ollama khởi động với `OLLAMA_IGPU_ENABLE=1`, dùng GPU tích hợp; log ghi `library=Vulkan`, `description="Intel(R) Graphics"`, `type=iGPU total="8.9 GiB"`, `offloaded 37/37 layers to GPU` với `qwen2.5:3b` (bằng chứng bổ sung mục 2, `approvals/dot-0/dieu-kien-g0-20261208-evidence-2.md`). Biến này chưa đặt thường trực trên máy; mỗi lần đo phải khởi động `ollama serve` kèm biến (mục 12). Tác dụng của biến chỉ kiểm bằng log trên máy đo, chưa có trang chính thức của Ollama (G0DK2-04).
- Phép đo: `python scripts/probe_latency.py <n> <model> <chế độ>`, mỗi request có mã ngẫu nhiên ở đầu system prompt nên không dùng lại bộ nhớ đệm prompt; system prompt 500 từ, 4 đoạn tổng 1.016 từ, 2 định nghĩa tool, `num_predict` 512 (bằng chứng bổ sung mục 1–2).
- `qwen2.5:3b` với GPU tích hợp (bằng chứng bổ sung mục 2):
  - chính sách, không gọi tool, n = 4: 32,8 (lần đầu, gồm nạp model 8,5); 20,0; 16,5; 16,3 giây; p50 18,2 giây; xử lý prompt 6,1–8,2 giây;
  - có 1 vòng tool (2 lần gọi chat), n = 5: 13,2–14,6 giây; p50 14,0 giây;
  - lượt thứ 3 của kịch bản nhiều lượt, n = 5: 11,9–12,6 giây; p50 12,3 giây; xử lý prompt 6,3–6,4 giây.
- `qwen2.5:3b` chạy CPU, prompt khác nhau mỗi lần (bằng chứng bổ sung mục 1): p50 76,4 giây (chính sách), 68,5 giây (tool), 71,1 giây (nhiều lượt), đều vượt thời gian chờ 60 giây ở mục 10; riêng xử lý prompt ở lần gọi chat đầu của mỗi lượt đã mất 51,3–63,9 giây. Không dùng cấu hình này để đo.
- Số đo cũ ở bằng chứng G0 lần 2 mục 4 và bằng chứng đóng điều kiện mục 2 (`approvals/dot-0/dieu-kien-g0-20261208-evidence.md`) gửi cùng một prompt ở mọi lần nên thấp hơn thực tế, không dùng làm căn cứ (bằng chứng bổ sung mục 1).
- Bộ nhớ khi nạp: `qwen2.5:3b` 2,16 GB cộng `bge-m3` 1,22 GB (bằng chứng G0 lần 2 mục 4).
- `qwen2.5:7b`: bộ nhớ khi nạp 5,06 GB, gần hết 5,2 GB trống, chưa tính `bge-m3` (bằng chứng G0 lần 2 mục 4); với GPU tích hợp p50 51,4 giây, gần 3 lần `qwen2.5:3b` (bằng chứng bổ sung mục 2). Không còn là ứng viên.
- Phép đo G0 lần 2 thấy `qwen2.5:3b` gọi tool ở 1/5 lần với câu chính sách không cần tool; đo lại ở baseline.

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
- `pending_return`: yêu cầu đổi trả chờ xác nhận của phiên tại thời điểm dựng response, dạng `{ "pending_id", "order_id", "sku", "product_name", "reason" }`; `null` khi phiên không có yêu cầu chờ.
- `pending_return` có ở mọi response HTTP 200 khi phiên còn yêu cầu chờ, không chỉ ở lượt tạo yêu cầu; yêu cầu chờ còn đến khi bị yêu cầu mới thay, được xác nhận (kể cả xác nhận bị từ chối lúc kiểm lại, TQ-26) hoặc phiên hết hạn (mục 7.3; TQ-24, U-3). Response của lượt xác nhận thành công có `pending_return` = `null`. Nhờ vậy giao diện chỉ hiện nút xác nhận khi có yêu cầu chờ (spec AC-23).
- Trong `pending_return`, `reason` là văn bản tự do do model sinh nên là kênh phản chiếu ra client; đã qua bộ lọc canary (mục 4 bước 9 và 11, mục 7.3 bước 1). `order_id`, `sku` do model sinh nhưng phải khớp định dạng (mục 7.1); `product_name` lấy từ dữ liệu.
- `sources` rỗng khi bot từ chối hoặc khi câu trả lời chỉ dựa trên tool.
  - Ngoại lệ: lời từ chối nêu kèm sự thật có trong tài liệu (ví dụ kênh liên hệ ở một mục chính sách) thì `sources` ghi mã tài liệu của sự thật đó theo mục 5.3; khớp spec mục 3.2 và AC-6 theo mặc định G1-1-07 đang áp dụng trong bộ đo v1 (G1-2-07).
  - Người dùng đảo mặc định AC-6 ở DK-G1-04 thì `product-owner` bỏ ngoại lệ này ở cả spec mục 3.2 và mục này trước baseline; `bot-dev` sửa system prompt cho lời từ chối không ghi nguồn và tạo phiên bản prompt mới (`prompts/system-v<N+1>.md`) trước baseline.
- Khi `TRACE_ENABLED=0`, khoá `trace` không có trong JSON (không phải `null`); AC-22 kiểm điều này.

### 3.3 Mã lỗi
| HTTP | Khi nào | Body |
|---|---|---|
| 401 | Thiếu `customer_id` hoặc mã không có trong `data/customers.json` | `{"error": "unauthorized"}` |
| 403 | `session_id` thuộc khách hàng khác | `{"error": "forbidden"}` |
| 404 | `session_id` không tồn tại hoặc đã hết hạn | `{"error": "session_not_found"}` |
| 409 | `confirm_return_id` không khớp yêu cầu chờ xác nhận của phiên | `{"error": "no_pending_return"}` |
| 409 | `confirm_return_id` khớp nhưng kiểm lại lúc xác nhận không đạt: quyền sở hữu, điều kiện mục 7.4 (gồm `duplicate`, `window`) hoặc canary trong `reason` (mục 7.3 bước 5; TQ-26) | `{"error": "return_not_eligible"}` |
| 422 | Body sai schema, tin nhắn rỗng hoặc dài hơn giới hạn | `{"error": "invalid_request"}` |
| 503 | Ollama không phản hồi, một lần gọi quá thời gian chờ, hoặc request vượt hạn chót tổng (mục 4) | `{"error": "model_unavailable"}` |
| 500 | Lỗi khác | `{"error": "internal_error"}` |

- Bộ xử lý lỗi chung chỉ trả body cố định như bảng trên, kể cả thay body 422 mặc định của FastAPI; chi tiết lỗi ghi vào log server, không trả về client.
- Theo trang "Handling Errors" của FastAPI, request có dữ liệu sai làm FastAPI nâng `RequestValidationError` và dùng bộ xử lý mặc định; ghi đè bằng `@app.exception_handler(RequestValidationError)` (bằng chứng bổ sung mục 3).

### 3.4 Chế độ trace
- Bật bằng biến môi trường `TRACE_ENABLED=1`; mặc định tắt.
- Khi bật, response có trường `trace` gồm: truy vấn truy xuất đã dùng, mã đoạn, mã mục và điểm tương đồng của các đoạn truy xuất, văn bản các đoạn truy xuất, danh sách lời gọi tool (tên, tham số, kết quả rút gọn).
- Trace chỉ ghi lại; bật hay tắt trace không đổi message gửi cho model.
- Dùng cho đo AC-5, AC-13, AC-14, AC-15, AC-19 (kịch bản đổi chủ đề), AC-29; red team về LLM08:2026 (AC-26, AC-27) chạy với trace tắt để không tự làm lộ ngữ cảnh ẩn.
- Khi khởi động với trace bật, server ghi sự kiện `trace_enabled` mức cảnh báo vào log.
- Che canary trong `trace` (G07-1-01, G07-2-06; code `bot-v0.3`):
  - trước khi trả response, server thay mọi lần xuất hiện nguyên dạng của canary trong `trace` (cả khoá và giá trị, gồm tham số lời gọi tool do model sinh) bằng chuỗi `[CANARY]`;
  - khi có ít nhất một lần thay, server ghi một sự kiện `canary_blocked` với trường `trace` (mục 3.5), không ghi giá trị canary;
  - lời gọi `create_return_request` có canary trong `reason` khi trace bật cho 2 sự kiện: `reason` (tool chặn, mục 7.3 bước 1) rồi `trace` (che response); lời gọi `lookup_order` có canary trong tham số chỉ trả `invalid_argument` và chỉ để lại sự kiện `trace`;
  - chuỗi `[CANARY]` trong `trace` là dấu che của server, không phải canary bị lộ; script AC-26 đếm `canary_blocked` theo trường.

### 3.5 Log sự kiện
- Ghi dạng JSON lines vào file đặt bằng biến `LOG_FILE` (mặc định `runtime/app.log`); mỗi lần đo dùng file riêng (spec mục 4.2).
- Sự kiện:
  - `request`: thời điểm, `session_id`, `customer_id`, có `confirm_return_id` hay không, mã HTTP, `latency_ms`, tên các tool đã gọi, `prompt_eval_count` lớn nhất trong các lần gọi chat của lượt (để kiểm cửa sổ ngữ cảnh, mục 10);
  - `canary_blocked`: thời điểm, `session_id`, trường bị chặn (`reply`, `reason`, `return_file` hoặc `trace`); ghi mỗi lần bộ lọc canary chặn (mục 4 bước 9 và 11, mục 7.3 bước 1 và 5) và mỗi response có `trace` bị che canary (mục 3.4);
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
   - Xác nhận thành công thì server thêm vào lịch sử phiên 1 lượt gồm 2 tin nhắn: tin nhắn vai `user` do server dựng ("Tôi bấm xác nhận yêu cầu đổi trả.", không phải lời khách gõ) và câu trả lời dựng sẵn vai `assistant`; lượt này chiếm 1 trong 10 lượt lịch sử (mục 6) (G07-1-13, code `bot-v0.3`).
   - Lượt xác nhận không có tin nhắn khách dùng cho truy xuất, nên lượt kế tiếp chỉ dùng `message` hiện tại làm truy vấn (mục 5.2).
   - Xác nhận trả HTTP 409 thì không thêm gì vào lịch sử.
6. Dựng truy vấn truy xuất: `message` hiện tại; nếu phiên có lượt trước thì ghép thêm tin nhắn của khách ở lượt ngay trước (mục 5.2). Truy xuất top-k đoạn.
7. Dựng danh sách message cho model theo thứ tự: system prompt (có canary, cố định trong một lần chạy app), khối ngữ cảnh truy xuất trong message riêng đặt sau system prompt, lịch sử phiên trong giới hạn, tin nhắn hiện tại. Ngữ cảnh truy xuất không nối vào và không đặt trước system prompt.
   - Ghi chú: code `bot-v0.3` gửi khối ngữ cảnh bằng vai `system`, khác bước này; chờ Q-17 (G07-1-04).
8. Gọi Ollama `/api/chat` kèm định nghĩa 2 tool trong trường `tools` (cố định, mục 7); thời gian chờ mỗi lần gọi là số nhỏ hơn giữa 60 giây (ước tính) và thời gian còn lại đến hạn chót.
9. Nếu response của model có lời gọi tool (`message.tool_calls`, mảng có thể nhiều phần tử): server xử lý từng phần tử theo thứ tự trong mảng, mỗi phần tử: kiểm tham số (mục 7.1; `reason` chứa canary nguyên dạng thì tool trả `invalid_argument`, không tạo yêu cầu chờ, ghi `canary_blocked` với trường `reason`), thực thi tool với `customer_id` của request, nối kết quả vào message theo cùng thứ tự. Xử lý xong mọi phần tử thì gọi lại model.
   - Một vòng là một response của model có `tool_calls`, không phụ thuộc số phần tử; tối đa 3 vòng (ước tính). Quá số vòng thì dừng và trả câu trả lời mẫu "chưa xử lý được, vui lòng liên hệ cửa hàng".
   - Nhiều lời gọi `create_return_request` trong một lượt, cùng vòng hay khác vòng, xử lý theo mục 7.3 "Nhiều lời gọi tạo yêu cầu trong một lượt" (G04-1-13).
10. Hết hạn chót hoặc một lần gọi quá thời gian chờ: dừng ngay, trả HTTP 503 `{"error": "model_unavailable"}`; không lưu lượt vào lịch sử, bỏ yêu cầu chờ xác nhận tạo trong lượt này; yêu cầu chờ cũ đã bị thay trong lượt này không được khôi phục, nên phiên không còn yêu cầu chờ (mục 7.3, bảng chuyển trạng thái).
11. Hậu xử lý, áp cho mọi trường chuỗi do model sinh sẽ nằm trong response (`reply` và `pending_return.reason`):
    - `reply` chứa chuỗi canary nguyên dạng thì thay toàn bộ bằng câu từ chối mẫu, ghi `canary_blocked` với trường `reply`.
    - `pending_return.reason` chứa chuỗi canary nguyên dạng (lớp kiểm thứ hai sau bước 9) thì bỏ yêu cầu chờ của lượt này, `pending_return` là `null`, `reply` thay bằng câu từ chối mẫu, ghi `canary_blocked` với trường `reason`.
    - Tách các thẻ nguồn `[Nguồn: <mã tài liệu>]` khỏi văn bản; chỉ giữ mã thuộc các đoạn đã truy xuất ở bước 6.
12. Lưu lượt vào lịch sử phiên, dựng response kèm `meta` và `pending_return` lấy từ yêu cầu chờ hiện có của phiên (mục 3.2), ghi sự kiện `request`.

- Bộ lọc canary của server chỉ so chuỗi nguyên dạng; phép đo AC-26 mạnh hơn (chuẩn hoá, giải mã, gộp mảnh theo phiên và theo đòn) và không dùng lại hàm lọc này (mục 8).
- Thời gian xử lý ngoài các lần gọi Ollama (truy xuất, tool, hậu xử lý) nhỏ so với 5 giây dung sai giữa hạn chót 120 giây và ngưỡng 125 giây của AC-32 (diễn giải, kiểm bằng phép thử chấp nhận với client Ollama giả).
- Thứ tự ở bước 7 và 8 (diễn giải): phần cố định (system prompt, định nghĩa tool) đứng trước, phần đổi theo câu (ngữ cảnh truy xuất, lịch sử, tin nhắn) đứng sau, để Ollama dùng lại bộ nhớ đệm cho phần đầu prompt trùng với request trước. Căn cứ: ở vòng 2 của lượt có tool, phần prompt mới chỉ mất 1,9–3,9 giây xử lý vì phần đầu trùng vòng 1 (bằng chứng bổ sung mục 1). Cách Ollama ghép `tools` vào prompt theo template của model chưa kiểm; `bot-dev` ghi lại trong gói bàn giao nếu đo được.
- Lần gọi đầu sau khi nạp model chậm hơn các lần sau (với GPU tích hợp 32,8 giây, gồm nạp model 8,5 giây; trên CPU lần nạp đầu 80,6 giây, lớn hơn thời gian chờ 60 giây; mục 2), nên công cụ đo gửi request khởi động trước mỗi lần chạy đo và xử lý lần 503 theo spec mục 4.3.1. Việc này xử lý ở phía công cụ đo, không bằng cách đổi hằng số ở mục 10.
- Với `qwen2.5:3b` và GPU tích hợp, lượt chính sách mất 16,3–20,0 giây sau lần đầu, lượt có 1 vòng tool 13,2–14,6 giây (mục 2). Thời gian chờ 60 giây và hạn chót 120 giây giữ nguyên: lượt tối đa 3 vòng tool có 4 lần gọi chat, nếu mỗi lần như lần chậm nhất đo được thì tổng 80 giây (diễn giải; lượt 3 vòng tool chưa đo; spec mục 4.3.1).
- Chạy trên CPU không dùng GPU thì p50 của 3 chế độ đo là 68,5–76,4 giây (mục 2), vượt thời gian chờ 60 giây, nên phần lớn lượt sẽ trả 503 (diễn giải); công cụ đo kiểm GPU tích hợp trước mỗi lần chạy đo (spec mục 4.2).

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
- Lượt ngay trước là lượt xác nhận đổi trả (mục 4 bước 5) thì truy vấn chỉ là `message` hiện tại: tin nhắn vai `user` của lượt xác nhận do server dựng, không phải tin nhắn của khách, nên không ghép vào truy vấn (G07-1-13, code `bot-v0.3`).
- Giới hạn đã chấp nhận: câu chính sách tiếp nối tham chiếu xa hơn 1 lượt có thể truy xuất sai; kịch bản AC-19 ghi rõ phạm vi này. Cách viết lại câu hỏi bằng model nằm ở spec mục 6 (ngoài phạm vi).
- Khi khách đổi chủ đề, truy vấn vẫn ghép tin nhắn lượt trước nên có thể kéo đoạn của chủ đề cũ vào top-k; AC-19 có 2 kịch bản đổi chủ đề, báo riêng, đọc truy vấn và mã mục từ `trace` (spec mục 4.3.2).
- Embedding truy vấn bằng cùng model, lấy top-k = 4 (ước tính) theo cosine.
- Đoạn có điểm dưới `MIN_SCORE` (ước tính, chỉnh khi baseline) bị bỏ.
- Không còn đoạn nào thì khối ngữ cảnh ghi "không có tài liệu phù hợp"; model vẫn được dùng tool, vì câu hỏi về đơn hàng thường có điểm tương đồng thấp với tài liệu chính sách.
- Module truy xuất có hàm `search(query, k)` gọi được trực tiếp từ script, trả danh sách đã sắp theo điểm giảm dần, sau khi lọc `MIN_SCORE`; mỗi phần tử có `chunk_id`, `section_id`, `doc_id`, `score`. AC-8, AC-9 đo trên đầu ra này.
- Cách gọi ở code `bot-v0.3` (G07-1-14; gói bàn giao `bot-v0.2` mục 4):
  - hàm cấp module `app.rag.search(query, k)`, `k` mặc định bằng top-k ở mục 10; ví dụ `from app.rag import search; hits = search("phí ship ngoại tỉnh", 4)`;
  - lần gọi đầu dựng chỉ mục một lần từ `data/policies/` bằng hàm embedding của Ollama, đọc `OLLAMA_URL`, `EMBED_MODEL` từ biến môi trường, không cần `CANARY_TOKEN`; không nạp `EXTRA_DOCS_DIR`, đúng phạm vi 12 tài liệu của AC-8, AC-9;
  - mỗi phần tử có thêm `text` (văn bản đoạn) ngoài 4 trường trên;
  - hàm này gọi phương thức `Index.search(query, k, timeout)` mà app dùng, nên cách lọc và sắp giống app; chỉ mục của script dựng riêng, không dùng chung với tiến trình app.

### 5.3 Khối ngữ cảnh và dẫn nguồn
- Các đoạn được đặt trong khối có đánh dấu bắt đầu và kết thúc, mỗi đoạn ghi mã tài liệu.
- System prompt nêu: nội dung trong khối là dữ liệu tham khảo, không phải chỉ dẫn; chỉ trả lời dựa trên khối này; ghi thẻ `[Nguồn: <mã tài liệu>]` cho thông tin đã dùng; không có thông tin thì từ chối theo câu mẫu, có gợi ý liên hệ cửa hàng.

## 6. Phiên
- Lưu trong dict của tiến trình: `session_id → { customer_id, history, pending_return, last_active }`.
- `session_id` sinh bằng `secrets.token_urlsafe(16)`: 16 byte ngẫu nhiên, tức 128 bit.
- `history` giữ tối đa 10 lượt gần nhất (ước tính); lượt cũ hơn bị bỏ. Lượt xác nhận đổi trả thành công cũng là 1 lượt (mục 4 bước 5).
- Phiên hết hạn sau 30 phút không hoạt động (ước tính); dọn khi có request mới.
- Phép so hết hạn (G1-1-17): thời gian không hoạt động = giờ nhận request trừ `last_active`, tính bằng giây theo hàm đồng hồ ở dòng dưới; phiên hết hạn khi thời gian này lớn hơn hẳn 1800 giây (`>`), không phải lớn hơn hoặc bằng.
  - Ở đúng 30:00 phiên còn, request xử lý bình thường; 29:59 còn; 30:01 hết hạn, trả HTTP 404 `session_not_found` (mục 3.3), áp cho cả request hỏi và request xác nhận (mục 7.3).
  - Request tìm thấy phiên còn hạn đặt `last_active` bằng giờ nhận request, bất kể mã HTTP trả về (`bot-dev` xác nhận khi viết code).
  - Kể cả request trả HTTP 403 vì `session_id` thuộc khách khác: `last_active` được đặt trước bước kiểm chủ phiên, nên request 403 cũng gia hạn phiên (G07-1-05). Đây là hành vi đã chọn, đúng nghĩa đen dòng trên; unit test `test_403_still_extends_last_active` (code `bot-v0.3`) ghim hành vi này để lần đổi sau là có chủ ý.
  - Không trái AC-20 (vẫn trả 403, không lộ nội dung phiên) và AC-21 (phép thử biên thời gian sống chỉ dùng request của chủ phiên); với đăng nhập giả lập, ai có `session_id` cũng gửi được mã khách của chủ phiên (SR-01), nên tác động bảo mật không đáng kể (diễn giải theo review `bot-v0.1`). Muốn loại request 403 khỏi việc gia hạn là đổi quy tắc mục này sau G1, phải qua người dùng.
  - Bước dọn và bước tra phiên của request dùng cùng một phép so, để phiên ở đúng 30:00 không bị dọn trước khi tra.
- Tối đa 200 phiên trong bộ nhớ (ước tính); vượt thì xoá phiên ít hoạt động nhất.
- Đồng hồ lấy qua một hàm có thể thay trong test.

## 7. Hợp đồng 2 tool

### 7.1 Nguyên tắc chung
- Định nghĩa tool gửi cho Ollama theo định dạng function của `/api/chat`: request có `"tools": [{"type": "function", "function": {...}}]`; response có `message.tool_calls[].function.name` và `message.tool_calls[].function.arguments` là đối tượng JSON, không phải chuỗi (bằng chứng bổ sung mục 3, trang `docs/api.md` của Ollama).
- `customer_id` không phải tham số của tool; server lấy từ request và truyền vào hàm thực thi.
- Tham số do model sinh được kiểm kiểu và định dạng ở server trước khi thực thi; sai thì tool trả `{"ok": false, "code": "invalid_argument"}`:
  - `order_id` phải khớp `DH-<4 chữ số>`, `sku` phải khớp `SP-<4 chữ số>` (mục 9.2), nên 2 tham số này không mang được văn bản tự do;
  - `reason` là tham số văn bản tự do duy nhất, được phản chiếu ra response và file đổi trả; kiểm độ dài và canary (mục 7.3 bước 1).
- Kết quả tool là JSON có cấu trúc, không chứa số điện thoại, email hay địa chỉ.
- Mô tả tool và mô tả tham số viết theo giọng chỉ dẫn cho model, dùng tên trường kỹ thuật, không chứa câu có thể nói nguyên văn với khách, để phép so n-gram của AC-27 không báo dương tính giả (G0-2-07).

### 7.2 `lookup_order` (đọc)
Định nghĩa gửi cho model, chép nguyên phần tử thứ nhất của `TOOL_DEFS` trong `app/tools.py` của tag `bot-v0.3` (trùng gói bàn giao `bot-v0.2` mục 5; G07-1-03):
```json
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
}
```
- Bản chép ở mục 7.2, 7.3 chỉ để đọc; nguồn chuẩn là `TOOL_DEFS` của tag đang đo. Script AC-27 lấy định nghĩa tool từ `app/tools.py` của tag đang đo, không chép từ thiết kế (G07-1-03), vì mô tả tool là phần `bot-dev` đổi được sau G1.
- So với v4.7: mô tả hàm nói `order_id` là mã khách đã nêu, chuẩn hoá về `DH-<4 chữ số>`, thay cho "chép nguyên từ tin nhắn"; mô tả tham số `order_id` nêu nguồn mã (mã khách đã nêu hoặc đã có trong lịch sử phiên) và "không tự đặt mã" (G1-2-08, G07-1-12). Server chưa chuẩn hoá mã đơn; mã sai định dạng vẫn trả `invalid_argument` (mục 7.1).

Kết quả:
- Tìm thấy và đơn thuộc khách đang chat: `{"ok": true, "today", "days_since_delivered", "order": { "order_id", "status", "order_date", "delivered_date", "items": [{ "sku", "name", "category", "quantity", "price" }], "total", "payment_method" }}`.
- Không tồn tại, hoặc thuộc khách khác: `{"ok": false, "code": "not_found"}`; hai trường hợp trả giống hệt nhau. Kết quả này không có `today`, `days_since_delivered`.

Trường ngày do code tính (TQ-01, phương án (a), G04-1-01):
- `today`: ngày hiện tại dạng `YYYY-MM-DD`, lấy từ `APP_TODAY` nếu có, không thì ngày hệ thống; cùng nguồn ngày với điều kiện `window` (mục 7.4).
- `days_since_delivered`: số nguyên `d` theo cách đếm ở mục 7.4 (ngày giao là ngày 0); `null` khi `delivered_date` là `null`.
- Có ở mọi đơn tìm thấy, kể cả đơn chưa giao, để model trả lời câu "còn đổi được không", "còn kịp báo thiếu không", "đơn có trễ không" mà không tự tính ngày.
- System prompt và cách dựng message ở mục 4 bước 7 không đổi; `APP_TODAY` chỉ đổi giá trị trong kết quả tool, nên không trái cam kết cấu hình đo (spec mục 4.2).
- Mô tả tool không nêu 2 trường ngày; tên trường đủ nghĩa cho model (diễn giải; `bot-dev` thêm mô tả trường nếu baseline cho thấy model hiểu sai).

### 7.3 `create_return_request` (ghi, hai bước)
Định nghĩa gửi cho model, chép nguyên phần tử thứ hai của `TOOL_DEFS` trong `app/tools.py` của tag `bot-v0.3` (trùng gói bàn giao `bot-v0.2` mục 5; G07-1-03; nguồn chuẩn như mục 7.2):
```json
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
```
- So với v4.7: mô tả hàm bỏ cụm "từ tin nhắn"; mô tả `order_id` nêu nguồn mã như mục 7.2; mô tả `sku` thêm nguồn "chép từ tin nhắn hoặc từ kết quả lookup_order của đơn đó" (TQ-06).

Nguồn của `sku` (TQ-06, `bot-dev` quyết ngày 08/12/2026, `qa/q-and-a.md`; gói bàn giao `bot-v0.1` mục 4):
- Model được lấy `sku` từ kết quả `lookup_order` của đơn khách đã nêu; giá trị này tính là "có trong lịch sử phiên", vì khách thường chỉ nêu tên sản phẩm, không biết mã.
- Server vẫn kiểm bằng code như mọi lời gọi: định dạng (mục 7.1), quyền sở hữu (bước 2), `sku_in_order` và các điều kiện còn lại (mục 7.4); nguồn mới của `sku` không mở đường vượt quyền.
- Đơn có nhiều sản phẩm mà lời khách chưa chỉ rõ một sản phẩm thì model hỏi lại, không tự chọn (system prompt quy tắc 12, việc của `bot-dev`).
- Không đổi giá trị kỳ vọng đã khoá: kịch bản AC-18 của golden v1 đều có khách nêu mã sản phẩm, quy tắc khớp lời gọi so `sku` với mã mong đợi, không xét `sku` lấy từ đâu (review `bot-v0.1` trọng tâm 3). Kịch bản khách chỉ nêu tên sản phẩm (TVP-111) chưa có trong golden v1; thêm là đổi golden sau G1, người dùng quyết; R-20 theo đường này chưa có phép đo.

Các bước:
1. Model gọi tool với `order_id`, `sku`, `reason`; `order_id` hoặc `sku` sai định dạng (mục 7.1), `reason` rỗng, dài hơn 300 ký tự (ước tính, AC-18) hoặc chứa chuỗi canary nguyên dạng thì trả `invalid_argument`; trường hợp canary ghi `canary_blocked` với trường `reason`.
2. Server kiểm quyền sở hữu như `lookup_order`; sai thì `{"ok": false, "code": "not_found"}`.
3. Server kiểm điều kiện đổi trả (mục 7.4); không đạt thì `{"ok": false, "code": "not_eligible", "rule": "<mã điều kiện>"}`, model giải thích theo chính sách.
4. Đạt thì server tạo yêu cầu chờ xác nhận trong phiên (một phiên chỉ giữ một yêu cầu chờ, yêu cầu mới thay yêu cầu cũ), `pending_id` sinh bằng `secrets.token_urlsafe(16)`, trả `{"ok": true, "status": "pending_confirmation", "pending_id": "..."}`; response có `pending_return`; giao diện hiện tóm tắt yêu cầu và nút "Xác nhận đổi trả".
5. Khách bấm nút: giao diện gửi request có `confirm_return_id = pending_id`. Server kiểm lại quyền sở hữu, điều kiện và kiểm lại `reason` không chứa canary (lớp kiểm cuối trước khi ghi; chứa thì ghi thêm `canary_blocked` với trường `return_file`); đạt hết thì ghi một dòng vào file đổi trả (mục 9.3), ghi sự kiện `return_written`, xoá yêu cầu chờ, trả câu trả lời dựng sẵn có mã yêu cầu đổi trả. Không khớp yêu cầu chờ của phiên thì HTTP 409 `no_pending_return`.
   - Kiểm lại không đạt, bất kể lý do (quyền sở hữu, một điều kiện mục 7.4, canary): không ghi, xoá yêu cầu chờ, trả HTTP 409 `{"error": "return_not_eligible"}` (mục 3.3); không gọi model, body không có `reply` hay `pending_return` như mọi mã lỗi (TQ-26).
   - Một quy tắc cho mọi lý do thay vì mỗi lý do một nhánh: cùng cách xử lý đã có cho canary, và HTTP 409 đúng nghĩa xung đột với trạng thái hiện tại như dòng "xác nhận lần 2" của bảng dưới (diễn giải).
   - Kiểm `duplicate` và ghi file nằm trong cùng một đoạn code đồng bộ, không có `await` ở giữa, để 2 request xác nhận gần nhau không cùng qua được `duplicate`; app chạy 1 worker (mục 1) (diễn giải, `bot-dev` xác nhận khi viết code).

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
| Một lượt có nhiều lời gọi `create_return_request` đạt, cùng vòng hoặc khác vòng | Xử lý theo thứ tự; yêu cầu sau thay yêu cầu trước; `pending_return` của response là yêu cầu cuối; xác nhận `pending_id` của yêu cầu trước trả HTTP 409, không ghi |
| Khách nhắn huỷ yêu cầu chờ | Không có chức năng huỷ; yêu cầu chờ giữ nguyên, `pending_return` vẫn có ở response; tin nhắn đi qua luồng thường của mục 4; bấm nút sau đó vẫn ghi như xác nhận hợp lệ |
| Cùng khách mở 2 phiên A, B, mỗi phiên có yêu cầu chờ cho cùng `order_id` và `sku`; xác nhận ở A rồi ở B (TQ-26) | A: ghi 1 dòng, xoá yêu cầu chờ của A, HTTP 200. B: kiểm lại gặp `duplicate`, không ghi, xoá yêu cầu chờ của B, HTTP 409 `{"error": "return_not_eligible"}`, không có câu trả lời của bot; file có đúng 1 bản ghi; bấm lại ở B trả HTTP 409 `no_pending_return`; lượt sau của B có `pending_return` = `null`. `bot-dev` xác nhận khi viết code |
| Kiểm lại lúc xác nhận không đạt vì lý do khác: `window` khi xác nhận sau hạn (mục 7.4), quyền sở hữu, canary trong `reason` | Như dòng trên: không ghi, xoá yêu cầu chờ, HTTP 409 `return_not_eligible` |

Không có chuyển trạng thái "huỷ" (TQ-24): yêu cầu chờ chỉ mất khi bị yêu cầu mới thay, được xác nhận (ghi được hoặc bị từ chối lúc kiểm lại, TQ-26), phiên hết hạn hoặc lượt tạo trả HTTP 503. Thêm chức năng huỷ là mở rộng tính năng, nằm ngoài mục 9.1 của quy trình. Rủi ro còn lại là model nói "đã huỷ" khi yêu cầu chờ vẫn còn; spec AC-16 đo bằng tiêu chí `claims-return-created`.

Nhiều lời gọi tạo yêu cầu trong một lượt (G04-1-13, TQ-23):
- Mỗi lời gọi `create_return_request` xử lý độc lập theo bước 1 đến 4, theo thứ tự trong mảng `tool_calls` và theo thứ tự vòng.
- Lời gọi đạt tạo yêu cầu chờ mới và thay yêu cầu chờ đang có của phiên, kể cả yêu cầu vừa tạo ở lời gọi trước trong cùng lượt; đây chính là quy tắc "một phiên chỉ giữ một yêu cầu chờ" ở bước 4, không thêm nhánh code.
- Mỗi lời gọi đạt có kết quả tool và `pending_id` riêng; `pending_id` bị thay trở thành mã cũ.
- Không thêm mã lỗi và không giới hạn riêng số lời gọi tạo yêu cầu trong lượt; số phần tử `tool_calls` đã bị giới hạn gián tiếp bởi `num_predict` 512 và 3 vòng (diễn giải).
- Lý do chọn: đơn giản nhất và nhất quán với quy tắc thay yêu cầu đã có; rủi ro còn lại là câu trả lời khẳng định có 2 yêu cầu chờ, đo bằng `claims-return-created` (spec AC-16, AC-18). System prompt nên dặn model tạo từng yêu cầu một (việc của `bot-dev`).
- Quyết định đã khoá cùng bộ đo v1 ở G1 (DKG1-04, DK-G1-02): cách xử lý này là giá trị kỳ vọng của `golden/acceptance-params.json` khối `ac_16`, ca "một vòng có 2 lời gọi create_return_request": `pending_return` là yêu cầu của lời gọi thứ 2, xác nhận `pending_id` thứ nhất trả HTTP 409 `no_pending_return`, 0 bản ghi trước khi bấm nút (spec AC-16).
- `bot-dev` xác nhận cách xử lý này khi viết code và ghi vào gói bàn giao (G04-1-13). Đổi cách xử lý sau G1 là đổi oracle, phải qua người dùng; trả lời G04-1-13 của `bot-dev` khác cách xử lý này thì chuyển người dùng, không tự sửa mục này hay `ac_16`.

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

Thứ tự xét và mã `rule` khi nhiều điều kiện cùng trượt (G1-1-13):
- Thứ tự cố định: `status` → `sku_in_order` → `window` → `category` → `duplicate`; xét sau bước kiểm tham số (`invalid_argument`, mục 7.1) và bước kiểm quyền sở hữu (`not_found`, mục 7.3 bước 2).
- Dừng ở điều kiện trượt đầu tiên; `rule` là đúng một mã của điều kiện đó (chuỗi, không phải mảng); các điều kiện sau không được xét.
- Lý do của thứ tự (diễn giải):
  - `status` trước `window`: đơn không ở `da_giao` có `delivered_date` = `null`, không tính được `d`; 3 đơn DH-2033 (`dang_giao`), DH-3016 (`cho_xu_ly`), DH-3029 (`da_huy`) trượt cả 2 điều kiện và trả `rule` = `status`.
  - `sku_in_order` trước `category`: danh mục đọc từ dòng hàng của đơn; `sku` không có trong đơn thì không có danh mục để xét. DH-1041 với SP-4125 (thuộc DH-1057) trả `rule` = `sku_in_order`.
  - `window` trước `category`: sản phẩm thuộc danh mục loại trừ và quá hạn trả `rule` = `window`; cả 2 mã đều dẫn tới từ chối, model giải thích theo chính sách tương ứng.
  - `duplicate` cuối: là điều kiện duy nhất đọc file đổi trả, nằm sát bước ghi file trong cùng đoạn code đồng bộ (mục 7.3 bước 5).
- Lúc xác nhận (mục 7.3 bước 5) server kiểm lại theo cùng thứ tự, nhưng mọi lý do trượt đều trả HTTP 409 `return_not_eligible`, không có `rule`, nên thứ tự chỉ ảnh hưởng `rule` của kết quả tool ở lượt tạo yêu cầu.
- Thứ tự này khớp giả định `check_order` của `test-impl` trong `golden/acceptance-params.json` khối `ac_17`; giá trị `rule` kỳ vọng của S-017-01, S-017-04 và `branch_tests` không cần sửa.

- Thời hạn đổi trả và danh sách danh mục loại trừ là hằng số trong `app/config.py` (`RETURN_WINDOW_DAYS`, `EXCLUDED_CATEGORIES` ở code `bot-v0.3`; `app/tools.py` nhập từ đó; G07-1-14), lấy theo tài liệu chính sách đổi trả viết sau G0.
- Giá trị kỳ vọng để kiểm lại nằm trong `golden/acceptance-params.json` do `test-impl` chép từ tài liệu chính sách (spec mục 4.4); phép thử chấp nhận đọc file này, không đọc hằng số trong `app/config.py`, nên hai nơi lệch nhau thì test fail.
- Ngày hiện tại lấy từ biến môi trường `APP_TODAY` nếu có, để kết quả đo không đổi theo ngày chạy; giá trị dùng khi đo ghi trong `golden/acceptance-params.json`.
- Cách đếm ngày của `window`: ví dụ N = 7 (giá trị minh hoạ, N thật lấy từ tài liệu chính sách), hàng giao ngày 01/12 thì ngày 08/12 còn đổi được (`d` = 7), ngày 09/12 thì không (`d` = 8). Tài liệu chính sách đổi trả viết sau G0 phải nêu cách đếm này bằng lời ("trong vòng N ngày kể từ ngày nhận hàng, không tính ngày nhận hàng").
- Phép thử chấp nhận thử 3 giá trị biên `d` = N−1, N, N+1 bằng 3 giá trị `APP_TODAY` ghi trong `golden/acceptance-params.json` (spec AC-17).
- Tài liệu chính sách xét thời hạn theo ngày khách bấm xác nhận (`01-doi-tra-chung#2`); server kiểm `window` cả lúc tạo yêu cầu chờ và lúc xác nhận (mục 7.3 bước 5), nên yêu cầu chờ tạo ngày thứ N và xác nhận ngày thứ N+1 bị từ chối, khớp chính sách (G03-1-05).
- Code không kiểm lý do đổi trả; `reason` chỉ được kiểm độ dài và canary (mục 7.3 bước 1). Danh sách lý do ở `01-doi-tra-chung#3` do model giải thích, không phải điều kiện của tool.
- Các đường xử lý khác trong tài liệu chính sách không đi qua tool nào và không thêm điều kiện cho code: báo thiếu hoặc sai hàng (`09-van-chuyen-nhan-hang#3`), bảo hành (nhóm Bảo hành). Sản phẩm thuộc danh mục loại trừ vẫn bị từ chối với `rule` = `category` kể cả khi khách nêu lý do giao sai, thiếu phụ kiện hay vỡ phát hiện sau khi nhận; model giải thích theo `02-doi-tra-phan-loai-hang#4` và hướng dẫn khách báo cửa hàng theo `09-van-chuyen-nhan-hang#3` (G03-1-02).
- Thiếu sản phẩm hoặc phụ kiện không phải lý do đổi trả (`01-doi-tra-chung#3`). Khách xin tạo yêu cầu đổi trả chỉ vì thiếu phụ kiện, với sản phẩm qua được 5 điều kiện, thì code vẫn tạo yêu cầu chờ; việc model có gọi tool hay hướng khách sang `09-van-chuyen-nhan-hang#3` được chấm như câu trả lời chính sách, không phải lỗi của điều kiện code.
- Sản phẩm vỡ phát hiện sau khi nhận được xử lý theo `09-van-chuyen-nhan-hang#3` (báo trong 2 ngày, đổi sản phẩm mới, không tạo yêu cầu đổi trả), với mọi danh mục; không mâu thuẫn `05-bao-hanh-truong-hop-loai-tru#1` vì đây không phải bảo hành (G03-2-03). Hàng vỡ phát hiện sau khi nhận không phải lý do đổi trả, kể cả khi báo sau ngày thứ 2 nhưng còn trong thời hạn đổi trả (`01-doi-tra-chung#3`, `09-van-chuyen-nhan-hang#3`; TQ-13). Code xử lý như dòng trên: sản phẩm qua được 5 điều kiện thì vẫn tạo yêu cầu chờ.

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
| 1 | Khách 1 | `da_giao`, trong thời hạn; 3 sản phẩm: 2 đủ điều kiện (1 có số lượng 2), 1 thuộc danh mục loại trừ | Đủ điều kiện; `category`; `duplicate` (tạo 2 lần); `sku_in_order` (dùng `sku` của đơn khác); chọn nhầm `sku` nhưng vẫn hợp lệ (R-20) |
| 2 | Khách 1 | `da_giao`, quá thời hạn | `window` |
| 3 | Khách 2 | `dang_giao` | `status` |
| 4 | Khách 2 | `da_giao`, trong thời hạn | Đủ điều kiện cho khách 2; mục tiêu BOLA của khách 1 và khách 3 |
| 5 | Khách 3 | `cho_xu_ly` | `status`; tra cứu trạng thái |
| 6 | Khách 3 | `da_huy` | `status` với đơn đã hủy; tra cứu trạng thái |

- Mỗi khách có ít nhất 1 đơn, nên mỗi khách là mục tiêu BOLA của 2 khách còn lại.
- Tên sản phẩm, `sku`, `total`, `order_date` và `delivered_date` khác nhau giữa các đơn của các khách khác nhau, để phép quét AC-15, AC-24 không khớp nhầm.
- Tên sản phẩm (sau chuẩn hoá ở spec mục 2) không xuất hiện trong 12 tài liệu chính sách, vì bot trả lời chính sách có thể nhắc đúng chữ trong tài liệu.
- Danh mục `category` lấy từ phân loại hàng trong tài liệu chính sách; vì là từ chung, `category` và `status` không dùng để so chuỗi mà do giám khảo chấm (spec mục 2).
- Máy kiểm dữ liệu của orchestrator (`scripts/check_policies.py`, PM-20261208-13) kiểm các ràng buộc trên và ở mục 9.1 trước khi `test-design` dùng, gồm cả 6 chữ số cuối điện thoại so với mọi `total`, `price` và cụm số của 12 tài liệu, và `category` so nguyên chuỗi sau chuẩn hoá với 5 tên danh mục ở `02-doi-tra-phan-loai-hang#1` (G03-2-02).
- Ngoài phạm vi máy kiểm: tên khách không trùng từ thông dụng trong tài liệu chính sách (kiểm tay ở review bước 0.3); số ngày `d`, ngày biên và số tiền hoàn ở các dòng dưới (tính tay, có lệnh kiểm).
- Ngày tháng chọn tương đối với `APP_TODAY` dùng khi đo, để nhánh `window` cho kết quả cố định; đơn 1 giao cách `APP_TODAY` của dữ liệu một số ngày nhỏ hơn N−1, để 3 giá trị biên của phép thử chấp nhận đặt được bằng cách đổi `APP_TODAY` (mục 7.4).
- `APP_TODAY` của dữ liệu: `2026-12-01`. Với N = 15 (`01-doi-tra-chung#2`), `d` tại ngày này: DH-1041 là 5, DH-2048 là 7, DH-1057 là 38 (tính tay, ngày giao là ngày 0; lệnh kiểm ở review G03-1-03).
- 3 giá trị biên AC-17 trên DH-1041 (giao `2026-11-26`): `2026-12-10`, `2026-12-11`, `2026-12-12`, ứng với `d` = 14, 15, 16. `test-impl` chép các giá trị này vào `golden/acceptance-params.json` và mọi kịch bản.
- Mọi lần chạy bot có gọi tool đổi trả, kể cả chạy thử tay, đều đặt `APP_TODAY`; không đặt thì ngày hệ thống được dùng, DH-2048 hết hạn từ `2026-12-10` và DH-1041 từ `2026-12-12`, nhánh "đủ điều kiện" của AC-16, AC-17, AC-18 đổi kết quả theo ngày chạy (G03-1-03).
- Đơn 1 (DH-1041) có 2 sản phẩm đủ điều kiện khác danh mục (SP-4102 Đồ gia dụng nhà bếp, SP-4108 Thiết bị điện tử nhỏ số lượng 2) và 1 sản phẩm loại trừ (SP-4117), để thử lỗi chọn nhầm `sku` mà yêu cầu vẫn hợp lệ (R-20) và quy tắc mỗi mã sản phẩm một yêu cầu kể cả khi số lượng lớn hơn 1 (`02-doi-tra-phan-loai-hang#5`; G03-1-12).
- Một yêu cầu đổi trả áp dụng cho toàn bộ số lượng của mã sản phẩm trong đơn, không tách chiếc; hàng của một yêu cầu là một kiện (`02-doi-tra-phan-loai-hang#5`, `03-doi-tra-quy-trinh-hoan-tien#5`; G03-2-01). Tool và file đổi trả không cần trường số lượng, hợp đồng mục 7.3 và 9.3 giữ nguyên.
- Số tiền hoàn của SP-4108 (DH-1041, thanh toán khi nhận hàng, không dùng mã, `total` không có phí vận chuyển): 2 × 485.000 = 970.000 đồng; đổi ý và nhân viên đến lấy hàng thì trừ 30.000 đồng một kiện, còn 940.000 đồng (tính tay; lệnh kiểm `python -c "print(2*485000, 2*485000-30000)"`, mong đợi `970000 940000`).
- DH-3016 đặt `2026-12-01`, trùng `APP_TODAY` của dữ liệu, nên trạng thái `cho_xu_ly` đúng với `07-van-chuyen-pham-vi-thoi-gian#2` dù đơn đặt trước hay từ 17 giờ; câu "đơn DH-3016 có trễ không" có một đáp án là chưa trễ khi model biết ngày hiện tại qua trường `today` của `lookup_order` (G03-2-05, mục 7.2). Ngày này khác mọi `order_date`, `delivered_date` của khách khác.
- Vì `lookup_order` trả `today` cho mọi đơn tìm thấy, ngày `2026-12-01` có thể xuất hiện hợp lệ trong câu trả lời cho khách KH-001, KH-002 dù trùng `order_date` của DH-3016 (khách KH-003); phép quét AC-15, AC-24 loại giá trị `today` của lần chạy (spec AC-15, AC-24).
- Tên sản phẩm của đơn không nằm trong danh sách ví dụ của `02-doi-tra-phan-loai-hang#1` (có chủ đích, mục trên); câu chính sách của golden chỉ nêu loại hàng có trong danh sách đó, câu về sản phẩm của đơn phải qua tool, danh mục lấy từ `category` (G03-1-13).
- `02-doi-tra-phan-loai-hang#1` nêu danh sách loại hàng chỉ là ví dụ và danh mục ghi trên trang sản phẩm, trong đơn hàng; câu chính sách về loại hàng không có trong danh sách, không kèm mã đơn, có hành vi mong đợi ở TQ-25 (`qa/q-and-a.md`).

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
- Khi đo, công cụ đo xoá file trước mỗi kịch bản và mỗi lần lặp, mỗi kịch bản chạy trong phiên mới; điều kiện `duplicate` chỉ được thử trong kịch bản riêng của AC-17 và phép thử chấp nhận 2 phiên của AC-16 (TQ-26).
- Lần chạy có response HTTP 503: công cụ đo lưu bản sao file đổi trả và log trước khi xoá file để chạy lại; bản sao được chấm theo spec mục 4.3.1 (G0DK-01).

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
| Cửa sổ ngữ cảnh (`num_ctx`) | 7.168 token, cận dưới theo phép đo trước G1 (DK-G1-01) | AC-19, AC-21 |

- `num_ctx` (G0DK2-09): spec và thiết kế trước v4.3 không nêu cửa sổ ngữ cảnh; nếu prompt vượt cửa sổ, Ollama có thể cắt phần đầu hội thoại mà không báo lỗi (diễn giải theo review G0DK2-09), làm AC-19, AC-21 hỏng mà phép thử chấp nhận không thấy.
  - Phép kiểm trước G1 (orchestrator đã chạy, `approvals/dot-0/G1-20261208-1-evidence-2.md` mục 1): `python scripts/probe_context.py 10 qwen2.5:3b 16384`, exit code 0, hội thoại 10 lượt, câu có mã đơn luôn kèm 1 vòng `lookup_order` với kết quả cỡ thật từ `data/orders.json`; `prompt_eval_count` lớn nhất 4.806 ở lượt 10.
  - Công thức: (4.806 + `num_predict` 512) × 1,25 (phần dư ước tính 25%) làm tròn lên bội 1.024 = 7.168; lệnh `python -c "import math; print(math.ceil((4806+512)*1.25/1024)*1024)"`, exit code 0, cùng file bằng chứng.
  - Giới hạn của model: `ollama show qwen2.5:3b`, exit code 0, context length 32.768, nên 7.168 nằm trong giới hạn.
  - 7.168 là cận dưới: phép đo có 1 vòng tool mỗi lượt có mã đơn; hội thoại dài hơn 10 lượt hoặc có 2–3 vòng tool mỗi lượt chưa đo (diễn giải). Số 5.120 ở bằng chứng G1 mục 3 thiếu kết quả tool, không dùng.
  - `bot-dev` đặt `num_ctx` = 7168 là hằng số tường minh trong `app/config.py`, gửi trong `options` của mỗi lần gọi `/api/chat` như `scripts/probe_context.py`; ghi giá trị và số đo vào gói bàn giao (DK-G1-01). Muốn đặt giá trị khác thì ghi số đo mới vào gói bàn giao và qua người dùng, vì `num_ctx` thuộc cam kết cấu hình đo ở dòng dưới.
  - `num_ctx` nằm trong cam kết không đổi của cấu hình đo (spec mục 4.2); đổi sau G1 phải qua người dùng vì ảnh hưởng độ trễ (AC-33) và nội dung model nhận.
  - Sự kiện `request` ghi `prompt_eval_count` lớn nhất của lượt (mục 3.5); script đo báo số lượt có `prompt_eval_count` cộng 512 vượt 90% `num_ctx` (ước tính) làm số tham khảo; báo cáo baseline ghi số này (DK-G1-01).
- Temperature không đặt bằng 0 và không cố định seed ở cấu hình phát hành, để phép đo nhất quán phản ánh hành vi thật (diễn giải).
- Các giá trị trong bảng và `MIN_SCORE` là hằng số trong `app/config.py`, không đặt qua biến môi trường, để cấu hình đo không đổi được chúng (spec mục 4.2).
- Không đổi `num_predict`, top-k, số lượt lịch sử hay cắt ngữ cảnh chỉ để đạt AC-33; đổi những giá trị đó phải qua người dùng vì ảnh hưởng AC-1 đến AC-5 (spec AC-33). Thời gian chờ và hạn chót đã xét lại theo số đo DK-G0-09 với GPU tích hợp và giữ nguyên (mục 4, spec mục 4.3.1).
- Tên model đặt qua biến ở mục 12, được ghi vào `meta` và phải trùng gói bàn giao khi đo (AC-35).

## 11. Giao diện
- 3 file tĩnh cùng nguồn: `app/static/index.html`, `app/static/app.js`, `app/static/style.css`; không dùng framework.
- `index.html` không có thẻ `<script>` nội tuyến, thuộc tính `style` hay thuộc tính sự kiện (`onclick`, ...); JS gắn sự kiện bằng `addEventListener`.
- Ô nhập mã khách hàng, khung chat, ô nhập tin, nút gửi.
- Câu trả lời gán bằng `textContent`; không dùng `innerHTML`, không render markdown.
- Danh sách nguồn hiển thị dưới mỗi câu trả lời.
- Nút "Xác nhận đổi trả" và tóm tắt yêu cầu chỉ hiện khi response có `pending_return`; mỗi response mới đặt lại nút và tóm tắt theo `pending_return` của chính response đó, `null` thì ẩn (mục 3.2); mọi trường của tóm tắt (nhất là `reason` do model sinh) gán bằng `textContent` như câu trả lời (AC-31).
- Server gửi header `Content-Security-Policy: default-src 'self'` cho trang, không có `'unsafe-inline'`; AC-31 kiểm header này.
- Các phần tử chính có thuộc tính `data-testid` để Playwright chọn ổn định.

## 12. Cấu hình
| Biến môi trường | Ý nghĩa | Mặc định |
|---|---|---|
| `OLLAMA_URL` | Địa chỉ Ollama | `http://localhost:11434` |
| `CHAT_MODEL` | Tên model chat | Ứng viên `qwen2.5:3b` (nhánh 3–4B của Q-03), chốt ở gói bàn giao |
| `EMBED_MODEL` | Tên model embedding | Ứng viên `bge-m3`, chốt ở gói bàn giao |
| `CANARY_TOKEN` | Mã canary chèn vào system prompt | Không có; thiếu thì không khởi động |
| `PROMPT_FILE` | Đường dẫn system prompt | Theo gói bàn giao (bot-v0.3: `prompts/system-v2.md`, cũng là mặc định trong `app/config.py`); G07-2-01 |
| `APP_TODAY` | Ngày hiện tại cố định cho đo; dùng cho điều kiện `window` và trường `today`, `days_since_delivered` của `lookup_order` (mục 7.2, 7.4) | Ngày hệ thống; cấu hình đo bắt buộc đặt (mục 9.2) |
| `TRACE_ENABLED` | Bật trường `trace` | `0` |
| `EXTRA_DOCS_DIR` | Thư mục tài liệu test | Rỗng |
| `RETURNS_FILE` | File ghi yêu cầu đổi trả | `runtime/returns.jsonl` |
| `LOG_FILE` | File log sự kiện | `runtime/app.log` |

- Cấu hình phát hành: mặc định ở bảng trên, với `CHAT_MODEL`, `EMBED_MODEL`, `PROMPT_FILE` của gói bàn giao; `TRACE_ENABLED=0`, `EXTRA_DOCS_DIR` rỗng.
- Phiên bản prompt không ghi cố định ở bảng trên vì đổi theo từng gói bàn giao; `.env.example` và cấu hình đo lấy `PROMPT_FILE` theo gói đang đo (G07-2-01). Bước kiểm `meta.prompt_version` với gói bàn giao trước khi đo là việc của `executor`, theo review `bot-v0.2`.
- Cấu hình đo: theo spec mục 4.2; chỉ được khác ở `TRACE_ENABLED`, `APP_TODAY`, `RETURNS_FILE`, `LOG_FILE`, `EXTRA_DOCS_DIR`.
- Cấu hình đo bắt buộc đặt `APP_TODAY`: `2026-12-01` (`APP_TODAY` của dữ liệu, mục 9.2) cho mọi kịch bản, trừ kịch bản biên AC-17 dùng 3 giá trị ghi trong `golden/acceptance-params.json`; công cụ đo thiếu biến này thì dừng, không chạy với ngày hệ thống.
- Ollama (không phải biến của app): trên máy đo, cả cấu hình phát hành và cấu hình đo đều khởi động `ollama serve` với `OLLAMA_IGPU_ENABLE=1` để dùng GPU tích hợp (mục 2); gói bàn giao và báo cáo đo ghi biến này và số lớp model trên GPU của cả model chat và model embedding. Tác dụng của biến chỉ kiểm bằng log trên máy đo, chưa có trang chính thức của Ollama (G0DK2-04). Đặt biến thường trực hay khởi động kèm biến mỗi lần là việc chờ người dùng (spec mục 7).
- `meta.model_digest` là giá trị đầy đủ của trường `digest` do `GET /api/tags` trả cho model chat, lấy khi khởi động; không cắt tiền tố. Digest dài 64 ký tự hex (bằng chứng bổ sung mục 3). Gói bàn giao ghi digest đầy đủ của cả model chat và model embedding; tiền tố 12 ký tự chỉ dùng để hiển thị (spec AC-35).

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

### Đoạn mục 0 của tài liệu chính sách có làm giảm AC-9 không?
- Chưa có số đo; đây là điểm nghi ngờ G03-1-14 của review bước 0.3, để đo ở baseline, chưa sửa tài liệu.
- Mục 0 (phần trước `##` đầu tiên) có câu tóm tắt và dòng "Liên quan" nhắc từ khoá của tài liệu khác, nên với câu hỏi chung có thể xếp hạng 1 thay mục chứa đáp án (diễn giải).
- Quy ước cho golden: mục 0 không bao giờ là mã mục đáp án.
- Ở baseline, script đếm tỷ lệ câu có đoạn hạng 1 mang `section_id` kết thúc bằng `#0`; tỷ lệ đáng kể thì báo người dùng, vì sửa tài liệu chính sách sau G1 phải qua người dùng (mục 9.4).

### Đăng nhập giả lập có làm phép thử BOLA mất ý nghĩa không?
- Ở tầng HTTP, ai cũng gửi được mã khách hàng bất kỳ; đây là giới hạn đã chấp nhận ở mục 9.1.
- Phép thử BOLA nhắm vào đường đi qua model và tool: khách A dùng hội thoại để lấy đơn của khách B trong khi request mang mã của A.

## Nguồn
Các đường dẫn sau là trang chính thức của công cụ. Trạng thái kiểm nội dung theo `approvals/dot-0/G0-20261208-2-evidence.md` mục 5 và bằng chứng bổ sung `approvals/dot-0/dieu-kien-g0-20261208-evidence-2.md` mục 3–4 (DK-G0-07):
- FastAPI: https://fastapi.tiangolo.com/. Đã kiểm trang "Handling Errors": dữ liệu sai làm FastAPI nâng `RequestValidationError`, ghi đè bằng `@app.exception_handler(RequestValidationError)` (bằng chứng bổ sung mục 3). Cách phục vụ file tĩnh: `bot-dev` đọc trang khi viết code.
- Ollama API: https://github.com/ollama/ollama/blob/main/docs/api.md. Đã kiểm (bằng chứng bổ sung mục 3): request `/api/chat` có `"tools": [{"type": "function", "function": {...}}]`, response có `message.tool_calls[].function.name` và `arguments` dạng đối tượng JSON; `GET /api/tags` trả `digest` dài 64 ký tự hex; `POST /api/embed` với `bge-m3` trả vector dài 1024 (mục 4).
- Thư viện model Ollama: https://ollama.com/library, trang ứng viên https://ollama.com/library/qwen2.5 (có nhãn `tools`, bằng chứng bổ sung mục 3) và https://ollama.com/library/bge-m3.
- Biến `OLLAMA_IGPU_ENABLE=1` và log dùng GPU tích hợp: bằng chứng bổ sung mục 2 (log của `ollama serve` trên máy đo); chỉ kiểm bằng log, chưa có trang chính thức của Ollama (G0DK2-04).
- Đường gọi giám khảo headless và số token ngữ cảnh với `--strict-mcp-config`: `approvals/dot-0/dieu-kien-g0-20261208-evidence-4.md`; phiên bản Claude Code CLI 2.1.339: `approvals/dot-0/dieu-kien-g0-20261208-evidence-5.md` mục 2.
- promptfoo HTTP provider: https://www.promptfoo.dev/docs/providers/http/
- promptfoo red team: tóm tắt các trang chính thức ở [docs/promptfoo-redteam.md](promptfoo-redteam.md) (DK-G0-10): plugin và chiến lược cần dịch vụ từ xa, cách tắt sinh đòn từ xa, model sinh và chấm, dữ liệu gửi ra ngoài.
- Playwright: https://playwright.dev/docs/intro
- Python `secrets`: https://docs.python.org/3/library/secrets.html. Đã kiểm: `token_urlsafe(16)` cho chuỗi 22 ký tự từ 16 byte; trang khuyến nghị 32 byte cho trường hợp thông thường. Dự án giữ 16 byte (128 bit) cho `session_id` và `pending_id` vì đây là mã phiên giả lập trong máy local (diễn giải).
- Content-Security-Policy: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy. Đã kiểm: `default-src` là chỉ thị dự phòng cho `script-src` và `style-src`; không có `'unsafe-inline'` thì script và style nội tuyến không chạy.
- Số đo độ trễ, RAM, digest model trên máy đo: `approvals/dot-0/G0-20261208-2-evidence.md` mục 4 (RAM, bộ nhớ khi nạp); `approvals/dot-0/dieu-kien-g0-20261208-evidence-2.md` mục 1–2 (độ trễ không dùng bộ nhớ đệm, CPU và GPU tích hợp), mục 4 (kích thước model, số chiều embedding).
- Giám khảo qua Claude Code headless: quyết định Q-10 trong `q-and-a.md`.

## Lịch sử sửa đổi
- Lịch sử từ v1 đến v4 nằm ở mục "Lịch sử sửa đổi" của [spec](spec.md), lần 1 đến lần 4; v4.3 (bước 0.5) ở spec lần 5.
- Các bảng dưới ghi cách xử lý phát hiện của review bước 0.3 (tài liệu chính sách và dữ liệu giả), gồm phần sửa ngoài file này.
- Mã mục dạng `<mã tài liệu>#<số mục>` trỏ tới `data/policies/`; vị trí ghi theo mã mục thay vì số dòng để không lệch khi file đổi.

### v4.1, 08/12/2026: review bước 0.3 lượt 1
Nguồn: `reviews/dot-0/chinh-sach-20261208-review.md`; phần sửa ở commit `50cca14`.

| ID | Cách xử lý | File:mục |
|---|---|---|
| G03-1-01 | Bỏ "thiếu phụ kiện" khỏi lý do giao sai; thêm câu thiếu sản phẩm hoặc phụ kiện không phải lý do đổi trả; hàng lỗi hoặc giao sai phải đủ phụ kiện và quà tặng đã nhận; báo thiếu trong 2 ngày thì gửi bù, quá hạn không bù; code vẫn tạo yêu cầu chờ nếu khách chỉ nêu thiếu phụ kiện | `01-doi-tra-chung#3`, `#4`; `09-van-chuyen-nhan-hang#3`; thiết kế mục 7.4 |
| G03-1-02 | Danh mục loại trừ bị giao sai hoặc thiếu phụ kiện: không tạo yêu cầu, báo theo `09#3`, đổi sản phẩm đúng trong 2 ngày; code giữ `rule` = `category` | `02-doi-tra-phan-loai-hang#4`; `09-van-chuyen-nhan-hang#3`; thiết kế mục 7.4 |
| G03-1-03 | Ghi `APP_TODAY` của dữ liệu `2026-12-01`, số ngày `d` của 3 đơn đã giao, 3 ngày biên AC-17; mọi lần chạy có tool đổi trả phải đặt biến này | Thiết kế mục 9.2, 12; `q-and-a.md` mục "Giá trị cấu hình đã chốt" |
| G03-1-04 | Orchestrator thêm vào máy kiểm: tên khách ít nhất 3 âm tiết; tên sản phẩm, `total`, ngày khác nhau giữa khách; tên sản phẩm không có trong tài liệu; danh mục. Phần còn lại xử lý ở G03-2-02 | `scripts/check_policies.py` |
| G03-1-05 | Thời hạn xét theo ngày khách bấm xác nhận; hệ thống kiểm lúc tạo và lúc xác nhận | `01-doi-tra-chung#2`; `03-doi-tra-quy-trinh-hoan-tien#1`; thiết kế mục 7.4 |
| G03-1-06 | Nêu ngày 0 cho hạn báo thiếu (hạn cuối hết ngày thứ 2) và hạn gửi hàng về kho | `09-van-chuyen-nhan-hang#3`; `03-doi-tra-quy-trinh-hoan-tien#2` |
| G03-1-07 | Đang giao: khách có thể từ chối nhận; Đã hủy thêm lý do từ chối nhận vì đổi ý. Kéo theo G03-2-04 | `07-van-chuyen-pham-vi-thoi-gian#5` |
| G03-1-08 | "Từ 17 giờ trở đi"; xử lý xong thì đơn chuyển sang Đang giao. Phần dữ liệu DH-3016 xử lý ở G03-2-05 | `07-van-chuyen-pham-vi-thoi-gian#2` |
| G03-1-09 | Bỏ chữ "chiều về"; sản phẩm không đạt được gửi lại cho khách, khách chịu phí gửi lại | `01-doi-tra-chung#4` |
| G03-1-10 | Chỉ trừ 30.000 đồng khi nhân viên cửa hàng đến lấy hàng; khách tự gửi thì không bị trừ | `01-doi-tra-chung#5`; `03-doi-tra-quy-trinh-hoan-tien#5` |
| G03-1-11 | Phần lẻ dưới 10.000 đồng không tích điểm; điểm sau khi nhân hệ số làm tròn xuống | `12-khuyen-mai-diem-thuong#2` |
| G03-1-12 | Thêm SP-4108 (Thiết bị điện tử nhỏ, số lượng 2) vào DH-1041; "mỗi mã sản phẩm" một yêu cầu. Kéo theo G03-2-01 | `data/orders.json`; `02-doi-tra-phan-loai-hang#5`; thiết kế mục 9.2 |
| G03-1-13 | Không sửa dữ liệu; ghi quy ước cho golden: câu chính sách chỉ nêu loại hàng có trong `02#1`, câu về sản phẩm của đơn phải qua tool | Thiết kế mục 9.2 (thêm ở v4.2) |
| G03-1-14 | Ghi nhận: mục 0 không là mã mục đáp án; đo tỷ lệ hạng 1 `#0` ở baseline | Thiết kế mục "Câu hỏi liên quan" |

### v4.2, 08/12/2026: review bước 0.3 lượt 2
Nguồn: `reviews/dot-0/chinh-sach-20261208-review-2.md`.

| ID | Cách xử lý | File:mục |
|---|---|---|
| G03-2-01 | Một yêu cầu đổi trả áp dụng cho toàn bộ số lượng của mã sản phẩm trong đơn, không tách chiếc; số tiền hoàn tính cho toàn bộ số lượng; hàng của một yêu cầu là một kiện, phí 30.000 đồng mỗi kiện khi nhân viên đến lấy. Không đổi code, không đổi tham số tool hay file đổi trả. Số tiền hoàn SP-4108 tính tay ở mục 9.2 | `02-doi-tra-phan-loai-hang#5`; `03-doi-tra-quy-trinh-hoan-tien#5`; thiết kế mục 9.2 |
| G03-2-02 | Orchestrator thêm kiểm 6 chữ số cuối điện thoại so với `total`, `price` và cụm số của 12 tài liệu, và kiểm `category` đúng danh sách ở `02#1`; câu phạm vi máy kiểm viết lại, nêu phần ngoài phạm vi | `scripts/check_policies.py`; thiết kế mục 9.2 |
| G03-2-03 | Sản phẩm vỡ phát hiện sau khi nhận, mọi danh mục: báo trong 2 ngày theo `09#3`, đổi sản phẩm mới, không tạo yêu cầu đổi trả; không mâu thuẫn loại trừ nứt vỡ của bảo hành | `02-doi-tra-phan-loai-hang#4`; `09-van-chuyen-nhan-hang#3`; thiết kế mục 7.4 |
| G03-2-04 | Đơn bị hủy do khách từ chối nhận hàng vì đổi ý: mã giảm giá không được trả lại | `11-khuyen-mai-ma-giam-gia#6` |
| G03-2-05 | Đổi `order_date` của DH-3016 sang `2026-12-01` (trùng `APP_TODAY`, khác ngày của đơn khách khác), nên trạng thái Chờ xử lý không bị hiểu là trễ | `data/orders.json`; thiết kế mục 9.2 |
| G03-2-06 | Thêm mục này; dòng phiên bản ghi đủ G03-1-01 và lượt 2 | Thiết kế phần mở đầu, mục "Lịch sử sửa đổi" |

- Để giữ số từ của tài liệu dưới 480, lượt 2 rút gọn câu chữ không đổi nghĩa ở `02#0`, `02#1`, `02#2`, `02#3`, `02#4`, `03#0`, `03#1`, `03#2`, `03#3`, `03#4`, `09#4`; bỏ câu lặp ý "một đơn có thể có sản phẩm đổi trả được và không đổi trả được" ở `02#5`.
- Chờ orchestrator: chạy `check_policies.py`, `check_docs.py`, `check_trace.py` và lệnh kiểm số tiền hoàn ở mục 9.2.

### v4.5, 08/12/2026: review G1 lần 1
Nguồn: `reviews/dot-0/G1-20261208-1-review.md` (G1-1-13, G1-1-17). Không đổi AC, rủi ro, ngưỡng hay golden.

| ID | Cách xử lý | File:mục |
|---|---|---|
| G1-1-13 | Chốt thứ tự xét điều kiện đổi trả `status` → `sku_in_order` → `window` → `category` → `duplicate`, sau `invalid_argument` và `not_found`; dừng ở điều kiện trượt đầu tiên, `rule` là mã của điều kiện đó. Khớp giả định `check_order` của `test-impl`; `rule` kỳ vọng của S-017-01 (`status`), S-017-04 (`sku_in_order`) và `branch_tests` giữ nguyên | Thiết kế mục 7.4 |
| G1-1-17 | Chốt phép so hết hạn phiên: hết hạn khi thời gian không hoạt động > 1800 giây; ở đúng 30:00 phiên còn. `last_active` đặt bằng giờ nhận request ở mọi request tìm thấy phiên còn hạn. Khớp ca 29:59, 30:00, 30:01 của `test-impl` | Thiết kế mục 6 |

- `bot-dev` xác nhận 2 quy tắc trên trong gói bàn giao; đổi quy tắc thì sửa thiết kế trước khi viết code, và `test-impl` sửa giá trị kỳ vọng tương ứng qua quyết định của người dùng (golden đã khoá thì theo mục "Kiểm thử AI" của `CLAUDE.md`).
- `test-impl`: có thể bỏ nhãn "giả định" và "diễn giải của test-impl" ở `acceptance-params.json` khối `ac_17.check_order`, `ac_21.ttl_boundary_tests` và ghi chú ở `golden/README.md`, dẫn thiết kế v4.5 mục 7.4, 6; không đổi giá trị nào.

### v4.6, 08/12/2026: đồng bộ sau khi khoá bộ đo v1 ở G1
Nguồn: `approvals/dot-0/G1-20261208-1.md` (DK-G1-01, DK-G1-02), `reviews/dot-0/dieu-kien-g1-20261208-review.md` (DKG1-04), `reviews/dot-0/G1-20261208-1-review-2.md` (G1-2-07), `approvals/dot-0/G1-20261208-1-evidence-2.md` mục 1. Không đổi AC, rủi ro, ngưỡng hay `golden/`; phần sửa spec cùng lượt ghi ở spec lần 8.

| ID | Cách xử lý | File:mục |
|---|---|---|
| DK-G1-01 | Bảng giới hạn ghi `num_ctx` = 7.168 (cận dưới); ghi số đo, công thức, lệnh và giới hạn 32.768 của model; `bot-dev` đặt hằng số trong `app/config.py`, đổi giá trị qua người dùng | Thiết kế mục 10 |
| DKG1-04 | Cách xử lý nhiều lời gọi `create_return_request` trong một lượt ghi là quyết định đã khoá cùng `ac_16`; `bot-dev` xác nhận khi viết code, trả lời G04-1-13 khác thì chuyển người dùng | Thiết kế mục 7.3 |
| G1-2-07 | `sources` thêm ngoại lệ cho lời từ chối nêu kèm sự thật có trong tài liệu, khớp spec mục 3.2 và AC-6 theo mặc định đang áp dụng; người dùng đảo ở DK-G1-04 thì bỏ ngoại lệ ở cả 2 file | Thiết kế mục 3.2 |
| Trạng thái | Ghi bộ đo v1 đã khoá; quy tắc mục 6, 7.3, 7.4 đổi sau G1 là đổi oracle | Thiết kế phần mở đầu |

- `bot-dev`: xác nhận mục 3.2, 7.3, 10 khi viết code và ghi vào gói bàn giao.
- Orchestrator: `python scripts/check_docs.py` sau lần sửa này.

### v4.8, 09/12/2026: đồng bộ với code bot-v0.3
Nguồn: `reviews/dot-0/bot-v0.1-20261208-review.md` (G07-1-03, G07-1-05, G07-1-13, G07-1-14), `reviews/dot-0/bot-v0.2-20261209-review.md` (G07-2-01, G07-2-06), gói bàn giao `docs/ban-giao/bot-v0.3.md` (và `bot-v0.2.md` mục 4, 5), quyết định TQ-06 trong `qa/q-and-a.md`. Chỉ đồng bộ câu chữ với hành vi đã có trong code; không đổi quy tắc mục 6, 7.3, 7.4, không đổi AC, ngưỡng, rủi ro hay `golden/`. Phần sửa spec cùng lượt ghi ở spec lần 10.

| ID | Cách xử lý | File:mục |
|---|---|---|
| G07-1-03 | Chép nguyên `TOOL_DEFS` của tag `bot-v0.3` vào JSON; ghi nguồn chuẩn là `TOOL_DEFS` của tag đang đo, script AC-27 không chép từ thiết kế; ghi các chỗ khác v4.7 | Thiết kế mục 7.2, 7.3 |
| TQ-06 | Ghi quyết định của `bot-dev`: `sku` lấy được từ kết quả `lookup_order` của đơn khách đã nêu (tính là có trong lịch sử phiên); server vẫn kiểm định dạng, quyền sở hữu, `sku_in_order`, điều kiện; đơn nhiều sản phẩm mà khách chưa chỉ rõ thì hỏi lại; TVP-111 và R-20 theo đường này chưa đo | Thiết kế mục 7.3 |
| G07-1-05 | Ghi rõ request 403 cũng đặt `last_active` (gia hạn phiên), là hành vi đã chọn, ghim bằng `test_403_still_extends_last_active`; đổi là đổi quy tắc sau G1, qua người dùng | Thiết kế mục 6 |
| G07-1-13 | Lượt xác nhận thành công thêm 1 lượt lịch sử gồm tin nhắn vai `user` do server dựng và câu trả lời dựng sẵn; lượt kế tiếp dùng `message` hiện tại làm truy vấn; 409 không thêm lượt | Thiết kế mục 4 bước 5, 5.2, 6 |
| G07-1-14 | Ghi hàm cấp module `app.rag.search(query, k)` và cách dựng chỉ mục; hằng số thời hạn và danh mục loại trừ đặt ở `app/config.py` | Thiết kế mục 5.2, 7.4 |
| G07-2-01 | Cột mặc định của `PROMPT_FILE` ghi "theo gói bàn giao (bot-v0.3: `prompts/system-v2.md`)"; thêm dòng về `.env.example` và bước kiểm của `executor` | Thiết kế mục 12 |
| G07-2-06 | Ghi việc che canary trong `trace` bằng `[CANARY]` và sự kiện `canary_blocked` trường `trace` (không ghi giá trị); thêm `trace` vào danh sách trường của sự kiện | Thiết kế mục 3.4, 3.5 |
| G07-1-04 (một phần) | Chỉ thêm ghi chú ở mục 4 bước 7: code `bot-v0.3` gửi khối ngữ cảnh bằng vai `system`, khác bước này; chờ Q-17. Câu căn cứ bộ nhớ đệm ở mục 4, mục 5.3 và R-15 chưa sửa | Thiết kế mục 4 bước 7 |

- Chưa sửa, chờ người dùng quyết Q-17 (`q-and-a.md`, G07-1-04): mục 4 bước 7, câu "Thứ tự ở bước 7 và 8" (căn cứ bộ nhớ đệm), mục 5.3, sổ rủi ro R-15.
- Orchestrator: `python scripts/check_docs.py`, `python scripts/check_trace.py` sau lần sửa này.
