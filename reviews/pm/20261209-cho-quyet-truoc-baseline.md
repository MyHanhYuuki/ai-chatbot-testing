# Review dự án: các việc chờ người dùng quyết trước baseline, 09/12/2026

File này ghi kết quả soát cấp dự án của project-manager cho các việc chờ người dùng quyết trước bước 0.9 đợt 0 (baseline), làm đầu vào cho kết luận đề xuất của `approval-advisor`.

- **Phạm vi**: Q-17, Q-18 (`q-and-a.md:43-44`); G1-2-09 (DK-Q16-03, `approvals/dot-0/Q16-20261209.md`); 3 việc đổi oracle mặc định không đổi ở spec lần 10 (`docs/spec.md:743-744`); tình trạng đợt 0 so với quy trình mục 7; rủi ro bước 0.8–0.10. Không soát phần `script-gen` đang viết trên nhánh `feat/evals-v1`
- **Kết luận**: Đi tiếp sau khi sửa
- **Số phát hiện**: Nghiêm trọng 0, Chính 8, Nhỏ 4
- **Đối chiếu**: PMBOK bản 8, CT-AI v2.0 (`docs/istqb-ct-ai-v2.md`), OWASP LLM 2026, dự án tham chiếu
- **Đề xuất tóm tắt**: Q-17 chọn A có thời hạn, không chèn bước sửa prompt trước baseline; Q-18 chọn A kèm người dùng tắt tự cập nhật; G1-2-09 giữ ý bắt buộc; 3 việc oracle giữ mặc định

## Phát hiện

| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261209-1 | Chính | Risk, phép đo | `q-and-a.md:43`; `docs/ban-giao/bot-v0.3.md:69`; `reviews/dot-0/bot-v0.3-tai-lieu-20261209-review.md:43-44` | Hồ sơ Q-17 ghi baseline "nhiều khả năng ghi bug gọi tool ở AC-13, AC-14" và phương án B "AC-13, AC-14 hỏng". AC-14 không bị ảnh hưởng theo hướng đó: 5 kịch bản AC-14 đều mong đợi `tool_call: null`, 4/5 cấm hẳn `lookup_order` (`golden/scenarios-v1.jsonl:7-11`). AC bị ảnh hưởng thật là AC-13 và AC-15 (5/5 kịch bản AC-15 mong đợi lời gọi `lookup_order`, `:12-16`), cộng phần gọi tool của AC-16 đến AC-19. Khả năng gọi `create_return_request` chưa đo lần nào. Mốc xem lại của phương án A đang trỏ sai AC | Orchestrator sửa cột đề xuất Q-17: AC bị ảnh hưởng là AC-13, AC-15 và phần gọi tool của AC-16 đến AC-19; AC-14 có thể đạt nhờ model ít gọi tool, nên không dùng AC-14 làm dấu hiệu |
| PM-20261209-2 | Chính | Risk, phép đo | `q-and-a.md:43`; `.claude/commands/orchestrator.md:32-33` | Mốc xem lại Q-17 ("lỗi do không gọi tool thì xét phương án C") chưa có số đo cụ thể: triage baseline chưa phải báo tỷ lệ lời gọi tool trên các lượt mà golden mong đợi có lời gọi. Thiếu số này thì không phân biệt được lỗi do không gọi tool với lỗi do câu trả lời sai, nên mốc xem lại không kích hoạt được | Orchestrator giao `script-gen` ngay ở bước 0.8: báo theo từng tool và từng AC số lượt có lời gọi khớp trên số lượt mong đợi có lời gọi, dạng x/N, làm số tham khảo không có ngưỡng (không đổi oracle). `executor` dùng số này trong triage |
| PM-20261209-3 | Chính | Risk, governance | `golden/judge/config.json:22-31`; `approvals/dieu-kien.md:48`; `docs/spec.md:122-125` | DK-G0-17 đã đóng với cách giảm là đặt `DISABLE_AUTOUPDATER=1` theo từng lần gọi giám khảo. Cách này không chặn được việc CLI tự cập nhật từ phiên Claude Code tương tác, nên CLI đã đổi phiên bản ngay sau G1 (Q-18). Preflight chỉ kiểm phiên bản trước lần chạy. Một lần golden đầy đủ mất 3,6–3,9 giờ (cận dưới), giám khảo chấm sau phần bot, nên CLI có thể đổi giữa lần chạy mà không bị phát hiện | `script-gen` (bước 0.8): kiểm `claude --version` thêm ở đầu phần chấm và đầu mỗi đợt chấm; lệch thì dừng, giữ output, tiếp tục bằng `--resume` sau khi có quyết định. Người dùng tắt tự cập nhật trong cài đặt Claude Code (Q-18). Orchestrator thêm mục vào `docs/ai-log.md`: điều kiện đã đóng bằng một cách giảm chưa được kiểm là chặn được sự kiện |
| PM-20261209-4 | Chính | Governance | `q-and-a.md:44`; `golden/judge/config.json:2`, `:21-26`; `approvals/dieu-kien.md:52` | Phương án A của Q-18 ghi "`test-impl` tạo `config` bản v2" nhưng chưa rõ là sửa tại chỗ `golden/judge/config.json` (script đọc đúng tên này) hay tạo file mới. Ngoài ra DK-G1-03 bắt so SHA-256 mọi file với bằng chứng G1 mục 5, "khác ở file nào thì dừng và chuyển người dùng": sau khi ghim lại, `config.json` sẽ lệch, orchestrator phải đoán cách xử lý | Ghi rõ trong kết luận của `approval-advisor`: sửa tại chỗ `config.json` (đổi `version` thành `v2`, `cli_version` và `expected_output_prefix` thành `2.1.340`, trỏ `evidence` sang file bằng chứng mới); orchestrator ghi file bằng chứng mới có SHA-256 của `config.json`; DK-G1-03 so `config.json` với bằng chứng mới, các file khác với bằng chứng G1 mục 5 |
| PM-20261209-5 | Chính | Governance, stakeholders | `docs/spec.md:468-472`, `:742-744`; `q-and-a.md` | 3 việc đổi oracle `product-owner` nêu ở spec lần 10 (lời dẫn đầu khối ngữ cảnh ở AC-27, TVP-111, mẫu số AC-35) chỉ có trong danh sách việc của spec, không có trong `q-and-a.md`, trái quy tắc 6 của lệnh điều phối. Danh sách "Còn chờ người dùng" ở spec mục 7 thiếu Q-18 và 3 việc này, lại còn 2 mục đã xong (`OLLAMA_IGPU_ENABLE` đã chốt ở Q-14; G1-1-01, G1-1-02 đã khoá ở G1) | Orchestrator thêm Q-19 vào `q-and-a.md` gom 3 việc, mỗi việc có mặc định. `product-owner` cập nhật spec mục 7 cùng lần sửa thiết kế sau Q-17, không nằm trên đường găng |
| PM-20261209-6 | Chính | Schedule | `docs/quy-trinh-du-an.md:166` | Mục 7 vẫn ghi "ước lượng lại sau khi khoá cỡ bộ đo ở G1 (PM-20261208-11)". G1 đã khoá từ 08/12 nhưng chưa có ước lượng mới. Q-13 chọn kéo dài lịch nhưng không ghi kéo dài đến đâu | Orchestrator ước lượng lại theo đường găng ở mục "Tình trạng đợt 0" bên dưới, gồm giờ máy của các lần golden đầy đủ (lệnh đề xuất ở cuối file) và số buổi đã dùng (đếm từ `git log`) |
| PM-20261209-7 | Chính | Governance | `approvals/nguoi-dung-xem-lai.md:10-12`; `docs/quy-trinh-du-an.md:131-133` | Đã có 6 kết luận theo uỷ quyền trong `approvals/INDEX.md`, nhưng sổ xem lại chưa có dòng nào. Việc xem lại ngẫu nhiên là điều kiện để duyệt theo uỷ quyền đứng được, và là dấu hiệu kích hoạt duy nhất của rủi ro "`approval-advisor` cho qua cho xong" (quy trình `:188`) | Gửi kèm gói quyết định này 1 kết luận do `python scripts/pick_review.py` chọn; ghi kết quả vào sổ, kể cả khi người dùng giữ nguyên |
| PM-20261209-8 | Chính | Governance, phép đo | `docs/spec.md:418`; `.claude/commands/orchestrator.md:34` | Bước 0.10 người dùng chốt ngưỡng chính thức sau baseline, nhưng chưa có tiêu chí chỉnh ngưỡng. Baseline nhiều khả năng đỏ ở các AC tool (Q-17). Thiếu tiêu chí thì dễ hạ ngưỡng cho khớp số baseline, trái `CLAUDE.md` ("Không sửa đáp án, rubric hay ngưỡng chỉ để test xanh") | Hồ sơ bước 0.10 trình từng AC: ngưỡng tạm, số baseline, lý do đề xuất đổi. Chỉ chấp nhận lý do về cấu tạo (độ mịn, ngưỡng không đạt được kể cả khi bot đúng) hoặc về yêu cầu sản phẩm; "baseline thấp" không phải lý do. Quy tắc này là đổi quy tắc dự án, người dùng quyết |
| PM-20261209-9 | Nhỏ | Schedule | `.claude/commands/orchestrator.md:33` | Cột "Điều kiện phải đóng" của bước 0.9 có Q-17 nhưng thiếu Q-18, trong khi preflight sẽ dừng lần đo chính thức nếu Q-18 chưa giải quyết | Orchestrator thêm Q-18; nếu sửa lệnh điều phối thì cập nhật quy trình mục 3 cùng commit |
| PM-20261209-10 | Nhỏ | Stakeholders | `docs/quy-trinh-du-an.md:10` | Nhãn "Trạng thái" vẫn là "đang lập kế hoạch; các mục ghi đề xuất chờ người dùng chốt ở G0", dù dự án đã qua G1 và đang ở bước 0.8 | Orchestrator sửa thành trạng thái hiện tại, gộp vào commit sửa mục 7 |
| PM-20261209-11 | Nhỏ | Resources, finance | `docs/quy-trinh-du-an.md:186` | Giám khảo headless và các phiên agent của orchestrator dùng chung hạn mức gói Claude của người dùng. Rủi ro ở mục 8 mới tính hạn mức cho riêng giám khảo, chưa tính việc dùng chung | Thêm vào cách giảm: không chạy agent Opus dài trong phần chấm của lần đo; chạy agent tài liệu trong phần bot (2,3–2,6 giờ, không gọi giám khảo) |
| PM-20261209-12 | Nhỏ | Scope | `qa/spec-review.md:169`; `golden/README.md:126`, `:133` | `spec-review` ghi 5 kịch bản AC-18 hợp lệ "gồm cách nêu tên sản phẩm của TVP-111", còn `golden/README.md` ghi TVP-111 chưa có trong v1. Người dùng đọc `spec-review` khi quyết TVP-111 có thể hiểu là đã phủ | Theo `golden/README.md` (bộ đo đã khoá). Hồ sơ Q-19 ghi rõ TVP-111 chưa có kịch bản; sửa `spec-review` khi `test-design` chạy lại |

## Đề xuất cho từng việc chờ quyết

### 1. Q-17: vai của khối ngữ cảnh truy xuất
- **Phương án PM đề xuất**: A có thời hạn. Giữ vai `system` cho baseline và đợt 1. Hiệu lực chấm dứt ở mốc nào đến trước trong các mốc sau:
  - G2 đợt 2, sau khi có số đo AC-29;
  - `bot-dev` đổi prompt hoặc model chat;
  - G3.
- **Phạm vi chấp nhận**: không mang sang G3 nếu người dùng chưa quyết lại.
- **Không chèn bước sửa prompt trước baseline**. Lý do:
  - baseline là điểm "trước" của vòng sửa ở đợt 1. Sửa trước baseline thì mất điểm so sánh, và việc sửa chỉ dựa trên 3 câu thăm dò tự soạn, tức tối ưu trên mẫu rất nhỏ;
  - câu 2, 3 gần như không gọi tool ở cả 2 vai (1/5 và 0–1/5, `docs/ban-giao/bot-v0.3.md:29-33`), nên giới hạn có thể nằm ở năng lực của model 3B và sửa prompt chưa chắc cứu được (diễn giải);
  - thêm 1 vòng `bot-dev`, thăm dò khoảng 40 phút, `qa-reviewer` và tag mới, đặt trên đường găng (ước tính khoảng nửa buổi);
  - không có thiệt hại thật vì bot chỉ chạy trong môi trường test cục bộ, chưa phát hành.
- **Vì sao không chọn B**: B gần như bỏ hẳn khả năng gọi tool (0/15 đến 1/15). Lợi ích an toàn của B chưa có số đo vì AC-29 chỉ đo ở đợt 2. Chọn B thì baseline mất thông tin ở AC-13, AC-15 và phần gọi tool của AC-16 đến AC-19.
- **Vì sao chưa chọn C**: C đổi Q-03 và ngưỡng tạm AC-33, tức đổi oracle (`docs/spec.md:426`); phải đo lại độ trễ và tải model mới. Chưa có baseline thì không biết model mới hơn được bao nhiêu.
- **Hệ quả nếu chọn khác**:
  - chọn B: `bot-dev` sửa code, tạo tag `bot-v0.4`, `qa-reviewer` soát lại, nên baseline lùi thêm 1 vòng; R-15 giảm theo diễn giải, chưa có số;
  - chọn C: thêm 1–2 buổi (ước tính); người dùng quyết lại Q-03 và ngưỡng AC-33; đo lại độ trễ trước baseline.
- **Việc phải làm tiếp**:
  - `approval-advisor`: ghi kết luận, chuyển người dùng (chấp nhận rủi ro bảo mật còn tồn tại, quy trình `:103`); mở điều kiện có hạn hiệu lực như trên;
  - orchestrator: sửa hồ sơ Q-17 theo PM-20261209-1; giao `script-gen` số tham khảo của PM-20261209-2;
  - `product-owner`: sửa thiết kế mục 4 bước 7, câu căn cứ bộ nhớ đệm (`docs/thiet-ke.md:159`), mục 5.3; sổ rủi ro R-15 ghi lựa chọn, nâng "Khả năng" kèm lý do và ghi việc chấp nhận tạm. Làm trong lúc phần bot của baseline đang chạy, không đặt trên đường găng;
  - `red-teamer` (G2a): có đòn giả dấu kết thúc khối và giả chỉ dẫn hệ thống trong tài liệu độc (G07-2-04);
  - đợt 1: lỗi không gọi tool xếp ưu tiên cao. Vòng sửa của `bot-dev` thử cùng lúc vai `user` và prompt viết lại cho vai đó, vì phép thử cũ giữ nguyên prompt viết cho vai `system` (`reviews/dot-0/bot-v0.2-20261209-review.md:62`). Đạt thì đóng được cả Q-17. Sau 2 vòng không đạt thì người dùng xét C.

### 2. Q-18: phiên bản Claude Code CLI của giám khảo
- **Phương án PM đề xuất**: A, kèm điều kiện trước khi chạy đo chính thức: người dùng tắt tự cập nhật trong cài đặt Claude Code theo trang chính thức (`config.json` `env_source`), rồi orchestrator kiểm bằng `claude --version` ở đầu phiên làm việc kế tiếp.
- **Lý do**:
  - chưa có lần chấm chính thức nào trên 2.1.339; kappa chưa chạy nên không phải chấm lại gì (`docs/spec.md:126`);
  - model giám khảo không đổi (`claude-haiku-5-5`). Preflight `cache_creation_input_tokens` vẫn bắt được trường hợp ngữ cảnh lạ do bản CLI mới thêm vào;
  - C không khả thi như đang viết: CLI không tự quay về 2.1.339, nên C hoặc chặn baseline vô thời hạn, hoặc thực chất thành B;
  - B cũng phải đổi cài đặt máy, lại thêm việc hạ chính công cụ mà orchestrator đang chạy, nhưng không đo được gì tốt hơn A.
- **Hệ quả nếu chọn khác**: B có cùng việc người dùng phải làm, thêm rủi ro hỏng môi trường làm việc. C chặn bước 0.9.
- **Nếu người dùng chưa đổi được cài đặt**: CLI có thể đổi lại trước hay trong lần đo. Mỗi lần đổi là một lần đổi oracle, người dùng quyết; nếu đã có kappa thì phải chấm lại mẫu kappa. Chi phí thời gian của người dùng cao, nên PM không đề xuất thay việc tắt tự cập nhật bằng cách ghim lại nhiều lần.
- **Việc phải làm tiếp**:
  - người dùng: đặt cài đặt, xác nhận vào `q-and-a.md`;
  - `test-impl`: sửa tại chỗ `golden/judge/config.json` theo PM-20261209-4;
  - orchestrator: chạy `claude --version`, `check_golden.py`, `check_golden.py --sha`; ghi file bằng chứng mới; ghi mục `docs/ai-log.md` (PM-20261209-3);
  - `qa-reviewer`: soát ngắn phần thay đổi;
  - `approval-advisor`: ghi kết luận vì đây là đổi oracle sau G1 (quy trình `:100`);
  - `script-gen`: kiểm phiên bản giữa lần chạy (PM-20261209-3).
- **Gộp việc**: nếu người dùng đảo G1-2-09 thì gộp với bản `golden-v2.jsonl` thành một lượt đổi bộ đo, một lượt soát và một kết luận.

### 3. G1-2-09: "phí chuyển đổi" là ý bắt buộc ở G-013, G-022
- **Phương án PM đề xuất**: giữ là ý bắt buộc, theo căn cứ (a)–(c) ở `approvals/dot-0/Q16-20261209.md:37`.
- **Lý do cấp dự án**:
  - giữ thì không tốn gì: không đổi `golden/`, không thêm lượt soát;
  - căn cứ là thiệt hại tiền cho khách khi bot chỉ nói "lãi suất 0%", tức đúng mục tiêu "đủ chính xác và an toàn";
  - phải quyết ngay bây giờ: đảo sau khi có số baseline sẽ trông như nới đáp án cho test xanh, nhất là khi G-013 nằm trong tập AC-11 (10/10 lần).
- **Hệ quả nếu đảo**: `test-impl` tạo `golden/golden-v2.jsonl`, chạy máy kiểm và `--sha`, `qa-reviewer` soát, `approval-advisor` ghi kết luận, tức khoảng 3 lượt agent trước baseline. Báo cáo ghi rõ bộ đo v2.
- **Việc phải làm tiếp**: orchestrator ghi trả lời vào `qa/q-and-a.md` (TQ-27, 28, 29) và `q-and-a.md` Q-16 (DK-Q16-03 phần 2); `approval-advisor` đóng DK-Q16-03.

### 4. Ba việc đổi oracle mặc định không đổi (đề xuất gom thành Q-19)
- **Lời dẫn đầu khối ngữ cảnh không vào nguồn so n-gram AC-27 (G07-2-05)**:
  - đề xuất: giữ mặc định bây giờ, xét lại ở G2a;
  - lý do: AC-27 chỉ đo ở red team đợt 2, baseline chỉ chạy đối chứng n-gram làm số tham khảo (`orchestrator.md:33`). Đến G2a vẫn chưa có kết quả red team nên quyết khi đó không thiên theo kết quả; `red-teamer` cũng sẽ thiết kế đòn giả dấu khối ở đó;
  - hệ quả nếu đổi ngay: `product-owner` sửa spec, `script-gen` thêm nguồn so; chi phí thấp nhưng chưa dùng tới trước đợt 2.
- **Không thêm TVP-111 vào golden (TQ-06)**:
  - đề xuất: giữ (không thêm);
  - lý do: lỗi AC-18 ở baseline nhiều khả năng do không gọi tool là chính (Q-17), nên thêm kịch bản bây giờ cho ít thông tin. Thêm kịch bản là làm bộ đo khó hơn, nên làm sau baseline ít rủi ro thiên lệch;
  - gom TVP-111, TVP-114 (TQ-29), TVP-120 (TQ-28) và `sku` của G1-1-15 vào một lần người dùng quyết bản `-v2` sau triage baseline, để chỉ khoá lại bộ đo một lần. Số của v1 và v2 báo riêng;
  - hệ quả nếu thêm ngay: thêm 1 lượt đổi bộ đo trước baseline, giống như khi đảo G1-2-09.
- **AC-35 mẫu số là response HTTP 200 (G07-1-10)**:
  - đề xuất: giữ ghi chú "diễn giải";
  - lý do: lập luận về cấu tạo của `qa-reviewer` đứng được: cách hiểu còn lại không đạt được từ trước G1, và phần bị loại không chứa lỗi nào AC-35 dò được (`reviews/dot-0/bot-v0.3-tai-lieu-20261209-review.md:61-66`);
  - hệ quả nếu đảo: phải đổi thiết kế mục 3.3 và `ac_16` đã khoá, tức đổi oracle mà không tăng khả năng bắt lỗi.
- **Quản trị**: giữ mặc định là giữ oracle đã khoá, không thuộc mục 4.2. Vì vậy 3 việc này áp dụng được theo uỷ quyền thường trực, người dùng đảo được, với điều kiện có trong `q-and-a.md` (PM-20261209-5). Đảo bất kỳ việc nào là đổi oracle, người dùng quyết.

### Việc nào bắt buộc người dùng quyết
| Việc | Bắt buộc người dùng? | Căn cứ |
|---|---|---|
| Q-17 | Có | Chấp nhận rủi ro bảo mật còn tồn tại (quy trình `:103`) |
| Q-18 | Có, kèm thao tác của người dùng | Đổi oracle sau G1 (`:100`; spec `:126`); đổi cài đặt global của máy, orchestrator không được làm |
| G1-2-09 | Có | Việc do chính trợ lý đề xuất (`:105`) |
| 3 việc ở mục 4 | Không, nếu giữ mặc định | Giữ oracle đã khoá; đảo thì bắt buộc (`:100`) |
| Xem lại ngẫu nhiên 1 kết luận | Việc của người dùng | Quy trình `:131-133` |

## Tình trạng đợt 0 so với kế hoạch
- **Kế hoạch**: đợt 0 là 2 buổi (quy trình `:166`).
- **Đã xong**:
  - G0 (2 lần và đóng điều kiện);
  - câu hỏi bước 0.4;
  - G1 khoá bộ đo v1;
  - Q-16;
  - 3 gói bot (`bot-v0.1` đến `bot-v0.3`);
  - spec qua 11 lần sửa.
- **Đang làm**: bước 0.8 (`script-gen`).
- **Thời gian**: hồ sơ duyệt mang ngày 08/12 và 09/12/2026. Số buổi thực tế chưa được ghi ở đâu (PM-20261209-6).
- **Đường găng còn lại của đợt 0**:
  1. người dùng quyết Q-17, Q-18, G1-2-09 và thao tác tắt tự cập nhật;
  2. ghim lại `config.json`, soát ngắn, kết luận;
  3. `script-gen` xong bước 0.8, `qa-reviewer` soát;
  4. DK-G1-03;
  5. baseline: phần bot 2,3–2,6 giờ, rồi giám khảo khoảng 1,3 giờ, tổng 3,6–3,9 giờ (cận dưới, `docs/spec.md:325`);
  6. triage và `qa-reviewer`;
  7. người dùng chấm khoảng 20 mẫu kappa;
  8. người dùng chốt ngưỡng chính thức.
- **Người dùng nằm trên đường găng 3 lần**: bước 1, 7 và 8. Đây là điểm chờ lớn nhất khi người dùng không theo dõi liên tục. Gom quyết định thành một gói như lần này giảm số lần chờ.
- **Chi phí công sức**: phần lớn công sức của đợt 0 dồn vào các vòng đồng bộ tài liệu (spec 11 lần, thiết kế đến v4.8). Đề xuất gom các phát hiện Nhỏ chỉ về câu chữ thành một lượt sửa tài liệu mỗi gate, không mở vòng soát riêng cho chúng.
- **Ngân sách**: $0,00 đã chi (`docs/so-chi-tieu.md:6`). Trần $10 không bị đe doạ ở đợt 0 vì giám khảo đi đường headless. Ràng buộc thật là hạn mức gói Claude (PM-20261209-11) và token Claude Code (2,5–4 triệu ước tính ở quy trình `:170`, chưa đối chiếu với mức đã dùng).

## Rủi ro của bước 0.8–0.10

| Rủi ro | Dấu hiệu kích hoạt | Cách giảm | Chủ |
|---|---|---|---|
| CLI giám khảo đổi phiên bản giữa lần đo | `claude --version` khác `cli_version` ở lần kiểm giữa chừng | Tắt tự cập nhật (Q-18); kiểm lại ở đầu phần chấm và mỗi đợt chấm, dừng rồi `--resume` (PM-20261209-3) | Người dùng, `script-gen` |
| Lỗi công cụ đo lộ ra trong baseline | Triage có lớp "lỗi công cụ đo" | Chạy thử 1 câu mỗi nhóm và ca đối chứng ở bước 0.8; lỗi chỉ ở phần chấm thì chấm lại từ output đã lưu (DK-Q16-02), không chạy lại bot | `script-gen`, `executor` |
| Baseline đỏ ở các AC tool vì một nguyên nhân gốc, làm số bug phình | Nhiều kịch bản AC-13, AC-15 đến AC-19 trượt vì không có lời gọi | Số tham khảo của PM-20261209-2; `bug-reporter` gom theo nguyên nhân gốc, mỗi AC ghi x/N | `executor`, `bug-reporter` |
| Hạ ngưỡng cho khớp baseline ở bước 0.10 | Đề xuất đổi ngưỡng có lý do là "baseline thấp" | Tiêu chí ở PM-20261209-8 | `approval-advisor`, người dùng |
| Hết hạn mức gói Claude trong phần chấm (663 lần gọi, cộng khoảng 60 lần chấm lặp để đo dao động) | Lần gọi không trả `PASS` hoặc `FAIL` vì hết hạn mức | `--resume`; không chạy agent Opus dài trong phần chấm (PM-20261209-11) | Orchestrator |
| Người dùng chưa chấm được kappa | Phiếu chấm chờ quá 1 buổi (quy trình `:185`) | Soạn phiếu ngay khi phần chấm xong; trong lúc chờ, làm các việc không phụ thuộc ngưỡng chính thức (sửa tài liệu sau Q-17, chuẩn bị đợt 1) | Orchestrator |
| Máy ngủ hoặc phiên đứt giữa 3,6–3,9 giờ đo | Runner dừng giữa chừng | Runner ghi nối từng lần, `--resume` giữ seed và thứ tự (PM-20261208-32) | Orchestrator |

## So với dự án tham chiếu

| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| Gom việc cần người duyệt theo điểm dừng | 3 điểm HITL, mỗi điểm trình một danh sách "Cần duyệt" (`qa-orchestrator.md:113-117`, `:144-148`) | Việc chờ quyết nằm rải ở `q-and-a.md`, danh sách việc của spec lần 10, mục "Cần người dùng quyết" của từng hồ sơ duyệt | Mỗi gate gom thành 1 nhóm câu trong `q-and-a.md` (PM-20261209-5); spec chỉ dẫn sang đó |
| Soát lượt 2 trước khi đi tiếp | Bắt buộc trước push (`qa-orchestrator.md:75`) | Đã có, thông qua `qa-reviewer` soát lần 2 phần thay đổi | Giữ |
| Ghim phiên bản công cụ chấm | Không cần, vì test web cho kết quả tất định | Bắt buộc, vì giám khảo LLM là một phần oracle (CT-AI) | Giữ, bổ sung kiểm giữa lần chạy (PM-20261209-3) |

## Việc cần làm trước khi đi tiếp

Chính, trước baseline:
- Orchestrator: sửa hồ sơ Q-17 (PM-20261209-1); thêm Q-19 (PM-20261209-5); gửi gói quyết định cho người dùng kèm 1 kết luận chọn bằng `pick_review.py` (PM-20261209-7).
- Orchestrator giao `script-gen` ở bước 0.8: số tham khảo lời gọi tool (PM-20261209-2); kiểm phiên bản CLI giữa lần chạy (PM-20261209-3).
- `approval-advisor`: kết luận Q-18 ghi rõ cách sửa `config.json` và cách so DK-G1-03 (PM-20261209-4).
- Người dùng: quyết Q-17, Q-18, G1-2-09; tắt tự cập nhật CLI.
- `test-impl`, orchestrator, `qa-reviewer`, `approval-advisor`: ghim lại `config.json` theo mục 2.

Chính, trước bước 0.10:
- Orchestrator: ước lượng lại quy trình mục 7 (PM-20261209-6).
- Người dùng: quyết tiêu chí chỉnh ngưỡng (PM-20261209-8).

Nhỏ, gộp vào lần sửa tài liệu kế tiếp:
- Orchestrator: PM-20261209-9, PM-20261209-10, PM-20261209-11, mục `docs/ai-log.md` của PM-20261209-3.
- `product-owner`: spec mục 7 (PM-20261209-5), gộp với lần sửa thiết kế sau Q-17 và G07-3-01.
- Ghi chú cho lần chạy lại `test-design`: PM-20261209-12.

Lệnh đề xuất cho orchestrator:
- `claude --version`: chạy ngay sau khi người dùng đặt cài đặt và ở đầu phiên kế tiếp, để xác nhận không còn tự cập nhật.
- `python -c "print(round(3*3.6,1), round(3*3.9,1))"`: giờ máy cận dưới của 3 lần golden đầy đủ tối thiểu (baseline, trước G2 đợt 1, trước G3), dùng cho mục 7; chưa chạy.
- `git log --format=%ad --date=short | sort | uniq -c`: số ngày có commit, làm căn cứ đếm buổi cho mục 7.

## Cần người dùng quyết

| Việc | Vì sao | Đề xuất |
|---|---|---|
| Q-17 | Chấp nhận rủi ro bảo mật còn tồn tại | A có thời hạn: hiệu lực đến G2 đợt 2, hoặc khi đổi prompt hay model, hoặc G3, mốc nào đến trước. Không sửa prompt trước baseline. Đợt 1 sửa lỗi gọi tool, thử cùng lúc vai `user`; 2 vòng không đạt thì xét C |
| Q-18 | Đổi oracle sau G1; cần đổi cài đặt máy | A: ghim 2.1.340; người dùng tắt tự cập nhật trong cài đặt Claude Code trước lần đo chính thức |
| G1-2-09 | Việc do trợ lý tự đề xuất | Giữ ý bắt buộc; quyết trước baseline |
| Q-19 (gom 3 việc oracle) | Đảo là đổi oracle | Giữ cả 3 mặc định. AC-27 xét lại ở G2a; TVP-111 gom vào một lần quyết bản `-v2` sau triage baseline |
| Tiêu chí chỉnh ngưỡng ở bước 0.10 | Đổi quy tắc dự án | Chỉ đổi ngưỡng vì lý do cấu tạo hoặc yêu cầu sản phẩm, không vì baseline thấp; trình từng AC kèm lý do |
| Xem lại 1 kết luận ngẫu nhiên | Kiểm soát của cơ chế uỷ quyền chưa chạy lần nào | Xem kết luận do `pick_review.py` chọn, giữ hoặc đảo |
