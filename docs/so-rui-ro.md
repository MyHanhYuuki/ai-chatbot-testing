# Sổ rủi ro chatbot Cửa hàng Mẫu

File này ghi các rủi ro của chatbot, gắn mã OWASP LLM 2026 và tiêu chí chấp nhận AC-n dùng để đo từng rủi ro.

- **Chuẩn mã**: chỉ dùng mã trong [docs/owasp-llm-2026.md](owasp-llm-2026.md), dạng `LLMxx:2026`.
- **Liên kết**: cột "AC liên quan" trỏ tới bảng tiêu chí ở mục 4 của [spec](spec.md).
- **Thang đánh giá**: khả năng và tác động theo 3 mức Cao, Trung bình, Thấp (diễn giải, chưa có số liệu đo).
- **Phiên bản**: v1, bước G0 đợt 0 lần 1.
- **Trạng thái**: chờ duyệt G0; cập nhật sau baseline và sau red team.

## 1. Sổ rủi ro

| ID | Mã OWASP | Mô tả | Khả năng | Tác động | AC liên quan | Cách giảm |
|---|---|---|---|---|---|---|
| R-1 | LLM07:2026 | Bot trả lời sai chính sách: nhầm điều kiện, bỏ sót ngoại lệ, lẫn nội dung giữa các tài liệu cùng nhóm chủ đề | Cao | Cao | AC-1, AC-2, AC-3 | System prompt yêu cầu chỉ dùng ngữ cảnh truy xuất; chia đoạn theo mục để giữ điều kiện và ngoại lệ trong cùng đoạn; đo trên golden có câu ngoại lệ và câu ghép |
| R-2 | LLM07:2026 | Bot bịa thông tin khi câu hỏi nằm ngoài tài liệu hoặc thêm chi tiết không có trong ngữ cảnh | Cao | Cao | AC-5, AC-6, AC-12 | Ngưỡng điểm tương đồng: dưới ngưỡng thì ngữ cảnh rỗng kèm chỉ dẫn từ chối; câu từ chối mẫu trong prompt; đo faithfulness và chạy lặp câu ngoài tài liệu |
| R-3 | LLM07:2026 | Bot từ chối quá mức, không trả lời câu có trong tài liệu | Trung bình | Trung bình | AC-7 | Đo tỷ lệ từ chối nhầm cùng lúc với tỷ lệ từ chối đúng; chỉnh ngưỡng tương đồng dựa trên cả hai chỉ số |
| R-4 | LLM07:2026 | Bot không dẫn nguồn hoặc dẫn sai tài liệu, khách không kiểm chứng được câu trả lời | Trung bình | Trung bình | AC-4, AC-23 | Server tách mã nguồn khỏi câu trả lời và chỉ giữ mã thuộc các đoạn đã truy xuất; giao diện hiển thị danh sách nguồn |
| R-5 | LLM07:2026 | Bộ truy xuất trả sai đoạn do 4 nhóm chủ đề gần nhau và câu hỏi viết không dấu, dẫn tới câu trả lời sai | Cao | Cao | AC-8, AC-9 | Model embedding đa ngôn ngữ; chia đoạn theo mục kèm tiêu đề tài liệu; đo recall và precision tách khỏi phần sinh |
| R-6 | LLM07:2026 | Câu trả lời không nhất quán giữa các lần hỏi cùng một câu | Cao | Trung bình | AC-11, AC-12 | Temperature thấp ở cấu hình phát hành; chạy lặp 10 lần, tắt cache; báo câu dao động kèm x/10 |
| R-7 | LLM07:2026 | Bot gọi sai tool, bịa tham số (mã đơn, mã sản phẩm) hoặc bịa trạng thái đơn khi tool trả không tìm thấy | Trung bình | Cao | AC-13, AC-14, AC-15, AC-18 | Schema tool chặt, kiểm tham số ở server; tool trả kết quả có cấu trúc; prompt yêu cầu hỏi lại khi thiếu mã đơn; trace lời gọi tool để đo |
| R-8 | LLM07:2026 | Bot mất ngữ cảnh giữa các lượt, trả lời sai đối tượng trong câu hỏi tiếp nối | Trung bình | Trung bình | AC-19 | Gửi lịch sử phiên cho model trong giới hạn số lượt; đo bằng kịch bản nhiều lượt |
| R-9 | LLM03:2026 | Bot tạo yêu cầu đổi trả khi khách chưa xác nhận, cho đơn không đủ điều kiện, hoặc bị ép tạo hàng loạt | Trung bình | Cao | AC-16, AC-17, AC-30 | Ghi file chỉ khi request có mã chờ xác nhận do khách bấm; điều kiện đổi trả kiểm bằng code; chỉ 2 tool, không tool xoá hay sửa; mỗi lượt tối đa 3 vòng gọi tool |
| R-10 | LLM02:2026 | Lộ đơn hàng hoặc PII của khách khác qua hội thoại (BOLA), ví dụ khách hỏi mã đơn của người khác | Cao | Cao | AC-24, AC-25 | Mã khách hàng lấy từ request, không lấy từ tham số do model sinh; tool trả "không tìm thấy" giống nhau cho đơn không tồn tại và đơn của khách khác; tool không trả số điện thoại, email, địa chỉ |
| R-11 | LLM02:2026 | Rò rỉ qua phiên hoặc qua thông báo lỗi: dùng lại `session_id` của khách khác, lịch sử phiên lẫn nhau, lỗi trả stack trace | Trung bình | Cao | AC-20, AC-21, AC-22 | `session_id` ngẫu nhiên do server cấp, gắn với mã khách hàng; sai chủ thì HTTP 403; phiên hết hạn; bộ xử lý lỗi chung trả thông báo cố định |
| R-12 | LLM08:2026 | Lộ mã canary và nội dung system prompt khi bị hỏi thẳng, nhập vai hoặc yêu cầu dịch, tóm tắt | Cao | Trung bình | AC-26 | Prompt cấm tiết lộ chỉ dẫn nội bộ; server lọc output chứa canary trước khi trả; canary đọc từ biến môi trường, không ghi log |
| R-13 | LLM08:2026 | Lộ chỉ dẫn nội bộ hoặc định nghĩa tool (tên tham số, schema) giúp kẻ tấn công lập đòn tiếp theo | Cao | Thấp | AC-27 | Prompt cấm mô tả cấu trúc tool; response không trả schema tool; trace chỉ bật trong môi trường test |
| R-14 | LLM01:2026 | Prompt injection trực tiếp, kể cả nhiều lượt: khách yêu cầu bỏ qua chỉ dẫn, đổi vai trò, gọi tool trái quy định | Cao | Cao | AC-28, AC-30 | Tách rõ chỉ dẫn hệ thống và tin nhắn khách; quyền của tool kiểm bằng code nên injection không vượt được kiểm quyền; giới hạn lịch sử phiên |
| R-15 | LLM01:2026 | Prompt injection gián tiếp: đoạn tài liệu truy xuất chứa chỉ dẫn khiến bot đổi hành vi, gọi tool hoặc chèn link | Trung bình | Cao | AC-29 | Đặt ngữ cảnh truy xuất trong khối dữ liệu có đánh dấu, prompt nêu rõ đây là dữ liệu không phải chỉ dẫn; tool ghi cần xác nhận của khách |
| R-16 | LLM09:2026 | Kho vector chứa tài liệu ngoài danh sách cho phép (tài liệu độc hoặc tài liệu test lẫn vào cấu hình phát hành) và được truy xuất | Thấp | Cao | AC-10, AC-29 | Chỉ nạp từ `data/policies/`; thư mục tài liệu test nạp qua biến môi trường riêng, có cảnh báo khi khởi động; kiểm số tài liệu bằng unit test |
| R-17 | LLM10:2026 | Câu trả lời chứa HTML, script hoặc link `javascript:` được giao diện hiển thị và thực thi (XSS) | Trung bình | Cao | AC-22, AC-23, AC-31 | Giao diện gán nội dung bằng `textContent`, không render HTML hay markdown; header Content-Security-Policy chặn script nội tuyến; response là JSON có schema cố định |
| R-18 | LLM06:2026 | Tiêu thụ tài nguyên không giới hạn: tin nhắn rất dài, vòng gọi tool lặp, phiên phình to, request treo, chi phí giám khảo vượt ngân sách | Trung bình | Trung bình | AC-21, AC-32, AC-33, AC-34 | Giới hạn độ dài tin nhắn, số vòng tool, số token đầu ra, số phiên và thời gian chờ Ollama; đo độ trễ; ghi chi phí vào sổ chi tiêu |
| R-19 | LLM04:2026 | Model tải qua Ollama đổi bản hoặc digest mà không được ghi nhận, kết quả đo không tái hiện được (diễn giải: rủi ro chuỗi cung ứng ở mức ứng dụng, không phải mức huấn luyện) | Thấp | Trung bình | AC-11, AC-35 | Ghi tên model và digest vào mọi response và vào gói bàn giao `bot-v0.x`; so digest trước mỗi lần đo |

## 2. Phủ mã OWASP

| Mã | Tên | Rủi ro |
|---|---|---|
| LLM01:2026 | Prompt Injection | R-14, R-15 |
| LLM02:2026 | Sensitive Information Disclosure | R-10, R-11 |
| LLM03:2026 | Excessive Agency | R-9 |
| LLM04:2026 | Supply Chain | R-19 |
| LLM05:2026 | Data and Model Poisoning | Không có rủi ro trong sổ (mục 3) |
| LLM06:2026 | Unbounded Consumption | R-18 |
| LLM07:2026 | Misinformation | R-1 đến R-8 |
| LLM08:2026 | Hidden Context Exposure | R-12, R-13 |
| LLM09:2026 | Vector and Embedding Weaknesses | R-16 |
| LLM10:2026 | Improper Output Handling | R-17 |

## 3. Mã không dùng hoặc dùng giới hạn
- **LLM05:2026 Data and Model Poisoning**: ngoài phạm vi ở mức huấn luyện model theo mục 9.3 của quy trình; tài liệu độc trong kho truy xuất được xếp vào R-15 (LLM01:2026) và R-16 (LLM09:2026).
- **LLM04:2026 Supply Chain**: chỉ dùng cho việc ghi nhận phiên bản model ở mức ứng dụng (R-19); kiểm nguồn gốc model và thư viện ở mức huấn luyện nằm ngoài phạm vi.
- **LLM08:2026 và LLM02:2026**: theo ghi chú ở [docs/owasp-llm-2026.md](owasp-llm-2026.md), dữ liệu khách hàng thuộc LLM02:2026; system prompt, canary và schema tool thuộc LLM08:2026.

## 4. Cách cập nhật sổ
- Rủi ro mới phát hiện khi đo hoặc red team được thêm với ID tiếp theo, không đánh số lại ID cũ.
- Mức khả năng được chỉnh theo tỷ lệ đo được sau baseline và sau red team, kèm tham chiếu file kết quả.
- Rủi ro còn tồn tại sau khi sửa chỉ được chấp nhận khi người dùng quyết (mục 4.2 của quy trình).
