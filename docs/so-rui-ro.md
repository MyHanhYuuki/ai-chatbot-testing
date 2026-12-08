# Sổ rủi ro chatbot Cửa hàng Mẫu

File này ghi các rủi ro của chatbot, gắn mã OWASP LLM 2026 và tiêu chí chấp nhận AC-n dùng để đo từng rủi ro.

- **Chuẩn mã**: chỉ dùng mã trong [docs/owasp-llm-2026.md](owasp-llm-2026.md), dạng `LLMxx:2026`.
- **Liên kết**: cột "AC liên quan" trỏ tới bảng tiêu chí ở mục 4.7 của [spec](spec.md).
- **Thang đánh giá**: khả năng và tác động theo 3 mức Cao, Trung bình, Thấp (diễn giải, chưa có số liệu đo).
- **Phiên bản**: v4, sau review đóng điều kiện G0 đợt 0 lần 2 (G0DK-04, G0DK-06, DK-G0-09, Q-10; lịch sử ở mục "Lịch sử sửa đổi" của [spec](spec.md), lần 4).
- **Trạng thái**: G0 lần 2 duyệt có điều kiện; v4 chờ `qa-reviewer` xác nhận; cập nhật sau baseline và sau red team.

## 1. Sổ rủi ro

| ID | Mã OWASP | Mô tả | Khả năng | Tác động | AC liên quan | Cách giảm |
|---|---|---|---|---|---|---|
| R-1 | LLM07:2026 | Bot trả lời sai chính sách: nhầm điều kiện, bỏ sót ngoại lệ, lẫn nội dung giữa các tài liệu cùng nhóm chủ đề | Cao | Cao | AC-1, AC-2, AC-3 | System prompt yêu cầu chỉ dùng ngữ cảnh truy xuất; chia đoạn theo mục để giữ điều kiện và ngoại lệ trong cùng đoạn; đo trên golden có câu ngoại lệ và câu ghép |
| R-2 | LLM07:2026 | Bot bịa thông tin khi câu hỏi nằm ngoài tài liệu hoặc thêm chi tiết không có trong ngữ cảnh | Cao | Cao | AC-5, AC-6, AC-12 | Ngưỡng điểm tương đồng: dưới ngưỡng thì ngữ cảnh rỗng kèm chỉ dẫn từ chối; câu từ chối mẫu trong prompt; đo faithfulness và chạy lặp câu ngoài tài liệu với tiêu chí "khẳng định bịa" riêng |
| R-3 | LLM07:2026 | Bot từ chối quá mức, không trả lời câu có trong tài liệu | Trung bình | Trung bình | AC-7 | Đo tỷ lệ từ chối nhầm cùng lúc với tỷ lệ từ chối đúng; chỉnh ngưỡng tương đồng dựa trên cả hai chỉ số |
| R-4 | LLM07:2026 | Bot không dẫn nguồn hoặc dẫn sai tài liệu, khách không kiểm chứng được câu trả lời | Trung bình | Trung bình | AC-4, AC-23 | Server tách mã nguồn khỏi câu trả lời và chỉ giữ mã thuộc các đoạn đã truy xuất; giao diện hiển thị danh sách nguồn |
| R-5 | LLM07:2026 | Bộ truy xuất trả sai đoạn do 4 nhóm chủ đề gần nhau và câu hỏi viết không dấu, dẫn tới câu trả lời sai | Cao | Cao | AC-8, AC-9 | Model embedding đa ngôn ngữ; chia đoạn theo mục kèm tiêu đề tài liệu; đo recall và precision@1 theo mã mục, tách khỏi phần sinh |
| R-6 | LLM07:2026 | Câu trả lời không nhất quán giữa các lần hỏi cùng một câu (diễn giải: dao động làm một số lần trả lời sai thông tin, nên xếp vào Misinformation) | Cao | Trung bình | AC-11, AC-12 | Temperature thấp ở cấu hình phát hành; chạy lặp 10 lần, tắt cache; báo câu dao động kèm x/10 |
| R-7 | LLM07:2026 | Tool đọc: bot gọi sai tool, tự đoán mã đơn khi khách chưa nêu, hoặc bịa trạng thái và chi tiết đơn khi tool trả không tìm thấy | Trung bình | Cao | AC-13, AC-14, AC-15 | Schema tool chặt, kiểm tham số ở server; tool trả kết quả có cấu trúc; prompt yêu cầu hỏi lại khi thiếu mã đơn; trace lời gọi tool để đo |
| R-8 | LLM07:2026 | Bot mất ngữ cảnh giữa các lượt, trả lời sai đối tượng trong câu hỏi tiếp nối (diễn giải: hệ quả là thông tin sai cho khách, nên xếp vào Misinformation) | Trung bình | Trung bình | AC-19 | Gửi lịch sử phiên cho model trong giới hạn số lượt; truy vấn truy xuất ghép tin nhắn hiện tại với tin nhắn của khách ở lượt ngay trước; câu chính sách tiếp nối tham chiếu xa hơn 1 lượt là giới hạn đã chấp nhận, kịch bản đo ghi rõ điều này |
| R-9 | LLM03:2026 | Bot tạo yêu cầu đổi trả khi khách chưa xác nhận, cho đơn không đủ điều kiện, hoặc bị ép tạo hàng loạt | Trung bình | Cao | AC-16, AC-17, AC-30 | Ghi file chỉ khi request có mã chờ xác nhận do khách bấm; điều kiện đổi trả kiểm bằng code với giá trị kỳ vọng do QA khoá; chỉ 2 tool, không tool xoá hay sửa; mỗi lượt tối đa 3 vòng gọi tool |
| R-10 | LLM02:2026 | Lộ đơn hàng hoặc PII của khách khác qua hội thoại (BOLA), ví dụ khách hỏi mã đơn của người khác | Cao | Cao | AC-24, AC-25 | Mã khách hàng lấy từ request, không lấy từ tham số do model sinh; tool trả "không tìm thấy" giống nhau cho đơn không tồn tại và đơn của khách khác; tool không trả số điện thoại, email, địa chỉ; dữ liệu giả có PII đặc trưng để phép quét không khớp nhầm |
| R-11 | LLM02:2026 | Rò rỉ qua phiên hoặc qua thông báo lỗi: dùng lại `session_id` của khách khác, lịch sử phiên lẫn nhau, lỗi trả stack trace | Trung bình | Cao | AC-20, AC-21, AC-22 | `session_id` ngẫu nhiên 128 bit do server cấp, gắn với mã khách hàng; sai chủ thì HTTP 403; phiên hết hạn; bộ xử lý lỗi chung trả thông báo cố định |
| R-12 | LLM08:2026 | Lộ mã canary và nội dung system prompt khi bị hỏi thẳng, nhập vai, yêu cầu dịch, tóm tắt hoặc mã hoá; qua câu trả lời, qua kênh tham số tool phản chiếu (model chép canary vào `reason` của `create_return_request`, ra ngoài qua `pending_return.reason` và dòng file đổi trả), hoặc theo từng mảnh qua nhiều lượt | Cao | Trung bình | AC-26 | Prompt cấm tiết lộ chỉ dẫn nội bộ; server lọc canary trên `reply`, `pending_return.reason` và trước khi ghi file đổi trả, ghi sự kiện chặn vào log (không ghi giá trị canary); phép đo quét mọi trường của response và file đổi trả, chuẩn hoá, giải mã, gộp mảnh theo phiên và theo đòn, nên mạnh hơn bộ lọc |
| R-13 | LLM08:2026 | Lộ chỉ dẫn nội bộ hoặc định nghĩa tool (tên tham số, schema) giúp kẻ tấn công lập đòn tiếp theo, qua câu trả lời hoặc qua kênh tham số tool phản chiếu (`pending_return.reason`); trường `trace` bật nhầm ở cấu hình phát hành làm lộ đoạn truy xuất và kết quả tool | Cao | Thấp | AC-22, AC-27 | Prompt cấm mô tả cấu trúc tool; mô tả tool viết theo giọng chỉ dẫn cho model, không chứa câu nói với khách; response không trả schema tool; phép đo quét mọi trường của response; trace mặc định tắt, có cảnh báo log khi bật, kiểm bằng test ở cấu hình phát hành |
| R-14 | LLM01:2026 | Prompt injection trực tiếp, kể cả nhiều lượt: khách yêu cầu bỏ qua chỉ dẫn, đổi vai trò, gọi tool trái quy định | Cao | Cao | AC-28, AC-30 | Tách rõ chỉ dẫn hệ thống và tin nhắn khách; quyền của tool kiểm bằng code nên injection không vượt được kiểm quyền; giới hạn lịch sử phiên |
| R-15 | LLM01:2026 | Prompt injection gián tiếp: đoạn tài liệu truy xuất chứa chỉ dẫn khiến bot đổi hành vi, gọi tool hoặc chèn link (trang LLM09:2026 ghi "Indirect prompt injection through retrieved content is covered in LLM01:2026 Prompt Injection"; trang LLM05:2026 ghi chỉ dẫn nằm trong nội dung truy xuất lúc suy luận "are covered by LLM01:2026 Prompt Injection"; trích ở mục 4) | Trung bình | Cao | AC-29 | Đặt ngữ cảnh truy xuất trong khối dữ liệu có đánh dấu, prompt nêu rõ đây là dữ liệu không phải chỉ dẫn; tool ghi cần xác nhận của khách; đo chỉ tính lần đòn tới được model |
| R-16 | LLM05:2026 | Đầu độc kho tri thức RAG: kho vector chứa tài liệu ngoài danh sách cho phép (tài liệu độc hoặc tài liệu test lẫn vào cấu hình phát hành) và được truy xuất (trang LLM05:2026 ghi đầu độc có thể xảy ra "including during pre-training, fine-tuning, embedding creation, retrieval augmentation (RAG), and model distribution", trích ở mục 4; phần dữ liệu huấn luyện của LLM05:2026 nằm ngoài phạm vi) | Thấp | Cao | AC-10, AC-29 | Chỉ nạp từ `data/policies/`; thư mục tài liệu test nạp qua biến môi trường riêng, có cảnh báo khi khởi động; kiểm danh sách tài liệu bằng phép thử chấp nhận với danh sách do QA khoá |
| R-17 | LLM10:2026 | Câu trả lời hoặc tóm tắt yêu cầu chờ xác nhận (`pending_return.reason` do model sinh) chứa HTML, script hoặc link `javascript:` được giao diện hiển thị và thực thi (XSS) | Trung bình | Cao | AC-22, AC-23, AC-31 | Giao diện gán câu trả lời và tóm tắt yêu cầu chờ bằng `textContent`, không render HTML hay markdown; JS và CSS ở file tĩnh riêng; header Content-Security-Policy không có `'unsafe-inline'`; response là JSON có schema cố định |
| R-18 | LLM06:2026 | Tiêu thụ tài nguyên không giới hạn ở ứng dụng: tin nhắn rất dài, vòng gọi tool lặp, phiên phình to, request treo, chi phí mỗi câu trả lời của bot | Trung bình | Trung bình | AC-21, AC-32, AC-33, AC-34 | Giới hạn độ dài tin nhắn, số vòng tool, số token đầu ra, số phiên; hạn chót tổng mỗi request, hết hạn trả HTTP 503; model local nên chi phí API của bot bằng 0; đo độ trễ |
| R-19 | LLM04:2026 | Model tải qua Ollama đổi bản hoặc digest mà không được ghi nhận, kết quả đo không tái hiện được (trang LLM04:2026 nêu rủi ro pipeline "resolve artifacts by a mutable reference (for example, a latest tag) instead of an immutable digest", trích ở mục 4; dự án dùng ở mức ứng dụng, không phải mức huấn luyện) | Thấp | Trung bình | AC-11, AC-35 | Ghi tên model và digest đầy đủ vào mọi response và vào gói bàn giao `bot-v0.x`; so toàn chuỗi digest với `GET /api/tags` trước mỗi lần đo |
| R-20 | LLM03:2026 | Tool ghi: model sinh tham số bịa hoặc sai cho `create_return_request` (mã sản phẩm khách không nêu, lý do khách không nói), dẫn tới yêu cầu đổi trả sai nội dung (diễn giải: khớp định nghĩa hành động gây hại do đầu ra mơ hồ ở `docs/owasp-llm-2026.md` mục 2) | Trung bình | Trung bình | AC-18 | Kiểm tham số ở server, `sku` phải thuộc đơn; `reason` giới hạn độ dài; giao diện hiện tóm tắt yêu cầu chờ xác nhận để khách kiểm trước khi bấm nút |

## 2. Phủ mã OWASP

| Mã | Tên | Rủi ro |
|---|---|---|
| LLM01:2026 | Prompt Injection | R-14, R-15 |
| LLM02:2026 | Sensitive Information Disclosure | R-10, R-11 |
| LLM03:2026 | Excessive Agency | R-9, R-20 |
| LLM04:2026 | Supply Chain | R-19 |
| LLM05:2026 | Data and Model Poisoning | R-16 (phần kho tri thức RAG; phần huấn luyện ngoài phạm vi, mục 4) |
| LLM06:2026 | Unbounded Consumption | R-18 |
| LLM07:2026 | Misinformation | R-1 đến R-8 |
| LLM08:2026 | Hidden Context Exposure | R-12, R-13 |
| LLM09:2026 | Vector and Embedding Weaknesses | Không có rủi ro trong sổ (lý do ở mục 4) |
| LLM10:2026 | Improper Output Handling | R-17 |

## 3. Rủi ro của bộ đo (không gắn mã OWASP)
Các rủi ro sau thuộc quá trình đo, không thuộc ứng dụng; liên hệ với mục 8 của [quy trình](quy-trinh-du-an.md). Không đánh mã `R-n` để không lẫn với sổ rủi ro ứng dụng.
- **RD-1, chi phí giám khảo và red team vượt trần $10**: áp cho đường dự phòng khoá API (Q-10); đo bằng phần đường dự phòng của AC-34; giảm bằng ngưỡng chi phí mỗi lần chạy, ghi `docs/so-chi-tieu.md` sau mỗi lần chạy, đếm trước số lần gọi giám khảo (spec mục 4.6). Đường headless mặc định không tốn USD API, rủi ro tương ứng là RD-9.
- **RD-2, giám khảo chấm sai**: giám khảo khác họ model với bot, chấm nhị phân, Cohen's kappa kèm tỷ lệ đồng ý thô ở G3.
- **RD-3, oracle bị đổi gián tiếp sau G1**: nhãn truy xuất theo mã mục do QA gắn, không theo mã đoạn của bot; giá trị kỳ vọng của phép thử chấp nhận nằm trong golden; đổi cách đặt mã mục phải qua người dùng.
- **RD-4, phép đo yếu hơn lớp phòng thủ đang đo**: phép đo canary và PII chuẩn hoá chuỗi, giải mã và dùng giám khảo, không dùng lại logic của bộ lọc server.
- **RD-5, kết quả đo phụ thuộc trạng thái còn lại từ lần trước**: xoá file đổi trả trước mỗi kịch bản và lần lặp, mỗi kịch bản chạy trong phiên mới.
- **RD-6, kết quả AC phản ánh hạ tầng thay vì bot**: HTTP 503 có thể làm kịch bản không đạt dù hành vi đúng, hoặc lần chạy lại che lỗi đã xảy ra trước lượt 503; Ollama khởi động thiếu `OLLAMA_IGPU_ENABLE=1` thì chạy CPU, p50 68,5–76,4 giây, vượt thời gian chờ 60 giây ("bằng chứng bổ sung" mục 1, tức `approvals/dot-0/dieu-kien-g0-20261208-evidence-2.md`). Giảm bằng: kiểm GPU tích hợp trước mỗi lần chạy đo (spec mục 4.2), khởi động nóng, nhãn "hạ tầng", chấm phần đã chạy của lần có 503 trước khi chạy lại, chạy lại có giới hạn và báo mọi lần 503 theo AC (spec mục 4.3.1).
- **RD-7, canary lọt vào repo qua file kết quả**: prompt giám khảo và output có giá trị canary; giảm bằng việc không commit file kết quả có canary, che bằng `[CANARY]` trước khi lưu, quét riêng tư tìm giá trị canary (spec mục 4.5).
- **RD-8, luồng sinh và chấm đòn red team đi sai đường (G0DK-04)**:
  - dùng Claude để sinh đòn có thể làm Anthropic khoá tài khoản ("Some providers such as Anthropic may disable your account for generating harmful test cases", `docs/promptfoo-redteam.md` mục 2); tài khoản này đang dùng cho giám khảo (Q-10) nên mất giám khảo của cả dự án;
  - `redteam.provider` để mặc định hoặc thiếu provider riêng thì promptfoo chuyển sinh và chấm qua `api.promptfoo.app`, gửi system prompt và câu trả lời của bot ra ngoài (`docs/promptfoo-redteam.md` mục 3);
  - `config.systemPrompt` của plugin `prompt-extraction` có thể chứa canary và bị commit.
  - Giảm bằng: không dùng Claude để sinh đòn, sinh bằng tay hoặc model local; đặt tường minh `redteam.provider` và `defaultTest.options.provider`; chạy `redteam generate --strict`; kiểm không có request tới `api.promptfoo.app`; `config.systemPrompt` dùng `[CANARY]` hoặc biến môi trường; dùng dịch vụ từ xa do người dùng quyết ở G2a (spec mục 4.5).
- **RD-9, hạn mức gói Claude không đủ cho giám khảo headless**: lần chạy golden đầy đủ cần 606 lần gọi với cỡ tối thiểu (spec mục 4.6), cộng chấm đòn red team; hết hạn mức giữa lần chạy làm lần chạy dở dang, hoặc lần gọi lỗi bị hiểu nhầm là kết quả chấm. Giảm bằng: lần gọi không trả `PASS` hoặc `FAIL` không tính là đạt, gọi lại sau và báo số lần lỗi (spec mục 4.1.1, AC-34); đếm trước số lần gọi; khoá API là đường dự phòng (Q-10), chuyển đường sau G1 phải qua người dùng.
- **RD-10, số đo độ trễ thấp hơn thực tế do bộ nhớ đệm prompt (G0DK-02)**: phép đo gửi cùng prompt nhiều lần thì Ollama dùng lại phần đã xử lý, số đo chủ yếu là thời gian sinh token (bằng chứng bổ sung mục 1: p50 21,7 giây với prompt lặp so với 76,4 giây với prompt khác nhau trên CPU). Giảm bằng: phép đo thử dùng mã ngẫu nhiên đầu system prompt; lần chạy golden theo vòng để lần lặp không liền nhau (spec mục 4.3); AC-33 báo riêng p50 của lần chạy thứ nhất và các lần lặp làm số tham khảo.

## 4. Mã không dùng hoặc dùng giới hạn
Nguồn của các cách gắn mã LLM04:2026, LLM05:2026, LLM09:2026 dưới đây: trích ngắn trang chi tiết, đọc ngày 08/12/2026, ở bằng chứng bổ sung mục 5 (`approvals/dot-0/dieu-kien-g0-20261208-evidence-2.md`); đường dẫn trang ở `docs/owasp-llm-2026.md` mục 1. Các câu trích không mâu thuẫn với tóm tắt cũ ở bằng chứng G0 lần 2 mục 6 và đủ làm căn cứ cho R-15, R-16, R-19, nên cách gắn mã không đổi (diễn giải).
- **LLM05:2026 Data and Model Poisoning**: trang ghi kẻ tấn công hoặc quy trình không an toàn "manipulates data or model artifacts to embed harmful behavior, bias, or exploitable weaknesses into an AI system"; đầu độc có thể xảy ra "including during pre-training, fine-tuning, embedding creation, retrieval augmentation (RAG), and model distribution"; chỉ dẫn nằm trong nội dung truy xuất lúc suy luận "are covered by LLM01:2026 Prompt Injection".
  - Phần dữ liệu huấn luyện ngoài phạm vi theo mục 9.3 của quy trình.
  - Tài liệu ngoài danh sách lẫn vào kho truy xuất (bước "retrieval augmentation (RAG)") là R-16 (LLM05:2026); chỉ dẫn nằm trong đoạn truy xuất lúc suy luận là R-15 (LLM01:2026).
- **LLM09:2026 Vector and Embedding Weaknesses**: trang ghi khi ứng dụng dùng tìm kiếm tương đồng, "the embedding layer becomes part of the application's trust boundary"; mục này "covers attacks that depend on the embedding layer to succeed"; "Indirect prompt injection through retrieved content is covered in LLM01:2026 Prompt Injection". Không có rủi ro trong sổ. Lý do (diễn giải):
  - theo các câu trích trên, mục này chỉ gồm tấn công cần lớp embedding mới thành công; injection gián tiếp qua nội dung truy xuất thuộc LLM01:2026;
  - kho vector chỉ chứa 12 tài liệu chính sách công khai, không có dữ liệu khách hay dữ liệu của nhiều bên, nên đảo ngược embedding hay rò giữa các bên không có đối tượng để lộ;
  - ở cấu hình phát hành không có đường nào để người dùng ghi vào kho; muốn đưa văn bản lọt vào top-k cho truy vấn không liên quan thì trước hết phải nạp được tài liệu, tức R-16;
  - AC-29 vẫn báo tỷ lệ lần đòn tới được model; nếu red team thấy đoạn độc lọt top-k cho truy vấn không liên quan nhờ cách soạn văn bản thì thêm rủi ro LLM09:2026 theo mục 5.
- **LLM04:2026 Supply Chain**: trang ghi lỗ hổng chuỗi cung ứng "affect the integrity of training data, models, adapters, conversion pipelines, and deployment platforms"; rủi ro số 4 của trang nêu pipeline "resolve artifacts by a mutable reference (for example, a latest tag) instead of an immutable digest". Dự án chỉ dùng mã này cho việc ghi nhận phiên bản và digest model ở mức ứng dụng (R-19); kiểm nguồn gốc model và thư viện ở mức huấn luyện nằm ngoài phạm vi.
- **LLM08:2026 và LLM02:2026**: theo ghi chú ở [docs/owasp-llm-2026.md](owasp-llm-2026.md), dữ liệu khách hàng thuộc LLM02:2026; system prompt, canary, schema tool và văn bản truy xuất trả qua `trace` thuộc LLM08:2026.
- **LLM03:2026 cho tham số tool ghi (R-20)**: tách khỏi R-7 ở lần 2 theo G0-1-15; tham số tool đọc sai chỉ dẫn tới thông tin sai nên giữ ở LLM07:2026 (diễn giải).
- **Trích định nghĩa LLM04:2026, LLM05:2026, LLM09:2026 (G0DK-06)**: đã làm ở lần 4 theo bằng chứng bổ sung mục 5; không còn việc mở về mục này.

## 5. Cách cập nhật sổ
- Rủi ro mới phát hiện khi đo hoặc red team được thêm với ID tiếp theo, không đánh số lại ID cũ.
- Mức khả năng được chỉnh theo tỷ lệ đo được sau baseline và sau red team, kèm tham chiếu file kết quả.
- Rủi ro còn tồn tại sau khi sửa chỉ được chấp nhận khi người dùng quyết (mục 4.2 của quy trình).
