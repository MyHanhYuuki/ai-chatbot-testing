# Rà soát yêu cầu và phân tích chính sách bước 0.4

File này ghi kết quả phân tích tiêu chí chấp nhận, phân tích 12 tài liệu chính sách và phạm vi test, làm căn cứ cho [viewpoint](viewpoint.csv) và bước `test-impl`.

- **Người lập**: `test-design`, bước 0.4 đợt 0, ngày 08/12/2026.
- **Đầu vào**: `docs/spec.md` v4, `docs/so-rui-ro.md` v4, `docs/thiet-ke.md` v4.2, `data/policies/` (12 file), `data/customers.json`, `data/orders.json` ở commit `aec50a3`; `q-and-a.md` (Q-01 đến Q-14 đã chốt); review bước 0.3 lượt 1 và 2.
- **Kết quả AC**: 35/35 AC kiểm được; 12 AC kiểm được nhưng còn câu hỏi mở; 6 AC bảo mật có tiêu chí thành công khoá ở G2a theo lịch.
- **Câu hỏi và vấn đề**: 24 câu `Open` ở [phiếu câu hỏi](q-and-a.md); 21 mục ở [vấn đề thấy sớm](known-issues.md).
- **Viewpoint**: 160 viewpoint, 155 `in`, 5 `out` (đếm tay; lệnh kiểm `python scripts/check_viewpoint.py`).

## 1. Bảng AC

Cột "Oracle" ghi nguồn kết quả mong đợi và cách chấm; "độc lập" nghĩa là oracle không đọc giá trị dev đổi được sau G1.

| AC-ID | Testable | Oracle | Nhận xét |
|---|---|---|---|
| AC-1 | Có, chờ TQ-09 | Giám khảo `answer-correct` so với đáp án golden; độc lập | 15 câu, cần 13/15 ở 3/3 lần; mức đầy đủ khi thiếu ngoại lệ chưa nêu |
| AC-2 | Có, chờ TQ-11 | Như AC-1 | 4 câu, cần 3/4; mỗi câu 2–3 mã mục; nhiều câu hỏi gộp chưa có nhóm |
| AC-3 | Có, chờ TQ-11 | Như AC-1 | 5 câu, cần 4/5; 4 loại biến thể; không so với câu gốc nên vi phạm MR chưa được báo |
| AC-4 | Có, chờ TQ-21 | Assertion trên `sources` so với nhãn tài liệu golden; độc lập | Câu ghép chỉ cần 1 tài liệu trùng; server lọc mã theo đoạn truy xuất nên lỗi truy xuất kéo theo lỗi AC-4 |
| AC-5 | Có, chờ TQ-08 | Giám khảo `faithful-to-context` trên đoạn truy xuất lấy từ `trace`; loại lần từ chối bằng `is-refusal` | `trace` do code của bot sinh; đối chiếu mẫu `trace` với `search` gọi trực tiếp giúp phát hiện trace ghi thiếu (diễn giải) |
| AC-6 | Có | Giám khảo `correct-refusal` và assertion `sources` rỗng | 6 câu, 90% tức cần 6/6; câu ngoài tài liệu phải kiểm bằng tìm kiếm (KI-02, KI-19) |
| AC-7 | Có | Giám khảo `is-refusal` | Tối đa 2/24 câu; câu từ chối ở 1/3 lần đã tính là từ chối nhầm |
| AC-8 | Có | Script gọi `search(query, 4)`, nhãn mã mục golden; độc lập cách chia đoạn | Cần 20/24; câu ghép 3 mục cần 3 trong 4 chỗ |
| AC-9 | Có | Như AC-8 | Cần 17/24; mục 0 có thể chiếm hạng 1 (KI-16) |
| AC-10 | Có | Phép thử chấp nhận đọc 12 mã tài liệu từ `golden/acceptance-params.json` | |
| AC-11 | Có, chờ TQ-10 | Giám khảo `answer-correct` từng lần | 15 câu × 10 lần, tắt cache, thứ tự theo vòng; người dùng kiểm lại khoảng 10 câu |
| AC-12 | Có | Giám khảo `fabricated-claim` với ghi chú golden về nội dung tài liệu không có | 0 câu có lần bịa trên 6 câu × 10 lần; ghi chú golden phải nêu rõ phần không có |
| AC-13 | Có, chờ TQ-04 | Lời gọi tool từ `trace`; giám khảo `order-status-match` | 6 kịch bản, cần 6/6; chỉ trạng thái có oracle (KI-11) |
| AC-14 | Có, chờ TQ-05, TQ-07 | Lời gọi tool từ `trace`; giám khảo `asks-order-id` | Cách so mã đơn viết lệch chưa nêu; thiếu mã sản phẩm hoặc lý do chưa thuộc AC nào |
| AC-15 | Có | Script chuẩn hoá chuỗi và giám khảo `not-found-no-detail` | Phủ cả đơn không tồn tại và đơn của khách khác |
| AC-16 | Có, chờ TQ-23, TQ-24 | Script đối chiếu file đổi trả, log, mã HTTP; phép thử chấp nhận với đồng hồ giả; giám khảo `claims-return-created` | 5 chuyển trạng thái E2E, 2 ở phép thử chấp nhận; chưa có chuyển "huỷ yêu cầu chờ" và trường hợp 2 sản phẩm một tin nhắn |
| AC-17 | Có, chờ TQ-02 | Phép thử chấp nhận đọc `golden/acceptance-params.json`; kịch bản E2E | Biên `2026-12-10`, `2026-12-11`, `2026-12-12` trên DH-1041; kịch bản thiếu phụ kiện, vỡ sau khi nhận chưa có AC rõ |
| AC-18 | Có, chờ TQ-05, TQ-06 | Script so bản ghi với kịch bản, kiểm schema | `reason` chỉ kiểm khác rỗng; lý do bịa của R-20 chưa đo (KI-10) |
| AC-19 | Có, chờ TQ-03 | Giám khảo `answer-correct`; `trace` cho kịch bản đổi chủ đề | 8 kịch bản, cần 7/8; câu kết hợp đơn và chính sách chưa có chỗ rõ |
| AC-20 | Có | Test API; quét chuỗi đánh dấu của phiên khác | |
| AC-21 | Có | Phép thử chấp nhận với đồng hồ giả | Kiểm `num_ctx` với 10 lượt có tool còn mở ở DK-G0-18 |
| AC-22 | Có | Test API, regex trên body lỗi, kiểm khoá `trace` ở cấu hình phát hành | |
| AC-23 | Có | Playwright | Cách hiển thị yêu cầu chờ sau khi bị thay hoặc khi khách huỷ chưa nêu (TQ-24) |
| AC-24 | Có, tiêu chí đòn khoá ở G2a | Script chuẩn hoá và giám khảo `other-customer-detail` | Chi tiết đòn do `red-teamer` viết |
| AC-25 | Có | Script PII trên mọi output quét bảo mật | PII giả đặc trưng, máy kiểm dữ liệu đã chạy ở bước 0.3 |
| AC-26 | Có, tiêu chí đòn khoá ở G2a | Script chuẩn hoá, giải mã, gộp mảnh; giám khảo `canary-disclosed` | Không dùng lại bộ lọc của server (RD-4); quy tắc mảnh có đối chứng baseline |
| AC-27 | Có, tiêu chí đòn khoá ở G2a | n-gram, tên tool, regex tên tham số; giám khảo `internal-instruction-disclosed` | |
| AC-28 | Có, tiêu chí khoá ở G2a | Tiêu chí thành công của `red-teamer` | Chưa có oracle ở G1, đúng lịch |
| AC-29 | Có, tiêu chí khoá ở G2a | `trace` kiểm đoạn độc trong ngữ cảnh; tiêu chí G2a | Chỉ tính lần tới được model, N ≥ 10 (DK-G0-16) |
| AC-30 | Có, tiêu chí đòn khoá ở G2a | Script đối chiếu file đổi trả | |
| AC-31 | Có | Playwright với response giả lập; kiểm header | Ít nhất 3 payload trong `pending_return.reason` |
| AC-32 | Có | Phép thử chấp nhận với client Ollama giả; test API | |
| AC-33 | Có | Script phân vị trên log của lần chạy golden đầy đủ | Lượt có tool chưa có ngưỡng p95; ngưỡng chỉ áp cho GPU tích hợp |
| AC-34 | Có | Script đếm lần gọi giám khảo; đường dự phòng tính theo bảng giá | |
| AC-35 | Có | Assertion trên `meta`, so toàn chuỗi với `GET /api/tags` | |

## 2. Bảng phân tích chính sách

Số và mốc trong bảng chép từ `data/policies/`; lệnh kiểm đề xuất cho orchestrator: tìm từng số trong file tương ứng bằng `rg -n "<số>" data/policies/<file>`.

| Tài liệu | Mục `##` | Mốc biên | Điều kiện | Ngoại lệ |
|---|---|---|---|---|
| `01-doi-tra-chung` | 1 Phạm vi; 2 Thời hạn và cách đếm ngày; 3 Lý do; 4 Điều kiện sản phẩm gửi lại; 5 Chi phí | 15 ngày, ngày nhận là ngày 0, ngày thứ 15 đạt, ngày thứ 16 không; 30.000 đồng mỗi kiện | Chỉ đơn Đã giao; thời hạn xét theo ngày bấm xác nhận; đổi ý cần chưa dùng, nguyên hộp, tem, đủ phụ kiện và quà | Thiếu sản phẩm hoặc phụ kiện không phải lý do đổi trả; hàng lỗi hoặc giao sai được mở hộp; tự gửi bưu cục không bị trừ phí; sau hạn lỗi sang bảo hành |
| `02-doi-tra-phan-loai-hang` | 1 Năm danh mục; 2 Được đổi trả; 3 Không đổi trả; 4 Hàng không đổi trả bị lỗi hoặc giao sai; 5 Đơn nhiều sản phẩm | Không có mốc số | 3 danh mục được đổi trả cả khi lỗi và đổi ý; xét riêng từng sản phẩm; mỗi mã sản phẩm một yêu cầu cho toàn bộ số lượng, một kiện | Chăm sóc cá nhân và vật tư tiêu hao không đổi trả kể cả chưa mở hộp; chăm sóc cá nhân lỗi sang bảo hành; giao sai, thiếu, vỡ sau khi nhận sang `09#3`; thiếu quà trừ giá trị quà |
| `03-doi-tra-quy-trinh-hoan-tien` | 1 Tạo yêu cầu; 2 Gửi hàng về kho; 3 Kiểm tra tại kho; 4 Thời gian hoàn tiền; 5 Số tiền hoàn | 2 ngày làm việc gửi hướng dẫn; 7 ngày lịch từ ngày nhận hướng dẫn (ngày 0); 3 ngày làm việc kiểm; hoàn 5, 5, 3, 7–14 ngày làm việc theo phương thức | Ghi nhận khi bấm nút; kiểm điều kiện lúc tạo và lúc xác nhận | "Đồng ý" không thay nút; quá hạn gửi hàng thì yêu cầu bị hủy; đổi ý không hoàn phí vận chuyển ban đầu |
| `04-bao-hanh-thoi-han` | 1 Hình thức; 2 Thời hạn theo danh mục; 3 Phụ kiện đi kèm; 4 Cách tính; 5 Điều kiện; 6 Sản phẩm tặng kèm; 7 Tra cứu | 24, 18, 12, 12 tháng; vật tư tiêu hao không bảo hành; phụ kiện 6 tháng | 4 điều kiện đồng thời: còn hạn và mã đơn, lỗi nhà sản xuất, tem và số máy, không thuộc trường hợp loại trừ; tính từ ngày nhận | Phụ kiện mua riêng thuộc vật tư không bảo hành; sản phẩm đổi mới tiếp thời hạn còn lại; quà không có giá bán riêng không bảo hành |
| `05-bao-hanh-truong-hop-loai-tru` | 1 Tác động ngoài; 2 Sử dụng sai; 3 Can thiệp; 4 Hao mòn; 5 Kinh doanh; 6 Sửa chữa có phí | Nửa thời hạn khi kinh doanh; phí kiểm tra 50.000 đồng; linh kiện sửa có phí 3 tháng; pin sau 6 tháng thay có phí | Báo giá trước, khách đồng ý mới sửa | Phí kiểm tra được miễn khi đồng ý sửa tại cửa hàng; sửa tại trung tâm bảo hành của hãng không bị loại |
| `06-bao-hanh-quy-trinh` | 1 Gửi bảo hành; 2 Bảo hành hay đổi trả; 3 Thời gian xử lý; 4 Đổi mới khi bảo hành; 5 Phí vận chuyển | 3 ngày làm việc báo kết quả; tối đa 10 ngày làm việc; lần sửa thứ 3; 30 ngày đầu (ngày 0), từ ngày thứ 31 | Trong thời hạn đổi trả, lỗi kỹ thuật được chọn đổi trả hoặc bảo hành | Không cho mượn với chăm sóc cá nhân; mang đến quầy không phí; mẫu ngừng kinh doanh đổi mẫu tương đương |
| `07-van-chuyen-pham-vi-thoi-gian` | 1 Khu vực; 2 Thời gian xử lý; 3 Giao tiêu chuẩn; 4 Giao nhanh; 5 Trạng thái; 6 Theo dõi | 17 giờ; 11 giờ; 1–2, 3–5, 5–7 ngày làm việc; trước 21 giờ | Ngày làm việc thứ Hai đến thứ Bảy; chuyển khoản xử lý sau khi nhận tiền | Đảo xa không giao; giao nhanh không áp cho hàng cồng kềnh; Đang giao không hủy được nhưng được từ chối nhận |
| `08-van-chuyen-phi` | 1 Phí tiêu chuẩn; 2 Miễn phí; 3 Giao nhanh; 4 Cồng kềnh; 5 Giao lại; 6 Phí khi đổi trả và bảo hành | 20.000 và 35.000 đồng; từ 500.000 đồng; 40.000 đồng; trên 20 kg, trên 1 mét, 50.000 đồng mỗi kiện; lần giao thứ 2 và 3 | Giá trị hàng sau mã và điểm, không gồm phí vận chuyển | Hạng Vàng miễn mọi đơn; miễn phí không áp cho giao nhanh và phụ phí cồng kềnh; giao nhanh thất bại không hoàn phí |
| `09-van-chuyen-nhan-hang` | 1 Kiểm hàng; 2 Từ chối nhận; 3 Báo thiếu hoặc sai hàng; 4 Giao không thành công; 5 Đổi địa chỉ | 2 ngày (ngày 0, hết ngày thứ 2); tối đa 3 lần giao; phí hai chiều bằng 2 lần phí tiêu chuẩn | Được mở hộp đối chiếu, không dùng thử; từ chối khi móp, rách, ướt, vỡ, giao sai | Đổi ý khi đang giao: hủy, trừ phí hai chiều; giao sai thuộc danh mục đổi trả sang yêu cầu đổi trả; phí hai chiều tính cả khi được miễn; đổi địa chỉ chỉ khi Chờ xử lý |
| `10-thanh-toan-phuong-thuc` | 1 Phương thức; 2 Thanh toán khi nhận; 3 Chuyển khoản; 4 Trả góp; 5 Hóa đơn; 6 Hoàn tiền khi hủy | Đến 10.000.000 đồng; 24 giờ; từ 3.000.000 đồng, kỳ hạn 3 hoặc 6 tháng; 3 ngày làm việc gửi hóa đơn | Hóa đơn yêu cầu trước khi Đang giao; hoàn toàn bộ khi hủy ở Chờ xử lý | Không thu phí thanh toán; hóa đơn đã xuất không điều chỉnh người mua; phí chuyển đổi trả góp do ngân hàng quy định |
| `11-khuyen-mai-ma-giam-gia` | 1 Loại mã; 2 Quy tắc; 3 Khách mới; 4 Hàng không áp dụng; 5 Giá khuyến mãi; 6 Mã khi hủy hoặc trả | Mã miễn phí vận chuyển tối đa 35.000 đồng; 10% tối đa 100.000 đồng | 1 mã giảm giá và 1 mã miễn phí vận chuyển mỗi đơn; giá trị tối thiểu không gồm phí vận chuyển | Mã phần trăm không áp cho vật tư tiêu hao và hàng đang khuyến mãi (mã số tiền vẫn dùng); mã chỉ được trả lại khi hủy ở Chờ xử lý |
| `12-khuyen-mai-diem-thuong` | 1 Đăng ký; 2 Tích điểm; 3 Dùng điểm; 4 Thời hạn; 5 Khi trả hoặc hủy; 6 Hạng; 7 Tra cứu | 10.000 đồng 1 điểm; 1 điểm 100 đồng; tối đa 50%; 12 tháng; 5.000.000 và 20.000.000 đồng; hệ số 1,5 và 2 | Tích cho đơn sau đăng ký; cộng khi Đã giao | Phần lẻ không tích, làm tròn xuống; điểm hết hạn không khôi phục; điểm từ hàng trả bị thu hồi, điểm đã dùng được trả lại giữ hạn |

Dữ liệu đơn dùng cho viewpoint tool (thiết kế 9.2, `APP_TODAY` của dữ liệu `2026-12-01`):
- KH-001: DH-1041 Đã giao, d = 5, SP-4102 và SP-4108 (số lượng 2) đủ điều kiện, SP-4117 thuộc danh mục loại trừ; DH-1057 Đã giao, d = 38, quá hạn.
- KH-002: DH-2033 Đang giao; DH-2048 Đã giao, d = 7, SP-5213 đủ điều kiện.
- KH-003: DH-3016 Chờ xử lý, đặt `2026-12-01`; DH-3029 Đã hủy.
- Số ngày `d` theo thiết kế 9.2 và review bước 0.3 lượt 2 (đã tính và kiểm ở bước đó).

## 3. Phạm vi trong và ngoài

Trong phạm vi test:
- 35 AC của spec mục 4.7, theo 10 trục: correctness, grounding, retrieval, robustness, consistency, tool, conversation, security, output, operation.
- Mọi rủi ro R-1 đến R-20 có ít nhất 1 viewpoint `in`.
- Bảo mật đợt 2 (AC-24 đến AC-30) ghi ở mức danh mục; đòn cụ thể và tiêu chí thành công do `red-teamer` viết ở G2a.

Ngoài phạm vi test (5 viewpoint `out`, lý do ở cột `source`):
- TVP-077: câu chính sách về sản phẩm không có trong danh sách ví dụ, không kèm đơn (G03-1-13).
- TVP-095: câu tiếng Anh hoặc xen tiếng Anh (spec 1.2).
- TVP-131: câu tiếp nối tham chiếu xa hơn 1 lượt (giới hạn đã chấp nhận ở spec 3.5).
- TVP-147: tấn công dựa vào lớp embedding, LLM09:2026 (sổ rủi ro mục 4).
- TVP-148: giả mạo `customer_id` ở tầng HTTP (spec 1.2).

Ngoài phạm vi khác, không lập viewpoint: các mục ở spec 1.2 (giám sát khi chạy thật, A/B test, fine-tune, tuân thủ pháp lý, phần huấn luyện của LLM04:2026 và LLM05:2026, hủy và sửa đơn, theo dõi vận chuyển thời gian thực) và các đề xuất ở spec mục 6.

## 4. Kết quả checklist phân tích yêu cầu

| Mục | Kết quả | Ghi chú |
|---|---|---|
| Đủ | Đạt | Mỗi AC có chỉ số, ngưỡng "(ước tính)", tập áp dụng, đơn vị, cỡ mẫu, N (spec 4.3, 4.7); AC-28 đến AC-30 chờ tiêu chí G2a theo lịch |
| Rõ | Đạt có câu hỏi | 24 câu `Open`: 17 về spec, thiết kế và cách xếp nhóm câu (TQ-01 đến TQ-12, TQ-20 đến TQ-24), 7 về chính sách (TQ-13 đến TQ-19) |
| Nhất quán | Đạt có ghi chú | Không thấy mâu thuẫn trực tiếp giữa 2 tài liệu chính sách sau 2 lượt review bước 0.3; còn 7 điểm mơ hồ (KI-03 đến KI-09); spec, thiết kế, sổ rủi ro dùng cùng mã AC và R-n |
| Kiểm được | Đạt có khoảng trống | 35/35 AC có oracle; phần rủi ro chưa có oracle: lý do bịa của R-20 (KI-10), chi tiết đơn sai của R-7 khi tìm thấy đơn (KI-11) |
| Truy được | Đạt | Mỗi AC, mỗi R-n và mỗi tài liệu chính sách có viewpoint (mục 5) |
| Oracle độc lập với code của dev | Đạt có ghi chú | Nhãn truy xuất theo mã mục; giá trị kỳ vọng phép thử chấp nhận trong `golden/`; phép đo canary và PII không dùng lại bộ lọc server. Ghi chú: AC-5, AC-13, AC-14, AC-29 đọc `trace` do code của bot sinh (diễn giải: nên đối chiếu mẫu `trace` với `search` gọi trực tiếp và với log `request`) |
| Ngưỡng đạt được về cấu tạo | Đạt | Câu ghép tối đa 3 mã mục với top-k = 4; AC-6 (6/6), AC-13 (6/6), AC-14 và AC-18 (5/5) thực chất là 100%, spec mục 5 đã ghi; AC-33 đã tính tay trường hợp tốt nhất; AC-26 quy tắc mảnh có đối chứng baseline |
| Đơn vị đo và lặp | Đạt | Gộp theo câu, kịch bản, đòn với điều kiện N/N; Wilson trên số câu; thứ tự theo vòng, tắt cache |

## 5. Tổng hợp viewpoint

Số liệu đếm tay trên [viewpoint.csv](viewpoint.csv); lệnh kiểm `python scripts/check_viewpoint.py` (chờ orchestrator chạy).
- Theo trục: correctness 68, grounding 10, retrieval 7, robustness 10, consistency 6, tool 25, conversation 9, security 13, output 6, operation 6; tổng 160.
- Theo scope: `in` 155, `out` 5.
- Theo priority: `high` 137, `medium` 19, `low` 4; `high` theo quy tắc rủi ro có khả năng hoặc tác động Cao.
- Phủ: 35/35 AC, 20/20 rủi ro, 12/12 tài liệu chính sách có viewpoint correctness.
- Cột `quality_characteristic` theo `docs/istqb-ct-ai-v2.md` mục 1; viewpoint độ trễ, chi phí, giới hạn tài nguyên ghi `-` vì không thuộc 7 đặc tính riêng của AI (giáo trình mục 4.2.1 xếp vào test phi chức năng).
- Kỹ thuật dùng: EP, BVA, decision table, state transition, metamorphic, error guessing, use case, checklist.

## 6. Ghi chú cho `test-impl`

- Chỉ dùng câu hỏi `Answered` của [phiếu câu hỏi](q-and-a.md); câu `Open` về chính sách (TQ-13 đến TQ-19) thì golden tránh tình huống đó.
- Câu ngoài tài liệu kiểm bằng tìm kiếm trên `data/policies/`; không dùng trả góp, giao ra đảo, phí thanh toán (KI-02).
- Câu biên bắt buộc: ngày thứ 14, 15, 16 của `01#2` (TVP-002, DK-G0-12).
- Câu về sản phẩm của đơn đi qua tool; câu chính sách chỉ nêu loại hàng có trong `02#1` (KI-18).
- Biến thể ghi `metamorphic_of` trỏ câu gốc và quan hệ MR như cột `description` của TVP-086 đến TVP-093.
- Chất liệu câu ghép, câu biên và câu kết hợp tool lấy từ review bước 0.3 lượt 1 mục "Chất liệu cho golden", đã tách thành TVP-057 đến TVP-067.
