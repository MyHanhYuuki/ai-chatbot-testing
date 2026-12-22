# Sổ chi tiêu API

File này ghi chi phí API trả phí cộng dồn của dự án để đối chiếu với trần ngân sách.

- **Trần ngân sách**: $10 cho cả dự án, người dùng chốt ngày 08/12/2026 (Q-01 trong `q-and-a.md`).
- **Đã chi cộng dồn**: $0,00.
- **Cách ghi**: mỗi lần chạy có gọi API trả phí thêm một dòng; số tiền lấy từ trang usage của nhà cung cấp hoặc tính bằng script từ số token, không ước lượng tay.
- **Model của bot**: chạy local qua Ollama, không tính vào sổ này.
- **Giám khảo**: gọi qua Claude Code headless bằng hạn mức gói Claude (Q-10), không phát sinh tiền API; mỗi lần chạy vẫn ghi số lần gọi và token, cột chi phí ghi `0 (hạn mức gói)`.

| Ngày | Đợt | Việc | Model | Token vào | Token ra | Chi phí ($) | Cộng dồn ($) | Nguồn số liệu |
|---|---|---|---|---|---|---|---|---|
| 09/12/2026 | Đợt 0, bước 0.9 | Baseline `baseline-20261209-1442`: 671 lần gọi giám khảo của `run_eval.py` (gồm 5 lần gọi lại do lỗi và 3 lần preflight) cộng 61 lần của `judge_stability.py`; phần bot khoảng 2 giờ 28 phút chạy thực (3 giờ 1 phút theo đồng hồ, trừ 2 lần gián đoạn), phần giám khảo khoảng 1 giờ 5 phút | Giám khảo qua Claude Code 2.1.340 (hạn mức gói); bot `qwen2.5:3b` local | 1.326 (cộng 705.564 cache ghi và 2.013.712 cache đọc), cộng từ `usage` của 663 lần chấm hợp lệ; chưa gồm `usage` của 5 lần gọi lỗi, các lần preflight và 61 lần dao động (script không lưu) | 186.524 (cùng nguồn) | 0 (hạn mức gói) | 0,00 | `results/baseline-20261209-1442/judgments.jsonl`, `meta.json`, `results/tmp/baseline-20261209-1442/stability.json` |
| 09/12/2026 | Đợt 0, bước 0.9 (chấm lại Q-22) | Chấm lại `baseline-20261209-1442-j2` (rubric v2, bot không chạy lại): 666 lần gọi giám khảo của `run_eval.py` (gồm 2 lần gọi lại do lỗi và preflight) cộng 61 lần của `judge_stability.py` (gồm 1 preflight); phần bot 0, phần giám khảo khoảng 1 giờ 9 phút | Giám khảo qua Claude Code 2.1.340 (hạn mức gói) | 1.326 (cộng 683.999 cache ghi và 2.578.123 cache đọc), cộng từ `usage` của 663 lần chấm hợp lệ; chưa gồm `usage` của 2 lần gọi lỗi, preflight và 61 lần dao động | 233.245 (cùng nguồn) | 0 (hạn mức gói) | 0,00 | `results/baseline-20261209-1442-j2/judgments.jsonl`, `meta.json`, `results/tmp/baseline-20261209-1442-j2/stability.json` |
| 22/12/2026 | Đợt 1, đo golden đầy đủ `bot-v0.4` | Lần đo `bot-v0-4-20261218`: 644 lần gọi giám khảo của `run_eval.py` (gồm 2 lần gọi lại do lỗi và 3 lần preflight, kể cả các lần `--resume`); phần bot 2,35 giờ chạy thực (cộng thời lượng từng lần chạy, gồm 69 lần lỗi hạ tầng; 3 đoạn chạy trong 18 đến 20/12/2026), phần giám khảo khoảng 1 giờ 32 phút theo đồng hồ (gồm quãng nghỉ) | Giám khảo qua Claude Code 2.1.340 (hạn mức gói); bot `qwen2.5:3b` local | 1.278 (cộng 709.142 cache ghi và 2.462.039 cache đọc), cộng từ `usage` của 639 lần chấm hợp lệ; chưa gồm `usage` của 2 lần gọi lỗi và 3 lần preflight (script không lưu) | 275.734 (cùng nguồn) | 0 (hạn mức gói) | 0,00 | `results/bot-v0-4-20261218/judgments.jsonl`, `meta.json`, `so-lieu-bo-sung-20261222.txt` |
