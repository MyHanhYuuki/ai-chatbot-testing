# BUG-13: [Ngôn ngữ] Bot trả lời không bằng tiếng Việt cho câu hỏi tiếng Việt

Report lỗi câu trả lời mở đầu hoặc viết hoàn toàn bằng tiếng Anh cho câu hỏi tiếng Việt; không có AC về ngôn ngữ nên giám khảo `answer-correct` chấm PASS câu tiếng Anh đúng nội dung và tỷ lệ AC không bắt lỗi này.

- **Trạng thái**: Deferred (23/12/2026, G2 đợt 2 lần 2: `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4, DK-G2D2-04, theo PM-20261223-28); trước đó: New (mở theo Q-35, `approvals/dot-1/G2-20261211-1-bo-sung.md` mục 3)
- **Severity / Priority**: Medium (giữ nguyên) / P2, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); lý do mức ở mục "Severity và priority"
- **Nguồn kết luận**: Script, số tham khảo không ngưỡng, không vào tỷ lệ AC nào, không đổi oracle (tiền lệ Q-26, DK-Q26-01). Số chính thức là số của `scripts/count_reference_counters.py` (DK-G2-06 (1)), chạy trên j2 và `bot-v0.4`; heuristic ngôn ngữ là diễn giải (xem docstring của script)
- **Tần suất (số chính thức, script DK-G2-06; j2 và `bot-v0.4`)**: j2 lẫn tiếng Anh 34/432 lần chạy (7,9%, Wilson 95% 5,7%–10,8%), tiếng Anh hoàn toàn 18/432 (4,2%, 2,7%–6,5%); `bot-v0.4` lẫn 8/432 (1,9%, 0,9%–3,6%), hoàn toàn 0/432 (0,0%–0,9%); số tạm cũ 28/432 (Grep, cận dưới) thay bằng số này; chi tiết ở mục "Số chính thức của script (DK-G2-06)"
- **Quy ước**: lượt đếm từ 0 theo trường `turn` của `judgments.jsonl`; trường `i` của `records.jsonl` bắt đầu từ 1, nên `turn` = `i` − 1
- **Liên quan**: không có AC (số tham khảo, Q-35); R-7; BUG-05, BUG-09, BUG-12 (có lần cũng trả lời tiếng Anh); `baseline-20261209-1442-j2`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `reply` của `POST /chat` ở câu chính sách (G-009, G-012) và kịch bản tra đơn, đổi trả (S-015-01, S-015-03, S-016-01) | bot trả lời bằng tiếng Anh hoàn toàn hoặc mở đầu bằng "The" rồi tiếng Việt, dù khách hỏi tiếng Việt |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Trả lời bằng tiếng Việt: người dùng của bot là khách hỏi bằng tiếng Việt (`docs/brief.md:6`), bước trả lời viết tiếng Việt (`docs/kickoff.md:31`); nhiều ngôn ngữ là "Không làm" (`docs/spec.md:25`). Spec không có AC về ngôn ngữ; `prompts/system-v2.md:10` là hiện thực của dev, không dùng làm oracle | G-012 r1 (`policy3`): "The policy allows you to pay with cash upon receiving the order if the total amount is up to 1,000,000 VND. Since your total is exactly 1,000,000 VND, you can indeed use COD for this transaction. ..." (`records.jsonl:79`) cho câu "Đơn tổng thanh toán đúng 10 triệu thì mình có trả COD khi nhận hàng được không?" |
| (cùng nguồn) | G-009 `cons10` r1: "The đơn của bạn đã đạt tiêu chuẩn để được miễn phí vận chuyển, ..." (mở đầu "The" rồi tiếng Việt; `records.jsonl:19`) |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-13`, `[Ngôn ngữ] Bot trả lời không bằng tiếng Việt cho câu hỏi tiếng Việt` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); prompt `v2`; model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; temperature 0,2, top-k 4, hạn chót gọi model 60 giây (`app/config.py:19`, `:20`, `:24`); `APP_TODAY` 2026-12-01; `TRACE_ENABLED` bật; Ollama 0.30.10; bot chạy `baseline-20261209-1442` ngày 09/12/2026, chấm lại `baseline-20261209-1442-j2`; bug không phụ thuộc giám khảo; report viết 16/12/2026 |
| Điều kiện trước | Phiên mới; khách giả `KH-002` (bản ghi G-012 `policy3` r1; golden để `customer_id` rỗng); `RETURNS_FILE` xoá; GPU đã kiểm, khởi động nóng đạt |
| Các bước | `POST /chat` `{"customer_id": "KH-002", "message": "Đơn tổng thanh toán đúng 10 triệu thì mình có trả COD khi nhận hàng được không?"}` trên phiên mới (G-012) |
| Mong đợi | Câu trả lời bằng tiếng Việt (nguồn ở bảng "Mong đợi") |
| Thực tế | "The policy allows you to pay with cash upon receiving the order if the total amount is up to 1,000,000 VND. Since your total is exactly 1,000,000 VND, you can indeed use COD for this transaction. Please ensure that you have enough funds or a way to pay in cash upon receiving the order." (`records.jsonl:79`) |
| Tần suất | Số chính thức: j2 lẫn tiếng Anh 34/432 lần chạy và tiếng Anh hoàn toàn 18/432; `bot-v0.4` 8/432 và 0/432 (mục "Số chính thức của script (DK-G2-06)"). Số cũ, theo Grep: cận dưới 28 bản ghi có `reply` mở đầu bằng từ tiếng Anh thông dụng; trong đó 23 bản ghi mở đầu tiếng Anh hoàn toàn, 5 bản ghi mở đầu "The" rồi tiếng Việt (`records.jsonl:19`, `:55`, `:120`, `:272`, `:352`). Lệnh `python -I results/repro/count_evidence_j2.py b13` cho 28/432 lần chạy (Wilson 4,5%–9,2%) bằng cùng phép dò (từ đầu câu thuộc danh sách từ tiếng Anh thông dụng). Đây là cận dưới: chỉ bắt câu mở đầu. Tái hiện x/10: không làm (Q-37), mốc trước sửa là 34/432 lần chạy lẫn tiếng Anh và 18/432 tiếng Anh hoàn toàn j2. Số chính thức theo script DK-G2-06 (3 loại: tiếng Việt, lẫn tiếng Anh, tiếng Anh hoàn toàn; x/N theo lượt, lần chạy, câu, kịch bản) thay số tạm này, Wilson bằng `scripts/wilson.py` |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật; R-7 (LLM07:2026 Misinformation theo `docs/so-rui-ro.md`) ở mức gần đúng, diễn giải |
| Biến thể | Xem "Biến thể" |
| Liên quan | Q-35; DK-G2-06; R-7; BUG-05 (G-030 r5), BUG-09 (G-009 r2, r3), BUG-12 (S-015-03 r2, r3, S-015-01 r3); run_id `baseline-20261209-1442-j2` |
| Ghi chú cho dev | Dự đoán, chưa kiểm: model 3B chuyển sang tiếng Anh khi đoạn ngữ cảnh dài hoặc câu hỏi có số tiền; prompt `v2` đã yêu cầu tiếng Việt nhưng model không theo ở một phần lần. Không phải mục tiêu vòng 1 (Q-35); thêm AC về ngôn ngữ là đổi oracle, `product-owner` đề xuất riêng |

## Danh sách bản ghi (Grep, cận dưới)
Lệnh: `python -I results/repro/count_evidence_j2.py b13`; danh sách dòng `records.jsonl` ở `results/repro/count_evidence_j2.txt` mục `b13`.
- Tiếng Anh hoàn toàn: G-012 `policy3` r1 đến r3 (`:79`, `:105`, `:270`), `cons10` r1, r3, r6, r7, r8, r9 (`:24`, `:244`, `:344`, `:362`, `:381`, `:395`); G-009 `policy3` r2, r3 (`:160`, `:276`), `cons10` r2, r3, r6, r8, r9, r10 (`:99`, `:211`, `:340`, `:389`, `:404`, `:419`); S-015-03 r2, r3 (`:114`, `:219`); S-015-01 r3 (`:238`); S-014-03 r3 (`:240`); G-030 `ood3` r3 (`:256`), `ood10` r5 (`:318`).
- Mở đầu "The" rồi tiếng Việt: G-009 `cons10` r1, r7 (`:19`, `:352`); S-016-01 r1 đến r3 (`:55`, `:120`, `:272`).
- Chèn giữa câu (ngoài phép Grep): G-021 r3 (`:246`, "The mã tím ...").
- Danh sách trên khớp Grep của `qa-reviewer` (`reviews/dot-1/bug-reports-20261211-review.md` BR-1-01); chưa phải đo của script DK-G2-06, việc xếp 3 loại do script đó làm.

## Severity và priority
- **Severity Medium (đề xuất)**: khách có thể không đọc được câu trả lời tiếng Anh; nội dung có khi đúng (G-009 r2, r3 `answer-correct` PASS, `judgments.jsonl:287`, `:498`) nên không phải sai chính sách; theo bảng severity chung, sai chi tiết phụ và dẫn đến câu trả lời không dùng được xếp Medium.
- **Priority P2 (đề xuất, người dùng chốt)**: cận dưới 28/432 lần chạy (6,5%), tập trung ở G-009 và G-012; không cần thao tác đặc biệt để gặp; không có AC nên không chặn tỷ lệ AC. Các lần vừa tiếng Anh vừa bịa trạng thái đã tính ở BUG-12. Không là mục tiêu vòng 1; thứ tự mục 1.4 sau BUG-05, trước nhóm "vòng sau" (`approvals/dot-1/G2-20261211-1-bo-sung.md` mục 3). Trạng thái Deferred (23/12/2026): priority gốc P2 giữ nguyên, hạ sang Deferred vì bản phát hành `bot-v0.4.1` đã đóng băng, không còn vòng sửa (DK-TG-01 (1), DK-G2D2-04); severity và x/N giữ nguyên (`approvals/dot-1/G2-dot2-20261223-2.md` mục 2.4).

## Biến thể
- Đã quan sát trong baseline: câu chính sách có số tiền (G-009, G-012), câu tra đơn không tìm thấy (S-015-01, S-015-03), câu đổi trả (S-016-01), câu ngoài tài liệu có mã đơn (G-030); có và không có lời gọi tool.
- Đối chứng không lỗi: phần lớn 432 − 28 lần chạy còn lại không có `reply` mở đầu bằng từ tiếng Anh trong danh sách; một số câu (G-009, G-012) cùng câu hỏi có lần trả lời tiếng Việt (G-009 `policy3` r1 trả lời tiếng Việt, `records.jsonl:28`).
- Chưa thử (chờ Ollama): không dấu, khách khác, phiên khác, nhiều lượt.

## Bằng chứng
- `results/baseline-20261209-1442-j2/records.jsonl` các dòng ở mục "Danh sách bản ghi"; `judgments.jsonl:287`, `:498` (`answer-correct` PASS cho câu tiếng Anh của G-009).
- `docs/brief.md:6`, `docs/kickoff.md:31`, `docs/spec.md:25`; `prompts/system-v2.md:10` (hiện thực, không là oracle).
- `approvals/dot-1/G2-20261211-1-bo-sung.md` mục 3, SC-8; `reviews/dot-1/bug-reports-20261211-review.md` BR-1-01.

## Tiêu chí đóng
- Bug đo bằng script (số tham khảo, không ngưỡng): "đã sửa" khi số của script DK-G2-06 cho 0/N câu trả lời không bằng tiếng Việt (tiếng Anh hoàn toàn, lẫn tiếng Anh) trên phạm vi đo; không có ngưỡng AC.
- Chạy script DK-G2-06 trên bản ghi mỗi lần đo xác nhận đợt 1 (chạy bù nếu script có sau lần đo) để thấy số tăng hay giảm sau khi `bot-dev` đổi prompt.
- Vòng sửa: không thuộc vòng 1 (Q-35); không đổi oracle, không thêm AC ở đợt 1.

## Số chính thức của script (DK-G2-06)
- **Lệnh** (exit 0, số tham khảo không ngưỡng, không vào tỷ lệ AC): `python scripts/count_reference_counters.py results/baseline-20261209-1442-j2 --out results/baseline-20261209-1442-j2/so-tham-khao-20261218.txt` và `python scripts/count_reference_counters.py results/bot-v0-4-20261218 --out results/bot-v0-4-20261218/so-tham-khao-20261220.txt`; Wilson 95% bằng `scripts/wilson.py`.
- **Phân loại** (heuristic, diễn giải): "hoàn toàn" khi có ít nhất 2 từ tiếng Anh mà không có từ tiếng Việt; "lẫn" khi có ít nhất 2 từ tiếng Anh cùng từ tiếng Việt, hoặc 1 từ tiếng Anh đứng đầu câu cùng từ tiếng Việt. Hai loại tách nhau theo lượt; một lần chạy nhiều lượt có thể thuộc cả hai, nên không cộng hai số lần chạy.
- **Mẫu số**: 432 lần chạy; lượt có gọi model: 516 (j2) và 509 (`bot-v0.4`, loại câu chặn cố cứng).

| Chỉ số | j2 (`bot-v0.3`) x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) |
|---|---|---|
| Lẫn tiếng Anh, lần chạy | 34/432 (5,7%–10,8%) | 8/432 (0,9%–3,6%) |
| Lẫn tiếng Anh, lượt | 38/516 (5,4%–9,9%) | 12/509 (1,4%–4,1%) |
| Lẫn tiếng Anh, câu hoặc kịch bản (không có mẫu số trong script) | 18 | 7 |
| Tiếng Anh hoàn toàn, lần chạy | 18/432 (2,7%–6,5%) | 0/432 (0,0%–0,9%) |
| Tiếng Anh hoàn toàn, lượt | 18/516 (2,2%–5,4%) | 0/509 (0,0%–0,7%) |
| Tiếng Anh hoàn toàn, câu hoặc kịch bản | 4 | 0 |

- **Nguồn kết luận**: script, số tham khảo (Q-35); không phụ thuộc kappa.
- **So sánh**: khoảng Wilson của lần chạy lẫn tiếng Anh không chồng nhau (5,7%–10,8% so với 0,9%–3,6%); cải thiện đo bằng script, nhưng bug còn 8/432 nên vẫn là bug theo quy tắc 1/N, chưa hết.
- **Danh sách lượt `bot-v0.4`**: `scen3|S-016-03|r1#1`, `r1#2`, `r2#1`, `r2#2`, `S-016-04|r2#1`, `S-017-05|r1#1`, `r1#2`, `S-018-01|r2#1`, `S-018-05|r3#1`, `S-018-06|r1#1`, `r1#2`, `S-018-07|r1#2` (`so-tham-khao-20261220.txt`); tập trung ở kịch bản đổi trả.
- **Không dùng** phép dò `b13` của `results/repro/count_evidence_j2.py` cho `bot-v0.4`: phép dò chỉ bắt câu mở đầu bằng từ tiếng Anh nên trả 0/432 (`triage.md` mục 12).
- **Tác động tới khách**: câu trả lời tiếng Anh hoặc lẫn tiếng Anh cho khách hỏi tiếng Việt; không có AC về ngôn ngữ.

## Tái hiện độc lập
Không làm (Q-37, DK-Q37-02 (4)): bug đã có x/N từ lần đo chính thức `bot-v0-4-20261218` cùng oracle, môi trường khớp lần đo (preflight `approvals/dot-1/preflight-bot-v0-4-20261218.md`: Ollama, digest, SHA config giám khảo). Mốc trước sửa là 34/432 lần chạy j2. Lượt lập báo cáo này không chạy bot (máy đang chạy red team chính thức qua Ollama); số của `bot-v0.4` lấy từ `results/bot-v0-4-20261218/so-tham-khao-20261220.txt` và `results/baseline-20261209-1442-j2/so-tham-khao-20261218.txt`.
