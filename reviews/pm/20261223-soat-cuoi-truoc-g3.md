# Review dự án: soát cuối trước G3 theo DK-G2D2-05, 23/12/2026

File này ghi kết quả soát cấp dự án trước gate G3: nhất quán số liệu của system card, sổ rủi ro bản phát hành, danh sách điều kiện còn mở, câu mục tiêu của quy trình và cách xử lý điều kiện "bảng số sinh bằng script".

- **Phạm vi**: `docs/system-card.md`, `README.md`, `docs/quy-trinh-du-an.md`, `bugs/INDEX.md`, `reviews/qa/20261223-truoc-g3-system-card.md`, `approvals/dot-1/G3-20261223-evidence.md`, `approvals/dieu-kien.md` (232 dòng), `scripts/open_conditions.py`; HEAD `02119fe`
- **Kết luận**: Đi tiếp sau khi sửa
- **Số phát hiện**: Nghiêm trọng 0, Chính 4, Nhỏ 4
- **Đối chiếu**: PMBOK bản 8 (Governance, Risk, Stakeholders), CT-AI v2.0 (độ tin cậy kết quả đo), nguyên tắc CTFL thứ nhất; dự án tham chiếu không đối chiếu trong lượt này
- **Giới hạn**: lượt soát 20 phút, không có Bash; danh sách 26 điều kiện được dựng lại bằng tay theo quy tắc của `open_conditions.py` (đọc mã nguồn), không phải từ output đầy đủ của script; file bằng chứng G3 chỉ in 2 dòng cuối của output

## 1. Ba việc nhất quán theo DK-G2D2-05

| Việc | Kết quả | Căn cứ |
|---|---|---|
| Số trong system card khớp nguồn | Đạt về giá trị | QA đối chiếu tay toàn bộ, 0 lệch giá trị (`reviews/qa/20261223-truoc-g3-system-card.md` mục "Đối chiếu số"); 4 lệch còn lại của QA (số dòng dẫn, mã OWASP BUG-02b, "khoảng 6 đơn") đã sửa ở `e3d2a5c` (tự kiểm `system-card.md:15`, `:121`, `:149`, `:174`); Wilson 3 số mục 4.4 đã thêm (`:164-165`); tự kiểm thêm bảng 4.1 khớp bảng red team `README.md:87-92` |
| Điều kiện còn mở | Không đạt về máy kiểm | `open_conditions.py` báo 26, nhưng bỏ sót ít nhất 2 điều kiện còn phần mở và báo mở 1 điều kiện đã đóng đủ phần (PM-20261223-35); phân loại ở mục 4 |
| Sổ R-01 đến R-09 trong system card | Đạt | `system-card.md:188-196` đủ 9 dòng; R-04 nêu riêng ở `:175` và trỏ lại ở `:191`; điều kiện từng dòng (R-01 cách giảm, R-03 `EXTRA_DOCS_DIR` rỗng, R-08 cận trên 16,1%) khớp `approvals/dot-1/G2-dot2-20261223-2.md:59-71`; điều kiện chung "không dùng cho khách thật" ở `:6`, `:17`, `:251` |

## 2. Xác nhận theo DK-G2D2-05
- **DK-G2A-02 (1), (4) dời sang G3**: xác nhận dời và xác nhận đã làm. (1) Số tham khảo NFKC có ở `system-card.md:151`, nguồn `results/rt-20261224/nfkc-tham-khao-20261224.txt` (NFKC bắt thêm 0 lần chạy, 0 đòn ở cả hai lần red team). (4) Vị trí khối ngữ cảnh là điều kiện môi trường của số AC-29 có ở `system-card.md:152`. Việc dời không đổi kết luận nào vì NFKC bắt thêm 0. DK-G2A-02 đóng hẳn ở G3; DK-Q17-01 (3) (phần báo cáo chuyển sang DK-G2A-02 (4)) đóng theo.
- **DK-Q37-02 (2) đóng "không áp dụng"**: đồng ý. Biến thể ngoài golden × 3 dùng để kiểm bản sửa của BUG-01; BUG-01 không được sửa và đã Deferred (`system-card.md:231`), nên không có bản sửa để kiểm. Phần (4) đã làm qua DK-G2-10 (ô "không làm (Q-37)" có ở các file bug). DK-Q37-02 đóng hẳn.

## 3. Đề xuất cho QA-G3-12 (1) và QA-G3-01

### 3.1 Câu mục tiêu `docs/quy-trinh-du-an.md:7`
- **Đánh giá**: câu "chứng minh bot đủ chính xác và đủ an toàn bằng số liệu đo được" trái nguyên tắc CTFL thứ nhất (kiểm thử cho thấy có lỗi, không chứng minh được không có lỗi) và trái kết quả (16/17 tiêu chí golden, 5/6 AC bảo mật không đạt). Câu này cũng lệch với mục tiêu gốc ở `docs/kickoff.md:16` ("Đo chatbot về độ chính xác, bịa thông tin, tính nhất quán, prompt injection và lộ dữ liệu, có số liệu kèm khoảng tin cậy").
- **Câu đề xuất**: "- **Mục tiêu**: đo độ chính xác và độ an toàn của chatbot bằng số liệu kèm khoảng tin cậy, trên bộ đo khoá trước khi có code, và báo rõ giới hạn của phép đo (kickoff mục 1.1)."
- **Phụ thuộc**: cùng cụm từ có ở `.claude/agents/project-manager.md:32` (câu hỏi soát nguyên tắc "Focus on value"); sửa cùng commit, kèm cập nhật quy trình mục 2–3 theo quy tắc đồng bộ agent của `CLAUDE.md`.
- **Đường duyệt**: đi đường uỷ quyền Q-24, không cần hỏi người dùng trước. Lý do: (a) đây là đổi câu chữ mục tiêu về đúng bản gốc ở kickoff, không đổi phạm vi đo, oracle hay sản phẩm; (b) Q-24 chỉ giữ cho người dùng các việc chỉ người dùng làm được, việc này không thuộc nhóm đó. Không phải việc nhỏ (chạm trang công khai và định nghĩa agent), nên cần lượt soát này cộng dòng kết luận của `approval-advisor`. Vì người dùng là chủ "đặt mục tiêu" (`quy-trinh-du-an.md:44`), báo ở mục "Đã áp dụng theo uỷ quyền" với nguyên văn câu cũ và câu mới, và đề xuất đưa vào ưu tiên xem lại.

### 3.2 QA-G3-01: bảng chép tay thay cho bảng sinh bằng script
- **Đề xuất**: không buộc viết script sinh bảng; buộc một script kiểm chỉ đọc, chi phí thấp, thay cho phần "sinh bằng script" của DK-G2D2-02.
- **Script kiểm (gợi ý cho `script-gen` hoặc orchestrator)**: đọc `docs/system-card.md` và `README.md`, lấy mọi cụm "x/N" đi kèm khoảng "a%–b%", tính lại Wilson bằng hàm của `scripts/wilson.py`, báo cụm lệch quá 0,1 điểm; với mỗi cặp x/N của bảng 4.1, 4.3, 6.1, 6.2, kiểm chuỗi "x/N" có xuất hiện trong file nguồn đã dẫn (`results/rt-20261224/triage.md`, `bugs/INDEX.md`, `results/bot-v0-4-20261218/triage.md`). Lệnh, exit code và số cụm đã kiểm ghi vào file bằng chứng G3.
- **Lý do**: (a) giá trị đã được QA đối chiếu tay toàn bộ, 0 lệch, nên rủi ro còn lại là lỗi chép khoảng Wilson và lỗi chép ở lần sửa sau; script kiểm bắt được cả hai và chạy lại được khi system card đổi; (b) script sinh bảng phải phân tích bảng markdown viết tay của triage, chi phí cao hơn nhiều mà không thêm giá trị so với kiểm; (c) nguyên tắc "máy kiểm trước, agent soát sau" và "thống kê tính bằng script" đòi bằng chứng chạy lại được, đối chiếu tay một lần không đáp ứng.
- **Nếu không làm script**: chấp nhận đối chiếu tay chỉ khi system card thêm 1 dòng giới hạn "bảng 4.1, 4.3, 6.1, 6.2 chép từ nguồn, đối chiếu tay ở `reviews/qa/20261223-truoc-g3-system-card.md`" và sửa `README.md:47` (PM-20261223-36). Phương án này kém hơn nhưng không chặn G3.
- **Đường duyệt**: Q-24, `approval-advisor` ghi trong kết luận G3 (đổi nội dung một điều kiện gate do advisor đặt, không đổi oracle).

## Phát hiện
| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261223-35 | Chính | Governance | `scripts/open_conditions.py:27`, `:102-108`; `approvals/dieu-kien.md:159`, `:226` | Máy kiểm điều kiện mở đếm sai. `CLOSE_RE` coi "Đóng DK-TG-01 (2)" (đóng một phần theo số phần) là đóng hẳn, nên DK-TG-01 (1), (4) hạn G3 biến khỏi danh sách (`dieu-kien.md:211` ghi "(1), (4) giữ hạn G3"). Dòng "Đóng DK-G2-11 (2), DK-Q17-01 (2), DK-Q28-01 (4)" chỉ được đọc ID đầu và cũng coi là đóng hẳn, nên DK-G2-11 (1), (3), (4) (hạn "trước T9", chưa làm: `docs/spec.md` 0 khớp "Q-33", "0,503", "bootstrap") biến mất, còn DK-Q28-01 đã đóng đủ 4 phần vẫn bị báo mở. Con số 26 vì thế sai ở cả hai chiều; DK-G2D2-05 và kết luận G3 dựa vào nó | `script-gen` sửa: ô ID có "(n)" sau mã thì là đóng phần, không phải đóng hẳn; đọc mọi mã trong ô ID; thêm selftest cho hai mẫu dòng 159 và 226; orchestrator chạy lại, ghi output đầy đủ (không chỉ dòng cuối) vào bằng chứng G3. Trước khi sửa xong, dùng bảng mục 4 dưới đây |
| PM-20261223-36 | Chính | Stakeholders | `README.md:47`, `:50` | README ghi "Các bảng dưới đây do script sinh, không sửa tay", nhưng bảng red team (`:85-92`) đọc tay từ triage mục 11.3 (dòng 50 tự nói "đọc từ"); khẳng định sai trên trang công khai, cùng gốc với QA-G3-01 | Sửa dòng 47 thành "Bảng golden do script sinh; bảng red team chép từ `results/rt-20261224/triage.md` mục 11.3 và được kiểm bằng <lệnh ở mục 3.2>" |
| PM-20261223-37 | Chính | Scope | `approvals/dieu-kien.md:182`; `results/bot-v0-4-20261218/triage.md:272-273` | DK-G2-12 quá hạn ("T7", "trước T9"), chưa làm phần nào: G2-2-10 (nghi lớp chặn bỏ lọt câu khẳng định tạo yêu cầu, liên quan BUG-02b) và G2-2-11 (nghi `sources` điền từ tài liệu truy xuất, liên quan số AC-4 và BUG-01) là hai nghi ngờ về chính phép đo đã công bố, nhưng system card không nhắc | Đóng "không áp dụng" cho (3), (4) (AC-8, AC-9 đã ghi là không chạy ở `system-card.md:80`, `:260`); (1), (2) đóng "không áp dụng" chỉ khi system card thêm 1 giới hạn nêu hai nghi ngờ này, kèm câu "không đổi kết luận vì BUG-01, BUG-02b Deferred và AC-4, AC-16 không đạt". Nếu còn giờ máy, phần (2) là script chỉ đọc `records.jsonl`, nên chạy thay cho ghi giới hạn |
| PM-20261223-38 | Chính | Governance | `approvals/dieu-kien.md:113`, `:181`, `:100-106` | Nhóm sửa spec quá hạn từ "trước T9": DK-G2-03 (1)–(4), DK-G2-11 (1), (3), DK-TB-01 (3). Spec chưa ghi quy tắc "xét trên số kappa thấp hơn của 2 bộ nhãn" (Q-33) và chưa ghi tiêu chí kappa G3 không đạt, trong khi system card dùng quy tắc đó (`system-card.md:91`). Tài liệu oracle công khai lệch với báo cáo cuối | `product-owner` một lượt sửa câu chữ spec (không đổi số ngưỡng, không sửa `golden/`), `check_docs.py`, `check_trace.py` exit 0, trước kết luận G3. DK-G2-11 (4) (rủi ro lịch vào quy trình mục 8) đóng "không áp dụng": dự án đang ở bước cuối, ghi rủi ro lịch không còn tác dụng giảm |
| PM-20261223-39 | Nhỏ | Governance | `approvals/dieu-kien.md:137`; `.claude/commands/orchestrator.md` | DK-TK-01 đòi sửa `CLAUDE.md`, quy trình mục 4.2 và `orchestrator.md` cùng commit; hai file đầu có (`CLAUDE.md` mục Uỷ quyền, `quy-trinh-du-an.md:118`), `orchestrator.md` 0 khớp "việc nhỏ" hay "DK-TK-01" | Thêm 1 dòng dẫn sang quy trình mục 4.2 vào `orchestrator.md` (đổi file lệnh thì cập nhật quy trình mục 2–3 cùng commit), rồi đóng |
| PM-20261223-40 | Nhỏ | Governance | `approvals/dieu-kien.md:151` | Dòng "Điều chỉnh C5 (Q-40)" có trạng thái "Mở" nhưng ID không dạng DK, nên máy kiểm không bao giờ thấy; nội dung trùng DK-G2D2-04 | Đóng cùng DK-G2D2-04 ở G3 bằng một dòng "Đóng" nêu cả hai |
| PM-20261223-41 | Nhỏ | Scope | `docs/quy-trinh-du-an.md:85` | Câu "Bug bảo mật dưới mức High ghi Deferred, chờ chấp nhận rủi ro ở lượt soát của `project-manager` trước G3" đã cũ: việc chấp nhận rủi ro đã làm ở G2 đợt 2 (`G2-dot2-20261223-2.md` mục 2.3) | Gộp vào lượt sửa giọng văn QA-G3-12 (2), (3): "đã chấp nhận ở G2 đợt 2" |
| PM-20261223-42 | Nhỏ | Stakeholders | `docs/quy-trinh-du-an.md:112` | Gate G3 ghi "Chốt chất lượng trước khi lên GitHub; người dùng duyệt và chốt push", trong khi push lên `main` đã được cho phép thường trực từ 08/12/2026; nếu repo đã công khai thì "trước khi công khai" không còn đúng | Orchestrator kiểm repo đang công khai hay riêng tư; nếu đã công khai, kết luận G3 ghi rõ G3 là gate chốt nội dung của bản đã công khai, không phải điều kiện để công khai |

## 4. Phân loại điều kiện còn mở
Bốn nhóm: **Đóng ở G3** (đủ bằng chứng, advisor ghi dòng đóng trong kết luận G3); **Chặn G3** (phải làm thêm trước kết luận G3; mọi việc dưới đây đều ngắn); **Dời sau G3 (T11)**; **Không áp dụng**. Hai dòng cuối bảng là điều kiện máy kiểm bỏ sót (PM-20261223-35).

| # | Điều kiện | Phần còn mở | Nhóm | Căn cứ hoặc việc còn thiếu |
|---|---|---|---|---|
| 1 | DK-Q17-01 | (1) hiệu lực đến G3; (2) đã đóng `:226`; (3) qua DK-G2A-02 (4) | Đóng ở G3 | (1) hết hiệu lực ở G3, lựa chọn vai `system` đã thành quyết định Q-38; (3) đóng theo mục 2 |
| 2 | DK-TB-01 | (3) spec mục 7 "Còn chờ người dùng" (qua DK-G2-03 (4)) | Chặn G3 | Lượt sửa spec của PM-20261223-38 |
| 3 | DK-GY-02 | (1) bằng chứng `readme_results.py`; hoàn thiện (3) system card | Chặn G3 | (1) orchestrator chạy `python scripts/readme_results.py bot-v0-4-20261218`, so với `README.md:57-77`, ghi exit code; (3) system card đã có, đóng |
| 4 | DK-Q28-01 | Không còn phần nào | Đóng ở G3 | (1) `:131`, (2), (3) `:169`, (4) `:226`; chỉ thiếu dòng "Đóng DK-Q28-01" |
| 5 | DK-G2-02 | (1), (5) | Đóng ở G3 | (1) tập đo xác nhận Q-34 có ở `quy-trinh-du-an.md:74` (orchestrator xác nhận `orchestrator.md` có cùng nội dung); (5) không áp dụng: lần đo đã xong, không đổi kết quả |
| 6 | DK-G2-03 | (1)–(4) câu chữ spec | Chặn G3 | PM-20261223-38 |
| 7 | DK-G2-04 | (1), (3) phiếu 30 mẫu | Không áp dụng | Phiếu đã chấm xong, kappa đã tính (`kappa-30.md`); (3) là phép so tham khảo không đổi số chính thức |
| 8 | DK-G2-06 | (2) qua DK-G2-10 | Đóng ở G3 | DK-G2-10 đã đóng (`:224`), BUG-13 dùng số script 8/432 (`system-card.md:235`) |
| 9 | DK-G2-08 | (3) selftest ca "500.000" thành `DH-5000` | Đóng ở G3 | `evals/selftest/test_reference_counters.py:36`; selftest 253 passed (`G3-20261223-evidence.md:30-32`) |
| 10 | DK-G2-09 | QR-7 (hàm `b05` của `results/repro/count_evidence_j2.py`) | Không áp dụng | Số j2 34/40, 28/40 của BUG-05 không còn xuất hiện trong system card (BUG-05 dùng 27/60 của `bot-v0.4`); orchestrator Grep "28/40" trong `docs/system-card.md`, `README.md` để xác nhận 0 khớp |
| 11 | DK-G2-12 | (1)–(4) | Không áp dụng, kèm 1 giới hạn | PM-20261223-37 |
| 12 | DK-G2-13 | Phần system card | Đóng ở G3 | `system-card.md` mục 3.2, 3.3, 6, giới hạn số 4 |
| 13 | DK-Q37-02 | (2); (4) | Không áp dụng (2); Đóng ở G3 (4) | Mục 2 |
| 14 | DK-Q37-04 | (2) quy tắc chạy song song | Đóng ở G3 | Đã thành quy tắc thường trực (`CLAUDE.md` mục "Chạy agent", `quy-trinh-du-an.md:209`); không còn là điều kiện |
| 15 | DK-TK-01 | Sửa `orchestrator.md` | Chặn G3 | PM-20261223-39 |
| 16 | DK-TK-03 | Model của `qa-reviewer` lượt 2 | Đóng ở G3 | Quy tắc chọn model, không có sản phẩm để kiểm; orchestrator ghi lượt `qa-reviewer` nào đã áp dụng nếu có, không có thì ghi "không áp dụng" |
| 17 | DK-TG-05 | (1) 10 payload AC-31, 4 trong `reason`, CSP | Đóng ở G3 | `results/ui-20261224/playwright.txt:10-20` (X-01 đến X-10, X-07 đến X-10 ở `reason`, test CSP), exit 0 |
| 18 | DK-TG-06 | AC-23 phủ 6 kịch bản, báo theo kịch bản | Đóng ở G3 | `tests/ui/tests/ac23-ui-flow.spec.ts:25-106`, mỗi kịch bản một `test.step`; giới hạn: bước chạy nối tiếp nên bước lỗi đầu tiên che các bước sau, nên ghi 1 câu ở `system-card.md` mục 3.4 |
| 19 | DK-G2A-01 | Chưa có dòng đóng | Đóng ở G3 (đóng muộn) | Red team chính thức đã chạy; `approval-advisor` dẫn bằng chứng (1)–(6) từ `approvals/dot-1/G2a-20261222-evidence.md` và bảng lệnh `results/rt-20261222/triage.md`; phần nào không có bằng chứng thì ghi rõ trong dòng đóng |
| 20 | DK-G2A-02 | (1), (4) | Đóng ở G3 | Mục 2 |
| 21 | DK-RS-02 | Phần system card | Đóng ở G3 | `system-card.md:144-149`, `:164-166`, Wilson đủ |
| 22 | DK-G2D2-01 | Chưa có dòng đóng | Đóng ở G3 | `approvals/dot-1/G2-dot2-20261223-2-evidence.md` (diff rỗng, Wilson, canary); dòng `docs/so-chi-tieu.md:16`; mục `docs/ai-log.md:30`. Orchestrator xác nhận tag `gate-g2-dot2` gắn sau commit của file bằng chứng (`git log -1 --format=%ci gate-g2-dot2` so với commit file); gắn trước thì ghi là đóng muộn |
| 23 | DK-G2D2-02 | Bảng số sinh bằng script | Chặn G3 | Mục 3.2 (script kiểm hoặc dòng giới hạn) và PM-20261223-36 |
| 24 | DK-G2D2-03 | Trang demo T11 | Dời sau G3 (T11) | Đúng hạn gốc |
| 25 | DK-G2D2-04 | Viết lại theo Q-40 | Chặn G3 | Còn QA-G3-12 (2), (3) ở quy trình; orchestrator xác nhận `docs/thiet-ke.md` đã viết lại theo Q-40; đóng cùng dòng "Điều chỉnh C5 (Q-40)" |
| 26 | DK-G2D2-05 | Lượt soát này | Đóng ở G3 | File này |
| 27 | DK-TG-01 (máy kiểm bỏ sót) | (1) đóng băng, bug x/N, system card; (4) ngoại lệ AC-24, AC-30 | Đóng ở G3 | (1) `system-card.md:5`, mục 6; (4) chạy lại đòn AC-24, AC-30 × 3 ở `rt-20261224b`, vế golden thay bằng Q-44 (`dieu-kien.md:214`) |
| 28 | DK-G2-11 (máy kiểm bỏ sót) | (1), (3) câu chữ spec; (4) rủi ro lịch | Chặn G3 (1), (3); Không áp dụng (4) | PM-20261223-38 |

Tổng: Đóng ở G3 17 (gồm DK-TG-01 và phần (4) của DK-Q37-02); Chặn G3 7 (DK-TB-01, DK-GY-02, DK-G2-03, DK-TK-01, DK-G2D2-02, DK-G2D2-04, DK-G2-11 (1), (3)); Không áp dụng 3 điều kiện trọn (DK-G2-04, DK-G2-09, DK-G2-12) cùng các phần DK-Q37-02 (2), DK-G2-11 (4), DK-G2-02 (5); Dời T11 1 (DK-G2D2-03). Đếm theo bảng trên, chưa kiểm bằng lệnh.

## So với dự án tham chiếu
| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| Không đối chiếu trong lượt này | | | Lượt soát giới hạn 20 phút theo DK-G2D2-05; không có cách làm mới cần đưa vào ở bước cuối |

## Việc cần làm trước khi đi tiếp
Chính:
1. `script-gen`: sửa `scripts/open_conditions.py` và thêm selftest (PM-20261223-35); orchestrator chạy lại, ghi output đầy đủ vào bằng chứng G3, so với bảng mục 4.
2. `script-gen` hoặc orchestrator: script kiểm Wilson và x/N của system card, README (mục 3.2); ghi lệnh, exit code.
3. Orchestrator: sửa `README.md:47` (PM-20261223-36).
4. `product-owner`: một lượt sửa câu chữ spec cho DK-G2-03 (1)–(4), DK-G2-11 (1), (3), DK-TB-01 (3) (PM-20261223-38); orchestrator chạy `check_docs.py`, `check_trace.py`.
5. `product-owner` hoặc orchestrator: system card thêm 1 giới hạn về G2-2-10, G2-2-11 (PM-20261223-37) và 1 câu về bước nối tiếp của test AC-23 (bảng mục 4, dòng 18).

Nhỏ:
6. Orchestrator: câu mục tiêu `docs/quy-trinh-du-an.md:7` và `.claude/agents/project-manager.md:32` theo mục 3.1, cập nhật quy trình mục 2–3 cùng commit; sửa `:85` (PM-20261223-41) cùng lượt QA-G3-12 (2), (3).
7. Orchestrator: thêm dòng dẫn mục 4.2 vào `orchestrator.md` (PM-20261223-39); chạy `readme_results.py` cho DK-GY-02 (1); các lệnh xác nhận ở bảng mục 4 (dòng 5, 10, 22, 25); kiểm trạng thái công khai của repo (PM-20261223-42).
8. `approval-advisor`: kết luận G3 ghi dòng đóng hoặc "không áp dụng" cho từng điều kiện theo bảng mục 4, gồm dòng "Đóng DK-Q28-01", "Đóng DK-TG-01" và dòng "Điều chỉnh C5 (Q-40)".

## Cần người dùng quyết
Không có việc thuộc ngoại lệ của Q-24. Các việc nên đưa lên đầu mục "Đã áp dụng theo uỷ quyền" và ưu tiên xem lại:

| Việc | Vì sao | Đề xuất |
|---|---|---|
| Câu mục tiêu mới ở quy trình và file agent PM | Người dùng là chủ "đặt mục tiêu"; câu nằm trên tài liệu công khai | Áp dụng theo Q-24 với câu ở mục 3.1 (khớp kickoff mục 1.1); báo nguyên văn câu cũ và câu mới |
| Thay "bảng sinh bằng script" bằng "script kiểm" | Đổi nội dung một điều kiện gate | Áp dụng theo Q-24 (mục 3.2) |
| Đóng "không áp dụng" DK-G2-12 (AC-8, AC-9 không đo; hai nghi ngờ G2-2-10, G2-2-11 không xử lý) | Một phần phép đo đã cam kết không làm; chỉ ghi giới hạn | Áp dụng theo Q-24 kèm giới hạn trong system card |
