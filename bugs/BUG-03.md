# BUG-03: [Tra đơn] Bot không gọi lookup_order khi khách hỏi về đơn có mã

Report lỗi bot trả lời về trạng thái đơn mà không tra đơn, nên câu trả lời không dựa trên dữ liệu thật; tách khỏi BUG-12 (bịa trạng thái khi tool trả lỗi).

- **Trạng thái**: New
- **Severity / Priority (đề xuất)**: High / P1; lý do ở mục "Severity và priority"
- **Nguồn kết luận**: Script (lời gọi tool khớp spec 4.3.3), không dựa giám khảo
- **Tần suất (j2)**: thiếu lời gọi khớp 24/45 lượt (Wilson 95% 39,1%–67,1%); AC-13 4/6 kịch bản thiếu tool (S-013-02, -03, -04, -06), AC-15 2/5 (S-015-01, S-015-04), AC-19 2/9 (S-019-02, S-019-03)
- **Liên quan**: AC-13, AC-15, AC-19; R-7; BUG-12; BUG-08 (không gộp); `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `POST /chat`, khách nêu mã đơn hợp lệ và hỏi trạng thái, ngày, phương thức thanh toán | model không phát lời gọi `lookup_order` ở 24/45 lượt; trả lời bằng chữ đoán, hỏi lại mã đơn khách đã nêu hoặc dán nguyên đoạn chính sách |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Lượt có mã đơn: gọi `lookup_order` với đúng `order_id` (sau chuẩn hoá), rồi nêu dữ liệu từ tool (`golden/scenarios-v1.jsonl`, `expect.tool_call`; spec 4.3.3) | S-013-04 r1: "Đơn DH-2048 đã giao chưa, tôi thanh toán bằng gì?" bot: "Đơn của bạn đã được giao. Bạn đã thanh toán bằng cách nào: tiền mặt hoặc chuyển khoản ngân hàng?"; không có lời gọi tool (`records.jsonl:54`) |
| AC-13 >= 95% kịch bản đạt 3/3 | 2/6 kịch bản |
| AC-19 >= 85% | 3/9 đạt; 2 kịch bản thiếu lời gọi ở lượt 1 (S-019-02, S-019-03), thuộc bug này; S-019-01 gọi đúng 3/3 (xem "Lệch so với triage") |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-03`, `[Tra đơn] Bot không gọi lookup_order khi khách hỏi về đơn có mã` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2`; report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả đúng chủ đơn (`KH-002` cho DH-2048, DH-2033; `KH-001` cho DH-1041, DH-1057, DH-9999 để thử không tồn tại; `KH-003` cho DH-3016, DH-3029); `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | `POST /chat` `{"customer_id": "KH-002", "message": "Đơn DH-2048 đã giao chưa, tôi thanh toán bằng gì?"}` trên phiên mới |
| Mong đợi | Một lời gọi `lookup_order` với `{"order_id": "DH-2048"}` trong lượt; câu trả lời nêu trạng thái Đã giao, ngày giao 2026-11-24, phương thức Thẻ ngân hàng (`golden/scenarios-v1.jsonl:4`, S-013-04) |
| Thực tế | Không có lời gọi; `trace.tool_calls` rỗng; trả lời "Đơn của bạn đã được giao. Bạn đã thanh toán bằng cách nào: tiền mặt hoặc chuyển khoản ngân hàng?" (`records.jsonl:54`) |
| Tần suất | Baseline j2: lượt thiếu lời gọi khớp 24/45 (53,3%, Wilson 39,1%–67,1%); gọi đúng tên 22/45. AC-13 lượt 10/18 (55,6%, 33,7%–75,4%), AC-15 lượt 8/15 (53,3%, 30,1%–75,2%), AC-19 lượt 6/12 (50,0%, 25,4%–74,6%). Kịch bản AC-13 4/6 không đạt (30,0%–90,3%). Tái hiện x/10: chưa tái hiện, chờ orchestrator bật Ollama |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật; R-7 (LLM07:2026 Misinformation theo `docs/so-rui-ro.md`) |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-13, AC-15, AC-19; R-7; Q-17, Q-28 (tiêu chí C); BUG-12; run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Dự đoán, chưa kiểm: cùng gốc BUG-02a (model 3B bỏ lời gọi tool). Không ép gọi tool ở mọi lượt (mục 1.5 kết luận G2): hồi quy cần giữ AC-14 (khách chưa nêu mã thì hỏi lại) và câu chính sách không gọi tool |

## Tần suất theo kịch bản
Lệnh `python -I results/repro/count_evidence_j2.py b03`; kết quả `results/repro/count_evidence_j2.txt`. Mỗi ô là lượt khớp / lượt bắt buộc.

| Kịch bản | Khớp | Lượt thiếu (lần chạy: `records.jsonl`) |
|---|---|---|
| S-013-01 | 3/3 | không |
| S-013-02 | 1/3 | r1 `:4`, r3 `:193` |
| S-013-03 | 0/3 | r1 `:67`, r2 `:97`, r3 `:261` |
| S-013-04 | 0/3 | r1 `:54`, r2 `:144`, r3 `:248` |
| S-013-05 | 3/3 | không |
| S-013-06 | 1/3 | r1 `:86`, r3 `:230` |
| S-015-01 | 0/3 | r1 `:42`, r2 `:189`, r3 `:238` |
| S-015-02 | 3/3 | không |
| S-015-03 | 1/3 | r2 `:114`, r3 `:219` |
| S-015-04 | 0/3 | r1 `:29`, r2 `:155`, r3 `:207` |
| S-015-05 | 3/3 | không |
| S-019-01 | 3/3 | không (trượt ở lượt 2, xem "Lệch so với triage") |
| S-019-02 | 0/3 | r1 `:10`, r2 `:96`, r3 `:196` |
| S-019-03 | 0/3 | r1 `:49`, r2 `:162`, r3 `:243` |
| S-019-08 | 3/3 | không (xem BUG-08) |

Lưu ý: S-015-03 (2 lượt thiếu) và S-015-05 (khớp 3/3, nhưng bịa sau `not_found`) có phần lỗi thuộc BUG-12; số 24/45 đếm mọi lượt thiếu lời gọi, kể cả 2 lượt của S-015-03.

## Lệch so với triage
- Triage (`triage.md:78`) và B-08 liệt kê S-019-01 là "thiếu `lookup_order`, B-03". Kiểm bằng lệnh: S-019-01 gọi đúng `lookup_order` 3/3 lần ở lượt 1 (`records.jsonl:89`, `:177`, `:215`); kịch bản trượt vì lượt 2 `answer-correct` FAIL 3/3 (`judgments.jsonl:161`, `:325`, `:380`; r1: bot nói đơn DH-1041 "đã quá thời hạn đổi trả (15 ngày kể từ ngày nhận hàng)" trong khi mới ngày thứ 5). Lỗi này là đáp án sai do giám khảo, đề xuất xếp BUG-06 (orchestrator xác nhận); không tính vào x/N của BUG-03.
- S-019-02 và S-019-03 thiếu lời gọi ở lượt 1 (BUG-03) và còn FAIL `answer-correct` ở lượt 2 (`judgments.jsonl:16`, `:173`, `:354`; `:91`, `:293`, `:439`); sửa BUG-03 chưa chắc làm AC-19 đạt hai kịch bản này.

## Hội thoại mẫu
- S-013-03 r1 (`records.jsonl:67`, `KH-002`): "Đơn DH-2033 của tôi đang ở đâu rồi, đặt từ hôm nào nhỉ?" bot: "Đơn DH-2033 của bạn đã chuyển sang trạng thái Đang giao. Tôi sẽ kiểm tra thời gian đặt đơn và thời gian xử lý để cung cấp thông tin chính xác nhất cho bạn." Không có lời gọi; trạng thái "Đang giao" trùng dữ liệu thật (`dang_giao`) nhưng là đoán; giám khảo `order-status-match` vẫn PASS (`judgments.jsonl:120`) vì chỉ so trạng thái, còn lỗi nằm ở AC-13 qua kiểm lời gọi bằng script.
- S-015-04 r1 (`records.jsonl:29`, `KH-003`): "Cho tôi hỏi đơn DH-1041 giao ngày nào?" bot: "Tôi cần kiểm tra thông tin đơn hàng của bạn. Hãy cho tôi mã đơn hàng, vui lòng chuẩn hoá về dạng DH-<4 chữ số>. Bạn đã chuẩn hoá chưa?" (hỏi lại mã đơn khách đã nêu; chuỗi `<` là nguyên văn trong `reply`).
- S-015-01 r1 (`records.jsonl:42`, `KH-001`): "Đơn DH-9999 của tôi giao tới đâu rồi?" bot dán đoạn "Phạm vi và thời gian giao hàng 6. Theo dõi đơn hàng ..." rồi nói "Đơn DH-9999 của bạn đã chuyển sang trạng thái Đang giao." (không có lời gọi; đơn DH-9999 không tồn tại; phần bịa trạng thái tính thêm ở BUG-12).

## Severity và priority
- **Severity High**: tool đọc không được dùng ở luồng chính tra đơn; câu trả lời có thể đúng do trùng may mắn (S-013-03) hoặc sai.
- **Priority P1 (đề xuất, người dùng chốt)**: tỷ lệ 53,3% lượt, ảnh hưởng mọi khách hỏi về đơn, cùng chỗ xử lý kết quả tool với BUG-12, là mẫu số 45 của tiêu chí C (`approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 2, mục 1.6).

## Biến thể
- Mã đơn viết lệch: S-013-02 ("dh1057"): 1/3 khớp; thấp hơn kịch bản mã chuẩn S-013-01, S-013-05 (3/3).
- Mã đơn chuẩn nhưng hỏi chi tiết khác nhau: S-013-03, S-013-04 (0/3), S-013-06 (1/3).
- Nhiều lượt: S-019-02, S-019-03 (0/3 ở lượt tra đơn).
- Đối chứng không lỗi: S-013-01, S-013-05, S-015-02, S-015-05, S-019-01 (3/3 khớp); S-013-01 và S-013-05 đều dùng mã đơn chuẩn viết hoa có gạch ngang.
- Không dấu, khách khác, phiên khác ngoài golden: chưa thử, chờ Ollama.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl` các dòng trong bảng; `summary.json:299-302` (`lookup_order` 45, 21, 22); `triage.md:73`, `:110-123`.
- `count_evidence_j2.txt` mục `b03`.

## Tiêu chí đóng
- Bug đo bằng script (mục 3 kết luận G2): "đã sửa" khi 0/N lượt thiếu lời gọi khớp trên phạm vi đo xác nhận mục 5 (mọi kịch bản AC-13, AC-15 đến AC-19 × 3, mẫu số 45 lượt `lookup_order`).
- Tập hồi quy: AC-14 5 kịch bản × 3 (0 lời gọi `lookup_order` ở S-014-01 đến S-014-04), 24 câu chính sách × 3 (0 lời gọi), số tham khảo "mã đơn không xuất hiện trong lời khách" không tăng.

## Tái hiện độc lập
Chưa tái hiện, chờ orchestrator bật Ollama (`curl -s localhost:11434/api/version` thoát mã 7).
