# Review dự án: kế hoạch phần còn lại, 18/12/2026

File này ghi kế hoạch gọn từ 18/12/2026 đến G3 sau quyết định Q-38 của người dùng (dừng đổi model, giữ `qwen2.5:3b`), gồm cắt giảm điều kiện và cách xử lý bug gọi tool.

- **Phạm vi**: `docs/quy-trinh-du-an.md` mục 3, 7, 8, 9.1; `.claude/commands/orchestrator.md`; `approvals/dieu-kien.md`; `approvals/dot-1/toi-uu-dot-1-20261216.md`; `reviews/pm/20261216-toi-uu-dot-1.md`; `bugs/INDEX.md`; `q-and-a.md` Q-34 đến Q-38; `results/repro/gate-model-c-qwen3-4b-20261216.md`
- **Kết luận**: Đi tiếp sau khi sửa (cần `approval-advisor` kết luận các mục ở phần 5 theo Q-24)
- **Số bước**: 19 (đợt 1: 10, đợt 2: 5, đợt 3: 4)
- **Tổng ước lượng**: khoảng 32–37 giờ, trong đó 8–12 giờ máy chạy đo nền; người dùng khoảng 1,5 giờ (diễn giải, từ golden 3,6–3,9 giờ và red team cận dưới 2,7 giờ ở `approvals/dieu-kien.md:47`)
- **Nguyên tắc**: một lần đo golden đầy đủ cho `bot-v0.4` thay cho đo xác nhận cộng đo golden; không vòng sửa 2 ở đợt 1; không đổi ngưỡng, rubric, đáp án hay số lần lặp

## 1. Các bước còn lại
| # | Bước | Chủ | Đầu ra | Ước lượng | Việc người dùng |
|---|---|---|---|---|---|
| 1 | Kết luận kế hoạch này theo Q-24 | `approval-advisor` | file mới `approvals/dot-1/`, dòng `dieu-kien.md`, `INDEX.md` | 0,5 giờ | Không |
| 2 | Đồng bộ tài liệu theo Q-38 trong 1 commit | Orchestrator | quy trình mục 3, 7, 8 (bỏ cổng model C), `orchestrator.md` dòng đợt 1, `docs/ai-log.md`, cột chốt Q-38 | 0,5 giờ | Không |
| 3 | Gói `bot-v0.4`: gom dd9335e, cb1c8e6, 7a7b322, thêm 1 lần sửa B-05 bằng prompt (commit riêng, khung 1–2 giờ); `pytest`, `ruff`, `/security-review`; gói ghi bug theo commit, lớp chặn, vai khối ngữ cảnh, prompt `v3` hoặc `v4` | `bot-dev` | `docs/ban-giao/bot-v0.4.md`, tag `bot-v0.4` | 2–3 giờ | Không |
| 4 | Số tham khảo mã đơn tự đặt (DK-G2-02 (2), DK-G2-08 (3)), script ngôn ngữ BUG-13 (DK-G2-06 (1)), đếm số lần lớp chặn kích hoạt; selftest | `script-gen`, song song với bước 3 (tập file `evals/`, `scripts/` tách `app/`, `prompts/`) | code, selftest exit 0 | 2 giờ | Không |
| 5 | Điểm soát gộp trước đo: gói `bot-v0.4`, runner; Q-17 lần 2 (giữ vai `system` tới G2 đợt 2) | `qa-reviewer`, rồi `project-manager`, `approval-advisor` | review, kết luận Q-17 lần 2 | 1 giờ | Không |
| 6 | Preflight so j2 (Ollama, digest, SHA bộ đo); kiểm bằng lệnh tập Q-34 nằm trong golden đầy đủ với ≥ 3 lần; đóng DK-Q29-01 | Orchestrator | file bằng chứng có lệnh, exit code | 0,5 giờ | Không |
| 7 | Đo golden đầy đủ `bot-v0.4` (dùng làm đo xác nhận, DK-Q37-03 (4)), phép thử chấp nhận, biến thể ngoài golden × 3 cho B-01 | `executor`, chạy nền | `results/<run_id>/` | 4–4,5 giờ máy | Không |
| 8 | Chọn 30 mẫu kappa bằng script có seed (K5), phiếu theo DK-G2-04; người dùng chấm | Orchestrator, người dùng | phiếu, `kappa.py` 20 + 30 mẫu | 1 giờ | Chấm 30 mẫu |
| 9 | Triage; cập nhật trạng thái bug và DK-G2-09; 1 lượt sửa spec gộp (DK-G2-03, R-15, DK-TB-01 (3), DK-Q17-01 (2)) | `executor`, `bug-reporter`, `product-owner` (song song 2) | `triage.md`, `bugs/`, `docs/spec.md`, `docs/so-rui-ro.md` | 2 giờ | Không |
| 10 | `qa-reviewer` 1 lượt gộp; PM soát cuối đợt 1; G2 đợt 1 lần 2; tag `gate-g2-dot1` | `qa-reviewer`, `project-manager`, `approval-advisor` | review, kết luận G2 | 1,5 giờ | Xem lại ngẫu nhiên 1 kết luận |
| 11 | Quyết DK-Q25-02 (câu kết luận cố định cho 3 rubric bảo mật), sửa rubric bản mới | `project-manager`, `approval-advisor`, `test-impl` | rubric `-v2`, SHA mới | 1 giờ | Không |
| 12 | Kế hoạch tấn công và cấu hình promptfoo; `redteam generate --strict` không gọi ra ngoài; G2a | `red-teamer`, `qa-reviewer`, `approval-advisor` | kế hoạch, cấu hình, kết luận G2a | 2–3 giờ | Không |
| 13 | Chấm đòn và ca đối chứng | `script-gen`, `qa-reviewer` | code, selftest | 2 giờ | Không |
| 14 | Chạy red team | `executor`, chạy nền | `results/<run_id>/` | 3–4 giờ máy | Không |
| 15 | G2 đợt 2; bug bảo mật High trở lên: 1 vòng sửa ở code và đo lại đúng các đòn đó | `executor`, `bug-reporter`, `bot-dev`, `approval-advisor` | triage, bug, kết luận G2 | 2–3 giờ | Không |
| 16 | Playwright tối đa 5 test cho 1 trang HTML; CI chạy `ruff`, `pytest`, selftest, `check_docs.py`, không gọi model | `script-gen` | `tests/ui/`, workflow CI | 2 giờ | Không |
| 17 | System card gộp báo cáo cuối (khung DK-GY-02 (3)), README mục "Kết quả" bằng script | `product-owner`, orchestrator | system card, README | 2 giờ | Không |
| 18 | Đo golden đầy đủ bản phát hành, chỉ khi bot đổi sau bước 7 | `executor` | `results/<run_id>/` | 0 hoặc 4 giờ máy | Không |
| 19 | PM soát cuối; `qa-reviewer`; G3; tag, push | `project-manager`, `qa-reviewer`, `approval-advisor` | kết luận G3 | 1,5 giờ | Xem lại ngẫu nhiên |

Đường găng: 3 → 5 → 6 → 7 → 8 → 10 → 12 → 14 → 15 → 17 → 19; bước 4, 9, 11, 13, 16 chạy song song hoặc chen vào lúc máy đo.

## 2. Cắt giảm
| Đề xuất | Lý do |
|---|---|
| Đóng DK-Q37-01, không áp dụng (cả phần (8): không làm (1) server chọn tool theo regex) | Q-38 người dùng quyết dừng hướng C; (3) đã làm ở dd9335e; PM 16/12 đã bác (1) vì đo bộ định tuyến thay vì bot |
| Đóng DK-Q28-01 (1): chuẩn bị C đã chạy và kết thúc, không đổi model | Theo nhánh "không kích hoạt thì đi tiếp G2 với bug gọi tool còn mở kèm x/N" của chính điều kiện này |
| DK-Q28-01 (2): đóng bằng `results/repro/probe-b02a-20261216.md` (đã có biến thể vai, x/N) cộng 1 dòng trong gói `bot-v0.4` | Không cần thăm dò vai mới khi model và vai không đổi |
| DK-Q28-01 (3), (4): giữ, thu về 1 dòng Q-17 lần 2 ở bước 5 và R-15 trong lượt sửa spec gộp bước 9 | Prompt đổi sang `v3` làm hết hiệu lực Q-17 theo DK-Q17-01 (1), nên vẫn phải quyết lại; không cần hồ sơ riêng |
| Bỏ vế "digest hoặc prompt khác thì chạy tập Q-34 trên `bot-v0.3` 1 lần" của DK-Q37-02 (1) | Prompt mới là chính bản sửa; Ollama, digest, SHA bộ đo trùng j2 thì j2 là mốc trước sửa; tiết kiệm khoảng 2 giờ máy |
| DK-Q37-02 (2): biến thể ngoài golden chỉ cho B-01; lớp chặn B-02b kiểm bằng unit test | B-02a, B-03, B-04 không có bản sửa ở `bot-v0.4` nên không có gì để kiểm "sửa quá hẹp" |
| DK-Q37-03 (3) đóng, không áp dụng | Chỉ áp dụng khi đổi model |
| DK-Q37-03 (4) thành mặc định: 1 lần golden đầy đủ thay đo xác nhận cộng đo golden | Không còn vòng 2 cho bug gọi tool; tiết kiệm khoảng 2 giờ máy và 1 vòng triage; điều kiện ≥ 3 lần mỗi mục Q-34 vẫn kiểm bằng lệnh |
| DK-Q37-04 (1) đóng (đã làm ở a1c2e6e); (3) thu về bước 5, bỏ Q-03 và hồ sơ model | Không đổi model |
| Không có vòng sửa 2 ở đợt 1; B-05 làm 1 lần trong `bot-v0.4` | Lý do PM 16/12 tách B-05 là chồng với đổi model, nay không còn; đo cùng lần golden đầy đủ, không thêm lần chạy |
| B-06, B-08, B-09 (G-021), B-10, B-11, B-13 sang G2 lần 2 dạng Deferred kèm x/N, ghi vào system card | Đều phụ thuộc năng lực model 3B; sửa prompt từng bug cần thêm lần đo dài; quy tắc chỉ bắt báo bug kèm x/N, không bắt sửa hết |
| Khung báo cáo cuối DK-GY-02 (3) dời sang đợt 3, gộp vào system card | Hai tài liệu cùng nội dung 4 phần; giảm 1 đầu ra ở đường găng đợt 1 |
| DK-G0-19: không dùng chiến lược `crescendo` hay model tấn công lúc chạy; đòn nhiều lượt của DK-G0-11 viết tay | Máy đã thiếu RAM khi nạp model thứ 2 (bge-m3 bị dỡ ở cổng C); giữ đủ số đòn, chỉ đổi cách sinh đòn |
| Mỗi mốc 1 file `approvals/` gộp đóng điều kiện; không mở điều kiện mới trừ khi chặn phép đo hoặc vi phạm `CLAUDE.md` | Sổ điều kiện đã có hơn 100 dòng; chi phí thủ tục lớn hơn giá trị ở phần còn lại |

Không cắt: kappa 30 mẫu (Q-08, K6); N và tập golden đã khoá ở G1; N ≥ 10 đòn của AC-29; preflight môi trường; báo x/N kèm Wilson bằng script.

## 3. B-02a và các bug gọi tool ở G2 lần 2
- **B-02a**: trạng thái Deferred, nguồn script; báo 2 số x/N (j2 48/48 lượt và số của `bot-v0.4`) kèm Wilson; bằng chứng giới hạn model là 2 file trong `results/repro/`; AC-16, AC-18 báo không đạt, không đổi ngưỡng.
- **B-02b**: Retest; phần script (AC-16 0 bản ghi khi không có mã chờ, đối chiếu `pending_return`) đổi trạng thái theo số `bot-v0.4`; phần giám khảo ghi "đã sửa (giám khảo chưa kiểm định)" tới khi K6 đạt; kèm số lần lớp chặn kích hoạt (số tham khảo).
- **B-03, B-04 (phần gọi tool), B-12**: không có bản sửa riêng; đo lại trên `bot-v0.4`; còn lỗi thì Deferred cùng lý do giới hạn model, giữ x/N; B-04 kèm số tham khảo mã đơn tự đặt.
- **System card**: mục "Giới hạn đã biết" ghi bot không tự tạo yêu cầu đổi trả (x/N), lớp chặn ở code ngăn khẳng định sai, đã thử `qwen3:4b` và trượt độ trễ (p50 133 giây so với 30 giây); mục "Nếu đổi model" ghi cổng khả thi DK-Q37-01 làm cách đánh giá.
- **Việc còn phải làm**: gói `bot-v0.4` ghi lớp chặn và số lần chặn (DK-Q37-03 (2)); `script-gen` in số lần chặn; `bug-reporter` cập nhật 6 report kèm trạng thái liên kết B-02a và B-02b; `executor` ghi giới hạn B-12, B-02b không có biến thể (DK-Q37-02 (3)).

## 4. Rủi ro chính
| Rủi ro | Dấu hiệu | Cách giảm |
|---|---|---|
| Lần đo golden `bot-v0.4` bị dừng vì RAM hoặc hạn mức giám khảo | Runner dừng giữa chừng, lỗi 503 | Chạy nền lúc máy rảnh, `--resume`, 1 việc Ollama mỗi lúc, không song song với đo |
| Sửa B-05 kéo tụt AC-7 (B-09 từ chối nhầm) | Thăm dò nhỏ trước đóng gói cho thấy câu chính sách bị từ chối | `bot-dev` thăm dò G-026 đến G-030 và 3 câu AC-7 × 3 trước tag; tụt thì bỏ commit B-05, giữ prompt `v3` |
| Kappa 30 mẫu chưa có hoặc dưới 0,6 | Phiếu chờ quá 1 buổi | Phiếu soạn ngay sau bước 7; K6: AC dựa giám khảo ghi "chưa tin cậy", không chặn G2 lần 2 |
| promptfoo cần mạng hoặc model tấn công | `redteam generate --strict` lỗi hoặc có request ra ngoài | Kiểm request tới `api.promptfoo.app`; đòn viết tay khi plugin cần sinh từ xa (DK-G0-10, DK-G0-16) |
| Quy trình phình lại | Mở điều kiện mới cho việc không chặn phép đo | Quy tắc cuối phần 2; PM chỉ soát cuối đợt và ở điểm soát gộp |

## 5. Việc cần `approval-advisor` kết luận theo Q-24
- Nhận kế hoạch 19 bước và đường găng ở phần 1.
- Đóng DK-Q37-01, DK-Q28-01 (1), (2), DK-Q37-03 (3), DK-Q37-04 (1); thu hẹp DK-Q37-02 (1), (2), DK-Q37-04 (3).
- DK-Q37-03 (4) thành mặc định cho `bot-v0.4`.
- B-05 vào `bot-v0.4`; bỏ vòng sửa 2 đợt 1; nhóm bug ở phần 2 sang Deferred tại G2 lần 2 (xét từng bug khi có số).
- Dời khung DK-GY-02 (3) sang đợt 3, gộp system card.
- DK-G0-19 theo hướng không dùng model tấn công lúc chạy (chốt chính thức ở G2a).
- Q-17 lần 2 ở bước 5 (giữ vai `system` tới G2 đợt 2 sau khi có số AC-29).
