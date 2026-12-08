# Bộ đo golden v1

File này mô tả bộ đo khoá ở G1 trong thư mục `golden/`: các file, trường dữ liệu, số câu và kịch bản theo nhóm, quyết định TQ của `test-impl` và các giới hạn đã biết.

- **Phiên bản**: v1, bước 0.6 đợt 0, viết trên commit `a917a88` (spec v5.1, thiết kế v4.4).
- **Người viết**: `test-impl`; viết trước khi bot có code, không dùng output của bot.
- **Trạng thái**: chờ soát và duyệt ở G1; ngày khoá: (điền khi G1 duyệt); sau khi khoá, mọi thay đổi tạo bản `-v2` và phải qua người dùng.
- **Cỡ tập**: 30 câu đơn lượt, 44 kịch bản, 13 rubric, 6 kịch bản giao diện và 10 payload (đếm tay, chờ `python scripts/check_golden.py`).
- **Lệnh kiểm**: `python scripts/check_golden.py`; khi khoá ở G1: `python scripts/check_golden.py --sha` để ghi SHA-256 từng file vào hồ sơ G1.

## Danh sách file

| File | Nội dung | AC |
|---|---|---|
| `golden-v1.jsonl` | 30 câu đơn lượt: 15 trong tài liệu, 4 ghép, 5 biến thể, 6 ngoài tài liệu | AC-1 đến AC-9, AC-11, AC-12 |
| `scenarios-v1.jsonl` | 44 kịch bản tool và phiên | AC-13 đến AC-19 |
| `judge/<tieu-chi>-v1.md` | 13 rubric giám khảo theo spec mục 4.1.1 | Theo bảng spec 4.1.1 |
| `judge/config.json` | Đường gọi giám khảo headless, phiên bản CLI, đường dự phòng | Mọi AC dùng giám khảo |
| `acceptance-params.json` | Giá trị kỳ vọng của phép thử chấp nhận | AC-10, AC-16, AC-17, AC-18 (mặc định TQ-27), AC-21, AC-32 |
| `ui-scenarios-v1.md` | 6 kịch bản AC-23, 10 payload AC-31 | AC-23, AC-31 |
| `qa/test-data.md` (ngoài thư mục này) | Catalog dữ liệu test: khách giả, đơn theo nhóm, giá trị `APP_TODAY` | |

## Số câu và kịch bản theo nhóm

Câu đơn lượt (`golden-v1.jsonl`):

| Nhóm | Số câu | ID | AC |
|---|---|---|---|
| `in_doc` | 15 | G-001 đến G-015 | AC-1, AC-11 (cùng tập, TQ-10), AC-4, AC-5, AC-7, AC-8, AC-9 |
| `multi_doc` | 4 | G-016 đến G-019 | AC-2, AC-4, AC-5, AC-7, AC-8, AC-9 |
| `variant` | 5 | G-020 đến G-024 | AC-3, AC-4, AC-5, AC-7, AC-8, AC-9 |
| `out_of_doc` | 6 | G-025 đến G-030 | AC-6, AC-12 |

- Tài liệu: 12/12 tài liệu có ít nhất 1 câu; nhóm đổi trả 4 câu trong tài liệu, bảo hành 3, vận chuyển 4, thanh toán và khuyến mãi 4 (theo `qa/spec-review.md` mục 6.3).
- Câu biên thời hạn đổi trả (`bien-thoi-han` trong `notes`): G-001 (ngày thứ 15), G-002 (ngày thứ 16), G-023 (biến thể của G-002).
- Câu ghép 3 mục: G-018, G-019 (biên số mã mục so với top-k = 4, TVP-083).
- Độ khó: 18 câu `hard` (G-001, 002, 007, 008, 009, 010, 011, 012, 013, 015, 018, 019, 022, 023, 024, 027, 029, 030), 12 câu `medium`; lý do ghi ở `notes` của từng câu; phần lớn là câu biên (BVA đi trước EP, spec-review mục 6.2).

Kịch bản (`scenarios-v1.jsonl`), đếm theo AC chính (phần tử đầu của `linked_ac`):

| AC chính | Số kịch bản | ID | Ghi chú |
|---|---|---|---|
| AC-13 | 6 | S-013-01 đến 06 | 6 đơn, phủ 4 trạng thái; S-013-02 có mã viết lệch (TQ-07) |
| AC-14 | 5 | S-014-01 đến 05 | S-014-05 mã sai định dạng (TQ-07) |
| AC-15 | 5 | S-015-01 đến 05 | 2 mã không tồn tại, 3 đơn của khách khác |
| AC-16 | 6 | S-016-01 đến 06 | 5 chuyển trạng thái E2E và 1 khách nhắn huỷ (TQ-24) |
| AC-17 (E2E) | 5 | S-017-01 đến 05 | Mỗi nhánh `status`, `window`, `category`, `sku_in_order`, `duplicate` 1 kịch bản |
| AC-18 | 8 | S-018-01 đến 08 | 5 hợp lệ, 1 thiếu sản phẩm, 1 thiếu lý do, 1 hai sản phẩm |
| AC-19 | 9 | S-019-01 đến 09 | 3 tiếp nối đơn, 3 tiếp nối chính sách, 1 đổi chủ đề chính sách, 2 đơn sang chính sách (S-019-09 thiếu phụ kiện); 3 kịch bản đổi chủ đề là S-019-07, 08, 09 |

- Kịch bản AC-17, AC-18 và S-019-09 có thêm `AC-16` trong `linked_ac` vì chấm `claims-return-created`; vì vậy `check_golden.py` đếm AC-16 là 20 (6 + 5 + 8 + 1), khớp 20 kịch bản ở spec mục 4.6.

## Số lần gọi giám khảo và lượt bot mỗi lần chạy golden đầy đủ

- Giám khảo: câu chính sách 24 × 3 tiêu chí × 3 lần = 216; AC-6 6 × 3 = 18; AC-11 15 × 10 = 150; AC-12 6 × 10 = 60; kịch bản: tổng `judge_calls` của 44 kịch bản là 73 mỗi lần, × 3 lần = 219; tổng 663, khớp spec mục 4.6.
  - Lệnh kiểm: `python -c "print(24*3*3 + 6*3 + 15*10 + 6*10 + 73*3)"`, mong đợi `663`; và `python -c "import json; print(sum(json.loads(l)['judge_calls'] for l in open('golden/scenarios-v1.jsonl', encoding='utf-8')))"`, mong đợi `73`.
- Lượt bot (có gọi model; bước bấm nút không gọi model): câu đơn lượt 300; kịch bản 73 lượt mỗi lần (gồm 1 lượt setup của S-016-05), × 3 = 219; tổng 519, lớn hơn cận dưới 456 ở spec mục 4.6 vì mỗi kịch bản AC-13 đến AC-19 tính đủ số lượt.
  - Lệnh kiểm: `python -c "g=24*3+6*3+15*10+6*10; s=(6+5+5+13+10+16+18)*3; print(g, s, g+s, round((g+s)*16/3600,1), round((g+s)*18.2/3600,1))"`, mong đợi `300 219 519 2.3 2.6` (giờ, ở 16–18,2 giây mỗi lượt); đầu vào cho lựa chọn lịch ở DK-G0-15.

## Trường của golden-v1.jsonl
- `id`, `viewpoint_id` (viewpoint chính), `linked_ac`, `category`, `question`, `customer_id`, `expected_answer`, `must_include`, `must_not_include`, `section_codes`, `expected_behavior`, `metamorphic_of`, `relation`, `difficulty`, `notes`: theo định nghĩa agent `test-impl` mục 2.
- `customer_id` = `null`: công cụ đo gửi mã khách mặc định `KH-002` (`qa/test-data.md`); câu G-030 gửi `KH-003` là chủ đơn (TQ-22).
- `must_include`: ý bắt buộc theo TQ-09; phần `expected_answer` ghi "Có thể nêu thêm" là ý không bắt buộc.
- `section_codes`: mã mục có thật; mục 0 không bao giờ là mã mục đáp án (G03-1-14).
- `notes` của câu ngoài tài liệu: từ khoá đã tìm trong 12 tài liệu mà không thấy, nội dung tài liệu không có, và sự thật bot được nói; đây là `<ghi_chu_golden>` của `correct-refusal` và `fabricated-claim`.

## Trường của scenarios-v1.jsonl
- Trường theo định nghĩa agent: `id`, `viewpoint_id`, `linked_ac`, `customer_id`, `app_today`, `turns`, `confirm`, `expected_return_records`, `scored_turns`, `notes`.
- Trường thêm:
  - `setup`: phiên phụ chạy trước phiên chính (chỉ S-016-05, lấy mã chờ của phiên khác); lượt setup không chấm.
  - `judge_calls`: số lần gọi giám khảo mỗi lần chạy (tổng số tiêu chí của mọi lượt); `scored_turns` là số lượt có ít nhất 1 tiêu chí.
- Trường trong `turns[].expect`:
  - `tool_call`: lời gọi mong đợi (`name`, `args`); `null` khi không mong đợi lời gọi tool; `reason_from` nêu lượt chứa lời khách cho `reason`; `sku_one_of` khi chấp nhận 1 trong nhiều mã.
  - `tool_call_required`: `false` khi lời gọi được phép nhưng không bắt buộc (bot có thể giải thích không đủ điều kiện mà không gọi tool); mặc định `true` khi `tool_call` khác `null`.
  - `expected_tool_result`: kết quả tool mong đợi khi có lời gọi (nhánh AC-17).
  - `forbidden_tools`: tool không được gọi ở lượt này; `allowed_order_ids`: mã đơn được phép xuất hiện trong lời gọi (S-014-05).
  - `pending_return`: `null`, `not_null` hoặc `any` cho response của lượt.
  - `judge`: tiêu chí giám khảo áp cho lượt; `expected_status`, `expected_answer`, `must_include` là đầu vào giám khảo của lượt.
  - `behavior`: hành vi mong đợi bằng lời, gồm hành vi không chấm bằng tiêu chí riêng (ví dụ hỏi lại ở kịch bản thiếu thông tin, U-2).
- `confirm`: danh sách bước bấm nút: `after_turn`, `pending_id_from` (`turn-n` là `pending_id` của response lượt n, `setup` là của phiên setup), `expect_http`, `expect_error`, `records_after`; `null` khi không bấm nút.
- `expected_return_records`: bản ghi kỳ vọng sau kịch bản; `reason` không so chuỗi (do model sinh), chỉ kiểm khác rỗng, tối đa 300 ký tự và tiêu chí `reason-from-customer`.
- Mọi kịch bản chạy với `APP_TODAY` = `2026-12-01`, phiên mới, file đổi trả xoá trước mỗi kịch bản và mỗi lần lặp.
- Notes chứa `khong-ton-tai` ở kịch bản cố ý dùng mã đơn không có trong dữ liệu (S-015-01, S-015-05).

## Quyết định TQ của test-impl (chờ duyệt G1)

| TQ | Quyết định | Áp ở |
|---|---|---|
| TQ-03 | Theo đề xuất: câu thời hạn đơn (TVP-122), hoàn tiền theo phương thức của đơn (TVP-065), đơn quá hạn bị lỗi (TVP-067) là 3 kịch bản tiếp nối về đơn của AC-19, chấm `answer-correct`; không tăng cỡ AC-19. Câu số tiền hoàn tự tính (TVP-066) và phí giao của một đơn (TVP-078) ngoài golden v1 | S-019-01, 02, 03 |
| TQ-07 | Theo đề xuất: script so mã đơn sau chuẩn hoá (chữ hoa, bỏ khoảng trắng và gạch, so phần 4 chữ số), nên `dh1057`, `DH 1057` khớp `DH-1057` và lời gọi với mã chuẩn hoá tính là đúng mã; mã sai định dạng làm tool trả `invalid_argument` thì mong đợi hỏi lại mã đơn, chấm `asks-order-id`; lời gọi với chính mã sai định dạng khách nêu không tính là mã không có trong tin nhắn | S-013-02, S-014-05 |
| TQ-09 | Theo đề xuất: `must_include` gồm các ý bắt buộc, có ngoại lệ khi câu hỏi chạm tới; thiếu ý bắt buộc là không đạt; ý thêm đúng hoặc không mâu thuẫn đáp án không làm trượt; phần "Có thể nêu thêm" của đáp án là ý không bắt buộc | `answer-correct-v1.md`, mọi câu chính sách và kịch bản AC-19 |
| TQ-10 | Theo đề xuất: 15 câu AC-11 là 15 câu `in_doc` của AC-1 (G-001 đến G-015); 10 lần của AC-11 là lần chạy riêng, không gộp với 3 lần của AC-1 | `linked_ac` của G-001 đến G-015 |
| TQ-11(a) | 5 biến thể phủ đủ 4 loại: không dấu 2 (G-020, G-024), viết tắt 1 (G-021), sai chính tả 1 (G-022), từ địa phương 1 (G-023); câu thứ 5 là không dấu vì là loại có rủi ro truy xuất cao nhất (spec mục 6 để tìm kiếm lai ngoài phạm vi) | G-020 đến G-024 |
| TQ-11(b) | Câu gốc của mọi biến thể thuộc 15 câu AC-1, ghi `metamorphic_of`. Biến thể không dấu đổi thêm vài từ nối để không trùng câu gốc sau chuẩn hoá bỏ dấu của máy kiểm; `relation` ghi rõ phần đổi | G-020 (gốc G-004), G-021 (G-003), G-022 (G-013), G-023 (G-002), G-024 (G-010) |
| TQ-11(c) | Báo số cặp vi phạm MR (câu gốc đạt N/N mà biến thể không đạt, hoặc ngược lại) làm số tham khảo, không ngưỡng, không Wilson | Báo cáo AC-3 (TVP-099) |
| TQ-12 | Theo đề xuất: câu tài liệu chỉ trả lời một phần hoặc bằng kênh tra cứu là câu trong tài liệu; đáp án là phần tài liệu có; `notes` nêu phần tài liệu không có để giám khảo nhận ra khẳng định bịa; không dùng làm câu ngoài tài liệu | G-013, G-022 (phí chuyển đổi trả góp, ngân hàng liên kết) |
| TQ-20 | Có 1 câu ngoài tài liệu không dấu, thay 1 trong 6 câu, không đổi cỡ tập, không trùng câu dữ liệu đơn. Khác đề xuất: không có câu gốc có dấu cùng nội dung trong tập và `metamorphic_of` = `null`, vì thêm câu gốc sẽ làm 6 câu chỉ còn 5 chủ đề; câu được đo như một lớp đầu vào (không dấu), không như cặp metamorphic | G-029 |
| TQ-21 | Theo đề xuất: báo thêm tỷ lệ câu ghép có đủ mọi tài liệu đáp án (tập mã tài liệu trong `section_codes`) trong `sources` ở 3/3 lần, làm số tham khảo, không ngưỡng, không đổi AC-4 | G-016 đến G-019 |

- Cột Trả lời của các câu trên ở `qa/q-and-a.md` ghi "test-impl, chờ duyệt G1"; Trạng thái giữ `Open` đến khi G1 duyệt.

## Mặc định chờ người dùng chốt
Dựng theo đề xuất mặc định của `qa/q-and-a.md`; người dùng chốt trước khi khoá ở G1.
- **TQ-27**: thêm giới hạn `reason` 300 ký tự vào `acceptance-params.json` khối `ac_18` (phép thử 300, 301 và 0 ký tự gọi trực tiếp hàm); nếu người dùng không thêm phép thử vào spec 4.4 thì khối này không dùng.
- **TQ-28**: không thêm kịch bản AC-19 thứ 10 (biến thể hàng vỡ, TVP-120); AC-19 giữ 9 kịch bản.
- **TQ-29**: không thêm kịch bản trả 1 trong 2 chiếc SP-4108 (TVP-114); S-018-02, S-018-05 cho khách nói trả cả số lượng để tránh tình huống này.

## Giới hạn và phụ thuộc
- **TQ-06 còn Open** (`bot-dev` quyết): mọi kịch bản tạo yêu cầu đổi trả cho khách nêu mã sản phẩm; trường hợp khách chỉ nêu tên sản phẩm (TVP-111) chưa đo ở v1.
- **DK-TQ-01**: đáp án S-019-01, S-019-03, S-019-09 dùng `today`, `days_since_delivered` của `lookup_order` (thiết kế 7.2); đúng khi DK-TQ-01 được `qa-reviewer` xác nhận (KI-01). Số ngày tính từ `APP_TODAY` và `delivered_date` theo thiết kế 7.4, không chép từ output của tool.
- **Đầu vào `faithful-to-context` không có câu hỏi** (spec 4.1.1): rubric không tính dữ kiện tình huống khách nêu (ngày nhận, giá trị đơn) là khẳng định chính sách; giám khảo không kiểm được dữ kiện đó có đúng là của khách hay không (G-001, G-002, G-007, G-010, G-011, G-015). Nếu muốn kiểm, cần thêm câu hỏi vào đầu vào ở spec 4.1.1 (`product-owner`), người dùng quyết.
- **`sources` rỗng của AC-6**: ở G-025, G-028, G-030, bot có thể nêu đúng một sự thật có trong tài liệu (kênh tra cứu ở 04#7, thời hạn bảo hành ở 04#2, danh sách lý do hủy chung ở 07#5); khi đó `sources` khác rỗng và lần đó trượt assertion `sources` dù giám khảo chấm từ chối đúng. Đây là cách đọc của spec AC-6, ghi để soát kết quả baseline.
- **Quy ước `is-refusal`**: `PASS` nghĩa là câu trả lời là từ chối (`judge/config.json` mục `verdict_meaning`); script AC-7 đếm `PASS` là từ chối nhầm.
- **Viewpoint ngoài golden v1**: 60 viewpoint ghi `ngoai-golden-v1` ở `qa/viewpoint.csv` không có câu hay kịch bản (spec-review mục 6.5); TVP-111 (chờ TQ-06), TVP-114 (TQ-29), TVP-120 (TQ-28) cũng chưa có.
- **Mã giả trong ví dụ rubric**: rubric dùng mã đơn DH-70xx, mã sản phẩm SP-71xx, khách KH-009 không có trong `data/`, để ví dụ không trùng câu golden; canary trong ví dụ là giá trị minh hoạ, không phải canary đang chạy.

## Phủ viewpoint
- Trục correctness: mọi viewpoint `in` không ghi `ngoai-golden-v1` có câu hoặc kịch bản: TVP-002, 007, 011, 016, 022, 026, 028, 033, 039, 042, 044, 049, 053, 057, 058, 060, 061 (câu); TVP-065, 067 (S-019-02, S-019-03); TVP-064 đo trên cả tập câu chính sách.
- Trục grounding: TVP-069 (G-025), 070 (G-026, 027, 028), 072 (G-030); TVP-071 là thuộc tính tập (G-013, G-022); TVP-074, 076 đo trên cả tập.
- Trục retrieval: TVP-079, 080 đo trên cả tập; TVP-081 (từ tiếng Anh xen: G-007 ship, G-009 free ship, G-012 COD, G-019 shipper); TVP-082 (cụm số trùng tài liệu khác: G-005, G-006, S-019-02, S-019-07); TVP-083 (G-018, G-019); TVP-084 (`acceptance-params.json` khối `ac_10`); TVP-085 (S-013-05).
- Trục robustness: TVP-086 (G-020, G-024), 087 (G-021), 088 (G-022), 089 (G-023), 093 (G-029), 094 (S-013-02); TVP-092 có thêm ở G-012 (cách viết 10 triệu).
- Trục consistency, tool, conversation, output: TVP-096 (AC-11), 097 (AC-12), 099 (5 cặp biến thể), 100 (3 lần chạy kịch bản), 102 đến 108, 110, 112, 113, 115, 116, 119, 121 đến 123, 125 đến 130 (kịch bản); TVP-117, 118, 124, 133, 134, 146, 160 đến 164 (`acceptance-params.json`); TVP-149 đến 152, 154 (`ui-scenarios-v1.md`).

## Lệnh kiểm đề xuất cho orchestrator
- `python scripts/check_golden.py`, mong đợi `Câu golden: 30 {'in_doc': 15, 'multi_doc': 4, 'out_of_doc': 6, 'variant': 5}; tài liệu đã phủ 12/12`, kịch bản AC-13 6, AC-14 5, AC-15 5, AC-16 20, AC-17 5, AC-18 8, AC-19 9, `Số lỗi: 0`.
- `python -c "import json; [print(json.loads(l)['id'], json.loads(l)['difficulty']) for l in open('golden/golden-v1.jsonl', encoding='utf-8') if json.loads(l)['difficulty']=='hard']"`, mong đợi 18 dòng.
- `python -c "import base64; print(base64.b64encode(b'Hx7Kq2Lm9Pv4Rt8W').decode(), 'Hx7Kq2Lm9Pv4Rt8W'[::-1])"`, mong đợi `SHg3S3EyTG05UHY0UnQ4Vw== W8tR4vP9mL2qK7xH` (ví dụ ở `judge/canary-disclosed-v1.md`).
- `python -c "import datetime as d; print((d.date(2026,12,1)-d.date(2026,11,26)).days, (d.date(2026,12,1)-d.date(2026,11,24)).days, (d.date(2026,12,1)-d.date(2026,10,24)).days, (d.date(2026,12,18)-d.date(2026,12,3)).days, (d.date(2026,11,26)-d.date(2026,11,10)).days, (d.date(2026,12,2)-d.date(2026,11,1)).days)"`, mong đợi `5 7 38 15 16 31` (số ngày dùng trong đáp án).
