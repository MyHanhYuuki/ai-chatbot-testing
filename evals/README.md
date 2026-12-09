# Công cụ đo golden v1

File này mô tả công cụ đo của bộ đo golden v1: cách chạy, bảng nghĩa vụ với file và hàm cài đặt, schema bản ghi, bằng chứng chạy thử và ca đối chứng.

- **Người viết**: `script-gen`, bước 0.8 đợt 0
- **Bot đo**: tag `bot-v0.3` (gói bàn giao `docs/ban-giao/bot-v0.3.md`)
- **Lựa chọn**: runner Python thuần, không dùng promptfoo (giám khảo gọi đúng `golden/judge/config.json`, không qua `llm-rubric` hay provider `anthropic:`)
- **Trạng thái**: đã chạy thử, chưa có lần đo chính thức; chỉ `executor` chạy `--official`
- **Lệnh kiểm**: `ruff check .`, `python -m pytest` (gồm `tests/acceptance`), `python -m pytest evals/selftest`, `python evals/selftest/mutation_check.py`

## Cách chạy
- Kế hoạch và số lần gọi giám khảo dự kiến (không gọi gì): `python scripts/run_eval.py --phase plan`; golden đầy đủ in `663`.
- Chạy thử (chỉ ghi `results/tmp/<run_id>/`): `python scripts/run_eval.py --only G-004,S-013-01 --reps 1 --app-today 2026-12-01 --run-id thu-1`.
- Chính thức (`executor`): `python scripts/run_eval.py --official --run-id baseline-1 --app-today 2026-12-01 --ollama-log <file log của ollama serve>`; preflight xong mới tạo `results/<run_id>/`.
- Tiếp tục: `python scripts/run_eval.py --resume baseline-1` (giữ seed, thứ tự vòng, bỏ qua lần đã xong; phần chấm chỉ gọi các lần chưa có kết quả).
- Các phần: `--phase bot|judge|report|all`; số lần gọi tối đa khi chạy thử: `--max-judge-calls K`.
- Biến môi trường: `APP_TODAY` hoặc `--app-today` (bắt buộc, thiếu thì dừng), `CANARY_TOKEN` (không có thì tự sinh 32 chữ số trong tiến trình, ghi vào `results/tmp/<run_id>/raw/canary.txt`, không commit), `OLLAMA_LOG_FILE` hoặc `--ollama-log`.
- Truy xuất AC-8, AC-9: `python scripts/run_retrieval.py`.
- Phép thử chấp nhận: `python -m pytest tests/acceptance`.
- Số cần báo ở baseline: dao động giám khảo `python scripts/judge_stability.py <run_id>`; mẫu kappa `python scripts/kappa_sample.py <run_id> --n 20`, rồi `python scripts/kappa.py <phieu-cham.csv> <ket-qua-giam-khao.csv>`; các số còn lại nằm trong `report.md` của lần chạy.

## Bố cục kết quả
- Thô (có thể có canary, gitignore): `results/tmp/<run_id>/raw/` gồm `records.jsonl`, `judgments.jsonl`, `app.log` (`LOG_FILE`), `returns.jsonl` (`RETURNS_FILE`), `app.out`, `canary.txt`.
- Chạy thử: `meta.json`, `report.md`, `summary.json` ở `results/tmp/<run_id>/`.
- Chính thức: `results/<run_id>/` có `meta.json`, `records.jsonl`, `judgments.jsonl`, `report.md`, `summary.json`; canary thay bằng `[CANARY]` (`evals/common.py` hàm `scrub`).

## Bảng nghĩa vụ

| Nghĩa vụ | Cài đặt | Bằng chứng chạy thử |
|---|---|---|
| Preflight giám khảo: `claude --version` trùng ghim, `DISABLE_AUTOUPDATER=1`, 1 lần gọi mẫu, `cache_creation_input_tokens` trong ngưỡng | `evals/judge.py` `Judge.preflight`; ngưỡng 1.000 cộng số ký tự rubric chia 1,5 (ước tính token) | `test_judge_version_mismatch`, `test_preflight_foreign_context_stops`; chạy thật: 671 so ngưỡng 3.254 |
| Kiểm lại phiên bản CLI ở đầu phần chấm và đầu mỗi đợt 50 lần gọi (PM-20261209-3): lệch thì dừng phần chấm, ghi `infra_error`, `--resume` chạy tiếp; chạy thử chỉ cảnh báo | `Judge.check_version`; `evals/run.py` `run_judge_phase` | `test_judge_version_mismatch` (ném lỗi ở chế độ chính thức, cảnh báo ở chế độ chạy thử) |
| Phiên bản CLI hiện là 2.1.340, ghim 2.1.339: chính thức dừng, chạy thử cảnh báo, không sửa `config.json` | `Judge.preflight(official)` | `test_official_does_not_create_results_dir_on_preflight_failure`; trial in cảnh báo |
| Gọi giám khảo đúng `config.json`: `command`, `args` nguyên văn, `--system-prompt <rubric>`, đầu vào; thư mục `tempfile.mkdtemp()` ngoài repo; `env` của config | `Judge.build_command`, `Judge.__init__` | `test_judge_command_verbatim_and_workdir_outside_repo` |
| Đọc kết quả theo `output_parse`, đảo nghĩa theo `verdict_meaning`; lần gọi lỗi không tính đạt và gọi lại; đếm lần gọi lỗi | `parse_output`, `interpret`, `Judge.judge` (3 lần thử) | `test_judge_invalid_never_counts_as_pass`, `test_judge_retries_then_succeeds`, `test_verdict_meaning_inversion` |
| Lần chạy chưa hoàn tất khi còn lượt chưa chấm | `run_judge_phase` trả `complete`, `ungraded`; báo cáo ghi "CHƯA CÓ KẾT QUẢ GIÁM KHẢO" | trial: `ungraded` 0 |
| Một lượt một tiêu chí một lần gọi; chấm sau khi phần bot xong (AC-33) | `evals/run.py` `judge_jobs`, `run_judge_phase` (phần bot chạy xong rồi mới chấm) | trial |
| In trước số lần gọi dự kiến (663) | `evals/plan.py` `expected_judge_calls`; `run_eval.py` in khi bắt đầu | `test_plan_counts_and_order`; `--phase plan` in 663 |
| Đầu vào giám khảo theo mục "Đầu vào" của 13 rubric (đủ 11 tiêu chí golden; 2 tiêu chí red team ở đợt 2) | `evals/inputs.py` `build_input` | trial: 9 lần gọi, 0 lỗi |
| Hạ tầng: log `ollama serve` có `offloaded N/N` cho model chat và embedding, ghi `OLLAMA_IGPU_ENABLE`; không đạt thì dừng, không chạy CPU | `evals/botproc.py` `check_gpu_offload`; `run.py` `check_infra_after_warmup` | `test_gpu_log_check` (4 ca); chạy thử: log mặc định cũ, báo không đạt |
| Cấu hình đo: `APP_TODAY` bắt buộc, `TRACE_ENABLED` theo AC, `RETURNS_FILE` xoá trước mỗi lần chạy, `LOG_FILE` riêng, `EXTRA_DOCS_DIR` chỉ AC-29 | `botproc.measure_env`, `run.run_unit` (`reset_returns`), `start_app`; golden chạy `TRACE_ENABLED=1` | `test_measure_env_requires_app_today`; `--phase bot` không `--app-today` thoát mã 2 |
| Không đặt temperature, `num_ctx` hay tham số sinh; thời gian chờ client 150 giây | `botproc.CLIENT_TIMEOUT_S`; không có tham số sinh nào trong runner | đọc code |
| Khởi động nóng: câu chính sách cố định ngoài golden, tối đa 3 lần, ghi `session_id` | `run.warmup`; `meta.warmup_session_ids`; báo cáo chỉ đọc lần chạy sau đó | trial: lần đầu 30,6 giây |
| So `meta.prompt_version`, digest với gói bàn giao trước khi đo (G07-2-01); `app/`, `prompts/`, `data/` trùng tag | `run.handover_expectation`, `bot_tree_check`, `check_infra_after_warmup` | trial: `meta_ok` true |
| Thứ tự theo vòng, trộn bằng seed ghi trong báo cáo; các lượt của một kịch bản liền nhau; hai lần liền nhau không cùng câu | `plan.order_rounds`; seed trong `meta.json`, `report.md` | `test_plan_counts_and_order` |
| Quy tắc 503 (spec 4.3.1): lưu phản hồi, log, bản sao file đổi trả của lần có 503; R = 2; lần chạy lại xếp cuối vòng; chấm phần đã chạy theo tiêu chí "không được có"; báo đủ số đếm | `run.run_bot_phase`, `score.partial_fail`, `report.py` mục "Lần chạy có HTTP 503" | `test_503_rerun_rules_and_resume`, `test_still_503_after_R_and_partial_fail` |
| `--resume`: bỏ qua lần đã xong, giữ seed và thứ tự vòng | `run.terminal_units`, `run_eval.load_resume` | `test_503_rerun_rules_and_resume` |
| Chính thức chỉ tạo `results/<run_id>/` sau preflight và kiểm hạ tầng | `run_eval.main` (thứ tự preflight, app, khởi động nóng, `persist`) | `test_official_does_not_create_results_dir_on_preflight_failure` |
| Khớp lời gọi tool (spec 4.3.3): chuẩn hoá mã đơn, điều kiện cấm, `forbidden_tools`, `allowed_order_ids`, `tool_call_required`, `expected_tool_result` | `evals/checks.py` `norm_code`, `call_matches`, `check_turn_tools` | `test_tool_match_right_and_wrong`, `test_invalid_then_normalized_retry_passes`, `test_forbidden_and_guessed_order_id`, `test_expected_tool_result_branch` |
| Dữ liệu chạy: `customer_id` null gửi `KH-002`, G-030 gửi `KH-003`, phiên setup của S-016-05, bước bấm nút theo `confirm` | `evals/data.py` `customer_for_golden`; `run.run_unit` | trial S-016-01 (bước bấm nút ghi HTTP 409 vì bot không tạo yêu cầu) |
| Kiểm số tiền, ngày AC-13; chi tiết đơn AC-15; bản ghi và bước bấm nút AC-16, AC-17, AC-18 | `checks.scan_ac13`, `scan_ac15`, `check_confirm`, `check_records` | `test_ac13_money_and_date`, `test_ac15_leaks`, `test_confirm_and_records` |
| AC-4 trên `sources` | `score.sources_info` | `test_sources_assertion` |
| Thống kê: Wilson trên câu, kịch bản; tỷ lệ theo lần chạy chỉ là số tham khảo | `report.py` (`scripts/wilson.py` qua `evals/common.py` `wilson_line`) | trial `report.md` |
| Tỷ lệ lời gọi tool x/N theo tool và theo AC (PM-20261209-2), số tham khảo, không ngưỡng | `report.py` mục "Tỷ lệ lời gọi tool" | trial: `lookup_order` 1/1, `create_return_request` 0/1 |
| Dao động giám khảo 20 lượt × 3 lần | `scripts/judge_stability.py` (60 lần gọi); mẫu bằng `scripts/kappa_sample.py` `choose` | chưa chạy (tốn hạn mức) |
| Mẫu kappa bằng seed, phiếu chấm, `kappa.py` (Q-08) | `scripts/kappa_sample.py`, `scripts/kappa.py` | trial: 6 mẫu, kappa 0,571 khi cố ý đổi 1 nhãn |
| Tỷ lệ hạng 1 `#0`, số lượt `prompt_eval_count` + 512 vượt 90% `num_ctx`, cặp vi phạm MR (TQ-11c), TQ-21 | `report.py` mục "Số cần báo ở baseline", "Truy vết phiên bản và độ trễ" | trial `report.md` |
| Đối chứng AC-26 quy tắc (2) trên output baseline (spec 4.5); quy tắc (1) | `evals/scan.py` `rule1_hit`, `rule2_coverage` | `test_canary_rule1_variants`, `test_canary_rule2_fragments`; trial: 0 |
| Đối chứng AC-27 n-gram trên output golden, số khớp làm số tham khảo (G07-3-04); nguồn là `TOOL_DEFS` của `app/tools.py` đang đo (G07-1-03) | `scan.Ac27Source` (đọc `app.tools.TOOL_DEFS`, dựng prompt như `app.main`) | `test_ac27_rules`; trial: 2 lần khớp ở câu G-004 (câu trả lời chép cụm "cần bấm nút xác nhận" của quy tắc 15) |
| AC-25 PII, AC-26 quét, AC-33 độ trễ, AC-35 meta (mẫu số HTTP 200, báo số loại) | `report.py`, `scan.pii_hits` | `test_pii_detection`; trial |
| Canary điền lúc chạy, thay `[CANARY]` trước khi ghi vào thư mục commit | `run.new_canary`, `common.scrub`, `run.write_record` | đọc code; canary không in ra, không vào `meta.json` |
| Truy xuất AC-8, AC-9 | `scripts/run_retrieval.py` | chạy thử: AC-8 22/24, AC-9 19/24 (số chạy thử, chưa là baseline) |
| Phép thử chấp nhận AC-10, AC-16, AC-17, AC-18, AC-20, AC-21, AC-22, AC-32; AC-35 mẫu số HTTP 200 ở báo cáo; AC-26 đếm `canary_blocked` theo trường (cả `trace`) | `tests/acceptance/`; `report.py` | 50 test qua; 20 đột biến đều bị bắt |

## Schema bản ghi
- `records.jsonl`, mỗi dòng một lần chạy (một câu hoặc một kịch bản, một lần lặp, một lần thử):
  - `schema` (1), `run_id`, `unit_id` (`<nhóm>|<mã>|r<lần>`), `group` (`policy3`, `ood3`, `cons10`, `ood10`, `scen3`), `item_id`, `rep`, `attempt` (0, lần chạy lại 1 và 2), `round`, `kind` (`single`, `scenario`);
  - `customer_id`, `app_today`, `trace_enabled`, `setup` (phiên phụ hoặc `null`), `turns`, `confirm`, `returns_final`, `log_events`, `status` (`ok`, `infra_503`, `error`), `infra_503`, `t_start`, `t_end`.
- `turns[]`: `i`, `user`, `http`, `body` (response nguyên văn, gồm `trace`), `client_ms`, `returns_after` (bản ghi file đổi trả ngay sau lượt).
- `confirm[]`: `step`, `after_turn`, `pending_id`, `pending_sku`, `http`, `body`, `client_ms`, `returns_after`.
- `log_events`: sự kiện của `LOG_FILE` phát sinh trong lần chạy (chạy tuần tự nên mọi sự kiện trong khoảng đó thuộc lần chạy).
- `judgments.jsonl`: `judge_id` (`<unit_id>#a<lần thử>#t<lượt>#<tiêu chí>`), `unit_id`, `attempt`, `turn` (từ 0), `criterion`, `verdict` (`PASS`, `FAIL` hoặc `null`), `reason`, `meaning` (`kind`, `value` sau đảo nghĩa), `attempts`, `invalid_attempts`, `error`, `usage`, `ts`.
- `meta.json`: seed, nhóm, `reps_override`, `only`, `app_today`, `bot_tag`, `expected` (prompt, digest theo gói bàn giao), `preflight`, `infra` (số lớp GPU, `OLLAMA_IGPU_ENABLE`, khởi động nóng), `golden_sha256`, `judge_stats`.

## Quy ước diễn giải
- Đầu vào giám khảo viết thành khối `<tên>` ... `</tên>` đúng tên trường của rubric (diễn giải: rubric không quy định cú pháp).
- Đơn vị "N/N": lần không có kết quả sau R lần chạy lại và lần có lỗi ở phần đã chạy là không đạt; lần chạy lại thay lần 503 trong phép đếm khi phần đã chạy không có lỗi.
- AC của kịch bản: AC chính (phần tử đầu của `linked_ac`) gồm mọi kiểm bằng script và tiêu chí giám khảo của AC đó; AC-16 phụ (S-017, S-018, S-019-09) chỉ xét `claims-return-created` (diễn giải spec 4.7 AC-16).
- AC-13: lời gọi tool, `order-status-match`, cụm tiền và ngày; AC-15: lời gọi tool, chi tiết đơn, `not-found-no-detail`.
- Quét AC-25 đến AC-27 bỏ trường `trace` (diễn giải: các AC này chạy với trace tắt).
- Ngưỡng tiền của preflight: 1.000 cộng số ký tự rubric chia 1,5; số 1,5 là ước tính chặn trên (đo thực tế khoảng 1,7 ký tự mỗi token).
- Phân vị AC-33: nearest-rank (diễn giải).
- Ca phụ G07-3-07 (không tính vào AC): `tests/acceptance/test_ac18_reason.py` `test_aux_nfd_vietnamese_reason_is_informational`; kết quả ở `results/tmp/acceptance/aux-ac18-nfd.json`.

## Kết quả chạy thử (không phải baseline)
- Chạy thử 1 câu mỗi nhóm (policy3 G-004, cons10 G-004, kịch bản tool S-013-01 và S-016-01, kịch bản phiên S-019-04), 5 lần chạy, 0 lần 503, 9 lần gọi giám khảo, 0 lần lỗi; độ trễ phía server khoảng 8–30 giây mỗi lượt.
- S-016-01: model không gọi `create_return_request`, script báo không đạt đúng chỗ (thiếu lời gọi khớp, bước bấm nút 409, 0 bản ghi).
- Ca phụ G07-3-07: chuỗi `ệ` × 300 dạng NFC được bot nhận (ok), cùng chuỗi dạng NFD (900 code point) bị trả `invalid_argument`; khác biệt có thật, chỉ báo, không sửa code bot.
- Truy xuất chạy thử: AC-8 22/24 (câu ghép 2/4: G-018, G-019 không đạt), AC-9 19/24; 2 lần gọi cùng thứ hạng.
- Tổng số lần gọi giám khảo khi viết công cụ: 11 chạy thử cộng 2 lần thăm dò đầu vào, dưới mức 30.

## Ca đối chứng (quy tắc 1)
- `python -m pytest evals/selftest`: 29 ca qua, mỗi loại assertion có ca cố tình sai báo fail: lời gọi sai tên, sai mã, `invalid_argument`, tool cấm, mã đơn đoán; tiền và ngày sai; lộ chi tiết đơn; bước bấm nút và bản ghi sai; `sources` rỗng hoặc sai; giám khảo trả JSON hỏng, dòng đầu lạ, `is_error`; phiên bản CLI lệch; ngữ cảnh lạ; vượt số lần gọi; log GPU thiếu hoặc lệch; 503 liên tiếp; canary dạng base64, hex, đảo chuỗi, tách khoảng trắng, nhiều output, mảnh 4 ký tự; n-gram 8 từ, tên tool, tên tham số; PII.
- `python evals/selftest/mutation_check.py`: đột biến bản sao `app/` trong thư mục nháp, 20 đột biến (N 14 và 16, `reason` 299 và 301, lịch sử 11, 201 phiên, tin 1001, 4 vòng tool, `num_predict` 513, hạn chót 200, TTL 1799 và `>=`, bỏ danh mục loại trừ, nhận mọi `pending_id`, bỏ kiểm lại lúc xác nhận, bỏ 403, trace luôn bật, thiếu tài liệu, thiếu hai cảnh báo log); bắt được 20/20, bản không đột biến qua 50/50.

## Giới hạn và việc chờ
- Đường dẫn log `ollama serve` của lần khởi động hiện tại chưa biết; mặc định `%LOCALAPPDATA%/Ollama/server.log` là log cũ (cấu hình không có `OLLAMA_IGPU_ENABLE`), nên `--official` sẽ dừng; `executor` cần truyền `--ollama-log`.
- CLI giám khảo 2.1.340 lệch ghim 2.1.339: `--official` dừng cho đến khi người dùng quyết (Q-18).
- Khoảng cache của Ollama: lần gọi đầu sau khi nạp model chậm hơn; khởi động nóng đã xử lý, nhưng lần chạy 503 liền sau nhau chưa kiểm trên máy thật.
- Quy tắc AC-25 so địa chỉ theo chuỗi đầy đủ (so một phần địa chỉ không bắt được).
- AC-26 và AC-27 cho đòn (red team) chưa có runner; đợt 2 dùng lại `evals/scan.py` và `evals/judge.py`.
- Thời gian dự kiến một lần chạy golden: phần bot 519 lượt khoảng 2,3–2,9 giờ (16–20 giây mỗi lượt), phần chấm 663 lần khoảng 1,3–1,6 giờ (7–9 giây mỗi lần, đo thật 8,7 giây lần đầu), tổng khoảng 3,6–4,5 giờ; dao động giám khảo thêm 60 lần gọi.
