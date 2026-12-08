# Phiếu câu hỏi

File này ghi các câu hỏi cần người dùng quyết, mỗi câu có phương án và đề xuất của orchestrator; câu trả lời ghi vào cột "Người dùng chốt".

- **Người lập**: orchestrator.
- **Người chốt**: người dùng.
- **Gate liên quan**: G0 đợt 0.

## G0 đợt 0

| ID | Câu hỏi | Phương án | Đề xuất của orchestrator | Người dùng chốt |
|---|---|---|---|---|
| Q-01 | Trần ngân sách API cho cả dự án | $5 / $10 / khác | $10, vì giám khảo khoảng $0,5 mỗi lần chạy đầy đủ (mục 7 quy trình) và đợt 1–3 cần chạy lại nhiều lần | Đồng ý đề xuất (08/12/2026) |
| Q-02 | Model giám khảo | Claude Haiku 5.5 / model local qua Ollama / khác | Claude Haiku 5.5: khác họ với model của bot, giá thấp (mục 7 quy trình) | Đồng ý đề xuất (08/12/2026) |
| Q-03 | Model của bot | Model 7–8B lượng tử hoá 4 bit / model 3–4B / API giá rẻ | Thử model 7–8B 4 bit trước; máy có 15,6 GB RAM nhưng lúc đo chỉ còn trống 5,7 GB, nếu chạy chậm hoặc thiếu RAM thì chuyển model 3–4B. Cần tải model về máy (vài GB) | Đồng ý đề xuất (08/12/2026) |
| Q-04 | Các ngưỡng ước tính ở mục 4 và 5 của `docs/spec.md` | Dùng tạm như spec / chỉnh trước G1 | Dùng tạm như spec; ngưỡng chính thức chốt sau baseline (mục 4.2 quy trình) | Người dùng uỷ quyền `approval-advisor` chốt ở G0 lần 2 (08/12/2026) |
| Q-05 | So ngưỡng với tỷ lệ điểm hay với cận dưới khoảng Wilson | Tỷ lệ điểm, báo kèm khoảng Wilson / cận dưới Wilson | Tỷ lệ điểm, báo kèm khoảng Wilson: với khoảng 30 câu, cận dưới Wilson của 27/30 chỉ là 74,4% (mục 6 quy trình), so cận dưới thì gần như không AC nào đạt | Người dùng uỷ quyền `approval-advisor` chốt ở G0 lần 2 (08/12/2026) |
| Q-06 | Xác nhận đổi trả bằng nút trên giao diện (`confirm_return_id`, thiết kế mục 7.3) thay vì nhận diện câu "đồng ý" | Nút / câu "đồng ý" | Nút: model không có đường tự ghi file, giảm rủi ro LLM03:2026 Excessive Agency | Người dùng uỷ quyền `approval-advisor` chốt ở G0 lần 2 (08/12/2026) |
| Q-07 | Model embedding | `bot-dev` chọn model đa ngôn ngữ sau khi thử máy / người dùng chỉ định | `bot-dev` chọn model đa ngôn ngữ chạy local, ghi lý do và digest vào gói bàn giao | Người dùng uỷ quyền `approval-advisor` chốt ở G0 lần 2 (08/12/2026); vì trợ lý tự đề xuất nên chuyển lại người dùng; người dùng đồng ý đề xuất (08/12/2026), gồm coi model embedding là phần của RAG, không vượt mục 9.1 |
| Q-08 | Người chấm để đo độ tin cậy của giám khảo (Cohen's kappa, khoảng 50 mẫu) và kiểm lại khoảng 10 câu của AC-11 (PM-20261208-1) | Người dùng tự chấm / agent AI chấm thay | Người dùng tự chấm, chia 2 đợt: khoảng 20 mẫu ở baseline, khoảng 30 mẫu trước G2 đợt 1; orchestrator soạn phiếu chấm sẵn, mỗi mẫu chỉ ghi đạt hoặc không đạt | Đồng ý đề xuất (08/12/2026) |
| Q-09 | Bỏ agent `healer` (PM-20261208, mục "So với dự án tham chiếu") | Bỏ / giữ | Bỏ, giao `script-gen` sửa test UI hỏng; dự án tham chiếu chưa chạy `healer` lần nào | Đồng ý đề xuất (08/12/2026) |
| Q-10 | Khoá API cho giám khảo Claude Haiku 5.5 và hạn mức chi tiêu phía Anthropic (PM-20261208, "Cần người dùng quyết") | Người dùng cấp khoá / đổi giám khảo sang model local | Người dùng cấp khoá vào `.env` trước baseline, đặt hạn mức bằng trần $10 nếu trang quản trị có | Chờ người dùng tạo khoá (AI không tạo tài khoản, khoá hay thanh toán thay). Theo `project-manager` (`reviews/pm/20261208-q10-khoa-api-giam-khao.md`): giữ Haiku 5.5; mốc mềm trước G1, mốc cứng trước baseline; người dùng tự tạo file `.env` có dòng `ANTHROPIC_API_KEY=...`, không dán khoá vào chat; kiểm bằng `python scripts/check_judge_key.py` |
| Q-11 | Người viết phép thử chấp nhận `tests/acceptance/` (spec mục 4.4) | `script-gen` / `bot-dev` | `script-gen` viết sau khi có code, giá trị kỳ vọng chỉ đọc từ file do QA khoá ở G1 | Đồng ý đề xuất (08/12/2026) |
| Q-12 | Gói sửa quy trình và agent theo review PM (`reviews/pm/20261208-soat-toan-bo-truoc-g0-lan-2.md`): thứ tự đợt 0, sửa `test-impl`, viết `bot-dev`, `script-gen`, `executor` (không nhãn flaky), `bug-reporter`, `red-teamer`, lệnh điều phối, mẫu báo tiến độ, sổ xem lại, cột chủ rủi ro, 2 quy tắc mới trong `CLAUDE.md` | Duyệt cả gói / từng phần | Duyệt cả gói; mỗi file agent mới qua một lượt soát | Đồng ý đề xuất (08/12/2026) |
