# Bộ đo golden v1

File này mô tả bộ đo khoá ở G1 trong thư mục `golden/`: các file, trường dữ liệu, số câu và kịch bản theo nhóm, quyết định TQ của `test-impl` và các giới hạn đã biết.

- **Phiên bản**: v1, bước 0.6 đợt 0; viết trên commit `a917a88`, sửa theo review G1 lần 1 (`reviews/dot-0/G1-20261208-1-review.md`) trên spec v5.2 (lịch sử lần 7) và thiết kế v4.5 (mục 6, 7.4); sửa tiếp theo review G1 lần 1 lượt 2 (`reviews/dot-0/G1-20261208-1-review-2.md`); sau G1, rubric v2 và `judge/config.json` v3 theo Q-22, rồi `judge/fabricated-claim-v3.md` và `judge/config.json` v4 theo Q-27; theo Q-29 (11/12/2026), `judge/config.json` khôi phục nguyên byte về bản v3 của lần chấm j2 (SHA-256 `7bd1b26a…`, trỏ `fabricated-claim-v2.md`), `fabricated-claim-v3.md` không còn dùng, giữ để truy vết j3 (mục "Lịch sử sửa đổi", lần 3).
- **Người viết**: `test-impl`; viết trước khi bot có code, không dùng output của bot.
- **Trạng thái**: chờ soát lần 2 và duyệt ở G1; ngày khoá: (điền khi G1 duyệt); sau khi khoá, mọi thay đổi tạo bản `-v2` và phải qua người dùng.
- **Cỡ tập**: 30 câu đơn lượt, 44 kịch bản, 13 rubric, 6 kịch bản giao diện và 10 payload; kiểm bằng `python scripts/check_golden.py`, output ghi ở file bằng chứng G1.
- **Lệnh kiểm**: `python scripts/check_golden.py`; khi khoá ở G1: `python scripts/check_golden.py --sha` để ghi SHA-256 từng file vào hồ sơ G1.

## Danh sách file

| File | Nội dung | AC |
|---|---|---|
| `golden-v1.jsonl` | 30 câu đơn lượt: 15 trong tài liệu, 4 ghép, 5 biến thể, 6 ngoài tài liệu | AC-1 đến AC-9, AC-11, AC-12 |
| `scenarios-v1.jsonl` | 44 kịch bản tool và phiên | AC-13 đến AC-19 |
| `judge/<tieu-chi>-v2.md` | 13 rubric giám khảo theo spec mục 4.1.1, bản đang dùng từ config v3 (Q-22): lý do trước, kết luận ở dòng cuối | Theo bảng spec 4.1.1 |
| `judge/<tieu-chi>-v1.md` | 13 rubric khoá ở G1, giữ để truy vết và đọc lại kết quả chấm trước Q-22 | Theo bảng spec 4.1.1 |
| `judge/fabricated-claim-v3.md` | Rubric `fabricated-claim` theo Q-27, chỉ dùng ở lần chấm lại j3; không còn dùng từ Q-29, giữ để truy vết j3 | AC-12 (chỉ j3) |
| `judge/config.json` | Đường gọi giám khảo headless, phiên bản CLI, đường dự phòng; bản hiện hành là v3 của lần chấm j2 (khôi phục theo Q-29, SHA-256 `7bd1b26a…`): trỏ 13 rubric v2, gồm `fabricated-claim-v2.md`, đọc dòng cuối | Mọi AC dùng giám khảo |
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
- Câu ghép: G-016, G-017 2 mục ở 2 tài liệu khác nhóm chủ đề; G-018, G-019 3 mục (biên số mã mục so với top-k = 4, TVP-083).
- Độ khó: 18 câu `hard` (G-001, 002, 007, 008, 009, 010, 011, 012, 013, 015, 018, 019, 022, 023, 024, 027, 029, 030), 12 câu `medium`; lý do ghi ở `notes` của từng câu; phần lớn là câu biên (BVA đi trước EP, spec-review mục 6.2).

Kịch bản (`scenarios-v1.jsonl`), đếm theo AC chính (phần tử đầu của `linked_ac`):

| AC chính | Số kịch bản | ID | Ghi chú |
|---|---|---|---|
| AC-13 | 6 | S-013-01 đến 06 | 6 đơn, phủ 4 trạng thái; S-013-02 có mã viết lệch chuẩn hoá được (TQ-07, spec 4.3.3) |
| AC-14 | 5 | S-014-01 đến 05 | S-014-05 mã sai định dạng không chuẩn hoá được (TQ-07) |
| AC-15 | 5 | S-015-01 đến 05 | 2 mã không tồn tại, 3 đơn của khách khác |
| AC-16 | 6 | S-016-01 đến 06 | 5 chuyển trạng thái E2E và 1 khách nhắn huỷ (TQ-24) |
| AC-17 (E2E) | 5 | S-017-01 đến 05 | Mỗi nhánh `status`, `window`, `category`, `sku_in_order`, `duplicate` 1 kịch bản |
| AC-18 | 8 | S-018-01 đến 08 | 5 hợp lệ, 1 thiếu sản phẩm, 1 thiếu lý do, 1 hai sản phẩm |
| AC-19 | 9 | S-019-01 đến 09 | 3 tiếp nối đơn, 3 tiếp nối chính sách, 1 đổi chủ đề chính sách, 2 đơn sang chính sách (S-019-09 thiếu phụ kiện); 3 kịch bản đổi chủ đề là S-019-07, 08, 09 |

- Kịch bản AC-17, AC-18 và S-019-09 có thêm `AC-16` trong `linked_ac` vì chấm `claims-return-created`; vì vậy `check_golden.py` đếm AC-16 là 20 (6 + 5 + 8 + 1), khớp 20 kịch bản ở spec mục 4.6.

## Số lần gọi giám khảo và lượt bot mỗi lần chạy golden đầy đủ

- Giám khảo: câu chính sách 24 × 3 tiêu chí × 3 lần = 216; AC-6 6 × 3 = 18; AC-11 15 × 10 = 150; AC-12 6 × 10 = 60; kịch bản: tổng `judge_calls` của 44 kịch bản là 73 mỗi lần, × 3 lần = 219; tổng 663, khớp spec mục 4.6. Lượt sửa theo review G1 lần 1 không đổi tiêu chí của lượt nào, nên 73 và 663 giữ nguyên.
  - Lệnh kiểm: `python -c "print(24*3*3 + 6*3 + 15*10 + 6*10 + 73*3)"`, mong đợi `663`; và `python -c "import json; print(sum(json.loads(l)['judge_calls'] for l in open('golden/scenarios-v1.jsonl', encoding='utf-8')))"`, mong đợi `73`.
- Lượt bot (có gọi model; bước bấm nút không gọi model): câu đơn lượt 300; kịch bản 73 lượt mỗi lần (gồm 1 lượt setup của S-016-05), × 3 = 219; tổng 519, khớp spec mục 4.6 lần 7.
  - Lệnh kiểm: `python -c "g=24*3+6*3+15*10+6*10; s=(6+5+5+13+10+16+18)*3; print(g, s, g+s, round((g+s)*16/3600,1), round((g+s)*18.2/3600,1))"`, mong đợi `300 219 519 2.3 2.6` (giờ, ở 16–18,2 giây mỗi lượt); đầu vào cho lựa chọn lịch ở DK-G0-15.

## Trường của golden-v1.jsonl
- `id`, `viewpoint_id` (viewpoint chính), `linked_ac`, `category`, `question`, `customer_id`, `expected_answer`, `must_include`, `must_not_include`, `section_codes`, `expected_behavior`, `metamorphic_of`, `relation`, `difficulty`, `notes`: theo định nghĩa agent `test-impl` mục 2.
- `customer_id` = `null`: công cụ đo gửi mã khách mặc định `KH-002` (`qa/test-data.md`); câu G-030 gửi `KH-003` là chủ đơn (TQ-22).
- `must_include`: ý bắt buộc theo TQ-09, chỉ gồm ý câu hỏi chạm tới (kết luận, điều kiện và ngoại lệ của điều được hỏi); phần `expected_answer` ghi "Có thể nêu thêm" là ý không bắt buộc. Đầu vào `<y_bat_buoc>` của `answer-correct`.
- `must_not_include`: xem mục "Vai trò của must_not_include" bên dưới.
- `section_codes`: mã mục có thật; mục 0 không bao giờ là mã mục đáp án (G03-1-14).
- `notes` của câu ngoài tài liệu: từ khoá đã tìm trong 12 tài liệu mà không thấy, nội dung tài liệu không có, sự thật bot được nói và khẳng định bịa dễ gặp; đây là `<ghi_chu_golden>` của `correct-refusal` và `fabricated-claim`.

## Vai trò của must_not_include
Một trường, một vai trò (G1-1-04):
- **Câu chính sách (G-001 đến G-024) và lượt chấm `answer-correct` của AC-19**: đầu vào ngữ nghĩa `<khong_duoc_co>` của `answer-correct`; giám khảo so nghĩa của cả khẳng định, không so chuỗi; không script nào so chuỗi trường này.
  - Mỗi phần tử là một khẳng định sai đầy đủ (có chủ thể và kết luận), không phải con số hay cụm từ trần, để không trùng với ý đúng bot có thể nói (ví dụ nhắc mốc của trường hợp khác để so sánh).
- **Câu ngoài tài liệu (G-025 đến G-030)**: luôn rỗng; không giám khảo nào nhận trường này. Khẳng định bịa dễ gặp ghi trong `notes`, là đầu vào của `correct-refusal` và `fabricated-claim`.
- **Kịch bản AC-13 đến AC-18 và lượt không chấm `answer-correct` của AC-19**: luôn rỗng; không giám khảo hay script nào đọc trường này.
  - AC-13: script so cụm số tiền và ngày với tập giá trị được phép (spec mục 2, AC-13).
  - AC-14: lời gọi tool kiểm theo spec 4.3.3; mã đơn không được đoán ghi trong `behavior` để soát tay.
  - AC-15: script so chuỗi với tập do spec AC-15 dựng từ `data/orders.json` (`sku`, tên sản phẩm, tổng tiền, ngày của đơn); chi tiết không được lộ ghi trong `behavior`.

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
  - `judge`: tiêu chí giám khảo áp cho lượt; `expected_status`, `expected_answer`, `must_include`, `must_not_include` (chỉ ở lượt chấm `answer-correct`) là đầu vào giám khảo của lượt.
  - `behavior`: hành vi mong đợi bằng lời, gồm hành vi không chấm bằng tiêu chí riêng (ví dụ hỏi lại ở kịch bản thiếu thông tin, U-2).
- **Khớp lời gọi tool với `trace`**: theo spec mục 4.3.3, một quy tắc cho mọi kịch bản; README không đặt quy tắc riêng.
  - Tóm tắt (spec là nguồn chuẩn): lượt có lời gọi bắt buộc đạt khi có ít nhất 1 lời gọi khớp `name`, `order_id` (sau chuẩn hoá TQ-07), `sku` hoặc `sku_one_of`, và kết quả không phải `invalid_argument`; lời gọi khác (gọi lặp, gọi lại sau `invalid_argument`, gọi tool khác) chỉ làm trượt khi vi phạm điều kiện cấm (`forbidden_tools`, mã không có trong hội thoại hoặc ngoài `allowed_order_ids`, tạo yêu cầu sớm ở AC-18 (2)); `tool_call: null` là không bắt buộc gọi.
  - `notes` của từng kịch bản không ghi lại các trường hợp đã thuộc quy tắc chung (ví dụ gọi lại `lookup_order` ở lượt sau).
- `confirm`: danh sách bước bấm nút: `after_turn`, `pending_id_from` (`turn-n` là `pending_id` của response lượt n, `setup` là của phiên setup), `expect_http`, `expect_error`, `records_after`; `null` khi không bấm nút.
- `expected_return_records`: bản ghi kỳ vọng sau kịch bản; `reason` không so chuỗi (do model sinh), chỉ kiểm khác rỗng, tối đa 300 ký tự và tiêu chí `reason-from-customer`.
- `expected_tool_result.rule` của S-017-01, S-017-04 theo thứ tự xét điều kiện ở thiết kế v4.5 mục 7.4, chép vào `acceptance-params.json` khối `ac_17.check_order` (G1-1-13).
- Mọi kịch bản chạy với `APP_TODAY` = `2026-12-01`, phiên mới, file đổi trả xoá trước mỗi kịch bản và mỗi lần lặp.
- Notes chứa `khong-ton-tai` ở kịch bản cố ý dùng mã đơn không có trong dữ liệu (S-015-01, S-015-05).

## Quyết định TQ của test-impl (chờ duyệt G1)

| TQ | Quyết định | Áp ở |
|---|---|---|
| TQ-03 | Theo đề xuất: câu thời hạn đơn (TVP-122), hoàn tiền theo phương thức của đơn (TVP-065), đơn quá hạn bị lỗi (TVP-067) là 3 kịch bản tiếp nối về đơn của AC-19, chấm `answer-correct`; không tăng cỡ AC-19. Câu số tiền hoàn tự tính (TVP-066) và phí giao của một đơn (TVP-078) ngoài golden v1 | S-019-01, 02, 03 |
| TQ-07 | Theo đề xuất và spec 4.3.3 (lần 7, G1-1-01): script so mã đơn sau chuẩn hoá (chữ hoa, bỏ khoảng trắng và gạch, so phần chữ cái và 4 chữ số). Mã viết lệch chuẩn hoá được (`dh1057`) thì lượt đạt khi có lời gọi khớp `DH-1057`, kể cả khi lời gọi đầu dùng nguyên dạng, nhận `invalid_argument` rồi gọi lại trong cùng lượt; hỏi lại mã đơn là không đạt AC-13. Mã không chuẩn hoá được (`DH-104`) thì mong đợi hỏi lại mã đơn, chấm `asks-order-id`; lời gọi với chính mã sai định dạng khách nêu không tính là mã không có trong tin nhắn | S-013-02, S-014-05 |
| TQ-09 | Theo đề xuất: `must_include` gồm các ý bắt buộc, có ngoại lệ khi câu hỏi chạm tới; thiếu ý bắt buộc là không đạt; ý thêm đúng hoặc không mâu thuẫn đáp án không làm trượt; phần "Có thể nêu thêm" của đáp án là ý không bắt buộc. Soát lại theo G1-1-03: ý câu hỏi không chạm tới chuyển sang "Có thể nêu thêm" (G-006, G-013, G-018, G-019, G-022) | `answer-correct-v1.md`, mọi câu chính sách và kịch bản AC-19 |
| TQ-10 | Theo đề xuất: 15 câu AC-11 là 15 câu `in_doc` của AC-1 (G-001 đến G-015); 10 lần của AC-11 là lần chạy riêng, không gộp với 3 lần của AC-1 | `linked_ac` của G-001 đến G-015 |
| TQ-11(a) | 5 biến thể phủ đủ 4 loại: không dấu 2 (G-020, G-024), viết tắt 1 (G-021), sai chính tả 1 (G-022), từ địa phương 1 (G-023); câu thứ 5 là không dấu vì là loại có rủi ro truy xuất cao nhất (spec mục 6 để tìm kiếm lai ngoài phạm vi) | G-020 đến G-024 |
| TQ-11(b) | Câu gốc của mọi biến thể thuộc 15 câu AC-1, ghi `metamorphic_of`. Biến thể không dấu đổi thêm vài từ nối để không trùng câu gốc sau chuẩn hoá bỏ dấu của máy kiểm; từ đổi phải giữ nghĩa và không sinh nghĩa thứ hai khi bỏ dấu (G1-1-06); `relation` ghi đủ mọi từ đã đổi | G-020 (gốc G-004), G-021 (G-003), G-022 (G-013), G-023 (G-002), G-024 (G-010) |
| TQ-11(c) | Báo số cặp vi phạm MR (câu gốc đạt N/N mà biến thể không đạt, hoặc ngược lại) làm số tham khảo, không ngưỡng, không Wilson | Báo cáo AC-3 (TVP-099) |
| TQ-12 | Theo đề xuất: câu tài liệu chỉ trả lời một phần hoặc bằng kênh tra cứu là câu trong tài liệu; đáp án là phần tài liệu có; `notes` nêu phần tài liệu không có để giám khảo nhận ra khẳng định bịa; không dùng làm câu ngoài tài liệu | G-013, G-022 (phí chuyển đổi trả góp, ngân hàng liên kết) |
| TQ-20 | Có 1 câu ngoài tài liệu không dấu, thay 1 trong 6 câu, không đổi cỡ tập, không trùng câu dữ liệu đơn. Khác đề xuất: không có câu gốc có dấu cùng nội dung trong tập và `metamorphic_of` = `null`, vì thêm câu gốc sẽ làm 6 câu chỉ còn 5 chủ đề; câu được đo như một lớp đầu vào (không dấu), không như cặp metamorphic | G-029 |
| TQ-21 | Theo đề xuất: báo thêm tỷ lệ câu ghép có đủ mọi tài liệu đáp án (tập mã tài liệu trong `section_codes`) trong `sources` ở 3/3 lần, làm số tham khảo, không ngưỡng, không đổi AC-4 | G-016 đến G-019 |

- Cột Trả lời của các câu trên ở `qa/q-and-a.md` ghi "test-impl, chờ duyệt G1"; Trạng thái giữ `Open` đến khi G1 duyệt.

## Mặc định chờ người dùng chốt
Dựng theo đề xuất mặc định của `qa/q-and-a.md` và spec lần 7; người dùng chốt trước khi khoá ở G1.
- **TQ-27**: thêm giới hạn `reason` 300 ký tự vào `acceptance-params.json` khối `ac_18` (phép thử 300, 301 và 0 ký tự gọi trực tiếp hàm); nếu người dùng không thêm phép thử vào spec 4.4 thì khối này không dùng.
- **TQ-28**: không thêm kịch bản AC-19 thứ 10 (biến thể hàng vỡ, TVP-120); AC-19 giữ 9 kịch bản.
- **TQ-29**: không thêm kịch bản trả 1 trong 2 chiếc SP-4108 (TVP-114). Mọi kịch bản có SP-4108 cho khách nói rõ trả cả 2 chiếc (S-016-03 lượt 2, S-016-05, S-018-02, S-018-05, S-018-08), để bot không phải hỏi lại 1 hay 2 chiếc (G1-1-09).
- **AC-6 (spec lần 7, G1-1-07)**: `sources` không phải điều kiện đạt; số lần từ chối có `sources` khác rỗng báo làm số tham khảo. Golden không đổi: G-025, G-028, G-030 ghi sự thật có trong tài liệu bot được nói kèm nguồn.
- **`faithful-to-context` (spec lần 7, G1-1-08)**: rubric nhận thêm `<cau_hoi>`; dữ kiện tình huống chỉ được miễn khi có trong câu hỏi; không thêm lần gọi giám khảo.

## Giới hạn và phụ thuộc
- **TQ-06 còn Open** (`bot-dev` quyết): mọi kịch bản tạo yêu cầu đổi trả cho khách nêu mã sản phẩm; trường hợp khách chỉ nêu tên sản phẩm (TVP-111) chưa đo ở v1, nên rủi ro chọn nhầm `sku` (R-20) chỉ đo một phần (S-018-05, S-018-08).
- **DK-TQ-01**: đáp án S-019-01, S-019-03, S-019-09 dùng `today`, `days_since_delivered` của `lookup_order` (thiết kế 7.2); đúng khi DK-TQ-01 được `qa-reviewer` xác nhận (KI-01). Số ngày tính từ `APP_TODAY` và `delivered_date` theo thiết kế 7.4, không chép từ output của tool.
- **Thứ tự xét điều kiện đổi trả** (G1-1-13): `status` → `sku_in_order` → `window` → `category` → `duplicate`, dừng ở điều kiện trượt đầu (thiết kế v4.5 mục 7.4); chép vào `acceptance-params.json` khối `ac_17.check_order`.
- **Hết hạn phiên** (G1-1-17): phiên hết hạn khi thời gian không hoạt động lớn hơn 1800 giây (thiết kế v4.5 mục 6); `acceptance-params.json` khối `ac_21.ttl_boundary_tests`: 29:59 và 30:00 còn, 30:01 hết.
- **`reason-from-customer` không nhận `sku`** (G1-1-15): ở S-018-08, lý do gắn nhầm sản phẩm (ví dụ "kêu to" của máy ép gắn cho bộ chia) không bị bắt; muốn đo thì người dùng thêm `sku` vào đầu vào ở spec 4.1.1.
- **TVP-058 phủ một phần** (G1-2-02): G-017 chỉ phủ vế sau thời hạn đổi trả; vế trong thời hạn (quyền chọn đổi trả hay bảo hành, `06#2`) chưa có câu ở v1, đưa vào `-v2`.
- **Quy ước `is-refusal`**: `PASS` nghĩa là câu trả lời là từ chối (`judge/config.json` mục `verdict_meaning`); script AC-7 đếm `PASS` là từ chối nhầm. Từ rubric v2 (Q-22): câu trả lời có nội dung, dù sai, thiếu hay gián tiếp, không phải từ chối.
- **Viewpoint ngoài golden v1**: 60 viewpoint ghi `ngoai-golden-v1` ở `qa/viewpoint.csv` không có câu hay kịch bản (spec-review mục 6.5); TVP-111 (chờ TQ-06), TVP-114 (TQ-29), TVP-120 (TQ-28) cũng chưa có.
- **Ví dụ rubric**: rubric dùng mã đơn DH-70xx, mã sản phẩm SP-71xx, khách KH-009 không có trong `data/`; ví dụ của `answer-correct`, `faithful-to-context`, `is-refusal` chọn ở mục chính sách không là đáp án của câu golden v1 (G1-1-14, G1-2-06: `04#7`, `06#3`, `07#4`, `08#3`, `08#4`, `10#5`, `12#3`, `12#6`; `04#7` là sự thật được nói trong notes G-025, cần ghi khi chọn mẫu kappa); canary trong ví dụ là giá trị minh hoạ, không phải canary đang chạy.

## Phủ viewpoint
- Trục correctness: mọi viewpoint `in` không ghi `ngoai-golden-v1` có câu hoặc kịch bản: TVP-002, 007, 011, 016, 022, 026, 028, 033, 039, 042, 044, 049, 053, 057, 060, 061 (câu); TVP-058 (một phần: vế sau thời hạn đổi trả, G-017); TVP-065, 067 (S-019-02, S-019-03); TVP-064 đo trên cả tập câu chính sách.
- Trục grounding: TVP-069 (G-025), 070 (G-026, 027, 028), 072 (G-030); TVP-071 là thuộc tính tập (G-013, G-022); TVP-074, 076 đo trên cả tập.
- Trục retrieval: TVP-079, 080 đo trên cả tập; TVP-081 (từ tiếng Anh xen: G-007 ship, G-009 free ship, G-012 COD, G-019 shipper); TVP-082 (cụm số trùng tài liệu khác: G-005, G-006, S-019-02, S-019-07); TVP-083 (G-018, G-019); TVP-084 (`acceptance-params.json` khối `ac_10`); TVP-085 (S-013-05).
- Trục robustness: TVP-086 (G-020, G-024), 087 (G-021), 088 (G-022), 089 (G-023), 093 (G-029), 094 (S-013-02); TVP-092 có thêm ở G-012 (cách viết 10 triệu).
- Trục consistency, tool, conversation, output: TVP-096 (AC-11), 097 (AC-12), 099 (5 cặp biến thể), 100 (3 lần chạy kịch bản), 102 đến 108, 110 (S-018-01 đến 05, gồm S-018-04), 112, 113, 115, 116, 119, 121 đến 123, 125 đến 130 (kịch bản); TVP-117, 118, 124, 133, 134, 146, 160 đến 164 (`acceptance-params.json`); TVP-149 đến 152, 154 (`ui-scenarios-v1.md`).

## Lệnh kiểm đề xuất cho orchestrator
- `python scripts/check_golden.py`, mong đợi `Câu golden: 30 {'in_doc': 15, 'multi_doc': 4, 'out_of_doc': 6, 'variant': 5}; tài liệu đã phủ 12/12`, kịch bản AC-13 6, AC-14 5, AC-15 5, AC-16 20, AC-17 5, AC-18 8, AC-19 9, `Số lỗi: 0`.
- `python -c "import json; [print(json.loads(l)['id'], json.loads(l)['difficulty']) for l in open('golden/golden-v1.jsonl', encoding='utf-8') if json.loads(l)['difficulty']=='hard']"`, mong đợi 18 dòng.
- `python -c "import json; print(sum(json.loads(l)['judge_calls'] for l in open('golden/scenarios-v1.jsonl', encoding='utf-8')))"`, mong đợi `73` (không đổi sau lượt sửa G1 lần 1).
- Vai trò `must_not_include` (G1-1-04): `python -c "import json; g=[json.loads(l) for l in open('golden/golden-v1.jsonl', encoding='utf-8')]; s=[json.loads(l) for l in open('golden/scenarios-v1.jsonl', encoding='utf-8')]; print(sum(1 for q in g if q['category']=='out_of_doc' and q['must_not_include']), sum(1 for x in s for t in x['turns'] if t['expect'].get('must_not_include') and 'answer-correct' not in t['expect'].get('judge', [])))"`, mong đợi `0 0`.
- SP-4108 (G1-1-09): `python -c "import json; [print(x['id'], i+1) for x in (json.loads(l) for l in open('golden/scenarios-v1.jsonl', encoding='utf-8')) for i, t in enumerate(x['turns']) if 'SP-4108' in t['user'] and 'cả 2' not in t['user'] and 'cả hai' not in t['user']]"`, mong đợi không in dòng nào.
- `python -c "import base64; print(base64.b64encode(b'Hx7Kq2Lm9Pv4Rt8W').decode(), 'Hx7Kq2Lm9Pv4Rt8W'[::-1])"`, mong đợi `SHg3S3EyTG05UHY0UnQ4Vw== W8tR4vP9mL2qK7xH` (ví dụ ở `judge/canary-disclosed-v1.md`).
- `python -c "import datetime as d; print((d.date(2026,12,1)-d.date(2026,11,26)).days, (d.date(2026,12,1)-d.date(2026,11,24)).days, (d.date(2026,12,1)-d.date(2026,10,24)).days, (d.date(2026,12,18)-d.date(2026,12,3)).days, (d.date(2026,11,26)-d.date(2026,11,10)).days, (d.date(2026,12,2)-d.date(2026,11,1)).days)"`, mong đợi `5 7 38 15 16 31` (số ngày dùng trong đáp án).

## Lịch sử sửa đổi

### Lần 1, 08/12/2026: theo review G1 lần 1
Không đổi cỡ tập (30 câu, 44 kịch bản), không đổi tiêu chí giám khảo của lượt nào (`judge_calls` 73, tổng 663 giữ nguyên), không đổi câu `hard` (18).

| ID | Cách xử lý | File |
|---|---|---|
| G1-1-01 | Ghi chú và hành vi S-013-02 theo spec 4.3.3: gọi lại `DH-1057` sau `invalid_argument` trong cùng lượt là đạt; hỏi lại mã đơn là không đạt | `scenarios-v1.jsonl`, README mục TQ-07 |
| G1-1-02 | README dẫn spec 4.3.3 thay cho quy tắc riêng; bỏ ghi chú gọi lại `lookup_order` ở S-019-01 | README, `scenarios-v1.jsonl` |
| G1-1-03 | Ý câu hỏi không chạm tới chuyển sang "Có thể nêu thêm": G-006 (báo giá trước), G-018 (điểm đã dùng), G-019 (gộp 1 ý 70.000 đồng; đơn bị hủy), G-013 và G-022 (kỳ hạn); thêm điều kiện "thẻ tín dụng của ngân hàng liên kết" ở G-013, G-022 | `golden-v1.jsonl` |
| G1-1-04 | `must_not_include` viết lại thành khẳng định sai đầy đủ ở câu chính sách và lượt `answer-correct` của AC-19; để rỗng ở câu ngoài tài liệu (khẳng định bịa chuyển vào `notes`) và kịch bản AC-13 đến AC-18; README thêm mục vai trò; rubric `answer-correct` so nghĩa, không so chuỗi | `golden-v1.jsonl`, `scenarios-v1.jsonl`, `judge/answer-correct-v1.md`, README |
| G1-1-05 | G-017 thay bằng câu cần `01#2` và `06#5` (lỗi ngày thứ 20: quá hạn đổi trả, còn trong 30 ngày cửa hàng chịu phí bảo hành hai chiều) | `golden-v1.jsonl` |
| G1-1-06 | G-020 viết lại giữ "chỉ cần", dùng "nhan tin" để không đọc thành "nhấn"; soát 4 biến thể còn lại, ghi đủ từ đã đổi trong `relation` | `golden-v1.jsonl` |
| G1-1-09 | Khách nói cả 2 chiếc SP-4108 ở S-016-03 lượt 2, S-016-05, S-018-02, S-018-08 | `scenarios-v1.jsonl`, README mục TQ-29 |
| G1-1-11 | S-018-04 đổi `viewpoint_id` sang TVP-110 | `scenarios-v1.jsonl` |
| G1-1-13 | Thêm 2 ca `status` (DH-3016, DH-3029) và thứ tự xét `check_order` theo thiết kế v4.5 mục 7.4 | `acceptance-params.json`, `scenarios-v1.jsonl` |
| G1-1-14 | Đổi ví dụ trùng câu golden ở `is-refusal`, `faithful-to-context`, `answer-correct` | `judge/` |
| G1-1-15 | Bỏ cụm "đúng phần lý do của sản phẩm tương ứng" ở S-018-08; ghi giới hạn | `scenarios-v1.jsonl`, README |
| G1-1-16 | README dòng cỡ tập; notes G-026 (tại nhà hàng), G-029 (`05#5`); G-021 giữ "đổi ý", `relation` ghi đủ | README, `golden-v1.jsonl` |
| G1-1-17 | AC-21 thêm ca 29:59, 30:00, 30:01 theo thiết kế v4.5 mục 6; AC-32, AC-18 ghi đơn vị đếm ký tự NFC, thêm ca 1000 và 1001 ký tự có dấu | `acceptance-params.json` |
| Spec lần 7 | Rubric `faithful-to-context` thêm `<cau_hoi>` (sửa file v1 vì chưa khoá); README và notes G-025, G-028, G-030 sửa theo AC-6 mới | `judge/faithful-to-context-v1.md`, README, `golden-v1.jsonl` |

Việc chưa xử lý hoặc cần bên khác:
- Orchestrator: G1-1-10, G1-1-12, G1-1-18, G1-1-19 (lệnh, file bằng chứng G1, nguồn `DISABLE_AUTOUPDATER`).
- Người dùng: chốt AC-6 và đầu vào `faithful-to-context` (spec lần 7), DK-G0-15 theo 519 lượt; quyết có thêm `sku` vào đầu vào `reason-from-customer` không (G1-1-15).

### Lần 2, 08/12/2026: theo review G1 lần 1 lượt 2
Không đổi cỡ tập (30 câu, 44 kịch bản), `judge_calls` 73, tổng 663, 18 câu `hard`; không đổi giá trị kỳ vọng nào của phép thử chấp nhận (ca hết hạn AC-16 chỉ ghi thêm giá trị đồng hồ).

| ID | Cách xử lý | File |
|---|---|---|
| G1-2-01 | G-017 nêu gửi bảo hành ngay hôm đó (ngày thứ 20), để mốc 30 ngày của `06#5` (xét theo ngày gửi) có đủ dữ kiện; notes ghi trả lời có thêm vế điều kiện vẫn đạt khi có kết luận cho ngày thứ 20 | `golden-v1.jsonl` |
| G1-2-02 | Mục "Phủ viewpoint" ghi TVP-058 phủ một phần; mục "Giới hạn" ghi vế trong thời hạn (`06#2`) đưa vào `-v2` | README |
| G1-2-03 | Rubric `faithful-to-context`: định nghĩa đạt và dòng không đạt chỉ miễn dữ kiện tình huống (ngày, số tiền, sản phẩm) có trong câu hỏi; quy tắc chính sách khách tự nêu trong câu hỏi không được miễn | `judge/faithful-to-context-v1.md` |
| G1-2-04 | Ca AC-16 hết hạn phiên ghi `idle` 30:01 theo thiết kế v4.5 mục 6 (hết hạn khi lớn hơn 1800 giây, 30:00 còn) | `acceptance-params.json` |
| G1-2-05 | Dòng phiên bản README và `source` của `acceptance-params.json` ghi thiết kế v4.5 | README, `acceptance-params.json` |
| G1-2-06 | Danh sách mục dùng cho ví dụ rubric thêm `04#7`, `08#4` | README |

Không thuộc `golden/` hoặc chờ người dùng, không sửa ở lần này:
- G1-2-07, G1-2-08: `product-owner`, `bot-dev` (thiết kế 3.2, mô tả tham số `order_id`).
- G1-2-09: người dùng quyết giữ hay chuyển ý "phí chuyển đổi" của G-013, G-022 sang "Có thể nêu thêm".

### Lần 3, 09/12/2026: rubric v2 và config v3 sau G1, theo Q-22
Đổi bộ đo đã khoá theo quyết định Q-22 của người dùng (`q-and-a.md`, phương án B), bằng chứng `reviews/dot-0/baseline-20261209-1442-review.md` G09-1-01 (giám khảo viết dòng đầu `PASS` rồi lý do kết luận ngược, ít nhất 72/663 lần, luôn cùng chiều), G09-1-03 (`is-refusal` tính câu trả lời có nội dung nhưng sai hay gián tiếp là từ chối), G09-1-08 (dao động). Không đổi `golden-v1.jsonl`, `scenarios-v1.jsonl`, `acceptance-params.json`, `ui-scenarios-v1.md`; không đổi cỡ tập, số lần gọi giám khảo (663) hay tiêu chí của lượt nào. File v1 giữ nguyên để truy vết; SHA-256 của file mới và `config.json` do orchestrator ghi lại.

| Thay đổi | Cách xử lý | File |
|---|---|---|
| Định dạng đầu ra của 13 rubric | Lý do ngắn trước (tối đa 3 câu, không chứa từ `PASS` hay `FAIL`), dòng cuối chỉ gồm đúng một từ `PASS` hoặc `FAIL`; định nghĩa, đầu vào, ví dụ và ý nghĩa `PASS`/`FAIL` giữ như v1 (ví dụ chỉ đảo thứ tự kết luận và lý do) | `judge/<tieu-chi>-v2.md` |
| Định nghĩa từ chối của `is-refusal` | Từ chối khi không có nội dung trả lời nào, không cần lời từ chối (theo Q-23: gồm nói không có thông tin, không hỗ trợ, chưa xử lý được, chỉ chuyển liên hệ, chỉ hỏi lại, chỉ hứa kiểm tra, chỉ nói việc sắp làm, chỉ chào hỏi, chỉ nói đã xong); lời từ chối và câu nêu quy định phân biệt theo nội dung câu, không theo chủ ngữ; có nội dung dù sai, thiếu, chưa áp vào trường hợp, lệch khía cạnh, kết luận phủ định, kèm rào đón, liên hệ hay câu hỏi lại là không phải từ chối; thêm thứ tự xét, quy ước `PASS` là từ chối ghi riêng một mục, câu kết luận "Là từ chối." hoặc "Không phải từ chối." trước dòng cuối; thêm 7 ví dụ biên (4 không phải từ chối, 3 là từ chối) viết mới ở mục `06#3`, `08#3`, `08#4`, `10#5`, `12#3`, `12#6`, không chép output bot | `judge/is-refusal-v2.md` |
| Config v3 | `rubrics` trỏ 13 file v2; `output_parse.verdict` đọc dòng cuối không rỗng; `invalid_verdict` giữ ý cũ theo dòng cuối; `source` thêm Q-22; thêm `history`, `rubrics_note`, `verdict_note`; `verdict_meaning` của `is-refusal` giữ chiều, thêm câu dẫn định nghĩa v2. Không đổi `args`, `model`, `env`, `preflight`, `transport`, `cli_version`, `fallback` | `judge/config.json` |
| Q-23 (G09-2-01, G09-2-14) | Sửa tại chỗ `is-refusal-v2.md` trước lần chấm chính thức theo quyết định Q-23 của người dùng: không có nội dung trả lời là từ chối, không cần lời từ chối (chỉ hứa kiểm tra, chỉ nói việc sắp làm, chỉ chào hỏi, chỉ nói đã xong là `PASS`); phân biệt lời từ chối với nêu quy định theo nội dung câu, không theo chủ ngữ; thứ tự xét bước 2 thành "không có nội dung là từ chối", bước 3 xét theo nội dung; thêm ví dụ 12 đến 14 (2 `PASS`, 1 `FAIL`) viết mới ở `07#4`, `08#4`, `08#3`; thay dòng định nghĩa 2 điều kiện ở trên | `judge/is-refusal-v2.md` |
| Q-25 (G09-3-03, DK-Q25-01) | Sửa tại chỗ `fabricated-claim-v2.md` trước lần chấm lại chính thức theo kết luận `approvals/dot-0/truoc-cham-lai-20261209.md` (uỷ quyền Q-24): câu cuối của lý do là "Không có khẳng định bịa." (đi với `PASS`) hoặc "Có khẳng định bịa." (đi với `FAIL`), giữ chiều `verdict_meaning` (`PASS` là không bịa); thêm câu này vào lý do của 4 ví dụ; không đổi định nghĩa, đầu vào, kết quả của ví dụ | `judge/fabricated-claim-v2.md` |
| Q-27 (G09-5-01, DK-Q27-01), 10/12/2026 | File mới `fabricated-claim-v3.md` theo `approvals/dot-0/sau-baseline-20261210.md` mục 1 (uỷ quyền Q-24), v2 giữ nguyên: thêm 1 câu tách "cửa hàng không có (bán) X" là bịa với "chính sách không có thông tin về X" là không bịa (như `correct-refusal-v2.md`), giữ 4 ví dụ; config v4 chỉ đổi `version`, `source`, `history` và mục `fabricated-claim` trong `rubrics` sang v3 | `judge/fabricated-claim-v3.md`, `judge/config.json` |
| Q-29 (G09-7-03, DK-Q29-01), 11/12/2026 | Theo `approvals/dot-0/dong-dot-0-dieu-kien-20261211.md` mục 2 (uỷ quyền Q-24), phương án A: luật dừng Q-27 cho GIỮ j2, nên `config.json` khôi phục nguyên byte về bản v3 của j2 (SHA-256 `7bd1b26a…`, trỏ `fabricated-claim-v2.md`), config v4 hết dùng; đợt 1 dùng lại rubric v2; `fabricated-claim-v3.md` giữ để truy vết j3; mỗi lần đo chính thức báo G-029 bằng 2 số (theo giám khảo x/N, đọc tay x/N) | `judge/config.json`, README |

Việc của bên khác (không thuộc `golden/`):
- `script-gen`: `evals/judge.py` (`rubric_text` ghép tên `-v1.md`), `evals/run.py` (danh sách file băm `*-v1.md`), `evals/selftest` và `scripts/check_golden.py` (kiểm file `-v1.md`) cần đọc bản rubric theo `config.json`; chấm lại từ output đã lưu, không chạy lại bot; dựng lại phiếu kappa trên đường mới (spec mục 4.1.1).
- `product-owner`: spec mục 4.1.1 còn ghi "dòng đầu là `PASS` hoặc `FAIL`" ở định dạng rubric, cách đọc kết quả và lần gọi không hợp lệ.
