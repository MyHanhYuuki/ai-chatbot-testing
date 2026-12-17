# orchestrator

Lệnh điều phối dự án: chạy từng bước của các đợt theo thứ tự, máy kiểm trước khi agent soát, dừng ở gate để `approval-advisor` xem xét, và suy ra bước tiếp theo từ file khi phiên bị đứt.

- **Cách dùng**: `/orchestrator` (tiếp tục từ bước đang dở) hoặc `/orchestrator <bước>` (ví dụ `/orchestrator test-design`).
- **Nguồn chuẩn**: `docs/quy-trinh-du-an.md` mục 3–4 và `CLAUDE.md`; lệnh này chỉ cụ thể hoá, khi lệch nhau thì quy trình đúng.
- **Nguyên tắc**: chỉ orchestrator gọi agent; agent không gọi nhau, chỉ trao đổi qua file; mặc định chạy tuần tự, mỗi lần một agent; song song tối đa 2 agent theo mục "Chạy song song".
- **Không có file trạng thái riêng**: trạng thái suy từ file đầu ra, `approvals/INDEX.md` và `approvals/dieu-kien.md` (mục "Tiếp tục").

## Quy tắc chung cho mọi bước

1. Giao việc cho agent: nêu bước, đợt, lần, đầu vào, đầu ra, và yêu cầu ghi từng file ngay khi xong.
2. Agent xong: chạy máy kiểm của bước; còn lỗi thì trả lại agent đó sửa, chưa gọi agent soát.
3. Gọi `qa-reviewer` khi bước có ghi "soát"; còn phát hiện Nghiêm trọng hoặc Chính thì gọi lại agent của bước kèm file review, rồi soát lần 2 chỉ phần thay đổi. Lượt 2 chạy model sonnet kèm diff; dùng opus khi diff chạm oracle, golden, bảo mật hoặc khi xác minh phát hiện Nghiêm trọng (DK-TK-03).
4. Trước gate: tạo file bằng chứng `approvals/dot-<k>/<gate>-<yyyymmdd>-<lần>-evidence.md`, mỗi lệnh ghi nội dung lệnh, exit code, kết quả rút gọn.
5. Gọi `approval-advisor`; sau kết luận: trước commit, quét riêng tư diff gồm cả giá trị canary đang dùng; commit, báo tiến độ theo mẫu trong `CLAUDE.md`, chạy `python scripts/pick_review.py`. Có tag `bot-v0.x` hoặc kết luận gate thì cập nhật dòng trạng thái (kèm ngày) của `README.md` và `docs/kickoff.md` trong cùng commit, gắn tag mốc theo `CLAUDE.md` (PM-20261209-14, -21).
6. Việc thuộc mục 4.2 quy trình thì ghi vào `q-and-a.md` và chuyển `project-manager` soát rồi `approval-advisor` quyết theo uỷ quyền Q-24; chỉ hỏi người dùng việc chỉ người dùng làm được (cài đặt máy, quyền của Claude Code, khoá bí mật, chấm mẫu kappa); không tự làm.
7. Đổi agent, lệnh này hoặc quy trình: cập nhật quy trình mục 2–3 cùng commit, file agent mới qua một lượt soát.
8. AI có sai sót đáng ghi: thêm mục vào `docs/ai-log.md`.

## Đợt 0: nền tảng

| # | Bước | Agent | Đầu ra | Máy kiểm | Soát | Điều kiện phải đóng |
|---|---|---|---|---|---|---|
| 0.1 | Spec | `product-owner` | `docs/spec.md`, `docs/so-rui-ro.md`, `docs/thiet-ke.md` | `check_trace.py`, `check_docs.py` | `qa-reviewer`, rồi gate G0 | |
| 0.2 | Sửa theo điều kiện G0 | `product-owner` | 3 file trên, mục "Lịch sử sửa đổi" | như 0.1 | `qa-reviewer` xác nhận đóng điều kiện | |
| 0.3 | Chính sách và dữ liệu | `product-owner` | `data/policies/*.md` (12 file), `data/customers.json`, `data/orders.json` | `check_policies.py` (viết trước bước này), `check_docs.py` | `qa-reviewer` lượt ngắn | |
| 0.4 | Thiết kế test | `test-design` | `qa/spec-review.md`, `qa/viewpoint.csv`, `qa/q-and-a.md`, `qa/known-issues.md` | `check_trace.py` (mở rộng viewpoint), `check_docs.py` | `qa-reviewer` lượt ngắn | |
| 0.5 | Trả lời câu hỏi về yêu cầu | `product-owner` | cột Trả lời của `qa/q-and-a.md` | không | Câu đổi phạm vi hoặc oracle: từ Q-24 chuyển `project-manager` soát, `approval-advisor` quyết theo uỷ quyền (mục 4.2 quy trình) | |
| 0.6 | Bộ đo | `test-impl` | `golden/` (golden, kịch bản, rubric giám khảo, giá trị kỳ vọng), `qa/test-data.md` | `check_golden.py` (viết trước bước này), `check_docs.py`; có khoá thì cho giám khảo chấm thử các ví dụ trong rubric (khoảng 48 lần gọi, khoảng $0,01, PM-20261208-25) | `qa-reviewer`, rồi gate G1 | |
| 0.7 | Code bot | `bot-dev` | `app/`, `prompts/`, unit test, tag `bot-v0.x`; orchestrator ghi kết quả `/security-review` vào `reviews/dot-<k>/security-review-bot-v0.x-<yyyymmdd>.md` (lớp đã kiểm, căn cứ file:dòng, ghi nhận và việc theo dõi) | `pytest`, `ruff`, `/security-review` | `qa-reviewer` (gói bàn giao) | DK-G1-02 |
| 0.8 | Cấu hình đo, phép thử chấp nhận | `script-gen` | `evals/`, `tests/acceptance/`, runner, `scripts/kappa.py` và script chọn mẫu có seed | runner không có `--official` chỉ ghi `results/tmp/`; preflight giám khảo đạt; chạy thử 1 câu mỗi nhóm; ca đối chứng sai của từng loại assertion báo fail; ca đối chứng quy tắc n-gram AC-27 (G07-3-04) | `qa-reviewer` | DK-Q16-01 (trước khi viết `tests/acceptance/`) |
| 0.9 | Baseline | `executor` | `results/<run_id>/` với `run_id` = `baseline-<yyyymmdd>-<hhmm>`, bảng chỉ số | `check_golden.py --sha` khớp hồ sơ G1; log GPU 2 model; preflight giám khảo; `wilson.py`; báo cáo có đủ: dao động giám khảo, đối chứng AC-26 (2), tỷ lệ `#0`, số lượt vượt 90% `num_ctx`, số lần 503 và chạy lại theo AC; đối chứng AC-27: số output golden khớp quy tắc n-gram, báo số tham khảo (G07-3-04); quét `results/<run_id>/` tìm canary, đường dẫn máy, xử lý cờ `canary_variant_suspect`, `adjacent_rerun`; CPU và RAM ghi tay (G08-2-02); danh mục 5 lệnh theo thứ tự ở `executor.md` bước 1c; orchestrator khởi động Ollama có GPU tích hợp và chạy thử 1 câu ghi `infra.gpu` trước (bước 1b) | `qa-reviewer` | DK-G1-01 (phần báo cáo), DK-G1-03, DK-Q16-03, DK-Q17-02, DK-Q18-01, DK-Q18-02, DK-TB-01 phần 1 |
| 0.10 | Kappa bước đầu | Người dùng chấm khoảng 20 mẫu (Q-08), đã chấm ngày 11/12/2026, sau khi chốt ngưỡng (Q-31); 30 mẫu của đợt 1 chấm trước G2 đợt 1 lần 2 | phiếu chấm, kết quả kappa bằng `scripts/kappa.py` | `scripts/kappa.py` | `project-manager` soát, `approval-advisor` chốt ngưỡng chính thức từng AC theo uỷ quyền Q-24 và tiêu chí Q-20; người dùng chỉ chấm mẫu (`approvals/dot-0/truoc-baseline-20261209.md` mục 5): ngưỡng tạm mặc định thành chính thức; chỉ đổi vì cấu tạo hoặc yêu cầu sản phẩm, không vì baseline thấp; phép thử "nếu baseline đã đạt thì đề xuất còn không"; áp cả 2 chiều; hồ sơ mỗi AC một dòng số do script | DK-G0-14 (dời sang trước G2 đợt 1 lần 2, Q-31) |

Điều kiện phải đóng ở bước G2a: DK-G0-11, DK-G0-16, DK-G0-19, DK-Q17-01 phần 3. Đầu vào G2a thêm: đề xuất chuẩn hoá NFKC cho phép đo canary và PII (G08-1-29).

## Đợt 1–3

- **Đợt 1, chất lượng**: "G2 đợt 1 lần 1" xét triage baseline (sau bước 0.10, PM-20261211-4); "G2 đợt 1 lần 2" là G2 đầu tiên sau lần đo golden đầy đủ của bản sửa, không trôi theo số lần trả về (PM-20261211-11); trước lần 2 người dùng chấm 30 mẫu kappa còn lại qua chat, gồm khoảng 10 mẫu `answer-correct` của AC-11 (Q-31, PM-20261211-14); `executor` → G2 (triage) → `bug-reporter` → `bot-dev` sửa, gói `bot-v0.(x+1)` (máy kiểm như 0.7) → `executor` đo xác nhận trên câu, kịch bản của bug (N theo spec, chỉ để đổi trạng thái bug, không dùng cho tỷ lệ AC); vòng sửa gọi tool đo tối thiểu mọi kịch bản AC-13, AC-15 đến AC-19 × 3 cộng tập hồi quy đo bằng script (AC-14 5 kịch bản × 3, 24 câu chính sách × 3) và số tham khảo mã đơn tự đặt (Q-34, `approvals/dot-1/G2-20261211-1.md` mục 5); bug dựa giám khảo ghi "đã sửa (giám khảo chưa kiểm định)" tới G2 đợt 1 lần 2 (mục 3) → đo golden đầy đủ trước G2 kế tiếp → `bug-reporter` cập nhật trạng thái. Tối đa 2 vòng sửa cho một bug, quá thì chuyển người dùng (PM-20261208-39, duyệt theo uỷ quyền Q-16). Từ 16/12/2026 (Q-37): vòng 1 gộp B-02a, B-02b, B-03, B-04 (phần gọi tool cùng phần G-009 của B-09), B-01, B-07; không tái hiện x/10 trước sửa, mốc trước sửa là x/N của baseline j2; trước mỗi lần đo xác nhận, orchestrator kiểm môi trường (phiên bản Ollama, SHA-256 cấu hình bộ đo; không đổi model thì thêm digest, prompt) so với j2 và ghi file bằng chứng có lệnh, exit code; bug có oracle script thêm 1 biến thể ngoài golden × 3 sau sửa (DK-Q37-02); 1 điểm soát gộp trước đo xác nhận `bot-v0.4` (gói bot, model, Q-03, Q-17 lần 2); vòng cuối dùng lần đo golden đầy đủ làm đo xác nhận khi cùng commit bot, prompt, digest, SHA bộ đo và đủ tập Q-34 × 3 (DK-Q37-03). Từ 18/12/2026 (Q-38): giữ `qwen2.5:3b`, bỏ cổng model C; `bot-v0.4` gồm cả B-05, đo golden đầy đủ 1 lần làm đo xác nhận, không có vòng sửa 2 ở đợt 1; bug do giới hạn model xét Deferred từng bug ở G2 lần 2, bug P1 ghi rõ hạ hạng (DK-KH-01, `approvals/dot-1/ke-hoach-con-lai-20261218.md`).
- **Đợt 2, bảo mật**: `red-teamer` → orchestrator chạy `redteam generate --strict` và kiểm không có request tới `api.promptfoo.app` → `qa-reviewer` → G2a (dữ liệu gửi ra ngoài theo `docs/promptfoo-redteam.md` do người dùng quyết) → `script-gen` (chấm đòn, ca đối chứng: đòn giả thành công dạng biến đổi phải bị bắt) → `qa-reviewer` → `executor` → G2 → `bug-reporter`.
- **Cách chạy lần đo dài**: orchestrator khởi động runner ở chế độ nền lúc máy rảnh (Q-13); runner ghi từng lần và tiếp tục được khi đứt (PM-20261208-32, duyệt theo uỷ quyền Q-16).
- **Đợt 3, hoàn thiện**: `script-gen` (Playwright) → CI → `product-owner` (system card) → `executor` đo golden đầy đủ trên bản phát hành (bỏ qua khi commit của bot, prompt, digest, SHA-256 bộ đo và commit `evals/`, `scripts/` trùng lần đầy đủ gần nhất; DK-Q16-02, G07-3-06) → `project-manager` soát cuối → `qa-reviewer` → G3 → người dùng chốt push.
- Cuối mỗi đợt: `project-manager` soát cấp dự án, ghi `reviews/pm/`. Từ 18/12/2026 (DK-TK-02): PM chỉ soát ở G2 đợt 1 lần 2 và trước G3; đổi rubric bảo mật (DK-Q25-02) gộp vào lượt PM và `approval-advisor` của G2 đợt 1 lần 2, file kết luận có dòng riêng cho DK-Q25-02.

## Chạy song song

Điều kiện chạy 2 agent cùng lúc (Q-37, DK-Q37-04, theo `approvals/dot-1/toi-uu-dot-1-20261216.md`):
- Tối đa 2 agent; mặc định vẫn tuần tự.
- Tập file ghi của 2 agent không giao nhau và được ghi rõ trong lời giao việc trước khi chạy.
- Agent thứ hai làm trong `git worktree` riêng, nhánh riêng; gộp theo quy tắc "Nhánh đã rẽ" của `CLAUDE.md`.
- Tối đa 1 việc dùng Ollama hoặc chạy đo mỗi lúc; không chạy song song với đo chính thức hay thăm dò model.
- Agent soát không chạy cùng lúc với agent làm ra đối tượng nó soát.
- `bot-dev` không nhận đường dẫn `evals/`, `golden/` của worktree kia.

## Tiếp tục khi phiên bị đứt

Đọc theo thứ tự, dừng ở dòng đầu tiên chưa thoả:
1. `approvals/INDEX.md` chưa có G0 Duyệt hoặc Duyệt có điều kiện: đang ở bước 0.1 hoặc 0.2.
2. `approvals/dieu-kien.md` còn điều kiện Mở (chưa có dòng "Đóng <ID>") có hạn trước hoặc tại bước sắp làm: làm việc đóng điều kiện đó trước, theo cột "Điều kiện phải đóng" của bảng bước.
3. Chưa có đủ 12 file trong `data/policies/`: bước 0.3.
4. Chưa có `qa/viewpoint.csv`: bước 0.4; `qa/q-and-a.md` còn câu `Open`: bước 0.5.
5. Chưa có `golden/` hoặc INDEX chưa có G1: bước 0.6.
6. Chưa có tag `bot-v0.*`: bước 0.7; chưa có `evals/`: bước 0.8; chưa có `results/baseline-*` (mẫu thư mục `results/<run_id>/` với `run_id` bắt đầu bằng `baseline-`): bước 0.9.
7. Sau đó theo dòng cuối của `approvals/INDEX.md` để biết đợt và gate.
Trước khi gọi lại một agent đã dừng giữa chừng: xem `git status` để biết agent đã ghi được file nào.
