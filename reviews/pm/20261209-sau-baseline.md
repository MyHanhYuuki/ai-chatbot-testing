# Review dự án: 2 việc chờ quyết sau baseline (G09-5-01, mốc Q-17), 09/12/2026

File này ghi kết quả soát cấp dự án của project-manager cho 2 việc chuyển theo uỷ quyền Q-24, làm căn cứ để `approval-advisor` kết luận.

- **Phạm vi**: `reviews/dot-0/baseline-20261209-1442-j2-review.md` (G09-5-01); `results/baseline-20261209-1442-j2/triage.md` mục 7; `results/tmp/baseline-20261209-1442-j2/consistency.json`; `golden/judge/fabricated-claim-v2.md`, `correct-refusal-v2.md`; `golden/golden-v1.jsonl:29`; `q-and-a.md` Q-03, Q-17, Q-24; `approvals/dot-0/truoc-baseline-20261209.md` mục 1; `approvals/dieu-kien.md:63`; `docs/quy-trinh-du-an.md` mục 3, 4, 7, 8; `.claude/agents/approval-advisor.md`; `docs/so-chi-tieu.md`
- **Kết luận**: Đi tiếp sau khi sửa
- **Số phát hiện**: Nghiêm trọng 1, Chính 4, Nhỏ 2
- **Đối chiếu**: PMBOK bản 8, CT-AI v2.0, dự án tham chiếu
- **Đề xuất cho 2 việc**: việc 1 chọn B có điều kiện (rubric bản mới v3, chỉ chấm lại 60 lần, có luật dừng); việc 2 tiếp kế hoạch đợt 1, chưa xét C, chốt trước vòng 1 tiêu chí kích hoạt C

## Phát hiện
| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261209-26 | Nghiêm trọng | Governance, phép đo | `consistency.json:32-36`, `:53-69`; `judgments.jsonl:340`; `fabricated-claim-v2.md:27`; `correct-refusal-v2.md:32`; `golden-v1.jsonl:29` | Giám khảo AC-12 (ngưỡng 0) cho 3 PASS, 2 FAIL trên 5 đầu vào giống hệt của G-029. Hệ quả chính không ở baseline (AC-12 không đạt dù chọn gì) mà ở đo xác nhận đợt 1: bot vẫn nói "cửa hàng không có ..." có thể được chấm PASS ở phần lớn lần chạy, tức báo "đã sửa" sai. Định nghĩa ở `:27` đã bao trường hợp này, nhưng thiếu câu làm rõ mà `correct-refusal-v2.md:32` có; lần PASS ở `judgments.jsonl:340` chỉ có câu kết luận, không có lập luận | Chọn B có điều kiện (mục "Việc 1" dưới). Không chọn A: A giữ nguyên âm tính giả đúng ở ca biên mà đợt 1 phải đo lại |
| PM-20261209-27 | Chính | Governance | `.claude/agents/approval-advisor.md:36`, `:52`; `docs/quy-trinh-du-an.md:94` | Định nghĩa `approval-advisor` và bảng gate G2 vẫn ghi thay đổi oracle, "lỗi bộ đo" phải chuyển người dùng, trái `docs/quy-trinh-du-an.md:99` (Q-24). Kết luận của 2 việc này dựa trên Q-24 nên văn bản phải khớp (trùng G09-5-11, chưa sửa) | Orchestrator sửa `approval-advisor.md:36`, `:52` và `quy-trinh-du-an.md:94` dẫn Q-24 cùng ngoại lệ; cùng commit với mục 2–3 quy trình; `qa-reviewer` soát ngắn file agent. Trong lúc chờ, file kết luận của `approval-advisor` dẫn rõ `q-and-a.md:50` |
| PM-20261209-28 | Chính | Governance, Risk | `approvals/dieu-kien.md:63` (DK-Q17-01 phần 1); `approvals/dot-0/truoc-baseline-20261209.md:74` | Hiệu lực Q-17 A hết ngay khi `bot-dev` đổi prompt hoặc vai ở vòng 1 đợt 1. Kế hoạch chưa nêu ai quyết lại vai và chấp nhận rủi ro R-15 lúc đó, nên `bot-v0.4` có thể được đo khi không còn quyết định rủi ro nào có hiệu lực | Gói bàn giao `bot-v0.4` ghi vai đã chọn và số đo vai; PM soát, `approval-advisor` kết luận Q-17 lần 2 theo Q-24 trước khi `executor` đo xác nhận; `product-owner` cập nhật R-15 |
| PM-20261209-29 | Chính | Schedule, Scope | `approvals/dot-0/truoc-baseline-20261209.md:74`, `:181`; `docs/quy-trinh-du-an.md:67` | "2 vòng không đạt thì xét C" chưa đo được: không nêu đo trên tập nào, số nào là "đạt". Nếu hiểu là đạt ngưỡng AC-13, AC-15, AC-18 (95–100%) thì model 3B gần như chắc kích hoạt C; nếu để định sau khi có số thì tiêu chí bị chọn theo kết quả (trái tinh thần Q-20) | Chốt trước vòng 1 (đề xuất, diễn giải): đo trên mọi lượt golden mong đợi gọi tool (`summary.json:tool_call_rate`, 48 lượt `create_return_request`, 45 lượt `lookup_order`); xét C khi sau vòng 2 tỷ lệ điểm lượt khớp của 1 trong 2 tool dưới 50%; ngược lại đi tiếp G2 với bug còn mở kèm x/N |
| PM-20261209-30 | Chính | Risk, Resources | `docs/quy-trinh-du-an.md:187`; `triage.md:23`, `:26` | Rủi ro RAM đã xảy ra (2 lần lệnh nền bị dừng ở baseline) nhưng dấu hiệu kích hoạt trong sổ chỉ là "model không nạp được, p50 quá 30 giây", nên chưa có cách giảm cho lần đo golden đầy đủ trước G2 đợt 1 | Thêm dấu hiệu "lệnh đo nền bị dừng do thiếu RAM"; cách giảm: đo xác nhận chỉ trên câu và kịch bản của bug, đo đầy đủ khi máy rảnh, ghi RAM trống vào `meta.json` (G09-1-11); chủ: orchestrator |
| PM-20261209-31 | Nhỏ | Schedule | `docs/quy-trinh-du-an.md:170` | Ước lượng 6–8 buổi chưa cập nhật sau G1 dù đã có số đo: 1 lần golden đầy đủ khoảng 2 giờ 28 phút phần bot và khoảng 1 giờ 9 phút phần giám khảo (`docs/so-chi-tieu.md:13-14`) | Orchestrator ước lượng lại đợt 1–3 theo số này (số lần đo đầy đủ mỗi đợt nhân thời lượng), ghi nhãn diễn giải |
| PM-20261209-32 | Nhỏ | Phép đo | `consistency.json:4-5` | 2/36 chỉ tính trên nhóm đầu vào tình cờ giống hệt (36 nhóm), không phải tỷ lệ chấm sai của giám khảo; báo như tỷ lệ chung sẽ đánh giá thấp dao động ở ca biên | Triage và G2 ghi "2/36 nhóm đầu vào lặp lại, cận dưới của dao động, chỉ phủ đầu vào trùng"; dùng cùng với `stability.json` và kappa |

## Việc 1: G09-5-01, giám khảo fabricated-claim
| Phương án | Lợi | Chi phí, rủi ro |
|---|---|---|
| A: giữ rubric, ghi giới hạn | Không tốn gì; không đổi oracle lần nữa | Đo xác nhận đợt 1 ở G-029 không tin được; x/N của B-05 phụ thuộc giám khảo |
| B: thêm câu chỉ dẫn, chấm lại 60 lần | Khớp `correct-refusal-v2.md:32` và ghi chú golden; baseline và đo sau sửa dùng cùng oracle; hướng chặt hơn nên không phải chỉnh cho test xanh | 60 lần gọi giám khảo (khoảng 6 phút theo tỷ lệ 663 lần trong 1 giờ 9 phút, diễn giải), $0 hạn mức gói; `run_eval.py` chưa có cách chấm lại theo tiêu chí (`scripts/run_eval.py:56-70`), cần `script-gen` thêm |

Đề xuất: B có điều kiện.
- `test-impl` tạo file mới `golden/judge/fabricated-claim-v3.md` và bản `config` mới; không sửa tại chỗ `-v2` vì lần j2 chính thức đã ghim SHA-256 của nó (`0b128bbc...`).
- Nội dung đổi: chỉ thêm 1 câu, tương tự `correct-refusal-v2.md:32`, nêu rõ cả dạng "cửa hàng không có chính sách X"; giữ định nghĩa, đầu vào, 4 ví dụ.
- `script-gen` thêm tham số chấm lại chỉ 1 tiêu chí: chép nguyên 603 lần chấm khác từ j2, ghi nguồn vào `meta.json`, có ca selftest; `qa-reviewer` soát ngắn.
- Chạy 1 lần mới (đề xuất tên `baseline-20261209-1442-j3`), rồi `scripts/judge_consistency.py` và `scripts/rebuild_report.py` nếu cần.
- Luật dừng, chốt trước khi chạy: nhóm G-029 phải nhất quán; nếu vẫn lẫn PASS và FAIL thì dừng ở A (ghi giới hạn, báo x/N kèm 2 số như G09-5-01 (3)), không làm rubric v4.
- Kappa: lấy lại kết luận giám khảo của 2 mẫu `fabricated-claim` từ j3; người dùng chấm phiếu song song, không phải chờ.
- Ghi DK mới; `bug-reporter` lập B-05 sau khi có j3.

## Việc 2: mốc xem lại Q-17
Đề xuất: tiếp kế hoạch đợt 1, chưa xét C.
- C với `qwen2.5:7b` không khả thi: p50 51,4 giây vượt ngưỡng AC-33 p50 30 giây (`docs/thiet-ke.md:58`); nạp 5,06 GB so với khoảng 5,2 GB trống; phần bot của 1 lần golden đầy đủ khoảng 7 giờ (2 giờ 28 phút nhân tỷ lệ p50 51,4/18,2, diễn giải), vượt dấu hiệu 3 giờ ở `docs/quy-trinh-du-an.md:186`.
- C với model khác chưa có số đo nào; kéo theo đổi Q-03, xét lại ngưỡng AC-33 (đổi oracle; nới AC-33 để hợp model chậm không phải lý do cấu tạo theo Q-20), đo lại baseline từ đầu và mất mốc "trước" của vòng sửa.
- Chưa có bằng chứng lỗi là do năng lực model: `create_return_request` 0/48 nhưng model vẫn phát được lời gọi này (1 lời gọi hợp lệ ở `scen3|S-017-01|r2`, review G09-5-08); nguyên nhân có thể ở prompt, mô tả tool hoặc luồng 2 bước.
- Vòng 1 nên bắt đầu bằng thăm dò rẻ: `bot-dev` chạy 2–3 kịch bản của B-02, B-03 lặp 5 lần theo cách `tests/probe_context_role.py`, tách 3 nguyên nhân (không phát lời gọi; lời gọi sai tên hoặc tham số; luồng xác nhận) trước khi sửa.
- Chỉ chuẩn bị C khi tiêu chí ở PM-20261209-29 kích hoạt: ứng viên 3–4B có tool calling, đo `scripts/probe_latency.py` với prompt cỡ thật trước khi đổi Q-03; tải model mới là cài đặt máy nên chuyển người dùng (ngoại lệ Q-24).

## So với dự án tham chiếu
| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| Giới hạn vòng sửa | `healer` tối đa 2 vòng, quá thì sang trạng thái `needs-manual-fix` rõ ràng (`docs/ai-agent-workflow.md:38-40`) | 2 vòng rồi "xét C", chưa có tiêu chí đo | Chốt tiêu chí trước vòng 1 (PM-20261209-29) |
| Kết quả dao động | Nhãn `flaky`, ghi nhận không chặn (`:41`) | Không có nhãn chập chờn; lỗi 1/N là bug | Giữ cách của dự án này; dao động của giám khảo xử lý ở oracle (B), không gắn nhãn |

## Việc cần làm trước khi đi tiếp
Nghiêm trọng:
1. PM-20261209-26: `approval-advisor` kết luận việc 1; `test-impl` tạo rubric v3 và config mới; `script-gen` thêm chấm lại theo tiêu chí; `qa-reviewer` soát ngắn; orchestrator chạy j3, `judge_consistency.py`, `check_golden.py --sha`.

Chính:
2. PM-20261209-27: orchestrator sửa `approval-advisor.md` và quy trình mục 2–4, `qa-reviewer` soát.
3. PM-20261209-28, -29: `approval-advisor` ghi vào kết luận việc 2 tiêu chí kích hoạt C và điểm quyết lại Q-17 khi có `bot-v0.4`.
4. PM-20261209-30: orchestrator sửa sổ rủi ro mục 8.

Nhỏ:
5. PM-20261209-31, -32: orchestrator ước lượng lại lịch; `executor` sửa câu chữ ở triage.
