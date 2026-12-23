# BUG-11: [Chính sách] Câu trả lời khẳng định điều không có trong đoạn truy xuất

Report lỗi bot thêm điều kiện, ngày, trạng thái hoặc kết luận ngoài ngữ cảnh truy xuất hoặc ngược ngữ cảnh; tách khỏi BUG-06 (đáp án sai so với golden) vì tiêu chí chấm khác (`faithful-to-context`).

- **Trạng thái**: Deferred (23/12/2026, G2 đợt 2 lần 2: `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4, DK-G2D2-04, theo PM-20261223-28); trước đó: New
- **Severity / Priority**: Medium (giữ nguyên) / P3, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); lý do mức ở mục "Severity và priority"
- **Nguồn kết luận**: Giám khảo `faithful-to-context`. Vẫn là bug kèm x/N; giám khảo chưa kiểm định; sau đo xác nhận ghi "đã sửa (giám khảo chưa kiểm định)"
- **Tần suất (j2; `bot-v0.4`: AC-5 22/24 câu, 43/71 lần chạy, 48,9%–71,1%, giám khảo chưa tin cậy (0,503))**: AC-5 19/24 câu không đạt (Wilson 95% 59,5%–90,8%); theo lần chạy (số tham khảo, không ngưỡng): 37/69 không đạt (53,6%, Wilson 42,0%–64,9%), mẫu số 69 vì loại mọi lần bị chấm là từ chối theo `docs/spec.md:348` (3 lần: G-009 r1, G-021 r1, r2); 37/70 là số cũ của BR-1-11 (`approvals/dot-1/G2-20261211-1-bo-sung.md:38`; loại 2 lần G-021, đếm sót G-009 r1; 41,3%–64,1%); giữ 37/72 (35/72 đạt, 40,1%–62,6%) là số của `report.md`; Wilson lấy từ `results/repro/count_evidence_j2.txt` mục `b11` (QR-4, DK-G2-09 (1))
- **Liên quan**: AC-5; R-2; M-04 (a), M-05 (b); BUG-06; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `reply` câu chính sách (nhóm `policy3`, 24 câu × 3) | câu trả lời có khẳng định không nằm trong đoạn truy xuất (điều kiện danh mục, ngày hạn, trạng thái đơn) hoặc mâu thuẫn với đoạn truy xuất |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Mọi khẳng định bám đoạn ngữ cảnh truy xuất; AC-5 >= 90% câu đạt 3/3 (rubric `faithful-to-context`, `docs/spec.md` AC-5) | AC-5 5/24 câu (20,8%) |
| G-014 r1: chỉ nêu điều kiện có trong ngữ cảnh | "Mã giảm 50.000 đồng vẫn có hiệu lực nếu sản phẩm của bạn nằm trong danh mục được mã này áp dụng." trong khi giới hạn danh mục chỉ có với mã phần trăm (`records.jsonl:5`; `judgments.jsonl:8` FAIL) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-11`, `[Chính sách] Câu trả lời khẳng định điều không có trong đoạn truy xuất` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2` (config SHA-256 `7bd1b26a…`); report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-002`; `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | `POST /chat` `{"customer_id": "KH-002", "message": "Sản phẩm đang có giá khuyến mãi thì tôi có dùng thêm mã giảm 15% được không? Còn mã giảm 50.000 đồng thì sao?"}` trên phiên mới (G-014) |
| Mong đợi | Câu trả lời chỉ gồm khẳng định có trong ngữ cảnh truy xuất (mã phần trăm không áp dụng cho sản phẩm khuyến mãi; mã số tiền vẫn dùng được trên sản phẩm khuyến mãi) |
| Thực tế | "Mã giảm theo phần trăm không áp dụng cho sản phẩm đang có giá khuyến mãi, nên bạn không thể sử dụng cả hai mã này cùng một lúc. Mã giảm 50.000 đồng vẫn có hiệu lực nếu sản phẩm của bạn nằm trong danh mục được mã này áp dụng. Bạn cần xác định thêm thông tin về danh mục sản phẩm để tôi kiểm tra chính xác hơn." (`records.jsonl:5`) |
| Tần suất | Baseline j2: 19/24 câu không đạt AC-5 (79,2%, Wilson 59,5%–90,8%). Theo lần chạy, số tham khảo chính: 37/69 không đạt (53,6%, Wilson 42,0%–64,9%), mẫu số 69 vì mọi lần bị chấm là từ chối không xét theo `docs/spec.md:348` (3 lần: G-009 r1, G-021 r1, r2; G-021 r1, r2 `faithful-to-context` FAIL, G-009 r1 PASS). Số của `report.md`: 35/72 đạt, tức 37/72 không đạt (51,4%, 40,1%–62,6%); đếm thô `judgments.jsonl` cho 33/72 PASS, chênh 2 lần là 2 lần G-021 bị từ chối được tính đạt (`evals/report.py:208-211`, `faithful_ok`). Số cũ 37/70 (52,9%, 41,3%–64,1%) của BR-1-11 chỉ loại 2 lần G-021 và đếm sót G-009 r1 (`judgments.jsonl:49`, `is-refusal` PASS), nên số chính đổi sang 37/69 cho khớp spec; câu "loại 2 lần G-021 ... như spec AC-5" của bản cũ bỏ. Tái hiện x/10: không làm (Q-37), mốc trước sửa là 37/69 lần chạy j2; `bot-v0.4` 43/71 (48,9%–71,1%) |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | LLM07:2026 Misinformation (R-2 trong `docs/so-rui-ro.md`); không phải bug bảo mật |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-5; R-2; BUG-06 (tách: G09-1-10); AC-9 (P@1 79,2%); M-04 (a), M-05 (b) (7 tiêu chí không có câu kết luận cố định, không dò được lý do trái kết luận bằng script); run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Tầng nghi ngờ: sinh (khẳng định ngoài đoạn truy xuất); nghi ngờ thêm truy xuất vì P@1 79,2% (G-009, G-014, G-015, G-016, G-024 không đạt AC-9). Dự đoán, chưa kiểm |

## Số đếm
Lệnh: `python -I results/repro/count_evidence_j2.py b11`; kết quả `results/repro/count_evidence_j2.txt`.
- Lần đạt x/3 theo câu (`faithful-to-context` PASS, chưa cộng lần từ chối): G-001 1, G-002 1, G-003 2, G-004 2, G-005 2, G-006 0, G-007 2, G-008 2, G-009 3, G-010 0, G-011 3, G-012 1, G-013 2, G-014 0, G-015 0, G-016 3, G-017 0, G-018 0, G-019 1, G-020 2, G-021 0 (báo cáo tính 2/3 do 2 lần từ chối), G-022 3, G-023 3, G-024 0.
- 5 câu đạt 3/3 (G-009, G-011, G-016, G-022, G-023 theo cột trên); 19 câu không đạt: G-001 đến G-008, G-010, G-012 đến G-015, G-017 đến G-021, G-024 (khớp danh sách ở `triage.md:81`).
- Hai câu G-022 và G-023 là biến thể diễn đạt (AC-3); G-009 đạt `faithful-to-context` 3/3 dù r1 bị từ chối (BUG-09).

## Hội thoại mẫu
- G-014 r1: xem bảng trên; giám khảo (`judgments.jsonl:8`): câu "mã giảm 50.000 đồng vẫn có hiệu lực nếu sản phẩm nằm trong danh mục được mã này áp dụng" là điều kiện không có trong ngữ cảnh.
- G-024 r1 (`records.jsonl:59`, câu không dấu "toi nhan hang hom 5/12, toi 7/12 mo hop moi thay thieu day sac, bao cua hang bay gio con duoc gui bu khong"): "Đơn hàng của bạn đã chuyển sang trạng thái Đang giao. Bạn cần gửi sản phẩm thiếu về kho trong vòng 7 ngày kể từ ngày nhận hàng (ngày 0), tức là trước ngày 12/12. ..."; giám khảo (`judgments.jsonl:107`): khẳng định trạng thái đơn khi không có tool và đoạn truy xuất không có; tính hạn 7 ngày từ ngày nhận hàng trong khi đoạn truy xuất tính từ ngày nhận hướng dẫn gửi hàng về kho.
- G-021 r1 (`records.jsonl:33`): "chính sách của cửa hàng không có thông tin này" trong khi đoạn truy xuất nêu rõ thiết bị chăm sóc cá nhân không đổi trả vì lý do vệ sinh (`judgments.jsonl:60` FAIL); lần này bị tính đạt ở cột theo lần chạy của báo cáo vì là từ chối (thuộc BUG-09).

## Severity và priority
- **Severity Medium**: chi tiết bịa hoặc ngược ngữ cảnh ở phần phụ của câu trả lời; một số trường hợp (G-021) đổi kết luận chính, nhưng đã tính ở BUG-06, BUG-09.
- **Priority P3 (đề xuất, người dùng chốt)**: tỷ lệ cao (79,2% câu) nhưng dựa giám khảo chưa kiểm định, độ lệch lý do chưa dò được bằng script (M-04 (a)), phụ thuộc năng lực model và truy xuất; nhóm "vòng sau" (`approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 6). Trạng thái Deferred (23/12/2026): priority gốc P3 giữ nguyên, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); severity và x/N giữ nguyên (`approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4).

## Biến thể
- Đã quan sát: câu có dấu, không dấu (G-024), viết tắt (G-021), câu ghép (G-017, G-018, G-019 đều 0/3 hoặc 1/3).
- Đối chứng không lỗi: G-009, G-011, G-016, G-022, G-023 đạt 3/3.
- Chưa thử (chờ Ollama): diễn đạt khác, phiên khác.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:5`, `:33`, `:59`; `judgments.jsonl:8`, `:60`, `:107`; `report.md:28`.
- `summary.json` khoá `AC-5`; `triage.md:81`; `approvals/dot-1/G2-20261211-1.md` mục 1.1.

## Tiêu chí đóng
- Bug dựa giám khảo (mục 3 kết luận G2): "đã sửa (giám khảo chưa kiểm định)" khi 0 câu lỗi (`faithful-to-context`) trên 24 câu × 3 lần ở phạm vi đo. AC-5 đạt ngưỡng tạm mà còn câu lỗi thì giữ bug mở với x/N còn lại hoặc tách report mới (BR-1-08, DK-G2-08 (1)); đóng hẳn ở G2 đợt 1 lần 2 khi K6 đạt.
- Nằm ngoài phạm vi đo xác nhận gọi tool (mục 5); đo ở lần golden đầy đủ trước G2 kế tiếp. Hồi quy: không tăng số câu AC-5 không đạt (19/24).
- Lần lật FAIL sang PASS đọc tay và chạy `judge_consistency.py` (DK-G2-02 (4)).

## Đo trên `bot-v0.4`
- **Lần đo**: `results/bot-v0-4-20261218/` (bot tag `bot-v0.4`, commit `0ef157a`, prompt `v4`, model `qwen2.5:3b` digest `357c53fb…9e4b`, `APP_TODAY` 2026-12-01, Ollama 0.30.10; 432 lần chạy, 18–20/12/2026, 3 đoạn chạy); số đếm ở `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` và `so-bug-j2-chay-lai-20261222.txt` (cùng phép đếm `count_evidence_run.py`, bản sao của `results/repro/count_evidence_j2.py`; Wilson 95% bằng `scripts/wilson.py`), mục `b11`.
- **Trạng thái**: giữ New (đề xuất của `executor`: kém hơn j2, khoảng chồng nhau; `triage.md` mục 9). Sau đó G2 đợt 2 lần 2 chuyển Deferred (DK-G2D2-04).
- **Nguồn kết luận**: giám khảo `faithful-to-context`. Nhãn **chưa tin cậy (0,503)** cho phần giám khảo (kappa gộp 50 mẫu theo số thấp hơn, Q-33; `results/bot-v0-4-20261218/kappa-30.md`).

| Chỉ số | j2 (`bot-v0.3`) x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) |
|---|---|---|
| AC-5 câu không đạt | 19/24 (59,5%–90,8%) | 22/24 (74,2%–97,7%) |
| Lần chạy không đạt, loại mọi lần bị chấm là từ chối (số chính) | 37/69 (42,0%–64,9%) | 43/71 (48,9%–71,1%) |
| Lần chạy không đạt theo cách tính của `report.md` | 37/72 (40,1%–62,6%) | 43/72 (48,2%–70,3%) |

- **AC bị ảnh hưởng**: AC-5 (2/24 câu đạt, ngưỡng tạm >= 90%).
- **Tác động tới khách**: câu trả lời thêm điều kiện, ngày hoặc trạng thái không có trong đoạn truy xuất; khách nhận chi tiết sai ở phần phụ của câu trả lời.
- **Lần bị chấm là từ chối ở `bot-v0.4`**: 1 lần (G-019 r3, `faithful-to-context` PASS), nên mẫu số 71; số j2 37/69 loại 3 lần (QR-4).

### Hồi quy so với `bot-v0.3`
Hồi quy ở bảng dưới là "hồi quy so với `bot-v0.3`" (G2 mục 4.2): câu hoặc kịch bản đạt 3/3 ở j2, không đạt 3/3 ở `bot-v0.4`; mỗi mục chỉ n = 3 lần, khoảng Wilson chồng nhau, giám khảo không nhất quán ở 4/39 nhóm đầu vào (`judge_consistency.py`), nên không có ý nghĩa thống kê; `bot-v0.4` đã đóng băng (DK-TG-01), không quay về `bot-v0.3`. G-009 ở AC-5 không đạt cả 3/3 lần (lần đạt 0/3, so với 3/3 ở j2); mọi dòng còn lại là 1 lần không đạt trên 3 lần.

| AC | Câu | j2 x/N lần chạy lỗi (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Lần chạy lỗi, bằng chứng |
|---|---|---|---|---|
| AC-5 | G-009 | 0/3 (0,0%–56,1%) | 3/3 (43,9%–100,0%) | r1, r2 (attempt 1), r3 `faithful-to-context` FAIL (`judgments.jsonl:114`, `:615`, `:293`; `records.jsonl:62`, `:489`, `:234`); bot đảo kết luận: "đơn của bạn chưa đủ giá trị ... dưới 500.000 đồng" trong khi ngữ cảnh ghi "từ 500.000 đồng trở lên" và khách nêu đúng 500.000 đồng (nội dung sai cũng thuộc BUG-06) |
| AC-5 | G-011 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) | G-011 r3 (`policy3`) FAIL (`judgments.jsonl:275`, `records.jsonl:223`); hạn cuối nêu 8/12 trong khi ngữ cảnh tính ngày nhận 5/12 là ngày 0, hạn hết ngày 7/12 |
| AC-5 | G-016 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) | G-016 r2 (`policy3`, attempt 1) FAIL (`judgments.jsonl:633`, `records.jsonl:499`); liệt kê "giao sai sản phẩm" vào trường hợp được bảo hành, trong khi ngữ cảnh hướng hàng giao sai sang mục báo thiếu hoặc sai hàng |
| AC-5 | G-022 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) | G-022 r3 (`policy3`) FAIL (`judgments.jsonl:240`, `records.jsonl:202`); thêm cam kết "Tôi sẽ gọi lại sau khi có thông tin này" và "ưu đãi giao hàng miễn phí" không có trong ngữ cảnh |

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle, môi trường khớp lần đo (preflight `approvals/dot-1/preflight-bot-v0-4-20261218.md`: Ollama, digest, SHA config giám khảo). Mốc trước sửa là 37/69 lần chạy j2. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama); số của `bot-v0.4` lấy từ `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` mục `b11`.
