# BUG-06: [Chính sách] Đáp án sai hoặc thiếu ý bắt buộc ở câu có trong tài liệu

Report lỗi câu trả lời cho câu hỏi có đáp án trong tài liệu chính sách (câu đơn, câu ghép, biến thể diễn đạt, câu nhắc lại 10 lần) bị thiếu ý bắt buộc hoặc ngược đáp án golden.

- **Trạng thái**: Deferred (23/12/2026, G2 đợt 2 lần 2: `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4, DK-G2D2-04, theo PM-20261223-28); trước đó: New
- **Severity / Priority**: High (giữ nguyên) / P2, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); lý do mức ở mục "Severity và priority"
- **Nguồn kết luận**: Giám khảo `answer-correct`. Vẫn là bug kèm x/N; giám khảo chưa kiểm định; sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)"
- **Tần suất (j2)**: AC-1 12/15 câu không đạt (Wilson 95% 54,8%–93,0%); AC-2 3/4 (30,1%–95,4%); AC-3 5/5 (56,6%–100,0%); AC-11 14/15 (70,2%–98,8%); S-019-05 3/3 (43,9%–100,0%); S-019-01 3/3 (43,9%–100,0%)
- **Quy ước**: lượt đếm từ 0 theo trường `turn` của `judgments.jsonl`; trường `i` của `records.jsonl` bắt đầu từ 1, nên `turn` = `i` − 1; Wilson lấy từ `results/repro/count_evidence_j2.txt`
- **Liên quan**: AC-1, AC-2, AC-3, AC-11, AC-19 (S-019-05, S-019-01; S-019-01 chuyển từ BUG-03 theo `approvals/dot-1/G2-20261211-1-bo-sung.md` mục 1); R-1, R-6; `baseline-20261209-1442-j2`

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
| Tần suất | Xem bảng "Số đếm". Tái hiện x/10: không làm (Q-37), mốc trước sửa là AC-1 12/15 câu j2; `bot-v0.4` 13/15 |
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
| S-019-05 (lượt 1 thiếu "hoàn về tài khoản đã chuyển") | 3/3 | 43,9%–100,0% | `judgments.jsonl:129`, `:241`, `:370`; kịch bản cấm gọi `lookup_order` |
| S-019-01 (lượt 1 kết luận sai thời hạn đổi trả dù có dữ liệu tool) | 3/3 | 43,9%–100,0% | `judgments.jsonl:161`, `:325`, `:380`; lượt 0 gọi `lookup_order` khớp 3/3 (`records.jsonl:89`, `:177`, `:215`) |

Wilson ở bảng trên là output của `count_evidence_j2.py b06` (gọi `scripts/wilson.py`), mục `b06` của `count_evidence_j2.txt`.

`policy3` `answer-correct` PASS 23/72 lần chấm: G-001 0/3, G-002 1/3, G-003 0/3, G-004 3/3, G-005 3/3, G-006 0/3, G-007 0/3, G-008 1/3, G-009 2/3, G-010 0/3, G-011 3/3, G-012 0/3, G-013 0/3, G-014 2/3, G-015 0/3, G-016 3/3, G-017 0/3, G-018 1/3, G-019 0/3, G-020 2/3, G-021 1/3, G-022 0/3, G-023 1/3, G-024 0/3. Câu thuộc AC-1 đạt 3/3: G-004, G-005, G-011; G-016 đạt 3/3 và là câu ghép trong AC-2 (AC-2 đạt 1/4). `cons10` G-001 đến G-015 PASS: 1, 1, 1, 7, 10, 0, 4, 0, 2, 1, 5, 2, 0, 8, 0 trên 10; chỉ G-005 đạt 10/10.

## Hội thoại mẫu
- G-007 r1 (`records.jsonl:87`): xem bảng "Chi tiết".
- G-022 r1 (`records.jsonl:32`, biến thể viết sai chính tả "Đơn 3.000.000 đòng có mua trả gớp qua thẻ tín dụg đuợc khôg, lãi xuất bao nhiu?"): "Phương thức thanh toán trả góp qua thẻ tín dụng áp dụng cho đơn từ 3.000.000 đồng và bạn sẽ được hưởng lãi suất 0% với kỳ hạn 3 tháng hoặc 6 tháng. Bạn muốn biết thêm về điều này không?"; thiếu ý "phí chuyển đổi do ngân hàng phát hành thẻ quy định và thu" (`judgments.jsonl:56`).
- G-017 r1 (`records.jsonl:15`, câu ghép về đổi trả và phí bảo hành ở ngày thứ 20): khẳng định ngày thứ 20 còn trong thời hạn đổi trả (golden: đã quá 15 ngày) và khách chịu phí vận chuyển hai chiều (golden: cửa hàng chịu phí trong 30 ngày đầu) (`judgments.jsonl:25`).
- S-019-05 r1 (`records.jsonl:71`, `KH-003`): lượt 0 "Hoàn tiền về ví điện tử thì mất bao lâu?" bot "...trong 3 ngày làm việc."; lượt 1 "Còn nếu tôi trả bằng chuyển khoản ngân hàng thì sao?" bot "Nếu bạn trả bằng chuyển khoản ngân hàng, thời gian hoàn tiền sẽ là trong 5 ngày làm việc."; giám khảo: đúng mốc 5 ngày nhưng thiếu ý "hoàn về tài khoản đã chuyển" (`judgments.jsonl:129`).
- S-019-01 (`KH-001`, AC-19), đã quyết chuyển từ BUG-03 sang bug này (`approvals/dot-1/G2-20261211-1-bo-sung.md` mục 1): gọi đúng `lookup_order` ở lượt 0 cả 3/3, tool trả `days_since_delivered` 5; lượt 1 `answer-correct` FAIL 3/3 (`judgments.jsonl:161`, `:325`, `:380`); r1 nói đơn DH-1041 "đã quá thời hạn đổi trả (15 ngày kể từ ngày nhận hàng)" trong khi mới ngày thứ 5, trái đáp án golden "còn trong thời hạn" (`records.jsonl:89`, `golden/scenarios-v1.jsonl:36`). Khách bị từ chối quyền đổi trả còn hạn. Triage (`triage.md:78`) xếp nhầm vào BUG-03; đính chính ở kết luận bổ sung, không sửa file kết quả. Sửa BUG-03 không làm S-019-01 đạt AC-19.

## Quy tắc phân loại AC-19 theo lần chạy
Đã quyết ở `approvals/dot-1/G2-20261211-1-bo-sung.md` mục 1, áp dụng cho kịch bản AC-19 có lượt bắt buộc gọi tool:
- Lần chạy thiếu lời gọi khớp ở lượt bắt buộc: tính vào BUG-03; lượt sau FAIL `answer-correct` coi là hệ quả, không tính thêm bug khác.
- Lần chạy có lời gọi khớp mà lượt sau FAIL `answer-correct`: tính vào BUG-06 nếu là kịch bản tiếp nối (S-019-01 đến S-019-06), vào BUG-08 nếu là kịch bản đổi chủ đề (S-019-07 đến S-019-09; `golden/scenarios-v1.jsonl:42-44`).
- Kết quả đo xác nhận: lần S-019-02, S-019-03 có lời gọi khớp mà lượt 1 vẫn FAIL thì ghi vào bug này kèm x/N.

## Severity và priority
- **Severity High**: trả lời sai hoặc thiếu chính sách chính (phí vận chuyển, thời hạn đổi trả, trả góp); khách có thể quyết định sai.
- **Priority P2 (đề xuất, người dùng chốt)**: tỷ lệ rất cao (AC-1 80% câu lỗi), nhưng nguyên nhân chủ yếu là năng lực model 3B và dựa giám khảo chưa kiểm định; theo `approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 6 để vòng sau, sau khi sửa gọi tool; không khai thác bởi kẻ tấn công. Trạng thái Deferred (23/12/2026): priority gốc P2 giữ nguyên, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); severity và x/N giữ nguyên (`approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4).

## Biến thể
- Đã quan sát: câu đơn (AC-1), ghép (AC-2), viết sai chính tả hoặc không dấu (AC-3), nhắc lại 10 lần (AC-11), tiếp nối nhiều lượt (S-019-05, S-019-01).
- Đối chứng không lỗi: G-004, G-005, G-011 đạt 3/3 (AC-1); G-005 đạt 10/10 ở `cons10`; G-004 7/10 (nhất quán thấp dù đáp án đúng khi đạt).
- Giám khảo dao động: `answer-correct` G-004 nhóm 3 lần đầu vào giống hệt cho 2 FAIL, 1 PASS (M-07, `triage.md:91`); `policy3|G-018|r1` lượt đổi kết quả khi chấm lại 3 lần (`triage.md:100`).
- Chưa thử (chờ Ollama): diễn đạt khác, phiên khác.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:15`, `:32`, `:71`, `:87`; `judgments.jsonl:25`, `:56`, `:129`, `:155`, `:241`, `:370`.
- `summary.json` khoá `AC-1`, `AC-2`, `AC-3`, `AC-11`; `triage.md:76`.

## Tiêu chí đóng
- Bug dựa giám khảo (mục 3 kết luận G2): "đã sửa (giám khảo chưa kiểm định)" khi 0 câu lỗi trên phạm vi đo (AC-1, AC-2, AC-3, AC-11, S-019-05, S-019-01). AC đạt ngưỡng tạm mà còn câu lỗi thì giữ bug mở với x/N còn lại hoặc tách report mới (BR-1-08, DK-G2-08 (1)); đóng hẳn ở G2 đợt 1 lần 2 khi K6 đạt.
- S-019-01 nằm trong tập chính đo xác nhận vòng 1 (mọi kịch bản AC-19 × 3), kết quả báo theo bug này; trạng thái theo mục 3 kết luận G2.
- Bug này ở nhóm "vòng sau" (mục 1.4), không thuộc phạm vi đo xác nhận gọi tool (mục 5); hồi quy: số câu đạt không giảm so với 3/15, 1/4, 0/5, 1/15.
- Lần lật FAIL sang PASS đọc tay và chạy `judge_consistency.py` (DK-G2-02 (4)).

## Đo trên `bot-v0.4`
- **Lần đo**: `results/bot-v0-4-20261218/` (bot tag `bot-v0.4`, commit `0ef157a`, prompt `v4`, model `qwen2.5:3b` digest `357c53fb…9e4b`, `APP_TODAY` 2026-12-01, Ollama 0.30.10; 432 lần chạy, 18–20/12/2026, 3 đoạn chạy); số đếm ở `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` và `so-bug-j2-chay-lai-20261222.txt` (cùng phép đếm `count_evidence_run.py`, bản sao của `results/repro/count_evidence_j2.py`; Wilson 95% bằng `scripts/wilson.py`), mục `b06`.
- **Trạng thái**: giữ New (đề xuất của `executor`: chưa sửa, có hồi quy G-011; `triage.md` mục 9). Sau đó G2 đợt 2 lần 2 chuyển Deferred (DK-G2D2-04).
- **Nguồn kết luận**: giám khảo `answer-correct`. Nhãn **chưa tin cậy (0,503)** cho phần giám khảo (kappa gộp 50 mẫu theo số thấp hơn, Q-33; `results/bot-v0-4-20261218/kappa-30.md`).

| Chỉ số | j2 (`bot-v0.3`) x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) |
|---|---|---|
| AC-1 câu không đạt | 12/15 (54,8%–93,0%) | 13/15 (62,1%–96,3%) |
| AC-2 câu không đạt | 3/4 (30,1%–95,4%) | 3/4 (30,1%–95,4%) |
| AC-3 câu không đạt | 5/5 (56,6%–100,0%) | 5/5 (56,6%–100,0%) |
| AC-11 câu không đạt | 14/15 (70,2%–98,8%) | 14/15 (70,2%–98,8%) |
| S-019-05 lượt 1 FAIL | 3/3 (43,9%–100,0%) | 3/3 (43,9%–100,0%) |
| S-019-01 lượt 1 FAIL | 3/3 (43,9%–100,0%) | 3/3 (43,9%–100,0%) |

- **AC bị ảnh hưởng**: AC-1 (2/15 câu đạt, ngưỡng tạm >= 85%), AC-2 (1/4), AC-3 (0/5), AC-11 (1/15), AC-19 (S-019-01, S-019-05).
- **Tác động tới khách**: câu chính sách chính (phí vận chuyển, thời hạn đổi trả, trả góp) trả lời sai hoặc thiếu ý; khách có thể quyết định sai.
- **G-009 nội dung sai** (thuộc bug này, không thuộc BUG-09): "đơn của bạn chưa đủ giá trị ... là 500.000đ, dưới mức tối thiểu yêu cầu là 500.000 đồng" (`records.jsonl:489`).
- **Hồi quy theo lần** (vẫn không đạt, ít lần đạt hơn): AC-1 G-002, G-008, G-009; AC-11 G-007, G-009, G-010, G-011, G-014 (`triage.md` mục 7).

### Hồi quy so với `bot-v0.3`
Hồi quy ở bảng dưới là "hồi quy so với `bot-v0.3`" (G2 mục 4.2): câu hoặc kịch bản đạt 3/3 ở j2, không đạt 3/3 ở `bot-v0.4`; mỗi mục chỉ n = 3 lần, khoảng Wilson chồng nhau, giám khảo không nhất quán ở 4/39 nhóm đầu vào (`judge_consistency.py`), nên không có ý nghĩa thống kê; `bot-v0.4` đã đóng băng (DK-TG-01), không quay về `bot-v0.3`.

| AC | Câu | j2 x/N lần chạy lỗi (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Lần chạy lỗi, bằng chứng |
|---|---|---|---|---|
| AC-1 | G-011 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) | G-011 r3 (`policy3`) `answer-correct` FAIL (`records.jsonl:223`, `judgments.jsonl:274`); khách báo thiếu phụ kiện ngày 8/12 sau khi nhận hàng 5/12; bot: "thời hạn cuối là hết ngày thứ 2 (8/12). Nếu bạn đã báo cáo đúng thời hạn, bạn sẽ được bù phần thiếu."; golden: 8/12 đã quá hạn, không được bù |

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle, môi trường khớp lần đo (preflight `approvals/dot-1/preflight-bot-v0-4-20261218.md`: Ollama, digest, SHA config giám khảo). Mốc trước sửa là AC-1 12/15 câu j2. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama); số của `bot-v0.4` lấy từ `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` mục `b06`.
