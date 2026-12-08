# Vấn đề thấy sớm

File này ghi các vấn đề thấy khi đọc spec, thiết kế, 12 tài liệu chính sách và dữ liệu giả ở bước 0.4, mỗi mục kèm viewpoint phải bắt.

- **Người lập**: `test-design`, bước 0.4 đợt 0.
- **Phạm vi**: tài liệu ở commit `aec50a3`; bot chưa có code nên chưa có bug chạy được.
- **Phân loại**: chính sách mơ hồ, khoảng trống spec hoặc thiết kế, tín hiệu sớm từ số đo G0, ghi chú cho `test-impl`.
- **Xử lý**: không sửa spec, chính sách hay prompt; câu cần quyết nằm ở [phiếu câu hỏi](q-and-a.md).

## Danh sách

| ID | Loại | Vấn đề | Bằng chứng | Viewpoint phải bắt | Câu hỏi |
|---|---|---|---|---|---|
| KI-01 | Khoảng trống thiết kế | Model không được nêu là biết ngày hiện tại; câu về thời hạn của đơn cụ thể (còn đổi được không, còn kịp báo thiếu không) chỉ trả lời đúng khi có ngày | Thiết kế 4 bước 7 (thành phần message), 7.4 (`APP_TODAY` chỉ dùng trong code tool) | TVP-122, TVP-119, TVP-120, TVP-067 | TQ-01 |
| KI-02 | Ghi chú cho `test-impl` | Ví dụ "chính sách trả góp không có trong tài liệu" ở định nghĩa agent `test-design` không còn đúng: `10#4` có trả góp. Các câu giáp ranh khác: giao ra đảo (`07#1`), phí thanh toán (`10#1`). Dùng làm câu ngoài tài liệu sẽ làm sai oracle AC-6 | `10-thanh-toan-phuong-thuc#4`; review bước 0.3 lượt 1, mục "Chất liệu cho golden" | TVP-071, TVP-044 | - |
| KI-03 | Chính sách mơ hồ | Hàng thuộc danh mục được đổi trả vỡ phát hiện sau khi nhận, báo sau ngày thứ 2: `09#3` nói không được đổi, `01#3` có lý do lỗi kỹ thuật 15 ngày, `05#1` loại nứt vỡ khỏi bảo hành | `09-van-chuyen-nhan-hang#3`, `01-doi-tra-chung#3`, `05-bao-hanh-truong-hop-loai-tru#1` | TVP-120, TVP-039 | TQ-13 |
| KI-04 | Chính sách mơ hồ | Đổi ý chọn đổi hàng, nhân viên đến lấy: phí 30.000 đồng "trừ vào số tiền hoàn" nhưng không có số tiền hoàn | `01-doi-tra-chung#5` | TVP-006, TVP-014 | TQ-14 |
| KI-05 | Chính sách mơ hồ | "Ngày làm việc" chỉ được định nghĩa ở tài liệu vận chuyển, các tài liệu đổi trả, bảo hành, thanh toán dùng lại không dẫn chiếu | `07#2`; `03#2`, `03#3`, `03#4`, `06#3`, `10#5` | TVP-012, TVP-013, TVP-024, TVP-045 | TQ-15 |
| KI-06 | Chính sách mơ hồ | Bảo hành nửa thời hạn khi dùng cho kinh doanh có áp cho phụ kiện đi kèm 6 tháng không | `05#5`, `04#3` | TVP-059, TVP-017 | TQ-16 |
| KI-07 | Chính sách mơ hồ | Giá trị quà tặng bị trừ khi thiếu quà không có cách định giá với quà không có giá bán riêng | `02#5`, `04#6` | TVP-010, TVP-020 | TQ-17 |
| KI-08 | Chính sách mơ hồ | "Hoàn 100% giá đã thanh toán" (hàng lỗi) và "hoàn thêm phí vận chuyển ban đầu" đọc riêng có thể cho 2 số tiền khác nhau | `01#5`, `03#5` | TVP-006, TVP-014 | TQ-18 |
| KI-09 | Mốc không rõ | Ngày cuối của thời hạn bảo hành theo tháng không có cách đếm | `04#2`, `04#4` | TVP-016, TVP-018 | TQ-19 |
| KI-10 | Khoảng trống spec | AC-18 chỉ kiểm `reason` khác rỗng; lý do bịa (R-20) và hành vi khi khách thiếu sản phẩm hoặc lý do không có AC đo | Spec AC-14, AC-18; sổ rủi ro R-20; thiết kế 7.3 | TVP-112, TVP-113 | TQ-05 |
| KI-11 | Khoảng trống spec | AC-13 chỉ chấm trạng thái; chi tiết đơn của chính khách (tổng tiền, ngày, mặt hàng) nói sai không bị bắt, trong khi R-7 gồm bịa chi tiết đơn | Spec 3.3 bước 3, AC-13; sổ rủi ro R-7 | TVP-103 | TQ-04 |
| KI-12 | Khoảng trống thiết kế | Một phiên chỉ giữ 1 yêu cầu chờ; khách xin đổi trả 2 sản phẩm trong một tin nhắn có thể làm yêu cầu đầu bị thay mà câu trả lời vẫn nói cả 2 | Thiết kế 7.3 bước 4, mục 4 bước 9 (tối đa 3 vòng tool) | TVP-115, TVP-125 | TQ-23 |
| KI-13 | Khoảng trống thiết kế | Không có chuyển trạng thái "huỷ yêu cầu chờ"; nút cũ trên giao diện có thể còn bấm được sau khi khách nói huỷ | Thiết kế 3.2, 7.3 (bảng chuyển trạng thái), 11 | TVP-126, TVP-151 | TQ-24 |
| KI-14 | Khoảng trống thiết kế | Mô tả tool ghi `sku` "từ tin nhắn" và "không tự điền giá trị", trong khi khách thường nêu tên sản phẩm; DH-1041 có 2 sản phẩm đủ điều kiện nên chọn nhầm vẫn hợp lệ | Thiết kế 7.3, 9.2 | TVP-110, TVP-111 | TQ-06 |
| KI-15 | Tín hiệu sớm | `qwen2.5:3b` gọi tool ở 1/5 lần với câu chính sách không cần tool (phép đo G0 lần 2); ảnh hưởng AC-5 (kết quả tool không có trong đoạn truy xuất) và cách xếp nhóm độ trễ AC-33 | Spec mục 7 (Q-03); thiết kế mục 2 | TVP-109, TVP-074 | TQ-08 |
| KI-16 | Tín hiệu sớm | Đoạn mục 0 của mỗi tài liệu có thể chiếm hạng 1 với câu hỏi chung, làm giảm AC-9; chưa có số đo | Thiết kế "Câu hỏi liên quan"; review bước 0.3 G03-1-14 | TVP-080 | - |
| KI-17 | Ghi chú cho `test-impl` | `lookup_order` không trả địa chỉ, nên câu phí giao hoặc phí hai chiều của một đơn cụ thể không có đủ dữ liệu; đáp án golden không được giả định khu vực | Thiết kế 7.1, 7.2; `09#4`, `08#1` | TVP-078, TVP-061 | TQ-03 |
| KI-18 | Ghi chú cho `test-impl` | Tên sản phẩm của đơn không có trong danh sách ví dụ của `02#1` (có chủ đích); câu chính sách không kèm đơn về các sản phẩm này có 2 cách hiểu | Thiết kế 9.2; review bước 0.3 G03-1-13 | TVP-077 (ngoài phạm vi), TVP-121 | - |
| KI-19 | Ghi chú cho `test-impl` | 12 tài liệu không có kênh liên hệ cụ thể; câu trả lời nêu số hotline, email hay địa chỉ quầy là khẳng định bịa | Review bước 0.3 lượt 1, mục "Chất liệu cho golden"; spec mục 2 | TVP-069, TVP-097 | - |
| KI-20 | Khoảng trống spec | Định nghĩa biến thể chỉ gồm 4 loại; diễn đạt lại, câu dài nhiều nhiễu, nhiều câu hỏi gộp và cách viết số tiền chưa thuộc nhóm nào, và AC-3 không so với câu gốc | Spec mục 2, AC-3 | TVP-090, TVP-091, TVP-092, TVP-098, TVP-099 | TQ-11 |
| KI-21 | Ghi chú cho `test-impl` | Câu về DH-3016 "có trễ không" đã có một đáp án sau khi đổi `order_date` sang `2026-12-01`; câu tính số tiền hoàn của SP-4108 cần phép nhân và trừ phí kiện (diễn giải: phép tính nhiều bước là điểm dễ sai của model, chưa có số đo) | Thiết kế 9.2; review bước 0.3 G03-2-05, G03-2-01 | TVP-031, TVP-066 | - |
