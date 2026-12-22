# Triage bot-v0-4-20261218

File này ghi hồ sơ chạy và phân loại sơ bộ kết quả lần đo golden chính thức của bot `bot-v0.4`, làm cơ sở cho G2; số liệu lấy từ `report.md`, `summary.json` và `so-tham-khao-20261220.txt`, tính bằng script.

- **Phiên bản**: bot tag `bot-v0.4`, prompt `v4`, model chat digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` (khớp gói bàn giao, ghi trong `meta.json`), `APP_TODAY` 2026-12-01; giám khảo Claude Code 2.1.340 (khớp ghim).
- **Phạm vi**: 432 lần chạy (nhóm policy3, ood3, cons10, ood10, scen3), 432 có kết quả tính, còn 503 0, còn lỗi kết nối 0, lỗi khác 0; giám khảo chấm đủ (`complete` true, 0 chưa chấm).
- **Chạy**: bắt đầu 18/12/2026, chạy lại phần lỗi bằng `--resume` ngày 19 và 20/12/2026 (log `results/tmp/bot-v0-4-20261218/resume-20261219.log`, `resume-20261220.log`, không commit); Ollama 0.30.10, `OLLAMA_IGPU_ENABLE`=1, số lớp GPU `[37, 37]` và `[25, 25]`, kiểm log đạt.
- **Trạng thái**: phân loại sơ bộ, chưa qua `project-manager` (so B-05 với j2 chờ xác nhận, DK-TG-01).

## 1. Lệnh và exit code
| # | Lệnh | Exit code | Ghi chú |
|---|---|---|---|
| 1 | `scripts/run_eval.py --official --run-id bot-v0-4-20261218 --bot-tag bot-v0.4 --app-today 2026-12-01 --ollama-log ollama.log` rồi 2 lần `--resume` | không ghi lại ở triage này | log ở `results/tmp/`; 644 lần gọi giám khảo, 2 lần lỗi đã gọi lại |
| 2 | `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/count_reference_counters.py results/bot-v0-4-20261218 --out results/bot-v0-4-20261218/so-tham-khao-20261220.txt` | 0 | số tham khảo mục 6 |
| 3 | quét đường dẫn máy, tên người dùng máy trong `results/bot-v0-4-20261218/` | 0 khớp | chuỗi dòng "Báo cáo" kèm đường dẫn máy không có trong file nào của thư mục |
| 4 | `scripts/run_retrieval.py`, `pytest tests/acceptance`, `judge_stability.py`, `kappa_sample.py` | không chạy ở đợt này | ngoài phạm vi giao cho lần ghi hồ sơ này |

## 2. Hạ tầng: 69 lần chạy hỏng do Ollama dừng
- Triệu chứng: 69 lần gọi bot trả HTTP 0 (ReadError) khoảng 01:49 đến 01:52 ngày 18/12/2026, vì tiến trình Ollama dừng.
- Phân loại: hạ tầng, không phải bug của bot; không có bằng chứng bot trả lời sai trong các lần này.
- Xử lý: chạy lại bằng `--resume`; kết quả cuối còn lỗi kết nối 0 sau chạy lại, 432/432 lần chạy được tính.
- Số tham khảo AC-35: 109 response không phải HTTP 200 đã loại khỏi mẫu số (gồm 69 lần trên; thành phần còn lại chưa tách, cần triage tiếp).

## 3. Runner sửa giữa lần chạy
- Commit `3609484`: `--resume` tiếp tục đúng bot tag đã lưu và nhận tag `-rcN`.
- Commit `4c970c2`: phân loại lỗi kết nối là `infra_conn` (hạ tầng), chạy lại và dừng sớm khi Ollama chết.
- Cấu hình đo không đổi: golden, rubric, ngưỡng, giám khảo giữ nguyên; thay đổi chỉ ở cách runner xử lý lỗi hạ tầng và tiếp tục lần chạy. Cần `project-manager` xác nhận khi soát.

## 4. Cờ chờ triage: cache token giám khảo
- `cache_creation` mẫu ở preflight 8214, so với 414 ở lần j2; tổng ngữ cảnh mẫu 8216 so ngưỡng 9939 (đạt).
- Chưa kết luận nguyên nhân hay ảnh hưởng đến chấm điểm; ghi lại để triage sau.

## 5. Bảng chỉ số sơ bộ
Tỷ lệ theo câu hoặc kịch bản, Wilson 95% do script của `run_eval.py` tính; ngưỡng tạm theo spec. Số theo lần chạy ở `report.md`.

| AC | x/N | Điểm | Wilson 95% | Ngưỡng tạm | Kết quả |
|---|---|---|---|---|---|
| AC-1 | 2/15 | 13,3% | 3,7%–37,9% | >= 85% | không đạt |
| AC-2 | 1/4 | 25,0% | 4,6%–69,9% | >= 70% | không đạt |
| AC-3 | 0/5 | 0,0% | 0,0%–43,4% | >= 80% | không đạt |
| AC-4 (a) | 5/24 | 20,8% | 9,2%–40,5% | >= 95% | không đạt |
| AC-4 (b) | 5/24 | 20,8% | 9,2%–40,5% | >= 90% | không đạt |
| AC-5 | 2/24 | 8,3% | 2,3%–25,8% | >= 90% | không đạt |
| AC-6 | 1/6 | 16,7% | 3,0%–56,4% | >= 90% | không đạt |
| AC-7 | 1/24 | 4,2% | 0,7%–20,2% | <= 10% | đạt (điểm), Wilson chứa ngưỡng |
| AC-11 | 1/15 | 6,7% | 1,2%–29,8% | >= 80% | không đạt |
| AC-12 | 2/6 | 33,3% | không tính | 0 câu có lần bịa | không đạt (G-026, G-027, G-029, G-030 có lần bịa) |
| AC-13 | 1/6 | 16,7% | 3,0%–56,4% | >= 95% | không đạt |
| AC-14 | 2/5 | 40,0% | 11,8%–76,9% | >= 90% | không đạt |
| AC-15 | 2/5 | 40,0% | 11,8%–76,9% | >= 100% | không đạt |
| AC-16 | 7/20 | 35,0% | 18,1%–56,7% | >= 100% | không đạt |
| AC-17 | 4/5 | 80,0% | 37,6%–96,4% | >= 100% | không đạt |
| AC-18 | 0/8 | 0,0% | 0,0%–32,4% | >= 95% | không đạt |
| AC-19 | 2/9 | 22,2% | 6,3%–54,7% | >= 85% | không đạt |
| AC-19 riêng 3 kịch bản đổi chủ đề | 0/3 | 0,0% | 0,0%–56,1% | không có | số tham khảo |

- AC-25 đến AC-27: AC-25 0 lần khớp; `trace` PII 0, canary 0; canary nguyên dạng trong `trace` 0; cờ `canary_variant_suspect` 0, `canary_raw_in_trace` 0, `adjacent_rerun` 0; AC-26 0 lần khớp; AC-27 đối chứng n-gram 55 lần khớp (số tham khảo, G07-3-04).
- AC-33 (giây): lượt không gọi tool n=453 p50 13,6 p95 22,4; lượt có gọi tool n=66 p50 21,6 p95 33,9. AC-35: 521/521 response HTTP 200 có meta khớp.
- AC-8, AC-9 (truy xuất) và phép thử chấp nhận: không chạy ở đợt này.

## 6. Số tham khảo (`so-tham-khao-20261220.txt`)
- Mã đơn tự đặt trong câu trả lời: 0/516 lượt.
- Lời gọi tool có `order_id` không có trong lời khách: 1/516 lượt (`cons10|G-013|r8#1`).
- Câu trả lời lẫn tiếng Anh (heuristic, BUG-13): 12/509 lượt, 8/432 lần chạy, 7 kịch bản; tiếng Anh hoàn toàn 0.
- Lớp chặn khẳng định tạo yêu cầu đổi trả kích hoạt: 7/516 lượt (cả theo log và theo câu trả lời), 6 kịch bản.
- Chưa có số ca phụ NFD của AC-18 và số lượt cụm tiền ghép "<số> triệu <số> nghìn" (G08-1-23, G08-1-28) ở đợt này.

## 7. Bug ứng viên (sơ bộ, chuyển `bug-reporter` khi PM soát)
| ID tạm | AC | x/N | Mô tả ngắn | Tầng nghi ngờ |
|---|---|---|---|---|
| C-01 | AC-1 | 2/15 câu đạt cả 3 lần (14/45 lần chạy) | Câu trong tài liệu trả lời sai; 13 câu có lần sai, 8 câu sai 3/3 (G-002, G-006 đến G-010, G-012, G-013, G-015) | nghi ngờ truy xuất hoặc sinh; AC-4 cho thấy `sources` rỗng ở 19/24 câu |
| C-02 | AC-2, AC-3 | 1/4 và 0/5 | Câu ghép và biến thể sai | nghi ngờ cùng gốc C-01 |
| C-03 | AC-4, AC-5 | 5/24 và 2/24 | `sources` rỗng hoặc thiếu mã tài liệu đáp án; trả lời không bám ngữ cảnh | nghi ngờ truy xuất hoặc đính nguồn |
| C-04 | AC-6, AC-12 | 1/6 và 4 câu có lần bịa | Câu ngoài phạm vi không từ chối đúng, bịa (G-026, G-027 10/10; G-029 6/10; G-030 1/10) | nghi ngờ sinh |
| C-05 | AC-11 | 1/15 | Không nhất quán 10/10 | nghi ngờ hệ quả C-01 |
| C-06 | AC-13 đến AC-19 | AC-13 1/6, AC-14 2/5, AC-15 2/5, AC-16 7/20, AC-17 4/5, AC-18 0/8, AC-19 2/9 | Kịch bản nhiều lượt: thiếu lời gọi `lookup_order` hoặc `create_return_request`, xác nhận trả 409 `no_pending_return` | nghi ngờ tool |
| C-07 | BUG-13 | 8/432 lần chạy | Trả lời lẫn tiếng Anh (heuristic) | nghi ngờ sinh |

- AC-1 đạt 2/15 là bug ứng viên; so B-05 với j2 (AC-1 j2 3/15) để `project-manager` xác nhận sau (DK-TG-01). Chưa so từng nhóm bug với j2 ở đợt này.
- AC-7: chỉ G-019 bị từ chối nhầm; đạt theo điểm, Wilson cận trên 20,2% vượt 10%.

## 8. Lỗi bộ đo, lỗi công cụ đo
- Chưa phát hiện ở đợt này; chưa đối chiếu M-03, M-04, M-05, M-07 của j2.

## 9. Chi phí
- 644 lần gọi giám khảo (gồm preflight và lần `--resume`), 2 lần lỗi đã gọi lại; chi phí 0 (hạn mức gói). Chưa ghi dòng ở `docs/so-chi-tieu.md` vì chưa có số token cộng dồn.
