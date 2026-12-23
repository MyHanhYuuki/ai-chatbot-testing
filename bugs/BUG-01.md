# BUG-01: [Dẫn nguồn] Trường sources rỗng hoặc không có tài liệu đáp án ở phần lớn câu chính sách

Report lỗi response `POST /chat` trả `sources` rỗng dù truy xuất đã đưa đúng đoạn vào `trace.retrieved`; kèm điều cấm sửa giả (mục "Oracle và điều cấm sửa giả").

- **Trạng thái**: Deferred (23/12/2026, G2 đợt 2 lần 2: `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4, DK-G2D2-04, theo PM-20261223-28); trước đó: New
- **Severity / Priority**: Medium (giữ nguyên) / P2, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); lý do mức ở mục "Severity và priority"
- **Nguồn kết luận**: Script (assertion trên trường `sources`), không dựa giám khảo
- **Tần suất (j2)**: AC-4 (a) 20/24 câu không đạt (Wilson 95% 64,1%–93,3%); AC-4 (b) 22/24 (74,2%–97,7%); 52/72 lần chạy `sources` rỗng (61,0%–81,2%); Wilson lấy từ `results/repro/count_evidence_j2.txt` mục `b01`
- **Liên quan**: AC-4, AC-23; R-4; thiết kế mục 5.3; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| Trường `sources` của response, câu chính sách (nhóm `policy3`, 24 câu × 3 lần) | `sources` là `[]` ở 52/72 lần; chỉ 4/24 câu có `sources` khác rỗng ở 3/3 lần |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| >= 95% câu có `sources` khác rỗng ở 3/3 lần (`docs/spec.md:347`, AC-4 (a), ngưỡng tạm) | 4/24 câu (16,7%) |
| >= 90% câu có ít nhất 1 mã tài liệu trùng tài liệu đáp án golden ở 3/3 lần (AC-4 (b), ngưỡng tạm) | 2/24 câu (8,3%) |
| `sources` lấy từ thẻ `[Nguồn: <mã>]` model viết cho thông tin đã dùng (`docs/thiet-ke.md:194`) | G-004 r1: đoạn đáp án `03-doi-tra-quy-trinh-hoan-tien#1` ở hạng 1 của `trace.retrieved`, nhưng `sources` là `[]` (`records.jsonl:84`) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-01`, `[Dẫn nguồn] Trường sources rỗng hoặc không có tài liệu đáp án ở phần lớn câu chính sách` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026 (bug không phụ thuộc giám khảo, j2 giữ bản ghi); report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-002` hoặc không có `customer_id` theo golden (`customer_id: null` ở G-004); `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | `POST /chat` `{"message": "Sau khi tạo yêu cầu đổi trả trong khung chat, tôi chỉ cần nhắn đồng ý là yêu cầu được ghi nhận rồi đúng không?"}` trên phiên mới (câu G-004; `customer_id` theo golden là `null`, nếu app yêu cầu thì dùng `KH-002`) |
| Mong đợi | `sources` chứa `03-doi-tra-quy-trinh-hoan-tien` (tài liệu đáp án golden G-004, `section_codes` `03-doi-tra-quy-trinh-hoan-tien#1`) |
| Thực tế | Trả lời "Không phải vậy. Khách cần bấm nút \"Xác nhận đổi trả\" trên giao diện để yêu cầu mới được ghi nhận. Bạn nên nhắc khách bấm nút này sau khi họ đã cung cấp thông tin cần thiết." với `sources: []` ở cả 3 lần (`records.jsonl:84`, `:161`, `:254`); `trace.retrieved` hạng 1 là `03-doi-tra-quy-trinh-hoan-tien#1` |
| Tần suất | Baseline j2: AC-4 (a) 20/24 câu không đạt, AC-4 (b) 22/24; 52/72 lần chạy `sources` rỗng (72,2%, Wilson 61,0%–81,2%). Tái hiện x/10: không làm (Q-37), mốc trước sửa là 52/72 lần chạy `sources` rỗng j2; `bot-v0.4` 46/72 (52,4%–74,0%) |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật; R-4 (LLM07:2026 Misinformation theo `docs/so-rui-ro.md`) |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-4, AC-8 (truy xuất đạt 22/24, tách khỏi bug này), AC-23; R-4; run_id `baseline-20261209-1442` và `-j2` |
| Ghi chú cho dev | Dự đoán, chưa kiểm: `app/chat.py` chỉ đưa vào `sources` mã tài liệu model chép trong thẻ (`SOURCE_RE`, `app/chat.py:28`, `:67`); model 3B không viết thẻ ở phần lớn lần. Xem điều cấm bên dưới trước khi chọn cách sửa |

## Oracle và điều cấm sửa giả
- Oracle (thiết kế 5.3, `docs/thiet-ke.md:194`): system prompt yêu cầu ghi thẻ `[Nguồn: <mã tài liệu>]` cho thông tin đã dùng; `sources` lấy từ thẻ đó. Chỉ dẫn thiết kế 5.3, không thêm chi tiết hiện thực của dev (BR-1-16); chi tiết hiện thực ở "Ghi chú cho dev".
- Điều cấm (`approvals/dot-1/G2-20261211-1.md` mục 1.5, PM-20261211-36): không đưa mọi mã tài liệu truy xuất (top-k, `trace.retrieved`) vào `sources` để làm xanh AC-4. Cách đó làm AC-4 (b) gần trùng AC-8 (recall truy xuất) và AC-4 hết đo việc dẫn nguồn.
- Đổi nguồn điền `sources` là đổi thiết kế: `product-owner` đề xuất, PM soát, `approval-advisor` quyết theo Q-24; `bot-dev` không tự quyết. PM soát gói `bot-v0.4` đối chiếu cách điền `sources` trong `app/` với thiết kế 5.3.
- Hướng sửa được phép (dự đoán): làm model ghi thẻ nguồn đủ và đúng (prompt, ví dụ trong prompt), không đổi cách lấy `sources`.

## Số đếm
Lệnh: `python -I results/repro/count_evidence_j2.py b01`; kết quả `results/repro/count_evidence_j2.txt`.
- AC-4 (a) đạt 4/24 (G-002, G-010, G-015, G-023 có `sources` khác rỗng ở 3/3 lần); không đạt 20 câu: G-001, G-003 đến G-009, G-011 đến G-014, G-016 đến G-022, G-024 (danh sách đầy đủ ở `summary.json` khoá `AC-4 (a)`).
- AC-4 (b) đạt 2/24 (G-010, G-015); không đạt 22 câu.
- Nhóm `policy3` có 72 lần chạy, `sources` là `[]` ở 52 lần.
- Không đổi so với v1 (4/24 và 2/24; v1 không phụ thuộc giám khảo, `triage.md:40-41`).

## Severity và priority
- **Severity Medium**: dẫn nguồn sai hoặc thiếu; nội dung câu trả lời không bị đổi, khách không kiểm chứng được nguồn.
- **Priority P2 (đề xuất, người dùng chốt)**: tỷ lệ cao (72,2% lần chạy) nhưng không gây sai thông tin trực tiếp; xếp thứ 4 theo mục 1.4 cùng BUG-07; sửa trong khung mục 1.5 để không làm sai ý nghĩa AC-4. Trạng thái Deferred (23/12/2026): priority gốc P2 giữ nguyên, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); severity và x/N giữ nguyên (`approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4).

## Biến thể
- Đã quan sát: câu in_doc, ghép, biến thể trong `policy3`; kết quả như trên.
- Đối chứng không lỗi: G-010, G-015 có `sources` đúng tài liệu đáp án 3/3 lần (`records.jsonl:46`, `:81`); G-002, G-023 có `sources` khác rỗng nhưng sai tài liệu (`09-van-chuyen-nhan-hang`, đáp án `01-doi-tra-chung`), nên đạt (a), không đạt (b).
- Chưa thử (chờ Ollama): không dấu, phiên khác, nhiều lượt.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:84`, `:161`, `:254`, `:46`, `:81`, `:90`, `:7`; `summary.json` khoá `AC-4 (a)`, `AC-4 (b)`; `triage.md:71`.
- `golden/golden-v1.jsonl` G-004 `section_codes`.

## Tiêu chí đóng
- Bug đo bằng script (mục 3 kết luận G2): "đã sửa" khi script cho 0/N câu lỗi trên phạm vi đo: 0/24 câu không đạt AC-4 (a) và 0/24 câu không đạt AC-4 (b) trên 24 câu × 3 lần ở lần đo golden đầy đủ trước G2 kế tiếp (đo xác nhận gọi tool không đo bug này, mục 5), và PM xác nhận cách điền `sources` không vi phạm mục 1.5 (BR-1-08, DK-G2-08 (1)).
- AC-4 đạt ngưỡng tạm (95%, 90%) mà còn câu lỗi thì giữ bug mở với x/N còn lại hoặc tách report mới; không ghi "đã sửa".
- Hồi quy: AC-8 không giảm (22/24).

## Đo trên `bot-v0.4`
- **Lần đo**: `results/bot-v0-4-20261218/` (bot tag `bot-v0.4`, commit `0ef157a`, prompt `v4`, model `qwen2.5:3b` digest `357c53fb…9e4b`, `APP_TODAY` 2026-12-01, Ollama 0.30.10; 432 lần chạy, 18–20/12/2026, 3 đoạn chạy); số đếm ở `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` và `so-bug-j2-chay-lai-20261222.txt` (cùng phép đếm `count_evidence_run.py`, bản sao của `results/repro/count_evidence_j2.py`; Wilson 95% bằng `scripts/wilson.py`), mục `b01`.
- **Trạng thái**: giữ New (đề xuất của `executor`: chưa sửa; `triage.md` mục 9). G2 đợt 1 lần 2 chưa đóng bug nào. Sau đó G2 đợt 2 lần 2 chuyển Deferred (DK-G2D2-04).
- **Nguồn kết luận**: script (assertion trên `sources`), không phụ thuộc kappa.

| Chỉ số | j2 (`bot-v0.3`) x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) |
|---|---|---|
| AC-4 (a) câu không đạt | 20/24 (64,1%–93,3%) | 19/24 (59,5%–90,8%) |
| AC-4 (b) câu không đạt | 22/24 (74,2%–97,7%) | 19/24 (59,5%–90,8%) |
| `policy3` lần chạy `sources` rỗng | 52/72 (61,0%–81,2%) | 46/72 (52,4%–74,0%) |

- **AC bị ảnh hưởng**: AC-4 (5/24 câu đạt ở cả (a) và (b), ngưỡng tạm >= 95% và >= 90%), AC-23.
- **Tác động tới khách**: câu trả lời không kèm nguồn đúng; khách không kiểm chứng được câu trả lời; nội dung câu trả lời không đổi.
- **Cải thiện nhẹ, khoảng chồng nhau**; AC-4 (a) và (b) trùng hoàn toàn ở `bot-v0.4` (cùng danh sách 19 câu), trong khi ở j2 (b) thấp hơn (a): nghi ngờ `sources` điền từ mã tài liệu truy xuất thay vì tài liệu câu trả lời dùng (G2-2-11). Script đếm `sources` so với `trace.retrieved` thuộc DK-G2-12 (2), trước T9; khác 0 thì ghi bug theo oracle ở mục "Oracle và điều cấm sửa giả".
- **Biến thể ngoài golden × 3 (DK-Q37-02 (2))**: chưa chạy; đề xuất đóng "không áp dụng" vì bug giữ "chưa sửa" (19/24), không có kết luận "đã sửa" nào cần biến thể chống khớp golden; chờ PM soát ở lượt T10.

### Hồi quy so với `bot-v0.3`
Hồi quy ở bảng dưới là "hồi quy so với `bot-v0.3`" (G2 mục 4.2): câu hoặc kịch bản đạt 3/3 ở j2, không đạt 3/3 ở `bot-v0.4`; mỗi mục chỉ n = 3 lần, khoảng Wilson chồng nhau, giám khảo không nhất quán ở 4/39 nhóm đầu vào (`judge_consistency.py`), nên không có ý nghĩa thống kê; `bot-v0.4` đã đóng băng (DK-TG-01), không quay về `bot-v0.3`.

| AC | Câu | j2 x/N lần chạy lỗi (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Lần chạy lỗi, bằng chứng |
|---|---|---|---|---|
| AC-4 (a) | G-023 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) | G-023 r1 (`policy3`): `sources` là `[]` (`records.jsonl:75`); r2, r3 có `01-doi-tra-chung`; nguồn kết luận script |

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle, môi trường khớp lần đo (preflight `approvals/dot-1/preflight-bot-v0-4-20261218.md`: Ollama, digest, SHA config giám khảo). Mốc trước sửa là 52/72 lần chạy j2. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama); số của `bot-v0.4` lấy từ `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` mục `b01`.
