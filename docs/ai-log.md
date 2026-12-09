# Nhật ký dùng AI

File này ghi các việc AI làm trong dự án, sai sót đã phát hiện và cách kiểm soát, để lần sau tránh lặp lại.

- **Công cụ**: Claude Code (phiên điều phối và các subagent theo `.claude/agents/`).
- **Số mục**: 12 (#1 đến #12).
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
