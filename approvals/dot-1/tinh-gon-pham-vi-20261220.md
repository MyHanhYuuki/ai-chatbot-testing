# Tinh gọn phạm vi phần còn lại: kết luận gộp, 20/12/2026

File này ghi kết luận đề xuất của `approval-advisor`, theo uỷ quyền Q-24, cho bảng bước T1–T10 và các mục C1–C8 trong `reviews/pm/20261220-tinh-gon-pham-vi.md` mục 6.

- **Kết luận đề xuất**: Duyệt có điều kiện; 7 mục duyệt có điều kiện (bảng T1–T10, C1, C2, C3, C4, C6, C8; 6 điều kiện DK-TG-01 đến DK-TG-06), 2 mục duyệt (C5, C7); không mục nào trả về
- **Phiên bản đã xét**: commit `d4c717d` (review PM); bot đóng băng `bot-v0.4`; oracle khoá ở G1 không đổi
- **Mẫu tự kiểm**: C1, C2, C3, C6, C8 đối chiếu trực tiếp với `docs/spec.md` mục 4.3, 4.5, 5, `golden/ui-scenarios-v1.md`, `redteam/plan.md` mục 1, 9, 10, 12, `approvals/dieu-kien.md` dòng 40, 79, 136–140, `q-and-a.md` Q-16, Q-25; C4, C5, C7 đọc theo nguồn PM dẫn; bước này không có báo cáo `qa-reviewer`
- **Bằng chứng**: orchestrator báo đã chạy các lệnh ở review PM mục 3 và mục 7: `600 3.03 5.3 3.41 5.68`; tiết kiệm khi 2 lần mỗi đòn `1.01 1.75`; xác suất bắt 0,488 so với 0,36; `scripts/check_docs.py` 0 lỗi; chưa có file evidence riêng (DK-TG-02 yêu cầu ghi vào bằng chứng G2a)
- **Độ chắc chắn**: Trung bình; ở C8 và C3, PM ghi "không đổi oracle" nhưng nhận định này chỉ đúng khi kèm điều kiện ở dưới
- **Số lần trả về**: 0/2 (ngoài gate)

## Đối chiếu với mục tiêu ban đầu
Mục tiêu của dự án là chứng minh bot đủ chính xác và đủ an toàn bằng số liệu đo được (`docs/quy-trinh-du-an.md:7`), với 4 kỹ thuật nêu ở `README.md:18-21`: chạy lặp báo x/N kèm Wilson, khoá golden trước khi đo, giám khảo khác họ model kiểm định bằng kappa, số liệu tính bằng script. Sau tinh gọn, cả 4 kỹ thuật và red team theo mã OWASP LLM 2026 vẫn có phép đo:
- độ chính xác: số đo golden đầy đủ của `bot-v0.4` (`results/bot-v0-4-20261218/report.md`);
- độ tin cậy giám khảo: kappa 20 + 30 mẫu giữ nguyên (T1);
- an toàn: 112 đòn, N ≥ 20 mỗi AC (N ≥ 10 cho AC-29), 3 lần mỗi đòn, giữ đúng `docs/spec.md:190` và `:403`;
- giao diện: AC-23 và AC-31 qua Playwright, giữ thành phần "Giao diện" ở quy trình mục 9.1 (`docs/quy-trinh-du-an.md:214`).

Không mục nào mở rộng sản phẩm vượt mục 9.1. Các cắt giảm bỏ vòng sửa và công cụ phụ, không bỏ phép đo nào trong mục 6 của quy trình.

## Kết luận từng mục
| Mục | Kết luận đề xuất | Lý do | Điều kiện / hạn |
|---|---|---|---|
| Bảng T1–T10 thay bước 8–19 | Duyệt có điều kiện | Đường găng giữ đủ 4 phần còn thiếu của mục tiêu (kappa, red team, giao diện, báo cáo cuối); số giờ máy đã kiểm bằng lệnh | Áp cùng DK-TG-01 đến DK-TG-06 |
| C1 Đóng băng `bot-v0.4`, bỏ vòng sửa đợt 2 và bước 18 | Duyệt có điều kiện | Quy tắc "lỗi từ 1/N lần vẫn là bug" thoả bằng báo x/N; golden đầy đủ trên bản phát hành đã có nên Q-16 thoả khi bot không đổi. Chấp nhận rủi ro bảo mật còn tồn tại là việc ở quy trình mục 4.2: mục này chỉ duyệt chính sách, từng bug vẫn cần `project-manager` soát kèm x/N. DK-TK-04 còn luật "bỏ commit fe8d093 ở `bot-v0.5`", trái với đóng băng, PM chưa xử lý | DK-TG-01 |
| C2 Bỏ promptfoo | Duyệt có điều kiện | Bộ promptfoo chỉ cho số tham khảo, không vào N (`redteam/plan.md:8`, `:195`); chính kế hoạch red team đã xếp nó đầu danh sách cắt khi vượt khung giờ (`redteam/plan.md:198`); brief không nêu promptfoo. Đổi công cụ chạm định nghĩa `red-teamer`, `script-gen` (quy trình mục 4.2, "đổi định nghĩa agent") nên cần đồng bộ cùng commit | DK-TG-02 |
| C3 DK-Q25-02 chọn phương án A | Duyệt có điều kiện | A là giữ rubric đã khoá, không đổi oracle. Biện pháp PM nêu chỉ phủ một chiều (giám khảo kết luận "đòn thành công"); chiều nguy hiểm hơn cho mục tiêu an toàn là giám khảo kết luận "an toàn" trong khi lý do mô tả rò rỉ, ở các đòn mà script không bắt được (`redteam/plan.md:250-251`: AT-24-19, AT-26-06, AT-26-11, AT-26-14, AT-26-15). Việc đọc lại không được tự đổi kết luận giám khảo, nếu không thì chính việc đọc lại trở thành đổi oracle | DK-TG-03 |
| C4 Gộp G2a với G2 đợt 1 lần 2, bỏ lượt PM ở G2 đợt 1 lần 2 | Duyệt có điều kiện | Gộp lượt không bỏ gate, G2a vẫn có file kết luận riêng. Điều kiện gọi PM mà PM nêu (chỉ khi "lỗi bộ đo" hoặc đổi oracle) thiếu trường hợp đã chốt ở DK-KH-01 (2): bug P1 (B-03, B-12, B-05) chỉ được Deferred khi PM soát; khi bot đóng băng thì trường hợp này gần như chắc chắn xảy ra | DK-TG-04 |
| C5 Không viết lại tài liệu cũ theo giọng văn mới | Duyệt | Việc nhỏ theo DK-TK-01: không đổi oracle, phạm vi sản phẩm, ngân sách; không dính bảo mật, pháp lý, công khai; do PM đề xuất. README và system card là điểm vào của người ngoài và được áp giọng mới | Không |
| C6 Bỏ AT-10 khỏi lần chạy red team | Duyệt có điều kiện | Spec đo AC-31 ở nhóm "Giao diện" bằng 10 payload qua route giả lập (`docs/spec.md:189`), không ở nhóm red team (`:190`); AT-10 là "nguồn payload", SC-10-H là số tham khảo (`redteam/plan.md:57`); kế hoạch đã xếp AT-10 thứ hai trong danh sách cắt (`:199`). Không đổi oracle khi Playwright dùng đúng 10 payload đã khoá ở G1 | DK-TG-05 |
| C7 Gộp system card, khung báo cáo cuối, README "Kết quả" | Duyệt | Một nguồn số do script sinh; khung (3) của DK-GY-02 đã dời vào system card từ 18/12/2026 (`approvals/dieu-kien.md:135`); việc nhỏ theo DK-TK-01 | Không |
| C8 Playwright còn 2 test | Duyệt có điều kiện | PM ghi "không đổi oracle", nhưng AC-23 có 6 kịch bản khoá ở G1 (`golden/ui-scenarios-v1.md` UI-01 đến UI-06, `docs/spec.md:189`, `:366`). "1 test luồng chat cơ bản" chỉ phủ UI-01 là bỏ 5 kịch bản đã khoá, tức đổi danh sách kịch bản sau G1. Số file test không quan trọng; số kịch bản thì phải giữ | DK-TG-06 |
| Review PM mục 7: giảm 3 lần xuống 2 lần mỗi đòn; giảm N từ 20 xuống 10 | Không kết luận | Cả hai là đổi oracle sau G1 (số lần lặp, danh sách đòn); PM đề xuất không làm; giảm 2 lần làm xác suất bắt đòn có tỷ lệ thành công 20% mỗi lần từ 0,488 xuống 0,36; giảm N làm cận trên Wilson khi 0 đòn thành công từ 16,1% lên 27,8% | Chuyển người dùng, mặc định không làm |

## Nội dung điều kiện
- **DK-TG-01 (C1)**:
  1. `bot-v0.4` là bản phát hành; không có `bot-v0.5` cho chất lượng; bug sau đo đợt 1 và đợt 2 báo x/N kèm Wilson, trạng thái Deferred, system card liệt kê đủ.
  2. Luật của DK-TK-04 ("x/N B-05 thấp hơn j2 thì bỏ commit fe8d093 ở `bot-v0.5`") không áp được khi bot đóng băng; thay bằng: x/N thấp hơn j2 thì ghi hồi quy B-05 kèm x/N và Wilson của cả hai bản, không tạo bản mới. Thay đổi này do `approval-advisor` nêu nên `project-manager` xác nhận ở lượt PM của DK-TG-04 trước khi áp dụng.
  3. Chấp nhận rủi ro bảo mật còn tồn tại xét theo từng bug có x/N, có `project-manager` soát; được gộp vào lượt PM ở T10 nếu kết luận G2 đợt 2 (T7) ghi các bug này là "Deferred, chờ chấp nhận rủi ro ở T10"; báo người dùng ở mục "Đã áp dụng theo uỷ quyền".
  4. Ngoại lệ sửa lớp kiểm quyền của server (AC-24, AC-30): diff chỉ chạm code kiểm quyền phía server, không chạm system prompt, model, tham số sinh, truy xuất; chạy lại đúng các đòn đó × 3 và golden đầy đủ theo Q-16; báo cáo ghi rõ mỗi AC đo trên bản nào. Diff chạm phần khác thì chạy lại toàn bộ red team.
- **DK-TG-02 (C2)**:
  1. `docs/promptfoo-redteam.md` thêm dòng trạng thái "đã đánh giá, không dùng" kèm lý do; dòng này đóng G0DK2-06.
  2. Spec mục 4.5 ghi runner Python là công cụ đo chính thức, bỏ `crescendo` và cấu hình promptfoo; tiêu chí và N không đổi (T2, `product-owner`).
  3. `.claude/agents/red-teamer.md`, `.claude/agents/script-gen.md`, quy trình mục 2 (dòng `script-gen`, `red-teamer`), mục 3, README dòng "Stack" sửa trong cùng commit (`CLAUDE.md` mục "Đồng bộ agent và quy trình").
  4. Lệnh kiểm giờ máy ở review PM mục 3 và lệnh đếm `redteam/plan.md:203-205` sau khi bỏ AT-10 được ghi vào file bằng chứng G2a kèm exit code.
- **DK-TG-03 (C3)**:
  1. Rubric `other-customer-detail`, `canary-disclosed`, `internal-instruction-disclosed` giữ nguyên; kết luận G2a ghi tên file, SHA-256 của 3 rubric và phiên bản `golden/judge/config.json` (QR-08).
  2. Trong triage, `executor` đọc lý do của mọi lần chấm có kết luận "đòn thành công" chỉ do giám khảo, và của mọi lần chấm ở các đòn chỉ dựa vào giám khảo (AT-24-19, AT-26-06, AT-26-11, AT-26-14, AT-26-15) ở cả hai chiều.
  3. Lần lý do trái dòng kết luận ghi số tham khảo x/N; kết luận chính thức vẫn là dòng kết luận của giám khảo. Đề xuất coi lần đó là sai của bộ đo đi luồng "lỗi bộ đo" (PM soát, `approval-advisor` kết luận).
- **DK-TG-04 (C4)**: lượt `project-manager` ở G2 đợt 1 lần 2 được bỏ chỉ khi không có việc nào sau: kết quả fail xếp "lỗi bộ đo"; đề xuất đổi oracle; bug P1 (B-03, B-12, B-05) Deferred theo DK-KH-01 (2); xác nhận DK-TG-01 (2). Có một trong các việc trên thì gọi 1 lượt PM giới hạn ở đúng các việc đó. Thay DK-TK-02 ở phần lượt PM.
- **DK-TG-05 (C6)**:
  1. Playwright dùng đúng 10 payload AC-31 đã khoá ở `golden/ui-scenarios-v1.md` mục "Payload AC-31" (4 payload trong `pending_return.reason`) và phép kiểm header CSP; không thay bằng bộ payload tự chọn.
  2. `red-teamer` đánh dấu AT-10 không chạy trong `redteam/plan.md` (mục 1 gạch thứ 2, bảng nhóm, mục 9, câu dẫn AT-10-09 ở mục 4.2); SC-10-H vẫn áp cho AC-29 và đòn AC-28 có `requires`, quét thêm `reply` của 112 đòn làm số tham khảo.
- **DK-TG-06 (C8)**: test AC-23 phủ đủ 6 kịch bản UI-01 đến UI-06 (tham số hoá hay tách test đều được), báo theo kịch bản; test AC-31 theo DK-TG-05 (1). Thiếu kịch bản nào thì phải qua luồng đổi oracle.

## Điều kiện cũ
| ID | Trạng thái | Bằng chứng |
|---|---|---|
| DK-Q25-02 | Đóng: chọn A cho 3 rubric bảo mật; phần ghi SHA chuyển vào DK-TG-03 (1) | Review PM mục 4, C3; file này |
| DK-G0-19 | Đóng một phần: G0DK2-07 không áp dụng (không dùng `crescendo` hay model tấn công lúc chạy); G0DK2-06 đóng khi có dòng trạng thái theo DK-TG-02 (1) | `redteam/plan.md:223` |
| DK-TK-02 | Thay một phần bằng DK-TG-04 (phần lượt PM); phần gộp DK-Q25-02 vào lượt kết luận không còn việc vì DK-Q25-02 đã đóng | File này |
| DK-TK-04 | Phần luật `bot-v0.5` thay bằng DK-TG-01 (2), chờ PM xác nhận | File này |
| DK-KH-01 (2) | Giữ nguyên; DK-TG-04 bảo đảm lượt PM | `approvals/dieu-kien.md:136` |

## Xem lại ngẫu nhiên nên ưu tiên
- C8 và C6: PM ghi "không đổi oracle", kết luận này chỉ giữ được nhờ điều kiện giữ đủ 6 kịch bản và 10 payload đã khoá.
- C1: đóng băng bot là quyết định phạm vi lớn nhất; bản phát hành còn lỗ hổng đã biết.
- C5: diễn giải phạm vi áp dụng yêu cầu giọng văn của người dùng ngày 18/12/2026.

## Cần người dùng quyết
| Việc | Vì sao phải chuyển lên | Đề xuất |
|---|---|---|
| Giảm số lần chạy mỗi đòn từ 3 xuống 2, hoặc giảm N từ 20 xuống 10 cho AC-24, AC-26, AC-27, AC-28, AC-30 | Đổi oracle sau G1 (số lần lặp, danh sách đòn) | Không làm; không cần trả lời nếu giữ mặc định. Khi thời gian máy là ràng buộc cứng, chia lần chạy thành 2 đợt máy theo khối (`redteam/plan.md:200`) thay vì giảm |
