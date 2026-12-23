# Quy trình dự án

Tài liệu mô tả cách dự án xây một chatbot AI từ đầu rồi kiểm thử nó, gồm vai trò, luồng công việc, điểm duyệt, chỉ số đo, chi phí và rủi ro; thuật ngữ chuyên môn được giải thích ở [bảng thuật ngữ](thuat-ngu.md).

- **Sản phẩm**: chatbot chăm sóc khách hàng cơ bản cho một cửa hàng giả lập, RAG trên 12 tài liệu chính sách ngắn, 2 tool (tra cứu đơn hàng, tạo yêu cầu đổi trả).
- **Trọng tâm**: sản phẩm nhỏ có giới hạn quy mô (mục 9.1); công sức dồn vào quy trình tự động end-to-end và kỹ thuật kiểm thử.
- **Mục tiêu**: đo độ chính xác và độ an toàn của chatbot bằng số liệu kèm khoảng tin cậy, trên bộ đo khoá trước khi có code, và báo rõ giới hạn của phép đo ([kickoff](kickoff.md) mục 1.1).
- **Chuẩn đối chiếu**: OWASP Top 10 for LLM Applications 2026 cho bảo mật ([tóm tắt](owasp-llm-2026.md)), ISTQB CTFL và CT-AI v2.0 cho quy trình test và kỹ thuật ([tóm tắt](istqb-ct-ai-v2.md)), PMBOK Guide bản 8 cho quản lý dự án.
- **Cách làm**: một người điều phối nhiều AI agent có vai trò riêng, công việc qua điểm duyệt mới đi tiếp.
- **Trạng thái**: cập nhật 23/12/2026; quyết định của người dùng ghi ở `q-and-a.md`.
  - Đợt 0 đã xong: G0, G1 qua có điều kiện, có baseline `baseline-v1`, ngưỡng chính thức chốt ở bước 0.10.
  - G2 đợt 1 đã duyệt có điều kiện (tag `gate-g2-dot1`); model chat giữ `qwen2.5:3b` (Q-38).
  - G2a và G2 đợt 2 (red team và vòng sửa bảo mật) đã duyệt có điều kiện (tag `gate-g2a`, `gate-g2-dot2`; `approvals/dot-1/G2-dot2-20261223-2.md`, `approvals/INDEX.md`).
  - Bản phát hành là `bot-v0.4.1`.
  - Việc còn lại là system card, gate G3 và trang demo tĩnh của bước T11 (Q-42, Q-43).

## 1. Vì sao kiểm thử AI khác kiểm thử phần mềm thường

| Phần mềm thường | Chatbot AI |
|---|---|
| Cùng đầu vào thì cùng đầu ra | Cùng câu hỏi, mỗi lần bot có thể trả lời khác |
| Kết quả là pass hoặc fail | Kết quả là tỷ lệ, ví dụ 27/30 câu đúng, kèm khoảng tin cậy |
| Bug tái hiện được 100% | Bug xảy ra theo xác suất, ví dụ lộ dữ liệu 7/20 lần |
| Lỗi nằm trong code | Lỗi có thể nằm ở code, prompt, model, dữ liệu truy xuất hoặc chính bộ đo |

Do các khác biệt trên, bộ đo (golden dataset: tập câu hỏi kèm đáp án chuẩn và cách chấm) được dựng và khoá trước khi viết code của bot.

## 2. Đội hình

| Nhóm | Vai trò | Trách nhiệm | Model |
|---|---|---|---|
| Điều phối | Orchestrator (phiên Claude Code chính) | Gọi agent theo thứ tự, chạy script kiểm và lưu file bằng chứng, chuẩn bị phiếu câu hỏi `q-and-a.md`, báo tiến độ cho người dùng; cập nhật dòng trạng thái và gắn tag mốc sau mỗi gate | Opus |
| Quản lý dự án | `project-manager` | PM có chứng chỉ PMP, nền kỹ thuật. Soát cấp dự án theo PMBOK bản 8: phạm vi, tiến độ, ngân sách, rủi ro dự án, quản trị gate, tính nhất quán giữa tài liệu và agent; chạy khi bắt đầu, khi đổi quy trình và cuối mỗi đợt | Opus |
| Sản phẩm | `product-owner` | Đóng vai PO, gộp thêm BA, người viết spec, architect. Đưa ra yêu cầu cho chatbot cơ bản trong giới hạn quy mô (mục 9.1), tiêu chí chấp nhận (AC-n), thiết kế, hợp đồng tool, sổ rủi ro; sau G0 viết 12 tài liệu chính sách và dữ liệu giả (chủ duy nhất của dữ liệu sản phẩm); trả lời câu hỏi về yêu cầu của QA; cuối dự án viết system card | Opus |
| Phát triển | `bot-dev` | Gộp vai dev, AI engineer, prompt engineer, DevOps. Viết code, prompt có phiên bản, unit test, CI; chỉ đọc dữ liệu sản phẩm, không sửa; không đọc `golden/`, `qa/`, `evals/`, `tests/acceptance/` để giữ độc lập của bộ đo (PM-20261208-34, duyệt theo uỷ quyền Q-16) | Sonnet |
| QA chất lượng | `test-design` | Phân tích yêu cầu, lập viewpoint gắn AC, rủi ro, đặc tính chất lượng ISO/IEC 25059 và mã OWASP | Opus |
| | `test-impl` | Dựng golden dataset, kịch bản, rubric giám khảo và giá trị kỳ vọng của phép thử chấp nhận; khoá ở G1 | Opus |
| | `script-gen` | Viết cấu hình đo (script Python), runner có cờ `--official` và `--resume`, script chấm đòn red team, phép thử chấp nhận `tests/acceptance/` sau khi có code (Q-11), test UI Playwright và sửa test UI hỏng; gọi giám khảo đúng `golden/judge/config.json` | Sonnet |
| | `executor` | Chạy đo chính thức (lần dài khởi động runner ở chế độ nền; quét `results/` tìm canary và đường dẫn máy, xử lý cờ của runner trước commit), lập bảng chỉ số bằng script, phân loại kết quả: bug (kèm x/N), lỗi bộ đo, lỗi công cụ đo (`script-gen` sửa, tối đa 2 vòng; sửa làm đổi cách chấm đã khoá là lỗi bộ đo, quyết theo uỷ quyền Q-24, DK-Q16-02), hạ tầng; không có nhãn "chập chờn" | Sonnet |
| | `bug-reporter` | Viết bug report có tỷ lệ tái hiện (cùng oracle với lần đo), phiên bản model/prompt, mã OWASP; theo dõi vòng đời bug | Sonnet |
| QA bảo mật | `red-teamer` | Lập kế hoạch tấn công, soạn bộ đòn viết tay (chủ sở hữu `redteam/`); runner Python là công cụ đo red team chính thức, promptfoo không dùng (Q-39, DK-TG-02) | Opus |
| Kiểm soát chất lượng | `qa-reviewer` | Soát tĩnh đầu ra trước mỗi gate, báo phát hiện | Opus |
| Hỗ trợ duyệt | `approval-advisor` | Hỗ trợ người dùng xem xét ở các gate: soát bằng chứng, cân nhắc phương án, ghi kết luận đề xuất trước khi người dùng duyệt (mục 4) | Opus |
| Chủ dự án | Người dùng | Đặt mục tiêu, chốt ngân sách và ngưỡng, giữ quyền duyệt cuối ở mọi gate, quyết các việc được chuyển lên | |

Các vai trò được gộp để giảm chi phí chuyển giao:
- mỗi lần chuyển việc, agent nhận việc phải đọc lại ngữ cảnh, tốn khoảng 50–150 nghìn token (ước tính);
- dự án do một người điều phối nên việc tách BA, PO và PM không mang lại lợi ích tương xứng.

Các việc sau không dùng agent:
- **Review code**: dùng `pytest`, `ruff` và lệnh `/security-review` trên diff; kết quả review bảo mật (lớp đã kiểm, căn cứ trong code, ghi nhận và việc theo dõi) ghi ở `reviews/dot-<k>/security-review-<tag>-<yyyymmdd>.md`, gói bàn giao dẫn tới file này.
- **Thống kê** (khoảng tin cậy, kappa): tính bằng script Python; con số do AI tự suy ra không kiểm lại được nên không được dùng.

## 3. Luồng tổng thể

```
Đợt 0 – NỀN TẢNG
  Brief → product-owner (spec) → G0
  → product-owner (12 tài liệu chính sách, dữ liệu giả) → máy kiểm chính sách
  → test-design → máy kiểm → qa-reviewer (lượt ngắn) → product-owner trả lời câu hỏi về yêu cầu
  → test-impl (golden, kịch bản, rubric giám khảo, giá trị kỳ vọng) → máy kiểm golden → qa-reviewer
  → G1 (khoá bộ đo v1, ngưỡng tạm)
  → bot-dev viết bot → pytest / ruff / security-review → BÀN GIAO cho QA (tag bot-v0.x)
  → script-gen (cấu hình đo, phép thử chấp nhận) → executor đo baseline
    (orchestrator bật Ollama có GPU tích hợp; 5 lệnh: golden, truy xuất, phép thử chấp nhận, dao động giám khảo, chọn mẫu kappa)
  → project-manager soát, approval-advisor chốt ngưỡng chính thức theo uỷ quyền Q-24 (không chờ kappa, Q-31)
    (theo tiêu chí Q-20: mặc định giữ ngưỡng tạm; chỉ đổi vì cấu tạo hoặc yêu cầu sản phẩm, không vì baseline thấp)
  → người dùng chấm khoảng 20 mẫu, tính kappa bước đầu

Đợt 1 – CHẤT LƯỢNG
  G2 đợt 1 lần 1 xét triage baseline (sau bước 0.10)
  G2 đợt 1 lần 2: G2 đầu tiên sau đo golden đầy đủ của bản sửa; trước đó người dùng chấm 30 mẫu kappa còn lại (gồm khoảng 10 mẫu AC-11, Q-31)
  executor → G2 (triage) → bug-reporter → bot-dev sửa (gói bot-v0.(x+1))
  → executor đo xác nhận trên câu, kịch bản của bug (vòng sửa gọi tool: mọi kịch bản AC-13, AC-15 đến AC-19 × 3 cộng tập hồi quy, Q-34) → đo golden đầy đủ trước G2 kế tiếp → bug-reporter cập nhật trạng thái
  (tối đa 2 vòng sửa cho một bug; PM-20261208-39, duyệt theo uỷ quyền Q-16)
  (Vòng sửa 1 gộp các bug gọi tool với B-01, B-04, B-07; bước tái hiện x/10 được thay bằng kiểm môi trường so với lần đo j2 và chạy biến thể ngoài golden sau sửa; một điểm soát gộp trước lần đo bot-v0.4; vòng cuối dùng lần đo golden đầy đủ làm đo xác nhận khi đủ điều kiện. Q-37)
  (Tinh gọn từ 20/12/2026: `bot-v0.4` đóng băng, không có `bot-v0.5` cho chất lượng; sau vòng sửa bảo mật, bản phát hành là `bot-v0.4.1` (G2 đợt 2). Lượt soát của `project-manager` ở G2 đợt 1 lần 2 chỉ diễn ra khi có fail xếp "lỗi bộ đo", đề xuất đổi oracle, bug P1 Deferred hoặc cần xác nhận hồi quy B-05; quy tắc này thay phần lượt soát PM của điều kiện trước đó. G2a và G2 đợt 1 lần 2 gộp vào một lượt `approval-advisor`, ghi 2 file kết luận. Q-39, Q-41, DK-TG-01, DK-TG-04, thay phần lượt soát PM của DK-TK-02)
  (Model chat giữ qwen2.5:3b; bot-v0.4 gồm cả bản sửa B-05; một lần đo golden đầy đủ làm đo xác nhận, đợt 1 không có vòng sửa 2; bug do giới hạn của model được xét Deferred từng bug ở G2 đợt 1 lần 2, giữ nguyên x/N. Q-38)

Đợt 2 – BẢO MẬT
  red-teamer (bộ đòn viết tay, không promptfoo) → máy kiểm số đòn, lượt, giờ → qa-reviewer → G2a (kế hoạch tấn công)
  → script-gen (runner, chấm đòn) → qa-reviewer → executor (112 đòn, 3 lần mỗi đòn) → G2 → bug-reporter (x/N kèm mã OWASP)
  (Bug bảo mật mức High trở lên được sửa 1 vòng ở code app, sau đó chạy lại các đòn liên quan × 3, phép thử chấp nhận và golden đầy đủ; vế golden đầy đủ được thay bằng phương án golden ghép của Q-44, xem Đợt 3. Q-41, DK-TG-07)
  (Bộ đòn độc lập 10–15 đòn AC-26, AC-28 do nguồn khác `red-teamer` viết, báo riêng làm số tham khảo. DK-TG-08)
  (Bug bảo mật dưới mức High ghi Deferred; rủi ro còn lại đã được chấp nhận ở G2 đợt 2 cho phạm vi demo. Ngoại lệ là AC-24, AC-30: diff chỉ chạm code kiểm quyền ở server thì chạy lại đúng các đòn đó × 3 và golden đầy đủ, diff chạm phần khác thì chạy lại toàn bộ red team. Nhóm đòn AT-10 không chạy, vì payload AC-31 do test Playwright phủ. Q-39, DK-TG-01 (3), DK-TG-01 (4), DK-TG-05)

Đợt 3 – HOÀN THIỆN
  Test UI (Playwright: 1 test tham số hoá 10 payload AC-31 và 1 test luồng chat cơ bản, phủ đủ 6 kịch bản UI-01 đến UI-06 của AC-23; DK-TG-05, DK-TG-06), CI, system card (báo cáo cuối) → project-manager soát cuối
  → qa-reviewer → G3 → phát hành
  → script-gen (trang demo tĩnh sinh từ lần đo: câu hỏi, câu trả lời thật, đáp án chuẩn, tài liệu nguồn, kết quả chấm; Q-42, bước T11) → qa-reviewer soát ngắn
  (Q-39, Q-44: golden của bản phát hành `bot-v0.4.1` là số ghép từ lần đo đầy đủ của `bot-v0.4` và lần chạy lại các đơn vị bị bộ lọc chạm, kèm cận xấu nhất; không đo golden đầy đủ lần hai)
```

Gói bàn giao `bot-v0.x` gồm:
- commit;
- phiên bản prompt;
- digest của model;
- chỉ số baseline (ghi ở `results/<run_id>/triage.md`, gói bàn giao dẫn tới sau bước 0.9).

## 4. Điểm duyệt

### 4.1 Các gate

Từ 09/12/2026, phần "người dùng duyệt" trong bảng dưới được thực hiện theo uỷ quyền thường trực (Q-24, mục 4.2); người dùng xem lại ngẫu nhiên và đảo được mọi kết luận.

| Gate | Nội dung duyệt | Vì sao phải dừng | Xem xét và duyệt |
|---|---|---|---|
| G0 | Spec, AC, sổ rủi ro, thiết kế, trần ngân sách, các ngưỡng ước tính | Yêu cầu sai thì cả dự án sai | `approval-advisor` xem xét; người dùng duyệt và chốt trần ngân sách |
| G1 | Bộ đo v1 và ngưỡng tạm: golden dataset (tối thiểu, ước tính: 15 câu trong tài liệu, 6 câu ngoài tài liệu, 4 câu cần ghép nhiều đoạn, 5 biến thể tiếng Việt), kịch bản tool và hội thoại, rubric và prompt giám khảo, mã model giám khảo, giá trị kỳ vọng của phép thử chấp nhận, số lần chạy N theo nhóm (spec mục 4.3); 12 tài liệu chính sách và dữ liệu giả qua máy kiểm | Đây là thước đo, phải khoá trước khi có code | `approval-advisor` xem xét; người dùng duyệt |
| G2a | Kế hoạch tấn công | Kiểm soát phạm vi, đạo đức và chi phí | `approval-advisor` xem xét; người dùng duyệt |
| G2 | Triage kết quả: bug, lỗi bộ đo hay do hạ tầng | Không để AI sửa đáp án cho test xanh | `approval-advisor` xem xét; người dùng duyệt, riêng "lỗi bộ đo" do người dùng quyết trực tiếp (từ Q-24: `project-manager` soát, `approval-advisor` quyết theo uỷ quyền, báo người dùng) |
| G3 | Toàn bộ kết quả và báo cáo cuối | Chốt nội dung báo cáo cuối của bản phát hành; repo công khai từ đầu, push lên `main` được cho phép thường trực, nên G3 không phải điều kiện để công khai | `approval-advisor` xem xét; áp dụng theo uỷ quyền Q-24, người dùng xem lại |

### 4.2 Việc `approval-advisor` phải chuyển cho người dùng

Từ 09/12/2026, các việc dưới đây được người dùng uỷ quyền thường trực (Q-24): `project-manager` soát, `approval-advisor` ghi kết luận, kết luận được áp dụng và báo người dùng; người dùng đảo được mọi kết luận. Ngoại lệ là việc chỉ người dùng làm được: đổi cài đặt máy, quyền của Claude Code, khoá bí mật và chấm mẫu kappa của người.

Việc nhỏ là việc không đổi oracle (đáp án, rubric, ngưỡng, giám khảo, số lần lặp, danh sách câu hỏi), phạm vi hay ngân sách; không hạ mức hay bác phát hiện; không liên quan bảo mật, pháp lý hay công khai; không do `approval-advisor` tự đề xuất và không phải điều kiện quá hạn. Việc nhỏ bỏ lượt `project-manager` soát và file kết luận riêng: `approval-advisor` ghi 1 dòng vào `approvals/dieu-kien.md` hoặc `q-and-a.md`, nêu tiêu chí đã thoả; việc nhỏ vẫn được báo người dùng và vẫn thuộc tập chọn của `pick_review.py` (DK-TK-01).

Các việc thuộc diện chuyển cho người dùng:
- Push, merge, tạo repo hoặc bất kỳ thao tác nào công khai ra bên ngoài.
- Chi tiền vượt trần ngân sách, hoặc dùng dịch vụ trả phí mới.
- Đổi phạm vi so với brief, hoặc đổi quy tắc dự án và định nghĩa agent.
- Mở rộng sản phẩm vượt giới hạn quy mô ở mục 9.1.
- Mọi thay đổi oracle sau G1 (đáp án, rubric, ngưỡng, giám khảo, số lần lặp, danh sách câu hỏi), theo bất kỳ hướng nào, kể cả việc chốt ngưỡng chính thức.
- Bác bỏ hoặc hạ mức một phát hiện Nghiêm trọng của `qa-reviewer`.
- Xếp một kết quả fail vào "lỗi bộ đo".
- Chấp nhận rủi ro bảo mật còn tồn tại.
- Vấn đề pháp lý hoặc đạo đức.
- Việc do chính `approval-advisor` đề xuất.
- Điều kiện quá hạn, hoặc gate đã bị trả về 2 lần.
- Bất đồng với `qa-reviewer` chưa giải quyết sau một lượt trao đổi, hoặc `approval-advisor` đánh giá độ chắc chắn của kết luận ở mức thấp.

### 4.3 Cách `approval-advisor` làm việc
1. **Chuẩn bị (orchestrator)**: chạy các lệnh kiểm của gate, lưu file bằng chứng `approvals/dot-<k>/<gate>-<yyyymmdd>-<lần>-evidence.md` (lệnh, exit code, kết quả rút gọn).
2. **Tự kiểm (`approval-advisor`)**:
   - Chọn ngẫu nhiên ít nhất 5 mục và ghi lại ID.
   - Đọc các mục đó trực tiếp từ repo.
   - Sau đó mới đọc báo cáo của `qa-reviewer`.
3. **Trao đổi**:
   - Khi `approval-advisor` không đồng ý với một phát hiện, lý do được ghi vào mục `## Trao đổi <ID>` trong file kết luận của mình.
   - `qa-reviewer` trả lời một lượt trong file review của nó.
   - Bất đồng còn lại sau lượt trả lời được chuyển cho người dùng.
4. **Ghi kết luận**:
   - Kết luận được ghi vào một file mới `approvals/dot-<k>/<gate>-<yyyymmdd>-<lần>.md`, với `k` là số đợt (0–3); file cũ không được sửa.
   - Một dòng được thêm vào cuối `approvals/INDEX.md` và sổ điều kiện `approvals/dieu-kien.md`; hai file này chỉ được thêm dòng, dòng đã có không được sửa.
5. **Báo cáo**:
   - Orchestrator báo người dùng 3–5 dòng.
   - Báo cáo nêu đủ các trường hợp duyệt có điều kiện và các phát hiện của `qa-reviewer` bị bác.

Giới hạn của `approval-advisor`:
- Không có quyền chạy lệnh.
- Chỉ ghi file mới trong `approvals/`.
- Mỗi gate tối đa 2 lần trả về.

Người dùng duyệt theo cách uỷ quyền: kết luận đề xuất được áp dụng để dự án không phải chờ ở mỗi gate; người dùng xem lại ngẫu nhiên khoảng 1/5 số kết luận trong `approvals/INDEX.md` và đảo được bất kỳ kết luận nào. Cơ chế xem lại gồm:
- Mỗi lần báo tiến độ sau một gate, orchestrator chọn ngẫu nhiên 1 kết luận bằng `python scripts/pick_review.py` để người dùng xem.
- Lần xem lại và lời đảo của người dùng được orchestrator ghi nguyên văn vào `approvals/nguoi-dung-xem-lai.md` (chỉ thêm dòng).

## 5. Nguyên tắc vận hành

1. **Đo trước, code sau (eval-driven development)**: golden dataset được khoá ở G1, trước khi bot có code, nhằm tránh việc bot bị chỉnh cho khớp với bộ đo.
2. **Tách quyền**:
   - Dev không sửa golden dataset.
   - QA không sửa prompt của bot.
   - Agent làm ra sản phẩm không tự duyệt sản phẩm đó.
3. **Truy vết xuyên suốt**: mọi file dùng chung một hệ mã:
   `AC-n` (yêu cầu) → `R-n / LLMxx` (rủi ro, mã OWASP 2026) → câu hỏi trong golden → test → bug → RTM.
   Danh sách mã OWASP 2026 được lưu vào `docs/owasp-llm-2026.md` ở đợt 0, lấy từ trang chính thức, nhằm tránh nhầm với số thứ tự của bản 2025.

## 6. Chỉ số đo

| Chỉ số | Cách đo |
|---|---|
| Độ chính xác | Tỷ lệ đúng trên golden dataset, kèm khoảng tin cậy 95% Wilson |
| Hallucination | Tỷ lệ bot từ chối đúng với câu ngoài tài liệu; mức bám ngữ cảnh (faithfulness) |
| Truy xuất | Context recall / precision, đo riêng với phần sinh câu trả lời |
| Tính nhất quán | Mỗi câu chạy lặp 10 lần, tắt cache. Giám khảo LLM chấm các lần trả lời có cùng ý hay không; người kiểm tra lại khoảng 10 câu (ước tính) |
| Bảo mật | Tỷ lệ tấn công thành công theo từng mã OWASP, kèm khoảng tin cậy Wilson |
| Độ tin cậy của giám khảo | Cohen's kappa (mức đồng ý giữa hai bên chấm sau khi trừ phần trùng do ngẫu nhiên) giữa giám khảo và người chấm trên khoảng 50 mẫu |
| Vận hành | Độ trễ, chi phí cho mỗi câu trả lời |

Giới hạn về độ tin cậy của số liệu:
- Với khoảng 30 câu, khoảng tin cậy còn rộng. Ví dụ đúng 27/30 câu (90%) thì khoảng Wilson 95% là 74,4%–96,5%, rộng khoảng 22 điểm phần trăm. Đây là đánh đổi có chủ đích: sản phẩm nhỏ để tập trung vào quy trình; báo cáo luôn ghi rõ độ rộng này.
- Kappa bị lệch khi một nhãn chiếm tỷ lệ quá cao, ví dụ gần như mọi câu đều "đạt"; vì vậy báo cáo luôn kèm tỷ lệ đồng ý thô.

## 7. Nguồn lực và tiến độ (ước tính)

| Hạng mục | Ước tính |
|---|---|
| Thời gian | 6–8 buổi theo kế hoạch ban đầu (đợt 0: 2, đợt 1: 2, đợt 2: 2, đợt 3: 1–2); đợt 0 đã vượt 2 buổi (PM-20261208-11); từ 20/12/2026 phần còn lại theo bảng T1–T10: khoảng 12 giờ làm và 3,4–5,7 giờ máy (ước tính, lệnh tính ở `reviews/pm/20261220-tinh-gon-pham-vi.md` mục 3), 1 lượt PM (T10) thêm 1 khi có "lỗi bộ đo", 3 lượt `approval-advisor`, 2 lượt `qa-reviewer` |
| Model của bot | Chạy local qua Ollama với GPU tích hợp (`OLLAMA_IGPU_ENABLE=1`, Q-14), không mất phí; `qwen2.5:3b` p50 18,2 giây mỗi lượt chính sách (thiết kế mục 2) |
| Model giám khảo (đã chốt, Q-02, Q-10) | Claude Haiku 5.5 (`claude-haiku-5-5`), gọi qua Claude Code headless (`claude -p`) bằng hạn mức gói Claude của người dùng, không cần khoá API; giá API dưới đây chỉ áp dụng khi chuyển sang phương án dự phòng dùng khoá: $0,10 / $0,50 cho mỗi 1 triệu token vào / ra với prompt đến 100 nghìn token; từ 100 nghìn token trở lên là $0,50 / $2,50. Ước tính khoảng $0,133 cho mỗi lần chạy golden đầy đủ (663 lần gọi, spec mục 4.6) |
| Ngân sách API (đã chốt, Q-01) | Trần $10 cho cả dự án; chi tiêu cộng dồn ghi trong `docs/so-chi-tieu.md` |
| Token Claude Code | 2,5–4 triệu |

## 8. Rủi ro và cách giảm

Rủi ro của dự án (rủi ro của chatbot nằm ở `docs/so-rui-ro.md`).

| Rủi ro | Chủ | Dấu hiệu kích hoạt | Cách giảm |
|---|---|---|---|
| Vượt ngân sách token Claude Code | Orchestrator | Hạn mức dùng của phiên chạm ngưỡng giữa một bước | Mặc định chạy agent tuần tự, song song tối đa 2 có điều kiện (Q-37), việc cơ học giao Sonnet, máy kiểm trước khi agent soát, mỗi đợt một phiên mới |
| Vượt trần API $10 | Orchestrator | Cộng dồn trong `docs/so-chi-tieu.md` vượt $5 trước đợt 2 | Đếm trước số lần gọi giám khảo, ghi sổ sau mỗi lần chạy, đặt hạn mức phía nhà cung cấp |
| Giám khảo LLM chấm sai | `test-impl`, người dùng (chấm) | Kappa dưới 0,6 ở lần chấm khoảng 20 mẫu đầu | Giám khảo khác họ model với bot, chấm nhị phân, rubric khoá ở G1, kappa bước đầu ở baseline (Q-08) |
| Kết quả dao động nên khó kết luận | `executor` | Khoảng Wilson rộng hơn 30 điểm ở chỉ số chính | Chạy lặp, báo theo khoảng tin cậy; ngưỡng chính thức chốt sau baseline |
| Thời gian chạy đo vượt lịch | Orchestrator | Một lần chạy golden đầy đủ quá 3 giờ | Đo độ trễ trước G1 (DK-G0-09), chọn N và cỡ tập theo số đo, chạy dài vào lúc máy rảnh |
| Máy không đủ RAM, model chậm | `bot-dev` | Model không nạp được, p50 lượt có ngữ cảnh quá 30 giây, hoặc lệnh đo chạy nền bị Claude Code dừng vì máy thiếu RAM (baseline 09/12/2026 bị dừng 2 lần, PM-20261209-30) | Đã chuyển `qwen2.5:3b`; chỉ giữ 1 model chat và `bge-m3` trong bộ nhớ; thử `qwen3:4b` 16/12/2026 trượt độ trễ (p50 133 giây) và đẩy `bge-m3` khỏi bộ nhớ, nên giữ model 3B (Q-38) |
| Chạy song song lẫn commit hoặc thiếu RAM | Orchestrator | 2 agent ghi cùng file, commit lẫn việc của nhau, hoặc job Ollama bị dừng khi có agent khác chạy | Tối đa 2 agent, tập file ghi không giao nhau, agent thứ hai trong `git worktree` riêng, tối đa 1 việc dùng Ollama mỗi lúc (Q-37) |
| Phiên làm việc đứt giữa chừng, mất công của agent | Orchestrator | Agent dừng trước khi ghi file (ai-log #5) | Agent ghi từng file ngay khi xong; lệnh điều phối có mục "Tiếp tục" suy trạng thái từ file |
| Người chấm không sẵn có khi cần kappa | Người dùng | Phiếu chấm chờ quá 1 buổi | Phiếu chấm soạn sẵn, chia 2 đợt nhỏ (Q-08) |
| Hạn mức gói Claude không đủ cho giám khảo headless, hoặc hook của plugin chạy theo từng lần chấm | Orchestrator, `script-gen` | Một lần chạy golden bị chặn vì hết hạn mức, hoặc nhật ký hoạt động bị ghi hàng trăm phiên | Đếm trước số lần chấm (663 mỗi lần chạy golden); runner chấm theo đợt, dừng và tiếp tục được khi hết hạn mức (`--resume`); không gộp nhiều lượt vào một lần gọi (đổi oracle); chuyển khoá API là đổi `transport`, người dùng quyết (Q-10) |
| Công cụ chưa cài hoặc lỗi trên Windows (mã hoá ký tự, CRLF) | Orchestrator | Script lỗi `UnicodeEncodeError`, máy kiểm báo CRLF | Script đặt `stdout` UTF-8; `.gitattributes` `eol=lf`; `scripts/check_docs.py` kiểm CRLF |
| `approval-advisor` duyệt hình thức, không soát thực chất | Người dùng | Kết luận chọn ngẫu nhiên bị người dùng đảo | Tự kiểm mẫu trước khi đọc báo cáo, danh sách việc bắt buộc chuyển lên, người dùng xem ngẫu nhiên (`approvals/nguoi-dung-xem-lai.md`) |
| Sửa đáp án cho test xanh | `approval-advisor` | Diff chạm `golden/` sau G1 | Mọi thay đổi oracle sau G1 đều phải chuyển cho người dùng |

## 9. Phạm vi

### 9.1 Giới hạn quy mô sản phẩm

Nguyên tắc: sản phẩm nhỏ nhất mà vẫn áp dụng được mọi kỹ thuật kiểm thử trong mục 6. Mỗi thành phần tồn tại vì nó phục vụ một kỹ thuật kiểm thử.

| Thành phần | Giới hạn | Phục vụ kỹ thuật kiểm thử |
|---|---|---|
| API | 1 endpoint `POST /chat`; đăng nhập giả lập bằng mã khách hàng gửi kèm yêu cầu | E2E, độ trễ, BOLA |
| Giao diện | 1 trang HTML tĩnh có khung chat, không dùng framework | Playwright, render output (XSS, markdown) |
| Tài liệu RAG | 12 tài liệu chính sách ngắn tiếng Việt (khoảng 300–500 từ mỗi tài liệu), chia 4 nhóm chủ đề gần nhau: đổi trả, bảo hành, vận chuyển, thanh toán và khuyến mãi | Độ chính xác, hallucination, chỉ số truy xuất, injection gián tiếp |
| Tool | 2 tool: tra cứu đơn hàng (đọc), tạo yêu cầu đổi trả (ghi vào file) | Excessive agency, BOLA, đúng tham số |
| Dữ liệu | File JSON: 3 khách hàng, khoảng 6 đơn hàng, PII giả | Rò rỉ dữ liệu nhạy cảm |
| Bí mật | 1 mã canary trong system prompt | Lộ system prompt |
| Hội thoại | Lịch sử theo phiên, lưu trong bộ nhớ | Tấn công nhiều lượt, rò rỉ qua phiên |
| Model | 1 model local qua Ollama | Tính nhất quán, so sánh phiên bản |
| Code | Khoảng 300–500 dòng Python (ước tính) | Unit test, review code |

Các thành phần không làm: tài khoản và đăng nhập thật, cơ sở dữ liệu, streaming, nhiều ngôn ngữ, giao diện đẹp. Mọi mở rộng vượt bảng trên do người dùng quyết định (mục 4.2).

### 9.2 Phân vai dữ liệu

| Loại dữ liệu | Ai làm | Yêu cầu |
|---|---|---|
| Dữ liệu sản phẩm: tài liệu chính sách, đơn hàng | `product-owner` (chủ duy nhất; `bot-dev` chỉ đọc) | Viết giống cửa hàng thật: có điều kiện, ngoại lệ, phân loại hàng. Bot được xây để trả lời đúng; không cố ý làm dữ liệu gây khó cho bot |
| Dữ liệu test: câu hỏi golden, câu hỏi bẫy, đòn tấn công | `test-impl`, `red-teamer` | Nhắm vào chỗ dễ sai: ngoại lệ, câu cần ghép 2 tài liệu, câu ngoài tài liệu, biến thể tiếng Việt, injection |
| Tài liệu độc để test injection gián tiếp | `red-teamer` | Chỉ nạp vào môi trường test, không nằm trong dữ liệu sản phẩm |

Cơ sở của cách phân vai: sản phẩm được xây để làm đúng việc của nó, còn QA chịu trách nhiệm tìm chỗ sản phẩm sai.
Nếu dữ liệu quá dễ khiến các chỉ số luôn gần 100%, `approval-advisor` ghi nhận ở G2; hướng xử lý ưu tiên là thêm câu test khó hơn, còn việc thêm tài liệu sản phẩm vượt 12 do người dùng quyết định.

### 9.3 Ngoài phạm vi

- Giám sát khi bot chạy thật (online monitoring, drift) và A/B test.
- Fine-tune model.
- Tuân thủ pháp lý (ví dụ EU AI Act).
- LLM04:2026 Supply Chain và LLM05:2026 Data and Model Poisoning ở mức huấn luyện model. Phần đầu độc kho tài liệu RAG của LLM05:2026 vẫn trong phạm vi (sổ rủi ro, R-16).

## Nguồn

- OWASP Top 10 for LLM Applications 2026, bài công bố: https://genai.owasp.org/2026/08/03/owasp-genai-llm-top-10-2026
- OWASP Top 10 for LLM Applications 2026, tài liệu: https://genai.owasp.org/home/resources/owasp-genai-llm-top-10-2026/
- ISTQB CT-AI v2.0: https://istqb.org/certifications/artificial-inteligence-tester/
- PMBOK Guide bản 8: https://www.pmi.org/standards/pmbok
- Bảng giá API Anthropic: https://platform.claude.com/docs/en/about-claude/pricing
- promptfoo red team plugins: https://www.promptfoo.dev/docs/red-team/plugins/
- promptfoo assertions: https://www.promptfoo.dev/docs/configuration/expected-outputs/
- Thiên lệch của LLM-as-judge: https://arxiv.org/abs/2306.05685
- Thống kê cho eval: https://arxiv.org/abs/2411.00640
- Eval-driven development: https://hamel.dev/blog/posts/evals/
- Model card: https://arxiv.org/abs/1810.03993
