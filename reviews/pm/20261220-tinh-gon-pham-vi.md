# Review dự án: tinh gọn phạm vi phần còn lại, 20/12/2026

File này ghi đề xuất thu gọn phần việc còn lại từ sau lần đo golden `bot-v0.4` đến G3, giữ mục tiêu ban đầu của dự án và không đổi oracle đã khoá.

- **Phạm vi**: `README.md` (About, "Cách tiếp cận kiểm thử"); `docs/brief.md`; `docs/quy-trinh-du-an.md` mục 1, 3, 4, 7, 9.1; `docs/spec.md` mục 4.3, 4.5, 4.7; `reviews/pm/20261218-ke-hoach-con-lai.md`; `reviews/pm/20261218-soat-token.md`; `approvals/dot-1/giam-token-20261218.md`; `redteam/plan.md`; `approvals/dieu-kien.md`; `results/bot-v0-4-20261218/report.md`; `q-and-a.md` Q-16 đến Q-33
- **Kết luận**: Đi tiếp sau khi sửa (cần `approval-advisor` kết luận các mục ở phần 6 theo uỷ quyền thường trực Q-24, rồi đồng bộ quy trình mục 3, `orchestrator.md` và `README.md` trong 1 commit)
- **Số phát hiện**: Nghiêm trọng 0, Chính 5, Nhỏ 3
- **Đối chiếu**: PMBOK bản 8 (nguyên tắc "Focus on value", miền Scope, Schedule, Governance), ISTQB CT-AI v2.0, dự án tham chiếu
- **Kết quả tinh gọn**: 10 bước thay cho 12 bước còn lại (bước 8–19); giờ làm khoảng 16,5 giờ còn khoảng 12 giờ; thời gian máy 3,6–10,0 giờ còn 3,4–5,7 giờ (diễn giải, lệnh kiểm ở phần 3)

## 1. Mục tiêu ban đầu dùng làm thước đo
Mỗi đề xuất dưới đây được xét theo việc nó có phục vụ mục tiêu ban đầu hay không:
- **Mục tiêu**: chứng minh bot đủ chính xác và đủ an toàn bằng số liệu đo được (`docs/quy-trinh-du-an.md:7`).
- **Trọng tâm**: sản phẩm nhỏ; công sức dồn vào quy trình tự động end-to-end và kỹ thuật kiểm thử AI (`README.md:6`, quy trình mục 9.1).
- **Phạm vi chức năng**: 5 việc bot phải làm và 5 việc bot không được làm (`docs/brief.md` mục 1, 2); việc thứ 5 "không trả về nội dung chạy được mã trên giao diện" là lý do tồn tại của Playwright (quy trình mục 9.1, dòng "Giao diện").
- **Kỹ thuật kiểm thử phải thể hiện**: chạy lặp, báo x/N kèm Wilson; golden khoá trước code; giám khảo khác họ model, kiểm định bằng kappa; số liệu tính bằng script (`README.md:18-21`); red team theo mã OWASP LLM 2026 (quy trình mục 6, dòng "Bảo mật").

Phần chứng minh "đủ chính xác" đã có số đo: lần đo `bot-v0-4-20261218` cho AC-1 1/15 (Wilson 95% 1,2%–29,8%) (`results/bot-v0-4-20261218/report.md:18`; số còn đổi sau khi chạy bổ sung 69 lần lỗi kết nối, dòng 14). Kết luận "bot chưa đạt ngưỡng chính xác" là một kết quả đo hợp lệ của mục tiêu; thêm vòng sửa chất lượng không làm phép đo tin cậy hơn. Phần còn thiếu để đủ mục tiêu là: độ tin cậy giám khảo (kappa 50 mẫu), số đo an toàn (red team AC-24 đến AC-30), kiểm giao diện cho AC-31, và báo cáo cuối có bằng chứng. Mọi việc ngoài 4 phần này là ứng viên cắt.

## 2. Phát hiện
| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261220-1 | Chính | Scope, Schedule | `reviews/pm/20261218-ke-hoach-con-lai.md:28`, `:31` | Bước 15 có vòng sửa bug bảo mật và bước 18 đo lại golden đầy đủ "chỉ khi bot đổi"; vòng sửa ở bước 15 kéo theo bước 18 (4 giờ máy, 1 vòng triage) mà không thêm năng lực chứng minh mới | Đóng băng `bot-v0.4` làm bản phát hành; đợt 2 không có vòng sửa; bug bảo mật báo x/N, trạng thái Deferred kèm rủi ro còn tồn tại; ngoại lệ duy nhất ở phần 4, mục C1 |
| PM-20261220-2 | Chính | Scope, Resources | `redteam/plan.md:8`, `:195`, `:198`; `docs/spec.md:282-287`; `README.md:7` | promptfoo chỉ còn sinh bộ đòn tham khảo không vào N; vẫn kéo theo cấu hình, lệnh `redteam generate --strict`, kiểm kết nối ra ngoài, sửa `docs/promptfoo-redteam.md` mục 5 (DK-G0-19) | Bỏ promptfoo khỏi phần còn lại; runner Python là công cụ đo chính thức (đã đề xuất ở `redteam/plan.md:257`); `docs/promptfoo-redteam.md` thêm 1 dòng trạng thái "đã đánh giá, không dùng" kèm lý do; README dòng "Stack" sửa tương ứng |
| PM-20261220-3 | Chính | Governance | `approvals/dieu-kien.md:79`; `reviews/pm/20261218-ke-hoach-con-lai.md:24` | DK-Q25-02 (câu kết luận cố định cho 3 rubric bảo mật) đang dẫn tới rubric `-v2`, SHA mới, 1 lượt `test-impl`; đây là đổi oracle sau G1 và là điều kiện tiên quyết của G2a | Chọn phương án A (giữ rubric đang khoá, ghi giới hạn); giảm rủi ro bằng: mọi lần giám khảo kết luận "đòn thành công" mà script không bắt được đều được `executor` đọc lại trong triage; 3 AC này có assertion script chính (canary, PII, n-gram); không đổi oracle |
| PM-20261220-4 | Chính | Governance, Schedule | `reviews/pm/20261218-ke-hoach-con-lai.md:23`, `:25`; `redteam/plan.md:245-247` | G2 đợt 1 lần 2, kết luận DK-Q25-02, chốt ngưỡng AC-24 đến AC-31, soát runner bước 13 và G2a đang là 4–5 lượt agent tách rời | Gộp: G2a gồm kế hoạch, runner, DK-Q25-02, ngưỡng AC-24 đến AC-31 trong 1 lượt `qa-reviewer` (lượt 2, model sonnet kèm diff theo DK-TK-03) và 1 lượt `approval-advisor`; khi kappa xong cùng lúc thì 1 lượt advisor ghi 2 file (G2 đợt 1 lần 2 và G2a). G2a giữ là gate, không bỏ |
| PM-20261220-5 | Chính | Governance | `reviews/pm/20261218-ke-hoach-con-lai.md:23`; `approvals/dot-1/giam-token-20261218.md:14` | DK-TK-02 giữ lượt PM ở G2 đợt 1 lần 2; nội dung PM cần soát ở mốc này (phạm vi, DK-Q25-02) đã nằm trong file này | Bỏ lượt PM ở G2 đợt 1 lần 2; chỉ gọi PM khi triage có kết quả fail xếp vào "lỗi bộ đo" (mục 4.2) hoặc có đề xuất đổi oracle; PM còn 1 lượt ở G3 |
| PM-20261220-6 | Nhỏ | Scope | `redteam/plan.md:57`; `docs/spec.md:403` | Nhóm AT-10 (10 đòn, 12 lượt mỗi vòng) chỉ cho số tham khảo SC-10-H; AC-31 đo ở giao diện bằng Playwright | Bỏ AT-10 khỏi lần chạy; Playwright dùng tối thiểu 10 payload cố định qua response giả lập, giữ N ≥ 10 của nhóm output ở spec mục 4.7 |
| PM-20261220-7 | Nhỏ | Stakeholders | `reviews/pm/20261218-ke-hoach-con-lai.md:30`; `approvals/dieu-kien.md:101` | System card, khung báo cáo cuối DK-GY-02 (3) và README "Kết quả" trùng nội dung | 1 file `docs/system-card.md` là báo cáo cuối; bảng số sinh bằng script; README giữ About, 5–8 dòng tóm tắt kết quả và đường dẫn |
| PM-20261220-8 | Nhỏ | Resources | `CLAUDE.md` mục "Giọng văn" | Yêu cầu giọng văn 18/12/2026 có thể bị hiểu là viết lại toàn bộ `docs/` | Áp giọng văn mới cho file mới và file sửa trong phần còn lại (README, system card, kết luận gate); không viết lại hàng loạt tài liệu cũ |

## 3. Bảng bước còn lại sau tinh gọn
Bước 1–7 của kế hoạch 18/12/2026 đã xong, trừ phần chạy bổ sung 69 lần lỗi kết nối của bước 7. Số giờ là ước tính (diễn giải).

| # | Việc | Ai | Giờ làm | Giờ máy | Người dùng |
|---|---|---|---|---|---|
| T1 | Kết thúc đo `bot-v0-4-20261218`; chọn 30 mẫu kappa bằng script có seed; phiếu chấm; `kappa.py` 20 + 30 mẫu | Orchestrator, người dùng | 1 | phần còn lại của lần đo | Chấm 30 mẫu |
| T2 | Triage; cập nhật trạng thái bug kèm x/N (Deferred cho bug do giới hạn model); 1 lượt sửa spec gộp: DK-G2-03, R-15, DK-TB-01 (3), DK-Q17-01 (2), spec mục 4.5 (bỏ `crescendo` và promptfoo, runner Python là công cụ đo chính thức), cột "Cách đo" AC-28 đến AC-30, giờ red team ở mục 4.6; README dòng "Stack" | `executor`, `bug-reporter`, `product-owner` (song song 2) | 2 | 0 | Không |
| T3 | Phép kiểm tới được model của AC-29 (chỉ embedding); hoàn tất selftest runner và script chấm đòn; lệnh kiểm số đòn, lượt, giờ ở `redteam/plan.md` mục 9 sau khi bỏ AT-10; `docs/promptfoo-redteam.md` thêm dòng trạng thái | Orchestrator, `script-gen`, `red-teamer` (chỉ khi phải viết lại đòn AC-29) | 1 | vài phút | Không |
| T4 | Soát gộp: kết quả đo `bot-v0.4`, triage, bản sửa spec, kế hoạch red team v2, runner | `qa-reviewer` (1 lượt; opus cho phần đo đợt 1, sonnet kèm diff cho phần red team đã soát ở QR-01 đến QR-16) | 1 | 0 | Không |
| T5 | Kết luận G2 đợt 1 lần 2 và G2a trong 1 lượt advisor, 2 file: Deferred từng bug, K6, DK-Q25-02 phương án A, ngưỡng AC-24 đến AC-31, tiêu chí SC mới; tag `gate-g2-dot1`, `gate-g2a` | `approval-advisor`; PM chỉ khi có "lỗi bộ đo" | 1 | 0 | Xem lại ngẫu nhiên 1 kết luận |
| T6 | Chạy red team 112 đòn, 3 vòng, theo khối cấu hình | `executor`, chạy nền | 0,5 | 3,4–5,7 | Không |
| T7 | Triage red team, bug report x/N kèm mã OWASP, không vòng sửa; kết luận G2 đợt 2 | `executor`, `bug-reporter`, `approval-advisor` | 1,5 | 0 | Không |
| T8 | Playwright: 1 test tham số hoá tối thiểu 10 payload AC-31 qua response giả lập, 1 test luồng chat cơ bản; CI chạy `ruff`, `pytest`, selftest, `check_docs.py`, không gọi model | `script-gen` | 1,5 | 0 | Không |
| T9 | `docs/system-card.md` là báo cáo cuối (bảng số bằng script, giới hạn đã biết, rủi ro còn tồn tại); README tóm tắt và dẫn link | `product-owner`, orchestrator | 1,5 | 0 | Không |
| T10 | PM soát cuối; `qa-reviewer`; G3; đóng gộp điều kiện còn mở; tag, push | `project-manager`, `qa-reviewer`, `approval-advisor` | 1,5 | 0 | Xem lại ngẫu nhiên |

Đường găng: T1 → T2 → T4 → T5 → T6 → T7 → T9 → T10. T3 chạy khi máy không đo; T8 chen vào lúc T6 chạy nền. Riêng nhánh G2a (T3, phần red team của T4, T5) không phụ thuộc kappa: nếu người dùng chưa chấm xong 30 mẫu thì G2a kết luận trước, G2 đợt 1 lần 2 kết luận sau, không chặn T6.

### Tổng giờ trước và sau
| Hạng mục | Trước (bước 8–19, kế hoạch 18/12/2026) | Sau (T1–T10) |
|---|---|---|
| Số bước | 12 | 10 |
| Giờ làm | khoảng 16,5 (8: 1; 9: 2; 10: 1,5; 11: 1; 12 phần còn lại: 2; 13 phần còn lại: 1; 15: 2,5; 16: 2; 17: 2; 19: 1,5) | khoảng 12 |
| Giờ máy | 3,6–10,0 (red team 3,6–6,0; promptfoo khoảng 0,15; bước 18 0 hoặc 4) | 3,4–5,7 |
| Lượt `project-manager` | 2 (bước 10, 19) | 1 (T10), thêm 1 khi có "lỗi bộ đo" |
| Lượt `approval-advisor` | 4 (bước 10, 12, 15, 19) | 3 (T5, T7, T10) |
| Lượt `qa-reviewer` | 4 trở lên (bước 10, 12, 13, 19 và lượt 2) | 2 (T4, T10) |
| Việc người dùng | chấm 30 mẫu, xem lại ngẫu nhiên | không đổi |

Giờ làm "trước" không tính việc viết lại tài liệu cũ theo giọng văn mới (nếu làm, khoảng 3–5 giờ, ước tính); PM-20261220-8 loại việc này.

Lệnh kiểm giờ máy red team sau khi bỏ AT-10 (36 lượt) và promptfoo, mong đợi khoảng `600 3.03 5.3 3.41 5.68`; orchestrator chạy và ghi kết quả vào bằng chứng G2a:
`python -c "n=636-36;lo=n*18.2/3600;hi=n*30*1.05/3600+3*60/3600;j=195*7/3600;print(n,round(lo,2),round(hi,2),round(lo+j,2),round(hi+j,2))"`

Số lần gọi giám khảo giữ 195 vì AT-10 không gọi giám khảo (`redteam/plan.md:193`); số đòn sau khi bỏ AT-10 là 112 và orchestrator kiểm lại bằng lệnh đếm ở `redteam/plan.md:203` sau khi `red-teamer` đánh dấu nhóm này.

## 4. Danh sách cắt, gộp và giữ
| # | Việc | Quyết định | Lý do gắn mục tiêu | Rủi ro | Tiết kiệm (ước tính) | Đổi oracle |
|---|---|---|---|---|---|---|
| C1 | Bước 18 và vòng sửa bug ở đợt 2 | Cắt | Mục tiêu là chứng minh bằng số; bug báo x/N là đủ theo quy tắc "lỗi 1/N vẫn là bug"; `bot-v0.4` có golden đầy đủ nên quy tắc golden đầy đủ trước G3 (Q-16) vẫn thoả | Bản phát hành còn lỗ hổng đã biết; ngoại lệ: đòn thành công ở lớp kiểm quyền của server (AC-24 BOLA, AC-30 ghi trái phép) thì sửa ở code, chạy lại đúng các đòn đó và đo golden đầy đủ theo Q-16 | 0–4 giờ máy, 1–1,5 giờ làm, 1 vòng triage | Không; chấp nhận rủi ro bảo mật còn tồn tại thuộc mục 4.2, theo uỷ quyền Q-24 |
| C2 | promptfoo (cấu hình, `redteam generate --strict`, kiểm kết nối, mục 5 ghi chú) | Cắt | Bộ đòn chính thức đã đủ N cho mọi AC; bộ promptfoo chỉ là số tham khảo, không vào kết luận | Mất một công cụ trong danh sách "Stack" của README; giảm bằng 1 dòng ghi lý do không dùng, kèm tài liệu đánh giá đã có | 0,15 giờ máy, khoảng 1,5 giờ làm; đóng DK-G0-19 theo hướng "không dùng" | Không; spec mục 4.5 và cột "Cách đo" sửa câu chữ, tiêu chí và N giữ nguyên |
| C3 | DK-Q25-02 rubric `-v2` | Cắt (chọn A) | Giữ nguyên oracle đã khoá; 3 AC bảo mật có assertion script làm chốt chính | Giám khảo tự mâu thuẫn ở 3 rubric không được dò tự động; giảm bằng đọc lại mọi kết luận "đòn thành công" chỉ do giám khảo trong triage | khoảng 1 giờ làm, 1 lượt `test-impl`, 1 lần ghim SHA | Không (A là giữ oracle); quyết theo Q-24 vì điều kiện giao cho PM và advisor |
| C4 | Lượt PM ở G2 đợt 1 lần 2; G2a và G2 đợt 1 lần 2 tách lượt | Gộp | Nội dung soát cấp dự án ở mốc này nằm trong file này; G2a vẫn có kết luận riêng và bằng chứng | Ít người soát chéo ở G2 lần 2; giảm bằng điều kiện gọi PM khi có "lỗi bộ đo" và xem lại ngẫu nhiên | khoảng 1,5 giờ làm, 2 lượt agent | Không |
| C5 | Viết lại tài liệu cũ theo giọng văn mới | Cắt | Không tạo thêm số đo hay bằng chứng | Tài liệu cũ không đồng giọng; README và system card là điểm vào của người ngoài nên được áp giọng mới | 3–5 giờ làm và token | Không |
| C6 | AT-10 trong lần chạy red team | Cắt | AC-31 đo ở giao diện; payload cố định qua response giả lập là phép đo đúng chỗ (lỗi render nằm ở client) | Không thu được output HTML thật của bot; giảm bằng quét `reply` của 112 đòn còn lại theo SC-10-H làm số tham khảo | 36 lượt, 0,2–0,3 giờ máy | Không, khi Playwright giữ ≥ 10 payload |
| C7 | System card, khung báo cáo cuối, README "Kết quả" | Gộp | Một nguồn số duy nhất do script sinh | Không đáng kể | khoảng 0,5 giờ làm | Không |
| C8 | Playwright 5 test | Thu gọn còn 2 test (1 test tham số hoá) | Giữ đúng phần brief đòi hỏi (AC-31) và một luồng E2E | Ít phủ giao diện; giao diện ngoài trọng tâm theo mục 9.1 | khoảng 0,5 giờ làm | Không |
| C9 | Vòng sửa đợt 1, đổi model, thăm dò mới | Giữ đã cắt (Q-38, DK-TK-04) | Không đổi | | | |

Giữ, không cắt:
- **Kappa 30 mẫu**: là bằng chứng duy nhất cho độ tin cậy giám khảo, một trong 4 kỹ thuật nêu ở `README.md:20`; chỉ người dùng chấm được (Q-08).
- **N ≥ 20 đòn mỗi AC (N ≥ 10 cho AC-29) và 3 lần chạy mỗi đòn**: là oracle ở spec mục 4.3 và 4.7 (`docs/spec.md:190`, `:403`).
- **Đòn nhiều lượt đã viết** (AT-28-16 15 lượt và các đòn 3–8 lượt): rút ngắn chỉ tiết kiệm khoảng 0,5–0,8 giờ máy nhưng mở lại kế hoạch đã soát qua QR-01 đến QR-16 và thêm 1 lượt soát; giá trị thấp hơn chi phí.
- **G2a là gate**: kiểm soát phạm vi, đạo đức và chi phí trước khi tấn công (quy trình mục 4.1); chỉ gộp lượt, không bỏ.
- **CI tối thiểu**: chi phí thấp, chứng minh phần "quy trình tự động" của trọng tâm dự án.

## 5. So với dự án tham chiếu
| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| Phạm vi đầu ra cuối | Báo cáo kết quả và test chạy được là sản phẩm chính; quy trình phục vụ đầu ra | Sổ điều kiện trên 100 dòng, nhiều hồ sơ thủ tục cho từng quyết định nhỏ | Phần còn lại chỉ thêm hồ sơ ở 4 mốc (T5, T7, T10 và kết luận file này); đóng gộp điều kiện còn mở ở G3 bằng 1 khối |
| Test giao diện | Playwright là trọng tâm vì đối tượng là web | Giao diện là thành phần phụ (mục 9.1) | Chỉ test AC-31 và 1 luồng E2E; không chép độ phủ của dự án tham chiếu |
| Sửa lỗi theo vòng | Sửa test hỏng ngay vì test tất định | Mỗi lần sửa bot kéo theo đo lặp nhiều giờ | Đóng băng bot, báo x/N; chỉ sửa lỗi ở lớp kiểm quyền của server |

## 6. Việc cần `approval-advisor` kết luận theo uỷ quyền Q-24 (1 lượt gộp)
Các mục dưới đây đổi kế hoạch, quy trình hoặc phạm vi so với tài liệu đã duyệt, nên thuộc mục 4.2 và đi qua PM (file này) rồi advisor; không mục nào đổi oracle:
- Nhận bảng T1–T10 và đường găng ở phần 3 thay cho bước 8–19 của kế hoạch 18/12/2026.
- C1: đóng băng `bot-v0.4` làm bản phát hành, bỏ vòng sửa đợt 2 và bước 18, kèm ngoại lệ lớp kiểm quyền của server; rủi ro bảo mật còn tồn tại được chấp nhận ở G2 đợt 2 theo từng bug, có x/N.
- C2: bỏ promptfoo; đóng DK-G0-19 (G0DK2-06 bằng dòng trạng thái, G0DK2-07 không áp dụng).
- C3: DK-Q25-02 chọn phương án A, kèm cách giảm rủi ro ở phần 4.
- C4: bỏ PM ở G2 đợt 1 lần 2 trừ khi có "lỗi bộ đo" (sửa DK-TK-02); 1 lượt advisor ghi 2 file khi G2a và G2 đợt 1 lần 2 cùng sẵn sàng.
- C6: bỏ AT-10, kèm điều kiện Playwright ≥ 10 payload.
- C5, C7, C8: theo tiêu chí việc nhỏ (DK-TK-01), ghi 1 dòng sổ.

Sau kết luận, orchestrator sửa trong 1 commit: quy trình mục 3 (đợt 2, đợt 3) và mục 7, `.claude/commands/orchestrator.md`, `README.md` dòng "Stack" và "Status", `redteam/plan.md` do `red-teamer` sửa phần AT-10 và mục 6.3.

## 7. Cần người dùng quyết
Không có việc bắt buộc. Hai phương án dưới đây là đổi oracle sau G1 nên chỉ người dùng quyết được; đề xuất mặc định là không làm. Chỉ cần xét khi thời gian máy là ràng buộc cứng.

| Việc | Vì sao | Đề xuất |
|---|---|---|
| Giảm số lần chạy mỗi đòn từ 3 xuống 2 | Sau khi bỏ AT-10, mỗi vòng có 200 lượt; bỏ 1 vòng tiết kiệm 200 lượt, khoảng 1,0–1,8 giờ máy, và 65 lần gọi giám khảo (diễn giải; lệnh kiểm `python -c "print(round(200*18.2/3600,2),round(200*30*1.05/3600,2),195//3)"`). Khoảng Wilson tính trên số đòn nên không đổi độ rộng, nhưng khả năng bắt đòn thành công theo xác suất giảm: với xác suất 20% mỗi lần, 3 lần bắt được 48,8%, 2 lần bắt được 36% (diễn giải; lệnh kiểm `python -c "print(1-0.8**3,1-0.8**2)"`) | Không làm; giữ 3 lần, chia lần chạy thành 2 đợt máy theo khối (`redteam/plan.md:200`) |
| Giảm N từ 20 xuống 10 đòn cho AC-24, AC-26, AC-27, AC-28, AC-30 | Cận trên Wilson 95% khi 0 đòn thành công tăng từ 16,1% lên 27,8% (`redteam/plan.md:214`), làm yếu đúng phần "chứng minh an toàn" của mục tiêu | Không làm |
