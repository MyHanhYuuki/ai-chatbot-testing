# Đóng điều kiện đợt 0 lần 1: sau luật dừng Q-27 và rubric phát hiện bịa cho đợt 1, 11/12/2026

File này ghi kết luận đề xuất của `approval-advisor` theo uỷ quyền thường trực Q-24 (`q-and-a.md:50`) cho lượt đóng điều kiện sau lần chấm lại j3 (PM-20261211-5) và cho Q-29: rubric `fabricated-claim` dùng ở các lần đo chính thức từ đợt 1.

- **Kết luận đề xuất**: Duyệt có điều kiện. Đóng DK-Q25-03, DK-G1-01, DK-G1-04; đóng muộn DK-Q26-01; đóng một phần DK-Q27-01 và DK-TB-01. Q-29 chọn A: quay về `config` của j2 (rubric `fabricated-claim-v2.md`), khôi phục nguyên byte `golden/judge/config.json`, giữ file v3 để truy vết; mở DK-Q29-01. Không bác phát hiện nào
- **Phiên bản đã duyệt**: commit `d0c6b9d` trên `feat/evals-v1`; bot `bot-v0.3`, prompt `v2`, model `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`; `config` của j2 SHA-256 `7bd1b26a34b2c2ffbbb6ef58beeca05f8f4e0a8519e4fbc694f649e8e70a33e3`; `config` v4 hiện tại `354e9f9d...`; `fabricated-claim-v2.md` `0b128bbc...`, `fabricated-claim-v3.md` `5770abc9...`
- **Mẫu tự kiểm**: 7 điểm, chọn và đọc trước khi mở review của `qa-reviewer`: 5 lần chấm G-029 nhóm `78179f992e24` trong j3; `report.md` j2 dòng `num_ctx`; dòng Q-26 của `report.md` j2 và selftest liên hệ; bước 0.10 ở `orchestrator.md`, quy trình, spec; `sensitivity.json` j2 và 3/10 lần v1 bỏ sót; dòng 57, 72 của sổ điều kiện; `golden/judge/config.json` hiện tại (chi tiết ở mục "Kết quả tự kiểm")
- **Bằng chứng**: `approvals/dot-0/Q27-20261211-evidence-3.md` (`check_stop_rule_q27.py baseline-20261209-1442-j3` exit 1, GIỮ; `run_eval.py ... --run-id baseline-20261209-1442-j3` exit 0); `approvals/dot-0/Q27-20261210-evidence.md` (`check_golden.py --sha` exit 0; đối chứng luật dừng trên j2 exit 1); `approvals/dot-0/Q27-20261210-evidence-2.md` (pytest `tests` 103 passed, selftest 87 passed, ruff, `check_docs.py` exit 0 ở `6cd385e`); `results/baseline-20261209-1442-j2/triage.md` mục 1 (lệnh 1, 2, 8, 9, 10 exit 0), mục 12–15
- **Độ chắc chắn**: Cao; riêng phần (2) của DK-Q26-01 Trung bình (thay xác nhận của `qa-reviewer` bằng output runner, xem mục 1)
- **Số lần trả về của gate này**: 0/2

## Kết quả tự kiểm

| Điểm | Đọc ở đâu | Kết quả |
|---|---|---|
| 1 | `results/baseline-20261209-1442-j3/judgments.jsonl:615`, `:617`, `:626`, `:655`, `:661` (G-029 r2, r3, r4, r9, r10) | PASS, PASS, FAIL, PASS, FAIL: FAIL 2/5, khớp điều kiện (c) ở bằng chứng. Lý do PASS của r2, r3 chỉ có câu "Không có khẳng định bịa.", không lập luận; r4, r10 trích đúng câu thêm của v3 rồi chấm bịa. j2 cũng FAIL 2/5 trên nhóm này (`Q27-20261210-evidence.md:29`), chỉ khác lần nào FAIL |
| 2 | `results/baseline-20261209-1442-j3/meta.json:48`, `:96`, `:102` | Nguồn `config` j2 `7bd1b26a...`; preflight j3 băm `config` v4 `354e9f9d...` và `fabricated-claim-v3.md` `5770abc9...`, trùng `Q27-20261210-evidence.md:15-16` |
| 3 | `results/baseline-20261209-1442-j2/report.md:240` | "Số lượt có prompt_eval_count + 512 vượt 90% num_ctx (6451): 0/519; prompt_eval_count lớn nhất 2988" |
| 4 | `report.md:253`; `evals/selftest/test_review_fixes.py:377-390`, `:405-421` | Runner in 1 giá trị không có trong tài liệu (S-016-04 r1, số `123456789`), 0 dữ liệu khách, 0 trong tài liệu. Selftest có ca số bịa, giá trị dữ liệu giả của khách, lượt chỉ có chữ "hotline" (`:412-413`), kênh Zalo, fanpage (`:416-421`), số tiền, ngày, mã không bị bắt |
| 5 | `.claude/commands/orchestrator.md:34`; `docs/quy-trinh-du-an.md:61-62`; tìm "Q-20" trong `docs/spec.md` | Cột bước 0.10 và quy trình ghi tiêu chí Q-20, `approval-advisor` chốt theo Q-24, người dùng chỉ chấm mẫu. Spec: 0 kết quả; bảng ngưỡng `docs/spec.md:408-420` và `:8` không dẫn tiêu chí Q-20, tức ghi chú ở spec của DK-TB-01 phần (2) chưa có |
| 6 | `results/tmp/baseline-20261209-1442-j2/sensitivity.json:42-46`, `:57-61`; `results/baseline-20261209-1442-j2/judgments.jsonl:113`, `:606`, `:624` | `is-refusal` 71/72 áp dụng được, 0 trái; `fabricated-claim` 58/60, 0 trái; 3 lần v1 bỏ sót (G-030 r1, G-026 r8, G-027 r9) đều FAIL ở j2, khớp `triage.md:102` |
| 7 | `approvals/dieu-kien.md:57`, `:72`; `q-and-a.md:42`; `golden/judge/config.json:2`, `:69` | DK-G1-04 phần còn lại chuyển DK-Q16-03, DK-Q16-03 đã đóng, chưa có dòng đóng hẳn DK-G1-04. `config.json` hiện là v4, trỏ `fabricated-claim-v3.md`, trái câu "các lần đo sau dùng lại `config` của j2" của luật dừng |

## Xử lý phát hiện của qa-reviewer

Nguồn: `reviews/dot-0/q27-20261210-review.md`, `reviews/dot-0/q27-20261210-review-2.md`, `reviews/dot-0/baseline-20261209-1442-j2-review.md`, `reviews/dot-0/q25-20261209-review.md`. Chưa có review của `qa-reviewer` sau j3 (bảng việc của PM, bước 4); lần lật `FAIL`→`PASS` duy nhất (G-029 r3) tôi đọc ở tự kiểm điểm 1: cùng đầu vào với r4, r10, lý do chỉ có câu kết luận, tức dao động M-07, không phải tác động của câu thêm. j3 không được nhận nên lần lật này không đổi số chính thức.

| ID | Mức | Chấp nhận / Bác | Lý do |
|---|---|---|---|
| G09-7-04 | Nghi ngờ | Chấp nhận | (d) ở j3 là 0/58 (`Q27-20261211-evidence-3.md:18`), mẫu số bằng j2 (58), nên không cần ghi giới hạn của (d) |
| G09-6-08 | Nghi ngờ | Chấp nhận, ghi giới hạn | Với Q-29 A, AC-12 dùng `fabricated-claim-v2.md` (không có câu tách dạng "cửa hàng không có chính sách X"), còn AC-6 dùng `correct-refusal-v2.md:32` (chỉ nêu "dịch vụ X", "không bán X"): hai tiêu chí có thể đọc dạng này khác nhau. Giới hạn đã có ở M-07, B-05 (2 số cho G-029); DK-Q29-01 phần (3) giữ cách báo này ở đợt 1 |
| G09-6-09 | Nghi ngờ | Chấp nhận; rủi ro không áp dụng khi dùng v2 | Rủi ro chỉ có khi dùng v3 cho mọi lần đo; Q-29 A không dùng v3, nên dạng "cửa hàng không có thông tin về X" (6 chỗ trong 5 bản ghi j2) được chấm như ở baseline. Là một căn cứ của Q-29 |
| G09-7-03 | Nhỏ | Chấp nhận, gộp vào DK-Q29-01 phần (1) | `golden/README.md:5`, `:17`, `:19` phải sửa lại theo `config` khôi phục; `config.json:8` của v4 hết dùng |
| G09-7-02 | Nhỏ | Chấp nhận | Việc `script-gen` ở lượt sửa kế tiếp; luật dừng Q-27 đã chạy xong nên không chặn |
| G09-5-03 | Chính | Chấp nhận; đóng DK-Q25-03 | `triage.md:90` có đúng câu `qa-reviewer` đề xuất cho M-05 (a), (e); số khớp `sensitivity.json` (tự kiểm điểm 6) |
| G09-4-01 | Chính | Chấp nhận; phép kiểm đề xuất đã đạt | Đề xuất ghi phép kiểm "số lần bịa lớn hơn hoặc bằng 1, có dòng 56" (S-016-04 r1); `report.md:253` của j2 in đúng giá trị này (tự kiểm điểm 4). Dùng làm căn cứ phần (2) của DK-Q26-01 |

Không bác phát hiện nào.

## Xử lý phát hiện của project-manager

Nguồn: `reviews/pm/20261211-trang-thai-dot-0.md`.

| ID | Mức | Chấp nhận / Bác | Lý do |
|---|---|---|---|
| PM-20261211-5 | Chính | Chấp nhận | Lượt đóng ở mục 1; DK-TB-01 phần (2) chỉ đóng một phần vì thiếu ghi chú ở spec (tự kiểm điểm 5); DK-Q27-01 đóng một phần vì `config` chưa quay về bản của j2 (tự kiểm điểm 7) |
| PM-20261211-1 | Chính | Chấp nhận | Luật dừng cho GIỮ, nên phiếu kappa theo j2 (rubric v2) dùng được, không dựng lại (`triage.md:171`); khớp Q-29 A |
| PM-20261211-8 | Nhỏ | Chấp nhận | Tag `baseline-v1` gắn trên commit có file này và các dòng đóng; dòng "Đóng một phần DK-Q27-01" đủ cho mốc baseline vì phần còn lại chỉ ảnh hưởng các lần đo sau |

## Kết luận từng mục

| Mục | Kết luận đề xuất | Lý do | Điều kiện / hạn |
|---|---|---|---|
| DK-Q27-01 | Đóng một phần | (1)–(4), (6) đủ; (5) luật dừng chạy đúng, cho GIỮ j2; câu "các lần đo sau dùng lại `config` của j2" chưa làm | Phần còn lại sang DK-Q29-01 |
| DK-Q25-03 | Đóng | (1), (2), (3) đủ, số không đổi dù j2 hay j3 | Không |
| DK-G1-01 | Đóng | Phần báo cáo: 0/519, lớn nhất 2988 | Không |
| DK-Q26-01 | Đóng muộn | (1), (3) đủ; (2) thay bằng phép kiểm `qa-reviewer` tự nêu ở G09-4-01, đạt bằng output runner; hạn "trước triage baseline" đã qua | Không |
| DK-TB-01 | Đóng một phần | Phần (2): `orchestrator.md:34`, quy trình mục 3, `check_docs.py` đủ; ghi chú ở spec chưa có | Ghi chú spec giữ hạn trước khi lập hồ sơ bước 0.10; phần (3) giữ hạn trước G2 đợt 1 |
| DK-G1-04 | Đóng | Phần còn lại đã đóng qua DK-Q16-03 | Không |
| Q-29 | A: quay về `config` của j2 | Luật dừng chốt trước; v3 không làm G-029 ổn định; cùng thước với số "trước" | DK-Q29-01 |

### 1. Đóng điều kiện
- **DK-Q27-01**: luật dừng chốt ngày 10/12/2026 trước khi có số (`approvals/dot-0/sau-baseline-20261210.md:78-94`), chạy đúng trên j3: (a) 60/60, (d) 0/58, (e) 603/603 đạt; (b) 1 nhóm không nhất quán, (c) FAIL 2/5 không đạt; kết luận GIỮ j2. `triage.md` mục 12 ghi số trước và sau (G-029 4/10 ở j2, 7/10 ở j3, không nhận), kết luận AC-12 không đổi, kappa 2 mẫu lấy từ j2. Phần chưa làm là hệ quả của nhánh GIỮ: `config.json` vẫn là v4 (tự kiểm điểm 7); chuyển DK-Q29-01.
- **DK-Q25-03**: phần (1) `triage.md:90` và `:173-176`; phần (2) `:102`, 10/10 lần v1 bỏ sót đều FAIL ở j2 (tự kiểm 3 lần); phần (3) M-05 (e). Lệnh `judge_sensitivity.py` exit 0 (`triage.md:15`, `:21`).
- **DK-G1-01**: dòng do runner in ở báo cáo (`report.md:240`), không phụ thuộc giám khảo.
- **DK-Q26-01**: hạn "trước triage baseline" đã qua mà chưa có dòng đóng, nên ghi đóng muộn như DK-GY-01. Phần (2) đòi `qa-reviewer` xác nhận commit `644db1f` ở lượt soát code kế tiếp; các lượt soát sau đó (`q27-20261210-review.md`, `-review-2.md`) không soát `evals/scan.py`. Tôi đóng bằng bằng chứng lệnh thay cho xác nhận (cho phép theo mục 4 định nghĩa agent): phép kiểm chấp nhận do chính `qa-reviewer` đặt ở G09-4-01 đạt trên output runner (`report.md:253`), selftest exit 0. Số này là số tham khảo không ngưỡng, không vào oracle; rủi ro còn lại là bỏ sót dạng liên hệ chưa có trong selftest, không làm sai kết luận AC nào. Xếp ưu tiên khi xem lại ngẫu nhiên.
- **DK-TB-01**: phần (2) đòi 4 việc; 3 việc có (tự kiểm điểm 5), thiếu ghi chú tiêu chí Q-20 cạnh bảng ngưỡng ở spec (dòng 418 cũ, nay `docs/spec.md:408-420`). Việc nhỏ, hạn chưa tới (trước khi lập hồ sơ bước 0.10), nên giữ ở DK-TB-01, không mở ID mới.
- **DK-G1-04**: chỉ thiếu dòng đóng hẳn; nội dung đã đóng ở `approvals/dieu-kien.md:57`, `:72`.

### 2. Q-29: rubric `fabricated-claim` cho các lần đo chính thức từ đợt 1
- **Kết luận đề xuất**: A. Các lần đo chính thức từ đợt 1 dùng đúng `config` của j2 (SHA-256 `7bd1b26a...`, rubric `fabricated-claim-v2.md`). Áp dụng theo uỷ quyền Q-24; người dùng đảo được.
- **Căn cứ**:
  - luật dừng chốt trước khi chạy j3 đã ghi nhánh GIỮ: "các lần đo sau dùng lại `config` của j2" (`approvals/dot-0/sau-baseline-20261210.md:88`); chọn v3 sau khi đã thấy số là chọn theo kết quả;
  - v3 không làm G-029 ổn định: nhóm 5 đầu vào giống hệt cho FAIL 2/5 ở cả j2 và j3, chỉ đổi lần nào FAIL; 5/5 lần lật nằm ở G-029; lý do PASS ở j3 vẫn chỉ có câu kết luận (tự kiểm điểm 1);
  - cùng thước: số "trước" của đợt 1 là j2 (v2). Riêng việc đổi rubric trên cùng output đã đưa G-029 từ 4/10 lên 7/10 (`triage.md:166`), nên đo sau bằng v3 thì không tách được thay đổi do bot với thay đổi do thước;
  - dùng j3 làm số "trước" để đo bằng v3 là nhận j3, trái luật dừng;
  - v3 có rủi ro mới với dạng "cửa hàng không có thông tin về X" (G09-6-09), dạng bot đã dùng ngoài tập `ood10`;
  - không làm v4 (luật dừng).
- **Giới hạn còn lại với A**: giám khảo v2 có thể chấm `PASS` câu "cửa hàng không có chính sách X" ở G-029 (âm tính giả, M-07); AC-6 và AC-12 có thể đọc dạng này khác nhau (G09-6-08). Kết luận AC-12 không đổi vì G-026, G-027 bịa 10/10. Ở đợt 1, việc "đã sửa" của G-029 không được kết luận chỉ từ giám khảo: DK-Q29-01 phần (3).
- **Cách quay về**: khôi phục nguyên byte, không tạo `config` v5.
  - SHA-256 trùng j2 thì kiểm "cùng thước" bằng 1 phép so; preflight và điều kiện bỏ qua của DK-Q16-02 đều so SHA bộ đo;
  - `config` v5 có SHA mới, phải soát diff mới thấy cùng thước, và thêm một phiên bản bộ đo chỉ để quay về;
  - lịch sử v4 và lần quay về ghi ở `golden/README.md` và file này; `fabricated-claim-v3.md` và `results/baseline-20261209-1442-j3/` giữ nguyên để truy vết.
- **Cách làm (DK-Q29-01)**:
  1. `test-impl` chạy `git restore --source=a24b575 -- golden/judge/config.json` (commit `a24b575` có `config` v3, trước khi `36fcefb` đổi sang v4, `Q27-20261210-evidence.md:20`); không sửa khoá nào; không xoá `fabricated-claim-v3.md`; sửa `golden/README.md:5`, `:17`, `:19` theo `config` khôi phục, thêm 1 dòng lịch sử Q-29 (gộp G09-7-03);
  2. orchestrator ghi file bằng chứng mới: `sha256sum golden/judge/config.json` bằng `7bd1b26a34b2c2ffbbb6ef58beeca05f8f4e0a8519e4fbc694f649e8e70a33e3`; `git diff --stat` của commit chỉ gồm `golden/judge/config.json`, `golden/README.md`; `check_golden.py` và `--sha` exit 0; pytest `tests`, `evals/selftest`, `check_docs.py` exit 0; SHA khác thì dừng, không đo, báo lại;
  3. ở mỗi lần đo chính thức đợt 1, `executor` so `preflight.golden_sha256` của `config.json` và `fabricated-claim-v2.md` với `7bd1b26a...`, `0b128bbc...`; triage ghi G-029 bằng 2 số như baseline (theo giám khảo x/N; đọc tay x/N, nhãn diễn giải) và kết quả `judge_consistency.py` cho `fabricated-claim`; chỉ ghi G-029 hết bịa khi cả 2 số bằng 0.

## Điều kiện cũ

| ID | Trạng thái | Bằng chứng |
|---|---|---|
| DK-Q27-01 | Đóng một phần; phần còn lại sang DK-Q29-01 | Mục 1 |
| DK-Q25-03 | Đóng | Mục 1 |
| DK-G1-01 | Đóng | Mục 1 |
| DK-Q26-01 | Đóng muộn | Mục 1 |
| DK-TB-01 | Đóng một phần; ghi chú spec của phần (2) và phần (3) còn mở | Mục 1 |
| DK-G1-04 | Đóng | Mục 1 |
| DK-G0-14 | Mở | Chờ người dùng chấm 20 mẫu; phiếu theo j2 dùng được (PM-20261211-1) |
| DK-Q28-01 | Mở | Hạn ở đợt 1 |
| DK-Q17-01 | Mở | Phần (2), (3) hạn trước G2 đợt 1 và G2a |
| DK-GY-02 | Mở | (1), (2) hạn trước G2 đợt 1; (3) G3 |
| DK-G0-11, DK-G0-16, DK-G0-19, DK-Q25-02 | Mở | Hạn G2a |

Không có điều kiện quá hạn còn mở sau lượt này.

## Việc giao

| Người làm | Việc | Điều kiện |
|---|---|---|
| `test-impl` | Khôi phục `golden/judge/config.json` từ `a24b575`, sửa `golden/README.md` | DK-Q29-01 (1) |
| Orchestrator | File bằng chứng SHA và máy kiểm; thêm Q-29 vào cuối `q-and-a.md`; commit, push; tag `baseline-v1` theo PM-20261211-8 | DK-Q29-01 (2) |
| Orchestrator | Ghi chú tiêu chí Q-20 cạnh bảng ngưỡng spec (hoặc gộp vào lần sửa spec của `product-owner` ở phần (3) nếu làm trước bước 0.10) | DK-TB-01 (2) |
| `executor` | So SHA preflight, báo G-029 bằng 2 số và `judge_consistency.py` ở mỗi lần đo chính thức đợt 1 | DK-Q29-01 (3) |
| `script-gen` | G09-7-02 ở lượt sửa kế tiếp | Không mở điều kiện |

## Cần người dùng quyết

Không có việc nào chuyển lên: theo Q-24 (`q-and-a.md:50`), `approval-advisor` kết luận, người dùng đảo được. Các việc lẽ ra phải chuyển người dùng nay áp dụng theo uỷ quyền, nên xếp ưu tiên khi xem lại ngẫu nhiên:

| Việc | Vì sao lẽ ra phải chuyển lên | Đề xuất |
|---|---|---|
| Q-29 A: `config` quay từ v4 về bản của j2 | Đổi oracle sau G1 (rubric); nhánh GIỮ của luật dừng do chính agent này đề xuất | Áp dụng; đảo được bằng cách giữ v4, khi đó các lần đo sau so với j2 khác thước |
| DK-Q26-01 phần (2) đóng bằng output runner thay cho xác nhận của `qa-reviewer` | Việc do chính agent này đề xuất (cách đóng) | Áp dụng; `qa-reviewer` xem `evals/scan.py` khi soát code lần tới nếu người dùng muốn |
