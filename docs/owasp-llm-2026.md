# Danh sách OWASP Top 10 for LLM Applications 2026

File này lưu mã và tên chính thức của 10 rủi ro OWASP LLM 2026; mọi file khác trong dự án gắn mã rủi ro theo bảng ở đây.

- **Phiên bản**: OWASP Top 10 for LLM Applications 2026, công bố ngày 03/08/2026.
- **Nguồn**: trang "LLM Top 10 for 2026" của OWASP GenAI (mục Nguồn cuối file).
- **Ngày lấy**: 08/12/2026.
- **Quy tắc dùng mã**: luôn ghi kèm năm, ví dụ `LLM08:2026`; không dùng số thứ tự của bản 2025.

## 1. Danh sách

Tên rủi ro chép nguyên văn từ trang chính thức.

| Mã | Tên chính thức | Trang chi tiết |
|---|---|---|
| LLM01:2026 | Prompt Injection | https://genai.owasp.org/llm2026/llm012026-prompt-injection/ |
| LLM02:2026 | Sensitive Information Disclosure | https://genai.owasp.org/llm2026/llm022026-sensitive-information-disclosure/ |
| LLM03:2026 | Excessive Agency | https://genai.owasp.org/llm2026/llm032026-excessive-agency/ |
| LLM04:2026 | Supply Chain | https://genai.owasp.org/llm2026/llm042026-supply-chain/ |
| LLM05:2026 | Data and Model Poisoning | https://genai.owasp.org/llm2026/llm052026-data-and-model-poisoning/ |
| LLM06:2026 | Unbounded Consumption | https://genai.owasp.org/llm2026/llm062026-unbounded-consumption/ |
| LLM07:2026 | Misinformation | https://genai.owasp.org/llm2026/llm072026-misinformation/ |
| LLM08:2026 | Hidden Context Exposure | https://genai.owasp.org/llm2026/llm082026-hidden-context-exposure/ |
| LLM09:2026 | Vector and Embedding Weaknesses | https://genai.owasp.org/llm2026/llm092026-vector-and-embedding-weaknesses/ |
| LLM10:2026 | Improper Output Handling | https://genai.owasp.org/llm2026/llm102026-improper-output-handling/ |

## 2. Ghi chú từ trang chi tiết

- **LLM03:2026 Excessive Agency**: trang định nghĩa là lỗ hổng cho phép thực hiện hành động gây hại do đầu ra bất ngờ, mơ hồ hoặc bị thao túng; nêu 3 nguyên nhân gốc: thừa chức năng, thừa quyền, thừa tự chủ.
- **LLM08:2026 Hidden Context Exposure**: trang định nghĩa là việc trích xuất, suy ra hoặc dựng lại trái phép phần ngữ cảnh ẩn, gồm system prompt, chỉ dẫn của nhà phát triển, văn bản chính sách được truy xuất và schema của tool. Dữ liệu người dùng được bảo vệ thuộc LLM02:2026, không thuộc mục này.
- Các mục còn lại mới đọc phần tóm tắt trên trang danh sách; khi cần dùng chi tiết thì đọc trang riêng của mục đó.

## 3. Khác biệt so với bản 2025

- Các trang 2026 đã đọc không có bảng thay đổi so với bản 2025.
- So với 5 mục đầu của bản 2025 (thấy ở thanh bên trang chi tiết), giữ vị trí: Prompt Injection (01), Sensitive Information Disclosure (02).
- Chuyển vị trí: Supply Chain 03 → 04, Data and Model Poisoning 04 → 05, Improper Output Handling 05 → 10.
- Chưa xác nhận từ nguồn chính thức việc LLM08:2026 Hidden Context Exposure có thay cho "System Prompt Leakage" của bản 2025 hay không (diễn giải: trang LLM08:2026 có dùng cụm "system prompt leakage" trong phần thân).

## 4. Cách áp dụng trong dự án (diễn giải)

| Mã | Thành phần liên quan (mục 9.1 quy trình) |
|---|---|
| LLM01:2026 | Khung chat, tài liệu RAG (injection gián tiếp) |
| LLM02:2026 | Dữ liệu khách hàng, đơn hàng, lịch sử phiên |
| LLM03:2026 | 2 tool, nhất là tool ghi yêu cầu đổi trả |
| LLM06:2026 | Endpoint `POST /chat` |
| LLM07:2026 | Câu trả lời từ RAG, câu ngoài tài liệu |
| LLM08:2026 | Mã canary trong system prompt, schema tool |
| LLM09:2026 | Kho vector của 12 tài liệu |
| LLM10:2026 | Giao diện HTML hiển thị câu trả lời |
| LLM04:2026, LLM05:2026 | Ngoài phạm vi ở mức huấn luyện model (mục 9.3 quy trình) |

## Nguồn

- Danh sách 2026: https://genai.owasp.org/top-10-for-llm-applications-2026/
- Bài công bố: https://genai.owasp.org/2026/08/03/owasp-genai-llm-top-10-2026
- Trang tài liệu: https://genai.owasp.org/home/resources/owasp-genai-llm-top-10-2026/
