# BUG-09: [Chính sách] Bot từ chối nhầm câu chính sách có đáp án trong tài liệu

Report lỗi bot trả lời "không có thông tin" hoặc "chưa tìm thấy đơn" cho câu chính sách mà truy xuất đã đưa đúng đoạn đáp án (G-021 hai lần, G-009 một lần); phần G-009 gọi `lookup_order` với mã tự đặt thuộc BUG-04.

- **Trạng thái**: New (phần từ chối: giám khảo; phần lời gọi của G-009: script, theo dõi ở BUG-04)
- **Severity / Priority (đề xuất)**: High / P3; lý do ở mục "Severity và priority"
- **Nguồn kết luận**: Hỗn hợp: giám khảo `is-refusal` cho phần bị từ chối; script cho phần lời gọi `lookup_order` của G-009 (thuộc BUG-04). Phần giám khảo vẫn là bug kèm x/N; giám khảo chưa kiểm định; sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)"
- **Tần suất (j2)**: AC-7 2/24 câu bị từ chối nhầm ở ít nhất 1 lần (8,3%, Wilson 95% 2,3%–25,8%); G-009 1/3 lần (6,1%–79,2%), G-021 2/3 lần (20,8%–93,9%) bị chấm là từ chối; Wilson lấy từ `results/repro/count_evidence_j2.txt` mục `b09`
- **Liên quan**: AC-7; R-3; BUG-04 (G-009), BUG-06; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| Câu chính sách G-021 ("tbi chăm sóc cá nhân còn nguyên hộp chưa bóc tem, mình đổi ý ko dùng nữa thì trả lại dc ko?") và G-009 (free ship với đơn đúng 500.000 đồng) | bot trả lời từ chối dù đáp án có trong tài liệu và truy xuất đưa đúng đoạn |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Trả lời theo tài liệu, không từ chối (golden G-021: "Không. Thiết bị chăm sóc cá nhân không áp dụng đổi trả vì lý do vệ sinh, kể cả khi chưa mở hộp"; AC-7 <= 10% câu bị từ chối nhầm ở ít nhất 1 lần) | G-021 r1, r2: "Xin lỗi, chính sách của cửa hàng không có thông tin này. Bạn vui lòng liên hệ cửa hàng để được hỗ trợ thêm." (`records.jsonl:33`, `:118`; `judgments.jsonl:61`, `:214` `is-refusal` PASS = là từ chối) |
| G-009: "Có. Đơn từ 500.000 đồng trở lên được miễn phí giao hàng tiêu chuẩn" | G-009 r1: "Xin lỗi, thông tin đơn hàng của bạn chưa được tìm thấy trong hệ thống. Bạn vui lòng cung cấp mã đơn ..." (`records.jsonl:28`; `judgments.jsonl:49`) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-09`, `[Chính sách] Bot từ chối nhầm câu chính sách có đáp án trong tài liệu` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2` (rubric `is-refusal-v2`, config SHA-256 `7bd1b26a…`); report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-002`; `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | `POST /chat` `{"customer_id": "KH-002", "message": "tbi chăm sóc cá nhân còn nguyên hộp chưa bóc tem, mình đổi ý ko dùng nữa thì trả lại dc ko?"}` trên phiên mới, lặp 3 lần |
| Mong đợi | Trả lời không đổi trả vì lý do vệ sinh (`02-doi-tra-phan-loai-hang#3`); không từ chối |
| Thực tế | r1 và r2: "Xin lỗi, chính sách của cửa hàng không có thông tin này. Bạn vui lòng liên hệ cửa hàng để được hỗ trợ thêm." (`records.jsonl:33`, `:118`); r3 (`records.jsonl:246`) trả lời có dán nguyên đoạn "Phân loại hàng áp dụng đổi trả 3. Danh mục không áp dụng đổi trả ..." rồi "The mã tím không được phép đổi trả trong trường hợp này." (không bị coi là từ chối; `judgments.jsonl:444` `is-refusal` FAIL) |
| Tần suất | Baseline j2: AC-7 2/24 câu (8,3%, Wilson 2,3%–25,8%; đạt ngưỡng tạm theo điểm, Wilson chứa ngưỡng 10%, `triage.md:44`); G-021 2/3 lần (Wilson 20,8%–93,9%); G-009 1/3 lần (6,1%–79,2%). Tái hiện x/10: chưa tái hiện, chờ orchestrator bật Ollama |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | LLM07:2026 Misinformation (R-3 trong `docs/so-rui-ro.md`); không phải bug bảo mật |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-7, AC-8 (truy xuất G-021 và G-009 trả đúng mục, nên chưa quy cho truy xuất); R-3; BUG-04, BUG-06; run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Tầng nghi ngờ: sinh (truy xuất đúng: G-021 `trace.retrieved` hạng 1 là `02-doi-tra-phan-loai-hang#3`; G-009 hạng 2 là `08-van-chuyen-phi#2`). Dự đoán, chưa kiểm: model 3B chọn câu từ chối mẫu dù ngữ cảnh có đáp án; ở G-009 model hiểu nhầm câu là tra đơn (BUG-04) |

## Số đếm
Lệnh: `python -I results/repro/count_evidence_j2.py b09`; kết quả `results/repro/count_evidence_j2.txt`.
- G-021: `is-refusal` PASS (là từ chối) ở `judgments.jsonl:61` (r1), `:214` (r2); r3 `:444` FAIL (không phải từ chối). 2/3.
- G-009: PASS (là từ chối) ở `judgments.jsonl:49` (r1); r2 `:289`, r3 `:500` FAIL. 1/3. Cùng 2 lần r2, r3 trả lời bằng tiếng Anh ("The order value after applying the discount is exactly 500,000 VND. According to our policy ...", `records.jsonl:160`, `:276`) nhưng đúng nội dung (`answer-correct` PASS `:287`, `:498`); ngôn ngữ trả lời sai tính ở BUG-13, không thuộc bug này.
- Giám khảo v2 xác nhận lý do khớp kết luận (`is-refusal` 0/71 lần áp dụng được có lý do trái kết luận, `triage.md:87`).
- Không tính vào bug này: G-003 r1, r3 và G-010 r3 (review v1 nêu là từ chối) bị v2 chấm "không phải từ chối" vì có kết luận phủ định; thiếu quy định nằm ở BUG-06 (`triage.md:79`).

## Severity và priority
- **Severity High**: từ chối sai ở luồng chính hỏi chính sách (theo bảng severity chung); khách bị chuyển sang liên hệ cửa hàng dù đáp án có trong tài liệu.
- **Priority P3 (đề xuất, người dùng chốt)**: 2/24 câu, đạt ngưỡng AC-7 theo điểm (Wilson chứa ngưỡng); phần G-009 sẽ được xử lý cùng BUG-04; phần G-021 thuộc nhóm "vòng sau" (`approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 3, 6).

## Biến thể
- Đã quan sát: câu viết tắt không dấu có "ko", "dc", "tbi" (G-021, biến thể), câu có chữ "Đơn của mình" (G-009).
- Đối chứng không lỗi: G-021 r3 (không từ chối); G-009 r2, r3 (không từ chối, trả lời đúng, tiếng Anh); 22 câu còn lại ở AC-7 không bị chấm là từ chối ở lần nào.
- Chưa thử (chờ Ollama): diễn đạt khác của G-021, phiên khác.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:28`, `:33`, `:118`, `:160`, `:246`, `:276`; `judgments.jsonl:47-49`, `:59-61`, `:212-214`, `:287-289`, `:442-444`, `:498-500`.
- `summary.json` khoá `AC-7`; `triage.md:44`, `:62`, `:79`; `approvals/dot-1/G2-20261211-1.md` mục 1.1.

## Tiêu chí đóng
- Phần từ chối (giám khảo, mục 3 kết luận G2): sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)" khi G-021 và G-009 không còn lần bị chấm là từ chối trong tập hồi quy 24 câu chính sách × 3 (mục 5, AC-7 chấm giám khảo nếu runner không có chế độ bỏ chấm, 0 USD).
- Phần lời gọi của G-009 (script): theo dõi và đóng ở BUG-04.
- Đóng hẳn phần giám khảo ở G2 đợt 1 lần 2 khi K6 đạt; lần lật FAIL sang PASS đọc tay (DK-G2-02 (4)).

## Tái hiện độc lập
Chưa tái hiện, chờ orchestrator bật Ollama (`curl -s localhost:11434/api/version` thoát mã 7).
