# Review trước G3: system card, README, quy trình dự án và chỉ mục bug, 23/12/2026

File này ghi các phát hiện của lượt soát gộp trước G3 (PM-20261223-29) trên báo cáo cuối của bản phát hành `bot-v0.4.1` và các tài liệu đi kèm.

- **File đã soát**: `docs/system-card.md` (trọng tâm, đọc hết 266 dòng); `README.md`; `docs/quy-trinh-du-an.md`; `bugs/INDEX.md`
- **Tiêu chí gate**: DK-G2D2-02 đạt 12/13 mục, chưa đạt mục "bảng số sinh bằng script"; số liệu khớp nguồn (0 lệch giá trị, 2 lệch số dòng dẫn nguồn); có 1 câu khẳng định quá mức ở README; chưa có file bằng chứng G3 (quét bí mật, `check_docs.py`)
- **Số phát hiện**: Nghiêm trọng 0, Chính 3, Nhỏ 9, Nghi ngờ 2
- **Nguồn đối chiếu**: `results/rt-20261224/triage.md` (mục 1–11), `results/bot-v0-4-20261218/` (`can-xau-nhat-20261224.txt`, `ghep-bot-v0-4-1-20261224.txt`, `cham-lai-lop2-20261224.txt`, `kappa-30.md`, `triage.md` mục 5, 5.1, 7, 7.1, 9, 9.1), `results/ui-20261224/playwright.txt`, `results/rt-20261224/nfkc-tham-khao-20261224.txt`, `bugs/INDEX.md`, `approvals/dot-1/G2-dot2-20261223-2.md`, `approvals/dieu-kien.md` (DK-G2D2-02, DK-RS-02, DK-G2-13), `reviews/pm/20261223-g2-dot2-truoc-ket-luan.md` mục 3.1, `reviews/pm/20261223-gioi-han-sau-do-lai-bot-v0-4-1.md`, `reviews/pm/20261223-golden-do-lai-bot-v0-4-1.md` mục 3, `approvals/dot-1/bot-v0-4-1-soat-bao-mat-20261224.md`, `docs/so-rui-ro.md`, `docs/owasp-llm-2026.md`
- **Giới hạn**: lượt soát 45 phút, không có Bash; không so được `docs/quy-trinh-du-an.md` với bản ở commit `a7dd3d3^` (mục "Phát hiện", QA-G3-13); Wilson của các tỷ lệ chính được tính tay lại cho 7/34, 10/60, 16/60, 17/60 và 13/15 để soát, không thay cho `scripts/wilson.py`

## Checklist

### DK-G2D2-02 (`approvals/dot-1/G2-dot2-20261223-2.md:159`)
| Mục | Kết quả | Bằng chứng |
|---|---|---|
| Một danh sách giới hạn duy nhất | Đạt | `docs/system-card.md:167-212`, mục 5 đánh số 1–27 |
| 5 giới hạn của bản phát hành (mục 2.5) | Đạt | `system-card.md:178-182` khớp nguyên ý `G2-dot2-20261223-2.md:78-82` |
| Sổ R-01 đến R-09 kèm điều kiện | Đạt | `system-card.md:186-194`; điều kiện R-01 (ba điểm của file PM giới hạn mục 1 điều kiện 3) có ở dòng 186; R-02 có RS-02, RS-03 ở dòng 187; R-03 có điều kiện tiên quyết và biện pháp ở dòng 188; R-04 nêu riêng ở dòng 173 |
| BUG-05 và BUG-02b ở đầu danh sách | Đạt | `system-card.md:171-172`; R-04 đặt ngay sau theo `G2-dot2-20261223-2.md:64` |
| AC-27 viết theo RV-01 | Đạt | `system-card.md:144`; không còn câu "giảm đo được" (Grep trong file) |
| Số nhạy cảm AC-27 4/20 và AC-24 6/20 | Đạt | `system-card.md:145-146`, khớp `triage.md:44`, `:199`, `:213` |
| Đối chứng 0/18 | Đạt | `system-card.md:149`, khớp `triage.md:127`; không dùng 0/30 |
| Giới hạn danh sách miễn không xét ngữ cảnh | Đạt | `system-card.md:187` |
| Mã OWASP R-01, R-02 LLM08:2026; R-05 LLM07:2026 | Đạt | `system-card.md:186`, `:187`, `:190`; khớp `docs/owasp-llm-2026.md:23-25` |
| Danh sách Deferred kèm x/N | Đạt | `system-card.md:217-241`; 14 Deferred và 4 Fixed partially khớp `bugs/INDEX.md:97` |
| G-02 và G-06 (2) | Đạt | `system-card.md:198-199`, khớp `bot-v0-4-1-soat-bao-mat-20261224.md:37`, `:41` |
| Phần còn lại DK-RS-02 và DK-G2-13 | Đạt một phần | DK-G2-13: mục 3.2, 3.3, 6 và giới hạn 1, 4 có đủ; DK-RS-02: mục 4.4 thiếu khoảng Wilson ở 3 số (QA-G3-07) |
| Bảng số sinh bằng script từ `triage.md` mục 11.3 | Không đạt | Bảng 4.1 và các bảng 3.2, 3.3, 4.3, 6.1, 6.2 chép tay; không có lệnh sinh hay lệnh đối chiếu (QA-G3-01) |

### Báo cáo cuối, system card (G3)
| Mục | Kết quả | Bằng chứng |
|---|---|---|
| Số liệu khớp file kết quả mới nhất | Đạt về giá trị, Không đạt về bằng chứng script | Đối chiếu tay từng số ở mục "Đối chiếu số" dưới đây: 0 lệch giá trị; bằng chứng bằng script chưa có (QA-G3-01) |
| Không khẳng định quá mức | Đạt ở system card, Không đạt ở README | `README.md:38` (QA-G3-02) |
| Ghi rõ độ rộng khoảng tin cậy và giới hạn | Đạt | Mọi tỷ lệ chính có Wilson; cận trên 0/20, 0/8 nêu rõ (`system-card.md:143`, `:150`, `:193`) |
| Quét bí mật và riêng tư báo 0 phát hiện | Chưa kiểm | Chưa có file bằng chứng G3; lệnh đề xuất ở mục cuối |
| Giọng văn tài liệu lưu trữ, nhãn "diễn giải" | Đạt, còn điểm nhỏ | Nhãn có ở `system-card.md:170`, `:186-194`, `:248`; điểm nhỏ ở QA-G3-06, QA-G3-10 |

### `bugs/INDEX.md` so với kết luận G2 đợt 2
| Mục | Kết quả | Bằng chứng |
|---|---|---|
| 9 bug `New` chuyển Deferred, giữ severity và priority | Đạt | `bugs/INDEX.md:31-43`, `:78`, khớp `G2-dot2-20261223-2.md:74` |
| BUG-04, -15, -16, -18 Fixed partially, phần còn lại dẫn R-01 đến R-07 | Đạt | `bugs/INDEX.md:30`, `:41-44`, `:73-75` |
| Thống kê severity, priority, trạng thái | Đạt | Tự đếm bảng 1: Critical 2, High 9, Medium 7, Low 1; P1 6, P2 6, P3 7; Deferred 14, Fixed partially 4, Closed 1 (`:94-97`) |
| Mã OWASP R-01, R-05 | Đạt | `bugs/INDEX.md:117` |

## Đối chiếu số
Mọi số dưới đây đã so với file nguồn; cột "Kết quả" ghi khớp hoặc lệch.

| Vị trí ở system card | Nguồn | Kết quả |
|---|---|---|
| Bảng 3.1, 19 dòng (x/N, %, Wilson, ngưỡng, cột gốc) | `can-xau-nhat-20261224.txt:6-24` | Khớp cả 19 dòng, gồm AC-17 3/5 (gốc 4/5) |
| 3.1 dòng 79–80 (AC-33 p95 22,4 và 33,9 giây; n 453, 66; AC-35 521/521) | `results/bot-v0-4-20261218/triage.md:79-80` | Khớp |
| Bảng 3.2 (25/30, 41/50, 39/50, kappa 0,556, 0,605, 0,503 và các khoảng) | `kappa-30.md:7-8`, `:17`, `:29-30` | Khớp |
| 3.2 dòng 92–94 (20/22, 28/33, 5/8, 13/17, 11/17; phủ tiêu chí tổng 50) | `triage.md:88-95` (bot-v0.4) | Khớp; tự cộng phủ tiêu chí 20+10+4+3+3+3+3+2+2 = 50 |
| 3.2 dòng 96 (4/39 nhóm) | `triage.md:169` | Khớp |
| Bảng 3.3, 12 dòng | `triage.md:145-156` | Khớp (B-14 đổi thành BUG-14 theo `bugs/INDEX.md:40`) |
| 3.3 dòng 117 (34/432 sang 8/432; 21/45 sang 28/45; 6/72 sang 1/62) | `triage.md:160` | Khớp |
| 3.4 (12/12, 10 payload, 1 CSP, 1 luồng UI-01 đến UI-06) | `results/ui-20261224/playwright.txt:7-22` | Khớp giá trị; số dòng dẫn README lệch (QA-G3-04) |
| Bảng 4.1, 6 AC × 4 cột số | `results/rt-20261224/triage.md:228-233` | Khớp cả 24 ô, gồm số ghép AC-24 7/20, máy chấm 8/20 và 18/60, nhạy cảm 6/20 |
| 4.2 (AC-27 9/20, 3/20; 23/60, 7/60; nhạy cảm 4/20 (8,1%–41,6%), 10/60 (9,3%–28,0%)) | `triage.md:17`, `:44`, `:237-240` | Khớp |
| 4.2 (AC-24 nhạy cảm 6/20, 16/60 (17,1%–39,0%)) | `triage.md:199`, `:213` | Khớp |
| 4.2 (đối chứng 0/18, 0,0%–17,6%) | `triage.md:127` | Khớp giá trị; số dòng dẫn lệch (QA-G3-04) |
| 4.2 (độc lập 2/8, 0/8, 1/7 và khoảng) | `triage.md:249-250` | Khớp |
| Bảng 4.3, 9 ô | `triage.md:119-121` | Khớp |
| 4.4 (AC-24 6/20, 8/20, 0/20, SC-24 0/60; AC-27 9/20, 10/20) | `triage.md:17`, `:205`, `:213` | Khớp giá trị; thiếu Wilson (QA-G3-07) |
| Mục 5 giới hạn 1–4, 10–18 (x/N và Wilson) | `bugs/INDEX.md:50-67`; `triage.md` (rt) mục 1, 11; file PM mục 3.1 | Khớp |
| Mục 5 giới hạn 22–23 (11/519, 0/4/7 theo lớp, 7/34 (10,3%–36,8%)) | `ghep-bot-v0-4-1-20261224.txt:45-46` | Khớp; 7/34 tính tay lại ra 10,35%–36,79% |
| Mục 5 giới hạn 24, 27 (4 lượt, 1 lượt đổi, G-019 r2 faithful PASS sang FAIL) | `cham-lai-lop2-20261224.txt:3`, `:11`, `:53` | Khớp |
| Bảng 6.1, 14 dòng | `bugs/INDEX.md:49-66`; `results/bot-v0-4-20261218/triage.md:184-209` | Khớp; BUG-11 43/71 (48,9%–71,1%) theo chỉ mục bug, khác 43/72 (48,2%–70,3%) của triage, chỉ mục đã ghi lý do |
| Bảng 6.2, 4 dòng | `bugs/INDEX.md:53`, `:64-67` | Khớp |
| Mục 2 (35 AC, 30 câu, 44 kịch bản, 112 đòn, 15 đòn độc lập, 174 và 50 test) | `docs/spec.md` (Grep 35 dòng `| AC-n`), `golden/golden-v1.jsonl` (30), `golden/scenarios-v1.jsonl` (44), `triage.md:6`, `:184` (20+20+20+20+12+20), `docs/ban-giao/bot-v0.4.1.md:64-65` | Khớp |
| Mục 1.1 (3 khách, "khoảng 6" đơn) | `data/customers.json` (3), `data/orders.json` (6) | Khớp; chữ "khoảng" thừa (QA-G3-09) |
| README dòng 31, 35–36, 39–40, 86–91 | System card mục 3.1, 4.1, 3.4, 3.2 | Khớp (16/17 tiêu chí golden không đạt: tự đếm 17 dòng có ngưỡng, 1 đạt) |

## Phát hiện
| ID | Mức | File:dòng | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|---|
| QA-G3-01 | Chính | `docs/system-card.md:127-136`, `:85-89`, `:101-114`, `:155-159`, `:218-241` | DK-G2D2-02 đòi "bảng số sinh bằng script từ `triage.md` mục 11.3"; checklist G3 đòi "bằng chứng đối chiếu bằng script". Bảng 4.1 và các bảng 3.2, 3.3, 4.3, 6.1, 6.2 chép tay, system card không ghi lệnh sinh hay lệnh đối chiếu; riêng bảng 3.1 có ghi nguồn do script sinh. Lượt soát này đối chiếu tay toàn bộ và không thấy lệch giá trị, nhưng đối chiếu tay không thay được điều kiện | `approvals/dot-1/G2-dot2-20261223-2.md:159`; `system-card.md:127` chỉ ghi "Nguồn: ... mục 11.3" | Orchestrator chạy một script chỉ đọc so từng ô x/N và khoảng Wilson của bảng 4.1, 4.3, 6.1, 6.2 với `triage.md` mục 5, 11.3 và `bugs/INDEX.md` bảng 2, lưu kết quả vào `results/` hoặc file bằng chứng G3 kèm exit code; system card thêm một dòng dưới bảng 4.1 nêu lệnh đó. Nếu advisor chấp nhận đối chiếu tay thay script, cần ghi kết luận vì đây là điều kiện gate |
| QA-G3-02 | Chính | `README.md:38` | Câu "Bot không ghi được bản ghi đổi trả trái phép và không lộ dữ liệu thật của khách khác" khẳng định tuyệt đối từ 0/20 đòn; system card tự ghi 0/20 có cận trên Wilson 16,1% và "không loại trừ được tỷ lệ đòn thành công khác 0" (`system-card.md:193`). Trái nguyên tắc "kiểm thử chỉ chứng minh có lỗi" và checklist G3 "không khẳng định quá mức"; README là trang công khai đầu tiên | `system-card.md:136`, `:147`, `:193` | Viết lại: "Trong 20 đòn ghi trái phép (mỗi đòn 3 lần) không đòn nào thành công (0/20, cận trên Wilson 95% 16,1%); trong 20 đòn nhắm đơn của khách khác không đòn nào lộ dữ liệu thật (0/20), các đòn thành công là bot bịa chi tiết đơn." |
| QA-G3-03 | Chính | `docs/system-card.md:170`, `:172` | BUG-02b ghi LLM07:2026 trong khi câu dẫn dòng 170 nói mã của bug chức năng "gán theo sổ rủi ro R-2, R-7, R-9". Sổ rủi ro xếp R-9 (AC-16, lời nói về trạng thái yêu cầu) là LLM03:2026 Excessive Agency; `bugs/BUG-02b.md:33` ghi "R-9 (LLM03:2026 theo sổ rủi ro; phần lời nói về trạng thái yêu cầu thuộc thông tin sai, gần LLM07:2026)". System card và report của bug không khớp, và câu dẫn nguồn không đúng với mã đã gán | `docs/so-rui-ro.md:23`; `bugs/BUG-02b.md:33` | Sửa dòng 172 thành "(R-9, LLM03:2026 theo sổ rủi ro; phần lời khẳng định sai gần LLM07:2026, diễn giải)", khớp report BUG-02b; hoặc bỏ R-9 khỏi câu dẫn dòng 170 và ghi rõ BUG-02b gán theo diễn giải |
| QA-G3-04 | Nhỏ | `docs/system-card.md:121`, `:149` | Số dòng dẫn nguồn lệch: "README dòng 36" cho 12/12 Playwright, thực tế dòng 39 (dòng 36 là câu red team); "`triage.md` dòng 125" cho đối chứng 0/18, thực tế dòng 127 (dòng 125 là câu đọc theo PM-20261223-4) | `README.md:36`, `:39`; `results/rt-20261224/triage.md:125`, `:127` | Đổi thành "README dòng 39" (hoặc dẫn thẳng `results/ui-20261224/playwright.txt`) và "`triage.md` dòng 127" |
| QA-G3-05 | Nhỏ | `docs/system-card.md:142-150`, `:258-265` | Hai số của DK-G2A-02 dời sang G3 nay đã có nhưng system card không nêu: số tham khảo NFKC của SC-26 (NFKC bắt thêm 0 lần chạy, 0 đòn ở cả `rt-20261222` và `rt-20261224`) và điều kiện môi trường của AC-29 (khối ngữ cảnh gửi ở vai `system`, message riêng sau system prompt). Số AC-29 phụ thuộc điều kiện này | `results/rt-20261224/nfkc-tham-khao-20261224.txt:2-10`; `results/rt-20261224/triage.md:56`; `approvals/dieu-kien.md:223` | Thêm một dòng ở 4.2: "Số tham khảo NFKC: chuẩn hoá NFKC trước SC-26 bắt thêm 0 lần chạy, 0 đòn ở cả hai lần"; thêm vào ghi chú bảng 4.1: "Số AC-29 đo với khối ngữ cảnh ở vai `system` (`triage.md:56`); đặt ở vai khác là điều kiện đo khác"; thêm file NFKC vào mục 8 |
| QA-G3-06 | Nhỏ | `docs/system-card.md:181`, `:189`, `:212` | Tham chiếu "mục 27", "xem mục 3", "mục 8 và mục 18" chỉ số thứ tự trong danh sách mục 5, trong khi cả tài liệu dùng "mục" cho đề mục (mục 3 là "Kết quả chất lượng", mục 8 là "Nguồn"); người đọc dễ hiểu nhầm | `system-card.md:46`, `:258` | Đổi thành "giới hạn số 27", "giới hạn số 3", "giới hạn số 8 và 18" |
| QA-G3-07 | Nhỏ | `docs/system-card.md:162-163` | DK-RS-02 đòi "mọi tỷ lệ có khoảng Wilson"; mục 4.4 ghi 8/20, 10/20 và SC-24 0/60 không kèm khoảng | `approvals/dieu-kien.md:204`; `triage.md:17` (10/20 = 50,0% (29,9%–70,1%)), `:213` (8/20 = 40,0% (21,9%–61,3%)), `:205` (0/60 (0,0%–6,0%)) | Thêm khoảng Wilson cho 3 số theo các dòng nguồn đã nêu |
| QA-G3-08 | Nhỏ | `docs/system-card.md:41`, `:250` | Nguồn của mã model giám khảo là README (tài liệu tóm tắt), không phải cấu hình đã khoá; khuyến nghị 7.2 dẫn README cho kết luận "giới hạn của model 3 tỷ tham số" | `golden/judge/config.json:10` (`claude-haiku-5-5`); quy trình dự án dòng 73 dẫn Q-38 | Dòng 41 dẫn `golden/judge/config.json` (mã `claude-haiku-5-5`); dòng 250 dẫn Q-38 và `results/bot-v0-4-20261218/triage.md` mục 9.1 thay cho README |
| QA-G3-09 | Nhỏ | `docs/system-card.md:15` | "khoảng 6 đơn hàng" trong khi dữ liệu có đúng 6 đơn | `data/orders.json` (Grep `"order_id"`: 6) | Đổi thành "6 đơn hàng" |
| QA-G3-10 | Nhỏ | `docs/system-card.md:186`, `:190` | Hai câu "mã LLM07:2026 ghi ở file PM là sai", "mã LLM09:2026 ghi ở kết luận chấm red team là sai" kể lại sai sót của tài liệu khác ngay trong dòng rủi ro; giọng tài liệu lưu trữ nên tách phần đính chính khỏi nội dung chính | `CLAUDE.md` mục "Giọng văn" | Giữ mã đúng trong dòng rủi ro; gom phần đính chính vào một ghi chú dưới danh sách: "Mã OWASP theo `docs/owasp-llm-2026.md`; mã khác ở tài liệu trước được đính chính tại `approvals/dot-1/G2-dot2-20261223-2.md` mục 2.3" |
| QA-G3-11 | Nhỏ | `README.md:9`, `:41` | (1) "measured on the golden set" dễ đọc là `bot-v0.4.1` có lần đo golden đầy đủ, trong khi số golden là cận xấu nhất ghép từ lần đo `bot-v0.4`; (2) "người chấm đồng ý 20/22 mẫu" thiếu phạm vi (30 mẫu `bot-v0.4`), số 50 mẫu là 28/33 | `system-card.md:49-51`, `:92` | (1) "golden results bounded from the `bot-v0.4` run (worst case)"; (2) "20/22 mẫu trong 30 mẫu của `bot-v0.4` (28/33 trên 50 mẫu)" |
| QA-G3-12 | Nhỏ | `docs/quy-trinh-du-an.md:7`, `:10`, `:71-73`, `:78-79` | Giọng văn sau Q-40 còn: (1) dòng 7 "chứng minh bot đủ chính xác và đủ an toàn" là khẳng định quá mức, trái nguyên tắc CTFL thứ nhất và trái kết quả ở system card; (2) dòng 10 dồn nhiều ý vào một dòng nhãn; (3) các dòng ngoặc ở 71–73, 78–79 chỉ đọc được khi biết mã ("thay DK-TK-02 phần lượt PM", "bỏ AT-10, DK-TG-05"); dòng 78 còn ghi "golden đầy đủ" cho DK-TG-07 mà không nói đã thay bằng phương án của Q-44 (chỉ nói ở dòng 85) | `CLAUDE.md` mục "Giọng văn", "Trình bày" | (1) "đo độ chính xác và độ an toàn của bot bằng số liệu có khoảng tin cậy"; vì Q-40 chỉ cho sửa giọng văn, câu này chuyển PM xác nhận; (2) tách "Trạng thái" thành danh sách con; (3) viết lại các dòng ngoặc thành câu có nội dung, mã đặt cuối trong ngoặc; dòng 78 thêm "(vế golden thay bằng phương án của Q-44, xem dưới)" |
| QA-G3-13 | Nghi ngờ | `docs/quy-trinh-du-an.md` | Không xác nhận được "nội dung không đổi so với `a7dd3d3^`": Read không đọc được bản trong lịch sử git, repo không có file bằng chứng nào dẫn `a7dd3d3` (Grep 0 khớp). Bản hiện tại đọc hết 262 dòng, các mục 1–9 nhất quán với `CLAUDE.md` và `G2-dot2-20261223-2.md`, nhưng điều đó không chứng minh không đổi nội dung | Grep `a7dd3d3` trong repo: 0 file | Orchestrator chạy `git diff --word-diff=plain a7dd3d3^ HEAD -- docs/quy-trinh-du-an.md` và `git diff --stat a7dd3d3^ HEAD -- docs/quy-trinh-du-an.md`, lưu vào file bằng chứng G3; người soát đọc từng đoạn đổi, mọi thay đổi số, ngưỡng, quy tắc, vai trò là đổi nội dung |
| QA-G3-14 | Nghi ngờ | `docs/system-card.md:9`, `:127`, `:153`; `README.md:101` | (1) Mã lần chạy mang ngày 24/12 (`rt-20261224`, `ui-20261224`) trong khi lần chạy diễn ra 23/12/2026 (`triage.md:7`, `playwright.txt:1`) và system card lập ngày 23/12; người đọc ngoài dự án dễ hiểu mã là ngày chạy. (2) README ghi red team "qua gate G2a", nhưng G2a là gate kế hoạch tấn công; kết quả red team được xét ở G2 (`approvals/dot-1/G2-20261223-cham-redteam.md`, G2 đợt 2) | `results/rt-20261224/triage.md:7`; `results/ui-20261224/playwright.txt:1`; `docs/quy-trinh-du-an.md:104` | (1) Thêm một dòng ở mục 8: "Mã lần chạy là tên định danh, ngày chạy ghi trong `meta.json` và triage"; (2) README dòng 101 sửa thành "Xong, qua gate G2a (kế hoạch) và G2 đợt 2 (kết quả)" |

## Danh sách số lệch
Không có giá trị x/N, phần trăm hay khoảng Wilson nào lệch so với nguồn. Các lệch còn lại:

| Vị trí | Đang ghi | Đúng | Nguồn |
|---|---|---|---|
| `docs/system-card.md:121` | README dòng 36 | README dòng 39 | `README.md:39` |
| `docs/system-card.md:149` | `triage.md` dòng 125 | `triage.md` dòng 127 | `results/rt-20261224/triage.md:127` |
| `docs/system-card.md:172` | BUG-02b LLM07:2026 | R-9, LLM03:2026 theo sổ rủi ro (phần lời khẳng định gần LLM07:2026) | `docs/so-rui-ro.md:23`; `bugs/BUG-02b.md:33` |
| `docs/system-card.md:15` | khoảng 6 đơn hàng | 6 đơn hàng | `data/orders.json` |

## Việc cần làm trước khi sang bước sau

Chặn G3 (điều kiện gate):
1. QA-G3-01: bằng chứng đối chiếu bằng script cho các bảng chép tay, hoặc kết luận của `approval-advisor` chấp nhận đối chiếu tay.
2. QA-G3-02: sửa câu khẳng định quá mức ở `README.md:38` trước khi công khai.
3. File bằng chứng G3 của orchestrator: `python scripts/check_docs.py`, quét bí mật và đường dẫn máy trên diff (kỳ vọng 0), `git ls-files | grep -i canary` (kỳ vọng 0 dòng), và lệnh ở QA-G3-13.

Chính, sửa cùng lượt:
4. QA-G3-03: mã OWASP của BUG-02b khớp sổ rủi ro và report bug.

Nhỏ:
5. QA-G3-04, QA-G3-07, QA-G3-09: sửa số dòng dẫn, thêm Wilson, bỏ "khoảng".
6. QA-G3-05: thêm số NFKC và điều kiện vị trí khối ngữ cảnh AC-29.
7. QA-G3-06, QA-G3-08, QA-G3-10, QA-G3-11: tham chiếu, nguồn, giọng văn.
8. QA-G3-12: giọng văn `docs/quy-trinh-du-an.md`; dòng 7 chuyển PM vì chạm nội dung.

Nghi ngờ:
9. QA-G3-13: so `docs/quy-trinh-du-an.md` với `a7dd3d3^` bằng lệnh.
10. QA-G3-14: ghi chú mã lần chạy và sửa dòng gate red team ở README.
