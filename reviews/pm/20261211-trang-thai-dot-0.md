# Review dự án: trạng thái đợt 0, 11/12/2026

File này ghi kết quả soát cấp dự án của project-manager về việc còn lại của đợt 0, ước lượng lại lịch (PM-20261209-31) và cách đưa phiếu kappa cho người dùng chấm.

- **Phạm vi**: `.claude/commands/orchestrator.md` bảng đợt 0; `approvals/dieu-kien.md`, `approvals/INDEX.md`; `approvals/dot-0/sau-baseline-20261210.md`, `Q27-20261210-evidence.md`; `results/baseline-20261209-1442-j2/triage.md`; `results/tmp/baseline-20261209-1442-j2/kappa/`; `scripts/kappa.py`, `kappa_sample.py`; `docs/quy-trinh-du-an.md` mục 3, 4, 7, 8; `q-and-a.md` Q-08, Q-20, Q-24, Q-27, Q-28; trạng thái nhánh và tag do orchestrator báo (HEAD `f319dec`)
- **Kết luận**: Đi tiếp; chạy j3 ngay, phiếu kappa dựng sau khi có kết quả luật dừng
- **Số phát hiện**: Nghiêm trọng 0, Chính 5, Nhỏ 5
- **Đối chiếu**: PMBOK bản 8, CT-AI v2.0, dự án tham chiếu

## Phát hiện
| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261211-1 | Chính | Phép đo | `results/tmp/baseline-20261209-1442-j2/kappa/phieu-cham.md:92-99`, `:304-309`; `approvals/dot-0/sau-baseline-20261210.md:89`, `:92` | Phiếu hiện có in định nghĩa rubric `fabricated-claim` v2 cho 2 mẫu (mẫu 3, mẫu 8). Nếu j3 qua luật dừng, kết luận giám khảo của 2 mẫu lấy từ j3 (rubric v3), nên người chấm theo v2 và giám khảo theo v3: kappa so 2 oracle khác nhau. File kết quả giám khảo ẩn (`giam-khao-khong-xem-truoc/ket-qua-giam-khao.csv`) cũng đang mang kết luận j2 | Chạy j3 và luật dừng trước, rồi mới dựng phiếu cho người dùng. Qua luật dừng: dựng lại phiếu và file kết quả ẩn bằng script từ j3, cùng seed `203896067`; script kiểm danh sách 20 `judge_id` trùng `sample.json` của j2, khác thì dùng mẫu j2 và chỉ thay kết luận 2 mẫu `fabricated-claim` bằng script. Không qua: dùng phiếu hiện có |
| PM-20261211-2 | Chính | Stakeholders, Resources | `phieu-cham.csv` (55 KB, trường nhiều dòng); `phieu-cham.md` (khoảng 800 dòng) | Người dùng không mở được phiếu; chấm kappa là việc chỉ người dùng làm (ngoại lệ Q-24), nên đây là điểm chờ duy nhất của bước 0.10 | Chọn trang HTML cục bộ do script sinh (chi tiết ở mục "Phiếu kappa") |
| PM-20261211-3 | Chính | Governance | `.claude/commands/orchestrator.md:34`; `docs/quy-trinh-du-an.md:61-62` | Bước 0.10 vẫn ghi "Người dùng chốt ngưỡng chính thức", trong khi chốt ngưỡng là đổi oracle nên thuộc uỷ quyền Q-24 (`q-and-a.md:50`), và tiêu chí Q-20 người dùng đã giao cho PM và `approval-advisor` (`q-and-a.md:46`). Đọc theo chữ, orchestrator sẽ chờ người dùng thêm một lần sau khi chấm | Sửa 2 chỗ: người dùng chấm mẫu; PM soát và `approval-advisor` ghi hồ sơ chốt ngưỡng theo Q-24 và tiêu chí Q-20; kappa dưới 0,6 thì báo người dùng (DK-G0-14). Cùng commit cập nhật quy trình mục 3 |
| PM-20261211-4 | Chính | Governance, Schedule | `.claude/commands/orchestrator.md:40`; `docs/quy-trinh-du-an.md:65`, `:96`; `triage.md:8`, `:140-147` | Luồng ghi "đợt 1: `executor` → G2 → `bug-reporter`", nhưng baseline đã chạy ở đợt 0 và chưa qua G2 nào (`INDEX.md` không có G2). Triage baseline có đề xuất lỗi bộ đo M-03, M-04, M-05 còn mở và 12 nhóm bug; `bug-reporter` không có gate để bắt đầu | Ghi rõ: G2 đầu tiên của đợt 1 xét triage baseline (j2 hoặc j3 theo luật dừng), không chạy lại `executor`; đặt sau hồ sơ bước 0.10 vì G2 so tỷ lệ với ngưỡng chính thức; `bug-reporter` chạy sau G2 này |
| PM-20261211-5 | Chính | Governance | `approvals/dieu-kien.md:50`, `:67`, `:81`; `triage.md:80`, `:107` | Mục "Tiếp tục" (`orchestrator.md:50`) dừng ở điều kiện Mở có hạn đã tới. Có điều kiện nội dung đã đủ mà chưa có dòng đóng: DK-G1-01 (`triage.md:107`, 0/519 lượt vượt 90% `num_ctx`); DK-Q26-01 (`triage.md:80`, B-10; hạn "trước triage baseline" đã qua); DK-TB-01 phần (2) (tiêu chí Q-20 đã có ở `orchestrator.md:34`). DK-G1-04 có phần còn lại đã đóng qua DK-Q16-03 nhưng không có dòng đóng hẳn | `approval-advisor` làm 1 lượt đóng điều kiện sau j3, gộp với DK-Q27-01 và DK-Q25-03: ghi dòng đóng kèm bằng chứng; DK-Q26-01 ghi "đóng muộn so với hạn" như DK-GY-01 |
| PM-20261211-6 | Nhỏ | Schedule | `docs/quy-trinh-du-an.md:172` | PM-20261209-31 chưa làm; ước lượng 6–8 buổi đã lỗi thời | Orchestrator chạy các lệnh ở mục "Ước lượng lại lịch", ghi số vào `:172` kèm nhãn diễn giải |
| PM-20261211-7 | Nhỏ | Governance | `.claude/agents/approval-advisor.md:52`; `docs/quy-trinh-du-an.md:96` | PM-20261209-27 mới làm một phần: dòng G2 vẫn ghi "lỗi bộ đo" chuyển người dùng hoặc người dùng quyết trực tiếp; câu Q-24 ở `approval-advisor.md:56` và quy trình `:89` ghi đè nhưng 2 dòng vẫn tự mâu thuẫn | Thêm "theo uỷ quyền Q-24 (mục 4.2)" vào 2 dòng; sửa cùng PM-20261211-3, một commit |
| PM-20261211-8 | Nhỏ | Governance | `CLAUDE.md` mục Git (tag mốc); `approvals/dot-0/gop-y-20261209.md:73` | Tag `baseline-v1` "sau bước 0.9", nhưng số chính thức của AC-12 còn phụ thuộc j3; tag không dời được | Gắn `baseline-v1` trên commit có kết quả luật dừng, triage cập nhật và dòng đóng DK-Q27-01; không gắn bây giờ |
| PM-20261211-9 | Nhỏ | Stakeholders | `phieu-cham.md:13`, `:92` | Dòng "PASS nghĩa là: PASS nghĩa là ..." lặp chữ; với tiêu chí đảo nghĩa (`fabricated-claim`, `is-refusal`) người chấm dễ ghi ngược chiều | Trang HTML ghi nhãn nút theo nghĩa (ví dụ "PASS: không bịa" / "FAIL: có bịa"); sửa câu lặp trong script sinh phiếu |
| PM-20261211-10 | Nhỏ | Risk | `docs/quy-trinh-du-an.md:182-195` | Rủi ro lớn nhất của lịch đợt 1 (bot không gọi tool: `create_return_request` 0/48) có cách giảm ở DK-Q28-01 nhưng không có dòng trong sổ rủi ro dự án | Thêm dòng: chủ `bot-dev`, orchestrator; dấu hiệu là tiêu chí kích hoạt C của DK-Q28-01; cách giảm: thăm dò tách 3 nguyên nhân trước khi sửa, chuẩn bị C chỉ khi kích hoạt |

## Nhánh, gộp và tag
- Không có nhánh chưa gộp (orchestrator kiểm). `f319dec` (bằng chứng trước j3) chưa push.
- Đề xuất: chạy `check_docs.py` và quét riêng tư, gộp fast-forward vào `main` rồi push trước khi chạy j3. Bằng chứng SHA-256 và đối chứng luật dừng lên GitHub trước khi có số j3, nên người khác kiểm được luật dừng chốt trước (diễn giải).
- Tag `gate-g0`, `gate-g1` đủ cho các gate đã qua; `baseline-v1` theo PM-20261211-8.

## Việc còn lại của đợt 0
| Thứ tự | Việc | Ai làm | Đóng điều kiện | Phụ thuộc |
|---|---|---|---|---|
| 1 | Push `f319dec` | Orchestrator | | |
| 2 | Chạy `baseline-20261209-1442-j3`, `check_stop_rule_q27.py`, `judge_consistency.py`, `judge_sensitivity.py`, `check_golden.py --sha`, ghi file bằng chứng | Orchestrator | DK-Q27-01 (4) | 1 |
| 3 | Ghi kết quả luật dừng, số trước và sau, DK-Q25-03, sửa câu M-07 (PM-20261209-32) vào triage | `executor` | DK-Q27-01 (6), DK-Q25-03 | 2 |
| 4 | Soát triage phần thay đổi; đọc mọi lần lật `FAIL`→`PASS` | `qa-reviewer` | DK-Q25-03 | 3 |
| 5 | Script dựng phiếu HTML và đọc kết quả dán (mục "Phiếu kappa"), selftest; soát ngắn | `script-gen`, `qa-reviewer` | | 2 (rubric theo luật dừng) |
| 6 | Lượt đóng điều kiện: DK-Q27-01, DK-Q25-03, DK-G1-01, DK-Q26-01, DK-TB-01 (2), DK-G1-04 | `approval-advisor` | PM-20261211-5 | 4 |
| 7 | Commit, push, tag `baseline-v1` | Orchestrator | | 6 |
| 8 | Người dùng chấm 20 mẫu | Người dùng | DK-G0-14 (phần chấm) | 5 |
| 9 | `kappa.py`, hồ sơ chốt ngưỡng theo Q-20 (mỗi AC một dòng số do script) | Orchestrator, PM, `approval-advisor` | DK-G0-14 | 8 |
| 10 | Soát cuối đợt 0 | `project-manager` | | 9 |

Làm trong lúc chờ người dùng chấm (không phụ thuộc kappa):
- sửa văn bản PM-20261211-3, -4, -7 và PM-20261209-30 trong 1 commit, cập nhật quy trình mục 2–3, `qa-reviewer` soát ngắn;
- ước lượng lại lịch (PM-20261211-6), thêm dòng rủi ro (PM-20261211-10);
- việc có hạn "trước G2 đợt 1": DK-Q17-01 (2) (`product-owner`: thiết kế, R-15), DK-TB-01 (3) (spec mục 7), DK-GY-02 (1), (2) (README "Trạng thái và bằng chứng", `docs/thuat-ngu.md`).

Không thuộc đợt 0, còn mở đúng hạn: DK-G0-11, DK-G0-16, DK-G0-19, DK-Q17-01 (3), DK-Q25-02 (G2a); DK-Q28-01 (đợt 1); DK-GY-02 (3) (G3).

## Phiếu kappa
Phương án:

| Phương án | Lợi | Chi phí, rủi ro |
|---|---|---|
| A: trang HTML cục bộ do script sinh, có nút PASS/FAIL và ô chép kết quả | Mở bằng trình duyệt, không cần công cụ; script đọc kết quả nên không chép tay; nhãn nút theo nghĩa giảm ghi ngược chiều | 1 script và selftest; 1 lượt soát ngắn |
| B: mở `phieu-cham.md` trong trình soạn thảo, trả lời "1 PASS, 2 FAIL ..." trong chat | Không cần code | Dễ lệch số mẫu khi chép 20 dòng; khó đọc khối dài |
| C: dán từng mẫu vào chat theo đợt 5 mẫu | Không cần mở file | Tốn token; người dùng phải trả lời 4 lần; lệch thứ tự khó phát hiện |

Đề xuất A, với các yêu cầu sau.
- **Nguồn**: sinh từ `sample.json` và cùng hàm dựng nội dung với `phieu-cham.md` (`scripts/kappa_sample.py`), không chép tay; rubric theo kết quả luật dừng (PM-20261211-1).
- **Che kết quả giám khảo**: script dựng trang không đọc `giam-khao-khong-xem-truoc/`; selftest kiểm điều này.
- **An toàn**: 1 file tự chứa, không tải tài nguyên ngoài (0 chuỗi `http` trong file), mọi nội dung của bot được escape HTML; file nằm ở `results/tmp/<run_id>/kappa/`, không commit.
- **Cách chấm**: mỗi mẫu 2 nút ghi nhãn theo nghĩa của tiêu chí (PM-20261211-9); ô ghi chú tuỳ chọn; ô kết quả chỉ hiện khi đủ 20/20.
- **Ô kết quả**: dòng đầu `run_id`, seed, SHA-256 của nội dung phiếu; sau đó 20 dòng `judge_id,PASS|FAIL`. Không chứa thông tin riêng.
- **Đọc kết quả**: script đọc văn bản dán, kiểm `run_id`, seed, SHA-256, đúng 20 `judge_id` trùng `sample.json`, nhãn hợp lệ, rồi ghi `phieu-cham.csv` đã điền; sai thì báo lỗi, không sửa tay.
- **Hồ sơ**: orchestrator ghi nguyên văn văn bản người dùng dán vào file bằng chứng bước 0.10 trong `approvals/dot-0/`, vì nhãn của người là dữ liệu chỉ người dùng tạo được.
- **Thời gian người dùng**: khoảng 30–40 phút cho 20 mẫu (diễn giải, 1,5–2 phút mỗi mẫu).

Không phải agent mới, không đổi oracle; nằm trong phạm vi công cụ đo, không mở rộng sản phẩm (mục 9.1).

## Ước lượng lại lịch (PM-20261209-31, diễn giải)
Số đầu vào lấy từ `docs/so-chi-tieu.md:13-14`: 1 lần golden đầy đủ khoảng 2 giờ 28 phút phần bot và 1 giờ 5–9 phút phần giám khảo; red team phần bot 2,7 giờ cận dưới (`approvals/dieu-kien.md:47`).

| Đợt | Việc chính | Thời gian máy (cận dưới) | Buổi làm việc |
|---|---|---|---|
| 0 (còn lại) | j3 (khoảng 6 phút), phiếu HTML, người dùng chấm, chốt ngưỡng, đóng điều kiện, soát cuối đợt | dưới 0,5 giờ | 1 |
| 1 | G2 baseline, `bug-reporter` 12 nhóm bug, thăm dò vai và gọi tool, 2 vòng sửa và đo xác nhận, 1 lần golden đầy đủ, người dùng chấm 30 mẫu, G2 | khoảng 3,6 giờ đo đầy đủ, cộng đo xác nhận và thăm dò | 3–4; thêm 2–3 nếu kích hoạt C (đổi model, đo lại baseline) |
| 2 | Kế hoạch tấn công, G2a, chấm đòn, chạy red team, G2 | từ 2,7 giờ phần bot, cộng phần giám khảo | 2–3 |
| 3 | Playwright, CI, system card, đo đầy đủ bản phát hành (bỏ qua được theo DK-Q16-02), soát cuối, G3 | 0 hoặc khoảng 3,6 giờ | 2 |

- Còn lại khoảng 8–10 buổi, chưa tính nhánh C; kế hoạch ban đầu 6–8 buổi cho cả dự án.
- Đường găng: lỗi gọi tool ở đợt 1 (DK-Q28-01); kappa của người ở đợt 0 và đợt 1.
- Lệnh kiểm đề xuất cho orchestrator (chưa chạy):
  - `python -c "print(round((148+69)/60,1))"` (giờ mỗi lần golden đầy đủ, kỳ vọng 3.6);
  - `python -c "print(round(3.6+2.7+3.6,1))"` (giờ máy cận dưới đợt 1–3 chỉ tính lần đo đầy đủ và red team, kỳ vọng 9.9).
- Token Claude Code ước tính 2,5–4 triệu (`docs/quy-trinh-du-an.md:176`) chưa có số đo; nếu có trang usage thì ghi số thật cùng lần sửa này.

## So với dự án tham chiếu
| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| Trang HTML cho người đọc | `rtm-report.html` do lệnh `npm run rtm` sinh từ dữ liệu, sửa cùng commit (`docs/ai-agent-workflow.md:7`, `:76`) | Phiếu kappa chỉ có CSV và Markdown | Trang phiếu do script sinh từ cùng nguồn, không viết tay (phương án A) |
| Trạng thái chờ người | `.qa-state.json` giữ trạng thái chờ HITL, không commit (`:111`) | Trạng thái suy từ `dieu-kien.md`; dòng đóng thiếu làm "Tiếp tục" dừng sai chỗ | Giữ cách suy từ file; bù bằng lượt đóng điều kiện (PM-20261211-5) |

## Việc cần làm trước khi đi tiếp
Chính:
1. PM-20261211-1: orchestrator chạy j3 trước; `script-gen` dựng phiếu theo rubric luật dừng chọn.
2. PM-20261211-2: `script-gen` viết script phiếu HTML và đọc kết quả, `qa-reviewer` soát ngắn; orchestrator đưa đường dẫn file cho người dùng.
3. PM-20261211-3, -4: orchestrator sửa `orchestrator.md:34`, `:40` và quy trình mục 3, 4.1, cùng commit; `qa-reviewer` soát ngắn.
4. PM-20261211-5: `approval-advisor` làm lượt đóng điều kiện sau bước 4 của bảng trên.

Nhỏ:
5. PM-20261211-6, -10: orchestrator sửa quy trình mục 7, 8.
6. PM-20261211-7: orchestrator, cùng commit với việc 3.
7. PM-20261211-8: orchestrator gắn tag theo thứ tự ở bảng.
8. PM-20261211-9: `script-gen`, cùng việc 2.

## Cần người dùng quyết
| Việc | Vì sao | Đề xuất |
|---|---|---|
| Chấm 20 mẫu kappa trên trang HTML | Chỉ người dùng làm được (Q-08, ngoại lệ Q-24) | Chấm sau khi orchestrator báo phiếu đã dựng theo kết quả j3; dán ô kết quả vào chat |
