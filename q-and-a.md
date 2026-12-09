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
| Q-10 | Khoá API cho giám khảo Claude Haiku 5.5 và hạn mức chi tiêu phía Anthropic (PM-20261208, "Cần người dùng quyết") | Người dùng cấp khoá / đổi giám khảo sang model local | Người dùng cấp khoá vào `.env` trước baseline, đặt hạn mức bằng trần $10 nếu trang quản trị có | Người dùng chọn gọi giám khảo `claude-haiku-5-5` qua Claude Code headless (`claude -p`), không cần khoá API, dùng hạn mức gói Claude của người dùng (08/12/2026); đã thử 1 lần: chấm đúng, khoảng 7 giây mỗi lần. Khoá API là phương án dự phòng khi hạn mức không đủ |
| Q-11 | Người viết phép thử chấp nhận `tests/acceptance/` (spec mục 4.4) | `script-gen` / `bot-dev` | `script-gen` viết sau khi có code, giá trị kỳ vọng chỉ đọc từ file do QA khoá ở G1 | Đồng ý đề xuất (08/12/2026) |
| Q-12 | Gói sửa quy trình và agent theo review PM (`reviews/pm/20261208-soat-toan-bo-truoc-g0-lan-2.md`): thứ tự đợt 0, sửa `test-impl`, viết `bot-dev`, `script-gen`, `executor` (không nhãn flaky), `bug-reporter`, `red-teamer`, lệnh điều phối, mẫu báo tiến độ, sổ xem lại, cột chủ rủi ro, 2 quy tắc mới trong `CLAUDE.md` | Duyệt cả gói / từng phần | Duyệt cả gói; mỗi file agent mới qua một lượt soát | Đồng ý đề xuất (08/12/2026) |
| Q-13 | Lịch đợt 0: kéo dài lịch hay giảm cỡ tập (spec mục 7, DK-G0-15) | Kéo dài lịch / giảm cỡ tập | Kéo dài lịch, giữ cỡ tập tối thiểu và N; chạy đo dài lúc máy rảnh; chốt số giờ sau khi ước tính lại red team (cận dưới) | Đồng ý đề xuất (08/12/2026) |
| Q-14 | Cách bật GPU tích hợp cho Ollama (`OLLAMA_IGPU_ENABLE=1`) | Đặt thường trực trên máy / bật kèm mỗi lần đo | Bật kèm biến ở mỗi lần đo, không đổi cài đặt máy | Đồng ý đề xuất (08/12/2026) |

## Giá trị cấu hình đã chốt

- **APP_TODAY của dữ liệu**: `2026-12-01` (thiết kế mục 9.2, 12); mọi lần chạy có gọi tool đổi trả phải đặt biến này; 3 giá trị biên AC-17: `2026-12-10`, `2026-12-11`, `2026-12-12` (d = 14, 15, 16 với DH-1041, kiểm bằng lệnh ngày 08/12/2026).

## Bước 0.4 (test-design)

| ID | Câu hỏi | Phương án | Đề xuất của orchestrator | Người dùng chốt |
|---|---|---|---|---|
| Q-15 | 9 mục TQ cần người dùng quyết theo `reviews/dot-0/test-design-20261208-review.md` (TQ-01, 02, 04, 05, 08, 11d, 22, 23, 24) | Người dùng quyết từng câu / uỷ quyền `approval-advisor` | Đề xuất từng câu trong báo cáo tiến độ ngày 08/12/2026 | Người dùng uỷ quyền `approval-advisor` duyệt (08/12/2026) |

## Sau G1 (trước baseline)

| ID | Câu hỏi | Phương án | Đề xuất của orchestrator | Người dùng chốt |
|---|---|---|---|---|
| Q-16 | 7 mặc định của DK-G1-04 (AC-6 `sources`; `faithful-to-context` nhận câu hỏi; TQ-27; TQ-28; TQ-29; G1-2-09; G1-1-15) và 4 việc "Cần người dùng quyết" của `reviews/pm/20261208-soat-dinh-nghia-agent.md` (lớp lỗi công cụ đo, 2 vòng sửa; chạy đo dài ở chế độ nền; đo xác nhận sau sửa bug, golden đầy đủ trước mỗi G2, G3; `bot-dev` không đọc bộ đo) | Người dùng quyết từng mục / uỷ quyền `approval-advisor` | Giữ các mặc định; riêng G1-2-09 đề xuất bỏ ý bắt buộc "phí chuyển đổi" | Người dùng uỷ quyền `approval-advisor` duyệt thay (08/12/2026). Kết quả 09/12/2026 (`approvals/dot-0/Q16-20261209.md`): giữ 7/7 mặc định DK-G1-04, không đổi golden; duyệt 4/4 việc PM, PM-31 và PM-39 kèm DK-Q16-02; G1-2-09 (giữ ý bắt buộc "phí chuyển đổi") chờ người dùng xác nhận (DK-Q16-03) |
| Q-17 | Khối ngữ cảnh truy xuất gửi bằng vai `system` (lệch thiết kế mục 4 bước 7, G07-1-04): tài liệu truy xuất, kể cả tài liệu độc ở AC-29, nằm cùng turn với chỉ dẫn hệ thống; đây là chấp nhận rủi ro bảo mật còn tồn tại (quy trình mục 4.2). Bằng chứng tái hiện được (`tests/probe_context_role.py`, prompt v2, 3 câu tra đơn × 5 lần, `docs/ban-giao/bot-v0.3.md` mục 1): vai `system` 7/15 lần gọi `lookup_order` (Wilson 95% 24,8%–69,9%); 4 cách vai `user` 0/15, 0/15, 0/15, 1/15 (cao nhất 1,2%–29,8%). Vai `system` cũng yếu ở 2/3 câu (1/5 mỗi câu), nên baseline nhiều khả năng ghi bug gọi tool ở AC-13, AC-14 với cả 2 cách; số cũ 6/6 chỉ đo 1 câu (`reviews/dot-0/bot-v0.2-20261209-review.md`) | A: chấp nhận có điều kiện cho baseline / B: đổi sang vai `user`, chịu mất gọi tool (AC-13, AC-14 hỏng) / C: thử model chat khác (đổi Q-03, ngưỡng AC-33 xét lại) | A: giữ vai `system` cho baseline; xem lại sau triage baseline (AC-13, AC-14: lỗi do không gọi tool ở vai `system` thì xét phương án C) và sau AC-29 đợt 2; `product-owner` ghi lựa chọn vào thiết kế và rủi ro R-15; đòn AC-29 thành công thì xử lý như bug. Lợi thế của vai `system` chủ yếu ở câu 1 (5/5 so với 0/5); câu 2, 3 cả 2 cách gần như không gọi tool (G07-3-03) | |
| Q-18 | Claude Code CLI trên máy đã tự cập nhật từ 2.1.339 lên 2.1.340 (`claude --version`, 09/12/2026), trong khi `golden/judge/config.json` ghim 2.1.339; preflight giám khảo sẽ dừng lần đo chính thức. Đổi phiên bản CLI sau G1 là đổi đường gọi giám khảo, tức đổi oracle (spec mục 4.1.1); `DISABLE_AUTOUPDATER=1` đặt theo từng lần gọi giám khảo không chặn được việc CLI tự cập nhật | A: ghim 2.1.340 (`test-impl` tạo `config` bản v2, chạy `check_golden.py --sha`, `approval-advisor` xem); trước và trong lần đo, người dùng tắt tự cập nhật bằng cách đặt `DISABLE_AUTOUPDATER=1` trong cài đặt Claude Code của máy (người dùng tự đặt; orchestrator không sửa cài đặt global) / B: hạ CLI về 2.1.339 và tắt tự cập nhật (cùng là đổi cài đặt máy) / C: giữ ghim 2.1.339, mỗi lần CLI đổi thì người dùng quyết lại | A: chưa có lần chấm nào trên đường cũ (kappa chưa chạy), nên ghim lại bây giờ không phải chấm lại gì; tắt tự cập nhật trong thời gian đo để các lần đo cùng đường gọi | |
