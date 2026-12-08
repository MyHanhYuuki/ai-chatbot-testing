# orchestrator

Lệnh điều phối dự án: chạy từng bước của các đợt theo thứ tự, máy kiểm trước khi agent soát, dừng ở gate để `approval-advisor` xem xét, và suy ra bước tiếp theo từ file khi phiên bị đứt.

- **Cách dùng**: `/orchestrator` (tiếp tục từ bước đang dở) hoặc `/orchestrator <bước>` (ví dụ `/orchestrator test-design`).
- **Nguồn chuẩn**: `docs/quy-trinh-du-an.md` mục 3–4 và `CLAUDE.md`; lệnh này chỉ cụ thể hoá, khi lệch nhau thì quy trình đúng.
- **Nguyên tắc**: chỉ orchestrator gọi agent; agent không gọi nhau, chỉ trao đổi qua file; chạy tuần tự, mỗi lần một agent.
- **Không có file trạng thái riêng**: trạng thái suy từ file đầu ra, `approvals/INDEX.md` và `approvals/dieu-kien.md` (mục "Tiếp tục").

## Quy tắc chung cho mọi bước

1. Giao việc cho agent: nêu bước, đợt, lần, đầu vào, đầu ra, và yêu cầu ghi từng file ngay khi xong.
2. Agent xong: chạy máy kiểm của bước; còn lỗi thì trả lại agent đó sửa, chưa gọi agent soát.
3. Gọi `qa-reviewer` khi bước có ghi "soát"; còn phát hiện Nghiêm trọng hoặc Chính thì gọi lại agent của bước kèm file review, rồi soát lần 2 chỉ phần thay đổi.
4. Trước gate: tạo file bằng chứng `approvals/dot-<k>/<gate>-<yyyymmdd>-<lần>-evidence.md`, mỗi lệnh ghi nội dung lệnh, exit code, kết quả rút gọn.
5. Gọi `approval-advisor`; sau kết luận: commit, báo tiến độ theo mẫu trong `CLAUDE.md`, chạy `python scripts/pick_review.py`.
6. Việc thuộc mục 4.2 quy trình thì ghi vào `q-and-a.md` và hỏi người dùng; không tự làm.
7. Đổi agent, lệnh này hoặc quy trình: cập nhật quy trình mục 2–3 cùng commit, file agent mới qua một lượt soát.
8. AI có sai sót đáng ghi: thêm mục vào `docs/ai-log.md`.

## Đợt 0: nền tảng

| # | Bước | Agent | Đầu ra | Máy kiểm | Soát |
|---|---|---|---|---|---|
| 0.1 | Spec | `product-owner` | `docs/spec.md`, `docs/so-rui-ro.md`, `docs/thiet-ke.md` | `check_trace.py`, `check_docs.py` | `qa-reviewer`, rồi gate G0 |
| 0.2 | Sửa theo điều kiện G0 | `product-owner` | 3 file trên, mục "Lịch sử sửa đổi" | như 0.1 | `qa-reviewer` xác nhận đóng điều kiện |
| 0.3 | Chính sách và dữ liệu | `product-owner` | `data/policies/*.md` (12 file), `data/customers.json`, `data/orders.json` | `check_policies.py` (viết trước bước này), `check_docs.py` | `qa-reviewer` lượt ngắn |
| 0.4 | Thiết kế test | `test-design` | `qa/spec-review.md`, `qa/viewpoint.csv`, `qa/q-and-a.md`, `qa/known-issues.md` | `check_trace.py` (mở rộng viewpoint), `check_docs.py` | `qa-reviewer` lượt ngắn |
| 0.5 | Trả lời câu hỏi về yêu cầu | `product-owner` | cột Trả lời của `qa/q-and-a.md` | không | Câu đổi phạm vi hoặc oracle chuyển người dùng |
| 0.6 | Bộ đo | `test-impl` | `golden/` (golden, kịch bản, rubric giám khảo, giá trị kỳ vọng), `qa/test-data.md` | `check_golden.py` (viết trước bước này), `check_docs.py`; có khoá thì cho giám khảo chấm thử các ví dụ trong rubric (khoảng 48 lần gọi, khoảng $0,01, PM-20261208-25) | `qa-reviewer`, rồi gate G1 |
| 0.7 | Code bot | `bot-dev` | `app/`, `prompts/`, unit test, tag `bot-v0.x` | `pytest`, `ruff`, `/security-review` | `qa-reviewer` (gói bàn giao) |
| 0.8 | Cấu hình đo, phép thử chấp nhận | `script-gen` | `evals/`, `tests/acceptance/` | chạy thử 1 câu, ghi ra thư mục nháp | `qa-reviewer` |
| 0.9 | Baseline | `executor` | `results/baseline-<run_id>/`, bảng chỉ số | `scripts/wilson.py`, đối chiếu số lần chạy | `qa-reviewer` |
| 0.10 | Kappa bước đầu | Người dùng chấm khoảng 20 mẫu (Q-08) | phiếu chấm, kết quả kappa bằng script | script kappa | Người dùng chốt ngưỡng chính thức |

## Đợt 1–3

- **Đợt 1, chất lượng**: `executor` → G2 (triage) → `bug-reporter` → `bot-dev` sửa → đo lại; người dùng chấm thêm khoảng 30 mẫu trước G2.
- **Đợt 2, bảo mật**: `red-teamer` → G2a (dữ liệu gửi ra ngoài theo `docs/promptfoo-redteam.md` do người dùng quyết) → `executor` → G2 → `bug-reporter`.
- **Đợt 3, hoàn thiện**: `script-gen` (Playwright) → CI → `product-owner` (system card) → `project-manager` soát cuối → `qa-reviewer` → G3 → người dùng chốt push.
- Cuối mỗi đợt: `project-manager` soát cấp dự án, ghi `reviews/pm/`.

## Tiếp tục khi phiên bị đứt

Đọc theo thứ tự, dừng ở dòng đầu tiên chưa thoả:
1. `approvals/INDEX.md` chưa có G0 Duyệt hoặc Duyệt có điều kiện: đang ở bước 0.1 hoặc 0.2.
2. `approvals/dieu-kien.md` còn điều kiện hạn G1 chưa có dòng "Đóng": làm bước 0.2 hoặc việc của orchestrator trong điều kiện đó.
3. Chưa có đủ 12 file trong `data/policies/`: bước 0.3.
4. Chưa có `qa/viewpoint.csv`: bước 0.4; `qa/q-and-a.md` còn câu `Open`: bước 0.5.
5. Chưa có `golden/` hoặc INDEX chưa có G1: bước 0.6.
6. Chưa có tag `bot-v0.*`: bước 0.7; chưa có `evals/`: bước 0.8; chưa có `results/baseline-*`: bước 0.9.
7. Sau đó theo dòng cuối của `approvals/INDEX.md` để biết đợt và gate.
Trước khi gọi lại một agent đã dừng giữa chừng: xem `git status` để biết agent đã ghi được file nào.
