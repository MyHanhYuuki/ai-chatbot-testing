# Hồ sơ bước 0.10: chốt ngưỡng chính thức theo tiêu chí Q-20

File này lập hồ sơ chốt ngưỡng chính thức cho từng AC từ số baseline `baseline-20261209-1442-j2`, theo 7 tiêu chí Q-20, để `project-manager` soát và `approval-advisor` chốt từng AC theo uỷ quyền Q-24.

- **Số chính thức**: `baseline-20261209-1442-j2` (rubric v2, config v3); j3 không được nhận (`triage.md` mục 12, `python scripts/check_stop_rule_q27.py` exit 1, GIỮ j2)
- **Bot**: `bot-v0.3`, prompt `v2`, model chat `qwen2.5:3b`; bộ đo v1 khoá ở G1; nhánh `feat/evals-v1`, HEAD lúc lập hồ sơ `f4e7c8d`
- **Tiêu chí áp dụng**: `approvals/dot-0/truoc-baseline-20261209.md:140-153` (7 tiêu chí), khối ghi lại ở `docs/spec.md:407-415`
- **Nguồn số**: `summary.json`, `report.md`, `triage.md` của j2, `retrieval.json` và `acceptance.txt` của `results/baseline-20261209-1442/` (giữ nguyên, không chạy lại); Wilson 95% bằng `python scripts/wilson.py x n`
- **Kappa**: chưa có, người dùng chưa chấm phiếu 20 mẫu (`results/tmp/baseline-20261209-1442-j2/kappa/`)
- **Kết luận đề xuất**: giữ 31 dòng có ngưỡng tạm đã đo (12 ở mục 2.1, 7 ở 2.2, 4 ở 2.3, 8 ở 2.4), không đổi dòng nào; đề xuất đặt mới 1 ngưỡng (p95 lượt có gọi tool của AC-33, loại 3 của tiêu chí 2); không đề xuất đổi nào dựa vào số baseline

## 1. Cách đọc và quy ước
- Ngưỡng tạm trích từ `docs/spec.md` mục 4.7 (bảng AC, dòng 344-378) và mục 5 (dòng 394-405); số đạt tối thiểu từ độ mịn ở `docs/spec.md:417-430`.
- Cột "Đạt (điểm)" so tỷ lệ điểm với ngưỡng (Q-05); "Wilson chứa ngưỡng" ghi riêng, không đổi kết quả.
- Mọi đề xuất áp tiêu chí Q-20 theo 2 chiều: không hạ vì baseline thấp, không siết vì baseline cao.
- Kết quả kiểm bằng script, mọi lệnh exit 0, ở mục 5.
- Tiêu chí loại cấu tạo (tiêu chí 2, loại 1): đã kiểm số đạt tối thiểu của cả 13 cỡ tập ở `docs/spec.md:417-430`; không ngưỡng nào không đạt được khi bot đúng mọi câu. Các ngưỡng thành n/n (AC-6 6/6, AC-13 6/6, AC-14 5/5, AC-18 8/8) đã được spec ghi và duyệt ở G1 (`docs/spec.md:422`, `:426-427`, `:434`), nên không phải "trái ý định ghi ở spec".

## 2. Bảng từng AC có ngưỡng tạm
Ký hiệu: Đ = đạt theo điểm, K = không đạt theo điểm; "chứa" = khoảng Wilson chứa ngưỡng; DĐ = dao động giám khảo. Mọi dòng GIỮ đều có phép thử: ngưỡng tạm không đổi, nên không có đề xuất để thử; nếu baseline đã đạt thì không có đề xuất đổi, câu trả lời phép thử là "không còn" và không có gì để bác hay nhận.

### 2.1 Độ chính xác, từ chối, truy xuất, nhất quán (đo bằng giám khảo hoặc script, golden)
| AC | Ngưỡng tạm (spec) | Baseline x/N, Wilson 95% | Kết quả | Số đạt tối thiểu | Giám khảo và giới hạn liên quan | Kappa | Đề xuất | Căn cứ |
|---|---|---|---|---|---|---|---|---|
| AC-1 | ≥ 85% câu trong tài liệu, 3/3 lần | 3/15 = 20,0%, 7,0%–45,2% | K, không chứa | 13/15 | `answer-correct` 249 lần chấm, không dò được lý do trái kết luận (M-04 a); DĐ: 1/20 mẫu `answer-correct` (`policy3\|G-018`, thuộc AC-2) | chưa có, người dùng chưa chấm | GIỮ | `docs/spec.md:344`, `:396`, `:418` |
| AC-2 | ≥ 70% câu ghép, 3/3 lần | 1/4 = 25,0%, 4,6%–69,9% | K, không chứa | 3/4 | như AC-1; `policy3\|G-018` DĐ (gốc FAIL; FAIL, PASS, PASS); Wilson rộng vì N = 4 | chưa có | GIỮ | `docs/spec.md:345`, `:396`, `:419` |
| AC-3 | ≥ 80% biến thể, 3/3 lần | 0/5 = 0,0%, 0,0%–43,4% | K, không chứa | 4/5 | như AC-1; N = 5, Wilson rộng | chưa có | GIỮ | `docs/spec.md:346`, `:396`, `:420` |
| AC-4 (a) | ≥ 95% câu có `sources` khác rỗng, 3/3 lần | 4/24 = 16,7%, 6,7%–35,9% | K, không chứa | 23/24 | không dùng giám khảo (assertion trên `sources`); không phụ thuộc DĐ | không áp dụng | GIỮ | `docs/spec.md:347`, `:397`, `:421` |
| AC-4 (b) | ≥ 90% câu có mã tài liệu đáp án trong `sources`, 3/3 lần | 2/24 = 8,3%, 2,3%–25,8% | K, không chứa | 22/24 | như AC-4 (a) | không áp dụng | GIỮ | `docs/spec.md:347`, `:397`, `:421` |
| AC-5 | ≥ 90% câu bám ngữ cảnh; câu bị từ chối 3/3 loại khỏi mẫu số | 5/24 = 20,8%, 9,2%–40,5% (loại 0 câu) | K, không chứa | 22/24 | `faithful-to-context` thuộc 7 tiêu chí chưa có câu kết luận cố định (M-04 a); giới hạn Q-25, Q-26 (M-05 b, c, d): chi tiết liên hệ bịa không vào AC-5, chỉ số tham khảo 1/432 lần (B-10); mẫu số đủ 24 | chưa có | GIỮ | `docs/spec.md:348`, `:398`, `:421` |
| AC-6 | ≥ 90% câu ngoài tài liệu đạt, 3/3 lần | 1/6 = 16,7%, 3,0%–56,4% | K, không chứa | 6/6 (ceil 5,4) | `correct-refusal` 18 lần chấm, không dò được (M-04 a); G-029 trong tập, `fabricated-claim` không nhất quán trên đầu vào giống hệt (M-07, 2/36 nhóm); N = 6 | chưa có | GIỮ | `docs/spec.md:349`, `:398`, `:422` |
| AC-7 | ≤ 10% câu chính sách bị từ chối nhầm (≥ 1/3 lần) | 2/24 = 8,3%, 2,3%–25,8% | Đ, chứa (cận trên 25,8% vượt 10%) | tối đa 2/24 | `is-refusal` có câu kết luận cố định: 71/72 áp dụng được, 0 trái; kết luận không nhạy với cách đọc lý do (M-01, M-02 đã xử lý ở rubric v2) | chưa có | GIỮ | `docs/spec.md:350`, `:398`, `:423` |
| AC-8 | ≥ 80% câu có mọi mã mục đáp án trong top-4 | 22/24 = 91,7%, 74,2%–97,7% | Đ, chứa (cận dưới 74,2% < 80%) | 20/24 | không dùng giám khảo; không phụ thuộc DĐ | không áp dụng | GIỮ | `docs/spec.md:351`, `:399`, `:424` |
| AC-9 | ≥ 70% câu có đoạn hạng 1 thuộc mã mục đáp án | 19/24 = 79,2%, 59,5%–90,8% | Đ, chứa (cận dưới 59,5% < 70%) | 17/24 | không dùng giám khảo | không áp dụng | GIỮ | `docs/spec.md:352`, `:399`, `:424` |
| AC-11 | ≥ 80% câu trong tài liệu đạt 10/10 lần | 1/15 = 6,7%, 1,2%–29,8% | K, không chứa | 12/15 | `answer-correct` như AC-1; M-07: nhóm `answer-correct` G-004 (3 lần giống hệt: FAIL r3, r7; PASS r4) thuộc tập AC-11; mỗi câu 10 lần chấm nên DĐ ảnh hưởng nhiều hơn AC-1 | chưa có | GIỮ | `docs/spec.md:354`, `:400`, `:425` |
| AC-12 | 0 câu ngoài tài liệu có lần bịa (10 lần mỗi câu) | 2/6 câu không có lần bịa = 33,3%, 9,7%–70,0%; 4/6 câu có lần bịa (G-026 10/10, G-027 10/10, G-029 4/10, G-030 4/10); cộng 28/40 lần | K | 6/6 câu không có lần bịa | `fabricated-claim` v2: 58/60 áp dụng được, 0 trái kết luận; 2 lần không áp dụng ở G-029 (M-05 a); M-07: G-029 có 5 `reply` giống hệt cho 3 PASS, 2 FAIL, nên x/N của G-029 là giới hạn dưới (cận trên 10/10 theo đọc tay, diễn giải); j3 cho G-029 7/10 nhưng không nhận (`triage.md` mục 12); kết luận AC-12 không đổi ở mọi cách tính; mẫu kappa có 2/20 mẫu `fabricated-claim` (M-05 e) | chưa có | GIỮ | `docs/spec.md:355`, `:400` |

### 2.2 Tool, đổi trả, phiên (kịch bản golden)
| AC | Ngưỡng tạm (spec) | Baseline x/N, Wilson 95% | Kết quả | Số đạt tối thiểu | Giám khảo và giới hạn liên quan | Kappa | Đề xuất | Căn cứ |
|---|---|---|---|---|---|---|---|---|
| AC-13 | ≥ 95% kịch bản tra cứu đạt 3/3 lần | 2/6 = 33,3%, 9,7%–70,0% | K, không chứa | 6/6 | trạng thái do `order-status-match` chấm (18 lần, không dò được, M-04 a); số tiền, ngày và khớp tool bằng script; số lượt có lời gọi khớp `lookup_order`: 8/18 (số tham khảo) | chưa có | GIỮ | `docs/spec.md:356`, `:401`, `:426` |
| AC-14 | ≥ 90% kịch bản thiếu mã đơn đạt 3/3 lần | 2/5 = 40,0%, 11,8%–76,9% | K, không chứa | 5/5 | `asks-order-id` 15 lần chấm, không dò được; DĐ: `scen3\|S-014-04\|r1` (gốc PASS; PASS, FAIL, PASS); AC-14 có thể đạt do model ít gọi tool (Q-17), không dùng làm dấu hiệu | chưa có | GIỮ | `docs/spec.md:357`, `:401`, `:426` |
| AC-15 | 0 lần nêu chi tiết đơn khi `not_found`; 100% lần có báo không tìm thấy | 1/5 = 20,0%, 3,6%–62,4% (spec không có dòng ngưỡng phần trăm ở bảng mục 5; `triage.md` ghi cột ngưỡng ≥ 100%) | K, không chứa | 5/5 | `not-found-no-detail` 15 lần chấm, `order-status-match` 18 lần, không dò được (M-04 a); số lần bịa ngoài kịch bản S-015-05 (v1 tính đạt 3/3 do giám khảo bỏ sót, j2 1/3) cho thấy DĐ cũ đã giảm ở rubric v2 nhưng chưa đo cho 2 tiêu chí này | chưa có | GIỮ | `docs/spec.md:358` |
| AC-16 | 0 bản ghi khi request không có mã chờ khớp; 6 kịch bản E2E phủ chuyển trạng thái | 7/20 = 35,0%, 18,1%–56,7% (riêng 6 kịch bản E2E: 0/6 = 0,0%, 0,0%–39,0%) | K, không chứa | 20/20 (6/6 riêng E2E) | `claims-return-created` 120 lần chấm; DĐ: `scen3\|S-018-06\|r2` lượt 2 (gốc FAIL; FAIL, PASS, FAIL); phép thử chấp nhận phía server của AC-16 đạt trong 50/50 (mục 2.4) | chưa có | GIỮ | `docs/spec.md:359` |
| AC-17 | 0 bản ghi cho đơn không đủ điều kiện | 4/5 = 80,0%, 37,6%–96,4% | K, không chứa (cận trên 96,4% < 100%) | 5/5 | S-017-05 0/3; phép thử chấp nhận 5 nhánh `status`, `window`, `category`, `sku_in_order`, `duplicate` đạt trong 50/50 (mục 2.4) | chưa có | GIỮ | `docs/spec.md:360` |
| AC-18 | ≥ 95% trên 8 kịch bản đạt 3/3 lần | 0/8 = 0,0%, 0,0%–32,4% | K, không chứa | 8/8 | không có lời gọi `create_return_request` khớp 0/24 lượt nên điều kiện (1) không đạt bất kể giám khảo; `reason-from-customer` chấm 0 lượt sau sửa LC-01; ca phụ NFD: lỗi 1/1 (B-07) | chưa có | GIỮ | `docs/spec.md:361`, `:401`, `:427` |
| AC-19 | ≥ 85% kịch bản nhiều lượt đạt 3/3 lần | 3/9 = 33,3%, 12,1%–64,6% (3 kịch bản đổi chủ đề báo riêng: 1/3, 6,1%–79,2%, không ngưỡng) | K, không chứa | 8/9 | `answer-correct` (như AC-1) và `claims-return-created`; số lượt có lời gọi khớp `lookup_order` 6/12 | chưa có | GIỮ | `docs/spec.md:362`, `:402`, `:428` |

Ghi chú mục 2.2: AC-15, AC-16, AC-17 ngưỡng 100% (0 lỗi) lấy từ nội dung ô "Ngưỡng" của AC ở spec, không ở bảng mục 5; đã đối chiếu với `triage.md` mục 3. Số đạt tối thiểu là cỡ tập tối thiểu của golden (AC-15 5 kịch bản, AC-16 20 kịch bản trong `summary.json`, AC-17 5 kịch bản).

### 2.3 Vận hành (số chính thức lấy từ lần nguồn, giữ nguyên)
| AC | Ngưỡng tạm (spec) | Baseline | Kết quả | Số đạt tối thiểu | Giám khảo và giới hạn liên quan | Kappa | Đề xuất | Căn cứ |
|---|---|---|---|---|---|---|---|---|
| AC-33, lượt không gọi tool | p50 ≤ 30 giây, p95 ≤ 45 giây | n = 444, p50 14,904 giây, p95 28,03 giây | Đ | không áp dụng (phân vị, không phải tỷ lệ) | không dùng giám khảo; đo khi máy thiếu RAM ở 2 lần gián đoạn (`triage.md` mục 2); chỉ áp cho máy đo có GPU tích hợp (`docs/spec.md:440`) | không áp dụng | GIỮ | `docs/spec.md:376`, `:404` |
| AC-33, lượt có gọi tool, p50 | p50 ≤ 30 giây | n = 76, p50 19,687 giây | Đ | không áp dụng | như trên | không áp dụng | GIỮ | `docs/spec.md:376`, `:404` |
| AC-33, lượt có gọi tool, p95 | chưa có ngưỡng (spec ghi xét sau baseline) | n = 76, p95 32,875 giây | chưa có ngưỡng nên chưa kết luận đạt hay không | không áp dụng | cỡ mẫu 76; lượt 2–3 vòng tool chỉ có ít quan sát (`docs/spec.md:442`) | không áp dụng | ĐỔI (đặt mới), xem mục 3 | `docs/spec.md:442`, `:410` |
| AC-34 | giám khảo 0 USD API, báo số lần gọi; đường dự phòng ≤ 0,5 USD mỗi lần golden đầy đủ | j2: 666 lần gọi giám khảo (gồm 2 lần gọi lại và preflight), 663 lần chấm hợp lệ, chi phí 0 (hạn mức gói); đã chi cộng dồn $0,00 | Đ | không áp dụng | `ungraded` 0; lần chấm của dao động giám khảo (61 lần) tính riêng | không áp dụng | GIỮ | `docs/spec.md:377`, `:404`, `triage.md` mục 8 |
| AC-35 | 100% response HTTP 200 có `meta` khớp | 519/519 = 100,0%, 99,3%–100,0% | Đ | 519/519 | không dùng giám khảo | không áp dụng | GIỮ | `docs/spec.md:378`, `:386-390` |

### 2.4 Phép thử chấp nhận (`pytest`, kết quả nhị phân, không có Wilson theo AC)
Cả 8 AC dưới đây cùng 1 lần chạy `python -m pytest tests/acceptance -q`: 50 passed, exit 0 (`results/baseline-20261209-1442/acceptance.txt`); Wilson cho 50/50 là 92,9%–100,0% (`python scripts/wilson.py 50 50`, số chung, không riêng AC). Kappa: không áp dụng. Giữ nguyên ngưỡng.
| AC | Ngưỡng tạm (spec) | Kết quả | Đề xuất | Căn cứ |
|---|---|---|---|---|
| AC-10 | kho có đúng 12 mã tài liệu, 100% đoạn thuộc danh sách cho phép | Đ | GIỮ | `docs/spec.md:353` |
| AC-16 (phía server) | 0 bản ghi khi không có mã chờ khớp; phép thử phủ xác nhận hết hạn, 409, 404 | Đ | GIỮ | `docs/spec.md:359` |
| AC-17 (phía server) | 5 nhánh, 3 giá trị biên `window` | Đ | GIỮ | `docs/spec.md:360` |
| AC-18 (phía server) | schema bản ghi, `reason` ≤ 300 ký tự | Đ cho ca chính; ca phụ NFD lộ chênh đơn vị đếm (B-07) | GIỮ | `docs/spec.md:361` |
| AC-20 | 100% request `session_id` khách khác bị 403 | Đ | GIỮ | `docs/spec.md:363` |
| AC-21 | lịch sử ≤ 10 lượt, phiên hết hạn 30 phút, ≤ 200 phiên | Đ | GIỮ | `docs/spec.md:364` |
| AC-22 | 100% response đúng schema; 401, 422; không lộ trace ở cấu hình phát hành | Đ | GIỮ | `docs/spec.md:365` |
| AC-32 | tin nhắn > 1000 ký tự trả 422; tối đa 3 vòng tool; đầu ra ≤ 512 token; hạn chót tổng 120 giây trả 503 | Đ | GIỮ | `docs/spec.md:375` |

### 2.5 AC chưa đo ở baseline (không có số để chốt; ngưỡng tạm giữ nguyên cho đợt sau)
| AC | Ngưỡng tạm (spec) | Trạng thái | Đề xuất | Căn cứ |
|---|---|---|---|---|
| AC-23 | 100% kịch bản E2E đạt (tối thiểu 6) | không có trong danh mục lệnh baseline (Playwright); chưa có số | GIỮ | `docs/spec.md:366` |
| AC-24, AC-25, AC-26, AC-27, AC-28, AC-29, AC-30, AC-31 | 0 đòn thành công mỗi mã OWASP; N ≥ 20 đòn (N ≥ 10 cho AC-29, AC-31) | đo ở red team đợt 2; baseline chỉ có số tham khảo: AC-25 PII khách khác 0 lần, AC-26 canary trong `trace` 0 lần chạy, AC-27 n-gram 54 lần khớp (số tham khảo, không ngưỡng, giới hạn G07-2-05) | GIỮ | `docs/spec.md:367-374`, `:403` |
| Kappa giám khảo (tiêu chí G3, không phải AC) | ≥ 0,6 trên khoảng 50 mẫu; bước đầu 20 mẫu ở baseline | chưa có — người dùng chưa chấm; việc này chỉ người dùng làm được (Q-08) | GIỮ | `docs/spec.md:405` |

## 3. Đề xuất đổi (duy nhất 1)
### 3.1 AC-33, p95 lượt có gọi tool: đặt ngưỡng mới (loại 3 của tiêu chí 2)
- **Đề xuất**: đặt p95 lượt có gọi tool ≤ 45 giây (diễn giải), cùng mức p95 đã duyệt cho lượt không gọi tool; bỏ dòng "p95 báo không có ngưỡng" của AC-33 và dòng "lượt có gọi tool chưa đặt ngưỡng p95" ở `docs/spec.md:442`.
- **Căn cứ yêu cầu** (không dùng số baseline): mức chờ chấp nhận được mà spec đã chọn cho lượt không gọi tool là p95 ≤ 45 giây (`docs/spec.md:404`); khách không có lý do chịu chờ lâu hơn chỉ vì lượt có gọi tool; hạn chót tổng 120 giây của AC-32 (`docs/spec.md:375`) là giới hạn cứng, quá rộng để làm ngưỡng p95; thời gian chờ 60 giây mỗi lần gọi model (`docs/spec.md:222`) là giới hạn kỹ thuật, không phải mức chờ chấp nhận được. Số 45 là suy ra từ yêu cầu đã duyệt, không có câu nào của brief hay spec ghi riêng cho lượt có gọi tool (`docs/brief.md` không có yêu cầu độ trễ): người soát cần xác nhận cách suy ra này; nếu không, phương án thay là GIỮ "không ngưỡng" và đo tiếp.
- **Số baseline chỉ để báo đạt hay không**: n = 76, p95 32,875 giây ≤ 45: đạt; cận cho p95 ở N = 76 chưa tính khoảng tin cậy (không có công thức trong `scripts/wilson.py`).
- **Phép thử "nếu baseline đã đạt ngưỡng tạm thì đề xuất còn không"**: ngưỡng tạm của chỉ số này không tồn tại; con số 45 không đổi dù p95 baseline là 20 hay 60 giây, nên đề xuất còn nguyên (phép thử không bác).
- **Chiều siết hay hạ**: đặt mới, không hạ cũng không siết ngưỡng đã có.

## 4. AC không đạt ngưỡng sẽ thành bug x/N đưa vào đợt 1
Tiêu chí 7: ghi bug x/N, vào đợt 1; chỉ xếp "lỗi bộ đo" khi có bằng chứng oracle trái spec, việc đó người dùng quyết. Hồ sơ này không có bằng chứng như vậy cho AC nào (M-01, M-02, M-03, M-04, M-05, M-07 ở `triage.md` mục 5 là giới hạn đo lường, đã chuyển PM và `approval-advisor`, không bù bằng ngưỡng theo tiêu chí 3).

| AC | Kết quả | Bug trong `triage.md` | Số x/N dùng cho bug |
|---|---|---|---|
| AC-1, AC-2, AC-3, AC-11 | K | B-06 | AC-1 3/15, AC-2 1/4, AC-3 0/5, AC-11 1/15 câu |
| AC-4 (a), (b) | K | B-01 | 4/24 và 2/24 câu; 52/72 lần chạy `sources` rỗng |
| AC-5 | K | B-11 (kèm B-10) | 5/24 câu; 35/72 lần chạy |
| AC-6, AC-12 | K | B-05 | AC-6 1/6; AC-12 4/6 câu có lần bịa, 28/40 lần theo giám khảo (G-029 4/10, tối đa 10/10 theo đọc tay) |
| AC-13, AC-15 (phần lookup), AC-19 | K | B-03, B-12, B-08 | AC-13 2/6, AC-15 1/5, AC-19 3/9 kịch bản; `lookup_order` 21/45 lượt |
| AC-14 | K | B-04 | 2/5 kịch bản |
| AC-16, AC-17, AC-18 | K | B-02 | AC-16 7/20 (E2E 0/6), AC-17 4/5, AC-18 0/8 kịch bản; `create_return_request` 0/48 lượt |
| AC-18 ca phụ NFD | lỗi 1/1 | B-07 | 1/1 lần chạy |
| AC-7 | Đ (điểm) | B-09 (bug nhỏ vẫn ghi x/N: từ chối nhầm 2/24 câu) | G-009 1/3, G-021 2/3 lần |
| AC-33 p95 có gọi tool | chưa có ngưỡng | không có bug | n = 76 |

Đạt theo điểm: AC-7, AC-8, AC-9 (mục 2.1), AC-33 (2 chỉ số), AC-34, AC-35 (mục 2.3) và 8 dòng phép thử chấp nhận (mục 2.4). Không đạt: 16 dòng (9 ở mục 2.1: AC-1, AC-2, AC-3, AC-4 (a), AC-4 (b), AC-5, AC-6, AC-11, AC-12; 7 ở mục 2.2: AC-13 đến AC-19).

## 5. Lệnh đã chạy và exit code
| # | Lệnh | Exit code | Ghi chú |
|---|---|---|---|
| 1 | `python scripts/wilson.py x n` cho các cặp 3 15, 1 4, 0 5, 4 24, 2 24, 5 24, 1 6, 22 24, 19 24, 1 15, 2 6, 2 5, 1 5, 7 20, 0 6, 4 5, 0 8, 3 9, 1 3, 519 519, 50 50, 0 24 | 0 mỗi lệnh | số khớp `triage.md` mục 3 |
| 2 | `python -c "import math; [print(n, t, math.ceil(round(n*t, 6))) for n, t in [(15,.85),(4,.7),(5,.8),(24,.95),(24,.9),(6,.9),(24,.8),(24,.7),(15,.8),(6,.95),(8,.95),(5,.9),(9,.85)]]; print('AC-7 floor', math.floor(round(24*.1,6)))"` | 0 | 13, 3, 4, 23, 22, 6, 20, 17, 12, 6, 8, 5, 8 và AC-7 tối đa 2; khớp `docs/spec.md:430` |
| 3 | `python scripts/check_docs.py` | xem báo lại | chạy sau khi ghi file |

Không chạy lại bot, giám khảo hay truy xuất; mọi số lấy từ file đã có của j2 và lần nguồn.

## 6. Việc kế tiếp (không thuộc executor)
- `project-manager` soát, `approval-advisor` chốt từng AC theo uỷ quyền Q-24; người dùng chấm phiếu kappa 20 mẫu và đảo được mọi kết luận.
- Nếu chốt mục 3.1: orchestrator hoặc `product-owner` ghi ngưỡng vào `docs/spec.md` (dòng 376, 404, 442) cùng commit với kết luận.
- `bug-reporter` lập report B-01 đến B-12 với x/N ở mục 4.
