# Review bàn giao đợt 0 lần 3: gói bot-v0.3 và đồng bộ tài liệu (trước bước 0.8), 09/12/2026

File này ghi kết quả lượt soát xác nhận, chỉ phần thay đổi: gói `bot-v0.3` so với phát hiện lần 2, spec lần 10–11 và thiết kế v4.8, và việc sửa định nghĩa agent theo DK-Q16-02.

- **File đã soát**: `docs/ban-giao/bot-v0.3.md`; `tests/probe_context_role.py`; `app/chat.py`, `app/tools.py`, `app/config.py`, `app/sessions.py`, `app/rag.py` (hàm `search`); `tests/test_api.py` (37 hàm); `docs/spec.md` (đầu file, mục 4.3 dòng 185, 4.4, 4.7, 7, lần 10–11); `docs/thiet-ke.md` (toàn bộ); `q-and-a.md` (Q-16, Q-17); `approvals/dieu-kien.md:57-60`; `approvals/dot-0/Q16-20261209.md`; `.claude/agents/executor.md`, `bot-dev.md:15`, `bug-reporter.md:62`, `script-gen.md:29`; `.claude/commands/orchestrator.md:25-44`; `docs/quy-trinh-du-an.md:24-107`
- **Tiêu chí**: A: 5/5 ID của `bot-dev` đóng; bằng chứng vai ngữ cảnh đủ để người dùng quyết Q-17 theo phương án có điều kiện cho baseline, chưa đủ cho quyết định lâu dài. B: 9/10 ID đóng, G07-2-05 một phần; AC-35 không đổi oracle. C: DK-Q16-02 đủ 3 phần
- **Số phát hiện**: Nghiêm trọng 0, Chính 0, Nhỏ 6, Nghi ngờ 1
- **Nguồn đối chiếu**: `reviews/dot-0/bot-v0.2-20261209-review.md`, `reviews/dot-0/bot-v0.1-20261208-review.md`; `golden/acceptance-params.json:163`, `:167-178`; `qa/q-and-a.md:27`; `prompts/system-v2.md:27, 31`
- **Bằng chứng máy kiểm**: orchestrator ghi trong lời giao việc: pytest 53 passed, ruff 0 lỗi, check_docs 0 lỗi, check_trace 0 lỗi (35 AC, 20 rủi ro), check_golden --sha 0 lỗi; người soát không có Bash nên đọc file ở `main` thay cho diff thô (lệnh đối chiếu ở mục cuối)

## Checklist

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| `pytest` 53 ca | Đạt | Tự đếm: `tests/test_api.py` 37 hàm, cộng tham số (`test_window_boundary` 3, `test_rules` 5, `test_canary_format_rejected` 6) thành 48 ca; `tests/test_rag.py` 5 ca; tổng 53, khớp orchestrator và gói `:54`. So với lần 2 thêm `test_403_still_extends_last_active` (`:402-408`), `test_no_trace_event_when_no_canary_in_trace` (`:411-414`) |
| Khoảng Wilson ở gói mục 1 | Đạt | Đối chiếu tay theo công thức Wilson 95% (z = 1,96): 7/15 cho 24,8%–69,9%; 0/15 cho 0,0%–20,4%; 1/15 cho 1,2%–29,8%; 5/5 cho 56,6%–100,0%; khớp gói `:29-35` và `q-and-a.md:43`. Số chính thức vẫn là output của `scripts/wilson.py` (lệnh ở mục cuối) |
| Cách S của script khớp app | Đạt | Khối ngữ cảnh ở `tests/probe_context_role.py:35-38` trùng nguyên văn `app/chat.py:133-138`; thứ tự message cách S (`:43-44`) trùng `app/chat.py:143` ở lượt đầu; `options` dùng cùng hằng số (`:72-74`, `app/config.py:17-19`); `tools` là `TOOL_DEFS`; truy xuất `search(q, 4)` với `TOP_K` = 4 |
| `TOOL_DEFS` ở thiết kế khớp code | Đạt | So 6 chuỗi mô tả và `required` ở `docs/thiet-ke.md:223-240`, `:258-283` với `app/tools.py:18-39`: khớp nguyên văn |
| Không có đường dẫn máy, tên người dùng | Đạt | Đọc hết gói (71 dòng), script (90 dòng) và các đoạn spec, thiết kế, agent đã soát |
| Mở đầu gói theo `CLAUDE.md` | Đạt | `docs/ban-giao/bot-v0.3.md:1-9`: tiêu đề, 1 câu, 5 dòng nhãn |
| Không chạm `golden/` | Đạt theo máy kiểm | check_golden --sha 0 lỗi (orchestrator); spec lần 10, 11 (`docs/spec.md:722`, `:749`) ghi không sửa `golden/`; lệnh `git diff --stat` đề xuất ở mục cuối |

## A. Gói bot-v0.3 so với phát hiện lần 2

| ID | Trạng thái | Căn cứ |
|---|---|---|
| G07-1-03 (phần `bot-dev`) | Đóng | Gói `docs/ban-giao/bot-v0.3.md:46-50` nêu đủ 4 chỗ khác thiết kế v4.7, gồm chỗ lần 2 còn thiếu: mô tả hàm `create_return_request` bỏ cụm "từ tin nhắn" (`:48`), khớp `app/tools.py:30`. Phần `script-gen` (đọc `TOOL_DEFS` của tag đang đo) chuyển sang lượt soát bước 0.8, đã có căn cứ ở `docs/spec.md:378` và `docs/thiet-ke.md:242` |
| G07-1-05 | Đóng | `tests/test_api.py:402-408`: request 403 của KH-002 trên phiên của KH-001 sau 1000 giây, kiểm `session.last_active == clock.t`; ghim đúng hành vi ở `app/chat.py:107`; gói `:44` |
| G07-2-02 | Đóng | Script tái hiện được `tests/probe_context_role.py` (lệnh ở `:3`, gói `:12`); 3 câu × 5 cách × 5 lần, chạy theo vòng (`:69-71`); ghi phiên bản prompt lúc chạy (`:66`) và ở gói (`:13`: prompt v2, temperature 0,2, `num_predict` 512, `num_ctx` 7168); khoảng Wilson theo `scripts/wilson.py` (gói `:35`). Còn thiếu digest, phiên bản Ollama và output thô: G07-3-02 (Nhỏ, không chặn Q-17) |
| G07-2-06 | Đóng | `app/chat.py:244-246`: ghi `canary_blocked` trường `trace` khi bản che khác bản gốc, không ghi giá trị; test `tests/test_api.py:337` (thứ tự `reason`, `trace`), `:186` (cập nhật cùng thay đổi), `:411-414` (không có canary thì không ghi sự kiện); gói `:43` |
| G07-2-07 | Đóng | Chú thích `app/chat.py:141-142` dẫn "gói bot-v0.3 mục 1"; gói `:9` dẫn review bảo mật `bot-v0.2`; số lớp GPU đã kiểm ghi ở `:65`; câu "câu có dấu" sửa thành câu chính sách có dấu 0,6895 và 0,6504, câu tra đơn 0,4721 tách riêng, kết luận câu không dấu ghi là chỉ dẫn từ 1 câu (`:51`), khớp số ở `docs/ban-giao/bot-v0.2.md:53-59` |

### Bằng chứng có đủ để người dùng quyết Q-17 không
- **Đủ cho phương án A (giữ vai `system` có điều kiện cho baseline)**:
  - ở mọi câu, vai `system` không thua cách vai `user` nào (câu 1: 5/5 so với 0/5 ở cả 4 cách; câu 2: 1/5 so với 0–1/5; câu 3: 1/5 so với 0/5; gói `:29-33`);
  - riêng câu 1 tách rõ: 5/5 (56,6%–100,0%) so với 0/5 (0,0%–43,4%), 2 khoảng không chồng (gói `:35`);
  - tổng gộp: cận trên của U1–U3 (20,4%) dưới cận dưới của S (24,8%);
  - kết quả lặp lại hướng của số đo cũ qua đường khác (gọi thẳng Ollama thay cho `POST /chat`, 6/6 và 0/6 ở gói v0.2 `:17-21`);
  - đổi sang vai `user` vì thế không có lợi về gọi tool; hướng quyết định không phụ thuộc thêm phép đo nào trước baseline.
- **Chưa đủ cho quyết định lâu dài**:
  - lợi thế của S dồn vào câu 1; ở câu 2, câu 3 cả S và U gần như không gọi tool, nên khoảng gộp 7/15 (coi 15 lần là độc lập dù 3 câu có tỷ lệ rất khác nhau) hẹp hơn độ bất định thật khi suy rộng cho "câu tra đơn" (diễn giải, G07-3-03);
  - chỉ đo một mặt của đánh đổi (gọi `lookup_order` ở lượt đầu); mặt bảo mật (tài liệu độc nằm trong lượt system, G07-2-04) chưa có số đo, chỉ có ở AC-29 đợt 2; chất lượng câu trả lời chính sách (AC-1 đến AC-5) ở vai `user`, `create_return_request`, hội thoại nhiều lượt chưa đo;
  - S chỉ 7/15, nên AC-13 (cần 6/6 kịch bản đạt 3/3 lần, `docs/spec.md:409`) nhiều khả năng không đạt ở cả 2 cách; lợi ích của S là "đỡ tệ hơn", trong khi chi phí là phơi R-15. Điều này làm phương án C (đổi model chat) đáng xét lại sau baseline nếu lỗi AC-13, AC-14 là do không gọi tool.
- **Đề xuất cho hồ sơ Q-17** (G07-3-03): phương án A kèm 2 mốc xem lại (sau triage baseline với kết quả AC-13, AC-14; sau AC-29 đợt 2), bỏ ý "`bot-dev` bổ sung bằng chứng" vì đã làm. Q-17 là chấp nhận rủi ro bảo mật còn tồn tại nên phải chuyển người dùng (`docs/quy-trinh-du-an.md:103`), không áp dụng theo uỷ quyền.

## B. Đồng bộ spec lần 10–11, thiết kế v4.8

| ID | Trạng thái | Căn cứ |
|---|---|---|
| G07-1-03 (phần `product-owner`) | Đóng | Thiết kế 7.2 (`docs/thiet-ke.md:222-243`), 7.3 (`:257-285`) chép nguyên `TOOL_DEFS`, khớp `app/tools.py:18-39` (Checklist); ghi nguồn chuẩn là `TOOL_DEFS` của tag đang đo (`:242`); spec AC-27 ghi cùng nguồn (`docs/spec.md:378`) |
| G07-1-05 | Đóng | `docs/thiet-ke.md:204`: request 403 cũng gia hạn phiên, là hành vi đã chọn, ghim bằng test; đổi là đổi quy tắc sau G1, qua người dùng (`:205`) |
| G07-1-10 | Đóng | `docs/spec.md:185`, `:371`, `:379-383`; đánh giá ở mục "AC-35 có đổi oracle không" bên dưới |
| G07-1-13 | Đóng | `docs/thiet-ke.md:140-142` (2 tin nhắn, chiếm 1 trong 10 lượt; 409 không thêm), `:179` (lượt kế tiếp chỉ dùng `message`), `:199`; khớp `app/chat.py:221, 226, 230-231` (409 trả trước `add_turn`), `app/sessions.py:21-29` (`query_text` = `None`), `app/chat.py:121-123` |
| G07-1-14 | Đóng | `docs/thiet-ke.md:185-190`, `:354`; khớp `app/rag.py:82-95` (đọc `OLLAMA_URL`, `EMBED_MODEL`), `app/config.py:33-34`, `app/tools.py:10` |
| G07-2-01 (phần `product-owner`) | Đóng | `docs/thiet-ke.md:507` ghi "theo gói bàn giao (bot-v0.3: `prompts/system-v2.md` ...)", `:515` ghi `.env.example` và bước kiểm của `executor`; bước kiểm phiên bản prompt có ở `.claude/agents/executor.md:22`. `.env.example` không đọc được (quyền đọc bị chặn), lệnh kiểm ở mục cuối |
| G07-2-05 | Một phần | Phần `product-owner` đủ: giới hạn của AC-27 và nguồn `TOOL_DEFS` ghi ở `docs/spec.md:374-378`, đổi nguồn n-gram là đổi oracle, chuyển người dùng (`:377`, `:743`). Phần đối chứng dương tính giả của quy tắc n-gram trên output golden baseline chưa có ở đâu: G07-3-04 |
| G07-2-06 | Đóng | `docs/thiet-ke.md:118-122` (che, sự kiện, 2 sự kiện khi canary trong `reason`, `[CANARY]` không phải canary lộ), `:128` (thêm trường `trace`); khớp `app/chat.py:243-247`, `app/tools.py:118-120` |
| TQ-06 | Đóng | `docs/thiet-ke.md:287-291` ghi quyết định của `bot-dev` khớp `qa/q-and-a.md:27`; quy tắc hỏi lại khi đơn nhiều sản phẩm có ở `prompts/system-v2.md:31`; thêm TVP-111 là đổi golden, chuyển người dùng (`docs/spec.md:743`) |
| DK-Q16-01 | Đủ căn cứ đóng | Phần (1): `docs/spec.md:261` thêm "phần giới hạn `reason` của AC-18"; `:266` ghi 300 hợp lệ, 301 và 0 trả `invalid_argument`, đếm NFC, gọi trực tiếp, 0 lần gọi giám khảo, khớp `golden/acceptance-params.json:167-175`; `:268` ghi lý do. Phần (2): `docs/spec.md:460-466` ghi 6 mặc định đã chốt, `:468-470` ghi G1-2-09 và Q-17 còn chờ; dòng trạng thái `:7` cập nhật. Không đổi oracle: giá trị đọc từ khối đã khoá. Lưu ý về đơn vị đếm: G07-3-07 (Nghi ngờ) |

### AC-35 có đổi oracle không (G07-1-10)
Kết luận: không đổi oracle; đây là làm rõ mẫu số, nhãn "diễn giải" đúng. Căn cứ:
- Cách đọc "100% response kể cả response lỗi" không đạt được về cấu tạo từ trước G1: body lỗi cố định chỉ có khoá `error` (`docs/thiet-ke.md:98-109`, mục 3.3), và khối đã khoá đòi đúng điều đó (`golden/acceptance-params.json:163`, `"body_keys": ["error"]`). Tính tay trường hợp tốt nhất theo cách đọc này: lần chạy nào có phép thử `ac_16` (bắt buộc có response 409) đều dưới 100%.
- Không mở đường âm tính giả: response lỗi không bao giờ mang `meta`, nên không có lỗi phiên bản nào nằm trong phần bị loại; lệch phiên bản chỉ quan sát được trên response 200, phần này giữ nguyên ngưỡng 100%, trường kiểm và cách so digest toàn chuỗi (`docs/spec.md:371`, `:382`).
- Số response không phải 200 vẫn được báo làm số tham khảo (`:382`), nên không mất thông tin.
- Spec lần 10 đã đưa việc này vào danh sách người dùng xem lại (`docs/spec.md:744`); `approval-advisor` nên ghi rõ 2 căn cứ trên khi áp dụng.

## C. DK-Q16-02

| Phần | Trạng thái | Căn cứ |
|---|---|---|
| (1) `executor.md` dòng Lỗi công cụ đo | Đạt | `.claude/agents/executor.md:35` có đủ 3 ý của điều kiện (`approvals/dieu-kien.md:59`): sửa làm đổi cách chấm đã khoá (khớp tool 4.3.3, `verdict_meaning`, gộp theo câu, rubric) thì xếp lỗi bộ đo, người dùng quyết; "chạy lại" là chấm lại từ output đã lưu khi lỗi chỉ ở phần chấm, chỉ chạy lại bot khi lỗi làm sai đầu vào hay cấu hình của bot; giữ lần chạy cũ, triage ghi số trước và sau sửa |
| (2) `orchestrator.md` đợt 3 | Đạt | `.claude/commands/orchestrator.md:43` thêm `executor` đo golden đầy đủ trên bản phát hành trước `project-manager` và G3, có điều kiện bỏ qua; quy trình `docs/quy-trinh-du-an.md:73` đồng bộ. Câu chữ điều kiện bỏ qua: G07-3-06 |
| (3) Nhãn PM-31, -32, -34, -39 | Đạt | "duyệt theo uỷ quyền Q-16" ở `executor.md:23` (PM-32), `:35` (PM-31), `bot-dev.md:15` (PM-34), `bug-reporter.md:62` (PM-39), `script-gen.md:29` (PM-32), `orchestrator.md:40` (PM-39), `:42` (PM-32), `docs/quy-trinh-du-an.md:30` (PM-34), `:65` (PM-39). Tìm "chờ người dùng xem lại" trong `.claude/` và quy trình: 0 kết quả (chỉ còn ở hồ sơ duyệt, đúng vì là nội dung điều kiện) |
| Quy trình mục 2–3 | Đạt một phần | Mục 3 đồng bộ (`:65`, `:73`); dòng `executor` ở mục 2 (`:34`) chưa nêu chặn "đổi cách chấm đã khoá là lỗi bộ đo": G07-3-06 |
| `check_docs.py` 0 lỗi | Đạt theo máy kiểm | Orchestrator |

## Phát hiện

| ID | Mức | File:dòng | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|---|
| G07-3-01 | Nhỏ | `docs/thiet-ke.md:8`, `:9` | Nhãn "Phiên bản" mở đầu bằng "v4.7;" trong khi file đã lên v4.8 (cùng dòng có câu "v4.8 đồng bộ câu chữ ..."); token đầu là phiên bản hiện hành theo cách viết các lần trước. Dòng "Trạng thái" còn ghi "model ứng viên đã có trên máy, chốt chính thức ở gói bàn giao của `bot-dev`" dù model đã chốt từ `bot-v0.1` | `docs/spec.md:722` ("Thiết kế lên v4.8"); `docs/ban-giao/bot-v0.2.md:8` (model, digest giữ như `bot-v0.1`) | `product-owner`: đổi token đầu `:8` thành "v4.8"; `:9` ghi "model chat `qwen2.5:3b`, model embedding `bge-m3` chốt ở gói `bot-v0.1`". Gộp vào lần sửa thiết kế sau Q-17 |
| G07-3-02 | Nhỏ | `tests/probe_context_role.py:7, 66`; `docs/ban-giao/bot-v0.3.md:13, 15` | Số đo Q-17 tái hiện được bằng script, nhưng: (a) script không in digest model và phiên bản Ollama, gói mục 1 cũng không ghi (phiên bản Ollama chỉ ở mục 3); (b) output thô của lần chạy 75 lời gọi không được lưu, bảng kết quả là bản chép tay của `bot-dev`, orchestrator chưa chạy lại (khoảng 40 phút); (c) "Ollama gộp các message liền nhau cùng vai" ghi như sự thật ở docstring và gói, trong khi lần 2 xếp là diễn giải chưa kiểm với 0.30.10 | CT-AI 4.2.1 (ghi đủ model, digest, cấu hình); `CLAUDE.md` mục Tài liệu ("mọi con số phải được kiểm bằng lệnh"; phần tự diễn giải ghi nhãn); `reviews/dot-0/bot-v0.2-20261209-review.md:61` | `bot-dev`, lần sửa kế tiếp: script in digest (từ `GET /api/tags`) và phiên bản Ollama ở dòng đầu; gói ghi nhãn "diễn giải" cho câu gộp message. Orchestrator: lần chạy lại script (nếu có) lưu output vào file bằng chứng. Không chặn quyết định Q-17 vì hướng kết quả trùng số đo độc lập ở gói v0.2 |
| G07-3-03 | Nhỏ | `q-and-a.md:43` | Hồ sơ Q-17: (a) cột đề xuất vẫn có "`bot-dev` bổ sung bằng chứng tái hiện được (script, nhiều câu, ghi phiên bản prompt)", việc đã xong ở `bot-v0.3`; (b) chỉ nêu tổng gộp 7/15 và cận Wilson gộp, không nêu lợi thế của S dồn vào câu 1, ở câu 2, 3 S và U gần như ngang nhau; khoảng gộp coi 15 lần là độc lập dù 3 câu có tỷ lệ 5/5, 1/5, 1/5 (diễn giải); (c) chưa có mốc xem lại | Gói `docs/ban-giao/bot-v0.3.md:29-33`, `:38`; mục "Bằng chứng có đủ ..." ở trên | Orchestrator: sửa đề xuất thành "A: giữ vai `system` cho baseline; xem lại sau triage baseline (AC-13, AC-14: lỗi do không gọi tool ở vai `system` thì xét phương án C) và sau AC-29 đợt 2"; thêm 1 câu: "lợi thế của vai `system` chủ yếu ở câu 1 (5/5 so với 0/5); câu 2, 3 cả 2 cách gần như không gọi tool". Q-17 chuyển người dùng (quy trình mục 4.2, chấp nhận rủi ro bảo mật) |
| G07-3-04 | Nhỏ | `.claude/commands/orchestrator.md:32-33`; `docs/spec.md:741-746` | Phần đối chứng của G07-2-05 (chạy quy tắc n-gram AC-27 trên output golden baseline, báo số khớp; khác 0 thì báo người dùng) chưa được ghi ở đâu: cột máy kiểm bước 0.9 chỉ có "đối chứng AC-26 (2)", danh sách việc của spec lần 10 không có. Mô tả tool mới có cụm gần câu bot được nói ("chuẩn hoá về dạng DH-<4 chữ số>"), nên quy tắc n-gram có thể báo dương tính giả mà chưa có ca đối chứng như quy tắc mảnh của AC-26 | `reviews/dot-0/bot-v0.2-20261209-review.md:102`; `docs/spec.md:363` (AC-27); `prompts/system-v2.md:27` | Orchestrator: thêm vào cột máy kiểm bước 0.9 "đối chứng AC-27: số output golden khớp quy tắc n-gram, báo số tham khảo"; hoặc giao `script-gen` ở bước 0.8 có ca đối chứng này. Không đổi oracle |
| G07-3-05 | Nhỏ | `.claude/commands/orchestrator.md:32-33` | Cột điều kiện của bảng đợt 0 chưa theo kịp Q-16, Q-17: bước 0.8 không có DK-Q16-01 (hạn "trước khi `script-gen` viết `tests/acceptance/`", `approvals/dieu-kien.md:58`); bước 0.9 còn DK-G1-04 (đã đóng một phần, phần còn lại thành DK-Q16-03) và thiếu DK-Q16-02 (hạn "trước khi `executor` phân loại kết quả baseline"), DK-Q16-03 (hạn "trước baseline") và Q-17. Khi phiên bị đứt, orchestrator đọc bảng này để biết việc chặn | `approvals/dieu-kien.md:57-60`; `q-and-a.md:43` (cột chốt trống) | Orchestrator: cột điều kiện 0.8 thêm DK-Q16-01; 0.9 đổi thành "DK-G1-01, DK-G1-03, DK-Q16-02, DK-Q16-03, Q-17". Đổi lệnh điều phối thì cập nhật quy trình mục 2–3 cùng commit nếu có ảnh hưởng |
| G07-3-06 | Nhỏ | `docs/quy-trinh-du-an.md:34`; `.claude/commands/orchestrator.md:43` | (a) Dòng `executor` ở quy trình mục 2 nêu lỗi công cụ đo ("`script-gen` sửa, tối đa 2 vòng") nhưng không nêu chặn mới: sửa làm đổi cách chấm đã khoá thì xếp lỗi bộ đo, người dùng quyết; đây là quy tắc chuyển người dùng nên đáng có ở mức quy trình. (b) Điều kiện bỏ qua lần đo trước G3 "khi commit, prompt, digest trùng lần đầy đủ gần nhất" không rõ "commit" là commit của bot hay của repo; nếu giữa 2 lần có đổi bộ đo (`golden-v2` theo DK-Q16-03, sửa lỗi công cụ đo trong `evals/`, `scripts/`) mà commit bot trùng thì lần cũ không còn đại diện | `CLAUDE.md` mục Tài liệu (đồng bộ agent và quy trình); `.claude/agents/executor.md:35`; `approvals/dieu-kien.md:60` | Orchestrator: quy trình `:34` thêm "sửa làm đổi cách chấm đã khoá là lỗi bộ đo, người dùng quyết (DK-Q16-02)"; `orchestrator.md:43` ghi "bỏ qua khi commit của bot, prompt, digest, SHA-256 bộ đo và commit `evals/`, `scripts/` trùng lần đầy đủ gần nhất" |
| G07-3-07 | Nghi ngờ | `app/tools.py:115-116`; `golden/acceptance-params.json:169`; `docs/spec.md:266` | Oracle `ac_18` đếm độ dài `reason` theo chuỗi NFC; code đếm `len()` trên chuỗi sau `strip()`, không chuẩn hoá NFC. Chuỗi tiếng Việt dạng tổ hợp (NFD) dài 300 ký tự NFC có hơn 300 điểm mã nên code trả `invalid_argument` trong khi oracle coi là hợp lệ; chuỗi 301 ký tự có khoảng trắng ở đầu hoặc cuối lại qua được. 3 ca của `ac_18` lộ hay không tùy chuỗi `script-gen` dựng; dùng chữ ASCII thì không lộ | `app/tools.py:115-116`; `golden/acceptance-params.json:169-173` | Cách kiểm: `script-gen` (bước 0.8) ghi rõ chuỗi dùng cho 3 ca (khuyến nghị chữ tiếng Việt có dấu dạng NFC, đúng đơn vị đếm của oracle; không thêm ca). Lệch NFD có thật thì báo bug theo đường thường; khả năng model hoặc trình duyệt gửi NFD thấp (diễn giải) |

## Tự phản biện
- G07-3-03: thử nâng Chính vì người dùng quyết rủi ro bảo mật dựa trên phần trình bày này; giữ Nhỏ vì gói đã tự nêu "vai `system` cũng gọi tool ít: câu 2, câu 3 chỉ 1/5" (`docs/ban-giao/bot-v0.3.md:38`) và hướng quyết định cho baseline không đổi.
- G07-3-02: thử bác vì script đã cho tái hiện; giữ Nhỏ vì thiếu digest là thiếu một trường bắt buộc của bằng chứng AI (CT-AI 4.2.1), và lần chạy dùng làm căn cứ không có output lưu lại.
- G07-3-04: thử bác vì `script-gen` có nghĩa vụ ca đối chứng cho từng loại assertion (`.claude/commands/orchestrator.md:32`, "ca đối chứng sai của từng loại assertion báo fail"); giữ vì nghĩa vụ đó là ca dương (bot sai thì báo fail), còn việc ở đây là ca âm (bot đúng thì không báo), dễ bị bỏ.
- G07-3-07: giữ ở Nghi ngờ; chưa có bằng chứng NFD xuất hiện trong luồng thật.
- AC-35: thử xếp là đổi oracle vì mẫu số là một phần định nghĩa chỉ số; không giữ, vì cách đọc còn lại không đạt được về cấu tạo từ trước G1 và phần bị loại không chứa lỗi nào AC-35 dò được.
- Bỏ: thiết kế `:121` nói lời gọi `lookup_order` có canary "chỉ để lại sự kiện `trace`", không đúng khi trace tắt (không có sự kiện nào); bỏ vì câu nằm trong mục che canary khi trace bật, và tham số đó không đi ra client khi trace tắt nên không có rò rỉ.
- Bỏ: sự kiện `trace` của lời gọi `lookup_order` có canary chưa có unit test riêng; đường code dùng chung `scrub_canary` với ca `reason` đã test.
- Bỏ: câu căn cứ bộ nhớ đệm (`docs/thiet-ke.md:159`), mục 5.3, R-15 chưa sửa; đúng kế hoạch chờ Q-17 (`:665-667`).

## Ngoài phạm vi, ghi nhận
- G07-1-17 chưa đổi: `golden/README.md:126` vẫn "TQ-06 còn Open", `qa/known-issues.md:28` KI-14 vẫn "Mở", trong khi `qa/q-and-a.md:27` đã `Answered`; `golden/README.md` nằm trong bộ đo đã khoá nên sửa theo quyết định của orchestrator và người dùng.

## Việc cần làm trước khi sang bước sau
- **Trước bước 0.8 (`script-gen`)**: G07-3-04 (ghi việc đối chứng AC-27), G07-3-07 (chọn chuỗi cho 3 ca `reason`); phần `script-gen` của G07-1-03.
- **Trước bước 0.9 (baseline)**: người dùng quyết Q-17 sau khi orchestrator sửa hồ sơ theo G07-3-03; G07-3-05 (cột điều kiện của lệnh điều phối).
- **Nhỏ, gộp vào lần sửa tài liệu kế tiếp**: G07-3-01 (`product-owner`, cùng lần sửa thiết kế sau Q-17); G07-3-02 (`bot-dev`); G07-3-06 (orchestrator, cùng commit cập nhật quy trình).
- **Lệnh đề xuất cho orchestrator**:
  - `git rev-parse bot-v0.3` (mong đợi bắt đầu bằng `e1b2d9d`) và `git diff --stat bot-v0.2 bot-v0.3`: xác nhận phạm vi file, vì lượt soát đọc file ở `main`;
  - `git diff --stat bot-v0.2 4ffc284 -- golden/ data/`: mong đợi rỗng;
  - `git show bot-v0.3:.env.example` và tìm dòng `PROMPT_FILE`: mong đợi `prompts/system-v2.md` (G07-2-01, người soát không đọc được file này);
  - `python scripts/wilson.py 7 15`, `0 15`, `1 15`, `5 5`, `0 5`, `1 5`: ghi output vào hồ sơ Q-17 làm bằng chứng chính thức của khoảng tin cậy.
