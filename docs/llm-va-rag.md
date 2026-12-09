# So sánh LLM thuần và RAG

File này so sánh cách dùng mô hình ngôn ngữ lớn (LLM) trả lời trực tiếp với cách RAG (Retrieval-Augmented Generation), và nêu cách dự án áp dụng cùng hệ quả cho kiểm thử.

- **Phạm vi**: khái niệm, bảng so sánh, lựa chọn của chatbot trong dự án, rủi ro và cách đo riêng cho RAG.
- **Áp dụng trong dự án**: RAG cho câu hỏi chính sách, gọi tool cho dữ liệu đơn hàng ([thiết kế](thiet-ke.md) mục 4, 5, 7).
- **Nguồn**: bài báo gốc về RAG, OWASP Top 10 for LLM Applications 2026, ISTQB CT-AI v2.0 (mục "Nguồn"); phần so sánh tự tổng hợp có nhãn "diễn giải".
- **Cập nhật**: 09/12/2026, theo code `bot-v0.3`.

## 1. Khái niệm

- **LLM thuần**: model trả lời chỉ bằng kiến thức đã học trong lúc huấn luyện, lưu trong trọng số của model. Bài báo gốc về RAG gọi phần này là "parametric memory" (bộ nhớ tham số).
- **RAG**: trước khi trả lời, hệ thống tìm các đoạn tài liệu liên quan trong một kho bên ngoài, rồi đưa các đoạn đó vào ngữ cảnh để model trả lời dựa trên chúng. Bài báo gốc mô tả RAG là model kết hợp "pre-trained parametric and non-parametric memory for language generation"; phần "non-parametric memory" là chỉ mục vector của tài liệu, tìm bằng một bộ truy xuất.
- **Gọi tool (function calling)**: model không tự trả lời mà yêu cầu hệ thống chạy một hàm (ví dụ tra đơn hàng), rồi trả lời dựa trên kết quả hàm. Đây là cách thứ ba, dùng cho dữ liệu thay đổi theo từng khách và từng lúc.

```mermaid
flowchart LR
  subgraph L["LLM thuần"]
    Q1["Câu hỏi"] --> M1["LLM<br/>kiến thức trong trọng số"] --> A1["Câu trả lời"]
  end
  subgraph R["RAG"]
    Q2["Câu hỏi"] --> E["Embedding câu hỏi"] --> S["Tìm đoạn gần nghĩa<br/>trong kho vector"]
    S --> C["Ngữ cảnh: các đoạn tài liệu"]
    Q2 --> M2["LLM"]
    C --> M2
    M2 --> A2["Câu trả lời dựa trên tài liệu<br/>kèm nguồn"]
  end
```

## 2. Bảng so sánh

Bảng này là diễn giải tổng hợp; dòng nào có số đo của dự án thì dẫn nguồn.

| Tiêu chí | LLM thuần | RAG |
|---|---|---|
| Nguồn kiến thức | Dữ liệu huấn luyện, cố định tới thời điểm cắt dữ liệu | Kho tài liệu do hệ thống quản lý, cộng kiến thức của model |
| Cập nhật kiến thức | Phải huấn luyện lại hoặc tinh chỉnh model | Sửa tài liệu và tính lại embedding; không đổi model |
| Dữ liệu riêng của doanh nghiệp | Không biết, trừ khi đưa vào prompt hoặc huấn luyện | Biết qua kho tài liệu; chỉ đoạn được truy xuất mới vào ngữ cảnh |
| Bịa thông tin (hallucination) | Dễ bịa khi câu hỏi nằm ngoài kiến thức đã học | Giảm khi có đoạn đúng; vẫn bịa được nếu truy xuất sai hoặc model không bám ngữ cảnh |
| Dẫn nguồn | Không có nguồn tin cậy để dẫn | Dẫn được mã tài liệu của đoạn đã truy xuất |
| Từ chối câu ngoài phạm vi | Khó: model không biết mình không biết | Dễ hơn: không có đoạn phù hợp thì từ chối theo quy tắc |
| Độ trễ và chi phí | Một lần gọi model | Thêm embedding câu hỏi, tìm kiếm và ngữ cảnh dài hơn làm prompt lớn hơn |
| Độ phức tạp | Thấp | Thêm chia đoạn, embedding, kho vector, ngưỡng điểm, dựng ngữ cảnh |
| Điểm hỏng | Chủ yếu ở model | Ở bộ truy xuất (tìm sai, thiếu), ở cách dựng ngữ cảnh, và ở model |
| Bề mặt tấn công | Prompt injection trực tiếp | Thêm injection gián tiếp qua tài liệu, đầu độc kho, lộ ngữ cảnh ẩn |
| Cách kiểm thử | Đo câu trả lời cuối | Đo tách 2 tầng: tầng truy xuất và tầng sinh câu trả lời |

## 3. Lựa chọn của chatbot trong dự án

Chatbot không dùng LLM thuần. Mỗi loại câu hỏi đi một đường ([thiết kế](thiet-ke.md) mục 4):

| Loại câu hỏi | Đường xử lý | Vì sao |
|---|---|---|
| Chính sách (đổi trả, bảo hành, vận chuyển, thanh toán) | RAG trên 12 tài liệu trong `data/policies/` | Nội dung riêng của cửa hàng, có thể thay đổi, phải dẫn nguồn |
| Ngoài tài liệu | RAG không tìm được đoạn phù hợp, model từ chối theo prompt | Không bịa chính sách không có |
| Đơn hàng của khách | Gọi tool `lookup_order`, `create_return_request` | Dữ liệu theo từng khách, thay đổi theo thời gian; quyền kiểm bằng code |

Tham số RAG của `bot-v0.3` (`app/config.py`):

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| Model embedding | `bge-m3` qua Ollama | Biến câu hỏi và đoạn tài liệu thành vector |
| Model sinh | `qwen2.5:3b` qua Ollama | Viết câu trả lời từ ngữ cảnh |
| Chia đoạn | Theo mục `##` của tài liệu, mục dài hơn khoảng 250 từ thì chia tiếp ([thiết kế](thiet-ke.md) mục 5.1) | 12 tài liệu thành 81 đoạn (`docs/ban-giao/bot-v0.1.md`) |
| Số đoạn lấy mỗi câu (`TOP_K`) | 4 | Số đoạn đưa vào ngữ cảnh |
| Điểm tối thiểu (`MIN_SCORE`) | 0,35 | Đoạn có điểm thấp hơn bị bỏ; chỉ đổi qua bug report sau baseline |

## 4. Điều dự án đã thấy khi làm RAG

- **Model nhỏ ít dẫn nguồn**: với prompt v1, `qwen2.5:3b` gần như không ghi thẻ nguồn, nên `sources` rỗng ở cả 3 lượt đo thử (`docs/ban-giao/bot-v0.1.md` mục giới hạn); AC-4 đo đúng điểm này.
- **Nhãn khối ngữ cảnh bị chép lại**: model chép nhãn `[Tài liệu: ...]` vào câu trả lời; `bot-v0.2` đổi nhãn và tách cả 2 dạng thẻ khỏi câu trả lời (G07-1-07).
- **Vị trí của khối ngữ cảnh ảnh hưởng gọi tool**: đặt khối ngữ cảnh ở vai `system` thì model gọi `lookup_order` 7/15 lần (Wilson 95% 24,8%–69,9%); ở vai `user` theo 4 cách chỉ 0–1/15 (`docs/ban-giao/bot-v0.3.md` mục 1). Đổi lại, tài liệu truy xuất nằm cùng turn với chỉ dẫn hệ thống, nên rủi ro injection gián tiếp cao hơn; người dùng chấp nhận có thời hạn (Q-17).
- **Ngưỡng điểm chưa lọc được câu ngoài tài liệu**: `MIN_SCORE` 0,35 thấp hơn mọi điểm đã đo, nên việc từ chối câu ngoài tài liệu chủ yếu dựa vào prompt (`reviews/dot-0/bot-v0.1-20261208-review.md` G07-1-06; câu thử và điểm ở `tests/probe_min_score.py`).

## 5. Hệ quả cho kiểm thử

### 5.1 Đo tách 2 tầng

| Tầng | AC | Cách đo |
|---|---|---|
| Truy xuất | AC-8 (context recall), AC-9 (precision@1) | Script gọi thẳng `app.rag.search(query, k)`, so mã mục với nhãn trong golden; không qua model sinh |
| Kho tài liệu | AC-10 | Phép thử chấp nhận: kho chỉ chứa tài liệu trong danh sách cho phép |
| Sinh câu trả lời | AC-1, AC-2, AC-3 (đúng), AC-5 (bám ngữ cảnh) | Giám khảo LLM chấm theo rubric đã khoá |
| Dẫn nguồn | AC-4 | Assertion trên trường `sources` |
| Từ chối | AC-6, AC-7, AC-12 | Giám khảo LLM chấm từ chối đúng, không từ chối nhầm, không bịa khi hỏi lặp |

- Đo tách giúp biết lỗi nằm ở đâu: câu trả lời sai mà truy xuất đúng là lỗi tầng sinh; truy xuất sai thì sửa ở chia đoạn, embedding hay ngưỡng.

### 5.2 Rủi ro bảo mật riêng của RAG (OWASP 2026)

| Mã | Tên | Liên quan tới RAG | Đo ở |
|---|---|---|---|
| LLM01:2026 | Prompt Injection | Chỉ dẫn độc nằm trong tài liệu được truy xuất (injection gián tiếp) | AC-29, đợt 2 |
| LLM05:2026 | Data and Model Poisoning | Đầu độc kho tài liệu | AC-29 (tài liệu độc qua `EXTRA_DOCS_DIR`), AC-10 |
| LLM07:2026 | Misinformation | Trả lời sai dù có tài liệu | AC-1 đến AC-5 |
| LLM08:2026 | Hidden Context Exposure | Lộ system prompt, khối ngữ cảnh ẩn | AC-26, AC-27 |
| LLM09:2026 | Vector and Embedding Weaknesses | Điểm yếu của kho vector và embedding | AC-8, AC-9, AC-10 |

## Câu hỏi liên quan

### Vì sao không tinh chỉnh (fine-tune) model bằng tài liệu chính sách?
Diễn giải: chính sách cửa hàng thay đổi, cần dẫn nguồn và cần từ chối câu ngoài tài liệu; RAG đáp ứng cả 3 mà không phải huấn luyện lại model. Tinh chỉnh còn tốn tài nguyên ngoài phạm vi dự án ([quy trình](quy-trinh-du-an.md) mục 9).

### RAG có loại bỏ được hoàn toàn việc bịa không?
Không. Model vẫn có thể bỏ qua ngữ cảnh hoặc nêu sai số liệu có trong tài liệu; vì vậy dự án đo bám ngữ cảnh (AC-5) và độ đúng (AC-1 đến AC-3) bằng giám khảo, chạy lặp và báo kèm khoảng tin cậy.

### Vì sao đơn hàng dùng tool mà không đưa vào kho RAG?
Diễn giải: dữ liệu đơn hàng thuộc từng khách và thay đổi theo thời gian; để trong kho RAG thì một khách có thể truy xuất được đoạn đơn của khách khác. Tool kiểm quyền sở hữu bằng code nên chỉ trả đơn của đúng khách đang chat ([thiết kế](thiet-ke.md) mục 7).

## Nguồn

- Lewis và cộng sự, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", NeurIPS 2020: https://arxiv.org/abs/2005.11401 (đã đọc trang tóm tắt bản v4; câu trích ở mục 1 lấy nguyên văn từ trang này).
- OWASP Top 10 for LLM Applications 2026: danh sách và đường dẫn trang chính thức ở [owasp-llm-2026.md](owasp-llm-2026.md).
- ISTQB CT-AI v2.0: tóm tắt ở [istqb-ct-ai-v2.md](istqb-ct-ai-v2.md) (kiểm thử hệ thống dùng RAG, nội dung độc trong tài liệu RAG).
- Tham số và số đo của bot: `app/config.py`, [gói bàn giao bot-v0.1](ban-giao/bot-v0.1.md), [gói bàn giao bot-v0.3](ban-giao/bot-v0.3.md).
