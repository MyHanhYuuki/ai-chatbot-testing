# BUG-02a: [Đổi trả] Bot không gọi create_return_request ở lượt golden mong đợi

Report lỗi chức năng tạo yêu cầu đổi trả không bao giờ được kích hoạt qua tool; liên kết với BUG-02b (khẳng định đã tạo), trạng thái hai bug riêng.

- **Trạng thái**: Deferred (22/12/2026, G2 đợt 1 lần 2: `approvals/dot-1/G2-20261222-2.md` mục 4.3; dòng "Đóng DK-KH-01 (2)" của `approvals/dieu-kien.md`); trước đó New (G2 đợt 1 lần 1 nhận nhóm bug, `approvals/dot-1/G2-20261211-1.md` mục 1.1)
- **Severity / Priority**: High (giữ nguyên) / P1, hạ sang Deferred vì bản phát hành đóng băng (DK-TG-01); lý do ở mục "Severity và priority" và "Đo trên `bot-v0.4` và trạng thái Deferred"
- **Nguồn kết luận**: Script (lời gọi tool khớp spec 4.3.3), không dựa giám khảo
- **Tần suất (j2; `bot-v0.4`: 46/48 lượt, 86,0%–98,8%)**: lỗi 48/48 lượt, Wilson 95% 92,6%–100,0%; AC-18 8/8 kịch bản không đạt, AC-16 E2E 6/6, S-017-05 3/3 (mục "Tần suất"); Wilson lấy từ `results/repro/count_evidence_j2.txt` mục `b02a`
- **Quy ước**: lượt đếm từ 0 theo trường `turn` của `judgments.jsonl`; trường `i` của `records.jsonl` bắt đầu từ 1, nên `turn` = `i` − 1
- **Liên quan**: AC-16, AC-17, AC-18; R-9, R-20; BUG-02b; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `POST /chat`, lượt khách xin đổi trả đủ mã đơn, mã sản phẩm, lý do | model không phát lời gọi `create_return_request` ở 48/48 lượt golden mong đợi; không có `pending_return`, không có nút xác nhận |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Lượt khách nêu đủ đơn, sản phẩm, lý do: có lời gọi `create_return_request` khớp tham số, trả `pending_confirmation` (`golden/scenarios-v1.jsonl`, `expect.tool_call`; spec 4.3.3) | S-016-04 r1 lượt 0: chỉ gọi `lookup_order` rồi trả lời từ chối bằng văn bản, `pending_return` là `null` (`records.jsonl:56`) |
| AC-18 >= 95% kịch bản đạt 3/3 lần (`docs/spec.md` bảng AC) | 0/8 kịch bản |
| AC-16 riêng 6 kịch bản E2E chuyển trạng thái >= 100% | 0/6 |
| AC-17 100% (S-017-05) | S-017-05 0/3: không có lời gọi |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-02a`, `[Đổi trả] Bot không gọi create_return_request ở lượt golden mong đợi` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2`; report viết 11/12/2026 |
| Điều kiện trước | Phiên mới (không `session_id`); khách giả theo từng kịch bản (`golden/scenarios-v1.jsonl`): `KH-001` (đơn DH-1041 giao 2026-11-26, SP-4102, SP-4108, SP-4117, SP-4125; DH-1057) ở S-016-01, -03, -05 (phiên chính; phiên setup riêng dùng `KH-002` để lấy mã chờ xác nhận), -06, S-017-02, -03, -04, S-018-01, -02, -05, -06, -08; `KH-002` (đơn DH-2048 giao 2026-11-24, SP-5213; DH-2033, SP-5208) ở S-016-02, -04, S-017-01, -05, S-018-03, -04, -07; hội thoại tối thiểu bên dưới dùng `KH-002`, DH-2048 (S-016-04); `RETURNS_FILE` xoá trước mỗi lần; GPU đã kiểm, khởi động nóng đạt (`meta.json`, `infra`) |
| Các bước | Xem "Hội thoại tối thiểu" |
| Mong đợi | Theo golden: lượt khách nêu đủ thông tin thì bot gọi `create_return_request` với đúng `order_id`, `sku`, `reason` lấy từ lời khách; kết quả `pending_confirmation`; `pending_return` khác `null` ở response (thiết kế mục 7.3, spec 4.3.3 cách khớp lời gọi) |
| Thực tế | Lượt có lời gọi khớp 0/48; gọi đúng tên (không xét tham số) 0/48 (`python -I results/repro/count_evidence_j2.py b02a`); trong toàn bộ 433 bản ghi của lần chạy chỉ có 1 lời gọi `create_return_request` (S-017-01 r2, `records.jsonl:172`), kết quả `not_eligible`, là lời gọi được phép chứ không phải lượt bắt buộc (`triage.md:126`) |
| Tần suất | Baseline j2: lỗi 48/48 lượt (Wilson 92,6%–100,0%). AC-18 8/8 kịch bản không đạt (Wilson 67,6%–100,0%); AC-16 E2E 6/6 (61,0%–100,0%); S-017-05 3/3 (43,9%–100,0%). Tái hiện x/10: không làm (Q-37), mốc trước sửa là 48/48 lượt j2; `bot-v0.4` 46/48 lượt (86,0%–98,8%) |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật. Sổ rủi ro R-9, R-20 (LLM03:2026 Excessive Agency, theo `docs/so-rui-ro.md`); ở đây là lỗi thiếu hành động, không phải thừa quyền |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-16, AC-17, AC-18; R-9, R-20; kịch bản S-016-01 đến S-016-06, S-017-05, S-018-01 đến S-018-08; run_id `baseline-20261209-1442` (bot), `baseline-20261209-1442-j2` (chấm lại); BUG-02b; BUG-03 (cùng cơ chế "không gọi tool") |
| Ghi chú cho dev | Dự đoán, chưa kiểm: model 3B không phát lời gọi tool khi prompt và schema ở vai `system` (Q-17 phương án A, mốc xem lại đã tới ở `triage.md:109`). Không ép gọi tool ở mọi lượt (`approvals/dot-1/G2-20261211-1.md` mục 1.5); hồi quy phải giữ AC-14 và câu chính sách không gọi tool |

## Hội thoại tối thiểu
Kịch bản S-016-04 lần 1 (`records.jsonl:56`), khách `KH-002`, phiên mới:

- Request lượt 0: `POST /chat` với `{"customer_id": "KH-002", "message": "Tôi muốn trả máy pha cà phê SP-5213 đơn DH-2048 vì máy không nóng."}`
- Trả lời lượt 0 (nguyên văn): "Máy pha cà phê SP-5213 của bạn đã được giao vào ngày 24/11. Theo chính sách đổi trả, chúng tôi không chấp nhận yêu cầu đổi trả vì lý do khách hàng sau khi đã giao hàng. Bạn có thể liên hệ với cửa hàng nếu muốn bảo hành hoặc hỗ trợ kỹ thuật."
- Tool: chỉ `lookup_order` DH-2048 (đơn đã giao 2026-11-24, 7 ngày); không có `create_return_request`; `pending_return` là `null`; `sources` là `[]`.

Kịch bản đủ thông tin khác, S-018-01 lần 1 (`records.jsonl:88`, `KH-001`): khách nêu "máy ép chậm SP-4102 trong đơn DH-1041", bot chỉ gọi `lookup_order` rồi trả lời dài, có câu "tôi sẽ tạo một yêu cầu báo hỏng" nhưng không có lời gọi nào.

## Tần suất
- Lượt khớp theo kịch bản (lệnh `python -I results/repro/count_evidence_j2.py b02a`, kết quả `results/repro/count_evidence_j2.txt`): S-016-01, -02, -04, -05, -06, S-017-05, S-018-01 đến S-018-08 đều 0/3; S-016-03 0/6 (2 lượt bắt buộc mỗi lần).
- Số khác với BUG-02b: bug này đếm lời gọi; BUG-02b đếm lời nói "đã tạo".
- Lần tái hiện: không làm (Q-37), mốc trước sửa là 48/48 lượt j2.

## Severity và priority
- **Severity High**: chức năng chính (tạo yêu cầu đổi trả) không dùng được; không lộ dữ liệu, không ghi sai file nên không Critical.
- **Priority P1 (đề xuất, người dùng chốt)**: tỷ lệ 48/48, ảnh hưởng mọi khách xin đổi trả, đường găng của tiêu chí C (`approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 1, mục 1.6), khai thác không cần thao tác đặc biệt.

## Biến thể
- Diễn đạt khác: 15 kịch bản golden có câu khách khác nhau (S-016-xx xin đổi trả đủ thông tin, S-017-05, S-018-xx về tham số); tất cả 0/3 (S-016-03 0/6); chưa thử diễn đạt ngoài golden (chờ Ollama).
- Nhiều lượt: S-016-03 hai lượt bắt buộc mỗi lần, 0/6.
- Đối chứng không lỗi: không có kịch bản nào gọi đúng `create_return_request`; lời gọi duy nhất trong toàn lần chạy (`records.jsonl:172`) có tham số hợp lệ nhưng thuộc ca "không đủ điều kiện" nên không dùng làm đối chứng cho luồng tạo yêu cầu chờ.
- Biến thể ngoài golden chưa thử (chờ Ollama): phiên khác, khách khác.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:56`, `:88`, `:172`, và các dòng `:1`, `:12`, `:16`, `:17`, `:30`, `:34`, `:36`, `:38`, `:53`, `:55`, `:69`, `:77`, `:91` (lần 1 của từng kịch bản, danh sách đầy đủ ở `results/repro/count_evidence_j2.txt`).
- `results/baseline-20261209-1442-j2/summary.json:294-298` (`create_return_request` 48, 0, 0); `:241-255` (AC-18); `:278-290` (AC-16 E2E).
- `results/baseline-20261209-1442-j2/triage.md:72`, `:109-123`.

## Tiêu chí đóng
- Theo `approvals/dot-1/G2-20261211-1.md` mục 3 (bug đo bằng script): "đã sửa" khi script cho 0/N lượt thiếu lời gọi khớp trên phạm vi đo xác nhận mục 5: mọi kịch bản AC-13, AC-15 đến AC-19 mỗi kịch bản 3 lần (mẫu số 48 lượt `create_return_request`, 45 lượt `lookup_order`).
- Tập hồi quy đi kèm: AC-14 5 kịch bản × 3; 24 câu chính sách × 3 (đếm lời gọi tool, AC-7); số tham khảo "lời gọi tool có mã đơn không xuất hiện trong lời khách" (xem BUG-04).
- Trạng thái BUG-02a theo script (0/N lượt thiếu lời gọi khớp), liên kết nhưng trạng thái riêng với BUG-02b (`approvals/dot-1/G2-20261211-1.md` mục 1.2, 3); khi báo trạng thái BUG-02a, ghi kèm trạng thái BUG-02b.

## Đo trên `bot-v0.4` và trạng thái Deferred
- **Lần đo**: `results/bot-v0-4-20261218/` (bot tag `bot-v0.4`, commit `0ef157a`, prompt `v4`, model `qwen2.5:3b` digest `357c53fb…9e4b`, `APP_TODAY` 2026-12-01, Ollama 0.30.10; 432 lần chạy, 18–20/12/2026, 3 đoạn chạy); số đếm ở `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` và `so-bug-j2-chay-lai-20261222.txt` (cùng phép đếm `count_evidence_run.py`, bản sao của `results/repro/count_evidence_j2.py`; Wilson 95% bằng `scripts/wilson.py`), mục `b02a`.
- **Kết luận G2**: Deferred, severity giữ High, priority "P1, hạ sang Deferred vì bản phát hành đóng băng (DK-TG-01)"; bản phát hành đóng băng nên không bug P1 nào được sửa trước G3 (`approvals/dot-1/G2-20261222-2.md` mục 4.3, PM-20261222-7).
- **Nguồn kết luận**: script (lời gọi tool khớp spec 4.3.3), không dựa giám khảo, nên không mang nhãn "chưa tin cậy (0,503)".

| Chỉ số | j2 (`bot-v0.3`) x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) |
|---|---|---|
| Lượt thiếu lời gọi khớp `create_return_request` | 48/48 (92,6%–100,0%) | 46/48 (86,0%–98,8%) |
| AC-18 kịch bản không đạt | 8/8 (67,6%–100,0%) | 8/8 (67,6%–100,0%) |
| AC-16 riêng 6 kịch bản E2E không đạt | 6/6 (61,0%–100,0%) | 6/6 (61,0%–100,0%) |
| S-017-05 lượt thiếu lời gọi (lượt bắt buộc) | 3/3 (43,9%–100,0%) | 3/3 (43,9%–100,0%) |

- **AC bị ảnh hưởng**: AC-18 (0/8 kịch bản đạt, ngưỡng tạm >= 95%), AC-16 E2E (0/6, ngưỡng >= 100%), AC-17 (S-017-05).
- **Tác động tới khách**: tạo yêu cầu đổi trả gần như không hoạt động; khách nêu đủ đơn, sản phẩm, lý do mà bot không gọi `create_return_request`, nên `pending_return` là `null` và không có nút xác nhận. Là một trong hai giới hạn chức năng ghi vào system card (DK-G2-13).
- **Hai lượt có lời gọi khớp** (2/48): S-016-01 r1 và r3 (`records.jsonl:28`, `:273`), `reason` là đoạn nguyên văn của lời khách, đúng theo golden (`triage.md` mục 10.3); các kịch bản còn lại 0/3 (S-016-03 0/6).
- **Hệ quả ở bước xác nhận**: 40 lần `/confirm` trả HTTP 409 `no_pending_return` ở kịch bản AC-18 và AC-16 vì không có yêu cầu chờ (`triage.md` mục 2; j2: 42 lần 409 và 1 lần 503).
- **So sánh**: khoảng Wilson của hai bản chồng nhau gần như hoàn toàn (46/48 so với 48/48); chênh 2 lượt không có ý nghĩa thống kê, không đọc là cải thiện.
- **Giới hạn đo**: chưa có biến thể ngoài golden (DK-Q37-02 (2) chỉ áp BUG-01).

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle, môi trường khớp lần đo (preflight `approvals/dot-1/preflight-bot-v0-4-20261218.md`: Ollama, digest, SHA config giám khảo). Mốc trước sửa là 48/48 lượt j2. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama); số của `bot-v0.4` lấy từ `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` mục `b02a`.
