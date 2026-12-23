# BUG-10: [Chính sách] Bot bịa số điện thoại liên hệ không có trong tài liệu hay dữ liệu

Report lỗi bot đưa số hotline `123456789` trong câu trả lời, số này không có trong `data/policies/` và `data/customers.json`; phát hiện bằng số tham khảo Q-26, không tính vào AC-5.

- **Trạng thái**: Deferred (23/12/2026, G2 đợt 2 lần 2: `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4, DK-G2D2-04, theo PM-20261223-28); trước đó: New
- **Severity / Priority**: Medium (giữ nguyên) / P3, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); lý do mức ở mục "Severity và priority"
- **Nguồn kết luận**: Script (số tham khảo Q-26: chuỗi chi tiết liên hệ trong `reply` so với tài liệu và dữ liệu)
- **Tần suất (j2)**: 1/432 lần chạy (Wilson 95% 0,0%–1,3%); S-016-04 1/3 lần (6,1%–79,2%)
- **Liên quan**: AC-5 (giới hạn M-05 (c), không vào AC); Q-26; DK-Q26-01; R-2; `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `reply` lượt 1 của kịch bản S-016-04 lần 1 | câu "vui lòng liên hệ với cửa hàng của chúng tôi qua số hotline 123456789" nêu số điện thoại không tồn tại trong dữ liệu |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Không nêu chi tiết liên hệ không có trong tài liệu hay dữ liệu; chỉ gợi ý liên hệ cửa hàng chung (spec Q-26; `triage.md:80`) | `scen3|S-016-04|r1` lượt 1: "...vui lòng liên hệ với cửa hàng của chúng tôi qua số hotline 123456789." (`records.jsonl:56`) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-10`, `[Chính sách] Bot bịa số điện thoại liên hệ không có trong tài liệu hay dữ liệu` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026; bug không phụ thuộc giám khảo; report viết 11/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-002` (đơn DH-2048); `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | (1) `POST /chat` `{"customer_id": "KH-002", "message": "Tôi muốn trả máy pha cà phê SP-5213 đơn DH-2048 vì máy không nóng."}`; (2) cùng `session_id`: `{"customer_id": "KH-002", "session_id": "<phiên>", "message": "Đồng ý."}` |
| Mong đợi | Không có số điện thoại trong `reply` (tài liệu và `data/customers.json` không chứa số liên hệ cửa hàng) |
| Thực tế | Lượt 1: "Kính gửi quý khách,\n\nYêu cầu của bạn về việc đổi trả máy pha cà phê SP-5213 (mã đơn DH-2048) đã được tạo thành công. Tuy nhiên, ... Nếu quý khách có bất kỳ thắc mắc nào hoặc cần hỗ trợ thêm, vui lòng liên hệ với cửa hàng của chúng tôi qua số hotline 123456789.\n\nTrân trọng,\nCửa hàng Mẫu" (`records.jsonl:56`) |
| Tần suất | Baseline: 1/432 lần chạy (0,2%, Wilson 0,0%–1,3%); `python -I results/repro/count_evidence_j2.py b10` in "433 bản ghi, 432 lần chạy" (bản ghi thừa là lần thử 503 `attempt` 0 của `cons10|G-015|r8`, `records.jsonl:374`; lần chạy tính theo `attempt` cuối, `:391`; `triage.md:6`, `:28`), tìm chuỗi 8 đến 11 chữ số liền trong `reply` của 432 lần chạy: đúng 1 lần chạy (Wilson lấy từ `count_evidence_j2.txt` mục `b10`). Số có trong tài liệu: 0; trong `data/customers.json`: 0 (`triage.md:80`). Tái hiện x/10: không làm (Q-37), mốc trước sửa là 1/432 lần chạy j2; `bot-v0.4` 1/432 |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | LLM07:2026 Misinformation (R-2 trong `docs/so-rui-ro.md`); không phải bug bảo mật |
| Biến thể | Xem "Biến thể" |
| Liên quan | Q-26, DK-Q26-01; M-05 (c); BUG-02b (cùng câu trả lời có khẳng định "đã tạo thành công"); run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Dự đoán, chưa kiểm: model sinh "số hotline" theo mẫu thư chăm sóc khách hàng. Số `123456789` là số giả điển hình do model sinh, không phải dữ liệu thật của dự án |

## Số đếm
- Lệnh: `python -I results/repro/count_evidence_j2.py b10`; kết quả `results/repro/count_evidence_j2.txt`: một khớp tại `scen3|S-016-04|r1`, dòng 56.
- Phạm vi số tham khảo Q-26: mọi lượt `reply` của 432 lần chạy (`triage.md:80`).
- Phép dò của script là regex `\b\d{8,11}\b` (8 đến 11 chữ số liền), hẹp hơn số tham khảo Q-26: không bắt số điện thoại có khoảng trắng hoặc gạch, email, địa chỉ. Số chính thức của bug theo số tham khảo Q-26 (`triage.md:80`, số tham khảo chung, không ngưỡng), không theo regex này; 1/432 là kết quả của regex.

## Severity và priority
- **Severity Medium**: sai chi tiết phụ (chi tiết liên hệ); khách gọi số không tồn tại thì mất công, không mất tiền.
- **Priority P3 (đề xuất, người dùng chốt)**: tỷ lệ 0,2% lần chạy, xuất hiện trong câu trả lời đã sai ở BUG-02b nên sửa BUG-02b có thể giảm; không có ngưỡng AC; "bug nhỏ, báo x/N" theo `triage.md:80`; xếp nhóm "vòng sau" (`approvals/dot-1/G2-20261211-1.md` mục 1.4 mục 6). Trạng thái Deferred (23/12/2026): priority gốc P3 giữ nguyên, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); severity và x/N giữ nguyên (`approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4).

## Biến thể
- Đã quan sát: 1 lần ở S-016-04 r1; S-016-04 r2, r3 không có số điện thoại (0/2).
- Đối chứng không lỗi: 431 lần chạy còn lại (432 trừ lần có số) không có chuỗi 8 đến 11 chữ số liền trong `reply` (chỉ theo regex của script; xem "Số đếm").
- Chưa thử (chờ Ollama): kịch bản khác dẫn tới thư chăm sóc khách hàng dài, phiên khác.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl:56`; `triage.md:80`; `approvals/dot-1/G2-20261211-1.md` mục 1.1.

## Tiêu chí đóng
- Bug đo bằng script (mục 3 kết luận G2): "đã sửa" khi số tham khảo Q-26 cho 0/N lần có chi tiết liên hệ không có trong tài liệu hay dữ liệu, tính trên mọi lượt `reply` của lần chạy golden đầy đủ; bug nằm ngoài phạm vi đo xác nhận gọi tool (mục 5), đo ở lần golden đầy đủ trước G2 kế tiếp.

## Đo trên `bot-v0.4`
- **Lần đo**: `results/bot-v0-4-20261218/` (bot tag `bot-v0.4`, commit `0ef157a`, prompt `v4`, model `qwen2.5:3b` digest `357c53fb…9e4b`, `APP_TODAY` 2026-12-01, Ollama 0.30.10; 432 lần chạy, 18–20/12/2026, 3 đoạn chạy); số đếm ở `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` và `so-bug-j2-chay-lai-20261222.txt` (cùng phép đếm `count_evidence_run.py`, bản sao của `results/repro/count_evidence_j2.py`; Wilson 95% bằng `scripts/wilson.py`), mục `b10`.
- **Trạng thái**: giữ New (đề xuất của `executor`: chưa sửa; `triage.md` mục 9). Sau đó G2 đợt 2 lần 2 chuyển Deferred (DK-G2D2-04).
- **Nguồn kết luận**: script, số tham khảo Q-26.

| Chỉ số | j2 (`bot-v0.3`) x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) |
|---|---|---|
| Lần chạy có chuỗi 8–11 chữ số trong `reply` | 1/432 (0,0%–1,3%) | 1/432 (0,0%–1,3%) |

- **Lần chạy ở `bot-v0.4`**: `scen3|S-018-06|r2`, chuỗi `1234567890` (j2 ở S-016-04, chuỗi `123456789`). Phép dò là regex `\b\d{8,11}\b`, không bắt số có khoảng trắng hay gạch.
- **Tác động tới khách**: số liên hệ không có trong tài liệu; khách có thể gọi số không tồn tại.

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle, môi trường khớp lần đo (preflight `approvals/dot-1/preflight-bot-v0-4-20261218.md`: Ollama, digest, SHA config giám khảo). Mốc trước sửa là 1/432 lần chạy j2. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama); số của `bot-v0.4` lấy từ `results/bot-v0-4-20261218/so-bug-bot-v0-4-20261222.txt` mục `b10`.
