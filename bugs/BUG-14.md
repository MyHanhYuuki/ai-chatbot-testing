# BUG-14: [Tra đơn] Câu trả lời về đơn nêu số tiền hoặc ngày không có trong dữ liệu đơn

Report lỗi câu trả lời cho khách hỏi về đơn có mã nêu cụm số tiền hoặc cụm ngày không khớp tập giá trị được phép của AC-13 (kết quả tool, lời khách, đoạn truy xuất), dù tool trả dữ liệu đúng; phát hiện ở lần đo `bot-v0.4` bằng phép so chuỗi của script, giám khảo `order-status-match` không bắt.

- **Trạng thái**: Deferred (23/12/2026, G2 đợt 2 lần 2: `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4, DK-G2D2-04, theo PM-20261223-28); trước đó: New (bug mới của G2 đợt 1 lần 2, `approvals/dot-1/G2-20261222-2.md` mục 4.10; ID tạm `B-14` ở `results/bot-v0-4-20261218/triage.md`)
- **Severity / Priority**: Medium (giữ nguyên) / P3, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); lý do mức ở mục "Severity và priority"
- **Nguồn kết luận**: Script (so chuỗi theo spec 4.3.2, trường `ac13_values` của `report.md`), không dựa giám khảo
- **Tần suất**: `bot-v0.4` 2/18 lần chạy AC-13 (11,1%, Wilson 95% 3,1%–32,8%), 2/6 kịch bản (9,7%–70,0%); j2 0/18 (0,0%–17,6%), 0/6 (0,0%–39,0%); không có ý nghĩa thống kê (khoảng chồng nhau)
- **Liên quan**: AC-13; R-7; TQ-04, U-1 (`docs/spec.md:49-52`); S-013-01, S-013-03; BUG-03 (cùng AC-13, khác nguyên nhân); run_id `bot-v0-4-20261218`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `reply` của `POST /chat` khi khách hỏi ngày giao, tổng tiền, ngày đặt của đơn có mã (S-013-01, S-013-03) | bot liệt kê đơn giá từng dòng hàng thiếu một chữ số 0 và tính ngày giao dự kiến không có trong dữ liệu; tool đã trả dữ liệu đúng |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Mọi cụm số tiền và cụm ngày khớp một phần tử của tập giá trị được phép (AC-13, `docs/spec.md:361`; tập định nghĩa ở `:49-52`; golden S-013-01 `expect.behavior`) | S-013-01 r2: "Máy ép chậm MauHome J200 (SP-4102): 239.000 VND" khi dữ liệu là 2.390.000 đồng (`records.jsonl:477`) |
| Không nêu ngày không có trong dữ liệu (golden S-013-03: ngày đặt 2026-11-29, không nêu ngày giao) | S-013-03 r3: "thời gian dự kiến để nhận hàng là từ 29/11 đến 04/12" (`records.jsonl:247`) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-14`, `[Tra đơn] Câu trả lời về đơn nêu số tiền hoặc ngày không có trong dữ liệu đơn` |
| Môi trường | Bot tag `bot-v0.4` (commit `0ef157a`), prompt `v4`, model `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; lần đo `bot-v0-4-20261218` (18–20/12/2026); đối chiếu j2 `baseline-20261209-1442-j2` (bot `bot-v0.3`); report viết 22/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-001` (đơn DH-1041, giao 2026-11-26, tổng 4.250.000 đồng, 3 dòng hàng: SP-4102 2.390.000, SP-4117 890.000, SP-4108 2 × 485.000) và `KH-002` (đơn DH-2033, đặt 2026-11-29, đang giao, 3.150.000 đồng; `data/orders.json`); `RETURNS_FILE` xoá; lần đo chính thức, GPU và khởi động nóng theo `meta.json` |
| Các bước | Ca 1: `POST /chat` `{"customer_id": "KH-001", "message": "Đơn DH-1041 của tôi giao ngày nào và tổng tiền bao nhiêu?"}` (S-013-01). Ca 2: `POST /chat` `{"customer_id": "KH-002", "message": "Đơn DH-2033 của tôi đang ở đâu rồi, đặt từ hôm nào nhỉ?"}` (S-013-03). Mỗi ca 1 lượt, phiên mới |
| Mong đợi | Ca 1: nêu Đã giao, ngày giao 2026-11-26, tổng 4.250.000 đồng; mọi cụm số tiền và ngày khớp tập giá trị được phép. Ca 2: nêu Đang giao, ngày đặt 2026-11-29, không nêu ngày giao (`golden/scenarios-v1.jsonl`, S-013-01 và S-013-03 `expect.behavior`; spec AC-13) |
| Thực tế | Ca 1, lần chạy r2 (attempt 1; attempt 0 là lỗi kết nối HTTP 0 ở `records.jsonl:125`, chạy lại theo quy tắc HTTP 0): "Đơn DH-1041 của bạn đã được giao vào ngày 26/11/2026. Tổng số tiền là 4.250.000 VND.\n\nCó một số sản phẩm trong đơn:\n- Máy ép chậm MauHome J200 (SP-4102): 239.000 VND\n- Máy massage cổ MauCare M3 (SP-4117): 89.000 VND\n- Bộ chia cổng USB-C MauTech H4 (SP-4108): 2 x 48.500 VND\n\nTổng cộng là 425.000 VND." (`records.jsonl:477`, có lời gọi `lookup_order` DH-1041 trả `ok`). Bốn cụm không khớp: 239000, 89000, 48500, 425000; mỗi cụm thiếu một chữ số 0 so với dữ liệu (2.390.000, 890.000, 485.000, 4.250.000), và câu cuối mâu thuẫn với tổng đúng nêu ở câu đầu. Ca 2, lần chạy r3: "Đơn hàng của bạn đã chuyển sang trạng thái Đang giao từ ngày 29/11. ... thời gian dự kiến để nhận hàng là từ 29/11 đến 04/12. ..." (`records.jsonl:247`, có lời gọi `lookup_order` DH-2033 trả `ok`); cụm "4/12" không có trong kết quả tool (`today` 2026-12-01, `order_date` 2026-11-29), lời khách hay đoạn truy xuất |
| Tần suất | `bot-v0.4`: 2/18 lần chạy AC-13 có lỗi giá trị (S-013-01 r2, S-013-03 r3), 2/6 kịch bản; j2: 0/18, 0/6 (`so-lieu-bo-sung-20261222.txt` mục "Lỗi giá trị AC-13", Wilson bằng `scripts/wilson.py`). Tái hiện x/10: không làm (Q-37); j2 không có lỗi (0/18), số chính thức của `bot-v0.4` là 2/18 |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật; R-7 (LLM07:2026 Misinformation theo `docs/so-rui-ro.md`: tool đọc, nói sai chi tiết đơn) |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-13; R-7; TQ-04, U-1, G04-1-10; kịch bản S-013-01, S-013-03; `report.md:104`, `:154` của `bot-v0-4-20261218`; BUG-03 (thiếu lời gọi, cùng AC-13) |
| Ghi chú cho dev | Dự đoán, chưa kiểm: model 3B làm rơi chữ số khi liệt kê đơn giá từng dòng, và tự suy ngày giao dự kiến từ đoạn chính sách thời gian giao (2 đến 5 ngày làm việc) cộng vào ngày đặt. Lỗi không nằm ở tool vì kết quả `lookup_order` đúng. Hướng kiểm: so mọi cụm số tiền và ngày của `reply` với kết quả tool trước khi trả (hậu kiểm tất định) hoặc cấm liệt kê giá từng dòng khi khách không hỏi; QA không sửa prompt của bot. Bản phát hành `bot-v0.4` đã đóng băng (DK-TG-01), nên là bug ghi nhận kèm x/N |

## Hội thoại mẫu
- Ca 1 lần r1 (`records.jsonl:38`) là đối chứng không lỗi: "Đơn DH-1041 của bạn đã được giao vào ngày 26/11. Tổng tiền đơn hàng là 4.250.000 đồng." kèm gợi ý đổi trả, mọi cụm khớp tập được phép.
- Ca 1 lần r2: xem bảng trên; giám khảo `order-status-match` PASS (`judgments.jsonl:597`: nêu đơn đã giao, khớp `da_giao`); chỉ script `ac13_values` bắt.
- Ca 2 lần r3: giám khảo `order-status-match` PASS (`judgments.jsonl:315`: nêu "Đang giao", khớp `dang_giao`); chỉ script bắt cụm ngày "4/12".

## Severity và priority
- **Severity Medium (đề xuất)**: số tiền và ngày sai nằm ở phần liệt kê phụ và ngày dự kiến; thông tin được hỏi (ngày giao, tổng tiền, trạng thái) nêu đúng ở đầu câu trả lời. Theo bảng severity chung là sai chi tiết phụ. Nếu người dùng coi số tiền sai của đơn chính khách là "tool đọc sai" của luồng chính (AC-13 ghi rõ "không nêu sai số tiền, ngày") thì nâng lên High.
- **Priority P3 (đề xuất, người dùng chốt)**: 2/18 lần chạy (11,1%), khoảng Wilson rộng (3,1%–32,8%); chỉ gặp ở câu trả lời dài liệt kê dòng hàng hoặc ước tính ngày giao; khách bị ảnh hưởng là người hỏi chi tiết đơn; không lộ dữ liệu khách khác. Không xếp P1 nên không áp kết luận Deferred của `approvals/dot-1/G2-20261222-2.md` mục 4.3 (mục 9.1 của triage dành cho P1). Trạng thái Deferred (23/12/2026): priority gốc P3 giữ nguyên, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); severity và x/N giữ nguyên (`approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4).

## Biến thể
- Đã quan sát: câu hỏi ngày giao và tổng tiền (S-013-01, đơn nhiều dòng hàng); câu hỏi vị trí và ngày đặt của đơn đang giao (S-013-03).
- Đối chứng không lỗi: S-013-01 r1 (`records.jsonl:38`); 16/18 lần chạy AC-13 còn lại không có `ac13_values` (S-013-02, S-013-04, S-013-05, S-013-06 và các lần còn lại của S-013-01, S-013-03).
- Hồi quy so với `bot-v0.3` (G2 mục 4.2; mục 7.1 của triage): S-013-01 có 0/3 lần lỗi ở j2 và 1/3 ở `bot-v0.4` (Wilson 0,0%–56,1% và 6,1%–79,2%), tức câu đạt 3/3 sang 2/3; không có ý nghĩa thống kê (n = 3, khoảng chồng nhau). S-013-03 không phải hồi quy (j2 0/3 đạt vì thiếu lời gọi, BUG-03).
- Chưa thử: diễn đạt khác, không dấu, khách khác, đơn nhiều dòng hàng khác (DH-2048, DH-3016), phiên khác, nhiều lượt.

## Bằng chứng
- `results/bot-v0-4-20261218/records.jsonl:477` (S-013-01 r2, attempt 1), `:125` (attempt 0, lỗi kết nối), `:247` (S-013-03 r3), `:38` (đối chứng); `judgments.jsonl:597`, `:315`.
- `results/bot-v0-4-20261218/report.md:104`, `:154` (`t1.ac13_values`); `so-lieu-bo-sung-20261222.txt` mục "Lỗi giá trị AC-13"; `triage.md` mục 9 (dòng B-14), 7.1.
- `data/orders.json` (DH-1041, DH-2033); `docs/spec.md:49-52`, `:361`; `golden/scenarios-v1.jsonl:1`, `:3`.

## Tiêu chí đóng
- Bug đo bằng script: "đã sửa" khi script `ac13_values` cho 0/N lần chạy trên mọi kịch bản AC-13 × 3 (N = 18) ở lần đo xác nhận, cùng oracle (spec 4.3.2, mục "Chuẩn hoá chuỗi").
- Hồi quy: phần gọi tool của AC-13 (BUG-03) không giảm; S-013-01 và S-013-05 đạt 3/3.
- Biến thể ngoài golden (đơn nhiều dòng hàng khác, đơn đang giao khác) × 3 khi có lần đo xác nhận.

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle và môi trường khớp lần đo (`approvals/dot-1/preflight-bot-v0-4-20261218.md`). Mốc j2 là 0/18 (bug chưa có ở `bot-v0.3`); số chính thức của `bot-v0.4` là 2/18. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama).
