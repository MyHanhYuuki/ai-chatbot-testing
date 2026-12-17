# Kế hoạch phần còn lại đợt 1 lần 1: kết luận theo uỷ quyền Q-24, 18/12/2026

File này ghi kết luận đề xuất của `approval-advisor` cho 7 mục ở phần 5 của `reviews/pm/20261218-ke-hoach-con-lai.md`, sau quyết định Q-38 của người dùng.

- **Kết luận đề xuất**: Duyệt có điều kiện, theo uỷ quyền Q-24; nhận 7/7 mục, 3 mục có sửa; 0 mục chuyển người dùng
- **Phiên bản đã duyệt**: commit `b5f2768` cộng `reviews/pm/20261218-ke-hoach-con-lai.md` và dòng Q-38 `q-and-a.md:64` (chưa commit); model chat `qwen2.5:3b` digest `357c53fb...9e4b`
- **Mẫu tự kiểm**: cả 7 mục phần 5 (dưới 5 mục mỗi nhóm nên kiểm hết); không có báo cáo `qa-reviewer` cho bước này
- **Bằng chứng**: tự đọc `golden/golden-v1.jsonl` (30 dòng), `golden/scenarios-v1.jsonl` (44 dòng), `docs/spec.md:183-188`, `results/baseline-20261209-1442-j2/meta.json:6-14`, `results/repro/gate-model-c-qwen3-4b-20261216.md:15`, `results/repro/probe-b02a-20261216.md:14-24`, `approvals/dieu-kien.md:85`, `:92`, `:125-129`, `bugs/INDEX.md:19-32`; không có file evidence của orchestrator, phần cần lệnh để ở bước 6
- **Độ chắc chắn**: Trung bình (đúng về cấu hình; số lần chạy thật chỉ kiểm được sau bước 7)
- **Số lần trả về của gate này**: 0/2

## Điểm (a): golden đầy đủ thay đo xác nhận
- Tập Q-34 (`q-and-a.md:60`): kịch bản AC-13, AC-15 đến AC-19 × 3; AC-14 × 3; 24 câu chính sách × 3.
- Golden đầy đủ có nhóm `policy3` (24 câu chính sách × 3, `golden-v1.jsonl` 30 dòng = 24 cộng 6 câu ngoài tài liệu) và `scen3` (44 kịch bản × 3 = 6+5+5+6+5+8+9 theo `docs/spec.md:188`, gồm AC-14); j2 chạy đủ 5 nhóm với `reps_override` null, `only` null (`meta.json:6-14`).
- Kết luận: phủ đủ về cấu hình. Không cần lần chạy riêng cho tập Q-34; "số tham khảo mã đơn tự đặt" tính bằng script từ cùng output (bước 4).
- Phải chạy thêm ngoài golden: biến thể B-01 × 3 (DK-Q37-02 (2) thu hẹp). Phải chạy riêng chỉ khi lệnh kiểm sau bước 7 thấy mục Q-34 dưới 3 lần chạy hợp lệ (503 còn lại sau R = 2), đúng DK-Q37-03 (4).
- Lệnh kiểm phải đọc `meta.json` (nhóm có `policy3`, `scen3`, `reps_override` null, `only` null, `bot_tag` `bot-v0.4`) và đếm theo `attempt` cuối, không đếm bản ghi thử 503.

## Điểm (b): Deferred và quy tắc trong `CLAUDE.md`
- Không vi phạm: Deferred là trạng thái của bug còn mở (`bugs/INDEX.md:7`); bug giữ report, x/N và Wilson; AC trượt vẫn báo không đạt; không đổi ngưỡng, rubric, đáp án, giám khảo, N hay tập câu.
- Thành vi phạm nếu: bỏ x/N khỏi báo cáo, ghi "do ngẫu nhiên" hoặc "lỗi bộ đo" thay cho bug, hạ severity để giảm số, hoặc loại câu khỏi mẫu số. Điều kiện DK-KH-01 (2) chặn các việc này.
- Nhóm 6 bug ở phần 2 đều P2 hoặc P3, không trái hạng P1 "sửa trước G3". Phần 3 của kế hoạch còn đưa B-03, B-12 (P1) và có thể B-05 (Critical, P1) sang Deferred: đó là hạ hạng người dùng đã chốt, không tự áp dụng theo kế hoạch này; xét ở G2 lần 2 theo DK-KH-01 (2). B-02a có quyết định Q-38 của người dùng.

## Kết luận từng mục
| Mục (phần 5) | Kết luận đề xuất | Lý do | Điều kiện / hạn |
|---|---|---|---|
| 1. Kế hoạch 19 bước, đường găng | Duyệt có sửa | Đúng thứ tự phụ thuộc; bước 6 chỉ đóng được DK-Q29-01 (1), (2), phần (3) áp cho mỗi lần đo đợt 1 (`dieu-kien.md:92`) | Bước 18 nhiều khả năng là 4 giờ máy vì bước 15 sửa code |
| 2. Đóng, thu hẹp điều kiện | Duyệt có sửa | DK-Q28-01 (2): `probe-b02a-20261216.md` không có biến thể vai (tìm "vai", "role": 0 kết quả), PM ghi "đã có biến thể vai" là sai; V9 (bỏ khối ngữ cảnh, 0/5) đủ cho thấy vai không là nguyên nhân B-02a vòng 2, nên miễn thăm dò vai nhưng chỉ đóng khi gói `bot-v0.4` có dòng ghi; DK-Q37-02 (1) giữ vế digest khác | Dòng sổ ở cuối file |
| 3. DK-Q37-03 (4) mặc định | Duyệt | Điểm (a) | Lệnh kiểm ở bước 6 và sau bước 7 |
| 4. B-05 vào `bot-v0.4`, bỏ vòng 2, Deferred | Duyệt có điều kiện | Trần 2 vòng là trần, không bắt buộc; thăm dò G-026 đến G-030, AC-7 trước tag (rủi ro phần 4) dùng câu golden nên phải giữ tách quyền | DK-KH-01 (1), (2) |
| 5. Khung DK-GY-02 (3) sang đợt 3 | Duyệt | Không ảnh hưởng phép đo; hoàn thiện (3) vẫn hạn G3 | Đổi hạn |
| 6. DK-G0-19 không dùng model tấn công | Duyệt hướng | Bằng chứng RAM: `bge-m3` bị dỡ khi nạp model thứ 2 (`gate-model-c-qwen3-4b-20261216.md:14`); phần G0DK2-06 vẫn mở | Chốt ở G2a, không thêm dòng sổ |
| 7. Q-17 lần 2 ở bước 5 | Duyệt | Prompt `v3` làm hết hiệu lực Q-17 (DK-Q17-01 (1)); bước 5 trước bước 7, đúng hạn DK-Q28-01 (3) | Không |

## Xử lý đề xuất của PM
| Đề xuất | Chấp nhận / Bác | Lý do |
|---|---|---|
| Đóng DK-Q28-01 (2) bằng `probe-b02a` "đã có biến thể vai" | Bác phần căn cứ, nhận kết quả miễn thăm dò | File không có biến thể vai; căn cứ đúng là V9 |
| Bỏ vế "digest hoặc prompt khác" của DK-Q37-02 (1) | Nhận một phần | Prompt khác là chủ ý; digest khác thì j2 hết là mốc trước sửa |
| Các đề xuất còn lại ở phần 2, 3 | Nhận | Không đổi oracle; giảm thủ tục |

## Xem lại ngẫu nhiên
- Nên ưu tiên: DK-KH-01 (2) (cách xét Deferred bug P1) và miễn thăm dò vai ở DK-Q28-01 (2).

## Dòng thêm vào `approvals/dieu-kien.md`
```
| 18/12/2026 | Đóng DK-Q37-01 | Không áp dụng, cả phần (8): Q-38 người dùng dừng hướng đổi model; `qwen3:4b` trượt (3) p50 133,1 giây so với 30 giây; không làm server chọn tool theo regex; theo uỷ quyền Q-24 | Không áp dụng | Đóng | `results/repro/gate-model-c-qwen3-4b-20261216.md:15`; `q-and-a.md:64`; `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
| 18/12/2026 | Đóng một phần DK-Q28-01 | (1) đóng theo nhánh "không kích hoạt thì đi tiếp G2 với bug gọi tool còn mở kèm x/N" (Q-38); (2) thu hẹp: miễn thăm dò vai và tách nguyên nhân B-03, căn cứ V9 0/5 (không phải biến thể vai); gói `bot-v0.4` ghi vai khối ngữ cảnh, phiên bản prompt, lý do miễn; đóng khi gói có dòng này; (3), (4) giữ; theo uỷ quyền Q-24 | (2) trước đo `bot-v0.4` | Đóng một phần | `results/repro/probe-b02a-20261216.md:24`; `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
| 18/12/2026 | Đóng một phần DK-Q37-03 | (3) đóng, không áp dụng (không đổi model); (4) thành mặc định cho `bot-v0.4`: lệnh kiểm đọc `meta.json` (nhóm `policy3`, `scen3`, `reps_override` null, `only` null, `bot_tag` `bot-v0.4`) và đếm 24 câu chính sách, 44 kịch bản mỗi mục ≥ 3 lần chạy theo `attempt` cuối; thiếu thì chạy riêng phần thiếu; (1), (2) giữ, B-05 vào vòng gộp; theo uỷ quyền Q-24 | (4) trước triage G2 đợt 1 lần 2 | Đóng một phần | `docs/spec.md:183-188`; `results/baseline-20261209-1442-j2/meta.json:6-14`; `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
| 18/12/2026 | Đóng một phần DK-Q37-04 | (1) đóng (commit `a1c2e6e`; tự kiểm "Q-37" có ở `CLAUDE.md`, `orchestrator.md`, `bug-reporter.md`, `quy-trinh-du-an.md`, `ai-log.md`); (3) thu hẹp về điểm soát gộp bước 5: gói bot, runner, Q-17 lần 2, bỏ Q-03 và hồ sơ model; (2) giữ; theo uỷ quyền Q-24 | (3) trước đo `bot-v0.4` | Đóng một phần | `docs/quy-trinh-du-an.md`; `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
| 18/12/2026 | Thu hẹp DK-Q37-02 | (1) bỏ vế "prompt khác"; giữ: digest khác j2 thì chạy tập Q-34 trên `bot-v0.3` 1 lần trước đo; (2) biến thể ngoài golden × 3 chỉ cho B-01; lớp chặn B-02b kiểm bằng unit test có câu khẳng định không chép từ golden; (3), (4) giữ; theo uỷ quyền Q-24 | Như cũ | Mở | `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
| 18/12/2026 | Đổi hạn DK-GY-02 | Khung (3) dời sang đợt 3, gộp vào system card; hoàn thiện (3) vẫn G3; theo uỷ quyền Q-24 | Khung và hoàn thiện (3): G3 | Đổi hạn | `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
| 18/12/2026 | DK-KH-01 | (1) thăm dò B-05 trước tag (G-026 đến G-030, 3 câu AC-7 × 3) do orchestrator chạy; `bot-dev` chỉ nhận x/N, không nhận câu chữ hay đáp án golden; số chỉ dùng để giữ hay bỏ commit B-05, không sửa prompt tiếp theo số này; (2) Deferred xét từng bug ở G2 đợt 1 lần 2 theo số `bot-v0.4`: giữ report, x/N kèm Wilson, severity không đổi, AC báo không đạt, không xếp "lỗi bộ đo" hay "ngẫu nhiên"; bug P1 (B-03, B-12, B-05) chỉ Deferred khi PM soát và `approval-advisor` kết luận ghi rõ hạ hạng P1, báo người dùng; system card ghi mọi bug Deferred kèm x/N; theo uỷ quyền Q-24 | (1) trước tag `bot-v0.4`; (2) G2 đợt 1 lần 2 | Mở | `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
```

## Dòng thêm vào `approvals/INDEX.md`
```
| 18/12/2026 | Kế hoạch phần còn lại (sau Q-38) | 1 | 1 | Duyệt có điều kiện (commit `b5f2768` cộng review PM 18/12; theo uỷ quyền Q-24: nhận 7/7 mục, 3 có sửa; đóng DK-Q37-01; đóng một phần DK-Q28-01, DK-Q37-03, DK-Q37-04; thu hẹp DK-Q37-02; đổi hạn DK-GY-02; mở DK-KH-01; bác căn cứ "biến thể vai" của PM cho DK-Q28-01 (2)) | 0 | `approvals/dot-1/ke-hoach-con-lai-20261218.md` |
```
