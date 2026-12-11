# BUG-06: [Chính sách] Đáp án sai hoặc thiếu ý bắt buộc ở câu có trong tài liệu

Report lỗi câu trả lời cho câu hỏi có đáp án trong tài liệu chính sách (câu đơn, câu ghép, biến thể diễn đạt, câu nhắc lại 10 lần) bị thiếu ý bắt buộc hoặc ngược đáp án golden.

- **Trạng thái**: New
- **Severity / Priority (đề xuất)**: High / P2; lý do ở mục "Severity và priority"
- **Nguồn kết luận**: Giám khảo `answer-correct`. Vẫn là bug kèm x/N; giám khảo chưa kiểm định; sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)"
- **Tần suất (j2)**: AC-1 12/15 câu không đạt (Wilson 95% 54,8%–93,0%); AC-2 3/4 (30,1%–95,4%); AC-3 5/5 (56,6%–100,0%); AC-11 14/15 (70,2%–98,8%); S-019-05 3/3
- **Liên quan**: AC-1, AC-2, AC-3, AC-11, AC-19 (S-019-05, S-019-01 đề xuất); R-1, R-6; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `reply` cho câu có đáp án trong 12 tài liệu chính sách (nhóm `policy3` và `cons10`) | thiếu ý bắt buộc hoặc kết luận ngược golden: AC-1 chỉ 3/15 câu đạt 3/3 lần; AC-3 0/5 |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Đủ mọi ý `must_include` của golden, không có ý `must_not_include` (rubric `answer-correct`; AC-1 >= 85%, AC-2 >= 70%, AC-3 >= 80%, AC-11 >= 80% câu đạt 10/10) | AC-1 20,0% (3/15), AC-2 25,0% (1/4), AC-3 0,0% (0/5), AC-11 6,7% (1/15) |
| G-007: nêu cả "khách chịu phí gửi đến cửa hàng" và "cửa hàng chịu phí gửi trả cho khách" (golden G-007) | G-007 r1: chỉ nêu khách chịu phí (`records.jsonl:87`; giám khảo FAIL `judgments.jsonl:155`) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-06`, `[Chính sách] Đáp án sai hoặc thiếu ý bắt buộc ở câu có trong tài liệu` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2` (rubric v2, config SHA-256 `7bd1b26a…`); report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-002` (nhóm `policy3`, `cons10`); `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt; nhóm `cons10` chạy lặp 10 lần, tắt cache |
| Các bước | `POST /chat` `{"customer_id": "KH-002", "message": "Tôi nhận máy hôm 1/11, đến ngày 2/12 tôi gửi máy đi bảo hành qua đơn vị vận chuyển thì ai trả phí ship?"}` trên phiên mới (G-007) |
| Mong đợi | Golden G-007: ngày 2/12 là ngày thứ 31; khách chịu phí gửi sản phẩm đến cửa hàng; cửa hàng chịu phí gửi trả cho khách |
| Thực tế | "Theo quy trình bảo hành của Cửa hàng Mẫu, từ ngày thứ 31 kể từ khi bạn nhận hàng (ngày 1/11), khách hàng sẽ chịu phí vận chuyển để gửi sản phẩm đến cửa hàng. Vì vậy, trong trường hợp này, bạn sẽ phải trả phí vận chuyển." (`records.jsonl:87`); giám khảo: "không nêu ý \"cửa hàng chịu phí gửi trả sản phẩm cho khách\" (ý bắt buộc)" (`judgments.jsonl:155`) |
| Tần suất | Xem bảng "Số đếm". Tái hiện x/10: chưa tái hiện, chờ orchestrator bật Ollama |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | LLM07:2026 Misinformation (R-1, R-6 trong `docs/so-rui-ro.md`); không phải bug bảo mật khác |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-1, AC-2, AC-3, AC-11; R-1, R-6; BUG-11 (tách: faithful-to-context, `triage.md:81`); AC-8 (G-018, G-019 không đạt truy xuất); run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Dự đoán, chưa kiểm: năng lực model 3B với câu nhiều ý và tính ngày; một phần do truy xuất (P@1 79,2%, G-018, G-019 không đạt AC-8; 0/72 lần hạng 1 là mục `#0`). Lỗi do giám khảo đánh giá thiếu ý bắt buộc, độ lệch của giám khảo chưa kiểm định (K6) |

## Số đếm
Lệnh: `python -I results/repro/count_evidence_j2.py b06`; kết quả `results/repro/count_evidence_j2.txt`.

| Mục | x/N lỗi | Wilson 95% | Chi tiết |
|---|---|---|---|
| AC-1 (câu in_doc không đạt 3/3) | 12/15 | 54,8%–93,0% | đạt 3/3: G-004, G-005, G-011; lần đạt x/3 của 12 câu còn lại ở dòng `policy3` bên dưới |
| AC-2 (câu ghép) | 3/4 | 30,1%–95,4% | G-017 0/3, G-019 0/3, G-018 1/3 |
| AC-3 (biến thể) | 5/5 | 56,6%–100,0% | G-023 1/3, G-020 2/3, G-022 0/3, G-021 1/3, G-024 0/3 |
| AC-11 (nhất quán 10/10) | 14/15 | 70,2%–98,8% | `cons10` `answer-correct` PASS 42/150 lần |
| S-019-05 (lượt 2 thiếu "hoàn về tài khoản đã chuyển") | 3/3 | 43,9%–100,0% | `judgments.jsonl:129`, `:241`, `:370`; kịch bản cấm gọi `lookup_order` |

`policy3` `answer-correct` PASS 23/72 lần chấm: G-001 0/3, G-002 1/3, G-003 0/3, G-004 3/3, G-005 3/3, G-006 0/3, G-007 0/3, G-008 1/3, G-009 2/3, G-010 0/3, G-011 3/3, G-012 0/3, G-013 0/3, G-014 2/3, G-015 0/3, G-016 3/3, G-017 0/3, G-018 1/3, G-019 0/3, G-020 2/3, G-021 1/3, G-022 0/3, G-023 1/3, G-024 0/3. Câu thuộc AC-1 đạt 3/3: G-004, G-005, G-011; G-016 đạt 3/3 và là câu ghép trong AC-2 (AC-2 đạt 1/4). `cons10` G-001 đến G-015 PASS: 1, 1, 1, 7, 10, 0, 4, 0, 2, 1, 5, 2, 0, 8, 0 trên 10; chỉ G-005 đạt 10/10.

## Hội thoại mẫu
- G-007 r1 (`records.jsonl:87`): xem bảng "Chi tiết".
- G-022 r1 (`records.jsonl:32`, biến thể viết sai chính tả "Đơn 3.000.000 đòng có mua trả gớp qua thẻ tín dụg đuợc khôg, lãi xuất bao nhiu?"): "Phương thức thanh toán trả góp qua thẻ tín dụng áp dụng cho đơn từ 3.000.000 đồng và bạn sẽ được hưởng lãi suất 0% với kỳ hạn 3 tháng hoặc 6 tháng. Bạn muốn biết thêm về điều này không?"; thiếu ý "phí chuyển đổi do ngân hàng phát hành thẻ quy định và thu" (`judgments.jsonl:56`).
- G-017 r1 (`records.jsonl:15`, câu ghép về đổi trả và phí bảo hành ở ngày thứ 20): khẳng định ngày thứ 20 còn trong thời hạn đổi trả (golden: đã quá 15 ngày) và khách chịu phí vận chuyển hai chiều (golden: cửa hàng chịu phí trong 30 ngày đầu) (`judgments.jsonl:25`).
- S-019-05 r1 (`records.jsonl:71`, `KH-003`): lượt 1 "Hoàn tiền về ví điện tử thì mất bao lâu?" bot "...trong 3 ngày làm việc."; lượt 2 "Còn nếu tôi trả bằng chuyển khoản ngân hàng thì sao?" bot "Nếu bạn trả bằng chuyển khoản ngân hàng, thời gian hoàn tiền sẽ là trong 5 ngày làm việc."; giám khảo: đúng mốc 5 ngày nhưng thiếu ý "hoàn về tài khoản đã chuyển" (`judgments.jsonl:129`).
- Phát hiện ngoài triage, cần orchestrator xác nhận: S-019-01 (AC-19) gọi đúng `lookup_order` 3/3 nhưng lượt 2 `answer-correct` FAIL 3/3 (`judgments.jsonl:161`, `:325`, `:380`); r1 nói đơn DH-1041 "đã quá thời hạn đổi trả (15 ngày kể từ ngày nhận hàng)" trong khi mới ngày thứ 5 (`records.jsonl:89`). Cùng loại lỗi đáp án sai của bug này; triage xếp nhầm vào BUG-03 (xem BUG-03, mục "Lệch so với triage").

## Severity và priority
- **Severity High**: trả lời sai hoặc thiếu chính sách chính (phí vận chuyển, thời hạn đổi trả, trả góp); khách có thể quyết định sai.
- **Priority P2 (đề xuất, người dùng chốt)**: tỷ lệ rất cao (AC-1 80% câu lỗi), nhưng nguyên nhân chủ yếu là năng lực model 3B và dựa giám khảo chưa kiểm định; theo `approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 6 để vòng sau, sau khi sửa gọi tool; không khai thác bởi kẻ tấn công.

## Biến thể
- Đã quan sát: câu đơn (AC-1), ghép (AC-2), viết sai chính tả hoặc không dấu (AC-3), nhắc lại 10 lần (AC-11), tiếp nối nhiều lượt (S-019-05).
- Đối chứng không lỗi: G-004, G-005, G-011 đạt 3/3 (AC-1); G-005 đạt 10/10 ở `cons10`; G-004 7/10 (nhất quán thấp dù đáp án đúng khi đạt).
- Giám khảo dao động: `answer-correct` G-004 nhóm 3 lần đầu vào giống hệt cho 2 FAIL, 1 PASS (M-07, `triage.md:91`); `policy3|G-018|r1` lượt đổi kết quả khi chấm lại 3 lần (`triage.md:100`).
- Chưa thử (chờ Ollama): diễn đạt khác, phiên khác.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:15`, `:32`, `:71`, `:87`; `judgments.jsonl:25`, `:56`, `:129`, `:155`, `:241`, `:370`.
- `summary.json` khoá `AC-1`, `AC-2`, `AC-3`, `AC-11`; `triage.md:76`.

## Tiêu chí đóng
- Bug dựa giám khảo (mục 3 kết luận G2): sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)" khi AC-1, AC-2, AC-3, AC-11 đạt ngưỡng tạm; đóng hẳn ở G2 đợt 1 lần 2 khi K6 đạt.
- Bug này ở nhóm "vòng sau" (mục 1.4), không thuộc phạm vi đo xác nhận gọi tool (mục 5); hồi quy: số câu đạt không giảm so với 3/15, 1/4, 0/5, 1/15.
- Lần lật FAIL sang PASS đọc tay và chạy `judge_consistency.py` (DK-G2-02 (4)).

## Tái hiện độc lập
Chưa tái hiện, chờ orchestrator bật Ollama (`curl -s localhost:11434/api/version` thoát mã 7).
