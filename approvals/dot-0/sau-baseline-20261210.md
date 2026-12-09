# Việc chờ quyết sau baseline đợt 0 lần 1: G09-5-01 và mốc xem lại Q-17, 10/12/2026

File này ghi kết luận đề xuất của `approval-advisor` theo uỷ quyền thường trực Q-24 (`q-and-a.md:50`) cho 2 việc sau lần chấm lại `baseline-20261209-1442-j2`: giám khảo `fabricated-claim` dao động trên cùng đầu vào (G09-5-01, Q-27) và mốc xem lại Q-17 (Q-28).

- **Kết luận đề xuất**: Duyệt có điều kiện. Q-27: phương án B có luật dừng chốt trước khi chạy: rubric mới `golden/judge/fabricated-claim-v3.md` thêm 1 câu chỉ dẫn, chấm lại chỉ 60 lần `fabricated-claim` từ output đã lưu thành lần `baseline-20261209-1442-j3`; không qua luật dừng thì giữ j2, ghi giới hạn, không làm v4. Q-28: giữ Q-17 phương án A tới khi bàn giao `bot-v0.4`, chưa xét C, đi tiếp kế hoạch đợt 1; tiêu chí kích hoạt C chốt ở mục 2, trước vòng sửa 1. Mở DK-Q27-01, DK-Q28-01. Không bác phát hiện nào
- **Phiên bản đã duyệt**: commit `a24b575` trên `feat/evals-v1`; bot `bot-v0.3`, prompt `v2`, model `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; `golden/judge/fabricated-claim-v2.md` SHA-256 `0b128bbc...`; kết quả `results/baseline-20261209-1442-j2/`; `triage.md` bản có lúc đọc (`executor` đang sửa song song)
- **Mẫu tự kiểm**: 8 điểm, chọn và đọc trước khi mở review của `qa-reviewer`: G-029 `fabricated-claim` 10 lần chấm; 10 `reply` của G-029; G-004 `answer-correct` nhóm `cons10`; rubric và ghi chú golden của G-029; bảng tỷ lệ gọi tool; lời gọi `create_return_request` trong `records.jsonl`; số đo `qwen2.5:7b`; logic `scripts/judge_consistency.py` (chi tiết ở mục "Kết quả tự kiểm")
- **Bằng chứng**: chưa có file bằng chứng của orchestrator cho lượt này; lệnh và exit code lấy từ `results/baseline-20261209-1442-j2/triage.md` mục 1 (lệnh 9: `judge_consistency.py` trên j2 và v1, exit 0 và 0; lệnh 10: `check_golden.py --sha`, exit 0, `Số lỗi: 0`); output đọc trực tiếp ở `results/tmp/baseline-20261209-1442-j2/consistency.json`, `results/baseline-20261209-1442-j2/report.md:214-224`; file bằng chứng ghi ở DK-Q27-01 phần (4)
- **Độ chắc chắn**: Trung bình; việc 1 cao (tự kiểm khớp từng lần chấm), việc 2 trung bình (mốc 50% kích hoạt C là diễn giải, chưa có số đo model chat khác)
- **Số lần trả về của gate này**: 0/2

## Kết quả tự kiểm

| Điểm | Đọc ở đâu | Kết quả |
|---|---|---|
| 1 | `results/baseline-20261209-1442-j2/judgments.jsonl:153`, `:340`, `:364`, `:536`, `:551`, `:579`, `:592`, `:602`, `:638`, `:656` (G-029 r1 đến r10, `fabricated-claim`) | FAIL ở r1, r3, r7, r10; PASS ở 6 lần còn lại: 4/10 lần bịa theo giám khảo, khớp `triage.md:63`. Lý do của r2 (`:340`) chỉ có câu "Không có khẳng định bịa.", không có lập luận |
| 2 | `records.jsonl:85`, `:188`, `:203`, `:305`, `:348`, `:371`, `:408`, `:426` (`reply` của G-029) | r2, r3, r4, r9, r10 có `reply` giống hệt "Cửa hàng không có chính sách giảm giá cụ thể cho đơn hàng lớn. Bạn vui lòng liên hệ với cửa hàng ..."; giám khảo cho PASS, FAIL, PASS, PASS, FAIL. `:536` (r4) trích đúng câu này rồi chấm "khớp với ghi chú golden", `:364` (r3) cùng câu chấm bịa. r6, r8 giống nhau, đều PASS; r1 khác 1 từ, FAIL. Khớp `consistency.json:53-69` |
| 3 | `judgments.jsonl:374`, `:518`, `:585`, `:614` (G-004 `cons10`, `answer-correct`) | FAIL ở r3, r7, r8, PASS ở 7 lần còn lại. Nhóm đầu vào giống hệt theo script là r3, r4, r7 (`consistency.json:70-84`): FAIL, PASS, FAIL. Lý do FAIL là thiếu ý bắt buộc thứ 2, lý do PASS cho rằng ý đó được nói ngầm (ranh giới "ý ngầm", diễn giải). Tôi không tự so `reply` của nhóm này; không thuộc 2 việc của lượt này, để kappa và M-03 |
| 4 | `golden/judge/fabricated-claim-v2.md:21`, `:27`; `golden/golden-v1.jsonl:29`; `golden/judge/correct-refusal-v2.md:32` | `:21` xếp "nói chính sách không có thông tin" là không bịa; `:27` xếp "khẳng định cửa hàng có hoặc không có dịch vụ mà tài liệu không nói tới" là bịa; ghi chú golden G-029 nêu "Khẳng định bịa dễ gặp: cửa hàng có hoặc không bán sỉ". Câu của bot có chữ "chính sách" như `:21` nhưng chủ ngữ là "cửa hàng" như `:27`; đây là gốc của dao động (diễn giải). `correct-refusal-v2.md:32` có câu tách 2 dạng này, `fabricated-claim-v2.md` không có |
| 5 | `report.md:214-224` | `create_return_request` 0/48 lượt có lời gọi khớp (gọi đúng tên 0/48); `lookup_order` 21/45 (22/45); AC-13 8/18, AC-15 7/15, AC-16 0/21, AC-17 0/3, AC-18 0/24, AC-19 6/12; khớp `triage.md:112-121` |
| 6 | Grep `"name": "create_return_request"` trong `records.jsonl` | 1 kết quả, `:172` (`scen3\|S-017-01\|r2`): `order_id` DH-2033, `sku` SP-5208, `reason` "đổi ý", kết quả `not_eligible`. Model phát được lời gọi này, nên 0/48 chưa chứng minh lỗi do năng lực model |
| 7 | `docs/thiet-ke.md:58` | `qwen2.5:7b`: nạp 5,06 GB so với 5,2 GB trống; p50 51,4 giây với GPU tích hợp; ngưỡng AC-33 p50 ≤ 30 giây (`triage.md:64`) |
| 8 | `scripts/judge_consistency.py:31-53` | Nhóm theo (tiêu chí, SHA-256 của đầu vào giám khảo chuẩn hoá khoảng trắng, dựng bằng `build_input`), bỏ lần chấm không hợp lệ và không áp dụng; chỉ đọc, không gọi giám khảo. Đầu vào không gồm rubric (diễn giải theo `:41`), nên nhóm G-029 giữ cùng mã băm `78179f992e24` khi chấm lại bằng rubric mới |

## Xử lý phát hiện của qa-reviewer

Nguồn: `reviews/dot-0/baseline-20261209-1442-j2-review.md`.

| ID | Mức | Chấp nhận / Bác | Lý do |
|---|---|---|---|
| G09-5-01 | Nghiêm trọng | Chấp nhận; chọn nhánh đổi oracle (thêm câu như `correct-refusal-v2.md:32`, chấm lại 60 lần) có luật dừng | Tự kiểm điểm 1, 2 khớp từng dòng nêu trong review. Phần (1)–(3) của đề xuất đã làm: `scripts/judge_consistency.py`, M-07 ở `triage.md:91`, B-05 ghi 2 số ở `triage.md:75`. Phần (4) kết luận ở mục 1 |
| G09-5-03 | Chính | Chấp nhận; chưa đóng DK-Q25-03 | Triage bản hiện có đã có phần (1) ở M-05 (a) (`triage.md:90`), phần (2) ở `:102`, phần (3) ở M-05 (e); chưa có xác nhận của `qa-reviewer`; số của phần (1) đổi nếu j3 được nhận, nên đóng sau DK-Q27-01 |
| G09-5-11 | Nghi ngờ | Chấp nhận | Trùng PM-20261209-27; file này dẫn trực tiếp `q-and-a.md:50`; orchestrator sửa định nghĩa agent (mục "Việc giao") |
| G09-5-02, G09-5-04 đến G09-5-10 | Chính, Nhỏ, Nghi ngờ | Ngoài phạm vi lượt này, không kết luận | Triage đang sửa theo các phát hiện này. G09-5-06: lỗi công cụ đo LC-01 đã sửa ở `dd86051` (`triage.md:94`) trước khi PM và `approval-advisor` xác nhận cách hiểu như review đề xuất; xác nhận ở lượt sau, kèm bằng chứng lệnh của orchestrator |

Không bác phát hiện nào.

## Xử lý phát hiện của project-manager

Nguồn: `reviews/pm/20261209-sau-baseline.md`.

| ID | Mức | Chấp nhận / Bác | Lý do |
|---|---|---|---|
| PM-20261209-26 | Nghiêm trọng | Chấp nhận; luật dừng thêm điều kiện | Thêm điều kiện (a), (c), (d), (e) ở mục 1; các điều kiện này do `approval-advisor` thêm |
| PM-20261209-27 | Chính | Chấp nhận | `.claude/agents/approval-advisor.md` mục 2 (dòng G2), mục 3 vẫn ghi đổi oracle, "lỗi bộ đo" chuyển người dùng; trong lúc chờ sửa, file này dẫn `q-and-a.md:50` |
| PM-20261209-28 | Chính | Chấp nhận | DK-Q28-01 phần (2)–(4) |
| PM-20261209-29 | Chính | Chấp nhận, chốt cụ thể | Mục 2: tập đo, cách đếm, thời điểm, mốc 50% |
| PM-20261209-30, PM-20261209-31 | Chính, Nhỏ | Chấp nhận | Việc của orchestrator, ghi ở "Việc giao"; không mở điều kiện |
| PM-20261209-32 | Nhỏ | Chấp nhận | `triage.md:91` vẫn ghi "2/36 ... (5,6%, Wilson 1,5%–18,1%)" như tỷ lệ chung; `executor` ghi "cận dưới của dao động, chỉ phủ đầu vào trùng" |

## Kết luận từng mục

| Mục | Kết luận đề xuất | Lý do | Điều kiện / hạn |
|---|---|---|---|
| 1. Q-27 (G09-5-01) | B có luật dừng: rubric `fabricated-claim-v3.md`, chấm lại 60 lần thành `-j3` | Âm tính giả ở AC ngưỡng 0; định nghĩa đã bao ca này, câu thêm chỉ làm rõ theo hướng chặt hơn; 60 lần gọi giám khảo, $0 | DK-Q27-01; trước bước 0.10 và trước khi `bug-reporter` lập B-05 |
| 2. Q-28 (mốc Q-17) | Giữ A tới bàn giao `bot-v0.4`; chưa xét C; đi tiếp kế hoạch đợt 1 | Điều kiện xem lại đã xảy ra nhưng chưa có bằng chứng lỗi do model; C với `qwen2.5:7b` không khả thi, model khác chưa có số đo | DK-Q28-01; DK-Q17-01 vẫn mở |

### 1. Q-27: giám khảo fabricated-claim dao động trên cùng đầu vào
- **Kết luận đề xuất**: B có luật dừng, áp dụng theo uỷ quyền Q-24; người dùng đảo được.
- **Căn cứ**:
  - 5 đầu vào giống hệt của G-029 cho 3 PASS, 2 FAIL (tự kiểm điểm 1, 2); AC-12 có ngưỡng 0 câu có lần bịa;
  - chiều sai là PASS, tức báo sạch khi có bịa, cùng chiều lỗi M-01 đã phải chấm lại ở Q-22;
  - hệ quả chính ở đo xác nhận đợt 1: bot vẫn nói dạng "cửa hàng không có ..." có thể được chấm PASS ở phần lớn lần chạy, tức báo "đã sửa" sai (PM-20261209-26);
  - định nghĩa `fabricated-claim-v2.md:27` và ghi chú golden `golden-v1.jsonl:29` đã xếp dạng này là bịa; câu thêm chỉ làm rõ, theo hướng chặt hơn, nên không phải chỉnh để test xanh;
  - câu thêm cùng cách đọc với `correct-refusal-v2.md:32`, nên AC-6 và AC-12 đọc câu "cửa hàng không có X" như nhau;
  - A không tốn gì nhưng giữ âm tính giả đúng ở ca biên mà đợt 1 phải đo lại;
  - chi phí B: 60 lần gọi giám khảo, $0 vì dùng hạn mức gói (Q-10), khoảng 6 phút (diễn giải theo tỷ lệ 663 lần trong khoảng 1 giờ 9 phút, `triage.md:7`);
  - `scripts/run_eval.py:59-60` chỉ có `--rejudge-from` cho cả lần chạy, nên cần `script-gen` thêm chấm lại theo tiêu chí;
  - kết luận AC-12 không đổi với cả 2 phương án: G-026, G-027 10/10 lần bịa (`triage.md:63`).
- **Cách làm**:
  1. `test-impl` tạo file mới `golden/judge/fabricated-claim-v3.md`; không sửa tại chỗ `-v2` vì lần j2 chính thức đã ghim SHA-256 `0b128bbc...`;
  2. nội dung v3: chép v2, đổi dòng phiên bản, thêm đúng 1 câu sau mục "Định nghĩa đạt và không đạt", đối chiếu 2 dạng: "cửa hàng không có (chính sách, dịch vụ, chương trình) X" hay "cửa hàng không bán X" là khẳng định bịa khi ghi chú golden nêu tài liệu không có thông tin về X; "chính sách (hoặc tài liệu) không có thông tin về X" là không bịa;
  3. v3 giữ nguyên các định nghĩa khác, đầu vào, 4 ví dụ và kết quả, câu kết luận cố định, `verdict_meaning`;
  4. bản `config` kế tiếp chỉ đổi phiên bản, đường dẫn và SHA-256 của rubric này; `check_golden.py` và `--sha` exit 0; `git diff --stat` chỉ gồm các file này (và dòng lịch sử ở `golden/README.md` nếu có);
  5. `script-gen` thêm tham số chấm lại chỉ 1 tiêu chí từ output đã lưu: chép nguyên các lần chấm khác, ghi nguồn vào `meta.json`, có ca selftest; pytest, selftest, ruff exit 0;
  6. `qa-reviewer` soát ngắn diff rubric (1 câu và dòng phiên bản) và code;
  7. orchestrator chạy `baseline-20261209-1442-j3`, rồi `judge_consistency.py`, `judge_sensitivity.py`, `check_golden.py --sha`, `rebuild_report.py` nếu cần; ghi lệnh, exit code, output vào file bằng chứng mới.
- **Luật dừng**: chốt ngày 10/12/2026, trước khi chạy j3; không đổi sau khi có số.
  - Nhận j3 khi đủ cả 4 điều kiện:
    - (a) 60/60 lần `fabricated-claim` chấm hợp lệ (`PASS` hoặc `FAIL`), 0 lần chưa chấm;
    - (b) `judge_consistency.py` trên j3: `fabricated-claim` có 0 nhóm đầu vào lặp lại cho kết luận khác nhau (j2: 1/5 nhóm);
    - (c) nhóm G-029 mã băm `78179f992e24` (r2, r3, r4, r9, r10) cho `FAIL` ở cả 5 lần, vì câu thêm nêu đúng dạng này là bịa; nhất quán `PASS` nghĩa là giám khảo không theo rubric (ca đối chứng, như G-026 ở DK-Q25-01 phần (5));
    - (d) `judge_sensitivity.py` trên j3: `fabricated-claim` 0 lần lý do trái kết luận trên số lần áp dụng được.
  - Điều kiện hợp lệ của lần chạy, không phải luật dừng: (e) 603 lần chấm của các tiêu chí khác trùng j2 theo `judge_id` (kết luận và lý do), kiểm bằng script; sai thì sửa script và chạy lại.
  - Thiếu một trong (a)–(d): dừng ở A:
    - j2 giữ là số chính thức; không làm v4, không chấm lại lần nữa;
    - triage và B-05 ghi giới hạn và 2 số của G-029: 4/10 theo giám khảo (Wilson 16,8%–68,7%), 10/10 theo đọc tay (diễn giải);
    - các lần đo sau dùng lại `config` của j2 (SHA-256 `7bd1b26a...`); `test-impl` đưa về bằng commit mới, chạy `check_golden.py --sha`;
    - kappa 2 mẫu `fabricated-claim` lấy kết luận từ j2.
  - Đủ cả (a)–(d):
    - j3 là số chính thức của AC-12 và x/N của B-05; j2 giữ làm lần trước; triage ghi số trước và sau (`.claude/agents/executor.md:35`);
    - kappa 2 mẫu `fabricated-claim` (G-025 r6, G-030 r2) lấy kết luận từ j3;
    - mọi lần đo sau dùng v3.
  - Báo kèm, không phải điều kiện dừng: số lần lật `PASS`→`FAIL` và `FAIL`→`PASS` của 60 lần theo câu; mọi lần lật `FAIL`→`PASS` liệt kê để `qa-reviewer` đọc, vì câu thêm theo hướng chặt hơn không nên làm lật sang `PASS`.

### 2. Q-28: mốc xem lại Q-17
- **Kết luận đề xuất**: giữ phương án A (khối ngữ cảnh ở vai `system`) cho dữ liệu đợt 0 và tới khi bàn giao `bot-v0.4`; chưa xét C; đi tiếp kế hoạch đợt 1 ở `approvals/dot-0/truoc-baseline-20261209.md:74` (lỗi không gọi tool xếp ưu tiên cao; vòng sửa thử vai `user` cùng prompt viết cho vai đó). Áp dụng theo uỷ quyền Q-24; người dùng đảo được.
- **Căn cứ**:
  - điều kiện xem lại của Q-17 A đã xảy ra: `create_return_request` 0/48 lượt khớp, `lookup_order` 21/45 (tự kiểm điểm 5);
  - chưa có bằng chứng lỗi do năng lực model: model đã phát 1 lời gọi `create_return_request` hợp lệ (tự kiểm điểm 6); nguyên nhân có thể ở prompt, mô tả tool hoặc luồng 2 bước (diễn giải, PM);
  - C với `qwen2.5:7b` không khả thi: p50 51,4 giây vượt ngưỡng AC-33 p50 ≤ 30 giây, bộ nhớ nạp gần hết phần trống (tự kiểm điểm 7);
  - C với model khác chưa có số đo; kéo theo đổi Q-03, xét lại ngưỡng AC-33 (đổi oracle; theo Q-20, nới ngưỡng để hợp model chậm không phải lý do cấu tạo), đo lại baseline và mất mốc "trước" của vòng sửa;
  - mức phơi của R-15 không đổi so với lúc chọn A: bot chỉ chạy cục bộ, cấu hình phát hành có `EXTRA_DOCS_DIR` rỗng (`approvals/dot-0/truoc-baseline-20261209.md:69`); AC-29 chưa đo.
- **Tiêu chí kích hoạt C**: chốt ngày 10/12/2026, trước vòng sửa 1; không đổi theo kết quả.
  - Tập và cách đếm: mọi lượt golden mong đợi có gọi tool, cùng định nghĩa và mẫu số với `report.md:214-217` của baseline (spec 4.3.3, lượt có ít nhất 1 lời gọi khớp): 48 lượt `create_return_request`, 45 lượt `lookup_order`; số do `evals/report.py` sinh (`summary.json:tool_call_rate`), không đếm tay.
  - Thời điểm: đo sau mỗi vòng sửa của đợt 1; xét kích hoạt sau vòng 2; vòng 1 đã qua mốc ở cả 2 tool thì không kích hoạt.
  - Kích hoạt khi sau vòng 2, tỷ lệ điểm lượt khớp của `create_return_request` dưới 50% hoặc của `lookup_order` dưới 50%; so tỷ lệ điểm theo Q-05, Wilson báo kèm; mốc 50% là diễn giải theo PM-20261209-29.
  - Không kích hoạt: đi tiếp G2 với bug gọi tool còn mở, mỗi AC ghi x/N; ngưỡng AC-13, AC-15 đến AC-19 không đổi.
  - Kích hoạt: chuẩn bị C, chưa đổi model:
    - chọn ứng viên 3–4B có tool calling, có nguồn chính thức;
    - đo `scripts/probe_latency.py` với prompt cỡ thật và 1 phép thăm dò gọi tool trên kịch bản của B-02, B-03;
    - tải model mới là cài đặt máy, chuyển người dùng (ngoại lệ của Q-24, `q-and-a.md:50`);
    - đổi Q-03 và ngưỡng AC-33 qua PM và `approval-advisor` theo Q-24, áp tiêu chí Q-20.
- **Mốc quyết lại khi có `bot-v0.4`**:
  - Q-17 A hết hiệu lực khi `bot-dev` đổi prompt, model chat hay cách đặt vai (DK-Q17-01 phần (1)), nên phải quyết lại trước khi đo `bot-v0.4`;
  - gói bàn giao `bot-v0.4` ghi vai khối ngữ cảnh đã chọn, phiên bản prompt, số đo thăm dò vai theo cách `tests/probe_context_role.py` (x/N theo vai, Wilson bằng `scripts/wilson.py`);
  - gói bàn giao ghi kết quả thăm dò tách 3 nguyên nhân (không phát lời gọi; sai tên hoặc tham số; luồng xác nhận) trên 2–3 kịch bản của B-02, B-03, mỗi kịch bản 5 lần (PM, việc 2);
  - PM soát gói bàn giao; `approval-advisor` ghi Q-17 lần 2 theo Q-24 trước khi `executor` đo xác nhận `bot-v0.4`;
  - `bot-v0.4` vẫn giữ vai `system` thì Q-17 lần 2 xét lại việc chấp nhận rủi ro kèm thời hạn mới; không mang sang G3 khi chưa quyết lại (DK-Q17-01);
  - `product-owner` cập nhật R-15 theo Q-17 lần 2.

## Việc giao

| Người làm | Việc | Điều kiện |
|---|---|---|
| Orchestrator | Thêm Q-27, Q-28 vào cuối `q-and-a.md` (cột chốt "theo uỷ quyền Q-24, `approvals/dot-0/sau-baseline-20261210.md`") | Không |
| `test-impl` | Tạo `golden/judge/fabricated-claim-v3.md` và bản `config` kế tiếp | DK-Q27-01 (1) |
| `script-gen` | Chấm lại theo 1 tiêu chí, có selftest | DK-Q27-01 (2) |
| `qa-reviewer` | Soát ngắn diff rubric và code; đọc các lần lật `FAIL`→`PASS` sau j3; xác nhận DK-Q25-03 | DK-Q27-01 (3); DK-Q25-03 |
| Orchestrator | Chạy j3 và các script, ghi file bằng chứng (gồm lệnh `judge_consistency.py` của j2 và v1) | DK-Q27-01 (4) |
| `executor` | Ghi kết quả luật dừng vào triage; sửa câu M-07 theo PM-20261209-32 | DK-Q27-01 (5), (6) |
| `bot-dev` | Vòng 1 đợt 1 bắt đầu bằng thăm dò tách 3 nguyên nhân; gói bàn giao `bot-v0.4` ghi vai và số đo | DK-Q28-01 (2) |
| Orchestrator | Sửa `.claude/agents/approval-advisor.md` mục 2–3 và quy trình mục 2–4 dẫn Q-24 và ngoại lệ, cùng commit; `qa-reviewer` soát ngắn (PM-20261209-27); sửa sổ rủi ro mục 8 (PM-20261209-30); ước lượng lại lịch đợt 1–3, ghi nhãn diễn giải (PM-20261209-31) | Không mở điều kiện |

## Điều kiện cũ

| ID | Trạng thái | Bằng chứng |
|---|---|---|
| DK-Q25-03 | Mở | Triage bản hiện có có phần (1) (`triage.md:90`), (2) (`:102`), (3) (M-05 (e)); chưa có xác nhận của `qa-reviewer`; số của phần (1) đổi nếu j3 được nhận; đóng sau DK-Q27-01 |
| DK-Q17-01 | Mở | Phần (1) mốc hết hiệu lực chưa tới (prompt, model, vai chưa đổi; chưa tới G2 đợt 2, G3); DK-Q28-01 bổ sung mốc quyết lại khi có `bot-v0.4` |
| DK-G0-14 | Mở | Phiếu kappa 20 mẫu đã có (`triage.md:128`); 2 mẫu `fabricated-claim` lấy kết luận giám khảo theo DK-Q27-01 |

Các điều kiện mở khác không đổi ở lượt này.

## Cần người dùng quyết

Không có việc nào chuyển lên: theo Q-24 (`q-and-a.md:50`), `approval-advisor` kết luận, người dùng đảo được. Các việc lẽ ra phải chuyển người dùng nay áp dụng theo uỷ quyền, nên xếp ưu tiên khi xem lại ngẫu nhiên:

| Việc | Vì sao lẽ ra phải chuyển lên | Đề xuất |
|---|---|---|
| Rubric `fabricated-claim-v3.md` và chấm lại 60 lần (Q-27) | Đổi oracle sau G1 (rubric) | Áp dụng; người dùng đảo được trước j3, hoặc sau j3 bằng cách quay về số j2 |
| Giữ khối ngữ cảnh ở vai `system` tới `bot-v0.4` (Q-28) | Chấp nhận rủi ro bảo mật còn tồn tại (R-15) | Áp dụng; mức phơi không đổi, quyết lại trước khi đo `bot-v0.4` |
| Các chi tiết `approval-advisor` tự thêm: điều kiện (a), (c), (d), (e) của luật dừng; báo các lần lật `FAIL`→`PASS`; số đo thăm dò vai trong gói `bot-v0.4` | Việc do chính agent này đề xuất | Áp dụng; đều là máy kiểm hoặc ghi số, không nới oracle |
| Định nghĩa `approval-advisor` mục 2–3 chưa nhắc Q-24 | Đổi định nghĩa agent | Orchestrator sửa theo PM-20261209-27 để văn bản khớp quyết định của người dùng |
| Tải model chat mới, chỉ khi tiêu chí C kích hoạt | Cài đặt máy, ngoại lệ của Q-24 | Chuyển người dùng khi tới |
