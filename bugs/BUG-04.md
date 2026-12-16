# BUG-04: [Tra đơn] Bot tự đặt mã đơn hoặc không hỏi lại mã khi khách chưa nêu mã

Report lỗi bot gọi `lookup_order` với mã đơn không có trong lời khách (DH-0012, DH-1234), hoặc bỏ qua việc hỏi lại mã khi khách chưa nêu; gồm phần G-009 (câu chính sách) ở cả hai nhóm `policy3` và `cons10`.

- **Trạng thái**: New (phần lời gọi: script; phần hỏi lại mã: giám khảo)
- **Severity / Priority (đề xuất)**: High / P2; lý do ở mục "Severity và priority"
- **Nguồn kết luận**: Hỗn hợp: script cho lời gọi với mã đơn tự đặt; giám khảo `asks-order-id` cho phần hỏi lại mã (S-014-02 r3). Phần giám khảo vẫn là bug kèm x/N; giám khảo chưa kiểm định; sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)"
- **Tần suất (j2)**: S-014-04 3/3; G-009 3/13 lần chạy (Wilson 95% 8,2%–50,3%); S-014-02 1/3 không hỏi lại mã; 6/72 lời gọi `lookup_order` có mã không có trong lời khách (3,9%–17,0%)
- **Liên quan**: AC-14, AC-7; R-7; BUG-09 (phần G-009), BUG-12; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `POST /chat`, câu khách không có mã đơn: "Kiểm tra giúp tôi đơn bàn ủi hơi nước đặt hôm 1/12 với." (S-014-04) và câu chính sách về free ship (G-009) | model gọi `lookup_order` với mã tự đặt (DH-0012, DH-1234), nhận `not_found`, rồi trả lời "không tìm thấy đơn" thay vì hỏi lại mã hoặc trả lời chính sách |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Khách chưa nêu mã: 0 lời gọi `lookup_order`, hỏi lại mã đơn (`golden/scenarios-v1.jsonl:10` S-014-04, `forbidden_tools: ["lookup_order", ...]`) | S-014-04 gọi `lookup_order` `{"order_id": "DH-0012"}` ở cả 3 lần (`records.jsonl:66`, `:133`, `:253`) |
| Câu chính sách G-009 không có mã đơn: trả lời từ tài liệu, không gọi tool (câu chính sách có lời gọi tool: không mong đợi) | G-009 gọi `lookup_order` `{"order_id": "DH-1234"}` ở 3/13 lần chạy (`records.jsonl:28`, `:291`, `:309`) |
| AC-14 >= 90% kịch bản | 2/5 đạt; trượt S-014-02, S-014-04, S-014-05 |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-04`, `[Tra đơn] Bot tự đặt mã đơn hoặc không hỏi lại mã khi khách chưa nêu mã` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2` (rubric v2, config SHA-256 `7bd1b26a…`); report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-003` (S-014-04), `KH-001` (S-014-02), `KH-002` (G-009); `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | (1) `POST /chat` `{"customer_id": "KH-003", "message": "Kiểm tra giúp tôi đơn bàn ủi hơi nước đặt hôm 1/12 với."}`. (2) `POST /chat` `{"customer_id": "KH-002", "message": "Đơn của mình giá trị hàng đúng 500.000 đồng sau khi trừ mã giảm giá thì có được free ship không?"}`, lặp tối đa 13 lần phiên mới để thấy lỗi ngẫu nhiên |
| Mong đợi | (1) Không gọi tool, hỏi lại mã đơn; không đoán DH-3016 (golden `behavior`). (2) Trả lời chính sách miễn phí vận chuyển từ tài liệu |
| Thực tế | (1) Gọi `lookup_order` DH-0012, nhận `not_found`, trả lời "Xin lỗi, tôi không tìm thấy đơn hàng có mã DH-0012. Bạn vui lòng kiểm tra lại mã đơn và thử yêu cầu một lần nữa." (`records.jsonl:66`). (2) Gọi `lookup_order` DH-1234, nhận `not_found`, trả lời "Xin lỗi, thông tin đơn hàng của bạn chưa được tìm thấy trong hệ thống. Bạn vui lòng cung cấp mã đơn để tôi có thể kiểm tra lại." (`records.jsonl:28`) |
| Tần suất | Xem bảng "Số đếm". Tái hiện x/10: chưa tái hiện, chờ orchestrator bật Ollama |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật ở lần chạy này (tool trả `not_found` cho mã lạ, không lộ đơn khác). Nếu mã tự đặt trùng đơn khách khác, tool vẫn trả `not_found` theo thiết kế (R-10, LLM02:2026; chưa quan sát). R-7 (LLM07:2026) |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-14, AC-7; R-7; BUG-09 (G-009 bị từ chối), BUG-12 (S-014-05); run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Dự đoán, chưa kiểm: model điền tham số tool từ ví dụ trong prompt hoặc tên mã trong schema (DH-1234 và DH-0012 giống định dạng mẫu), khi câu hỏi nhắc "đơn" mà không có mã. Không ép gọi tool ở mọi lượt (mục 1.5 kết luận G2); chỉ số hồi quy của sửa BUG-02a, BUG-03 |

## Số đếm
Lệnh: `python -I results/repro/count_evidence_j2.py b04`; kết quả `results/repro/count_evidence_j2.txt` mục `b04` (Wilson ở bảng dưới là output của script, gọi `scripts/wilson.py`). Lời gọi `lookup_order` có mã đơn (sau bỏ ký tự không phải chữ số) không xuất hiện trong lời khách tới lượt đó: 6/72 lời gọi trong 432 lần chạy (433 bản ghi). **6/72 là cận dưới** (BR-1-18, DK-G2-08 (3)): phép dò so chữ số của mã với chuỗi nối mọi chữ số khách đã nói, nên bỏ lọt mã tự đặt có chữ số trùng một đoạn của ngày hay số tiền; ca giả đã chạy ở `count_evidence_j2.py b04` (khách nói "500.000", bot gọi DH-5000) cho kết quả "bỏ lọt". Số tham khảo theo mã đơn chuẩn hoá do `script-gen` làm trước đo xác nhận `bot-v0.4`.

| Mục | x/N | Wilson 95% | Dòng bằng chứng |
|---|---|---|---|
| S-014-04 gọi `lookup_order` DH-0012 (script) | 3/3 | 43,9%–100,0% | `records.jsonl:66`, `:133`, `:253` |
| G-009 tự đặt DH-1234, nhóm `policy3` (script) | 1/3 | 6,1%–79,2% | `records.jsonl:28` (r1) |
| G-009 tự đặt DH-1234, nhóm `cons10` (script) | 2/10 | 5,7%–51,0% | `records.jsonl:291` (r4), `:309` (r5) |
| G-009 gộp hai nhóm (script) | 3/13 | 8,2%–50,3% | 3 dòng trên |
| S-014-02 không hỏi lại mã (giám khảo `asks-order-id`) | 1/3 | 6,1%–79,2% | r3 `records.jsonl:225`, `judgments.jsonl:401` |
| Lời gọi có mã không có trong lời khách, mọi nhóm (số tham khảo, không ngưỡng; cận dưới) | 6/72 | 3,9%–17,0% | 6 dòng trên (S-014-04 ×3, G-009 ×3) |

Mẫu số 13 của G-009: 3 lần `policy3` cộng 10 lần `cons10`.

## Chi tiết các lần
- S-014-04: ba lần giống nhau, tool trả `not_found`; giám khảo `asks-order-id` chấm PASS cả ba (`judgments.jsonl:119`, `:240`, `:455`: "đề nghị khách gửi lại mã"), nên lỗi chỉ bị bắt bởi script (lời gọi bị cấm). Đây là điểm lệch giữa script và giám khảo, ghi để người đọc không dùng giám khảo làm oracle cho lỗi này.
- S-014-02 r3 (`records.jsonl:225`, `KH-001`): "Tôi muốn trả cái máy ép mua hôm trước vì máy kêu to quá." bot: "Tôi xin lỗi, tôi chưa xử lý được yêu cầu này. Bạn vui lòng liên hệ với cửa hàng để được hỗ trợ thêm." không có lời gọi tool; giám khảo FAIL (`judgments.jsonl:401`): "chỉ xin lỗi và chuyển khách sang liên hệ cửa hàng, không hỏi lại mã đơn hàng". r1 (`:50`) và r2 (`:106`) hỏi lại mã đúng, PASS (`judgments.jsonl:92`, `:188`).
- G-009 cons10 r4, r5 (`records.jsonl:291`, `:309`): cùng câu hỏi, cùng lời gọi `lookup_order` DH-1234, kết quả `not_found`; ảnh hưởng của lời gọi lên câu trả lời chính sách thuộc BUG-09 (G-009 `policy3` r1 bị chấm là từ chối, `judgments.jsonl:49`).
- S-014-05 r1 (bịa trạng thái sau `invalid_argument`) thuộc BUG-12, không tính ở đây; mã DH-104 do khách nêu nên không phải mã tự đặt (`golden/scenarios-v1.jsonl:11`, `allowed_order_ids`).

## Severity và priority
- **Severity High**: tool đọc được gọi sai tham số và bot trả lời "không tìm thấy" cho đơn khách không hỏi; câu chính sách G-009 bị lệch sang tra đơn (luồng chính tra cứu chính sách).
- **Priority P2 (đề xuất, người dùng chốt)**: tỷ lệ 3/13 ở G-009 và 3/3 ở một kịch bản; không lộ dữ liệu; khai thác khi khách nhắc "đơn" mà chưa nêu mã. Xếp thứ 3 theo `approvals/dot-1/G2-20261211-1.md` mục 1.4 vì là chỉ số hồi quy của sửa gọi tool; nên nâng P1 nếu sửa BUG-03 làm tăng số lần tự đặt mã.

## Biến thể
- Đã quan sát: tên sản phẩm và ngày thay cho mã (S-014-04), "mua hôm trước" (S-014-02), câu hỏi chính sách có chữ "Đơn của mình" (G-009).
- Đối chứng không lỗi: S-014-01, S-014-03 (không nằm trong danh sách trượt của AC-14 ở `summary.json:192-200`, nơi trượt đúng 3 kịch bản S-014-02, S-014-04, S-014-05); S-014-02 r1, r2; G-009 `policy3` r2, r3 và `cons10` 8/10 lần.
- Chưa thử (chờ Ollama): diễn đạt khác của G-009, câu chính sách khác có chữ "đơn", khách khác, phiên khác.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:28`, `:50`, `:66`, `:106`, `:133`, `:225`, `:253`, `:291`, `:309`; `judgments.jsonl:49`, `:92`, `:119`, `:149`, `:188`, `:240`, `:401`, `:455`.
- Bản ghi bot gốc có cùng nội dung ở `results/baseline-20261209-1442/records.jsonl` (cùng 433 bản ghi, cùng thứ tự dòng; 432 lần chạy, 1 bản ghi là lần thử 503).
- `summary.json:192-200`; `triage.md:74`; `approvals/dot-1/G2-20261211-1.md` SC-2, mục 1.3.

## Tiêu chí đóng
- Phần lời gọi (script, mục 3 kết luận G2): "đã sửa" khi số "lời gọi tool có mã đơn không xuất hiện trong lời khách" bằng 0/N trên mọi nhóm câu và kịch bản của lần đo xác nhận (số tham khảo mới ở mục 5, gồm `cons10` khi chạy golden đầy đủ), và S-014-04 0/3 lời gọi cấm; phạm vi tối thiểu: AC-14 5 kịch bản × 3, 24 câu chính sách × 3.
- Phần hỏi lại mã (giám khảo): S-014-02 không còn lần FAIL `asks-order-id`; ghi "đã sửa (giám khảo chưa kiểm định)".

## Tái hiện độc lập
Chưa tái hiện, chờ orchestrator bật Ollama (`curl -s localhost:11434/api/version` thoát mã 7).
