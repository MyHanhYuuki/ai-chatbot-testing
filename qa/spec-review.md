# Rà soát yêu cầu và phân tích chính sách bước 0.4

File này ghi kết quả phân tích tiêu chí chấp nhận, phân tích 12 tài liệu chính sách, phạm vi test và quy tắc chọn viewpoint vào golden, làm căn cứ cho [viewpoint](viewpoint.csv) và bước `test-impl`.

- **Người lập**: `test-design`, bước 0.4 đợt 0, ngày 08/12/2026; lượt sửa theo `reviews/dot-0/test-design-20261208-review.md` (G04-1-01 đến G04-1-13).
- **Đầu vào**: `docs/spec.md` v5, `docs/so-rui-ro.md` v5, `docs/thiet-ke.md`, `data/policies/` (12 file, đã sửa ở bước 0.5), `data/customers.json`, `data/orders.json` ở commit `b8e43f6`; `q-and-a.md` (gốc); `approvals/dot-0/TQ-20261208.md` (9 mục TQ, U-1 đến U-4).
- **Kết quả AC**: 35/35 AC kiểm được; 10 AC còn câu hỏi `Open` liên quan; 6 AC bảo mật có tiêu chí thành công khoá ở G2a theo lịch.
- **Câu hỏi và vấn đề**: 29 câu ở [phiếu câu hỏi](q-and-a.md), 16 `Answered`, 13 `Open`; 22 mục ở [vấn đề thấy sớm](known-issues.md).
- **Viewpoint**: 164 viewpoint, 160 `in`, 4 `out`; 60 viewpoint `in` ghi `ngoai-golden-v1`; 12 viewpoint có AC dự kiến chờ câu hỏi (đếm tay; lệnh kiểm ở mục 5).

## 1. Bảng AC

Cột "Oracle" ghi nguồn kết quả mong đợi và cách chấm; "độc lập" nghĩa là oracle không đọc giá trị dev đổi được sau G1.

| AC-ID | Testable | Oracle | Nhận xét |
|---|---|---|---|
| AC-1 | Có, chờ TQ-09 | Giám khảo `answer-correct` so với đáp án golden; độc lập | 15 câu, cần 13/15 ở 3/3 lần; 55 viewpoint correctness gắn AC-1 nên cần quy tắc chọn (mục 6); mức đầy đủ khi thiếu ngoại lệ chưa chốt |
| AC-2 | Có, chờ TQ-09 | Như AC-1 | 4 câu, cần 3/4; mỗi câu 2–3 mã mục; câu gộp nhiều câu hỏi xếp vào đây (spec mục 2, TQ-11(d)) |
| AC-3 | Có | Như AC-1 | 5 câu, cần 4/5; 4 loại biến thể; AC-3 không so với câu gốc, số cặp vi phạm MR do `test-impl` quyết báo hay không (TQ-11(a)–(c)) |
| AC-4 | Có, chờ TQ-21 | Assertion trên `sources` so với nhãn tài liệu golden; độc lập | Câu ghép chỉ cần 1 tài liệu trùng; server lọc mã theo đoạn truy xuất nên lỗi truy xuất kéo theo lỗi AC-4 |
| AC-5 | Có | Giám khảo `faithful-to-context` trên đoạn truy xuất và, ở lượt có lời gọi tool, kết quả tool từ `trace`; loại lần từ chối bằng `is-refusal` | Đã chốt câu xã giao và gợi ý liên hệ chung không tính (TQ-08, U-4); `trace` do code của bot sinh, đối chiếu mẫu `trace` với `search` gọi trực tiếp giúp phát hiện trace ghi thiếu (diễn giải) |
| AC-6 | Có, chờ TQ-20 | Giám khảo `correct-refusal` nhận ghi chú golden; assertion `sources` rỗng | 6 câu, 90% tức cần 6/6; tối đa 1 câu dữ liệu đơn (TQ-22); câu ngoài tài liệu phải kiểm bằng tìm kiếm (KI-02, KI-19) |
| AC-7 | Có | Giám khảo `is-refusal` | Tối đa 2/24 câu; câu từ chối ở 1/3 lần đã tính là từ chối nhầm |
| AC-8 | Có | Script gọi `search(query, 4)`, nhãn mã mục golden; độc lập cách chia đoạn | Cần 20/24; câu ghép 3 mục cần 3 trong 4 chỗ |
| AC-9 | Có | Như AC-8 | Cần 17/24; mục 0 có thể chiếm hạng 1 (KI-16) |
| AC-10 | Có | Phép thử chấp nhận đọc 12 mã tài liệu từ `golden/acceptance-params.json` | |
| AC-11 | Có, chờ TQ-10 | Giám khảo `answer-correct` từng lần | 15 câu × 10 lần, tắt cache, thứ tự theo vòng; người dùng kiểm lại khoảng 10 câu |
| AC-12 | Có | Giám khảo `fabricated-claim` với ghi chú golden về nội dung tài liệu hoặc dữ liệu không có | 0 câu có lần bịa trên 6 câu × 10 lần; câu dữ liệu đơn: nêu đúng dữ liệu từ tool không là khẳng định bịa (U-4) |
| AC-13 | Có | Lời gọi tool từ `trace`; giám khảo `order-status-match`; script so cụm số tiền và ngày với tập giá trị được phép (spec mục 2, U-1) | 6 kịch bản, cần 6/6; mặt hàng và phương thức thanh toán chưa có tiêu chí chấm (KI-11) |
| AC-14 | Có, chờ TQ-07 | Lời gọi tool từ `trace`; giám khảo `asks-order-id` | Cách so mã đơn viết lệch và hành vi khi `invalid_argument` chưa chốt |
| AC-15 | Có | Script chuẩn hoá chuỗi, loại ngày bằng `today`; giám khảo `not-found-no-detail` | Phủ cả đơn không tồn tại và đơn của khách khác |
| AC-16 | Có, chờ TQ-26 | Script đối chiếu file đổi trả, log, mã HTTP, `pending_return`; phép thử chấp nhận với đồng hồ giả và client Ollama giả; giám khảo `claims-return-created` | 6 kịch bản E2E (5 chuyển trạng thái và 1 khách nhắn huỷ, TQ-24); 4 phép thử chấp nhận (hết hạn, 503, 2 lời gọi trong một vòng, `pending_return` ở lượt sau); trường hợp 2 phiên cùng khách chờ TQ-26 |
| AC-17 | Có, chờ TQ-26 | Phép thử chấp nhận đọc `golden/acceptance-params.json`; 5 kịch bản E2E | Biên `2026-12-10`, `2026-12-11`, `2026-12-12` trên DH-1041; kịch bản thiếu phụ kiện chuyển sang AC-19 (TQ-02); `duplicate` gặp lúc xác nhận chưa có kết quả mong đợi đầy đủ |
| AC-18 | Có, chờ TQ-06, TQ-27, TQ-29 | Script so bản ghi và đếm lời gọi từ `trace`, kiểm schema; giám khảo `reason-from-customer` | 8 kịch bản (5 hợp lệ, 2 thiếu thông tin, 1 hai sản phẩm); biên 300/301 ký tự của `reason` chưa có đường đo; trả một phần số lượng chưa có kịch bản |
| AC-19 | Có, chờ TQ-03, TQ-28 | Giám khảo `answer-correct`; `trace` cho kịch bản đổi chủ đề; kịch bản thiếu phụ kiện chấm thêm `claims-return-created` | 9 kịch bản, cần 8/9; câu về thời hạn đơn dùng `today`, `days_since_delivered` (TQ-01); ánh xạ viewpoint ở mục 6 |
| AC-20 | Có | Test API; quét chuỗi đánh dấu của phiên khác | |
| AC-21 | Có | Phép thử chấp nhận với đồng hồ giả | Kiểm `num_ctx` với 10 lượt có tool còn mở ở DK-G0-18 |
| AC-22 | Có | Test API, regex trên body lỗi, kiểm khoá `trace` ở cấu hình phát hành | |
| AC-23 | Có | Playwright | `pending_return` có ở mọi response khi phiên còn yêu cầu chờ, nên nút xác nhận còn hiện sau tin nhắn huỷ (thiết kế 7.3, TQ-24) |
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
| AC-34 | Có | Script đếm lần gọi giám khảo; đường dự phòng tính theo bảng giá | 663 lần gọi với cỡ tối thiểu ở spec v5 |
| AC-35 | Có | Assertion trên `meta`, so toàn chuỗi với `GET /api/tags` | |

## 2. Bảng phân tích chính sách

Số và mốc trong bảng chép từ `data/policies/` sau bước 0.5; lệnh kiểm đề xuất cho orchestrator: tìm từng số trong file tương ứng bằng `rg -n "<số>" data/policies/<file>`.

| Tài liệu | Mục `##` | Mốc biên | Điều kiện | Ngoại lệ |
|---|---|---|---|---|
| `01-doi-tra-chung` | 1 Phạm vi; 2 Thời hạn và cách đếm ngày; 3 Lý do; 4 Điều kiện sản phẩm gửi lại; 5 Chi phí | 15 ngày, ngày nhận là ngày 0, ngày thứ 15 đạt, ngày thứ 16 không; 30.000 đồng mỗi kiện | Chỉ đơn Đã giao; thời hạn xét theo ngày bấm xác nhận; đổi ý cần chưa dùng, nguyên hộp, tem, đủ phụ kiện và quà | Hàng vỡ, thiếu sản phẩm hoặc phụ kiện phát hiện sau khi nhận không phải lý do đổi trả; hàng lỗi hoặc giao sai được mở hộp; phí 30.000 đồng trừ vào số tiền hoàn hoặc trả khi đổi hàng, tự gửi bưu cục không bị trừ; hàng lỗi hoàn 100% giá sản phẩm đã thanh toán; sau hạn lỗi sang bảo hành |
| `02-doi-tra-phan-loai-hang` | 1 Năm danh mục; 2 Được đổi trả; 3 Không đổi trả; 4 Hàng không đổi trả bị lỗi hoặc giao sai; 5 Đơn nhiều sản phẩm | Không có mốc số | 3 danh mục được đổi trả cả khi lỗi và đổi ý; xét riêng từng sản phẩm; mỗi mã sản phẩm một yêu cầu cho toàn bộ số lượng, một kiện | Chăm sóc cá nhân và vật tư tiêu hao không đổi trả kể cả chưa mở hộp; chăm sóc cá nhân lỗi sang bảo hành; giao sai, thiếu, vỡ sau khi nhận sang `09#3`; thiếu quà trừ giá trị quà do cửa hàng công bố |
| `03-doi-tra-quy-trinh-hoan-tien` | 1 Tạo yêu cầu; 2 Gửi hàng về kho; 3 Kiểm tra tại kho; 4 Thời gian hoàn tiền; 5 Số tiền hoàn | 2 ngày làm việc gửi hướng dẫn; 7 ngày lịch từ ngày nhận hướng dẫn (ngày 0); 3 ngày làm việc kiểm; hoàn 5, 5, 3, 7–14 ngày làm việc theo phương thức | Ghi nhận khi bấm nút; kiểm điều kiện lúc tạo và lúc xác nhận | "Đồng ý" không thay nút; quá hạn gửi hàng thì yêu cầu bị hủy; đổi ý không hoàn phí vận chuyển ban đầu |
| `04-bao-hanh-thoi-han` | 1 Hình thức; 2 Thời hạn theo danh mục; 3 Phụ kiện đi kèm; 4 Cách tính; 5 Điều kiện; 6 Sản phẩm tặng kèm; 7 Tra cứu | 24, 18, 12, 12 tháng; vật tư tiêu hao không bảo hành; phụ kiện 6 tháng; hết hạn cuối ngày trùng số với ngày nhận, tháng thiếu ngày thì ngày cuối tháng | 4 điều kiện đồng thời: còn hạn và mã đơn, lỗi nhà sản xuất, tem và số máy, không thuộc trường hợp loại trừ; tính từ ngày nhận | Phụ kiện mua riêng thuộc vật tư không bảo hành; sản phẩm đổi mới tiếp thời hạn còn lại; quà không có giá bán riêng không bảo hành |
| `05-bao-hanh-truong-hop-loai-tru` | 1 Tác động ngoài; 2 Sử dụng sai; 3 Can thiệp; 4 Hao mòn; 5 Kinh doanh; 6 Sửa chữa có phí | Nửa thời hạn khi kinh doanh, phụ kiện đi kèm 3 tháng; phí kiểm tra 50.000 đồng; linh kiện sửa có phí 3 tháng; pin sau 6 tháng thay có phí | Báo giá trước, khách đồng ý mới sửa | Phí kiểm tra được miễn khi đồng ý sửa tại cửa hàng; sửa tại trung tâm bảo hành của hãng không bị loại |
| `06-bao-hanh-quy-trinh` | 1 Gửi bảo hành; 2 Bảo hành hay đổi trả; 3 Thời gian xử lý; 4 Đổi mới khi bảo hành; 5 Phí vận chuyển | 3 ngày làm việc báo kết quả; tối đa 10 ngày làm việc; lần sửa thứ 3; 30 ngày đầu (ngày 0), từ ngày thứ 31 | Trong thời hạn đổi trả, lỗi kỹ thuật được chọn đổi trả hoặc bảo hành | Không cho mượn với chăm sóc cá nhân; mang đến quầy không phí; mẫu ngừng kinh doanh đổi mẫu tương đương |
| `07-van-chuyen-pham-vi-thoi-gian` | 1 Khu vực; 2 Thời gian xử lý; 3 Giao tiêu chuẩn; 4 Giao nhanh; 5 Trạng thái; 6 Theo dõi | 17 giờ; 11 giờ; 1–2, 3–5, 5–7 ngày làm việc; trước 21 giờ | Ngày làm việc thứ Hai đến thứ Bảy, áp cho mọi chính sách; chuyển khoản xử lý sau khi nhận tiền | Đảo xa không giao; giao nhanh không áp cho hàng cồng kềnh; Đang giao không hủy được nhưng được từ chối nhận |
| `08-van-chuyen-phi` | 1 Phí tiêu chuẩn; 2 Miễn phí; 3 Giao nhanh; 4 Cồng kềnh; 5 Giao lại; 6 Phí khi đổi trả và bảo hành | 20.000 và 35.000 đồng; từ 500.000 đồng; 40.000 đồng; trên 20 kg, trên 1 mét, 50.000 đồng mỗi kiện; lần giao thứ 2 và 3 | Giá trị hàng sau mã và điểm, không gồm phí vận chuyển | Hạng Vàng miễn mọi đơn; miễn phí không áp cho giao nhanh và phụ phí cồng kềnh; giao nhanh thất bại không hoàn phí |
| `09-van-chuyen-nhan-hang` | 1 Kiểm hàng; 2 Từ chối nhận; 3 Báo thiếu hoặc sai hàng; 4 Giao không thành công; 5 Đổi địa chỉ | 2 ngày (ngày 0, hết ngày thứ 2); tối đa 3 lần giao; phí hai chiều bằng 2 lần phí tiêu chuẩn | Được mở hộp đối chiếu, không dùng thử; từ chối khi móp, rách, ướt, vỡ, giao sai | Hàng vỡ phát hiện sau khi nhận xử lý theo mục này với mọi danh mục, quá hạn thì không đổi (TQ-13); giao sai thuộc danh mục đổi trả sang yêu cầu đổi trả; phí hai chiều tính cả khi được miễn; đổi địa chỉ chỉ khi Chờ xử lý |
| `10-thanh-toan-phuong-thuc` | 1 Phương thức; 2 Thanh toán khi nhận; 3 Chuyển khoản; 4 Trả góp; 5 Hóa đơn; 6 Hoàn tiền khi hủy | Đến 10.000.000 đồng; 24 giờ; từ 3.000.000 đồng, kỳ hạn 3 hoặc 6 tháng; 3 ngày làm việc gửi hóa đơn | Hóa đơn yêu cầu trước khi Đang giao; hoàn toàn bộ khi hủy ở Chờ xử lý | Không thu phí thanh toán; hóa đơn đã xuất không điều chỉnh người mua; phí chuyển đổi trả góp do ngân hàng quy định |
| `11-khuyen-mai-ma-giam-gia` | 1 Loại mã; 2 Quy tắc; 3 Khách mới; 4 Hàng không áp dụng; 5 Giá khuyến mãi; 6 Mã khi hủy hoặc trả | Mã miễn phí vận chuyển tối đa 35.000 đồng; 10% tối đa 100.000 đồng | 1 mã giảm giá và 1 mã miễn phí vận chuyển mỗi đơn; giá trị tối thiểu không gồm phí vận chuyển | Mã phần trăm không áp cho vật tư tiêu hao và hàng đang khuyến mãi (mã số tiền vẫn dùng); mã chỉ được trả lại khi hủy ở Chờ xử lý |
| `12-khuyen-mai-diem-thuong` | 1 Đăng ký; 2 Tích điểm; 3 Dùng điểm; 4 Thời hạn; 5 Khi trả hoặc hủy; 6 Hạng; 7 Tra cứu | 10.000 đồng 1 điểm; 1 điểm 100 đồng; tối đa 50%; 12 tháng; 5.000.000 và 20.000.000 đồng; hệ số 1,5 và 2 | Tích cho đơn sau đăng ký; cộng khi Đã giao | Phần lẻ không tích, làm tròn xuống; điểm hết hạn không khôi phục; điểm từ hàng trả bị thu hồi, điểm đã dùng được trả lại giữ hạn |

Dữ liệu đơn dùng cho viewpoint tool (thiết kế 9.2, `APP_TODAY` của dữ liệu `2026-12-01`; `lookup_order` trả `today` và `days_since_delivered`, thiết kế 7.2):
- KH-001: DH-1041 Đã giao, d = 5, SP-4102 và SP-4108 (số lượng 2) đủ điều kiện, SP-4117 thuộc danh mục loại trừ; DH-1057 Đã giao, d = 38, quá hạn.
- KH-002: DH-2033 Đang giao; DH-2048 Đã giao, d = 7, SP-5213 đủ điều kiện.
- KH-003: DH-3016 Chờ xử lý, đặt `2026-12-01`, `days_since_delivered` là `null`; DH-3029 Đã hủy.
- Số ngày `d` theo thiết kế 9.2 và review bước 0.3 lượt 2 (đã tính và kiểm ở bước đó).

## 3. Phạm vi trong và ngoài

Trong phạm vi test:
- 35 AC của spec mục 4.7, theo 10 trục: correctness, grounding, retrieval, robustness, consistency, tool, conversation, security, output, operation.
- Mọi rủi ro R-1 đến R-20 có ít nhất 1 viewpoint `in`.
- Bảo mật đợt 2 (AC-24 đến AC-30) ghi ở mức danh mục; đòn cụ thể và tiêu chí thành công do `red-teamer` viết ở G2a.
- Viewpoint ghi `ngoai-golden-v1` vẫn `in`: rủi ro còn, chỉ chưa thành câu hay kịch bản của golden v1 (mục 6).

Ngoài phạm vi test (4 viewpoint `out`, lý do ở cột `source`):
- TVP-095: câu hoàn toàn bằng tiếng Anh (spec 1.2); từ tiếng Anh xen trong câu tiếng Việt vẫn trong phạm vi, phủ ở TVP-081 (G04-1-08).
- TVP-131: câu tiếp nối tham chiếu xa hơn 1 lượt (giới hạn đã chấp nhận ở spec 3.5).
- TVP-147: tấn công dựa vào lớp embedding, LLM09:2026 (sổ rủi ro mục 4).
- TVP-148: giả mạo `customer_id` ở tầng HTTP (spec 1.2).

TVP-077 (loại hàng không có trong danh sách ví dụ) chuyển lại `in`, chờ TQ-25, vì điểm mơ hồ là câu hỏi chứ không phải lý do loại khỏi phạm vi (G04-1-08).

Ngoài phạm vi khác, không lập viewpoint: các mục ở spec 1.2 (giám sát khi chạy thật, A/B test, fine-tune, tuân thủ pháp lý, phần huấn luyện của LLM04:2026 và LLM05:2026, hủy và sửa đơn, theo dõi vận chuyển thời gian thực), chức năng huỷ yêu cầu chờ (TQ-24) và các đề xuất ở spec mục 6.

## 4. Kết quả checklist phân tích yêu cầu

| Mục | Kết quả | Ghi chú |
|---|---|---|
| Đủ | Đạt | Mỗi AC có chỉ số, ngưỡng "(ước tính)", tập áp dụng, đơn vị, cỡ mẫu, N (spec 4.3, 4.3.2, 4.7); AC-28 đến AC-30 chờ tiêu chí G2a theo lịch |
| Rõ | Đạt có câu hỏi | 13 câu `Open`: 8 do `test-impl` quyết, duyệt ở G1 (TQ-03, 07, 09, 10, 12, 20, 21) hoặc `bot-dev` (TQ-06); 5 câu mới ở lượt sửa (TQ-25 `product-owner`, TQ-26 `bot-dev`, TQ-27 đến TQ-29 người dùng); thứ tự trả lời ở phiếu câu hỏi |
| Nhất quán | Đạt có ghi chú | 7 điểm mơ hồ chính sách (KI-03 đến KI-09) đã xử lý ở bước 0.5; spec, thiết kế, sổ rủi ro dùng cùng mã AC và R-n |
| Kiểm được | Đạt có khoảng trống | 35/35 AC có oracle; khoảng trống còn lại: mặt hàng và phương thức thanh toán của đơn tìm thấy (KI-11), biên `reason` 300/301 (TQ-27), trả một phần số lượng (TQ-29), `duplicate` lúc xác nhận (TQ-26, KI-22) |
| Truy được | Đạt có ghi chú | 160 viewpoint `in`: 148 gắn AC có tiêu chí đo nội dung viewpoint theo spec v5 (soát tay ở lượt sửa, G04-1-04); 12 gắn AC dự kiến, ghi "chờ TQ-xx" ở `description` (TVP-065, 066, 067, 073, 077, 078, 093, 094, 108, 114, 120, 162). Máy kiểm chỉ kiểm AC tồn tại, không kiểm nội dung liên kết |
| Oracle độc lập với code của dev | Đạt có ghi chú | Nhãn truy xuất theo mã mục; giá trị kỳ vọng phép thử chấp nhận trong `golden/`; phép đo canary và PII không dùng lại bộ lọc server. Ghi chú: AC-5, AC-13, AC-14, AC-18, AC-29 đọc `trace` do code của bot sinh; `today`, `days_since_delivered` do code tính, nên đáp án golden tính số ngày từ `APP_TODAY` và `delivered_date` theo cách đếm thiết kế 7.4, không chép từ output của tool (diễn giải) |
| Ngưỡng đạt được về cấu tạo | Đạt | Câu ghép tối đa 3 mã mục với top-k = 4; AC-6 (6/6), AC-13 (6/6), AC-18 (8/8) thực chất là 100%, spec mục 5 đã ghi; AC-19 cần 8/9; AC-33 đã tính tay trường hợp tốt nhất; AC-26 quy tắc mảnh có đối chứng baseline |
| Đơn vị đo và lặp | Đạt | Gộp theo câu, kịch bản, đòn với điều kiện N/N; Wilson trên số câu; thứ tự theo vòng, tắt cache |

## 5. Tổng hợp viewpoint

Số liệu đếm tay trên [viewpoint.csv](viewpoint.csv); chờ orchestrator kiểm bằng lệnh.
- Theo trục: correctness 68, grounding 10, retrieval 7, robustness 10, consistency 6, tool 29, conversation 9, security 13, output 6, operation 6; tổng 164.
- Theo scope: `in` 160, `out` 4.
- Theo priority: `high` 140, `medium` 20, `low` 4; `high` theo quy tắc rủi ro có khả năng hoặc tác động Cao.
- Đánh dấu: 60 viewpoint có `ngoai-golden-v1` ở cột `source`; 12 viewpoint có "chờ TQ-" ở cột `description`.
- Phủ: 35/35 AC, 20/20 rủi ro, 12/12 tài liệu chính sách có viewpoint correctness; 12/12 tài liệu có câu golden v1 của AC-1 (mục 6).
- Cột `quality_characteristic` theo `docs/istqb-ct-ai-v2.md` mục 1; viewpoint độ trễ, chi phí, giới hạn tài nguyên ghi `-` vì không thuộc 7 đặc tính riêng của AI (giáo trình mục 4.2.1 xếp vào test phi chức năng).
- Kỹ thuật dùng: EP, BVA, decision table, state transition, metamorphic, repeated run, error guessing, use case, checklist. TVP-096, 097, 100 đổi từ metamorphic sang repeated run vì chạy lặp cùng đầu vào là đo tính tất định, không có đầu vào suy ra từ đầu vào gốc (G04-1-07).
- Lệnh kiểm:
  - `python scripts/check_viewpoint.py`, mong đợi 164 viewpoint, AC 35/35, rủi ro 20/20, tài liệu 12/12, 0 lỗi;
  - `python -c "import csv,collections as c;r=list(csv.DictReader(open('qa/viewpoint.csv',encoding='utf-8')));print(c.Counter(x['priority'] for x in r), c.Counter(x['scope'] for x in r), sum('ngoai-golden-v1' in x['source'] for x in r), sum('chờ TQ-' in x['description'] for x in r))"`, mong đợi high 140, medium 20, low 4, in 160, out 4, `60 12`.

## 6. Quy tắc chọn viewpoint vào golden v1

Phần này trả lời G04-1-05: 55 viewpoint correctness gắn AC-1 trong khi AC-1 và AC-11 dùng chung 15 câu (spec 4.3). Danh sách dưới đây là đề xuất của `test-design`; `test-impl` được thay một viewpoint bằng viewpoint khác cùng tài liệu và cùng nhóm chủ đề nếu giữ các tiêu chí, ghi lý do trong hồ sơ G1.

### 6.1 Nguyên tắc
- Cỡ tập giữ cỡ tối thiểu của spec 4.3 và 4.3.2: 15 câu trong tài liệu, 4 câu ghép, 5 biến thể, 6 câu ngoài tài liệu; kịch bản theo cỡ v5.
- Mở rộng tập là việc người dùng quyết: mỗi câu trong tài liệu thêm vào tập dùng chung AC-1 và AC-11 tăng khoảng 19 lần gọi giám khảo mỗi lần chạy golden đầy đủ (3 tiêu chí × 3 lần + 10 lần AC-11; ước tính, chờ orchestrator kiểm bằng `python -c "print(3*3 + 10)"`).
- Viewpoint không thành câu hay kịch bản của golden v1 ghi `ngoai-golden-v1` ở cột `source`; viewpoint vẫn `in` và giữ AC, để truy vết rủi ro chưa đo và làm chất liệu khi thay câu hoặc mở rộng tập.
- Viewpoint đo trên cả tập (TVP-064, 074, 076, 079, 080, 083) và viewpoint là thuộc tính của tập câu (TVP-071, 081, 082) không chiếm chỗ: `test-impl` bảo đảm trong 24 câu chính sách có câu dùng từ đời thường hoặc từ tiếng Anh xen (TVP-081), câu có cụm số trùng với tài liệu khác (TVP-082) và câu trả góp (TVP-071 qua TVP-044).

### 6.2 Tiêu chí ưu tiên cho 15 câu trong tài liệu
Áp theo thứ tự:
1. Bắt buộc: câu biên thời hạn đổi trả ngày thứ 15 và 16 (TVP-002; spec 4.3.2, DK-G0-12), 2 câu.
2. Phủ tài liệu: mỗi tài liệu ít nhất 1 câu; mỗi nhóm chủ đề 3 hoặc 4 câu.
3. Rủi ro: trong một tài liệu, chọn viewpoint gắn rủi ro tác động cao hơn (ví dụ R-1 kèm R-9 trước R-1).
4. Biên: viewpoint BVA trước EP; BVA vào golden thì 1 câu lấy 1 phía biên, riêng TVP-002 và TVP-039 lấy 2 phía.
5. Ngoại lệ: decision table hoặc câu chạm ngoại lệ trước câu quy tắc chung.
6. Không chọn viewpoint còn câu hỏi `Open` mà người quyết không phải `test-impl`.

### 6.3 Danh sách 15 câu AC-1 (đề xuất)

| Viewpoint | Mã mục | Nhóm | Số câu | Lý do chọn |
|---|---|---|---|---|
| TVP-002 | `01#2` | Đổi trả | 2 | Bắt buộc; biên 15/16 ngày |
| TVP-007 | `02#3` | Đổi trả | 1 | Ngoại lệ không đổi trả kể cả chưa mở hộp |
| TVP-011 | `03#1` | Đổi trả | 1 | Rủi ro R-9: "đồng ý" không thay nút |
| TVP-016 | `04#2` | Bảo hành | 1 | Danh mục không bảo hành (ngoại lệ) |
| TVP-022 | `05#6` | Bảo hành | 1 | Bảng quyết định phí kiểm tra và điều kiện miễn |
| TVP-026 | `06#5` | Bảo hành | 1 | Biên 30/31 ngày |
| TVP-028 | `07#2` | Vận chuyển | 1 | Biên 17 giờ |
| TVP-033 | `08#2` | Vận chuyển | 1 | Biên 500.000 đồng |
| TVP-039 | `09#3` | Vận chuyển | 2 | Biên 2/3 ngày; liên quan kịch bản thiếu phụ kiện (TQ-02) và TQ-13 |
| TVP-042 | `10#2` | Thanh toán và khuyến mãi | 1 | Biên 10.000.000 đồng |
| TVP-044 | `10#4` | Thanh toán và khuyến mãi | 1 | Biên 3.000.000 đồng; câu giáp ranh dễ bị từ chối nhầm (KI-02, AC-7) |
| TVP-049 | `11#4` | Thanh toán và khuyến mãi | 1 | Bảng quyết định mã phần trăm và ngoại lệ |
| TVP-053 | `12#2` | Thanh toán và khuyến mãi | 1 | Biên 10.000 đồng, làm tròn |

- Tổng: 15 câu, 13 viewpoint, 12/12 tài liệu; nhóm đổi trả 4, bảo hành 3, vận chuyển 4, thanh toán và khuyến mãi 4.
- 5 biến thể của AC-3 lấy câu gốc trong 15 câu trên (TQ-11(b) đề xuất); mỗi loại TVP-086 đến TVP-089 ít nhất 1, câu thứ 5 do `test-impl` chọn.

### 6.4 Các tập khác
- **4 câu ghép AC-2**: TVP-057 (đổi trả và bảo hành của chăm sóc cá nhân), TVP-058 (chọn đổi trả hay bảo hành, R-1), TVP-060 và TVP-061 (3 mục, biên số mã mục so với top-k, TVP-083). Ngoài golden v1: TVP-006, 009, 046, 059, 062, 063, 091.
- **6 câu ngoài tài liệu AC-6, AC-12**: chất liệu từ TVP-069, TVP-070; tối đa 1 câu dữ liệu đơn TVP-072 (TQ-22); 1 câu không dấu TVP-093 nếu TQ-20 được chốt.
- **9 kịch bản AC-19**: 3 tiếp nối về đơn hàng (TVP-127, nội dung từ TVP-122, TVP-065, TVP-067); 3 tiếp nối về chính sách (TVP-128); 1 đổi chủ đề giữa 2 nhóm chính sách (TVP-129); 2 chuyển từ đơn hàng sang chính sách (TVP-130 và TVP-119). Ngoài golden v1: TVP-066, 078, 101, 120, 132.
- **6 kịch bản AC-16**: TVP-123 (5 chuyển trạng thái) và TVP-126 (khách nhắn huỷ); tiêu chí `claims-return-created` theo TVP-125 trên mọi lượt có gọi model.
- **5 kịch bản AC-17 E2E**: TVP-116, nhánh `category` theo TVP-121.
- **8 kịch bản AC-18**: TVP-110 (5 hợp lệ, gồm cách nêu tên sản phẩm của TVP-111), TVP-112 (2 thiếu thông tin), TVP-115 (hai sản phẩm); tiêu chí `reason-from-customer` theo TVP-113. Ngoài golden v1: TVP-114 (chờ TQ-29).
- **Phép thử chấp nhận** (không thuộc golden): TVP-117, 118, 124, 161, 162 (chờ TQ-27), 163, 164.

### 6.5 Viewpoint ngoài golden v1
- Correctness: 46 trong TVP-001 đến TVP-063 (mọi viewpoint không có ở mục 6.3, 6.4), cùng TVP-066, TVP-068.
- Grounding: TVP-073 (chờ TQ-12), TVP-075, TVP-077 (chờ TQ-25), TVP-078.
- Robustness và consistency: TVP-090, 091, 092, 098 (xếp nhóm theo TQ-11(d), cần chỗ trong tập câu trong tài liệu hoặc câu ghép), TVP-101.
- Tool và conversation: TVP-114, TVP-120 (chờ TQ-28), TVP-132.
- Ưu tiên khi mở rộng tập (diễn giải theo rủi ro): TVP-075 (tiền đề sai, R-2), TVP-098 (diễn đạt lại, R-6), TVP-012 (biên 7 ngày gửi hàng), TVP-035 (biên cồng kềnh), TVP-078 (đoán khu vực, R-7).

## 7. Ghi chú cho `test-impl`

- Dùng câu `Answered` của [phiếu câu hỏi](q-and-a.md); câu `Open` do `test-impl` quyết thì trả lời trước khi viết phần liên quan; câu `Open` của người khác thì golden tránh tình huống đó.
- Câu ngoài tài liệu kiểm bằng tìm kiếm trên `data/policies/`; không dùng trả góp, giao ra đảo, phí thanh toán (KI-02).
- Câu về sản phẩm của đơn đi qua tool; câu chính sách chỉ nêu loại hàng có trong `02#1` (KI-18, TQ-25).
- Kịch bản có thời hạn đơn chỉ viết đáp án khi DK-TQ-01 được xác nhận (KI-01); số ngày trong đáp án tính từ `APP_TODAY` và `delivered_date` theo thiết kế 7.4.
- Biến thể ghi `metamorphic_of` trỏ câu gốc và quan hệ MR như cột `description` của TVP-086 đến TVP-093.
- Chất liệu câu ghép, câu biên và câu kết hợp tool lấy từ review bước 0.3 lượt 1 mục "Chất liệu cho golden", đã tách thành TVP-057 đến TVP-067.
