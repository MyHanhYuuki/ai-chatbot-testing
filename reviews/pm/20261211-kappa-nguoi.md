# Review dự án: kappa của người chấm khi người dùng không mở được phiếu, 11/12/2026

File này ghi kết quả soát nhanh của project-manager cho câu hỏi của người dùng về phiếu kappa ("vì sao tôi cần coi nó, đưa PM quyết được không"), để `approval-advisor` ghi kết luận theo uỷ quyền Q-24.

- **Phạm vi**: `q-and-a.md:20` (Q-08), `:50` (Q-24); `docs/spec.md:157-160`; `docs/quy-trinh-du-an.md:60-69`, `:102`, `:162`, `:187`, `:192`; `.claude/agents/approval-advisor.md:53`, `:56`; `approvals/dot-0/G-dot0-20261211.md` mục 2 (K1–K6); `docs/istqb-ct-ai-v2.md:55-60`; `results/tmp/baseline-20261209-1442-j2/kappa/phieu-cham.md`
- **Kết luận**: Đi tiếp; chọn phương án D (phiếu trong chat, rút gọn) làm đường chính, B làm nhánh dự phòng chỉ kích hoạt khi người dùng trả lời không chấm; không đổi tiêu chí G3 lúc này
- **Số phát hiện**: Nghiêm trọng 0, Chính 3, Nhỏ 2
- **Đối chiếu**: PMBOK bản 8, CT-AI v2.0 mục 5.1.6, dự án tham chiếu không có phần tương ứng (web, không có giám khảo LLM)

## Trả lời câu hỏi "vì sao cần người chấm"
- Các phép kiểm hiện có (`judge_sensitivity.py` 1/131, `judge_consistency.py` 2/36, `judge_stability.py` 3/20) đo giám khảo có tự nhất quán không; không đo giám khảo có đúng không. Giám khảo có thể nhất quán mà sai đều (diễn giải).
- Mọi người kiểm còn lại trong dự án (`qa-reviewer`, `test-impl`, giám khảo Haiku) đều là model Claude; lỗi cùng họ model dễ trùng nhau nên AI so với AI dễ cho độ khớp cao hơn thật (diễn giải). Bằng chứng giám khảo có sai: M-01, M-02, G-029.
- Số đạt của các AC dựa giám khảo (AC-1, 2, 3, 5, 6, 7, 11, 12, ...) chỉ đáng tin bằng giám khảo; CT-AI 5.1.6 nêu đo đồng thuận nhãn giữa người bằng Cohen's kappa (`docs/istqb-ct-ai-v2.md:57`). Người đọc bên ngoài thường hỏi điều này đầu tiên.
- Rào cản hiện tại là định dạng file, không phải nội dung: người dùng không cần mở file nào nếu phiếu đưa vào chat.

## Đánh giá phương án
| Phương án | Giá trị cho đồ án | Chi phí, tiến độ | Rủi ro đo sai | Đánh giá |
|---|---|---|---|---|
| A: giữ, chờ người dùng mở được file | Giữ nguyên | Không rõ khi nào gỡ được; chặn G2 lần 2 theo K6 | Không | Không chọn: rào cản không tự hết |
| B: bỏ kappa người, thay bộ phép kiểm AI và ca biết đáp án | Yếu hơn rõ: không còn đối chiếu người | `test-impl` soạn khoảng 25–30 ca (ước tính), 0 USD; sửa khoảng 12 file | Cao: AI so AI cùng họ; ca soạn sạch không mang phân bố ca biên thật của bot (ví dụ "ý ngầm" G-004) nên độ chính xác bị thổi phồng (diễn giải) | Chỉ làm nhánh dự phòng |
| C: người khác chấm | Ngang D | Phụ thuộc người ngoài hệ thống, dự án không có bằng chứng có ai sẵn | Thấp | Người dùng tự chọn nếu muốn; không đặt mặc định |
| D: phiếu dạng văn bản trong chat | Giữ nguyên tiêu chí G3 | 0 USD; khoảng 30–40 phút người dùng cho 20 mẫu (ước tính), chia lượt; hạn không đổi (trước G2 đợt 1 lần 2) | Thấp nếu giữ nguyên văn rubric và chấm mù (PM-20261211-29) | Chọn |

## Phát hiện
| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261211-26 | Chính | Stakeholders | `docs/quy-trinh-du-an.md:192`; `approvals/dot-0/G-dot0-20261211.md:155` | Cách giảm rủi ro "người chấm không sẵn có" chỉ có "phiếu soạn sẵn"; phiếu chỉ có dạng file (HTML, CSV, MD) và link artifact, người dùng không mở được; dấu hiệu kích hoạt "chờ quá 1 buổi" đã xảy ra mà chưa ghi | Áp dụng D; thêm vào cách giảm: "phiếu đưa vào chat theo lượt nhỏ, người dùng trả lời PASS/FAIL" |
| PM-20261211-27 | Chính | Governance, phép đo | `docs/spec.md:157-160`; `.claude/agents/approval-advisor.md:53` | Phương án B đặt chỉ số AI làm thay kappa người; các phép kiểm đó đo độ nhất quán, không đo độ đúng, và người kiểm cùng họ với giám khảo | Không đổi tiêu chí G3 khi chưa có câu trả lời "không chấm" của người dùng. Nếu B kích hoạt: không gọi chỉ số mới là kappa hay "giám khảo đã kiểm định"; báo cuối và system card ghi nguyên văn giới hạn "giám khảo chưa được đối chiếu với người chấm" |
| PM-20261211-28 | Chính | Holistic, Scope | `CLAUDE.md` mục Duyệt và Uỷ quyền; `docs/quy-trinh-du-an.md:60-61`, `:69`, `:102`, `:162`, `:187`, `:192`; `docs/spec.md:158-160`; `.claude/agents/approval-advisor.md:53`, `:56`; `.claude/commands/orchestrator.md:17`; `.claude/agents/qa-reviewer.md:66`, `script-gen.md:55`, `executor.md:29`; `docs/istqb-ct-ai-v2.md:60`, `:85`; `docs/kickoff.md:67`, `:155`, `:440`; `docs/so-rui-ro.md:54` | Nếu B kích hoạt, khoảng 12 file nhắc kappa người là tiêu chí hoặc ngoại lệ Q-24; sửa thiếu thì tài liệu tự mâu thuẫn | Nhánh B làm trong 1 commit gồm mọi file trên, Q mới ở `q-and-a.md`, dòng mới ở `approvals/dieu-kien.md` thay DK-Q31-01 (1); ca biết đáp án: nhãn và lý do viết trước khi chạy, viết lại ca biên theo loại lỗi đã thấy (M-01, M-02, G-029, G-004) bằng câu mới, `qa-reviewer` soát nhãn, khoá SHA-256, ngưỡng đặt trước khi chạy |
| PM-20261211-29 | Nhỏ | Embed quality | `results/tmp/baseline-20261209-1442-j2/kappa/phieu-cham.md` | Đưa phiếu vào chat dễ làm sai phép đo nếu tóm tắt rubric, lộ kết luận giám khảo hoặc chép tay câu trả lời | Nhóm mẫu theo tiêu chí, rubric chép nguyên văn 1 lần mỗi nhóm; không hiện kết luận hay lý do của giám khảo; mỗi lượt khoảng 5 mẫu; người dùng trả lời dạng "1 PASS, 2 FAIL", được trả lời "?" khi không chắc (báo số mẫu bỏ trống); orchestrator ghi `phieu-cham.csv` bằng script, lưu nguyên văn tin nhắn trả lời ở file bằng chứng mới, `kappa.py` tính |
| PM-20261211-30 | Nhỏ | Stakeholders | Không áp dụng | Người dùng hỏi "vì sao cần coi"; báo tiến độ trước chưa giải thích lý do | Báo người dùng 4 dòng ở mục "Trả lời câu hỏi" kèm lượt mẫu đầu tiên, cùng 1 tin nhắn |

## Việc cần làm trước khi đi tiếp
1. `approval-advisor`: ghi kết luận theo uỷ quyền Q-24 (D chính, B dự phòng với điều kiện kích hoạt là người dùng trả lời không chấm); orchestrator ghi Q mới ở `q-and-a.md`.
2. Orchestrator: dựng phiếu chat theo PM-20261211-29 từ `phieu-cham.md` bằng script, gửi lượt đầu kèm phần trả lời (PM-20261211-30); thêm cách giảm vào `docs/quy-trinh-du-an.md:192` (PM-20261211-26).
3. Chỉ khi B kích hoạt: orchestrator làm PM-20261211-28 trong 1 commit, `qa-reviewer` soát.

## Cần người dùng quyết
| Việc | Vì sao | Đề xuất |
|---|---|---|
| Chấm 20 mẫu j2 qua chat (sau đó 30 mẫu đợt 1) | Chỉ người dùng làm được (Q-08, ngoại lệ Q-24) | Trả lời từng lượt khoảng 5 mẫu; trả lời "không chấm" thì nhánh B áp dụng, không hỏi thêm |
