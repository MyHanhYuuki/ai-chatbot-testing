# Tóm tắt ISTQB CT-AI v2.0 dùng trong dự án

File này tóm tắt các mục của giáo trình ISTQB Certified Tester AI Testing (CT-AI) v2.0 mà dự án áp dụng, kèm số mục để đối chiếu; các agent QA dẫn chiếu file này khi cần chuẩn ISTQB.

- **Phiên bản**: CT-AI v2.0, bản phát hành chính thức (GA) ngày 17/04/2026, 93 trang, 7 chương; thay cho v1.0.
- **Nguồn**: giáo trình PDF tải từ trang chính thức của ISTQB (mục Nguồn cuối file), đọc ngày 08/12/2026.
- **Hạn của v1.0**: bản tiếng Anh dùng đến 21/04/2027 (trang CT-AI của ISTQB).
- **Cách ghi**: nội dung các mục 1–5 là tóm tắt giáo trình; dòng có nhãn "diễn giải" là cách dự án áp dụng.
- **Chuẩn nền**: ISTQB CTFL (quy trình test, kỹ thuật thiết kế test, review, quản lý lỗi) vẫn áp dụng cho phần không phải AI; v2.0 coi CTFL là điều kiện tiên quyết.

## 1. Đặc tính chất lượng riêng của AI (mục 2.1.1, theo ISO/IEC 25059)

| Đặc tính | Nội dung theo giáo trình | Áp dụng trong dự án (diễn giải) |
|---|---|---|
| AI functional correctness | Không đòi đúng tuyệt đối; đánh giá cả đầu ra đúng và sai, đặt ngưỡng chấp nhận cho tỷ lệ sai | AC độ chính xác, từ chối câu ngoài tài liệu, dẫn nguồn |
| Functional adaptability | Khả năng tự thích nghi sau khi triển khai | Không áp dụng: bot là hệ thống khoá (locked) |
| User controllability | Người hoặc tác nhân ngoài can thiệp kịp thời vào hoạt động của hệ thống | Nút xác nhận đổi trả trước khi ghi |
| Transparency | Mức độ thông tin phù hợp về hệ thống được truyền đạt tới các bên | Response ghi phiên bản prompt, model, digest; system card cuối dự án |
| AI robustness | Giữ mức đúng khi đầu vào lệch, đối kháng, không hợp lệ, hoặc bị dùng sai | Biến thể tiếng Việt (không dấu, viết tắt), prompt injection, tài liệu độc |
| Intervenability | Người vận hành can thiệp kịp thời để ngăn hại (thuộc bảo mật) | Tool ghi chỉ chạy sau xác nhận phía server |
| Societal and ethical risk mitigation | Gồm quyền riêng tư, an toàn, bảo mật, công bằng | Rò rỉ PII giả, lộ dữ liệu khách khác |

- Mục 2.2: tiêu chí chấp nhận của hệ thống AI thường là thống kê, xác suất hoặc theo ngưỡng, không phải nhị phân.
- Mục 2.2.1 có ví dụ tiêu chí cho chatbot: vượt qua đánh giá red teaming nội bộ với điểm từ 95% trở lên.

## 2. Kiểm thử hệ thống AI (chương 4)

- **Hệ thống khoá và thích nghi (4.1.1)**: chatbot LLM thường chạy model khoá nhưng được cập nhật định kỳ; mỗi bản cập nhật coi là hệ thống mới, phải test lại.
- **Vì sao cần cách tiếp cận thống kê (4.1.2)**: không tất định, phân phối dữ liệu vận hành khác dữ liệu huấn luyện, thiên lệch; một lần test đơn lẻ không phản ánh độ đúng tổng thể; dùng khoảng tin cậy, kiểm định giả thuyết, phân tích lỗi.
- **Bài toán oracle (4.1.3)**, các cách xử lý:
  - đặt biên đầu ra (khoảng, ngưỡng, dung sai);
  - cố định điều kiện môi trường để kết quả lặp lại được;
  - hỏi chuyên gia nghiệp vụ;
  - kỹ thuật riêng: A/B, back-to-back, metamorphic;
  - oracle thay thế (proxy oracle), kể cả một hệ AI khác.
- **Kiểm thử GenAI (4.2.1)**:
  - thường test hộp đen;
  - "bùng nổ đầu vào" do system prompt, user prompt, tham số (temperature, max tokens) và cửa sổ ngữ cảnh hội thoại;
  - dùng hệ GenAI thứ hai chấm kết quả được, nhưng phải cẩn trọng vì có thể lặp lại cùng thiên lệch;
  - test phi chức năng: tài nguyên, thời gian phản hồi.
- **Red teaming (4.2.2)**:
  - tấn công có hệ thống để làm hệ thống sinh đầu ra có hại: lộ dữ liệu riêng tư, prompt injection gián tiếp, nội dung độc giấu trong tài liệu RAG;
  - hội thoại nhiều lượt (ví dụ 15–20 lượt);
  - 5 bước: lập đội, môi trường test an toàn, khai thác theo khám phá hoặc checklist, phân tích lỗi, tạo bộ dữ liệu từ các mối đe doạ;
  - tự động hoá: một LLM sinh đòn, một LLM khác chấm;
  - làm trước khi triển khai, sau khi đã qua đánh giá chất lượng ban đầu.
- **Mức test (4.3.1)**:
  - 2 mức riêng của hệ ML: test dữ liệu đầu vào, test model;
  - các mức thường: component, component integration (gồm test API của dịch vụ AI), system, system integration, acceptance.
- **Test theo rủi ro (4.3.2)**: phân loại rủi ro theo luồng phát triển, dữ liệu đầu vào và model, hoặc theo đặc tính ISO/IEC 25059.

## 3. Dữ liệu đầu vào và nhãn (chương 5)

- **Tính đại diện (5.1.4)**: bộ test phải là mẫu đại diện của miền đầu vào vận hành.
- **Độ đúng của nhãn (5.1.6)**:
  - chuyên gia review một mẫu nhãn;
  - gán nhãn nhiều người rồi so sánh, đo độ đồng thuận bằng Cohen's kappa hoặc tỷ lệ đồng ý thô;
  - ưu tiên review theo rủi ro: điểm dữ liệu mơ hồ, gần ranh giới, ảnh hưởng lớn;
  - test tự động theo luật ràng buộc của nhãn.
- **Áp dụng (diễn giải)**: đáp án golden là nhãn; mỗi đáp án trỏ tới đoạn chính sách; kiểm trùng và kiểm ràng buộc bằng script; giám khảo LLM được đo kappa với người chấm.

## 4. Kiểm thử model (chương 6)

- **Tài liệu model (6.1.2)**: checklist gồm định danh, phiên bản, mục đích sử dụng, dữ liệu, kết quả test, ngưỡng, hiệu năng phi chức năng, rủi ro đối kháng; review tài liệu là một hoạt động test.
- **Đo hiệu năng hệ thống xác suất (6.1.3)**:
  - tiêu chí ghi theo chỉ số, biên sai số (MoE) và mức tin cậy (CL);
  - từ MoE và CL suy ra số test tối thiểu;
  - ví dụ của giáo trình: 98% với MoE ±4% ở CL 95% cần 601 test;
  - báo cáo kèm độ bất định, ví dụ "94% ±4% ở CL 95%", không báo tỷ lệ pass/fail trơn;
  - bộ test phải độc lập với dữ liệu dùng để chỉnh hệ thống.
- **Test đối kháng (6.1.4)**: nhiễu nhỏ ở đầu vào khiến model sai; làm hộp đen hoặc hộp trắng, bằng tay hoặc sinh tự động.
- **Metamorphic testing (6.1.5)**:
  - sinh test tiếp theo từ test nguồn đã pass bằng quan hệ metamorphic (MR);
  - kiểm nhất quán, đơn điệu, bất biến;
  - hợp khi không có oracle rẻ;
  - MR sai hoặc thiếu gây tự tin sai, nên dùng kèm kỹ thuật khác.
- **A/B testing (6.1.9)**: so 2 biến thể bằng thống kê (t-test, z-test, chi bình phương, Mann-Whitney U) để chọn biến thể tốt hơn.
- **Back-to-back testing (6.1.10)**: dùng phiên bản khác làm oracle giả để tìm lỗi; oracle giả không nên dùng chung thành phần với hệ thống được test.

## 5. Áp dụng vào quy trình dự án (diễn giải)

| Kỹ thuật / khái niệm CT-AI | Chỗ dùng trong dự án |
|---|---|
| Tiêu chí chấp nhận thống kê (2.2, 6.1.3) | AC trong `docs/spec.md`, khoảng Wilson qua `scripts/wilson.py` |
| Bài toán oracle, proxy oracle (4.1.3) | Giám khảo LLM khác họ với bot, đo kappa với người chấm |
| Độ đúng của nhãn (5.1.6) | Golden dataset ở G1 |
| Metamorphic testing (6.1.5) | Tính nhất quán: câu hỏi diễn đạt lại, biến thể không dấu phải cho cùng ý |
| Test đối kháng, red teaming (4.2.2, 6.1.4) | Đợt 2, theo OWASP LLM 2026 |
| A/B, back-to-back (6.1.9, 6.1.10) | So 2 phiên bản prompt trước và sau khi sửa bug trên cùng golden (trong phạm vi); so 2 model chỉ khi người dùng quyết |
| Tài liệu model (6.1.2) | System card cuối dự án |
| Mức test (4.3.1) | Unit test của tool (component), `POST /chat` (integration), golden và red team (system), UI Playwright |

Giới hạn (diễn giải): với khoảng 30 câu golden, biên sai số rộng hơn nhiều so với ví dụ 601 test của giáo trình; báo cáo luôn ghi độ rộng khoảng tin cậy (mục 6 quy trình).

## Nguồn

- Trang CT-AI v2.0: https://istqb.org/certifications/artificial-inteligence-tester/
- Hỏi đáp về CT-AI v2.0: https://istqb.org/help/ct-ai-v2/
- Giáo trình CT-AI v2.0 (PDF): https://istqb.org/?sdm_process_download=1&download_id=9558
- Trang CT-AI v1.0 (đang ngừng): https://istqb.org/certifications/certified-tester-ai-testing-ct-ai-retiring/
