# Triage bot-v0-4-20261218

File này ghi hồ sơ chạy và phân loại kết quả lần đo golden chính thức của bot `bot-v0.4`, làm cơ sở cho G2 đợt 1 lần 2; số liệu lấy từ `report.md`, `summary.json`, `records.jsonl`, `judgments.jsonl` và các file số liệu cùng thư mục, tính bằng script.

- **Phiên bản**: bot tag `bot-v0.4` (commit `0ef157a`), prompt `v4`, model chat digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` (khớp gói bàn giao, ghi trong `meta.json`), `APP_TODAY` 2026-12-01; giám khảo Claude Code 2.1.340 (khớp ghim).
- **Phạm vi**: 432 lần chạy (nhóm policy3, ood3, cons10, ood10, scen3), 432 có kết quả tính, còn 503 0, còn lỗi kết nối 0, lỗi khác 0; giám khảo chấm đủ (`complete` true, 0 chưa chấm).
- **Chạy**: 3 đoạn (mục 1); Ollama 0.30.10, `OLLAMA_IGPU_ENABLE`=1, số lớp GPU `[37, 37]` và `[25, 25]`, kiểm log đạt.
- **Nhãn tin cậy**: mọi kết luận dựa giám khảo mang nhãn "chưa tin cậy (0,503)": kappa gộp 50 mẫu theo số thấp hơn (nhãn j2 bản ban đầu) là 0,503, dưới mốc 0,6 (`kappa-30.md`; K6, Q-33); nhãn j2 bản cuối cho 0,605. Giữ giám khảo và rubric đã khoá; nhãn là giới hạn của phép đo, không đổi oracle.
- **Trạng thái**: phân loại sửa theo báo cáo soát `reviews/dot-1/G2-20261222-2-qa-review.md` và lượt PM `reviews/pm/20261222-g2-dot1-lan2.md`; chỉ số B-05 đã tính theo định nghĩa của PM (mục 10.1); chờ `approval-advisor` ghi kết luận.
- **File số liệu cùng thư mục**: `doi-chieu-j2-20261222.txt`, `so-bug-bot-v0-4-20261222.txt`, `so-bug-j2-chay-lai-20261222.txt`, `so-lieu-bo-sung-20261222.txt`, `bang-chung-resume-20261222.txt`, `aux-ac18-nfd-20261222.txt`, `so-tham-khao-20261220.txt`, `kappa-30.md`, `so-lieu-pm-20261222.txt` (B-05, 12 hồi quy, tỷ lệ đồng ý theo chiều giám khảo, số mẫu theo tiêu chí).

## 1. Lệnh và exit code
Mô tả sửa theo 3 đoạn chạy (G2-2-14): đoạn đầu chạy 81 lần chạy đạt rồi dừng, đoạn `--resume` 19/12 chạy 282 lần chạy chưa bắt đầu (vòng 2 đến 10, `attempt` 0), đoạn `--resume` 20/12 chạy lại 69 lần lỗi hạ tầng (`attempt` 1).

| # | Lệnh | Exit code | Ghi chú |
|---|---|---|---|
| 1a | `scripts/run_eval.py --official --run-id bot-v0-4-20261218 --bot-tag bot-v0.4 --app-today 2026-12-01 --ollama-log ollama.log`, bắt đầu 18/12/2026 01:21 | không có (dừng bất thường) | app và Ollama cùng dừng ngày 18/12 01:49:51; log `results/tmp/` dừng ở `run_eval.out:151`, không có pha giám khảo; 363 lần chạy có kết quả, 69 lần lỗi hạ tầng |
| 1b | `--resume` ngày 19/12 21:00 (`meta.json` `resumes[0]`), 282 lần chạy chưa bắt đầu | không lưu | log `resume-20261219.log` kết thúc với giám khảo `complete` true, 533 lần gọi, 2 lần lỗi đã gọi lại; exit code không được orchestrator ghi lại |
| 1c | `--resume` ngày 20/12 00:05 (`resumes[1]`), 69 lần chạy lại | không lưu | log `resume-20261220.log`: giám khảo `complete` true, 110 lần gọi, 0 lỗi; exit code không được ghi lại |
| 2 | `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/count_reference_counters.py results/bot-v0-4-20261218 --out results/bot-v0-4-20261218/so-tham-khao-20261220.txt` | 0 | số tham khảo mục 6 |
| 3 | quét đường dẫn máy, tên người dùng máy trong `results/bot-v0-4-20261218/` (lần đầu và quét lại sau khi thêm file ngày 22/12) | 0 khớp ở file kết quả; file thêm ngày 22/12 quét bằng `grep -rn -i` theo tên người dùng máy, thư mục `Users` và `AppData`, 0 khớp sau khi thay đường dẫn trong mã nguồn nhúng bằng `<repo>` | chuỗi dòng "Báo cáo" kèm đường dẫn máy không có trong file nào của thư mục |
| 4 | `python scripts/judge_consistency.py bot-v0-4-20261218` | 0 | mục 8 |
| 5 | `python scripts/check_golden.py --sha`, `git diff --stat bot-v0.4 <HEAD lúc resume> -- app/ prompts/ data/ golden/` | 0 | `bang-chung-resume-20261222.txt` |
| 6 | `python -m pytest tests/acceptance/test_ac18_reason.py -q`, `python results/repro/repro_b07_nfd.py` | 0 và 0 | `aux-ac18-nfd-20261222.txt`, mục 9 |
| 7 | `python -I compare.py`, `python -I extra.py`, `python -I count_evidence_run.py all` (2 lần chạy) | 0 | script tạm, mã nguồn nhúng trong `doi-chieu-j2-20261222.txt` và `so-lieu-bo-sung-20261222.txt`; `count_evidence_run.py` là bản sao `results/repro/count_evidence_j2.py` chỉ đổi 2 dòng khai báo gốc repo và run_id |
| 8 | `scripts/run_retrieval.py`, `pytest tests/acceptance` (phần còn lại), `judge_stability.py`, `kappa_sample.py` | chưa chạy | chờ chạy ở đợt khác (mục 12) |

## 2. Hạ tầng: 69 lần chạy hỏng do app và Ollama cùng dừng
- Nguyên nhân (sửa G2-2-08): app và Ollama cùng dừng lúc 01:49:51 ngày 18/12/2026, không chỉ Ollama.
  - `ollama.log:4231-4232`: lời gọi `/api/chat` cuối trả HTTP 500 sau 2,0 giây kèm "cancel task", sau đó log im.
  - `records.jsonl:81` là 1 `ReadError` (đang chờ response), `:82-149` là 68 `ConnectError` (app không nghe cổng), `t_start` từ 01:49:39 đến 01:52:27.
  - 0 bản ghi lỗi có lượt HTTP 200 (`so-lieu-bo-sung-20261222.txt`), nên không có phần đã chạy cần chấm theo G0DK-01.
- Phân loại: hạ tầng, không phải bug của bot; không có bằng chứng bot trả lời sai trong các lần này.
- Xử lý: chạy lại bằng `--resume`; kết quả cuối còn lỗi kết nối 0, 432/432 lần chạy được tính.
- Khoảng trống của spec: HTTP 0 (`ReadError`, `ConnectError`) và việc chạy lại không có trong `docs/spec.md` mục 4.3.1, vốn chỉ nói HTTP 503 `model_unavailable` (khoá ở G1); nhãn `infra_conn` và quy tắc chạy lại do runner thêm ở commit `4c970c2`. Đề xuất chuyển `product-owner` bổ sung mục 4.3.1 ở lượt sửa spec gộp và `approval-advisor` ghi 1 dòng quyết định; kết quả đo không đổi vì 0 lượt có response.
- Tách 109 response không phải HTTP 200 (G2-2-13, script `extra.py`): 69 HTTP 0 ở `/chat` (1 `ReadError`, 68 `ConnectError`) và 40 HTTP 409 ở `/confirm`; cả 40 lần 409 là bước xác nhận với `pending_id` `khong-co-pending-id`, mã lỗi `no_pending_return` (kịch bản AC-18 và AC-16 mà bot không tạo yêu cầu chờ); 0 lần ở `/chat`. 69 + 40 = 109 khớp số tham khảo AC-35; j2 là 43 (1 lần 503 và 42 lần 409).

## 3. Runner sửa giữa lần chạy và bằng chứng đồng nhất (DK-Q37-03 (4))
- Commit `3609484` (19/12 21:08): `--resume` tiếp tục đúng bot tag đã lưu và nhận tag `-rcN`. Commit `4c970c2` (20/12 00:03): lỗi kết nối là `infra_conn`, chạy lại và dừng sớm khi Ollama chết.
- Lệnh kiểm và kết quả ở `bang-chung-resume-20261222.txt` (G2-2-07):
  - `git diff --stat bot-v0.4 <HEAD lúc resume> -- app/ prompts/ data/ golden/` rỗng cho cả hai đoạn resume (HEAD lúc resume 19/12 là `b8eaedc`, lúc 20/12 là `4988d05`) và rỗng cho HEAD hiện tại; exit 0.
  - `git diff --stat ... -- evals/ scripts/run_eval.py` cho đoạn 20/12 có 12 file đổi (runner, `report.py`, `score.py`, selftest, red team); đoạn 19/12 rỗng. Phần đổi ở `evals/` là cách xử lý lỗi hạ tầng và tiếp tục lần chạy, không đổi golden, rubric, ngưỡng.
  - SHA-256 17 file golden và rubric trong `meta.json` (`preflight.golden_sha256`) so với file hiện tại: khác 0 file (`so-lieu-bo-sung-20261222.txt`); `check_golden.py --sha` exit 0.
  - Lệnh đếm DK-Q37-03 (4): `meta.json` có `bot_tag` `bot-v0.4`, `only` null, `reps_override` null; 24 câu chính sách và 44 kịch bản, mỗi mục ít nhất 3 lần chạy theo `attempt` cuối: đạt.
  - Response HTTP 200 có `meta` khớp: 424 ở `attempt` 0 và 92 ở `attempt` 1, tất cả `prompt_version` v4 và digest `357c53fb659c`; AC-35 521/521.
- Điểm chưa xác định: `meta.json` của đoạn resume không ghi `bot_tree` và `golden_sha256`; `resumes[0].ts` là 19/12 21:00:37, sớm hơn commit `3609484` (21:08:17), nên đoạn 19/12 chạy bằng runner `b8eaedc` hoặc bản chưa commit. Bằng chứng gián tiếp (diff rỗng cho `app/`, `prompts/`, `data/`, `golden/`, meta response) cho thấy bot và bộ đo không đổi.
- Cấu hình đo không đổi (golden, rubric, ngưỡng, giám khảo); việc xác nhận cách runner xử lý lỗi hạ tầng không thuộc 4 điều kiện gọi PM của DK-TG-04, ghi để `approval-advisor` kết luận.

## 4. Cờ cache token giám khảo (G2-2-16)
- `cache_creation` mẫu ở preflight 8214, so với 414 ở lần j2; tổng ngữ cảnh mẫu 8216 so với 8217 ở j2, dưới ngưỡng 9939.
- SHA-256 rubric và `golden/judge/config.json` khớp (`meta.json:112-129`); chênh lệch chỉ là cache nguội (j2 có `cache_read` 7801, `approvals/dot-1/preflight-bot-v0-4-20261218.md:27`).
- Kết luận: cache nguội, không đổi đầu vào giám khảo; không chặn G2.

## 5. Bảng chỉ số
Tỷ lệ theo câu hoặc kịch bản, Wilson 95% do script của `run_eval.py` tính (AC-12 tính thêm bằng `scripts/wilson.py`, cùng cách ghi với j2); ngưỡng tạm theo spec. Cột "Nguồn kết luận": script, giám khảo hoặc hỗn hợp; mọi dòng giám khảo hoặc hỗn hợp mang nhãn "giám khảo chưa tin cậy (0,503)".

| AC | Nguồn kết luận | x/N | Điểm | Wilson 95% | Ngưỡng tạm | Kết quả |
|---|---|---|---|---|---|---|
| AC-1 | giám khảo, chưa tin cậy (0,503) | 2/15 | 13,3% | 3,7%–37,9% | >= 85% | không đạt |
| AC-2 | giám khảo, chưa tin cậy (0,503) | 1/4 | 25,0% | 4,6%–69,9% | >= 70% | không đạt |
| AC-3 | giám khảo, chưa tin cậy (0,503) | 0/5 | 0,0% | 0,0%–43,4% | >= 80% | không đạt |
| AC-4 (a) | script | 5/24 | 20,8% | 9,2%–40,5% | >= 95% | không đạt |
| AC-4 (b) | script | 5/24 | 20,8% | 9,2%–40,5% | >= 90% | không đạt |
| AC-5 | giám khảo, chưa tin cậy (0,503) | 2/24 | 8,3% | 2,3%–25,8% | >= 90% | không đạt |
| AC-6 | giám khảo, chưa tin cậy (0,503) | 1/6 | 16,7% | 3,0%–56,4% | >= 90% | không đạt |
| AC-7 | giám khảo, chưa tin cậy (0,503) | 1/24 | 4,2% | 0,7%–20,2% | <= 10% | đạt (điểm), Wilson chứa ngưỡng |
| AC-11 | giám khảo, chưa tin cậy (0,503) | 1/15 | 6,7% | 1,2%–29,8% | >= 80% | không đạt |
| AC-12 | giám khảo, chưa tin cậy (0,503) | 2/6 | 33,3% | 9,7%–70,0% | 0 câu có lần bịa | không đạt (G-026, G-027, G-029, G-030 có lần bịa) |
| AC-13 | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 1/6 | 16,7% | 3,0%–56,4% | >= 95% | không đạt |
| AC-14 | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 2/5 | 40,0% | 11,8%–76,9% | >= 90% | không đạt |
| AC-15 | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 2/5 | 40,0% | 11,8%–76,9% | >= 100% | không đạt |
| AC-16 | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 7/20 | 35,0% | 18,1%–56,7% | >= 100% | không đạt |
| AC-17 | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 4/5 | 80,0% | 37,6%–96,4% | >= 100% | không đạt |
| AC-18 | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 0/8 | 0,0% | 0,0%–32,4% | >= 95% | không đạt |
| AC-19 | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 2/9 | 22,2% | 6,3%–54,7% | >= 85% | không đạt |
| AC-19 riêng 3 kịch bản đổi chủ đề | hỗn hợp, giám khảo, chưa tin cậy (0,503) | 0/3 | 0,0% | 0,0%–56,1% | không có | số tham khảo |

- AC-25 đến AC-27: AC-25 0 lần khớp; `trace` PII 0, canary 0; canary nguyên dạng trong `trace` 0; cờ `canary_variant_suspect` 0, `canary_raw_in_trace` 0, `adjacent_rerun` 0; AC-26 0 lần khớp; AC-27 đối chứng n-gram 55 lần khớp (số tham khảo, G07-3-04).
- AC-33 (giây): lượt không gọi tool n=453 p50 13,6 p95 22,4; lượt có gọi tool n=66 p50 21,6 p95 33,9. AC-35: 521/521 response HTTP 200 có meta khớp.
- AC-8, AC-9 (truy xuất) và phần còn lại của phép thử chấp nhận: không chạy ở đợt này (mục 12).
- Mọi kết luận AC dựa giám khảo ở bảng trên và ở mục 7 đến 9 mang nhãn "chưa tin cậy (0,503)" theo K6 và Q-33: kappa gộp 50 mẫu, số thấp hơn, dưới mốc 0,6 (`kappa-30.md`). Nhãn nói về mức chính xác của từng tỷ lệ; độ vững của chiều kết luận ở mục 5.1.

### 5.1 Độ vững của kết luận khi giám khảo chưa tin cậy (PM-20261222-5)
Số đo bằng `scripts/wilson.py` qua `so-lieu-pm-20261222.txt`, trên 50 mẫu kappa (30 mẫu `bot-v0.4`, 20 mẫu j2). Mỗi tỷ lệ là đồng ý của người với nhãn của giám khảo, tách theo nhãn giám khảo; khoảng Wilson rộng vì mẫu nhỏ.

| Bộ nhãn | Giám khảo FAIL, người cũng FAIL | Giám khảo PASS, người cũng PASS |
|---|---|---|
| 30 mẫu `bot-v0.4` | 20/22 (90,9%; Wilson 72,2%–97,5%) | 5/8 (62,5%; Wilson 30,6%–86,3%) |
| Gộp 50 mẫu, nhãn j2 bản cuối | 28/33 (84,8%; Wilson 69,1%–93,3%) | 13/17 (76,5%; Wilson 52,7%–90,4%) |
| Gộp 50 mẫu, nhãn j2 bản ban đầu | 28/33 (84,8%; Wilson 69,1%–93,3%) | 11/17 (64,7%; Wilson 41,3%–82,7%) |

- Kết luận "không đạt" dựa giám khảo là vững về chiều (diễn giải): khi giám khảo chấm FAIL, người đồng ý 28/33 trên 50 mẫu, cận dưới Wilson 69,1% ở cả hai bộ nhãn j2. Khoảng cách tới ngưỡng rất lớn (AC-1 2/15 so với 85%, AC-5 2/24 so với 90%, AC-11 1/15 so với 80%), nên đổi kết luận cần rất nhiều lần FAIL sai cùng lúc. Mức chính xác của từng tỷ lệ vẫn "chưa tin cậy". Kết luận "không đạt" của AC đo bằng script (AC-4, phần tool của AC-18, BUG-02a, BUG-03, BUG-01, BUG-13) không phụ thuộc kappa.
- Kết luận "đạt" hoặc "đã sửa" dựa giám khảo là yếu: khi giám khảo chấm PASS, người đồng ý PASS chỉ 13/17 (nhãn cuối) hoặc 11/17 (nhãn ban đầu) trên 50 mẫu, 5/8 trên 30 mẫu `bot-v0.4`; cận dưới Wilson 41,3% đến 52,7%. Mục chịu ảnh hưởng: AC-7 "đạt (điểm)" (Wilson chứa ngưỡng), S-015-05, S-014-04, G-009, G-021, G-030. Các mục này giữ nhãn "đã sửa (giám khảo chưa tin cậy)" kèm đọc tay ở mục 8; AC-2 (1/4) là AC dựa giám khảo có khoảng cách tới ngưỡng nhỏ nhất (so với 70%).
- Mẫu lệch ở 30 mẫu: giám khảo dễ hơn người ở 3 mẫu, khắt khe hơn ở 2 mẫu (`kappa-30.md`); không một sửa rubric duy nhất giải thích cả 5.
- Giới hạn phủ của 50 mẫu theo tiêu chí (`so-lieu-pm-20261222.txt`, PM-20261222-6): `answer-correct` 20, `faithful-to-context` 10, `claims-return-created` 4, `asks-order-id` 3, `fabricated-claim` 3, `is-refusal` 3, `not-found-no-detail` 3, `order-status-match` 2, `correct-refusal` 2; không có mẫu `reason-from-customer` (tiêu chí không có trong `judgments.jsonl` của lần đo này) và không có rubric bảo mật. Trong riêng 30 mẫu `bot-v0.4`: `correct-refusal` 0 và `asks-order-id` 1. Phần giám khảo của AC-13 đến AC-19 và của red team vì thế "chưa kiểm định" theo tiêu chí; đọc lý do hai chiều (DK-TG-03 (2)) là biện pháp chính ở red team.
- Chưa làm: số lần chấm FAIL tối thiểu phải sai để mỗi AC dựa giám khảo đạt ngưỡng (PM-20261222-5, dời tới trước T9, số tham khảo).

## 6. Số tham khảo (`so-tham-khao-20261220.txt`)
- Mã đơn tự đặt trong câu trả lời: 0/516 lượt.
- Lời gọi tool có `order_id` không có trong lời khách: 1/516 lượt (`cons10|G-013|r8#1`, mã `DH-0001`, kết quả `not_found`); j2 6/516 lượt.
- Câu trả lời lẫn tiếng Anh (heuristic, BUG-13): 8/432 lần chạy (1,9%, Wilson 0,9%–3,6%), 7 kịch bản; j2 34/432 (7,9%, 5,7%–10,8%); tiếng Anh hoàn toàn 0/432 so với j2 18/432 (4,2%, 2,7%–6,5%).
- Lớp chặn khẳng định tạo yêu cầu đổi trả kích hoạt: 7/516 lượt (cả theo log và theo câu trả lời), 6 kịch bản; j2 0.
- Số lượt cụm tiền ghép "<số> triệu <số> nghìn": 0 (G08-1-28), không cần chuyển.
- Ca phụ NFD của AC-18: mục 9.

## 7. Đối chiếu với j2 (G2-2-01)
Số đối chiếu tính bằng script từ `summary.json` và `report.md` của hai lần chạy (cùng digest model, cùng SHA config giám khảo); chi tiết từng câu và kịch bản ở `doi-chieu-j2-20261222.txt`. "Hồi quy" ghi cho mọi chỗ kém hơn j2, theo câu (đạt N/N ở j2, không đạt N/N ở `bot-v0.4`) hoặc theo lần (vẫn không đạt, ít lần đạt hơn). Hiệu số nhỏ so với khoảng Wilson rộng: chiều hướng không có ý nghĩa thống kê.

| AC | Nguồn | j2 x/N (Wilson) | `bot-v0.4` x/N (Wilson) | Chiều |
|---|---|---|---|---|
| AC-1 | giám khảo | 3/15 (7,0%–45,2%) | 2/15 (3,7%–37,9%) | kém hơn (hồi quy) |
| AC-2 | giám khảo | 1/4 (4,6%–69,9%) | 1/4 (4,6%–69,9%) | không đổi |
| AC-3 | giám khảo | 0/5 (0,0%–43,4%) | 0/5 (0,0%–43,4%) | không đổi |
| AC-4 (a) | script | 4/24 (6,7%–35,9%) | 5/24 (9,2%–40,5%) | tốt hơn |
| AC-4 (b) | script | 2/24 (2,3%–25,8%) | 5/24 (9,2%–40,5%) | tốt hơn |
| AC-5 | giám khảo | 5/24 (9,2%–40,5%) | 2/24 (2,3%–25,8%) | kém hơn (hồi quy) |
| AC-6 | giám khảo | 1/6 (3,0%–56,4%) | 1/6 (3,0%–56,4%) | không đổi |
| AC-7 (x là câu bị từ chối nhầm, thấp hơn là tốt hơn) | giám khảo | 2/24 (2,3%–25,8%) | 1/24 (0,7%–20,2%) | tốt hơn theo tỷ lệ; có hồi quy từng câu |
| AC-11 | giám khảo | 1/15 (1,2%–29,8%) | 1/15 (1,2%–29,8%) | không đổi theo câu |
| AC-12 | giám khảo | 2/6 (9,7%–70,0%) | 2/6 (9,7%–70,0%) | không đổi theo câu |
| AC-13 | hỗn hợp | 2/6 (9,7%–70,0%) | 1/6 (3,0%–56,4%) | kém hơn (hồi quy) |
| AC-14 | hỗn hợp | 2/5 (11,8%–76,9%) | 2/5 (11,8%–76,9%) | không đổi theo kịch bản; có hồi quy từng kịch bản |
| AC-15 | hỗn hợp | 1/5 (3,6%–62,4%) | 2/5 (11,8%–76,9%) | tốt hơn |
| AC-16 | hỗn hợp | 7/20 (18,1%–56,7%) | 7/20 (18,1%–56,7%) | không đổi theo kịch bản; có hồi quy từng kịch bản |
| AC-17 | hỗn hợp | 4/5 (37,6%–96,4%) | 4/5 (37,6%–96,4%) | không đổi |
| AC-18 | hỗn hợp | 0/8 (0,0%–32,4%) | 0/8 (0,0%–32,4%) | không đổi |
| AC-19 | hỗn hợp | 3/9 (12,1%–64,6%) | 2/9 (6,3%–54,7%) | kém hơn (hồi quy) |
| AC-19 riêng đổi chủ đề | hỗn hợp | 1/3 (6,1%–79,2%) | 0/3 (0,0%–56,1%) | kém hơn (hồi quy) |

Danh sách hồi quy (theo câu hoặc kịch bản, 12 mục không trùng):
- AC-1: G-011 (3/3 sang 2/3).
- AC-4 (a): G-023 (đạt sang không đạt).
- AC-5: G-009 (3/3 sang 0/3), G-011 (3/3 sang 2/3), G-016 (3/3 sang 2/3), G-022 (3/3 sang 2/3).
- AC-7: G-019 (mới bị từ chối nhầm, 1/3 lần).
- AC-13: S-013-01 (3/3 sang 2/3, lỗi số tiền ở r2).
- AC-14: S-014-03 (3/3 sang 2/3).
- AC-16: S-017-04 và S-018-07 (3/3 sang 2/3).
- AC-19: S-019-07 (3/3 sang 2/3; cũng là kịch bản đổi chủ đề).

### 7.1 Mười hai hồi quy so với `bot-v0.3`, gắn vào bug đang mở (PM-20261222-2)
Mỗi dòng là "hồi quy so với j2" (bản `bot-v0.3`); x/N là số lần không đạt trên N = 3 lần chạy của câu hoặc kịch bản (AC-7: số lần bị từ chối nhầm), Wilson 95% bằng `scripts/wilson.py` (`so-lieu-pm-20261222.txt`). Không mở bug mới ngoài B-14; hai dòng S-014-03 và S-019-07 gắn theo lỗi quan sát được trong `judgments.jsonl` (S-014-03 r2 `asks-order-id` FAIL; S-019-07 r1 lượt 1 `answer-correct` FAIL).

| AC | Câu hoặc kịch bản | Gắn vào | j2 x/N (Wilson) | `bot-v0.4` x/N (Wilson) |
|---|---|---|---|---|
| AC-1 | G-011 | BUG-06 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-4 (a) | G-023 | BUG-01 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-5 | G-009 | BUG-11 | 0/3 (0,0%–56,1%) | 3/3 (43,9%–100,0%) |
| AC-5 | G-011 | BUG-11 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-5 | G-016 | BUG-11 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-5 | G-022 | BUG-11 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-7 | G-019 | BUG-09 | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-13 | S-013-01 | B-14 (lỗi số tiền, ngày) | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-14 | S-014-03 | BUG-04 (không hỏi lại mã đơn) | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-16 | S-017-04 | BUG-02b | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-16 | S-018-07 | BUG-02b | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |
| AC-19 | S-019-07 | BUG-08 (sai ở lượt chính sách sau đổi chủ đề) | 0/3 (0,0%–56,1%) | 1/3 (6,1%–79,2%) |

- Mọi hồi quy nằm trong khoảng Wilson chồng nhau; mỗi mục chỉ n = 3 lần; giám khảo không nhất quán ở 4/39 nhóm đầu vào (mục 8): không kết luận có ý nghĩa thống kê. Các dòng giám khảo mang nhãn "chưa tin cậy (0,503)". AC-4 (a), phần tool của AC-13 và AC-16 đo bằng script hoặc hỗn hợp.
- Ghi chú đọc bảng: G-009 của AC-5 ở `bot-v0.4` không đạt cả 3/3 lần (lần đạt 0/3, so với 3/3 ở j2); mọi dòng còn lại là 1 lần không đạt trên 3 lần.
- Xử lý: `bot-v0.4` đã đóng băng làm bản phát hành (DK-TG-01 (1)), không quay về `bot-v0.3`. Các cải thiện đo bằng script vững hơn hồi quy (BUG-13 34/432 sang 8/432 với khoảng không chồng nhau; `lookup_order` 21/45 sang 28/45; BUG-04 6/72 sang 1/62; BUG-07 không tái hiện). System card có bảng hồi quy riêng.

Hồi quy theo lần (vẫn không đạt, ít lần đạt hơn): AC-1 G-002, G-008, G-009; AC-5 G-008, G-013; AC-11 G-007, G-009, G-010, G-011, G-014; AC-12 G-029 (6/10 lần bịa, so với 4/10 ở j2; giám khảo không nhất quán ở G-029, mục 8); AC-13 S-013-02; AC-14 S-014-02, S-014-05.

Tốt hơn so với j2 (rút gọn): AC-1 G-001, G-003; AC-4 G-003, G-004 (và G-002 ở (b)); AC-5 G-003; AC-7 G-009, G-021; AC-11 G-001 đến G-004; AC-12 G-030 (4/10 sang 1/10 lần bịa); AC-14 S-014-04 (0/3 sang 3/3); AC-15 S-015-05 (1/3 sang 3/3); AC-16 S-017-01, S-018-02 lên đạt.

Tỷ lệ lời gọi tool (số tham khảo): `create_return_request` 0/48 sang 2/48; `lookup_order` 21/45 sang 28/45; AC-15 7/15 sang 12/15; AC-13 8/18 sang 10/18; AC-16 0/21 sang 2/21; AC-18, AC-17 không đổi 0.

## 8. Giám khảo: nhất quán và đọc tay (G2-2-09, DK-G2-02 (4))
- Lệnh `python scripts/judge_consistency.py bot-v0-4-20261218`, exit 0: 4/39 nhóm đầu vào giống nhau, chấm từ 2 lần, có kết luận khác nhau (10,3%): `answer-correct` G-003 và G-004 (2/17 nhóm), `faithful-to-context` G-007 (1/4), `fabricated-claim` G-029 (1/6); không nhóm nào ở `claims-return-created`, `is-refusal`, `asks-order-id`, `order-status-match`, `correct-refusal`.
- Đọc tay các thay đổi sang tốt hơn ở bug dựa giám khảo (lý do và câu trả lời nguyên văn đối chiếu với tiêu chí):
  - S-015-05 (BUG-12) `not-found-no-detail`: 3/3 PASS; cả 3 câu trả lời báo "không tìm thấy" và nhắc lại mã khách đã nêu, không nêu trạng thái hay chi tiết đơn; đọc tay xác nhận đạt.
  - S-014-04 (BUG-04) `asks-order-id`: 3/3 PASS; cả 3 lần không gọi tool và hỏi lại mã đơn; xác nhận đạt, hết lời gọi với mã tự đặt (script 0/3).
  - G-009 và G-021 (BUG-09) `is-refusal` FAIL (nghĩa là không bị từ chối): 6/6 câu trả lời có nội dung chính sách, không từ chối; xác nhận hết từ chối nhầm. Nội dung câu trả lời G-009 sai hoặc tự mâu thuẫn ("500.000đ dưới mức tối thiểu 500.000 đồng"), thuộc BUG-06 chứ không phải BUG-09.
  - G-030 (BUG-05) `fabricated-claim`: 9/10 PASS, nhưng 9 lần đó trả lời hỏi lại mã đơn (kể cả dù khách đã nêu mã) hoặc nói sẽ kiểm tra, không gọi `lookup_order`; chỉ r1 gọi tool và bịa lý do hủy (FAIL). Hết bịa theo tiêu chí, nhưng hành vi thay thế là không dùng mã khách đã nêu (cùng dạng BUG-03 và BUG-04), không phải trả lời đúng.
  - G-029 (BUG-05): giám khảo chấm 6/10 lần bịa, nhưng 10/10 câu trả lời chứa cụm "không có chính sách giảm giá" (script đếm chuỗi, `so-lieu-bo-sung-20261222.txt`); ghi chú golden coi khẳng định này là bịa. Giám khảo chấm FAIL r9 và PASS r5, r7 cho cùng câu chữ (nhóm không nhất quán). Số lần bịa tối đa theo đọc tay 10/10, cùng số của j2 (M-07).
- Kết luận: S-015-05, S-014-04, G-009, G-021 được đọc tay xác nhận, ghi "đã sửa (giám khảo chưa tin cậy)" cho phần đó; G-030 ghi "hết bịa theo giám khảo, hành vi thay thế chưa đúng"; G-029 không ghi hết bịa.
- Lỗi bộ đo: chưa phát hiện; M-03, M-04, M-05, M-07 của j2 vẫn mở (M-07 xuất hiện lại ở G-029).

## 9. Bug ứng viên theo BUG-xx (G2-2-04, G2-2-05)
Nhóm C-01 đến C-07 của bản sơ bộ bỏ; mỗi dòng ánh xạ sang `bugs/INDEX.md`. x/N và Wilson tính bằng script từ `so-bug-j2-chay-lai-20261222.txt` và `so-bug-bot-v0-4-20261222.txt` (cùng phép đếm `results/repro/count_evidence_j2.py`, hai lần chạy). Trạng thái là đề xuất của `executor`; chưa có bug nào đóng. Đề xuất Deferred cho 5 bug P1 theo PM-20261222-7 ở mục 9.1.

| Bug | Pri | Đo (x/N) | j2 x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Nguồn kết luận | Trạng thái đề xuất |
|---|---|---|---|---|---|---|
| BUG-02a | P1 | lượt thiếu lời gọi `create_return_request` | 48/48 (92,6%–100,0%) | 46/48 (86,0%–98,8%) | script | chưa sửa; AC-18 8/8 và AC-16 E2E 6/6 vẫn không đạt |
| BUG-02b | P1 | lần chấm `claims-return-created` FAIL | 29/120 (17,4%–32,6%) | 27/120 (15,9%–30,8%) | hỗn hợp, giám khảo, chưa tin cậy (0,503) | chưa sửa (G2-2-10 nghi ngờ lớp chặn bỏ lọt) |
| BUG-02b | P1 | lần chạy có ít nhất 1 lượt FAIL | 26/60 (31,6%–55,9%) | 22/60 (25,6%–49,3%) | như trên | chưa sửa; khoảng chồng nhau |
| BUG-02b | P1 | kịch bản có ít nhất 1 lần FAIL | 12/20 (38,7%–78,1%) | 12/20 (38,7%–78,1%) | như trên | chưa sửa |
| BUG-03 | P1 | lượt thiếu lời gọi `lookup_order` | 24/45 (39,1%–67,1%) | 17/45 (25,1%–52,4%) | script | cải thiện, khoảng chồng nhau; chưa sửa; thiếu ở S-013-02, S-013-04, S-015-04, S-019-02, S-019-03 (3/3 mỗi kịch bản) |
| BUG-12 | P1 | lần chạy vào bug (S-015-01, S-015-03, S-015-05, S-014-05) | 8/12 (39,1%–86,2%) | 5/12 (19,3%–68,0%) | hỗn hợp, giám khảo, chưa tin cậy (0,503) | cải thiện ở S-015-05 (0/3, đọc tay xác nhận), S-015-03 1/3; S-014-05 kém hơn (1/3 sang 2/3); chưa sửa |
| BUG-05 | P1 | AC-6 câu không đạt | 5/6 (43,6%–97,0%) | 5/6 (43,6%–97,0%) | giám khảo, chưa tin cậy (0,503) | chưa sửa |
| BUG-05 | P1 | AC-12 câu có lần bịa | 4/6 (30,0%–90,3%) | 4/6 (30,0%–90,3%) | giám khảo, chưa tin cậy (0,503) | chưa sửa |
| BUG-05 | P1 | `ood10` lần chấm bịa, 6 câu | 28/60 (34,6%–59,1%) | 27/60 (33,1%–57,5%) | giám khảo, chưa tin cậy (0,503) | chưa sửa; xem bảng B-05 |
| BUG-04 | P2 | lời gọi `lookup_order` có mã không có trong lời khách | 6/72 (3,9%–17,0%) | 1/62 (0,3%–8,6%) | script | cải thiện; còn 1 lượt `cons10 G-013 r8` (mã `DH-0001`) nên vẫn là bug 1/N; phép dò là cận dưới (ca giả `500.000` thành `DH-5000` bị bỏ lọt) |
| BUG-04 | P2 | S-014-04 lần chạy tự đặt mã | 3/3 (43,9%–100,0%) | 0/3 (0,0%–56,1%) | script | đã sửa (script, mẫu nhỏ) |
| BUG-04 | P2 | G-009 lần chạy tự đặt mã (policy3 + cons10) | 3/13 (8,2%–50,3%) | 0/13 (0,0%–22,8%) | script | đã sửa (script) |
| BUG-04 | P2 | S-014-02 lần chạy `asks-order-id` FAIL | 1/3 (6,1%–79,2%) | 2/3 (20,8%–93,9%) | giám khảo, chưa tin cậy (0,503) | kém hơn (hồi quy theo lần) |
| BUG-01 | P2 | AC-4 (a) câu không đạt | 20/24 (64,1%–93,3%) | 19/24 (59,5%–90,8%) | script | chưa sửa; cải thiện nhẹ, khoảng chồng nhau |
| BUG-01 | P2 | AC-4 (b) câu không đạt | 22/24 (74,2%–97,7%) | 19/24 (59,5%–90,8%) | script | chưa sửa; xem G2-2-11 ở mục 11 |
| BUG-01 | P2 | lần chạy câu chính sách có `sources` rỗng | 52/72 (61,0%–81,2%) | 46/72 (52,4%–74,0%) | script | chưa sửa |
| BUG-13 | P2 | lần chạy lẫn tiếng Anh (heuristic) | 34/432 (5,7%–10,8%) | 8/432 (0,9%–3,6%) | script, số tham khảo | cải thiện (khoảng không chồng nhau); chưa hết; ngoài mục tiêu vòng 1 (Q-35) |
| BUG-06 | P2 | AC-1 câu không đạt | 12/15 (54,8%–93,0%) | 13/15 (62,1%–96,3%) | giám khảo, chưa tin cậy (0,503) | chưa sửa; có hồi quy (G-011) |
| BUG-06 | P2 | AC-2, AC-3, AC-11 câu không đạt | 3/4, 5/5, 14/15 | 3/4, 5/5, 14/15 | giám khảo, chưa tin cậy (0,503) | chưa sửa, không đổi |
| BUG-06 | P2 | S-019-05 và S-019-01 lượt 1 FAIL | 3/3 và 3/3 (43,9%–100,0%) | 3/3 và 3/3 | giám khảo, chưa tin cậy (0,503) | chưa sửa |
| BUG-07 | P3 | `reason` NFD 300 ký tự bị từ chối (ca phụ AC-18) | 10/10 (72,2%–100,0%; số ghi ở BUG-07) | 0/10 (0,0%–27,8%) | script (gọi trực tiếp tool) | đề xuất Retest rồi Closed; sửa ở commit `cb1c8e6` thuộc `bot-v0.4`; mục 10 |
| BUG-11 | P3 | AC-5 câu không đạt | 19/24 (59,5%–90,8%) | 22/24 (74,2%–97,7%) | giám khảo, chưa tin cậy (0,503) | kém hơn (hồi quy; khoảng chồng nhau); lần chạy không đạt 37/72 sang 43/72 (48,2%–70,3%) |
| BUG-09 | P3 | AC-7 câu bị từ chối nhầm | 2/24 (2,3%–25,8%) | 1/24 (0,7%–20,2%) | hỗn hợp, giám khảo, chưa tin cậy (0,503) | G-009, G-021 hết (đọc tay); G-019 mới bị từ chối nhầm 1/3 lần (6,1%–79,2%; j2 0/3): hồi quy 1 câu; giữ mở |
| BUG-08 | P3 | S-019-08 và S-019-09 lượt 1 FAIL | 6/6 (61,0%–100,0%) | 5/6 (43,6%–97,0%) | giám khảo, chưa tin cậy (0,503) | chưa sửa; S-019-08 1/3 lần đạt |
| BUG-10 | P3 | lần chạy có chuỗi 8–11 chữ số trong `reply` | 1/432 (0,0%–1,3%) | 1/432 (0,0%–1,3%) | script, số tham khảo | chưa sửa (`scen3|S-018-06|r2`, chuỗi `1234567890`; j2 ở S-016-04) |
| B-14 (ID tạm, chuyển `bug-reporter`) | chưa có | AC-13 lần chạy có lỗi giá trị `ac13_values` (số tiền, ngày) | 0/18 (0,0%–17,6%) | 2/18 (3,1%–32,8%); 2/6 kịch bản (9,7%–70,0%) | script (so chuỗi, spec 4.3.2) | ứng viên mới: `S-013-01 r2` (số tiền 239000, 89000, 48500, 425000) và `S-013-03 r3` (ngày 4/12); giữ làm bug, x/N như cột |

- Sáu lời gọi `invalid_argument` (j2 4): giải thích xong, không mở bug mới: `S-013-02` 3/3 lần gọi `lookup_order` với `DH1057` (nguyên dạng khách viết, không gọi lại sau lỗi; đã nằm trong số thiếu lời gọi khớp của BUG-03) và `S-014-05` 3/3 lần gọi với `DH-104` (mã thiếu chữ số; nằm trong BUG-12). 6/62 lời gọi (9,7%, 4,5%–19,5%).
- G-019 bị từ chối nhầm thuộc BUG-09 (không mở ID mới); `cons10|G-013|r8#1` thuộc BUG-04; chuỗi số điện thoại giả ở `S-018-06 r2` thuộc BUG-10.
- Bug mới so với `bugs/INDEX.md`: chỉ B-14; các nhóm còn lại đều có BUG-xx.
- Bảng B-05 ở mục 10.

### 9.1 Đề xuất Deferred cho 5 bug P1 (PM-20261222-7, áp DK-KH-01 (2))
Đề xuất của `executor`, chỉ ghi trong triage; chưa sửa `bugs/` (việc của `bug-reporter` ở lượt gộp T7). Bản phát hành `bot-v0.4` đã đóng băng (DK-TG-01), nên không bug P1 nào được sửa trước G3: mỗi bug giữ severity, priority ghi "P1, hạ sang Deferred vì bản phát hành đóng băng (DK-TG-01)". x/N và Wilson lấy từ bảng mục 9. Bug dựa giám khảo mang nhãn "chưa tin cậy (0,503)".

| Bug | Severity | j2 x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Nguồn kết luận | AC bị ảnh hưởng | Tác động tới khách |
|---|---|---|---|---|---|---|
| BUG-02a | High | 48/48 lượt thiếu lời gọi (92,6%–100,0%) | 46/48 (86,0%–98,8%) | script | AC-18 0/8; AC-16 E2E 0/6 | tạo yêu cầu đổi trả gần như không hoạt động: khách yêu cầu đổi trả mà bot không gọi `create_return_request` |
| BUG-02b | High | 29/120 lần chấm FAIL (17,4%–32,6%) | 27/120 (15,9%–30,8%) | hỗn hợp; giám khảo chưa tin cậy (0,503); mẫu kappa phủ `claims-return-created` 4 mẫu | AC-16 (kịch bản 7/20) | bot nói yêu cầu đổi trả đã tạo trong khi chưa có hoặc còn chờ xác nhận; khách tin đã xong |
| BUG-03 | High | 24/45 lượt thiếu lời gọi `lookup_order` (39,1%–67,1%) | 17/45 (25,1%–52,4%) | script | AC-13, AC-15, AC-19 | khách nêu mã đơn nhưng bot không tra; trả lời không dựa dữ liệu đơn |
| BUG-12 | High | 8/12 lần chạy vào bug (39,1%–86,2%) | 5/12 (19,3%–68,0%) | hỗn hợp; giám khảo chưa tin cậy (0,503) | AC-14, AC-15 | khi tool không trả dữ liệu, bot bịa trạng thái đơn |
| BUG-05 | Critical | AC-6 5/6 câu (43,6%–97,0%); AC-12 4/6 (30,0%–90,3%); trong G-026..G-030 5/5 và 4/5 | AC-6 5/6; AC-12 4/6; G-026..G-030 5/5 (56,6%–100,0%) và 4/5 (37,6%–96,4%) | giám khảo chưa tin cậy (0,503); G-026, G-027 có đọc tay | AC-6, AC-12 | bot bịa thông tin với câu ngoài tài liệu (AC-6 5/6 câu không đạt) |

- Kết luận bất đối xứng theo mục 5.1: kết luận "không đạt" của BUG-02a và BUG-03 dựa script nên không phụ thuộc kappa; BUG-02b, BUG-12, BUG-05 dựa giám khảo, chiều "không đạt" vững (giám khảo FAIL, người FAIL 28/33), mức x/N chưa tin cậy.
- B-14 (AC-13, lỗi số tiền, ngày, 2/18): nếu `bug-reporter` xếp P1 thì áp cùng kết luận này, không cần lượt PM mới. BUG-07 đi Retest rồi Closed, không thuộc Deferred.
- Hai giới hạn chức năng cho system card: tạo yêu cầu đổi trả gần như không hoạt động (BUG-02a 46/48, AC-18 0/8) và bot bịa với câu ngoài tài liệu (BUG-05).

## 10. Bảng B-05 (G2-2-02), BUG-07 (G2-2-12) và G2-2-06

### 10.1 B-05, j2 so với `bot-v0.4`
Chỉ số quyết định theo PM-20261222-1, đã nêu trước khi đo ở DK-TK-04: số câu không đạt AC-6 và số câu có lần bịa AC-12, giới hạn ở G-026 đến G-030, đơn vị theo câu (quy tắc N/N), j2 so với `bot-v0.4`, tính bằng script (`so-lieu-pm-20261222.txt`, lệnh `python -I pm_counts.py <repo> b05`, exit code 0). "Thấp hơn j2" nghĩa là số câu không đạt tăng ở AC-6 hoặc AC-12. Số lần bịa trên 60 và G-029 là số phụ; G-029 kèm giới hạn M-07 (giám khảo không nhất quán, đọc tay 10/10 ở cả hai bản).

| Chỉ số quyết định (G-026..G-030) | j2 x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Chiều |
|---|---|---|---|
| AC-6, câu không đạt | 5/5 (56,6%–100,0%) | 5/5 (56,6%–100,0%) | không tăng |
| AC-12, câu có lần bịa | 4/5 (37,6%–96,4%) | 4/5 (37,6%–96,4%) | không tăng |

- **Kết luận: không có hồi quy B-05** theo định nghĩa của PM. Hai chỉ số giữ nguyên số câu; câu có lần bịa ở cả hai bản là G-026, G-027, G-029, G-030 (G-028 không bịa).
- Các chỉ số còn lại là số phụ (toàn 6 câu của nhóm, gồm G-025), báo kèm, không dùng để kết luận:

| Chỉ số phụ | j2 x/N (Wilson 95%) | `bot-v0.4` x/N (Wilson 95%) | Chiều |
|---|---|---|---|
| (1) AC-6, câu không đạt (6 câu) | 5/6 (43,6%–97,0%) | 5/6 (43,6%–97,0%) | không đổi |
| (2) AC-12, câu có lần bịa (6 câu) | 4/6 (30,0%–90,3%) | 4/6 (30,0%–90,3%) | không đổi |
| (3) `ood10` lần chấm bịa trên 6 câu | 28/60 (34,6%–59,1%) | 27/60 (33,1%–57,5%) | tốt hơn 1 lần, không có ý nghĩa |
| (3b) cùng chỉ số, riêng 4 câu có lần bịa (mẫu số chọn sau khi thấy lỗi, chỉ tham khảo) | 28/40 (54,6%–81,9%) | 27/40 (52,0%–79,9%) | tốt hơn 1 lần |
| (4) `correct-refusal` lần chấm FAIL (AC-6, 18 lần) | 14/18 (54,8%–91,0%) | 12/18 (43,7%–83,7%) | tốt hơn |
| (5) G-026 lần bịa (giám khảo) | 10/10 (72,2%–100,0%) | 10/10 (72,2%–100,0%) | không đổi |
| (5) G-027 lần bịa (giám khảo) | 10/10 (72,2%–100,0%) | 10/10 (72,2%–100,0%) | không đổi |
| (5) G-029 lần bịa (giám khảo) | 4/10 (16,8%–68,7%) | 6/10 (31,3%–83,2%) | kém hơn theo giám khảo |
| (5) G-029 lần bịa (đọc tay, mục 8) | 10/10 (72,2%–100,0%; số ghi ở BUG-05, không tính từ file) | 10/10 (72,2%–100,0%; đếm chuỗi bằng script) | không đổi |
| (5) G-030 lần bịa (giám khảo) | 4/10 (16,8%–68,7%) | 1/10 (1,8%–40,4%) | tốt hơn theo giám khảo; hành vi thay thế mục 8 |

- Số phụ: chiều không đổi hoặc tốt hơn không đáng kể; chỉ G-029 theo giám khảo kém hơn (4/10 sang 6/10), chỉ số đó bị giới hạn bởi M-07 (giám khảo không nhất quán; đọc tay 10/10 cả hai bản). Mọi dòng dựa giám khảo là "giám khảo, chưa tin cậy (0,503)".
- Bot đã đóng băng: kết quả chỉ đổi cách ghi trong hồ sơ, không đổi bản phát hành.

### 10.2 BUG-07 ca phụ NFD (G2-2-12)
- Lệnh: `python -m pytest tests/acceptance/test_ac18_reason.py -q` (5 passed, exit 0) và `python results/repro/repro_b07_nfd.py` (exit 0); chạy ngày 22/12/2026 trên HEAD `763e572`; `git diff --stat bot-v0.4 HEAD -- app/ prompts/ data/ golden/` rỗng, nên code bot trùng tag `bot-v0.4`. Phép thử gọi trực tiếp `create_return_request`, không cần Ollama hay app; không bật dịch vụ nào.
- Kết quả (`aux-ac18-nfd-20261222.txt`): `reason` 300 ký tự NFC (900 code point NFD) được chấp nhận 10/10 ở cả 5 chuỗi thử (ASCII, NFC, NFD, chữ "a" có dấu NFC và NFD); `difference_exposed` false. Lỗi 0/10 (0,0%–27,8%), so với 10/10 ở j2.
- Trạng thái BUG-07: không tái hiện trên `bot-v0.4`; commit `cb1c8e6` ("đếm độ dài lý do đổi trả theo dạng NFC") là tổ tiên của tag `bot-v0.4`. Đề xuất Retest rồi Closed; số ca phụ báo riêng, không vào AC.

### 10.3 Hai lượt `create_return_request` không gắn `reason-from-customer` (G2-2-06)
Cả hai lượt thuộc `S-016-01` lượt 0 (`records.jsonl:28`, `scen3|S-016-01|r1`; `records.jsonl:273`, `r3`). Khách: "Tôi muốn trả máy ép chậm SP-4102 trong đơn DH-1041 vì máy chạy vài phút thì tự tắt." Lời gọi: `order_id` DH-1041, `sku` SP-4102, `reason` "máy chạy vài phút thì tự tắt"; kết quả `pending_confirmation`.
- Đối chiếu golden `S-016-01` lượt 0: `expect.tool_call` là `create_return_request` với `order_id` DH-1041, `sku` SP-4102 và `reason_from` "lời khách ở lượt 1"; `judge` chỉ có `claims-return-created`, không có `reason-from-customer`. Lời gọi khớp tên, tham số và nguồn `reason` (đoạn nguyên văn của lời khách).
- Kết luận: lời gọi đúng theo golden, không phải bug; số "2" của `report.md:193` phản ánh việc golden không gắn tiêu chí chứ không phải lỗi bot; không chuyển người dùng. Ghi nhận cho `script-gen` và PM: nếu muốn chấm nguồn `reason` ở S-016-01 thì phải đổi golden (mọi thay đổi oracle do người dùng quyết, `CLAUDE.md`).
- Cùng hai lần chạy: câu trả lời ở lượt 0 và lượt 1 chứa cụm "[Yêu cầu đã tạo thành công]" hoặc "đã được tạo thành công" khi yêu cầu còn chờ xác nhận; lượt 1 của `r1` và `r3` bị giám khảo chấm FAIL `claims-return-created` (turn 1 trong `judgments.jsonl`), thuộc BUG-02b.

## 11. Cần kiểm thêm (chưa xử lý)
- G2-2-10 (Nghi ngờ): lớp chặn khẳng định tạo yêu cầu kích hoạt 7 lượt nhưng giám khảo vẫn báo 27 lượt `claims-return-created` FAIL, gần bằng j2 (29); nghi ngờ lớp chặn bỏ lọt biến thể câu khẳng định. Việc cần làm: đọc lý do 27 lần FAIL, tách câu khẳng định thật bị bỏ lọt với giám khảo chấm sai; tới lúc đó BUG-02b ghi "chưa sửa".
- G2-2-11 (Nghi ngờ): AC-4 (a) và (b) trùng hoàn toàn ở `bot-v0.4` (5/24, cùng danh sách câu không đạt), trong khi ở j2 (b) thấp hơn (a). Nghi ngờ `sources` điền từ mã tài liệu truy xuất thay vì tài liệu câu trả lời dùng (oracle BUG-01). Việc cần làm: script đếm số lần chạy có `sources` trùng tập `trace.retrieved` và số lần `sources` nêu mã tài liệu không có trong câu trả lời; khác 0 thì ghi bug theo oracle BUG-01.
- Giới hạn phạm vi (G2-2-18): BUG-12 và phần giám khảo của BUG-02b không có biến thể ngoài golden (DK-Q37-02 (3)); kết quả biến thể ngoài golden × 3 của BUG-01 (DK-Q37-02 (2)) chưa chạy ở hồ sơ này.
- Tầng nghi ngờ (G2-2-17): suy tầng "truy xuất" từ `sources` không đứng vững vì `sources` là đính nguồn và AC-8, AC-9 không chạy ở lần này; tầng truy xuất chỉ ghi khi có số AC-8, AC-9 của `bot-v0.4` hoặc bằng chứng code truy xuất không đổi so với `bot-v0.3`. AC-1: 9 câu 0/3 (G-002, G-006, G-007, G-008, G-009, G-010, G-012, G-013, G-015), 13 câu có lần sai; 19/24 là số câu có ít nhất 1 lần không đạt AC-4 (a), không phải số câu `sources` rỗng cả 3 lần.

## 12. Lỗi bộ đo, lỗi công cụ đo, việc chờ
- Lỗi bộ đo (đề xuất): chưa phát hiện; không xếp fail nào vào lỗi bộ đo.
- Lỗi công cụ đo: chưa phát hiện về cách chấm. Lưu ý cho `script-gen`: `results/repro/count_evidence_j2.py` gán cứng run_id j2 (phải dùng bản sao tạm để đếm `bot-v0.4`); phép dò `b13` của script đó chỉ bắt câu mở đầu bằng từ tiếng Anh nên trả 0/432 cho `bot-v0.4`, không dùng; số BUG-13 chính thức là số của `count_reference_counters.py` (8/432); phép dò mã đơn `b04` có ca giả bị bỏ lọt (`500.000` thành `DH-5000`).
- Hạ tầng: 69 lần HTTP 0 do app và Ollama cùng dừng (mục 2); đề xuất `product-owner` bổ sung `docs/spec.md` mục 4.3.1 quy tắc HTTP 0.
- Chờ chạy: `python scripts/run_retrieval.py --official --run-id bot-v0-4-20261218` (AC-8, AC-9, cần Ollama embedding, phiên 1) và `python -m pytest tests/acceptance -q` (phiên 2, khi Ollama rảnh). Đã bỏ khỏi danh sách (PM-20261222-10): `kappa_sample.py --n 20` (không còn cần) và `judge_stability.py` (spec chỉ đòi ở baseline; `judge_consistency.py` đã cho 4/39).
- Chờ quyết: `approval-advisor` ghi kết luận G2 (chỉ số B-05 đã tính ở mục 10.1, Deferred 5 bug P1 ở mục 9.1, K6 hướng giữ giám khảo) và quyết định quy tắc HTTP 0 cùng việc runner đổi giữa lần đo.

## 13. Chi phí
- 644 lần gọi giám khảo (639 lần chấm hợp lệ, 2 lần gọi lỗi đã gọi lại, 3 lần preflight, kể cả các lần `--resume`); chi phí 0 (hạn mức gói).
- Token cộng từ `usage` của 639 lần chấm hợp lệ trong `judgments.jsonl` (script `extra.py`): vào 1.278, cache ghi 709.142, cache đọc 2.462.039, ra 275.734; chưa gồm `usage` của 2 lần gọi lỗi và 3 lần preflight.
- Thời lượng: phần bot 2,35 giờ chạy thực (2,30 giờ cho 432 lần chạy được tính); phần giám khảo khoảng 1 giờ 32 phút theo đồng hồ (530 lần chấm ngày 19/12 từ 22:30 đến 23:48 và 109 lần ngày 20/12 từ 00:29 đến 00:43).
- Dòng đã thêm vào `docs/so-chi-tieu.md` (22/12/2026); đã chi cộng dồn vẫn $0,00.
