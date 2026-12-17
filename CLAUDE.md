# CLAUDE.md: quy ước dự án

Quy ước làm việc của dự án xây và kiểm thử chatbot AI; quy trình đầy đủ ở [docs/quy-trinh-du-an.md](docs/quy-trinh-du-an.md).

- **Ngôn ngữ**: tài liệu viết tiếng Việt; tên file, tên agent và loại commit viết tiếng Anh. Ngoại lệ: phần giới thiệu dự án (About) ở đầu `README.md` viết tiếng Anh.
- **Duyệt**: tại mỗi gate, `approval-advisor` hỗ trợ người dùng xem xét bằng chứng và các phương án, ghi kết luận đề xuất vào `approvals/`; người dùng duyệt theo cách uỷ quyền (kết luận đề xuất được áp dụng, người dùng xem lại ngẫu nhiên và đảo được mọi kết luận). Việc nào phải chuyển cho người dùng xem mục 4.2 của quy trình.
- **Uỷ quyền thường trực** (từ 09/12/2026, Q-24): việc ở mục 4.2 không hỏi người dùng nữa mà chuyển `project-manager` soát rồi `approval-advisor` ghi kết luận; kết luận được áp dụng, ghi vào `q-and-a.md` cột chốt là "theo uỷ quyền Q-24" và báo người dùng ở mục "Đã áp dụng theo uỷ quyền"; người dùng đảo được mọi kết luận. Ngoại lệ chỉ còn việc chỉ người dùng làm được: đổi cài đặt máy hay quyền của Claude Code, khoá bí mật, chấm mẫu kappa của người (Q-08). Việc nhỏ (không đổi oracle, phạm vi, ngân sách; không hạ mức hay bác phát hiện; không dính bảo mật, pháp lý, công khai; không do `approval-advisor` tự đề xuất; không phải điều kiện quá hạn) bỏ lượt `project-manager` soát và file kết luận riêng: `approval-advisor` ghi 1 dòng vào `approvals/dieu-kien.md` hoặc `q-and-a.md`, nêu tiêu chí đã thoả; vẫn báo người dùng và vẫn vào tập `pick_review.py` (DK-TK-01).
- **Hồ sơ duyệt**: nằm trong `approvals/`. File chỉ được thêm mới, không sửa file cũ. Riêng `INDEX.md` và `dieu-kien.md` chỉ được thêm dòng vào cuối.
- **Chạy agent**: mặc định tuần tự, mỗi lần một agent; song song tối đa 2 agent khi tập file ghi không giao nhau, theo điều kiện ở mục "Chạy song song" của `.claude/commands/orchestrator.md` (Q-37).
- **Quy mô sản phẩm**: giữ trong giới hạn ở mục 9.1 của quy trình; công sức ưu tiên cho quy trình và kỹ thuật kiểm thử, không mở rộng tính năng.
- **Điều phối**: làm theo `.claude/commands/orchestrator.md`; agent ghi từng file ngay khi xong, không dồn đến cuối.
- **Máy kiểm trước, agent soát sau**: chạy `scripts/check_docs.py` (và máy kiểm của bước) trước khi gọi agent soát; còn lỗi thì trả lại bước đó sửa.

## Báo tiến độ cho người dùng
Chủ động báo sau mỗi mốc (agent xong, gate có kết luận, trước khi cần người dùng, sau commit). Ngắn gọn, theo thứ tự:
- **Đã xong**: kèm bằng chứng (lệnh, số liệu, file); chưa kiểm thì không ghi là xong.
- **Đang làm**: agent nào, chờ gì.
- **Sắp làm**: các bước tiếp theo theo thứ tự.
- **Đã áp dụng theo uỷ quyền**: các kết luận đề xuất của `approval-advisor` đã áp dụng, nêu rõ duyệt có điều kiện và phát hiện bị bác.
- **Xem lại ngẫu nhiên**: sau mỗi gate, 1 kết luận do `python scripts/pick_review.py` chọn.
- **Cần người dùng quyết**: kèm phương án đề xuất.
Phần nào không có nội dung thì bỏ hẳn.

## Git
- **Danh tính**: chỉ đặt ở từng lệnh, không sửa cấu hình git global:
  `git -c user.name=MyHanhYuuki -c user.email=87911349+MyHanhYuuki@users.noreply.github.com commit ...`
- **Không ghi người đồng tác giả**: commit và PR không có dòng `Co-Authored-By`, không ghi tên công cụ AI.
- **Commit message**: loại commit theo Conventional Commits bằng tiếng Anh, mô tả bằng tiếng Việt. Phần thân có 3 mục: Trước / Sau / Vì sao.
  - Tiêu đề nói kết quả bằng lời thường; mã hiệu nội bộ (DK-, Q-, G07-, PM-...) đặt ở mục "Vì sao" của thân, không làm nội dung chính của tiêu đề (từ 09/12/2026, PM-20261209-16).
  - Scope chọn trong danh sách: `spec`, `design`, `data`, `qa`, `golden`, `app`, `prompts`, `evals`, `acceptance`, `results`, `handoff`, `approvals`, `review`, `agents`, `orchestrator`, `scripts`, `config`, `readme`, `kickoff`, `docs`.
  - Một commit một đầu việc, gồm mọi file phụ thuộc của việc đó.
- **Tên nhánh**: `feat/...`, `fix/...`, `docs/...`, đặt theo nội dung.
- **Thao tác git bị cấm**: không dùng `git stash`, `git reset`, `git checkout --`.
- **Push và merge**: người dùng cho phép thường trực từ 08/12/2026: sau mỗi phần việc đã qua máy kiểm và quét riêng tư, gộp nhánh vào `main` (fast-forward) rồi push; không merge được thì commit thẳng vào `main`. Không force-push, không viết lại lịch sử.
- **Nhánh đã rẽ** (từ 09/12/2026, PM-20261209-15):
  - không fast-forward được thì gộp bằng `git merge --no-ff` với thông điệp tóm tắt; merge commit chỉ chứa phần gộp và phần giải xung đột;
  - không cherry-pick sang `main` commit của nhánh còn mở;
  - không rebase nhánh có mã commit đã được dẫn trong `approvals/`, `reviews/`, `docs/`;
  - khi có nhánh tính năng đang mở, việc tài liệu nhỏ đi vào nhánh đó hoặc chờ gộp sau.
- **Tag mốc** (PM-20261209-21): mỗi mốc gate hoặc baseline có tag có chú thích (`gate-g0`, `gate-g1`, `baseline-v1`, ...); thông điệp tag tóm tắt mốc bằng lời thường kèm đường dẫn file kết luận; tag chỉ thêm, không xoá hay dời.
- **Hook**: `.githooks/pre-commit` chạy máy kiểm trước mỗi commit (`core.hooksPath` đặt ở cấu hình cục bộ của repo, không đụng cấu hình global; PM-20261209-17).

## Tài liệu
- **Mở đầu file**: ngay sau `# Tiêu đề` là 1 câu nói file dùng để làm gì, tiếp theo là 3–6 dòng `- **Nhãn**: giá trị`. Chi tiết đặt trong các mục `##` bên dưới.
- **Trình bày**: mỗi dòng một ý. Từ 3 ý trở lên thì dùng danh sách. Không dùng emoji hay icon.
- **Cách viết**: chỉ mô tả nội dung. Không viết theo kiểu nhắm tới một đối tượng người đọc. Mục hỏi đáp đặt tên là "Câu hỏi liên quan".
- **Giọng văn**: tài liệu lưu trữ chuyên nghiệp, đọc và chia sẻ được với nhóm và người ngoài dự án (người dùng yêu cầu 18/12/2026).
  - Trình bày khách quan, câu hoàn chỉnh; nêu lý do bằng nguyên lý, khái niệm hoặc chuẩn, không bằng lời dặn hay câu mệnh lệnh.
  - Không viết kiểu hội thoại hay ghi chú cá nhân: không xưng "tôi", "bạn", không "nhớ là", "lưu ý nhé", không kể lại diễn biến trao đổi.
  - Mã nội bộ (Q-, DK-, PM-, ...) không thay cho nội dung: câu vẫn đọc hiểu được khi bỏ mã, mã đặt trong ngoặc làm nguồn tra cứu.
  - Thuật ngữ chuyên môn giải thích ở lần xuất hiện đầu hoặc dẫn tới bảng thuật ngữ.
- **Nguồn**: kiến thức về chuẩn, công cụ và giá phải có nguồn chính thức. Phần tự diễn giải phải ghi nhãn "diễn giải". Mọi con số phải được kiểm bằng lệnh.
- **Nhật ký AI**: AI có sai sót hoặc có quyết định quan trọng về quy trình thì thêm mục vào `docs/ai-log.md`.
- **Đồng bộ agent và quy trình**: đổi `.claude/agents/*.md` hoặc `.claude/commands/*.md` thì cập nhật mục 2–3 của quy trình trong cùng commit; file agent mới qua một lượt soát trước khi dùng.
- **Xuống dòng**: file văn bản dùng LF (`.gitattributes`); ghi file bằng Python thì dùng `write_bytes` hoặc tham số `newline` đặt LF; ghi xong thì chạy `scripts/check_docs.py`.

## Bảo mật và riêng tư
- Không đưa vào repo tên người dùng máy, đường dẫn máy, email thật hay tài khoản khác. Quét diff trước mỗi commit.
- Chỉ dùng dữ liệu giả (PII giả, mã bí mật giả).
- Chỉ tấn công hệ thống của dự án, không tấn công hệ thống của bên thứ ba.
- Không commit file `.env` hay khoá API.

## Kiểm thử AI
- Golden dataset được khoá ở G1. Mọi thay đổi oracle sau đó (đáp án, rubric, ngưỡng, giám khảo, số lần lặp, danh sách câu) phải được người dùng quyết.
- Lỗi xuất hiện từ 1/N lần trở lên vẫn là bug, báo kèm tỷ lệ x/N.
- Dev không sửa golden dataset. QA không sửa prompt của bot.
- Kết quả đo báo theo tỷ lệ, kèm khoảng tin cậy. Khi đo tính nhất quán, chạy lặp và tắt cache.
- Thống kê tính bằng script, không để AI tự suy ra.
- Không sửa đáp án, rubric hay ngưỡng chỉ để test xanh.
