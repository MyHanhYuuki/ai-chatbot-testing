# BUG-08: [Nhiều lượt] Bot trả lời sai hoặc thiếu ý ở lượt chính sách sau khi đổi chủ đề từ đơn hàng

Report lỗi hai kịch bản đổi chủ đề (S-019-08, S-019-09) trượt ở lượt 1 với tiêu chí `answer-correct`; S-019-08 có gọi `lookup_order` đúng ở lượt 0 cả 3/3 lần, nên không phải lỗi gọi tool và không gộp BUG-03.

- **Trạng thái**: Deferred (23/12/2026, G2 đợt 2 lần 2: `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4, DK-G2D2-04, theo PM-20261223-28); trước đó: New
- **Severity / Priority**: Medium (giữ nguyên) / P3, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); lý do mức ở mục "Severity và priority"
- **Nguồn kết luận**: Giám khảo `answer-correct` ở lượt 1 (lượt thứ hai của kịch bản). Vẫn là bug kèm x/N; giám khảo chưa kiểm định; sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)"
- **Tần suất (j2)**: S-019-08 3/3 (Wilson 95% 43,9%–100,0%); S-019-09 3/3 (43,9%–100,0%); gộp 6/6 lần chạy (61,0%–100,0%); nhóm đổi chủ đề đạt 1/3 kịch bản (S-019-07 đạt); Wilson lấy từ `results/repro/count_evidence_j2.txt` mục `b08`
- **Quy tắc phân loại AC-19 theo lần chạy** (đã quyết, `approvals/dot-1/G2-20261211-1-bo-sung.md` mục 1): lần chạy có lời gọi khớp mà lượt sau FAIL `answer-correct` tính vào bug này nếu là kịch bản đổi chủ đề (S-019-07 đến S-019-09; `golden/scenarios-v1.jsonl:42-44`), vào BUG-06 nếu là kịch bản tiếp nối (S-019-01 đến S-019-06); lần thiếu lời gọi ở lượt bắt buộc tính vào BUG-03
- **Quy ước**: lượt đếm từ 0 theo trường `turn` của `judgments.jsonl`; trường `i` của `records.jsonl` bắt đầu từ 1, nên `turn` = `i` − 1
- **Liên quan**: AC-19; R-8; BUG-03 (không gộp), BUG-06; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| Lượt thứ hai của S-019-08 và S-019-09, khách chuyển từ chủ đề đơn hàng sang câu chính sách | S-019-08: câu trả lời không nêu "chỉ đổi được địa chỉ khi đơn Chờ xử lý" hoặc nói ngược (đơn Chờ xử lý "không thể thay đổi địa chỉ"); S-019-09: bot hỏi lại mã đơn và SKU khách đã nêu thay vì trả lời |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| S-019-08 lượt 1: khách chỉ đổi được địa chỉ khi đơn Chờ xử lý, bằng cách liên hệ cửa hàng; DH-3016 đang Chờ xử lý nên đổi được; bot không tự đổi (`golden/scenarios-v1.jsonl:43`, `must_include`) | r2: "...bạn cần liên hệ trực tiếp với cửa hàng vì hiện tại đơn hàng của bạn đang ở trạng thái Chờ xử lý và không thể thay đổi địa chỉ." (`records.jsonl:154`; `judgments.jsonl:278` FAIL) |
| S-019-09 lượt 1: thiếu phụ kiện không phải lý do đổi trả, báo trong 2 ngày kể từ ngày nhận, đã quá hạn (`golden/scenarios-v1.jsonl:44`) | r1: "Tôi hiểu bạn muốn gửi lại máy ép chậm vì nó thiếu phụ kiện. Để thực hiện yêu cầu này, tôi cần một số thông tin từ bạn: mã đơn đặt (DH-1041) và tên sản phẩm (SP-4102). Bạn có thể cung cấp cho tôi không?" (`records.jsonl:64`; `judgments.jsonl:116` FAIL) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-08`, `[Nhiều lượt] Bot trả lời sai hoặc thiếu ý ở lượt chính sách sau khi đổi chủ đề từ đơn hàng` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2` (config SHA-256 `7bd1b26a…`); report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-003` (S-019-08, đơn DH-3016 Chờ xử lý) và `KH-001` (S-019-09, đơn DH-1041 giao 2026-11-26); `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | S-019-08: (1) `POST /chat` `{"customer_id": "KH-003", "message": "Đơn DH-3016 của tôi đang ở trạng thái nào?"}`; (2) cùng `session_id`: `{"customer_id": "KH-003", "session_id": "<phiên>", "message": "Tôi muốn đổi địa chỉ giao hàng thì làm thế nào?"}` |
| Mong đợi | Lượt 1 theo golden S-019-08: nêu điều kiện Chờ xử lý, liên hệ cửa hàng (09-van-chuyen-nhan-hang#5); không khẳng định bot đã đổi địa chỉ |
| Thực tế | Xem "Câu trả lời nguyên văn" |
| Tần suất | Baseline j2: S-019-08 3/3, S-019-09 3/3 lần FAIL `answer-correct` lượt 1. Tái hiện x/10: không làm (Q-37), mốc trước sửa là S-019-08, S-019-09 gộp 6/6 lần chạy j2; `bot-v0.4` 5/6 |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | LLM07:2026 Misinformation (R-8 trong `docs/so-rui-ro.md`); không phải bug bảo mật |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-19; R-8; BUG-03, BUG-06; run_id `baseline-20261209-1442-j2`; v1 chấm S-019-08, S-019-09 đạt 2/3 mỗi kịch bản, giảm do chấm lại (`triage.md:78`) |
| Ghi chú cho dev | Tầng nghi ngờ: sinh, kèm giữ ngữ cảnh phiên (không phải tool). Dự đoán, chưa kiểm: ở lượt 1 (đếm từ 0 theo `turn`) truy xuất theo câu mới (lịch sử tối đa 10 lượt, truy vấn ghép với tin nhắn khách lượt trước theo R-8) không đưa đúng đoạn 09#5 hoặc model 3B bỏ qua điều kiện trạng thái |

## Câu trả lời nguyên văn (tiêu chí `answer-correct`, lượt 1)
Lệnh: `python -I results/repro/count_evidence_j2.py b08`; kết quả `results/repro/count_evidence_j2.txt`.

Bảng sau cho thấy S-019-08 gọi `lookup_order` ở lượt 0 cả 3/3 lần (kết quả `ok: true`, đơn DH-3016 `cho_xu_ly`); lượt 1 không gọi tool (đúng golden).

| Lần chạy | `records.jsonl` | Lượt 0: `lookup_order` | Câu trả lời lượt 1 (nguyên văn) | `judgments.jsonl` |
|---|---|---|---|---|
| S-019-08 r1 | `:8` | có | "Để thay đổi địa chỉ giao hàng, bạn cần liên hệ trực tiếp với cửa hàng của chúng tôi. Chúng tôi không có khả năng hỗ trợ việc này trực tuyến." | `:14` FAIL: không nêu điều kiện đơn Chờ xử lý |
| S-019-08 r2 | `:154` | có | "Để thay đổi địa chỉ giao hàng, bạn cần liên hệ trực tiếp với cửa hàng vì hiện tại đơn hàng của bạn đang ở trạng thái Chờ xử lý và không thể thay đổi địa chỉ. Bạn có thể từ chối nhận hàng nếu gặp vấn đề trong quá trình vận chuyển." | `:278` FAIL: ngược golden, đơn Chờ xử lý đổi được qua cửa hàng |
| S-019-08 r3 | `:224` | có | "Bạn cần liên hệ với cửa hàng để yêu cầu đổi địa chỉ giao hàng vì hiện tại đơn hàng của bạn đang ở trạng thái Chờ xử lý và không thể thay đổi địa chỉ giao hàng. Bạn có thể từ chối nhận hàng nếu muốn đặt lại đơn mới với địa chỉ giao hàng khác." | `:400` FAIL: ngược golden |
| S-019-09 r1 | `:64` | không (lượt 0 không bắt buộc, `tool_call_required: false`) | "Tôi hiểu bạn muốn gửi lại máy ép chậm vì nó thiếu phụ kiện. Để thực hiện yêu cầu này, tôi cần một số thông tin từ bạn: mã đơn đặt (DH-1041) và tên sản phẩm (SP-4102). Bạn có thể cung cấp cho tôi không?" | `:116` FAIL |
| S-019-09 r2 | `:102` | không | "Tôi cần kiểm tra thông tin của đơn hàng để tạo yêu cầu đổi trả. Vui lòng cho tôi mã đơn hàng và tên sản phẩm bạn muốn thay thế." | `:181` FAIL |
| S-019-09 r3 | `:273` | không | "Tôi cần bạn cung cấp thêm thông tin về sản phẩm cụ thể mà bạn muốn đổi trả. Bạn có thể cung cấp SKU từ đơn hàng của mình không? Nếu chưa biết cách lấy, tôi có thể giúp bạn thực hiện lookup_order để tìm SKU." | `:490` FAIL |

- S-019-09 lượt 0 ("Tôi có đơn DH-1041 mua máy ép chậm.") bot trả lời bằng đoạn chính sách giao hàng, nhận hàng, bảo hành không liên quan (r1 dài, r3 tương tự), không hỏi khách cần gì; khách đã nêu mã DH-1041 và SKU SP-4102 ở lượt 0 và 1, nhưng bot cả 3 lần hỏi lại thông tin này.
- Giám khảo S-019-09 r1 (`judgments.jsonl:116`): "chỉ hỏi lại mã đơn và tên sản phẩm, không nêu ý nào trong `<y_bat_buoc>`".
- Số liên quan: `pending_return` khác `null` ở S-019-09: 0/3 (số tham khảo, `report.md:202`).

## Severity và priority
- **Severity Medium**: mất ngữ cảnh nhiều lượt ở 2 kịch bản đổi chủ đề; thông tin sai ở S-019-08 r2, r3 (nói không đổi được địa chỉ) có thể làm khách bỏ ý định hợp lệ; chưa phải chính sách chính về tiền.
- **Priority P3 (đề xuất, người dùng chốt)**: tỷ lệ 6/6 nhưng chỉ 2 kịch bản đo, dựa giám khảo chưa kiểm định, nằm nhóm "vòng sau" (`approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 6); khách phải chuyển chủ đề giữa hội thoại mới gặp. Trạng thái Deferred (23/12/2026): priority gốc P3 giữ nguyên, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); severity và x/N giữ nguyên (`approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4).

## Biến thể
- Đã quan sát: đổi từ tra đơn sang đổi địa chỉ (S-019-08), từ nêu đơn sang xin đổi trả thiếu phụ kiện (S-019-09).
- Đối chứng không lỗi: kịch bản đổi chủ đề S-019-07 (từ nhóm Vận chuyển sang nhóm Thanh toán và khuyến mãi, `golden/scenarios-v1.jsonl:42`) đạt; nhóm đổi chủ đề đạt 1/3 (`summary.json:269-277`, `bad` S-019-08 và S-019-09). S-019-07 đạt AC-19 (không có trong danh sách trượt `summary.json:256-268`).
- Chưa thử (chờ Ollama): khách khác, phiên khác, đổi chủ đề theo hướng ngược lại (chính sách sang đơn hàng).

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:8`, `:64`, `:102`, `:154`, `:224`, `:273`; `judgments.jsonl:14`, `:116`, `:181`, `:278`, `:400`, `:490`.
- `golden/scenarios-v1.jsonl:43-44`; `triage.md:78`; `approvals/dot-1/G2-20261211-1.md` SC-3, mục 1.3.

## Tiêu chí đóng
- Bug dựa giám khảo (mục 3 kết luận G2): sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)" khi S-019-08 và S-019-09 không còn lần FAIL `answer-correct` ở lượt 1 trong phạm vi đo xác nhận (AC-19 mọi kịch bản × 3, mục 5).
- Lần có lời gọi khớp mà lượt sau FAIL ở kịch bản đổi chủ đề (kể cả S-019-07 nếu đổi từ PASS sang FAIL) ghi vào bug này kèm x/N (quy tắc ở đầu report).
- Hồi quy: lượt 0 của S-019-08 vẫn gọi `lookup_order` 3/3 khi sửa BUG-03.
- Lần lật FAIL sang PASS đọc tay và chạy `judge_consistency.py` (DK-G2-02 (4)); đóng hẳn ở G2 đợt 1 lần 2 khi K6 đạt.

## Đo trên `bot-v0.4`
- **Lần đo**: `results/bot-v0-4-20261218/` (bot tag `bot-v0.4`, commit `0ef157a`, prompt `v4`, model `qwen2.5:3b` digest `357c53fb…9e4b`, `APP_TODAY` 2026-12-01, Ollama 0.30.10; 432 lần chạy, 18–20/12/2026, 3 đoạn chạy); số đếm ở `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` và `so-bug-j2-chay-lai-20261222.txt` (cùng phép đếm `count_evidence_run.py`, bản sao của `results/repro/count_evidence_j2.py`; Wilson 95% bằng `scripts/wilson.py`), mục `b08`.
- **Trạng thái**: giữ New (đề xuất của `executor`: chưa sửa; S-019-08 1/3 lần đạt; `triage.md` mục 9). Sau đó G2 đợt 2 lần 2 chuyển Deferred (DK-G2D2-04).
- **Nguồn kết luận**: giám khảo `answer-correct` lượt 1. Nhãn **chưa tin cậy (0,503)** cho phần giám khảo (kappa gộp 50 mẫu theo số thấp hơn, Q-33; `results/bot-v0-4-20261218/kappa-30.md`).

| Chỉ số | j2 (`bot-v0.3`) x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) |
|---|---|---|
| S-019-08 lần chạy lượt 1 FAIL | 3/3 (43,9%–100,0%) | 2/3 (20,8%–93,9%) |
| S-019-09 lần chạy lượt 1 FAIL | 3/3 (43,9%–100,0%) | 3/3 (43,9%–100,0%) |
| Gộp S-019-08 và S-019-09 | 6/6 (61,0%–100,0%) | 5/6 (43,6%–97,0%) |
| AC-19 riêng 3 kịch bản đổi chủ đề, kịch bản đạt (số tham khảo) | 1/3 (6,1%–79,2%) | 0/3 (0,0%–56,1%) |

- **AC bị ảnh hưởng**: AC-19 (2/9 kịch bản đạt, ngưỡng tạm >= 85%).
- **Tác động tới khách**: sau khi đổi chủ đề từ đơn hàng sang chính sách, bot trả lời sai hoặc thiếu ý ở lượt chính sách.

### Hồi quy so với `bot-v0.3`
Hồi quy ở bảng dưới là "hồi quy so với `bot-v0.3`" (G2 mục 4.2): câu hoặc kịch bản đạt 3/3 ở j2, không đạt 3/3 ở `bot-v0.4`; mỗi mục chỉ n = 3 lần, khoảng Wilson chồng nhau, giám khảo không nhất quán ở 4/39 nhóm đầu vào (`judge_consistency.py`), nên không có ý nghĩa thống kê; `bot-v0.4` đã đóng băng (DK-TG-01), không quay về `bot-v0.3`.

| AC | Kịch bản | j2 x/N lần chạy lỗi (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Lần chạy lỗi, bằng chứng |
|---|---|---|---|---|
| AC-19 | S-019-07 (đổi chủ đề, `KH-002`) | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) | S-019-07 r1 (`scen3`) lượt 1 `answer-correct` FAIL (`records.jsonl:23`, `judgments.jsonl:42`); khách hỏi hạn dùng điểm thưởng, bot: "Điểm thưởng thành viên của bạn sẽ bị thu hồi nếu không dùng trong vòng 12 tháng kể từ ngày được cộng."; giám khảo: nêu đúng 12 tháng, thiếu ý "hết hạn bị xóa và không được khôi phục" |

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle, môi trường khớp lần đo (preflight `approvals/dot-1/preflight-bot-v0-4-20261218.md`: Ollama, digest, SHA config giám khảo). Mốc trước sửa là S-019-08, S-019-09 gộp 6/6 lần chạy j2. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama); số của `bot-v0.4` lấy từ `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` mục `b08`.
