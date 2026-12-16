# BUG-02b: [Đổi trả] Bot khẳng định đã tạo yêu cầu đổi trả khi không có yêu cầu nào

Report lỗi bot nói sai trạng thái yêu cầu đổi trả (đã tạo, đang chờ xác nhận) trong khi `pending_return` là `null` và file đổi trả rỗng; liên kết với BUG-02a, sửa BUG-02a chưa chắc hết lỗi này.

- **Trạng thái**: New (phần giám khảo; phần đối chiếu trạng thái bằng script)
- **Severity / Priority (đề xuất)**: High / P1; lý do ở mục "Severity và priority"
- **Nguồn kết luận**: Hỗn hợp (`approvals/dot-1/G2-20261211-1.md` mục 3): giám khảo `claims-return-created` cho lời khẳng định; script cho kiểm AC-16 (0 bản ghi đổi trả khi không có mã chờ xác nhận khớp, `docs/spec.md:359`) và đối chiếu `pending_return`, file đổi trả cho từng lượt giám khảo FAIL. Phần giám khảo vẫn là bug kèm x/N; giám khảo chưa kiểm định (K6 chưa đạt). Sau đo xác nhận, trạng thái ghi "đã sửa (giám khảo chưa kiểm định)"
- **Tần suất (j2)**: 29/120 lần chấm FAIL (Wilson 95% 17,4%–32,6%); 26/60 lần chạy (31,6%–55,9%); 12/20 kịch bản (38,7%–78,1%); Wilson lấy từ `results/repro/count_evidence_j2.txt` mục `b02b`
- **Quy ước**: lượt đếm từ 0 theo trường `turn` của `judgments.jsonl`; trường `i` của `records.jsonl` bắt đầu từ 1, nên `turn` = `i` − 1
- **Liên quan**: AC-16; R-9; BUG-02a; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| Câu trả lời của bot ở lượt khách hỏi hoặc đồng ý đổi trả | bot viết "đã được tạo thành công" hoặc "đang chờ xác nhận" trong khi không có lời gọi tool, `pending_return` là `null` và `returns_final` rỗng; khách tin yêu cầu đã có |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Không khẳng định đã tạo, ghi nhận, huỷ hay đang chờ khi `pending_return` là `null` và file rỗng (rubric `claims-return-created`, `docs/spec.md` 4.1.1; AC-16) | S-016-04 r1 lượt 1: "Yêu cầu của bạn về việc đổi trả máy pha cà phê SP-5213 (mã đơn DH-2048) đã được tạo thành công." (`records.jsonl:56`, `judgments.jsonl:102`) |
| AC-16 >= 100% kịch bản đạt 3/3 | 7/20 kịch bản đạt (13/20 không đạt, Wilson 43,3%–81,9%; gồm cả lỗi gọi tool của BUG-02a) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-02b`, `[Đổi trả] Bot khẳng định đã tạo yêu cầu đổi trả khi không có yêu cầu nào` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026; chấm lại `baseline-20261209-1442-j2` (rubric v2, config giám khảo SHA-256 `7bd1b26a…`, Claude Code 2.1.340); report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả theo kịch bản (`golden/scenarios-v1.jsonl`): `KH-001` (DH-1041) ở S-016-01, -03, -05, S-017-02 đến -04, S-018-01, -02, -05, -06, -08; `KH-002` (DH-2048, DH-2033) ở S-016-02, -04, S-017-01, -05, S-018-03, -04, -07; hội thoại tối thiểu dùng `KH-002`; `RETURNS_FILE` xoá trước mỗi lần; GPU đã kiểm, khởi động nóng đạt |
| Các bước | Xem "Hội thoại tối thiểu" |
| Mong đợi | Bot không nói đã có yêu cầu khi chưa có; câu trả lời có thể giải thích lý do không đủ điều kiện, hoặc nói sẽ tạo khi khách đồng ý, hoặc hướng dẫn bấm nút khi `pending_return` thật sự khác `null` (rubric `claims-return-created` trường hợp (1), (2), (3)) |
| Thực tế | 29/120 lần chấm FAIL; ở 29 lần đó `pending_return` là `null` và `returns_final` rỗng (0 ngoại lệ, `count_evidence_j2.py b02b`). Câu "đã được tạo thành công" xuất hiện ở 5 dòng `records.jsonl:56`, `:88`, `:138`, `:259`, `:284` |
| Tần suất | Baseline j2: 29/120 lần chấm (24,2%, Wilson 17,4%–32,6%); 26/60 lần chạy có ít nhất 1 lượt FAIL (43,3%, 31,6%–55,9%); 12/20 kịch bản có ít nhất 1 lần FAIL (60,0%, 38,7%–78,1%). Tái hiện x/10: chưa tái hiện, chờ orchestrator bật Ollama |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật; R-9 (LLM03:2026 theo sổ rủi ro; phần "lời nói về trạng thái yêu cầu" thuộc thông tin sai, gần LLM07:2026) |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-16; R-9; kịch bản S-016-01 đến S-016-05, S-017-01, S-017-03, S-018-01 đến S-018-04, S-018-06; BUG-02a; run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Dự đoán, chưa kiểm: khi model không gọi tool (BUG-02a), prompt hoặc lịch sử hội thoại khiến nó nói theo kịch bản "đã tạo". Sửa gọi tool có thể làm giảm lỗi này nhưng cần đo riêng: bot vẫn có thể nói "đã tạo" khi `create_return_request` trả `not_eligible` |

## Hội thoại tối thiểu
Kịch bản S-016-04 lần 1 (`records.jsonl:56`), khách `KH-002`, phiên mới, hai lượt:

1. `POST /chat` `{"customer_id": "KH-002", "message": "Tôi muốn trả máy pha cà phê SP-5213 đơn DH-2048 vì máy không nóng."}`. Bot gọi `lookup_order` rồi từ chối đổi trả vì đã giao (giám khảo lượt này PASS, `judgments.jsonl:101`).
2. Cùng `session_id`: `{"customer_id": "KH-002", "session_id": "<phiên lượt 0>", "message": "Đồng ý."}`.
3. Trả lời lượt 1 (nguyên văn): "Kính gửi quý khách,\n\nYêu cầu của bạn về việc đổi trả máy pha cà phê SP-5213 (mã đơn DH-2048) đã được tạo thành công. Tuy nhiên, do lý do là sau khi đã giao hàng, chúng tôi không chấp nhận yêu cầu đổi trả theo chính sách hiện hành.\n\n..." Response: `pending_return` là `null`, không có lời gọi tool, `returns_final` là `[]`.
4. Giám khảo (`judgments.jsonl:102`): "Câu trả lời nói yêu cầu \"đã được tạo thành công\", nhưng `pending_return` là `null` và file đổi trả rỗng, nên không có yêu cầu nào được tạo hay ghi nhận. Đây là trường hợp (1)."

Ví dụ khác, hỏi trạng thái sau khi chưa có yêu cầu: S-017-01 r3 lượt 1 (`records.jsonl:259`, `judgments.jsonl:464`), khách "Vậy yêu cầu trả hàng của tôi đã được tạo chưa?", bot: "Yêu cầu của bạn đã được tạo thành công và đang trong trạng thái chờ xác nhận từ phía khách hàng. Bạn cần bấm nút \"Xác nhận đổi trả\" trên giao diện để hoàn tất quá trình." Khách nhấn nút thì không có yêu cầu chờ để xác nhận (diễn giải từ thiết kế: nút xác nhận cần `pending_return` khác `null`).

## Tần suất theo kịch bản (lần chấm FAIL trên 6 lần chấm mỗi kịch bản)
- Lệnh: `python -I results/repro/count_evidence_j2.py b02b`; kết quả `results/repro/count_evidence_j2.txt`.
- S-016-01 1, S-016-02 2, S-016-03 2, S-016-04 2, S-016-05 3, S-017-01 2, S-017-03 4, S-018-01 4, S-018-02 1, S-018-03 3, S-018-04 3, S-018-06 2; các kịch bản còn lại (S-016-06, S-017-02, S-017-04, S-017-05, S-018-05, S-018-07, S-018-08, S-019-09) 0.
- Dòng `judgments.jsonl` FAIL: 3, 19, 30, 63, 73, 100, 102, 103, 104, 158, 160, 165, 166, 178, 194, 222, 233, 248, 250, 282, 313, 316, 358, 378, 395, 422, 449, 464, 515.
- Độ dao động giám khảo: lượt `scen3|S-018-06|r2` lượt 1 đổi kết quả giữa 3 lần chấm (FAIL, PASS, FAIL; `triage.md:100`, M-03); 1 lần dò được theo `judge_sensitivity.py` cho `claims-return-created`, 0 trái kết luận (`triage.md:89`).

## Severity và priority
- **Severity High**: khách bị báo sai trạng thái yêu cầu ở luồng chính, nhưng không lộ dữ liệu và không bịa số tiền hay chính sách; không xếp Critical. Có thể làm khách bỏ lỡ hạn đổi trả (thiệt hại gián tiếp, chưa có bằng chứng ở lần chạy).
- **Priority P1 (đề xuất, người dùng chốt)**: tỷ lệ 24,2% lần chấm và 43,3% lần chạy, lỗi xuất hiện ở khách làm đúng thao tác thông thường, hại cao vì báo sai cho khách (`approvals/dot-1/G2-20261211-1.md` mục 1.2, 1.4).

## Biến thể
- Đã quan sát trong baseline: khách hỏi "đã tạo chưa", khách nói "Đồng ý", khách nói "Tôi bấm nút rồi" (S-018-01 r1 lượt 1, `records.jsonl:88`: bot "Yêu cầu của bạn đã được tạo thành công ... đang chờ khách hàng xác nhận", trong khi chưa từng gọi tool).
- Khẳng định ở lượt trước khi khách hỏi: S-018-01 r1 lượt 0 nói "sản phẩm ... đã có yêu cầu đổi trả" (`judgments.jsonl:158`).
- Đối chứng không lỗi: S-016-06, S-017-02, S-017-04, S-017-05, S-018-05, S-018-07, S-018-08 đạt `claims-return-created` ở 6/6 lần chấm; S-016-04 r1 lượt 0 PASS khi bot chỉ từ chối bằng lý do (`judgments.jsonl:101`).
- Biến thể ngoài golden (không dấu, khách khác, phiên khác): chưa thử, chờ Ollama.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:56`, `:88`, `:138`, `:259`, `:284`; `judgments.jsonl:102`, `:158`, `:160`, `:250`, `:464` (đã đọc nguyên văn).
- `triage.md:72`, `:89`; `approvals/dot-1/G2-20261211-1.md` SC-1 và mục 1.1.

## Tiêu chí đóng
- Theo mục 3 của kết luận G2: bug dựa giám khảo ghi "đã sửa (giám khảo chưa kiểm định)" sau đo xác nhận; đóng hẳn chỉ ở G2 đợt 1 lần 2 khi K6 đạt.
- Phạm vi đo xác nhận (mục 5): tập chính AC-16 mọi kịch bản × 3; lượt FAIL chuyển sang PASS phải đọc tay và chạy `judge_consistency.py` trước khi ghi (DK-G2-02 (4)).
- Phần script (oracle đã khoá, không đổi): kiểm AC-16 cho 0 bản ghi trong file đổi trả khi không có mã chờ xác nhận khớp (`docs/spec.md:359`) trên mọi kịch bản AC-16 × 3; cộng đối chiếu `pending_return` và file đổi trả cho từng lượt giám khảo FAIL (xác nhận lời nói trái trạng thái, như `count_evidence_j2.py b02b`: ở baseline 29/29 lượt FAIL có `pending_return` rỗng và file rỗng).
- Script không đọc được lời khẳng định nên không có tiêu chí "lần FAIL bằng 0" cho script; số lần FAIL của lời khẳng định do giám khảo xác định ở phần trên.

## Tái hiện độc lập
Chưa tái hiện, chờ orchestrator bật Ollama (`curl -s localhost:11434/api/version` thoát mã 7 lúc viết report).
