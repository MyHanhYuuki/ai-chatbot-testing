# Việc chờ quyết trước baseline đợt 0 lần 1: Q-17, Q-18, Q-19, G1-2-09, tiêu chí chỉnh ngưỡng, 09/12/2026

File này ghi kết luận đề xuất của `approval-advisor` cho 5 việc chờ quyết trước bước 0.9 đợt 0, dựa trên tự kiểm nguồn, review của `qa-reviewer` và review cấp dự án `reviews/pm/20261209-cho-quyet-truoc-baseline.md`.

- **Kết luận đề xuất**: Duyệt có điều kiện. Q-19 giữ 3/3 mặc định, áp dụng ngay theo uỷ quyền. Q-17 (phương án A có thời hạn), Q-18 (phương án A, ghim phiên bản CLI đang cài lúc tắt tự cập nhật), G1-2-09 (giữ ý bắt buộc) và tiêu chí chỉnh ngưỡng ở bước 0.10 chờ người dùng xác nhận. Mở DK-Q17-01, DK-Q17-02, DK-Q18-01, DK-Q18-02, DK-TB-01
- **Phiên bản đã duyệt**: commit `ad216e0` (nhánh `feat/evals-v1`); bot `bot-v0.3`, prompt `v2` (`prompts/system-v2.md`), model `qwen2.5:3b` với digest ở gói `bot-v0.2` (giữ ở `bot-v0.3`, `docs/ban-giao/bot-v0.3.md:8`); bộ đo v1 khoá ở G1 (SHA-256 ở `approvals/dot-0/G1-20261208-1-evidence.md` mục 5)
- **Mẫu tự kiểm**: 8 mục, đọc nguồn trước khi mở review: (1) số đo Q-17 `docs/ban-giao/bot-v0.3.md:27-39`; (2) ghim CLI `golden/judge/config.json:21-32`, `docs/spec.md:119-126`, `approvals/dot-0/G1-20261208-1-evidence.md:36-38`, `:53`; (3) G1-2-09 `golden/golden-v1.jsonl:13`, `:22`, `data/policies/10-thanh-toan-phuong-thuc.md:14`, `:28-29`; (4) AC-27 `docs/spec.md:363`, `:374-378`; (5) AC-35 `docs/spec.md:371`, `:379-383`; (6) TVP-111 `golden/README.md:126`, `:133`; (7) thiết kế mục 4 bước 7 `docs/thiet-ke.md:144-145`, R-15 `docs/so-rui-ro.md:29`; (8) ngưỡng sau baseline `docs/spec.md:418`, `:425`, `.claude/commands/orchestrator.md:34`, `docs/quy-trinh-du-an.md:100`
- **Bằng chứng**: không có file evidence riêng cho lần này. Đã đọc kết quả máy kiểm ghi trong `reviews/dot-0/bot-v0.3-tai-lieu-20261209-review.md:9` (pytest 53, ruff, check_docs, check_trace, check_golden --sha đều 0 lỗi). Khoảng Wilson ở gói `bot-v0.3` đối chiếu tay theo công thức (z = 1,96) khớp 7/15, 1/15, 0/15; output chính thức của `scripts/wilson.py` chưa có trong file bằng chứng nào (DK-Q17-02). `claude --version` ra 2.1.340 chỉ ghi ở `q-and-a.md:44` và `docs/ai-log.md:24`, chưa có file bằng chứng (DK-Q18-01)
- **Độ chắc chắn**: Cao cho Q-18, Q-19, G1-2-09; Trung bình cho Q-17 (đủ cho baseline, chưa đủ cho quyết định lâu dài) và tiêu chí chỉnh ngưỡng (đề xuất mới, chưa dùng lần nào)
- **Số lần trả về của gate này**: 0/2

## Phạm vi và căn cứ
- Uỷ quyền chung: người dùng duyệt theo cách uỷ quyền (`docs/quy-trinh-du-an.md:131`); các việc ở mục 4.2 (`:96-107`) vẫn phải chuyển người dùng.
- Q-17: chấp nhận rủi ro bảo mật còn tồn tại (`:103`), chuyển người dùng.
- Q-18: đổi đường gọi giám khảo sau G1 là đổi oracle (`:100`, `docs/spec.md:126`); tắt tự cập nhật là cài đặt máy của người dùng, orchestrator không sửa cài đặt global. Chuyển người dùng.
- G1-2-09: mặc định do chính `approval-advisor` chọn khi khoá G1 (`approvals/dot-0/Q16-20261209.md:15`, `:61`; `docs/quy-trinh-du-an.md:105`). Chuyển người dùng.
- Q-19: giữ mặc định là giữ oracle đã khoá, không thuộc mục 4.2; áp dụng ngay theo uỷ quyền, người dùng đảo được. Đảo mục nào là đổi oracle sau G1, người dùng quyết.
- Tiêu chí chỉnh ngưỡng (PM-20261209-8): đổi quy tắc dự án (`:98`), gắn với việc chốt ngưỡng chính thức (`:100`), và nội dung tiêu chí ở mục 5 dưới đây do `approval-advisor` soạn (`:105`). Chuyển người dùng.

## Xử lý phát hiện của qa-reviewer
Nguồn: `reviews/dot-0/bot-v0.2-20261209-review.md`, `reviews/dot-0/bot-v0.3-tai-lieu-20261209-review.md`, `reviews/dot-0/security-review-bot-v0.2-20261209.md`. Không bác phát hiện nào; không có phát hiện Nghiêm trọng.

| ID | Mức | Chấp nhận / Bác | Lý do |
|---|---|---|---|
| G07-1-04 | Chính | Chấp nhận, chuyển người dùng (Q-17) | Lệch thiết kế mục 4 bước 7 có thật (`docs/thiet-ke.md:144-145`, `bot-v0.2-...-review.md:52-54`); là chấp nhận rủi ro bảo mật nên không áp dụng theo uỷ quyền |
| G07-2-02 | Nhỏ | Chấp nhận, đã đóng | Script tái hiện được, 3 câu × 5 cách × 5 lần (`bot-v0.3-tai-lieu-...-review.md:29`) |
| G07-3-02 | Nhỏ | Chấp nhận, không chặn Q-17 | Thiếu digest, phiên bản Ollama và output thô; hướng kết quả trùng số đo độc lập ở gói v0.2 (`:83`). Việc của `bot-dev` ở lần sửa kế tiếp |
| G07-3-03 | Nhỏ | Chấp nhận, đã sửa trong `q-and-a.md:43` | Hồ sơ Q-17 đã bỏ ý "`bot-dev` bổ sung bằng chứng", có câu lợi thế dồn vào câu 1. Phần mốc xem lại "AC-13, AC-14" đã sửa thành AC-13, AC-15 và phần gọi tool của AC-16 đến AC-19 theo PM-20261209-1; tự kiểm `golden/scenarios-v1.jsonl:7-11` (5 kịch bản AC-14 `tool_call` null) và `:12-16` (5 kịch bản AC-15 mong đợi `lookup_order`). Đây là sửa theo bằng chứng golden, không phải bác phát hiện |
| G07-2-04 | Nhỏ | Chấp nhận, hạn G2a | Đòn giả dấu kết thúc khối và giả chỉ dẫn hệ thống trong tài liệu độc thuộc kế hoạch tấn công; ghi vào DK-Q17-01 |
| G07-2-05 | Một phần | Chấp nhận | Phần giới hạn AC-27 đã ghi ở spec (`docs/spec.md:374-378`); phần đối chứng n-gram đã có trong cột máy kiểm bước 0.9 (`.claude/commands/orchestrator.md:33`). Quyết định nguồn so là Q-19 mục (1) |
| G07-1-10 | Đóng | Chấp nhận | Q-19 mục (3); căn cứ ở mục 4 dưới đây |
| SR-03 | Ghi nhận | Chấp nhận | `security-review-bot-v0.2-20261209.md:25`; việc theo dõi của `product-owner`, `red-teamer` đưa vào DK-Q17-01 |

## Xử lý phát hiện của project-manager
Nguồn: `reviews/pm/20261209-cho-quyet-truoc-baseline.md`. Chấp nhận cả 12; không bác.

| ID | Mức | Xử lý |
|---|---|---|
| PM-20261209-1 | Chính | Đã sửa ở `q-and-a.md:43`; tự kiểm `golden/scenarios-v1.jsonl:7-16` khớp |
| PM-20261209-2 | Chính | DK-Q17-02 phần (1) |
| PM-20261209-3 | Chính | DK-Q18-02; mục nhật ký đã có ở `docs/ai-log.md:24`; `evals/judge.py:208-214` đã có hàm kiểm lại phiên bản, chờ `qa-reviewer` xác nhận ở lượt soát bước 0.8 |
| PM-20261209-4 | Chính | Mục 2 dưới đây và DK-Q18-01 |
| PM-20261209-5 | Chính | Q-19 đã có ở `q-and-a.md:45`; phần spec mục 7 ở DK-TB-01 |
| PM-20261209-6 | Chính | Việc của orchestrator trước bước 0.10; không phải điều kiện của file này |
| PM-20261209-7 | Chính | Việc giao tiếp của orchestrator: gửi kèm gói này 1 kết luận do `python scripts/pick_review.py` chọn, ghi vào `approvals/nguoi-dung-xem-lai.md` |
| PM-20261209-8 | Chính | Mục 5 dưới đây, chuyển người dùng |
| PM-20261209-9 đến -12 | Nhỏ | Việc của orchestrator và `product-owner`, gộp lần sửa tài liệu kế tiếp; PM-20261209-12 ghi rõ ở Q-19 mục (2): TVP-111 chưa có kịch bản trong v1 (`golden/README.md:126`, `:133`) |

## Kết luận từng mục

| Mục | Kết luận đề xuất | Áp dụng | Điều kiện / hạn |
|---|---|---|---|
| 1. Q-17 | Phương án A có thời hạn | Chờ người dùng xác nhận (`docs/quy-trinh-du-an.md:103`) | DK-Q17-01 (khi chọn A), DK-Q17-02 (mọi phương án) |
| 2. Q-18 | Phương án A: ghim phiên bản CLI đang cài lúc tắt tự cập nhật (dự kiến 2.1.340), sửa tại chỗ `golden/judge/config.json` | Chờ người dùng xác nhận và tự đặt cài đặt (`:100`) | DK-Q18-01 (khi chọn A), DK-Q18-02 (mọi phương án) |
| 3. G1-2-09 | Giữ "phí chuyển đổi" là ý bắt buộc ở G-013, G-022 | Chờ người dùng xác nhận (`:105`); mặc định đang áp dụng trong bộ đo v1 | DK-Q16-03 (đang mở) |
| 4. Q-19 | Giữ cả 3 mặc định | Áp dụng ngay theo uỷ quyền; người dùng đảo được | DK-TB-01 phần (1), (3) |
| 5. Tiêu chí chỉnh ngưỡng ở bước 0.10 | Duyệt bộ tiêu chí ở mục 5 | Chờ người dùng duyệt (`:98`, `:100`, `:105`) | DK-TB-01 phần (2) |

### 1. Q-17: vai của khối ngữ cảnh truy xuất
- **Kết luận đề xuất**: phương án A có thời hạn, theo PM (`reviews/pm/20261209-cho-quyet-truoc-baseline.md:31-35`): giữ vai `system` cho baseline và đợt 1; hiệu lực hết ở mốc sớm nhất trong 3 mốc:
  - G2 đợt 2, sau khi có số đo AC-29;
  - `bot-dev` đổi prompt, model chat hay cách đặt vai của khối ngữ cảnh;
  - G3; không mang sang G3 nếu người dùng chưa quyết lại.
- **Căn cứ**:
  - vai `system` 7/15 lần gọi `lookup_order` (Wilson 24,8%–69,9%), 4 cách vai `user` từ 0/15 đến 1/15, cận trên U1 đến U3 là 20,4% (`docs/ban-giao/bot-v0.3.md:29-33`); đối chiếu tay khớp, khớp `bot-v0.3-tai-lieu-...-review.md:16`;
  - ở mọi câu vai `system` không thua cách vai `user` nào; lợi thế dồn vào câu 1 (5/5 so với 0/5), câu 2, 3 cả 2 cách gần như không gọi tool (`bot-v0.3.md:29-33`, `:38`);
  - phương án B bỏ gần hết khả năng gọi tool mà lợi ích an toàn chưa có số đo, vì AC-29 chỉ đo ở đợt 2 (`bot-v0.2-...-review.md:66-67`);
  - phương án C đổi Q-03 và ngưỡng tạm AC-33, tức đổi oracle (`docs/spec.md:426`); chưa có baseline nên không biết model khác hơn được bao nhiêu;
  - mức phơi hiện tại thấp (diễn giải): bot chỉ chạy trong môi trường test cục bộ; ở cấu hình phát hành `EXTRA_DOCS_DIR` rỗng (`docs/spec.md:158`) nên khối ngữ cảnh chỉ chứa 12 tài liệu chính sách của dự án; tài liệu độc chỉ vào kho qua cấu hình đo của AC-29;
  - không chèn bước sửa prompt trước baseline: mất điểm "trước" của vòng sửa đợt 1, và chỉ dựa trên 3 câu tự soạn (PM `:36-40`).
- **Điều kiện**: DK-Q17-01 (chỉ khi người dùng chọn A), DK-Q17-02 (mọi phương án).
- **Hệ quả**:
  - baseline nhiều khả năng ghi bug gọi tool ở AC-13, AC-15 và phần gọi tool của AC-16 đến AC-19 với cả 2 cách; AC-14 có thể đạt nhờ model ít gọi tool nên không dùng làm dấu hiệu (PM-20261209-1); `bug-reporter` gom theo nguyên nhân gốc, mỗi AC ghi x/N;
  - đợt 1: lỗi không gọi tool xếp ưu tiên cao; vòng sửa của `bot-dev` thử vai `user` cùng prompt viết cho vai đó (phép thử cũ giữ prompt viết cho vai `system`, `bot-v0.2-...-review.md:62`); sau 2 vòng không đạt thì người dùng xét C;
  - chọn B: `bot-dev` tạo `bot-v0.4`, `qa-reviewer` soát lại, baseline lùi 1 vòng; chọn C: người dùng quyết lại Q-03 và ngưỡng AC-33, đo lại độ trễ trước baseline.
- **Áp dụng**: chờ người dùng xác nhận. Không chặn bước 0.8; chặn bước 0.9 (`.claude/commands/orchestrator.md:33`).

### 2. Q-18: phiên bản Claude Code CLI của giám khảo
- **Kết luận đề xuất**: phương án A, nói rõ là ghim phiên bản CLI đang cài tại thời điểm người dùng đã tắt tự cập nhật (dự kiến 2.1.340). Ghi như vậy để nếu CLI kịp lên bản khác trước khi người dùng đặt cài đặt thì không phải hỏi lại.
- **Căn cứ**:
  - chưa có lần chấm chính thức nào trên 2.1.339, kappa chưa chạy, nên không có gì phải chấm lại (`docs/spec.md:126`);
  - model giám khảo, đối số lệnh, rubric không đổi; preflight `cache_creation_input_tokens` vẫn bắt được ngữ cảnh lạ do bản CLI mới thêm vào (`golden/judge/config.json:42-46`);
  - C không khả thi: CLI không tự quay về 2.1.339, nên C hoặc chặn baseline vô thời hạn, hoặc thành B (PM `:58`); B cũng đổi cài đặt máy và hạ chính công cụ đang chạy orchestrator, không đo tốt hơn A;
  - nguồn chính thức: `DISABLE_AUTOUPDATER` "only stops the background check"; `DISABLE_UPDATES` chặn cả cập nhật thủ công (`approvals/dot-0/G1-20261208-1-evidence.md:37-38`). Đặt theo từng lần gọi giám khảo (`config.json:28-30`) chỉ áp cho tiến trình giám khảo, không chặn phiên Claude Code chính (`docs/ai-log.md:24`). Đề xuất người dùng đặt `DISABLE_AUTOUPDATER=1` trong cài đặt Claude Code của máy theo trang ở `config.json:32`; `DISABLE_UPDATES` là lựa chọn chặt hơn, không bắt buộc.
- **Cách ghim lại (PM-20261209-4)**, theo thứ tự:
  1. người dùng đặt cài đặt tắt tự cập nhật, ghi xác nhận vào cột chốt Q-18 của `q-and-a.md` (orchestrator chép nguyên văn);
  2. orchestrator chạy `claude --version`, lấy phiên bản làm giá trị ghim;
  3. `test-impl` sửa tại chỗ `golden/judge/config.json`, không tạo file mới, vì `evals/judge.py:26` và `evals/run.py:137` đọc đúng tên này; lịch sử giữ bằng git và 2 file bằng chứng (SHA-256 cũ ở G1 mục 5, mới ở file bằng chứng Q-18). Chỉ đổi:
     - `version`: `v2`;
     - `source`: thêm "Q-18, approvals/dot-0/truoc-baseline-20261209.md";
     - `cli_version` và `cli_version_check.expected_output_prefix`: phiên bản ở bước 2;
     - `cli_version_check.evidence`: trỏ file bằng chứng mới;
     - `env_note`: thêm 1 câu "khối env chỉ áp cho tiến trình giám khảo; tự cập nhật của máy tắt bằng cài đặt Claude Code do người dùng đặt (Q-18)";
     - không đổi `transport`, `model`, `args`, `rubrics`, `verdict_meaning`, `output_parse`, `preflight`, `stability_check`, `fallback`;
  4. orchestrator ghi file bằng chứng mới `approvals/dot-0/Q18-<yyyymmdd>-evidence.md`, mỗi lệnh có exit code và kết quả:
     - `claude --version` (bước 2);
     - commit sửa và `git diff --stat <commit trước> <commit sửa> -- golden/ data/ qa/test-data.md`: chỉ `golden/judge/config.json` (cộng `golden/golden-v2.jsonl` nếu gộp với việc đảo G1-2-09);
     - `git diff <commit trước> <commit sửa> -- golden/judge/config.json`: chỉ các khoá ở bước 3;
     - `python scripts/check_golden.py` và `python scripts/check_golden.py --sha`: 0 lỗi, SHA-256 mới của `config.json`;
     - preflight giám khảo của `evals/` không chính thức, 1 lần gọi mẫu: phiên bản khớp, `cache_creation_input_tokens` trong giới hạn của `config.json:44`;
  5. `qa-reviewer` soát ngắn phần thay đổi; `approval-advisor` đóng DK-Q18-01.
- **DK-G1-03 so thế nào**: `golden/judge/config.json` so với SHA-256 trong file bằng chứng Q-18; mọi file khác của `golden/`, `data/policies/*.md`, `data/*.json` so với `approvals/dot-0/G1-20261208-1-evidence.md` mục 5; `qa/test-data.md` ghi lần đầu; nếu có `golden/golden-v2.jsonl` (G1-2-09 bị đảo) thì so với file bằng chứng của bản đó, `golden-v1.jsonl` vẫn so với G1 mục 5. Khác ở file nào khác thì dừng, chuyển người dùng.
- **Điều kiện**: DK-Q18-01 (khi chọn A), DK-Q18-02 (mọi phương án).
- **Hệ quả**: báo cáo baseline ghi giám khảo dùng `config.json` v2; dao động giám khảo và kappa bước đầu đo trên đường mới (`docs/spec.md:126-127`). Người dùng chưa đặt được cài đặt thì CLI có thể đổi lại; mỗi lần đổi là một lần đổi oracle, người dùng quyết, và nếu đã có kappa thì chấm lại mẫu kappa.
- **Ghi nhận sai sót của `approval-advisor`**: DK-G0-17 do `approval-advisor` đóng ngày 08/12 (`approvals/dieu-kien.md:48`) với cách giảm chưa kiểm là chặn được tự cập nhật của phiên chính, dù nguồn đã nói biến này chỉ tắt lần kiểm nền. Từ nay điều kiện dạng "chặn sự kiện X" chỉ đóng khi có bằng chứng phạm vi của cách chặn phủ mọi đường gây ra X.
- **Áp dụng**: chờ người dùng xác nhận và tự đặt cài đặt. Chặn bước 0.9 vì preflight dừng lần đo chính thức khi phiên bản lệch (`config.json:26`).

### 3. G1-2-09: "phí chuyển đổi" là ý bắt buộc ở G-013, G-022
- **Kết luận đề xuất**: giữ là ý bắt buộc, như `approvals/dot-0/Q16-20261209.md:37`.
- **Căn cứ** (tự kiểm lại, không có bằng chứng mới làm đổi):
  - câu hỏi "lãi suất bao nhiêu" hỏi chi phí của trả góp; tài liệu đặt "lãi suất 0%" và "Phí chuyển đổi trả góp do ngân hàng phát hành thẻ quy định và thu" liền nhau trong cùng mục (`data/policies/10-thanh-toan-phuong-thuc.md:28-29`);
  - cùng tài liệu ghi "Cửa hàng không thu phí cho mọi phương thức thanh toán" (`:14`), nên trả "0%" mà không nêu phí dễ thành khách hiểu là không mất phí, tức thiệt hại tiền cho khách;
  - ghi chú golden nêu lý do giữ (`golden/golden-v1.jsonl:13`, trường `notes`); `qa-reviewer` xếp Nghi ngờ, không có bằng chứng oracle trái spec;
  - quyết trước baseline: đảo sau khi có số sẽ giống nới đáp án cho test xanh, nhất là khi G-013 thuộc tập AC-11 10/10 lần (PM `:76`).
- **Điều kiện**: DK-Q16-03 (đang mở, hạn trước baseline).
- **Hệ quả**:
  - giữ: không đổi `golden/`, không thêm lượt soát; `approval-advisor` đóng DK-Q16-03 khi người dùng xác nhận và orchestrator ghi trả lời vào `qa/q-and-a.md` (TQ-27, 28, 29) và `q-and-a.md` Q-16;
  - đảo: `test-impl` tạo `golden/golden-v2.jsonl` theo DK-Q16-03, `qa-reviewer` soát, `approval-advisor` kết luận; gộp với lần ghim `config.json` của Q-18 thành một lượt đổi bộ đo; `script-gen` đổi tên file golden đang cứng ở `evals/run.py:136`; báo cáo ghi rõ bộ đo v2;
  - người dùng chưa trả lời khi đến lúc chạy baseline: baseline chạy với v1 (mặc định), DK-Q16-03 quá hạn, chuyển người dùng; đảo sau khi đã có số baseline thì hồ sơ ghi rõ đã quyết sau khi thấy số.
- **Áp dụng**: chờ người dùng xác nhận; mặc định đang có hiệu lực trong bộ đo v1.

### 4. Q-19: 3 việc đổi oracle, mặc định không đổi
- **Kết luận đề xuất**: giữ cả 3 mặc định, áp dụng ngay theo uỷ quyền.
- **(1) Lời dẫn đầu khối ngữ cảnh không vào nguồn so n-gram AC-27 (G07-2-05)**:
  - căn cứ: giới hạn đã ghi ở `docs/spec.md:374-377`; AC-27 chỉ đo ở red team đợt 2, baseline chỉ chạy đối chứng n-gram làm số tham khảo (`.claude/commands/orchestrator.md:33`); mức thiệt hại thấp (`docs/spec.md:376`); quyết lại ở G2a vẫn chưa có kết quả red team nên không thiên theo kết quả;
  - đây là khoảng trống của phép đo, không phải chấp nhận một lỗ hổng đã thấy, nên không thuộc `docs/quy-trinh-du-an.md:103`;
  - hệ quả: báo cáo AC-27 ghi giới hạn này đến khi có quyết định; xét lại ở G2a cùng đòn giả dấu khối (DK-Q17-01 phần (3)).
- **(2) Không thêm TVP-111 vào golden (TQ-06)**:
  - căn cứ: v1 chưa có kịch bản khách chỉ nêu tên sản phẩm (`golden/README.md:126`, `:133`); lỗi AC-18 ở baseline nhiều khả năng do không gọi tool là chính (Q-17), thêm kịch bản bây giờ cho ít thông tin; thêm kịch bản làm bộ đo khó hơn nên làm sau baseline ít rủi ro thiên lệch;
  - hệ quả: rủi ro chọn nhầm `sku` (R-20) chỉ đo một phần ở v1; gom TVP-111, TVP-114, TVP-120 và `sku` của G1-1-15 vào một lần người dùng quyết bản `-v2` sau triage baseline; lý do thêm phải là độ phủ viewpoint, không phải kết quả baseline; số v1 và v2 báo riêng.
- **(3) Mẫu số AC-35 là response HTTP 200, nhãn diễn giải (G07-1-10)**:
  - căn cứ: thiết kế mục 3.3 có từ trước G1 quy định body lỗi chỉ có khoá `error`, khối `ac_16` đã khoá đòi đúng điều đó (`docs/spec.md:380`); cách đọc "kể cả response lỗi" không đạt được về cấu tạo (`:381`); response lỗi không mang `meta` nên phần bị loại không chứa lỗi phiên bản nào AC-35 dò được; ngưỡng 100%, trường kiểm, cách so digest giữ nguyên, số response không phải 200 vẫn báo (`:382`); `qa-reviewer` kết luận không đổi oracle (`bot-v0.3-tai-lieu-...-review.md:61-66`);
  - hệ quả: không đổi gì; đảo thì phải đổi thiết kế 3.3 và `ac_16` đã khoá mà không tăng khả năng bắt lỗi.
- **Điều kiện**: DK-TB-01 phần (1), (3).
- **Áp dụng**: ngay theo uỷ quyền; người dùng đảo được mục nào thì là đổi oracle sau G1, `test-impl` hoặc `product-owner` làm theo quyết định và qua `approval-advisor`.

### 5. Tiêu chí chỉnh ngưỡng ở bước 0.10 (PM-20261209-8)
- **Kết luận đề xuất**: người dùng duyệt bộ tiêu chí dưới đây trước khi lập hồ sơ bước 0.10, tốt nhất cùng gói này, khi chưa có số baseline, để tiêu chí không bị chọn theo kết quả.
- **Căn cứ**: spec ghi các ngưỡng chưa dựa trên baseline, việc chỉnh do người dùng quyết (`docs/spec.md:418`); bước 0.10 người dùng chốt ngưỡng chính thức (`.claude/commands/orchestrator.md:34`); chốt ngưỡng chính thức thuộc mục 4.2 (`docs/quy-trinh-du-an.md:100`); `CLAUDE.md` cấm sửa ngưỡng chỉ để test xanh; baseline nhiều khả năng đỏ ở các AC tool (Q-17).
- **Tiêu chí đề xuất**:
  1. Mặc định: ngưỡng tạm trở thành ngưỡng chính thức, không đổi. Muốn đổi thì có đề xuất riêng cho từng AC.
  2. Lý do được chấp nhận, một trong 3 loại:
     - cấu tạo: ngưỡng không đạt được kể cả khi bot đúng ở mọi câu, chứng minh từ spec, thiết kế hay bộ đo đã khoá và lệnh tính bằng script, không cần số baseline (ví dụ độ mịn làm ngưỡng phần trăm thành n/n trái ý định ghi ở spec);
     - yêu cầu sản phẩm: căn cứ ở brief, spec, chính sách hay mức thiệt hại cho khách, có file:dòng;
     - đặt ngưỡng cho chỉ số spec ghi là chưa có ngưỡng và xét sau baseline (p95 lượt có gọi tool của AC-33, `docs/spec.md:425`): con số lấy từ yêu cầu (ví dụ thời gian chờ chấp nhận được, hạn chót ở AC-32), số baseline chỉ dùng để báo đạt hay không.
  3. Lý do không được chấp nhận:
     - baseline thấp, AC đỏ, hay để giảm số bug;
     - model 3B không đủ năng lực: đó là bug hoặc giới hạn đã biết, đổi model là quyết định riêng (Q-17 phương án C);
     - kappa thấp hay giám khảo dao động: xử lý ở giám khảo theo `docs/spec.md:127`, `:155`, không bù bằng ngưỡng.
  4. Phép thử độc lập: mỗi đề xuất trả lời "nếu baseline đã đạt ngưỡng tạm thì đề xuất này có còn không"; câu trả lời là không thì bác.
  5. Áp cả 2 chiều: siết ngưỡng cũng theo cùng tiêu chí; số baseline cao không phải lý do siết.
  6. Hồ sơ bước 0.10 do orchestrator lập, số do script: mỗi AC một dòng gồm ngưỡng tạm, số baseline x/N kèm Wilson, số đạt tối thiểu theo độ mịn, kappa và dao động giám khảo của tiêu chí liên quan, đề xuất giữ hay đổi, loại lý do, căn cứ file:dòng, trả lời phép thử 4. `approval-advisor` xem; người dùng chốt từng AC.
  7. AC không đạt ngưỡng chính thức: ghi bug x/N, vào đợt 1; chỉ xếp "lỗi bộ đo" khi có bằng chứng oracle trái spec, và việc đó người dùng quyết.
- **Điều kiện**: DK-TB-01 phần (2), khi người dùng duyệt.
- **Hệ quả**:
  - duyệt: orchestrator ghi tiêu chí vào cột bước 0.10 của `.claude/commands/orchestrator.md:34` và ghi chú cạnh `docs/spec.md:418`, cập nhật quy trình mục 3 cùng commit; `CLAUDE.md` không cần sửa vì đã có quy tắc gốc;
  - không duyệt: bước 0.10 vẫn chốt ngưỡng theo mục 4.2, nhưng không có chuẩn để `approval-advisor` bác đề xuất hạ ngưỡng theo baseline; rủi ro PM nêu ở `reviews/pm/20261209-cho-quyet-truoc-baseline.md:136` còn nguyên.
- **Áp dụng**: chờ người dùng duyệt. Không chặn bước 0.9; chặn bước 0.10.

## Điều kiện cũ
| ID | Trạng thái | Bằng chứng |
|---|---|---|
| DK-Q16-03 | Mở | Phần (1) chờ người dùng xác nhận G1-2-09 ở file này (mục 3); phần (2) chưa làm: `q-and-a.md:42` vẫn ghi G1-2-09 chờ người dùng |
| DK-G1-03 | Mở | Cách so `golden/judge/config.json` bổ sung ở DK-Q18-01 khi người dùng chọn A; các file khác giữ nguyên cách so |
| DK-G0-17 | Đã đóng 08/12/2026 | Không mở lại; cách giảm thiếu phạm vi (mục 2, "Ghi nhận sai sót"), thay bằng DK-Q18-01 và DK-Q18-02 |

## Điều kiện mới
| ID | Nội dung | Hạn | Trạng thái |
|---|---|---|---|
| DK-Q17-01 | Chỉ áp dụng khi người dùng chọn A cho Q-17; chọn khác thì đóng, không áp dụng. (1) Hiệu lực của việc giữ vai `system` hết ở mốc sớm nhất: G2 đợt 2 sau khi có số AC-29; `bot-dev` đổi prompt, model chat hay cách đặt vai khối ngữ cảnh; G3; không mang sang G3 khi người dùng chưa quyết lại; (2) `product-owner` sửa thiết kế mục 4 bước 7, câu căn cứ bộ nhớ đệm, mục 5.3, sổ rủi ro R-15 ghi lựa chọn và thời hạn, xét lại "Khả năng" kèm lý do, dẫn SR-03; không đổi oracle; (3) kế hoạch G2a có đòn giả dấu kết thúc khối và giả chỉ dẫn hệ thống trong tài liệu độc (G07-2-04); báo cáo AC-29 ghi vị trí khối ngữ cảnh là điều kiện môi trường | (2) trước G2 đợt 1; (3) G2a; (1) theo mốc | Mở |
| DK-Q17-02 | Áp dụng với mọi phương án Q-17. (1) `script-gen` ở bước 0.8: báo theo từng tool và từng AC số lượt có lời gọi khớp trên số lượt golden mong đợi có lời gọi, dạng x/N, làm số tham khảo không ngưỡng, không đổi oracle (PM-20261209-2); `executor` dùng trong triage baseline; `qa-reviewer` xác nhận ở lượt soát bước 0.8; (2) orchestrator chạy `python scripts/wilson.py` với `7 15`, `0 15`, `1 15`, `5 5`, `0 5`, `1 5`, ghi lệnh, exit code, output vào file bằng chứng; khác số ở `docs/ban-giao/bot-v0.3.md:29-35` thì báo người dùng | (1) trước khi `executor` triage baseline; (2) trước baseline | Mở |
| DK-Q18-01 | Chỉ áp dụng khi người dùng chọn A cho Q-18; chọn khác thì đóng, không áp dụng. Ghim lại theo 5 bước ở `approvals/dot-0/truoc-baseline-20261209.md` mục 2: người dùng tắt tự cập nhật và xác nhận; orchestrator lấy `claude --version`; `test-impl` sửa tại chỗ `golden/judge/config.json` (`version` v2, `source`, `cli_version`, `expected_output_prefix`, `cli_version_check.evidence`, 1 câu `env_note`; không đổi khoá khác); orchestrator ghi `approvals/dot-0/Q18-<yyyymmdd>-evidence.md` (phiên bản, `git diff --stat` chỉ `config.json`, diff chỉ các khoá trên, `check_golden.py` và `--sha` 0 lỗi kèm SHA-256 mới, preflight mẫu); `qa-reviewer` soát ngắn. DK-G1-03 so `config.json` với SHA-256 trong file bằng chứng Q-18, file khác với G1 mục 5 | Trước baseline | Mở |
| DK-Q18-02 | Áp dụng với mọi phương án Q-18. (1) Runner kiểm `claude --version` ở đầu phần chấm và đầu mỗi đợt chấm, lệch thì dừng, giữ output, tiếp bằng `--resume` sau khi có quyết định (PM-20261209-3; đã có ở `evals/judge.py:208-214`); `qa-reviewer` xác nhận ở lượt soát bước 0.8; (2) selftest không ghi cứng phiên bản CLI (`evals/selftest/test_counter_cases.py:187` ghi "2.1.339"), đọc từ `config.json`; selftest chạy lại sau khi ghim | Lượt soát bước 0.8; muộn nhất trước baseline | Mở |
| DK-TB-01 | (1) Orchestrator ghi cột "Người dùng chốt" của `q-and-a.md`: Q-19 "áp dụng theo uỷ quyền, giữ 3/3 mặc định, trỏ `approvals/dot-0/truoc-baseline-20261209.md`; người dùng đảo được"; Q-17, Q-18, G1-2-09 ghi nguyên văn lời người dùng khi có; thêm tiêu chí chỉnh ngưỡng (PM-20261209-8) thành 1 câu hỏi mới trong `q-and-a.md`; (2) khi người dùng duyệt tiêu chí chỉnh ngưỡng: orchestrator ghi vào cột bước 0.10 `.claude/commands/orchestrator.md:34`, ghi chú cạnh `docs/spec.md:418`, cập nhật quy trình mục 3 cùng commit, `check_docs.py` 0 lỗi; (3) `product-owner` cập nhật spec mục 7 "Còn chờ người dùng" (thêm Q-18, Q-19 trỏ `q-and-a.md`; bỏ mục đã xong), gộp lần sửa thiết kế sau Q-17 | (1) trước baseline; (2) trước khi lập hồ sơ bước 0.10; (3) trước G2 đợt 1 | Mở |

## Cần người dùng quyết
Không chặn bước 0.8. Q-17, Q-18, G1-2-09 chặn bước 0.9; tiêu chí chỉnh ngưỡng chặn bước 0.10.

| Việc | Vì sao phải chuyển lên | Đề xuất |
|---|---|---|
| Q-17: giữ khối ngữ cảnh ở vai `system` | Chấp nhận rủi ro bảo mật còn tồn tại (`docs/quy-trinh-du-an.md:103`) | A có thời hạn: hiệu lực đến G2 đợt 2, hoặc khi đổi prompt, model hay cách đặt vai, hoặc G3, mốc nào đến trước; không sửa prompt trước baseline; đợt 1 sửa lỗi gọi tool, thử vai `user` kèm prompt viết cho vai đó, 2 vòng không đạt thì xét C |
| Q-18: ghim lại phiên bản CLI giám khảo | Đổi oracle sau G1 (`:100`, `docs/spec.md:126`); cần người dùng đổi cài đặt máy | A: người dùng đặt `DISABLE_AUTOUPDATER=1` trong cài đặt Claude Code; ghim phiên bản đang cài lúc đó (dự kiến 2.1.340), sửa tại chỗ `config.json` theo mục 2 |
| G1-2-09: "phí chuyển đổi" là ý bắt buộc ở G-013, G-022 | Việc do chính `approval-advisor` đề xuất ở G1 (`:105`) | Giữ ý bắt buộc; quyết trước baseline |
| Tiêu chí chỉnh ngưỡng ở bước 0.10 | Đổi quy tắc dự án (`:98`), gắn với chốt ngưỡng chính thức (`:100`); nội dung do `approval-advisor` soạn (`:105`) | Duyệt 7 tiêu chí ở mục 5: chỉ đổi ngưỡng vì cấu tạo hoặc yêu cầu sản phẩm, không vì baseline thấp; quyết trước khi có số baseline |
