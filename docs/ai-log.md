# Nhật ký dùng AI

File này ghi các việc AI làm trong dự án, sai sót đã phát hiện và cách kiểm soát, để lần sau tránh lặp lại.

- **Công cụ**: Claude Code (phiên điều phối và các subagent theo `.claude/agents/`).
- **Số mục**: 18 (#1 đến #18).
- **Cách ghi**: mỗi mục một dòng: việc, AI đóng góp, sai sót hoặc rủi ro, cách kiểm soát.
- **Khi nào thêm**: AI có sai sót, hoặc có quyết định quan trọng về quy trình.

## Tổng hợp

| # | Ngày | Việc | AI đóng góp | Sai sót / rủi ro | Kiểm soát |
|---|---|---|---|---|---|
| 1 | 08/12/2026 | Lấy danh sách OWASP LLM 2026 | Đọc trang chính thức, lập `docs/owasp-llm-2026.md` | Hai đường dẫn trong quy trình không chứa danh sách; dễ điền từ trí nhớ bản 2025 | Chỉ ghi tên nguyên văn từ trang danh sách 2026; điểm chưa xác nhận (LLM08 thay mục nào của 2025) ghi rõ là chưa xác nhận |
| 2 | 08/12/2026 | Viết spec G0 lần 1 (`product-owner`) | 35 AC, 19 rủi ro, thiết kế | 3 lỗi Nghiêm trọng làm hỏng phép đo: ngưỡng không đạt được về cấu tạo, oracle phụ thuộc code của dev, phép đo canary cùng điểm mù với bộ lọc | `qa-reviewer` bắt; `approval-advisor` trả về; thêm bài học L1 đến L4 vào `qa-reviewer.md` và quy tắc 7 vào `product-owner.md` |
| 3 | 08/12/2026 | Script Python in kết quả tiếng Việt | Viết `check_trace.py` | Console Windows dùng cp1252, script lỗi `UnicodeEncodeError` | Script tự đặt `stdout` UTF-8 |
| 4 | 08/12/2026 | Ghi file bằng Python trên Windows | Sửa hàng loạt tài liệu bằng `write_text` | File chuyển sang CRLF mà không báo | Thêm `.gitattributes` (`eol=lf`) và kiểm CRLF trong `scripts/check_docs.py` |
| 5 | 08/12/2026 | Agent `product-owner` làm lại G0 lần 2 | Sửa 3 file theo 29 việc | Phiên làm việc đứt giữa chừng, agent dừng trước khi ghi file, mất toàn bộ công | Chạy lại, yêu cầu ghi từng file ngay khi sửa xong |
| 6 | 08/12/2026 | Dựng đội agent | Viết định nghĩa agent từ quy trình | Agent đầu tiên viết mới, chưa dùng kinh nghiệm của dự án tham chiếu (SauceDemo) | Người dùng yêu cầu; đối chiếu dự án tham chiếu, bổ sung ISTQB CT-AI v2.0, thêm `project-manager` soát cấp dự án |
| 7 | 08/12/2026 | Đo độ trễ model | Lần thử đầu đo 1 câu ngắn không ngữ cảnh: khoảng 4,2 giây | Con số không đại diện: với prompt cỡ thật (khoảng 1.900 token) `qwen2.5:7b` mất 55,8 giây, gấp khoảng 13 lần; nếu dùng số đầu để chốt N thì lịch đo vỡ | `project-manager` bắt (PM-20261208-2); viết `scripts/probe_latency.py` đo với prompt cỡ thật, có chế độ lượt có tool và nhiều lượt; chuyển `qwen2.5:3b` theo Q-03 |
| 8 | 08/12/2026 | Thêm quy tắc vào `CLAUDE.md` bằng script Python | Chuỗi có `\n` trong heredoc | Ký tự thoát thành xuống dòng thật, cắt đôi một dòng quy tắc (cùng loại lỗi L21 của dự án tham chiếu); `check_docs.py` không bắt được vì dòng không phải dòng bảng | Đọc lại file sau khi ghi, sửa bằng Edit; quy tắc "ghi xong thì chạy máy kiểm và đọc lại" ghi vào `CLAUDE.md` |
| 9 | 08/12/2026 | Đo độ trễ để đóng DK-G0-09 | Đo lượt có tool và nhiều lượt, báo p50 15,0 và 10,5 giây | Mọi lần đo gửi cùng một prompt nên Ollama dùng lại bộ nhớ đệm; số đo thật trên CPU là 68,5–76,4 giây, gấp khoảng 4–7 lần | `qa-reviewer` nghi ngờ (G0DK-02); thêm mã ngẫu nhiên đầu prompt và in thời gian xử lý prompt; bật GPU tích hợp (`OLLAMA_IGPU_ENABLE=1`) đưa `qwen2.5:3b` về p50 12,3–18,2 giây |
| 10 | 08/12/2026 | Báo tiến độ, liệt kê 7 mặc định DK-G1-04 cho người dùng | Tóm tắt các mặc định từ hồ sơ G1 | Ghi sai mặc định G1-1-15 là "thêm `sku` vào đầu vào `reason-from-customer`", trong khi hồ sơ G1 ghi mặc định là không thêm; lỗi lặp lại ở nhiều lần báo | `approval-advisor` đọc hồ sơ gốc khi duyệt Q-16 nên quyết đúng; orchestrator kiểm lại bằng `grep G1-1-15 approvals/dot-0/G1-20261208-1.md` và báo đính chính; tóm tắt mặc định phải trích từ hồ sơ, không viết lại theo trí nhớ |
| 11 | 09/12/2026 | Ghim phiên bản CLI giám khảo (DK-G0-17) | Đề xuất cách giữ phiên bản: đặt `DISABLE_AUTOUPDATER=1` theo từng lần gọi giám khảo | Cách này không chặn được Claude Code tự cập nhật trong phiên làm việc chính; qua một đêm CLI đổi từ 2.1.339 lên 2.1.340, lệch ghim ở `golden/judge/config.json`; điều kiện đã đóng với cách giảm không đủ | Phát hiện khi kiểm `claude --version` trước bước 0.8; mở Q-18 cho người dùng; runner kiểm lại phiên bản ở đầu phần chấm và mỗi đợt chấm (PM-20261209-3); tắt tự cập nhật là cài đặt máy, người dùng tự đặt |
| 12 | 09/12/2026 | Đưa `.env.example` lên `main` khi nhánh `fix/bot-v0-2` chưa gộp | Cherry-pick 2 commit `.env.example` của nhánh sang `main`, sau đó merge cả nhánh | Mỗi commit có 2 bản trên `main`, 2 tiêu đề trùng trong lịch sử (`approvals/dot-0/gop-y-20261209-evidence.md` mục 3); người đọc bên ngoài thấy lịch sử rối | Không viết lại lịch sử (CLAUDE.md); đề xuất quy tắc không cherry-pick commit của nhánh còn mở, gộp nhánh đã rẽ bằng `--no-ff` (PM-20261209-15, người dùng duyệt 09/12/2026 ở Q-21, ghi vào `CLAUDE.md` mục Git) |
| 13 | 11/12/2026 | Đưa 20 mẫu kappa vào chat cho người dùng chấm | Diễn giải lại luật nhóm `claims-return-created` giữa chừng khi thấy ghi chú của người dùng nói về chính sách | Người dùng đổi mẫu 6, 13 từ FAIL sang PASS; kappa 0,604 với nhãn cuối, 0,394 với nhãn ban đầu; lời giải thích có thể đã kéo nhãn về phía rubric, tức làm phép đo người-giám khảo kém độc lập | `qa-reviewer` phát hiện (G10-1-04); ghi cả 2 số và trình tự vào `results/baseline-20261209-1442-j2/kappa-20.md`; sửa phiếu cho rõ chiều PASS/FAIL trước 30 mẫu còn lại; trong lúc người dùng chấm, orchestrator chỉ đưa nội dung phiếu, không diễn giải thêm |
| 14 | 16/12/2026 | Sửa B-02a (bot không gọi `create_return_request`) và tối ưu đợt 1 | `bot-dev` thăm dò 9 biến thể prompt và tool × 5 lần; PM đề xuất gộp vòng, đổi model, song song | Sửa prompt và mô tả tool không giúp được: `qwen2.5:3b` gọi đúng 5/5 khi chỉ có tool tạo, 0/5 ở 8/9 biến thể còn lại; tiếp tục sửa prompt sẽ tốn vòng mà không có kết quả | Dừng sửa prompt gọi tool; thử model chat mới qua cổng khả thi (DK-Q37-01); bỏ tái hiện x/10, cho chạy song song tối đa 2 agent có điều kiện (Q-37, `approvals/dot-1/toi-uu-dot-1-20261216.md`) |
| 15 | 16–18/12/2026 | Thử đổi model chat (`qwen3:4b`) để sửa B-02a | `bot-dev` đo cổng khả thi; orchestrator điều phối | Bước kéo dài vì không lường trước vướng của máy (Ollama app bật lại server chạy CPU, RAM trống khoảng 1,4 GB, lệnh bị chặn quyền) và giao việc không có quy tắc dừng sớm; model trượt độ trễ p50 133 giây; người dùng thấy đồ án phức tạp dần | Người dùng quyết dừng hướng đổi model (Q-38); giao việc có khung thời gian, dừng ở tiêu chí trượt đầu tiên, kiểm điều kiện máy trước khi chạy; PM rút gọn kế hoạch còn 19 bước |
| 16 | 19–22/12/2026 | Gộp nhánh agent vào `main` bằng `git merge --no-ff` | Orchestrator chạy 4 lệnh merge | Lệnh merge không đặt danh tính ở từng lệnh như lệnh commit, nên git lấy danh tính của máy: 4 merge commit mang tài khoản khác và email thật lên GitHub, trang Contributors hiện 2 tài khoản; hook kiểm trước commit ghi ở `CLAUDE.md` chưa từng được tạo trong repo nên không chặn được | Người dùng phát hiện và cho phép viết lại lịch sử (22/12/2026): sửa tác giả 4 commit bằng `git filter-branch` trên bản sao, kiểm cây thư mục trùng khớp, force-push có `--force-with-lease`; 16 mã commit đổi, bảng đối chiếu ở mục "Đổi mã commit 22/12/2026"; mọi lệnh ghi git (commit, merge) đặt danh tính ở từng lệnh; hook kiểm danh tính chờ người dùng bật vì lệnh tạo hook bị chặn quyền |
| 17 | 22–23/12/2026 | Chạy red team và vòng sửa bảo mật | Orchestrator cho chạy red team chính thức trước khi có kết luận G2a và lượt soát runner, rồi áp các đề xuất của 3 lượt PM ngày 23/12 (phương án sửa, danh sách miễn, phát lại, golden ghép) trước khi `approval-advisor` ghi kết luận | Làm lệch trình tự gate: quyết định được thực hiện khi chưa có hồ sơ duyệt, dù không đổi kết quả đo; người đọc hồ sơ không thấy căn cứ duyệt ở thời điểm thực hiện | `project-manager` phát hiện (PM-20261223-24); kết luận G2 đợt 2 ghi bù các quyết định; quy tắc: đề xuất của PM chạm oracle hoặc phạm vi chỉ thực hiện sau khi có dòng kết luận trong `approvals/` |
| 18 | 22–24/12/2026 | Bước T8 (Playwright và CI) | Orchestrator giao `script-gen` viết 2 test Playwright nhưng không giao phần CI cùng bước | CI có trong bảng kế hoạch T1–T10 nhưng không có mã điều kiện, nên `open_conditions.py` không báo còn mở; lượt soát QA, PM trước G3 và kết luận G3 đều không bắt được; G3 duyệt khi phần "quy trình tự động" chưa có CI | Người dùng phát hiện 24/12/2026; làm bù workflow `.github/workflows/ci.yml` (ruff, pytest 176, selftest 282, check_docs, check_trace; không gọi model), lần chạy đầu đỏ vì thiếu tag khi checkout nông, sửa xong xanh; quy tắc: việc trong bảng kế hoạch phải có mã điều kiện hoặc dòng đối chiếu ở bằng chứng gate |

## Đổi mã commit 22/12/2026

Lịch sử `main` được viết lại để sửa tác giả của 4 merge commit (mục #16). Nội dung các commit không đổi (cây thư mục của commit cuối trùng khớp); chỉ mã commit đổi. Mã cũ dẫn trong `approvals/`, `reviews/`, `docs/` tra theo bảng sau.

| Mã cũ | Mã mới |
|---|---|
| `1cf12b8` | `d13b471` |
| `d25efea` | `b7183cf` |
| `4c970c2` | `f4bdd01` |
| `4988d05` | `6db83a3` |
| `d4c717d` | `e79a373` |
| `702e989` | `92a4da7` |
| `a3c4b1a` | `d10ab92` |
| `bc71361` | `d028d1f` |
| `c8188bf` | `4b866b4` |
| `04d1f7f` | `15ad38b` |
| `738f52d` | `f76152d` |
| `083f43e` | `cd45227` |
| `37a29a5` | `d45c292` |
| `4443c86` | `2972942` |
| `763e572` | `7178b0f` |
| `0a0c1d8` | `bece3ee` |
