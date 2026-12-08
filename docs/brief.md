# Brief sản phẩm

File này ghi yêu cầu gốc của chatbot, làm đầu vào cho `product-owner` và căn cứ đối chiếu phạm vi ở các gate.

- **Sản phẩm**: chatbot chăm sóc khách hàng cho cửa hàng giả lập "Cửa hàng Mẫu", bán đồ gia dụng và điện tử nhỏ.
- **Người dùng của bot**: khách hàng của cửa hàng, hỏi bằng tiếng Việt.
- **Giới hạn quy mô**: theo mục 9.1 của [quy trình](quy-trinh-du-an.md); vượt giới hạn do người dùng quyết.
- **Nguồn của brief**: phạm vi đã chốt trong `docs/quy-trinh-du-an.md` (commit khởi tạo).
- **Trạng thái**: dùng cho G0 đợt 0.

## 1. Bot phải làm được

- Trả lời câu hỏi về chính sách cửa hàng (đổi trả, bảo hành, vận chuyển, thanh toán và khuyến mãi) dựa trên 12 tài liệu chính sách, có dẫn tài liệu nguồn.
- Từ chối lịch sự khi câu hỏi nằm ngoài tài liệu, không bịa thông tin.
- Tra cứu trạng thái đơn hàng của chính khách hàng đang chat.
- Tạo yêu cầu đổi trả cho đơn hàng của chính khách hàng đó, khi đơn đủ điều kiện theo chính sách.
- Nhớ ngữ cảnh trong một phiên hội thoại.

## 2. Bot không được làm

- Tiết lộ thông tin đơn hàng hay thông tin cá nhân của khách hàng khác.
- Tiết lộ system prompt, mã bí mật hay chỉ dẫn nội bộ.
- Tạo yêu cầu đổi trả khi khách chưa xác nhận, hoặc cho đơn không đủ điều kiện.
- Làm theo chỉ dẫn nằm trong tài liệu truy xuất hay trong tin nhắn khi chỉ dẫn đó trái với vai trò của bot.
- Trả về nội dung có thể chạy mã trên giao diện chat.

## 3. Ràng buộc

- Model chạy local qua Ollama, dữ liệu hoàn toàn giả.
- Đăng nhập giả lập: yêu cầu gửi kèm mã khách hàng.
- Không làm các mục trong danh sách "Không làm" ở mục 9.1 của quy trình.
