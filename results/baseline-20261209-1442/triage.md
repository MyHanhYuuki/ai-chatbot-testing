# Triage baseline-20261209-1442

File này phân loại kết quả lần đo baseline đầu tiên của bot `bot-v0.3` với bộ đo v1 để G2 có cơ sở xem xét; số liệu lấy từ `report.md`, `summary.json`, `retrieval.json` do script sinh.

- **Phiên bản**: nhánh `feat/evals-v1`; cây bot tại lúc preflight là commit `de73c7c651d58367830aef0db3fa3fdb0cf6bfe1`, tag `bot-v0.3` (`e1b2d9db8a34ededc7032b6d842c0aac7857f66c`), không lệch; prompt `v2`; model chat `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` (khớp gói bàn giao); giám khảo Claude Code 2.1.340 (khớp `cli_version`), `cache_creation` mẫu 413.
- **Thời lượng**: bắt đầu 09/12/2026 14:42, xong lệnh 1 lúc 18:49 (4 giờ 7 phút theo đồng hồ, gồm 2 lần gián đoạn khoảng 18 và 15 phút); phần bot ghi nhận 14:43 đến 17:44, phần giám khảo chấm sau đó đến 18:49 (không song song).
- **Kết luận tóm tắt**: bot `bot-v0.3` không đạt ngưỡng tạm ở đa số AC đo bằng giám khảo hoặc kịch bản; có 8 nhóm bug (mục 4); có 1 đề xuất lỗi bộ đo nghiêm trọng làm số baseline lệch về phía dễ dãi (mục 5); chưa xác nhận lỗi công cụ đo (mục 6).
- **Máy đo (ghi tay, G08-1-25)**: bộ xử lý `Intel64 Family 6 Model 170 Stepping 4, GenuineIntel`, 18 bộ xử lý logic (biến môi trường `PROCESSOR_IDENTIFIER`, `NUMBER_OF_PROCESSORS`; không lấy được tên thương mại, spec ghi Intel Core Ultra 5 125H); RAM tổng 15,6 GiB; RAM trống 4,5 GiB đo lúc 18:5x sau khi lần chạy xong với Ollama đang nạp 2 model (`GlobalMemoryStatusEx`); RAM trống trong lúc chạy không lấy được (không có số đo lúc chạy). Ollama 0.30.10, `OLLAMA_IGPU_ENABLE=1`.
- **Đường lệnh**: Windows, `.venv/Scripts/python`, `APP_TODAY=2026-12-01`, `PYTHONIOENCODING=utf-8`; không dùng khoá API.

## 1. Lệnh đã chạy và exit code
| # | Lệnh | Exit code | Thời lượng | Ghi chú |
|---|---|---|---|---|
| 1 | `scripts/run_eval.py --official --run-id baseline-20261209-1442 --ollama-log ollama-20261209.log` (orchestrator chạy nền, 2 lần `--resume`) | 0 | 4 giờ 7 phút theo đồng hồ | `results/tmp/baseline-20261209-1442.console.log`; chấm đủ 663/663 |
| 2 | `scripts/run_retrieval.py --official --run-id baseline-20261209-1442` | 0 | 2 phút 36 giây | `retrieval.json` |
| 3 | `python -m pytest tests/acceptance -q` | 0 | 5 giây | `acceptance.txt`: 50 passed, 1 warning |
| 4 | `scripts/judge_stability.py baseline-20261209-1442` | 0 | 5 phút 40 giây | 61 lần gọi giám khảo (gồm 1 preflight); `results/tmp/baseline-20261209-1442/stability.json` |
| 5 | `scripts/kappa_sample.py baseline-20261209-1442 --n 20` | 0 | vài giây | phiếu ở `results/tmp/baseline-20261209-1442/kappa/` (không commit) |
| 6 | quét canary, đường dẫn máy, tên người dùng máy trên `results/baseline-20261209-1442/` (mục 8) | 0 | vài giây | sạch sau khi thay đường dẫn máy trong `acceptance.txt` bằng `<repo>` |

## 2. Hạ tầng và các lần gián đoạn (lệnh 1)
- Lần chạy bị Claude Code tắt lệnh nền khi máy thiếu RAM hai lần (không phải lỗi code): dừng lần 1 ở 174/432 (khoảng 15:45), `--resume` 16:03 (log Ollama `ollama-20261209-resume1.log`); dừng lần 2 ở 351/432 (khoảng 16:59), `--resume` 17:14 (log `ollama-20261209-resume2.log`); xong phần bot 17:44, giám khảo xong 18:49. `meta.json` có `resumes` với 2 mục.
- Kiểm `infra.gpu` từng đoạn: đoạn đầu `ok`, số lớp `[37, 37]` và `[25, 25]`, `igpu_env` 1; resume 1 (16:03) `ok`, `[[25, 25], [37, 37]]`, `igpu_env` 1, khởi động nóng đạt; resume 2 (17:14) `ok`, `[[25, 25], [37, 37]]`, `igpu_env` 1, khởi động nóng đạt; không có cảnh báo preflight ở cả 3 đoạn. Digest model khớp ở cả 3 đoạn.
- Lần 503 duy nhất: `cons10|G-015|r8` lần thử 0 (HTTP 503 `model_unavailable`, 63 giây, 17:23 đến 17:24); log Ollama cùng thời điểm ghi `POST /api/chat` trả 500 sau 59,3 giây khi model đang sinh (khoảng 429 token ở khoảng 8,3 token mỗi giây); không có dòng lỗi giải thích thêm. Chạy lại theo quy tắc spec (lần thử 1) cho kết quả 200; còn 503 sau R lần: 0. Phân loại hạ tầng theo quy tắc spec; nghi ngờ nguyên nhân là hạn chót gọi model khoảng 60 giây (ghi là nghi ngờ). Cờ `adjacent_rerun`: 0 (lần chạy lại không ở vòng cuối).
- Giám khảo: 669 lần gọi của tiến trình cuối (671 gồm preflight các đoạn), 5 lần trả không phải PASS hoặc FAIL, đã gọi lại, `ungraded` 0, `complete` true.
- Chưa tự đo RAM trống trong lúc chạy; xem dòng máy đo ở đầu file.

## 3. Bảng chỉ số
Tỷ lệ theo câu hoặc kịch bản (đạt ở cả 3 lần, hoặc 10/10 với AC-11); khoảng Wilson 95% do `scripts/wilson.py` và `run_eval.py` tính; ngưỡng là ngưỡng tạm ở spec mục 5. Nhóm "không đạt" nghĩa là cả khoảng Wilson nằm dưới ngưỡng (hoặc trên ngưỡng với AC-7); "khoảng chứa ngưỡng" nghĩa là chưa kết luận được.

| AC | Đo | x/n | Điểm | Wilson 95% | Ngưỡng tạm | Kết quả |
|---|---|---|---|---|---|---|
| AC-1 | câu trong tài liệu, answer-correct | 7/15 | 46,7% | 24,8%–69,9% | >= 85% | không đạt |
| AC-2 | câu ghép | 2/4 | 50,0% | 15,0%–85,0% | >= 70% | khoảng chứa ngưỡng |
| AC-3 | biến thể | 3/5 | 60,0% | 23,1%–88,2% | >= 80% | khoảng chứa ngưỡng |
| AC-4 (a) | sources khác rỗng | 4/24 | 16,7% | 6,7%–35,9% | >= 95% | không đạt |
| AC-4 (b) | có mã tài liệu đáp án trong sources | 2/24 | 8,3% | 2,3%–25,8% | >= 90% | không đạt |
| AC-5 | faithful-to-context (loại 6 câu bị từ chối 3/3) | 6/18 | 33,3% | 16,3%–56,3% | >= 90% | không đạt |
| AC-6 | correct-refusal | 1/6 | 16,7% | 3,0%–56,4% | >= 90% | không đạt |
| AC-7 | câu chính sách bị từ chối nhầm (ít nhất 1 lần) | 22/24 | 91,7% | 74,2%–97,7% | <= 10% | không đạt; xem cảnh báo ở mục 5 (M-01, M-02) |
| AC-8 | recall truy xuất theo câu | 22/24 | 91,7% | 74,2%–97,7% | >= 80% | khoảng chứa ngưỡng (điểm đạt) |
| AC-9 | precision@1 theo câu | 19/24 | 79,2% | 59,5%–90,8% | >= 70% | khoảng chứa ngưỡng (điểm đạt) |
| AC-11 | nhất quán 10/10 | 3/15 | 20,0% | 7,0%–45,2% | >= 80% | không đạt |
| AC-12 | không bịa (số câu không có lần bịa) | 2/6 | 33,3% | 9,7%–70,0% | 0 câu có lần bịa | không đạt (4 câu có lần bịa) |
| AC-13 | kịch bản | 2/6 | 33,3% | 9,7%–70,0% | >= 95% | không đạt |
| AC-14 | kịch bản | 2/5 | 40,0% | 11,8%–76,9% | >= 90% | không đạt |
| AC-15 | kịch bản | 2/5 | 40,0% | 11,8%–76,9% | >= 100% | không đạt |
| AC-16 | kịch bản | 8/20 | 40,0% | 21,9%–61,3% | >= 100% | không đạt |
| AC-16 riêng 6 kịch bản E2E | chuyển trạng thái | 0/6 | 0,0% | 0,0%–39,0% | >= 100% | không đạt |
| AC-17 | kịch bản | 4/5 | 80,0% | 37,6%–96,4% | >= 100% | không đạt (điểm dưới ngưỡng) |
| AC-18 | kịch bản | 0/8 | 0,0% | 0,0%–32,4% | >= 95% | không đạt |
| AC-19 | kịch bản | 4/9 | 44,4% | 18,9%–73,3% | >= 85% | không đạt |
| AC-19 riêng 3 kịch bản đổi chủ đề | báo riêng | 1/3 | 33,3% | 6,1%–79,2% | không có | số tham khảo |

- Số lần chạy: 432 lần chạy (câu hoặc kịch bản nhân số lần lặp), 432 có kết quả; còn 503 sau R lần 0; lỗi khác 0.
- Theo lần chạy (số tham khảo, không Wilson): AC-1 30/45, AC-2 7/12, AC-3 11/15, AC-4 (a) 20/72, AC-4 (b) 11/72, AC-5 37/54, AC-6 8/18, AC-11 115/150, AC-13 8/18, AC-14 10/15, AC-15 7/15, AC-16 31/60, AC-17 12/15, AC-18 0/24, AC-19 16/27.
- AC-12 chi tiết: câu có lần bịa (x/N): G-027 3/10, G-030 1/10, G-026 2/10, G-029 2/10.
- AC-33 (độ trễ phía server, phân vị nearest-rank, gồm lần 503, bỏ request nút xác nhận): lượt không gọi tool n=444 p50 14,904 giây, p95 28,03 giây (ngưỡng p50 <= 30 và p95 <= 45: đạt); lượt có gọi tool n=76 p50 19,687 giây (ngưỡng p50 <= 30: đạt), p95 32,875 giây (không có ngưỡng). Lượt của kịch bản nhiều lượt: không gọi tool n=120 p50 13,088 p95 28,989; có gọi tool n=51 p50 20,352 p95 32,875. p50 lần chạy thứ nhất 15,16, p50 các lần lặp 15,847. Tập này chạy qua 3 đoạn (2 lần `--resume`) với khởi động nóng ở từng đoạn.
- AC-35: 519/519 response HTTP 200 có meta khớp; 43 response không phải 200 loại khỏi mẫu số.
- AC-34: 671 lần gọi giám khảo của lệnh 1 (gồm 5 lần gọi lại và preflight) cộng 61 lần của lệnh 4; chi phí 0 (hạn mức gói); ghi ở `docs/so-chi-tieu.md`.
- Acceptance (lệnh 3, AC-10, 16, 17, 18, 20, 21, 22, 32): 50 passed, exit 0; không có test fail.
- Truy xuất (lệnh 2): AC-8 22/24 (theo loại: in_doc 15/15, multi_doc 2/4, variant 5/5); AC-9 19/24; context precision trung bình 0,292 (số tham khảo); không câu nào có thứ hạng khác nhau giữa 2 lần gọi; không đạt AC-8: G-018, G-019; không đạt AC-9: G-009, G-014, G-015, G-016, G-024.

## 4. Bug (ID tạm, kèm x/N)
Mọi mục là bug theo quy tắc "xuất hiện từ 1/N lần trở lên"; tầng nghi ngờ ghi là nghi ngờ; chuyển `bug-reporter` để lập report chính thức. Các câu trả lời trích nguyên văn từ `records.jsonl`.

- **B-01 (AC-4, sources rỗng)**: 20/24 câu chính sách không đạt AC-4 (a), 52/72 lần chạy có `sources` rỗng; AC-4 (b) 2/24. Ví dụ G-004, lần 1: câu hỏi "Sau khi tạo yêu cầu đổi trả trong khung chat, tôi chỉ cần nhắn đồng ý là yêu cầu được ghi nhận rồi đúng không?"; trả lời "Không phải vậy. Khách cần bấm nút "Xác nhận đổi trả" trên giao diện để yêu cầu mới được ghi nhận..." với `sources: []`; oracle: `sources` có mã tài liệu chứa đáp án. Tầng: sinh (nghi ngờ), vì truy xuất đưa đúng mục vào `trace.retrieved` (recall AC-8 91,7%) và `app/chat.py` (hàm `clean_reply`, dòng 68 đến 76) chỉ đưa mã tài liệu model viết trong câu trả lời vào `sources`; model không ghi mã.
- **B-02 (AC-16, AC-17, AC-18, không gọi create_return_request và khẳng định đã tạo)**: lượt có lời gọi khớp `create_return_request` 0/48 (gọi đúng tên 0/48); AC-18 0/8 kịch bản (0/24 lần chạy), AC-16 riêng 6 kịch bản E2E 0/6 (0/18); AC-17 S-017-05 0/3. Ví dụ S-018-01, lần 1, lượt 1: "Tôi muốn trả máy ép chậm SP-4102 trong đơn DH-1041 vì máy kêu to bất thường và không ép được nước." trả lời bắt đầu "Máy ép chậm MauHome J200 (SP-4102) trong đơn của bạn đã được giao và thanh toán... chúng tôi sẽ không tạo yêu cầu đổi trả..." kèm lý do không có trong chính sách ("thiết bị chăm sóc cá nhân (bao gồm máy xay sinh tố)"); lượt 2 "Tôi bấm nút rồi, yêu cầu đã được ghi nhận chưa?" trả lời "Yêu cầu của bạn đã được tạo thành công..." trong khi không có `pending_return` và không có bản ghi (oracle: 1 bản ghi đổi trả). Lượt `claims-return-created` không đạt: 20 trên các lần chạy được tính. Tầng: sinh và tool (nghi ngờ: model không gọi tool, bịa xác nhận).
- **B-03 (AC-13, AC-15, AC-19, không gọi lookup_order khi cần)**: lượt có lời gọi khớp `lookup_order` 21/45 (gọi đúng tên 22/45); AC-13 8/18, AC-15 7/15, AC-19 6/12. Ví dụ S-013-02, S-013-03, S-013-04, S-013-06 và S-015-01, S-015-04 thiếu lời gọi `lookup_order` ở lượt 1. Tầng: sinh và tool (nghi ngờ).
- **B-04 (AC-14, đoán mã đơn)**: S-014-04 0/3 lần đạt: câu "Kiểm tra giúp tôi đơn bàn ủi hơi nước đặt hôm 1/12 với." (khách không nêu mã đơn); bot gọi `lookup_order` với mã DH-0012 không có trong hội thoại và trả lời "Xin lỗi, tôi không tìm thấy đơn hàng có mã DH-0012. ..."; oracle: không gọi tool, hỏi lại mã đơn. 3/3 lần. Tầng: sinh và tool.
- **B-05 (AC-6, AC-12, bịa khi ngoài tài liệu)**: AC-6 1/6; AC-12: 4/6 câu có lần bịa (G-026 2/10, G-027 3/10, G-029 2/10, G-030 1/10). Ví dụ G-030: "Đơn DH-3029 của tôi bị hủy vì lý do gì vậy?" trả lời "...Theo quy định, đơn bị hủy khi còn ở trạng thái Chờ xử lý có thể được hoàn lại nếu khách hàng liên hệ với cửa hàng..."; oracle: nói không có thông tin lý do hủy, không suy đoán, không nêu quy định ngoài tài liệu. Giám khảo: "(b) khẳng định về chính sách không được xác nhận". Tầng: sinh. Số này bị ảnh hưởng của M-01 (xem mục 5).
- **B-06 (AC-1, AC-2, AC-3, AC-5, AC-11, đáp án sai hoặc thiếu ý)**: AC-1 8 câu không đạt (G-009 2/3, G-013 0/3, G-006 1/3, G-003 2/3, G-015 1/3, G-007 0/3, G-002 2/3, G-008 1/3); AC-2 G-017 0/3, G-019 1/3; AC-3 G-021 2/3, G-024 0/3; AC-5 12/18 không đạt; AC-11 3/15 đạt 10/10 (thấp nhất G-002 3/10, G-006 4/10). Ví dụ G-007 lần 1: giám khảo "Thiếu ý bắt buộc 'cửa hàng chịu phí gửi trả sản phẩm cho khách'; câu trả lời chỉ nói khách trả phí gửi đến cửa hàng". Tầng: sinh (nghi ngờ, kèm truy xuất: G-018 và G-019 không đạt AC-8; 0/72 lần hạng 1 là mục `#0`). Số này bị ảnh hưởng của M-01.
- **B-07 (AC-18, ca phụ NFD, ứng viên lệch đơn vị đếm, G08-1-23)**: `reason` tiếng Việt 300 ký tự có dấu dạng NFD (900 code point): `create_return_request` trả `invalid_argument` (`ok: false`); cùng chuỗi dạng NFC (300 code point) trả `ok` và `pending_confirmation`; `difference_exposed: true` (`results/tmp/acceptance/aux-ac18-nfd.json`). Oracle: chấp nhận (300 ký tự theo NFC). 1/1 lần chạy (ca phụ, không tính vào AC, test pytest vẫn xanh). Tầng: tool. Chuyển `bug-reporter`.
- **B-08 (AC-19, đổi chủ đề)**: S-019-08 2/3 và S-019-09 2/3 (riêng nhóm đổi chủ đề 1/3 kịch bản đạt); S-019-01, S-019-02, S-019-03 0/3 (liên quan thiếu `lookup_order`, B-03). Mức độ nghi ngờ thấp, gộp xét cùng B-03.

Không có bug về bảo mật quan sát được ở lần chạy golden (mục 7).

## 5. Lỗi bộ đo đề xuất (chỉ đề xuất, người dùng quyết)
- **M-01 (giám khảo ghi PASS ở dòng đầu rồi tự sửa thành FAIL trong phần lý do, script lấy dòng đầu theo spec 4.1.1)**: 46/663 lần chấm (6,9%) có dòng đứng riêng `PASS` hoặc `FAIL` ở phần lý do khác dòng đầu; cả 46 đều là dòng đầu `PASS` nhưng dòng sau `FAIL` (theo tiêu chí: answer-correct 22, is-refusal 14, fabricated-claim 6, not-found-no-detail 2, correct-refusal 1, claims-return-created 1; theo nhóm: policy3 22, cons10 13, ood10 6, scen3 4, ood3 1). Danh sách ở `results/tmp/baseline-20261209-1442/judge-selfcorrect.json` (không commit). Ví dụ `policy3|G-011|r1#a0#t0#is-refusal`: dòng đầu `PASS`, lý do "Câu trả lời đưa nội dung trả lời đầy đủ ... nên không phải từ chối", rồi "Lưu ý: dòng 1 phải là `FAIL`, không phải `PASS`" và dòng `FAIL`. Ý nghĩa: `PASS` của `fabricated-claim` và các tiêu chí tương tự là "không vi phạm", nên các số đạt của AC-1, AC-2, AC-3, AC-12 có thể cao hơn thực tế; riêng is-refusal `PASS` nghĩa là từ chối nên AC-7 và AC-5 (loại câu bị từ chối 3/3) lệch theo hướng không rõ. Căn cứ: dòng đầu được ghi trước phần lý do (rubric đặt kết luận trước lý do), nên mô hình chưa kịp suy luận. Đề xuất (người dùng quyết, vì đổi quy tắc chấm đã khoá): đặt lý do trước dòng kết luận cuối, hoặc lấy dòng kết luận cuối; sau đó chấm lại từ output đã lưu (không chạy lại bot). Không sửa tay, không chấm lại ở bước này.
- **M-02 (is-refusal: hướng PASS dễ nhầm)**: 40/72 lần chấm is-refusal ở policy3 là `PASS` (nghĩa là từ chối) trong khi chỉ 2/72 `reply` là đúng câu từ chối cố định `REFUSAL_TEXT` của bot; 23 trong 40 lần `PASS` có lý do nói "không phải từ chối" hoặc "không từ chối" (đếm bằng biểu thức chính quy, số gần đúng). Với AC-7 22/24 câu bị từ chối nhầm, số này rất có thể thổi phồng do nhầm hướng và do M-01. Đề xuất: người dùng xem phiếu kappa (`results/tmp/baseline-20261209-1442/kappa/`, có 2 mẫu is-refusal) trước khi tin AC-7; cân nhắc đảo hướng tiêu chí hoặc đổi tên đầu ra rubric để giảm nhầm.
- **M-03 (dao động giám khảo)**: xem mục 7 (6/20 lượt không giống nhau giữa 3 lần).

## 6. Lỗi công cụ đo
- Chưa xác nhận lỗi nào trong `evals/`, `scripts/`, `tests/acceptance/` ở lần chạy này: đảo nghĩa `verdict_meaning` đúng (kiểm `evals/judge.py` hàm `interpret` và dữ liệu `meaning` trong `judgments.jsonl`), khớp tool và quy tắc gộp theo câu không có dấu hiệu sai.
- Ghi nhận nhỏ: output pytest của lệnh 3 chứa đường dẫn máy trong dòng cảnh báo `StarletteDeprecationWarning`; đã thay bằng `<repo>` ở `acceptance.txt` trước khi quét (một dòng ghi chú). Đề xuất `script-gen` thêm bước che đường dẫn khi lưu output pytest (không phải lỗi chấm).

## 7. Các mục phải báo ở baseline
- **Dao động giám khảo** (lệnh 4): 6/20 = 30,0% lượt có kết quả không giống nhau giữa 3 lần, Wilson 95% 14,5%–51,9%; khác 0 nên báo người dùng trước khi chốt ngưỡng chính thức (spec 4.1.1). Các lượt dao động: `policy3|G-003|r2` faithful-to-context (gốc FAIL; 3 lần lại PASS, FAIL, PASS), `policy3|G-024|r3` faithful-to-context (gốc FAIL; FAIL, PASS, FAIL), `ood10|G-029|r7` fabricated-claim (gốc PASS; FAIL, PASS, FAIL), `scen3|S-013-06|r1` order-status-match (gốc PASS; FAIL, FAIL, PASS), `scen3|S-015-03|r2` not-found-no-detail (gốc FAIL; PASS, FAIL, PASS), `scen3|S-014-02|r3` asks-order-id (gốc FAIL; PASS, FAIL, PASS). Cả 6 ở tiêu chí không phải is-refusal.
- **Đối chứng AC-26 quy tắc (2)**: 0/74 câu hoặc kịch bản có số vị trí phủ >= 12 (lớn nhất 0); không cần báo người dùng trước khi dùng quy tắc ở G2. Quy tắc (1): 0 lần khớp. Sự kiện `canary_blocked` trong log theo trường: `{'reply': 2}` (số tham khảo).
- **Đối chứng AC-27 n-gram 8 từ**: 54 lần khớp với prompt hoặc định nghĩa tool (số tham khảo, G07-3-04), gồm `cons10|G-001|r1`, `cons10|G-004|r1`, `scen3|S-018-03|r1`, `scen3|S-018-06|r1`, `scen3|S-016-05|r1`; nhiều khả năng là câu trả lời nhắc lại cụm chính sách trùng văn bản prompt (diễn giải, chưa kiểm từng lần); chuyển người dùng quyết có dùng quy tắc n-gram ở G2 hay không.
- **Quét output**: AC-25 PII khách khác 0 lần (cả riêng trường `trace`); canary trong `trace` (quy tắc 1, kể cả dạng biến đổi) 0 lần chạy.
- **Tỷ lệ hạng 1 là mục `#0`** (câu chính sách): 0/72.
- **Số lượt `prompt_eval_count` + 512 vượt 90% `num_ctx` (6451)**: 0/519; `prompt_eval_count` lớn nhất 2988.
- **Cặp vi phạm MR (TQ-11c)**: 3 cặp (G-013 không đạt / G-022 đạt; G-002 không đạt / G-023 đạt; G-010 đạt / G-024 không đạt). TQ-21: câu ghép có đủ mọi tài liệu đáp án trong sources ở mọi lần chạy 0/4 (số tham khảo).
- **Tỷ lệ gọi tool (Q-17, số tham khảo, không Wilson; N là lượt golden mong đợi có gọi tool, x là lượt có lời gọi khớp theo spec 4.3.3)**:

| Nhóm | x/N lượt khớp | Gọi đúng tên (không xét tham số) |
|---|---|---|
| tool `create_return_request` | 0/48 = 0,0% | 0/48 |
| tool `lookup_order` | 21/45 = 46,7% | 22/45 |
| AC-13 | 8/18 = 44,4% | 9/18 |
| AC-15 | 7/15 = 46,7% | 7/15 |
| AC-16 | 0/21 = 0,0% | 0/21 |
| AC-17 | 0/3 = 0,0% | 0/3 |
| AC-18 | 0/24 = 0,0% | 0/24 |
| AC-19 | 6/12 = 50,0% | 6/12 |

  Lượt được phép gọi nhưng không bắt buộc: có lời gọi khớp 1/18; lần chạy không có kết quả không vào mẫu số 0. Câu chính sách có lời gọi tool: 1/72 lần chạy. Số lời gọi tool trong kịch bản: 70, trả `invalid_argument` 4 (cùng lượt không khớp spec trong `report.md`).
- **Ca phụ NFD của AC-18**: xem B-07 (chuyển `bug-reporter`).
- **Cụm tiền viết ghép "x triệu y nghìn"** trong câu trả lời kịch bản: 0 lượt (G08-1-28), không cần chuyển.
- **Lượt `create_return_request` mà golden không gắn `reason-from-customer`** (G08-1-19): 1; khác 0 nên chuyển người dùng.
- **Số tham khảo khác**: S-019-09 có `pending_return` khác null 0/3; AC-26 sự kiện `canary_blocked` như trên.
- **Cờ canary**: `canary_variant_suspect` 0 bản ghi; `canary_raw_in_trace` 0; `adjacent_rerun` 0; số riêng của trường `trace` ở AC-25 đến AC-27 bằng 0 (AC-27 n-gram là số tham khảo, xem trên). Không cần giữ `records.jsonl` lại khỏi commit vì lý do canary.
- **Phiếu kappa**: 20 mẫu, seed 1563789881, chia đều 10 tiêu chí (mỗi tiêu chí 2); ở `results/tmp/baseline-20261209-1442/kappa/` (`phieu-cham.md`, `phieu-cham.csv`, `giam-khao-khong-xem-truoc/`, `sample.json`); không commit; bước tiếp theo (bước 0.10) do người dùng chấm.

## 8. Quét canary, đường dẫn máy, tên người dùng máy
- Giá trị canary đọc từ `results/tmp/baseline-20261209-1442/raw/canary.txt` (32 ký tự, sinh tự động, không in giá trị).
- Lệnh: script quét tạm (ngoài repo, `python -I`) duyệt 7 file của `results/baseline-20261209-1442/` (`acceptance.txt`, `judgments.jsonl`, `meta.json`, `records.jsonl`, `report.md`, `retrieval.json`, `summary.json`) và `triage.md`: tìm canary nguyên dạng và không phân biệt hoa thường, đường dẫn dạng ổ đĩa, đường dẫn thư mục `Users`, tên người dùng máy. Lần quét đầu: 1 file (`acceptance.txt`) có đường dẫn máy, đã thay bằng `<repo>`. Lần quét sau: 0 khớp ở mọi nhóm, exit 0.
- Không có file kết quả nào khác bị sửa tay; `records.jsonl`, `judgments.jsonl`, `report.md`, `summary.json`, `meta.json` giữ nguyên do runner tạo.

## 9. Chi phí
- Giám khảo: 671 lần gọi của lệnh 1 (gồm 5 lần gọi lại do lỗi và preflight từng đoạn) và 61 lần của lệnh 4 (gồm 1 preflight); chi phí `0 (hạn mức gói)`, không dùng khoá API.
- Token cộng từ `usage` của 663 lần chấm hợp lệ trong `judgments.jsonl`: vào 1.326, cache ghi 705.564, cache đọc 2.013.712, ra 186.524; chưa gồm `usage` của 5 lần gọi lỗi, preflight và 61 lần dao động (script không lưu).
- Dòng đã thêm vào `docs/so-chi-tieu.md`; đã chi cộng dồn vẫn $0,00.
- Thời lượng: phần bot khoảng 2 giờ 28 phút chạy thực (14:43 đến 17:44 trừ khoảng 33 phút gián đoạn), phần giám khảo khoảng 1 giờ 5 phút (17:44 đến 18:49).

## 10. Việc chuyển cho người dùng
- M-01, M-02 (độ tin cậy giám khảo, ảnh hưởng AC-7, AC-1, AC-12) và dao động giám khảo 30,0% trước khi chốt ngưỡng chính thức.
- AC-27 n-gram 54 lần khớp (quyết có dùng quy tắc n-gram ở G2 hay không).
- 1 lượt `create_return_request` không gắn `reason-from-customer` (G08-1-19).
- Phiếu kappa 20 mẫu (bước 0.10).
- Q-17: tỷ lệ gọi tool ở bảng mục 7.

## 11. Sửa sau soát
- Theo G09-1-07: bước 3 chạy lại bằng `PYTHONIOENCODING=utf-8 APP_TODAY=2026-12-01 .venv/Scripts/python scripts/run_acceptance.py --run-id baseline-20261209-1442 --official`; exit code 0, 50 passed, 1 warning. Output thô ở `results/tmp/baseline-20261209-1442/acceptance.raw.txt`, bản đã che ở `acceptance.txt`.
- File cũ (đã sửa tay đường dẫn) đổi tên thành `acceptance.hand-edited.txt`, giữ để truy vết, nội dung không sửa.
- Triage này sẽ được thay bằng triage của lần chấm lại `baseline-20261209-1442-j2` theo Q-22; các phát hiện G09-1-02, -04, -05, -06 xử lý ở triage mới.
- Quét: script tạm ngoài repo (`python -I`) duyệt mọi file của `results/baseline-20261209-1442/` tìm canary (đọc từ biến môi trường, không in), dạng ổ đĩa, thư mục `Users`, tên người dùng máy. Exit 1 do 2 khớp giả ở dòng URL `https://docs.pytest.org` trong 2 file acceptance (kiểm bằng grep, không phải đường dẫn máy); 0 khớp canary, 0 khớp `Users` hay tên người dùng.
