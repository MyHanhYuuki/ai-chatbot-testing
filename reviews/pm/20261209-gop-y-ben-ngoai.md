# Review dự án: góp ý của người đọc bên ngoài về lịch sử commit và cách trình bày, 09/12/2026

File này ghi kết quả soát cấp dự án của project-manager cho 2 góp ý của một người đọc bên ngoài về repo công khai (nhánh `main` đến 09/12/2026), làm đầu vào cho kết luận đề xuất của `approval-advisor`.

- **Phạm vi**: góp ý 1 (lịch sử commit, tài liệu) và góp ý 2 (cách trình bày, bảo vệ); `README.md`, `docs/kickoff.md`, `docs/quy-trinh-du-an.md`, `CLAUDE.md`, `.claude/commands/orchestrator.md`, `approvals/INDEX.md`, gói bàn giao `bot-v0.x`; lịch sử commit đọc từ reflog cục bộ
- **Kết luận**: Đi tiếp; riêng PM-20261209-15 cần người dùng quyết trước khi gộp `feat/evals-v1` vào `main`
- **Số phát hiện**: Nghiêm trọng 0, Chính 4, Nhỏ 5
- **Đối chiếu**: PMBOK bản 8 (Stakeholders, Governance, Focus on value, Adopt a holistic view), CT-AI v2.0, dự án tham chiếu
- **Đề xuất tóm tắt**: nhận ý của cả 2 góp ý; không nhận cách "gom gọn commit" bằng viết lại lịch sử; đáp ứng bằng quy tắc commit từ nay, quy tắc gộp khi không fast-forward, tag mốc, bảng trạng thái có bằng chứng ở README, bảng mã hiệu và tài liệu trình bày theo khung bài toán, kiến trúc, quy trình, kết quả; phần tài liệu làm trong lúc baseline chạy nền, không chặn đường găng
- **Giới hạn**: agent không chạy được `git`; giờ và số commit ở mục 1 đếm tay từ `.git/logs/HEAD` và `.git/logs/refs/remotes/origin/main`, chờ lệnh ở mục 6; `docs/llm-va-rag.md` chỉ có trên `main` (commit `b59f15e`), không có trong cây làm việc của `feat/evals-v1` nên chưa đọc

## 1. Đối chiếu từng nhận xét với repo

Giờ ghi theo múi +0700.

| # | Nhận xét | Thực tế trong repo | Đánh giá |
|---|---|---|---|
| 1.1 | Conventional Commits, scope rõ | Các scope nêu đều có trong lịch sử: `docs(spec)`, `docs(approvals)`, `docs(agents)`, `docs(orchestrator)`, `docs(review)`, `feat(app)`, `fix(app)`, `test(app)`, `chore(config)`. 7 commit đầu chỉ có `docs:` không scope; scope trộn tiếng Việt và tiếng Anh, có 2 scope cho cùng một việc (`dieu-phoi` và `orchestrator`); có `giam-khao`, `do-luong`, `thiet-ke`, `ban-giao` | Đúng; có điểm nhỏ ở PM-20261209-16 |
| 1.2 | Kiểm soát quyết định có bằng chứng (DK, uỷ quyền, Q-17) | `approvals/INDEX.md:11-17`, `approvals/dieu-kien.md`, `q-and-a.md` | Đúng |
| 1.3 | Kiểm thử và bảo mật sớm (client Ollama giả, review bảo mật, che canary trong trace, test 403, thăm dò vai ngữ cảnh) | Commit `be35cd9`, `6e02282`; `reviews/dot-0/security-review-bot-v0.1-20261208.md`, `security-review-bot-v0.2-20261209.md`; `docs/ban-giao/bot-v0.3.md` mục 1 (75 lần gọi) | Đúng |
| 1.4 | Commit dồn cục, cách nhau 1–2 giờ hoặc 14–16 giờ | Toàn bộ lịch sử nằm trong khoảng 08/12 09:20 đến 09/12 14:15. Commit thường cách nhau vài giây đến vài chục phút. Khoảng lớn nhất là 11 giờ 52 phút (08/12 23:26 đến 09/12 11:18, qua đêm), kế đến 4 giờ 34 phút (08/12 10:21 đến 14:55). Không thấy khoảng 14–16 giờ giữa 2 commit liền nhau; con số này nhiều khả năng là nhãn thời gian tương đối của GitHub kiểu "14 hours ago" (diễn giải). Có 5 cụm commit tạo trong cùng 1–2 giây (ví dụ 4 commit lúc 16:01:48–49 ngày 08/12): việc đã chia theo đầu việc, chỉ commit cùng lúc | Đúng một phần. Nhịp commit theo phiên làm việc của agent là đặc điểm, không phải lỗi; không đổi giờ commit |
| 1.5 | Hai commit `.env.example` liên tiếp ngày 08/12 | Trên nhánh `fix/bot-v0-2` có 2 commit chạm `.env.example`: `6b6f471` (08/12 23:26, tạo file 10 biến, đóng G07-1-09) và `96e0ce2` (09/12 11:39, trỏ `PROMPT_FILE` sang `system-v2`, đóng G07-2-01); cách nhau 4 commit, khác ngày. Commit thứ 2 là sửa nối tiếp: `bot-v0.2` (`6dedb7e`, 11:19) đổi prompt sang v2 nhưng phiên của `bot-dev` không ghi được `.env.example` (`docs/ban-giao/bot-v0.2.md:131`), review bắt sau 20 phút. Giả thuyết thêm, chưa kiểm: `main` nhận `0ebda28` lúc 23:27:08, 19 giây sau `6b6f471`, tạo ngoài worktree này; sau đó nhận `272dc02` lúc 12:15 ngày 09/12. Nếu `0ebda28` là bản cherry-pick của `6b6f471` và `272dc02` là merge commit của `fix/bot-v0-2`, thì `main` có 2 commit cùng tiêu đề "thêm .env.example với 10 biến của app", cùng ngày 08/12, đứng liền nhau, khớp đúng nhận xét | Đúng; phần trùng chờ lệnh ở mục 6. Nguyên nhân gốc ở PM-20261209-15 và PM-20261209-17 |
| 1.6 | Các commit `docs(spec)`, `chore(config)` sát nhau | `80ba5c0` (spec lần 9 theo DK-G1-05) rồi `865fae4` (đóng DK-G1-05) sau 2 phút là tách có chủ đích: kết luận do `approval-advisor` ghi riêng trong `approvals/` (quy trình mục 4.3). Ví dụ đáng sửa: `c8b5e3d` rồi `22fb7f4` "sửa dòng nhãn mở đầu review bot-v0.1" sau 23 giây, lỗi mà `scripts/check_docs.py` bắt được trước commit | Đúng một phần |
| 1.7 | Chia nhỏ commit theo đầu việc hoàn chỉnh | Phần lớn commit đã theo đầu việc (agent làm, review, sửa, kết luận gate). Hai chỗ hở: file phụ thuộc không đi cùng commit (1.5); tiêu đề commit dùng mã hiệu nội bộ làm nội dung chính (khoảng 28 trên 78 commit trong reflog, đếm tay) | Đúng ở 2 chỗ hở |
| 1.8 | Gom gọn commit lặt vặt khi chốt mốc | Hiểu theo nghĩa đen (squash hoặc rebase rồi force-push) thì trái `CLAUDE.md:30` và phá dẫn chiếu: `approvals/INDEX.md:13-17` dẫn commit `578be51`, `cdf825d`, `068b6e8`, `c6d714a`, `ad216e0`; `docs/ban-giao/bot-v0.2.md:131` dẫn `6b6f471`; tag `bot-v0.1`, `bot-v0.2` trỏ commit cụ thể | Ý hợp lý; cách làm không dùng được. Đáp ứng bằng mục 3 |
| 1.9 | Tài liệu dày; cần luồng tóm tắt, tránh ngợp mã hiệu | `README.md` không có mã hiệu nội bộ nào (grep mẫu DK-, Q-, TQ-, PM-, G0x-, AC-, R-: 0 kết quả). `docs/kickoff.md` có ít mã (Q-01, Q-13, AC-n) nhưng dài 519 dòng, 13 sơ đồ, xếp đội agent (mục 2) trước tính năng chatbot (mục 4). Mã hiệu dày ở danh sách commit, `approvals/`, `reviews/`, `docs/spec.md`; chưa có bảng chú giải. `main` chưa có kết quả đo nào: runner và phép thử chấp nhận nằm trên `feat/evals-v1` chưa push; baseline chưa chạy | Đúng |
| 2.1 | Đi từ bài toán, kiến trúc, quy trình đến kết quả | Kickoff có đủ mảnh (1.1–1.2 mục tiêu và cách trả lời, 4.2 kiến trúc chatbot, 2.2 pipeline, 5.1 luồng đo) nhưng xếp cho buổi kickoff; phần kết quả chưa có vì chưa có baseline | Đúng; làm thành tài liệu trình bày riêng, không viết lại kickoff |
| 2.2 | Vấn đề, giải pháp; chatbot RAG `bge-m3` và `qwen2.5:3b`; quy trình kiểm thử AI tự động theo OWASP LLM và ISTQB CT-AI | Khớp `README.md:3-8`, `docs/kickoff.md:20`. "Tự động" chỉ đúng một phần: runner chạy tự động, nhưng kappa cần người chấm (khoảng 20 rồi 30 mẫu) và mỗi gate có người duyệt theo uỷ quyền | Đúng; khi trình bày nói "tự động, có người kiểm ở gate và ở phép chấm kappa" |
| 2.3 | promptfoo cho đánh giá LLM/RAG | Không đúng: đo golden dùng runner Python thuần (`evals/README.md:7` trên `feat/evals-v1`: không dùng promptfoo, giám khảo gọi đúng `golden/judge/config.json`). promptfoo chỉ dự kiến cho red team đợt 2; cách nối và dịch vụ từ xa chốt ở G2a (`docs/spec.md:275`, `:281`). Người đọc nói sai vì tài liệu công khai nói vậy: `README.md:7` liệt kê promptfoo không ghi phạm vi; `docs/kickoff.md:87` ghi promptfoo "Chạy bộ đo, chạy đòn tấn công" | Chưa đúng; lỗi gốc ở tài liệu của dự án (PM-20261209-13) |
| 2.4 | Playwright cho kiểm thử luồng tương tác | Có trong kế hoạch đợt 3 (`docs/quy-trinh-du-an.md:74`, `docs/kickoff.md:167`), chưa làm, chưa có `e2e/`; `README.md:7` không ghi "dự kiến" | Đúng về kế hoạch; sai nếu trình bày như đã có |
| 2.5 | Kiến trúc 2 khối | Kickoff có sơ đồ riêng cho chatbot (4.2), đội agent (2.1), luồng đo (5.1); chưa có 1 sơ đồ gộp | Đúng, chi phí thấp (mục 4.1) |
| 2.6 | Quy trình 4 bước | Ánh xạ được vào đợt và gate (mục 4.2) | Đúng |
| 2.7 | Dịch mã hiệu; nói rõ phần đã chạy có bằng chứng và phần đang hoàn thiện | README và kickoff ghi trạng thái cũ (`bot-v0.1`); chưa có bảng phân biệt đã chạy, đang làm, dự kiến | Đúng (PM-20261209-14, PM-20261209-19) |

## 2. Phát hiện

| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261209-13 | Chính | Stakeholders; Adopt a holistic view | `README.md:7`; `docs/kickoff.md:87`, `:338`; `evals/README.md:7` (nhánh `feat/evals-v1`) | Quyết định dùng runner Python thuần cho đo golden chưa lan sang tài liệu công khai. README liệt kê promptfoo và Playwright như công cụ đang dùng; kickoff mục 1.4 ghi promptfoo "Chạy bộ đo", mâu thuẫn với chính kickoff mục 5.1 (runner `scripts/run_eval.py`). Người đọc bên ngoài đã hiểu sai đúng ở chỗ này | Orchestrator sửa trong commit gộp `feat/evals-v1` vào `main`: dòng Stack của README tách "Python runner for golden evals; promptfoo for red teaming (phase 2, planned); Playwright TypeScript for UI tests (phase 3, planned)"; kickoff 1.4 tách dòng "Đo golden: runner Python (`scripts/run_eval.py`, `evals/`)" và "Red team: promptfoo, đợt 2, dự kiến"; dòng Playwright ghi "đợt 3, chưa làm". Dòng `script-gen` ở quy trình mục 2 ("promptfoo, script") vẫn đúng về quyền, không sửa để khỏi kéo theo đổi định nghĩa agent |
| PM-20261209-14 | Chính | Stakeholders | `README.md:10`; `docs/kickoff.md:6`, `:462`; `docs/quy-trinh-du-an.md:10` | Trạng thái công khai đã cũ: README và kickoff ghi `bot-v0.1` đã bàn giao trong khi đã có `bot-v0.3` (tag `bot-v0.3`, `docs/ban-giao/bot-v0.3.md`); quy trình ghi "đang lập kế hoạch; các mục ghi 'đề xuất' chờ người dùng chốt ở G0" dù G0, G1 đã qua. Không có ngày cập nhật nên người đọc không biết dòng trạng thái cũ đến đâu | Orchestrator sửa 4 dòng trên, thêm ngày cập nhật vào giá trị của dòng trạng thái (cách của dự án tham chiếu, `docs/tong-quan-du-an.md:5`). Thêm vào bước 5 quy tắc chung của `.claude/commands/orchestrator.md`: có tag `bot-v0.x` hoặc kết luận gate thì cập nhật dòng trạng thái README và kickoff trong cùng commit (đổi lệnh điều phối, người dùng duyệt ở mục 9) |
| PM-20261209-15 | Chính | Governance | `CLAUDE.md:30`; `.git/logs/refs/remotes/origin/main` dòng 37–39, 45; `approvals/INDEX.md:17` | Quy tắc gộp chỉ nói fast-forward hoặc "commit thẳng vào `main`", chưa nói cách làm khi nhánh đã rẽ. Đã xảy ra 2 lần. (1) `docs/kickoff-highlights` vào `main` khi `fix/bot-v0-2` đang mở; sau đó `main` nhận `0ebda28` và `272dc02` tạo ngoài worktree này, nghi là cherry-pick cộng merge, sinh commit trùng (mục 1.5). (2) `docs/llm-va-rag` (`b59f15e`, 14:10 ngày 09/12) vào `main` khi `feat/evals-v1` có 11 commit chưa push, nên `feat/evals-v1` không còn fast-forward được. Rebase `feat/evals-v1` sẽ đổi mã `ad216e0` mà `approvals/INDEX.md:17` đang dẫn | Người dùng quyết trước khi gộp `feat/evals-v1`. Đề xuất ghi vào `CLAUDE.md` mục Git: không fast-forward được thì `git merge --no-ff` với thông điệp tóm tắt (merge commit chỉ thêm, không viết lại lịch sử); không cherry-pick sang `main` commit của nhánh còn mở; không rebase nhánh có mã commit đã được dẫn trong `approvals/`, `reviews/`, `docs/`; khi có nhánh tính năng đang mở, việc tài liệu nhỏ đi vào nhánh đó hoặc chờ gộp sau. Orchestrator chạy lệnh mục 6 để kiểm giả thuyết commit trùng; đúng thì thêm mục vào `docs/ai-log.md` |
| PM-20261209-16 | Nhỏ | Stakeholders | `CLAUDE.md:27`; danh sách commit | Tiêu đề commit dùng mã hiệu nội bộ làm nội dung chính, ví dụ "docs(approvals): đóng DK-Q16-01, DK-Q16-02", "docs(spec): lần 11 theo DK-Q16-01", "fix(evals): sửa công cụ đo theo review G08-1"; khoảng 28 trên 78 commit trong reflog (đếm tay). Scope chưa có danh sách cố định, trộn tiếng Việt và tiếng Anh. Người đọc danh sách commit trên GitHub không biết thay đổi gì | Người dùng duyệt quy tắc thêm vào `CLAUDE.md` mục Git, chỉ áp từ nay: tiêu đề nói kết quả bằng lời thường (ví dụ "docs(spec): xác nhận trùng ở 2 phiên trả 409"), mã hiệu đưa xuống mục "Vì sao" ở thân; danh sách scope tiếng Anh theo vùng (`spec`, `design`, `data`, `qa`, `golden`, `app`, `prompts`, `evals`, `acceptance`, `approvals`, `review`, `agents`, `orchestrator`, `scripts`, `config`, `readme`, `kickoff`); một commit một đầu việc, gồm mọi file phụ thuộc |
| PM-20261209-17 | Nhỏ | Embed quality; Resources | `docs/ban-giao/bot-v0.1.md:35`; `docs/ban-giao/bot-v0.2.md:131`; `.claude/agents/bot-dev.md:13`; `.claude/commands/orchestrator.md:16`; `reviews/dot-0/bot-v0.2-20261209-review.md:39` | Hai nguồn sinh commit sửa nối tiếp. (1) Máy kiểm chạy theo bước nhưng không chặn ở lúc commit (`22fb7f4` sửa dòng nhãn 23 giây sau `c8b5e3d`). (2) `bot-dev.md:13` cho quyền ghi `.env.example` nhưng phiên thật bị chặn đọc và ghi file này (`qa-reviewer` cũng không đọc được), nên file phụ thuộc phải sửa ở commit riêng sau review | Người dùng chọn: (a) thêm hook `pre-commit` trong repo (thư mục `.githooks/`, đặt `core.hooksPath` ở cấu hình cục bộ của repo, không đụng cấu hình global) chạy `scripts/check_docs.py` và quét riêng tư; (b) người dùng mở quyền đọc và ghi riêng `.env.example` trong cấu hình quyền của Claude Code, giữ chặn `.env` |
| PM-20261209-18 | Nhỏ | Stakeholders | `docs/spec.md:575-579`; `approvals/`; `reviews/` | Chưa có bảng chú giải mã hiệu; khoảng 13 họ mã (đếm tay): AC, R, LLMxx, Q, TQ, DK-G0/DK-G1/DK-Q16/DK-Q17/DK-TQ/DK-TB, G0DK, G07-k-n, G08-k-n, G1-k-n, PM-yyyymmdd-n, SR, RD, cùng `bot-v0.x` và "spec lần n". Hai tiền tố dễ nhầm: `DK-G0-n` và `G0DK-n` | Orchestrator viết `docs/thuat-ngu.md` (cách của dự án tham chiếu): mục "Mã hiệu" mỗi họ một dòng (nghĩa bằng lời thường, ai đặt, file gốc, ví dụ); mục "Thuật ngữ" cho golden, oracle, giám khảo, kappa, Wilson, canary, BOLA, gate, uỷ quyền; mục "Đọc lịch sử commit" (mục 3, phương án H); dẫn từ README. Tuỳ chọn: `scripts/check_docs.py` báo tiền tố mã chưa có trong bảng |
| PM-20261209-19 | Chính | Focus on value; Stakeholders | `README.md:14-36`; `docs/quy-trinh-du-an.md:7` | README là danh sách tài liệu và thư mục; chưa có chỗ nói phần nào đã chạy có bằng chứng, phần nào đang làm, phần nào dự kiến. Mục tiêu dự án là chứng minh bằng số liệu, nhưng người đọc không biết đã có số đo nào | Orchestrator thêm mục "Trạng thái và bằng chứng" ngay sau phần About: bảng 3 cột (hạng mục; trạng thái Đã chạy có bằng chứng, Đang làm hoặc Dự kiến; đường dẫn bằng chứng). Đã chạy: `bot-v0.1` đến `bot-v0.3` kèm gói bàn giao, unit test với client Ollama giả, 2 review bảo mật, đo độ trễ trên GPU tích hợp, thăm dò vai ngữ cảnh, máy kiểm dữ liệu và golden, G0 và G1 kèm hồ sơ. Đang làm: công cụ đo và phép thử chấp nhận (chuyển sang Đã chạy sau khi gộp `feat/evals-v1`), baseline. Dự kiến: kappa, red team, test UI, CI, system card. Sau bước 0.10 thêm mục "Kết quả" do script sinh (x/N, khoảng Wilson 95%, ngưỡng, theo nhóm AC) |
| PM-20261209-20 | Nhỏ | Scope; Stakeholders | `docs/kickoff.md:465`; `docs/quy-trinh-du-an.md:73-75` | Đợt 3 có "báo cáo cuối" nhưng chưa định nội dung. Góp ý 2 cho một khung hợp với mục tiêu (bài toán, kiến trúc, quy trình, kết quả). Kickoff không hợp làm bản trình bày: dài, xếp đội agent trước sản phẩm, viết cho buổi kickoff | Ghi vào nội dung báo cáo cuối đợt 3: theo khung 4 phần, gồm sơ đồ kiến trúc 2 khối và bảng 4 bước ở mục 4. Khung dựng trong lúc baseline chạy nền từ nội dung có sẵn (kickoff 1.2, 4.2, 2.2, 5.1; `docs/llm-va-rag.md` nếu phù hợp); phần kết quả điền sau bước 0.10; hoàn thiện trước G3. Không thêm agent hay bước mới |
| PM-20261209-21 | Nhỏ | Governance; Stakeholders | `.git/packed-refs`; `.git/refs/tags/` | Chỉ có tag `bot-v0.1`, `bot-v0.2` và `bot-v0.3` (`bot-v0.3` chỉ thấy ở cục bộ, chưa rõ đã push); không có tag cho mốc gate, nên người đọc không có điểm neo để đọc lịch sử theo mốc | Người dùng duyệt: tag có chú thích (annotated) cho mỗi mốc; gắn lùi được cho mốc cũ vì tag chỉ thêm, không viết lại lịch sử: `gate-g0` (commit kết luận G0 lần 2), `gate-g1` (commit kết luận G1 lần 1), `baseline-v1` sau bước 0.9. Thông điệp tag là tóm tắt mốc bằng lời thường kèm đường dẫn file kết luận. Tuỳ chọn: GitHub Release trên các tag này. Push tag là thao tác công khai, thuộc mục 4.2 quy trình |

## 3. Phương án đáp ứng "gom gọn commit" mà không viết lại lịch sử

| Phương án | Đáp ứng ý góp ý | Chi phí | Rủi ro, ràng buộc | Đề xuất |
|---|---|---|---|---|
| A. Squash hoặc rebase lịch sử cũ rồi force-push | Đủ | Thấp về thao tác | Trái `CLAUDE.md:30`; phá dẫn chiếu mã commit trong `approvals/` và gói bàn giao; mất chuỗi review rồi sửa, vốn là bằng chứng của quy trình | Bác |
| B. Quy tắc commit từ nay (PM-20261209-16) | Tiêu đề đọc được; ít commit sửa nối tiếp | Rất thấp | Không sửa được lịch sử cũ | Chọn |
| C. Tag có chú thích cho mốc (PM-20261209-21) | Người đọc nhảy theo mốc; xem phạm vi một mốc bằng `git log gate-g1..baseline-v1` | Thấp | Push tag là thao tác công khai | Chọn |
| D. Merge commit `--no-ff` có thông điệp tóm tắt (PM-20261209-15) | `git log --first-parent main` cho bản tóm tắt theo mốc | Thấp | Lịch sử cũ là fast-forward nên không có; nếu chỉ áp khi rẽ nhánh thì trộn 2 kiểu | Bắt buộc khi không fast-forward; người dùng chọn có áp cho mọi nhánh mốc hay không |
| E. PR trên GitHub cho mỗi mốc (cách dự án tham chiếu) | Trang PR có mô tả và diff gộp | Trung bình: tạo PR, viết mô tả, gộp qua `gh` | Chưa có CI nên PR chưa có máy kiểm đi kèm; thêm thao tác công khai | Chưa làm; xét lại ở đợt 3 khi có CI |
| F. `CHANGELOG.md` theo mốc | Có bản tóm tắt | Trung bình, phải giữ đồng bộ | Trùng `approvals/INDEX.md`, kickoff 7.1, mục trạng thái README và thông điệp tag; thêm một chỗ dễ lệch | Không làm; dùng C cùng bảng trạng thái README |
| G. Hook `pre-commit` (PM-20261209-17) | Giảm commit sửa nối tiếp kiểu `22fb7f4` | Thấp | Đổi quy trình commit; hook chạy trên máy người dùng | Chọn nếu người dùng đồng ý |
| H. Hướng dẫn đọc lịch sử commit | Giải thích vì sao mỗi bước có chuỗi commit: agent làm, review, sửa, kết luận gate | Rất thấp | Không | Chọn: 3–4 dòng trong `docs/thuat-ngu.md` |

- Không đổi giờ commit bằng bất kỳ cách nào; nhịp commit là dữ liệu thật của quy trình.

## 4. Khung trình bày đề xuất

### 4.1 Kiến trúc 2 khối (nội dung sơ đồ)

- **Khối chatbot RAG**: trình duyệt, FastAPI (`app/`), Ollama (`qwen2.5:3b`, `bge-m3`), 12 tài liệu chính sách, dữ liệu giả, 2 tool, lớp bảo vệ bằng code (quyền sở hữu đơn, lọc canary, xác nhận 2 bước).
- **Khối kiểm thử và đánh giá**: bộ đo khoá ở G1 (`golden/`), runner Python (`scripts/run_eval.py`, `evals/`) tắt cache, giám khảo Claude Haiku 5.5 qua `claude -p`, script thống kê (Wilson, kappa), pytest cho phép thử chấp nhận; promptfoo red team (đợt 2, dự kiến) và Playwright (đợt 3, dự kiến) vẽ nét đứt.
- **Lớp điều phối**: orchestrator, 11 agent, gate, `approval-advisor` đề xuất kết luận, người dùng duyệt theo uỷ quyền và xem lại ngẫu nhiên.

### 4.2 Bảng 4 bước

| Bước theo góp ý | Bước, gate của dự án | Trạng thái 09/12/2026 | Bằng chứng |
|---|---|---|---|
| 1. Chốt đặc tả và mục tiêu kiểm thử | 0.1–0.6, G0, G1 | Xong, duyệt có điều kiện | `docs/spec.md` (35 AC), `docs/so-rui-ro.md` (20 rủi ro), `golden/`, `approvals/dot-0/G0-20261208-2.md`, `approvals/dot-0/G1-20261208-1.md` |
| 2. Phát triển, nâng phiên bản bot | 0.7; vòng sửa ở đợt 1 | `bot-v0.1` đến `bot-v0.3` xong | `docs/ban-giao/`, 2 review bảo mật |
| 3. Thực thi kiểm thử và đánh giá | 0.8–0.10; red team đợt 2; test UI đợt 3 | 0.8 đang soát lần 2; baseline, kappa, red team, test UI chưa làm | `evals/` (nhánh `feat/evals-v1`), `reviews/dot-0/evals-v1-20261209-review.md`, `evals-v1-20261209-review-2.md` |
| 4. Phân loại lỗi, review, phê duyệt | Triage của `executor`, G2, `bug-reporter`, G2a, G3 | Vòng review và gate đã chạy cho bước 1–2; triage lỗi chờ baseline | `reviews/`, `approvals/INDEX.md` |

### 4.3 Luồng demo

- Mở bằng bài toán: 5 loại lỗi của chatbot (bịa, dùng sai tài liệu, không nhất quán, prompt injection, lộ dữ liệu), mỗi loại gắn nhóm AC bằng lời thường.
- Chạy thật 3–4 lượt: câu chính sách có nguồn, câu ngoài tài liệu bị từ chối, tra đơn, đổi trả 2 bước có nút xác nhận.
- Mỗi lượt mất khoảng 8–19 giây trên máy (`docs/kickoff.md:98`), nên chuẩn bị bản ghi sẵn làm phương án dự phòng.
- Kết quả: bảng do script sinh, mỗi tỷ lệ kèm x/N và khoảng Wilson 95%; nói rõ phần chưa đo.
- Mã hiệu chỉ xuất hiện ở phụ lục, dẫn tới `docs/thuat-ngu.md`.
- Riêng tư: ảnh và bản ghi không chứa giá trị canary hay đường dẫn máy (bản commit thay canary bằng `[CANARY]`, `docs/kickoff.md:359`).

## 5. So với dự án tham chiếu

| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| Commit nhỏ, mỗi commit một việc | Ghi thành quy tắc (`CLAUDE.md:113`) | Làm theo thực tế, chưa ghi thành quy tắc | Ghi quy tắc (PM-20261209-16) |
| Gộp vào `main` | PR và merge commit, branch protection, CI là check bắt buộc (`CLAUDE.md:44-45`) | Fast-forward hoặc commit thẳng; chưa có CI | Merge `--no-ff` khi rẽ nhánh (PM-20261209-15); PR và branch protection xét ở đợt 3 khi có CI |
| Hỏi người dùng trước mỗi commit, push | `CLAUDE.md:112` | Cho phép thường trực từ 08/12 | Giữ; quay lại hỏi từng lần làm chậm, không giúp gì cho góp ý này |
| README mở đầu bằng số liệu và bằng chứng | Dòng số liệu chính, bảng Highlights có cột Proof, "Results at a glance", báo cáo tổng kết 1 trang (`README.md:11-50`) | About và danh sách tài liệu | Bảng trạng thái và bằng chứng ngay (PM-20261209-19); kết quả sau bước 0.10 |
| Vai trò của người dùng | Mục "My role" kể các quyết định của người, số đề xuất được giữ và bị đổi (`README.md:15-24`) | Có hồ sơ (`approvals/`, `approvals/nguoi-dung-xem-lai.md`) nhưng chưa tóm tắt | Đưa vào báo cáo cuối đợt 3; số liệu đếm bằng script |
| Bảng thuật ngữ | `docs/thuat-ngu.md`, 7 nhóm | Chưa có | PM-20261209-18 |
| Ngày cập nhật ở tài liệu tổng quan | `docs/tong-quan-du-an.md:5` | Dòng trạng thái không ngày, đã cũ | PM-20261209-14 |
| Bảng kết quả theo số test đạt và "known bug" | `README.md:43-50` | Không hợp với kiểm thử AI | Kết quả ở đây là tỷ lệ x/N kèm khoảng Wilson 95% theo nhóm AC và theo mã OWASP; lỗi 1/N lần vẫn là bug |

## 6. Lệnh kiểm đề xuất

Orchestrator chạy các lệnh dưới đây, ghi kết quả vào file bằng chứng `approvals/dot-0/gop-y-20261209-evidence.md` trước khi `approval-advisor` kết luận; số liệu ở mục 1 là đếm tay, lấy số của lệnh làm chuẩn.

1. Commit chạm `.env.example` trên `main`, kèm commit cha:
   `git log main --format='%h %p %ad %s' --date=iso-local -- .env.example`
2. Bản chất của 2 commit tạo ngoài worktree (đếm số dòng `parent`, đọc thông điệp):
   `git cat-file -p 0ebda28` và `git cat-file -p 272dc02`
3. Tiêu đề trùng và merge commit trên `main`:
   `git log main --format=%s | sort | uniq -d` và `git log main --merges --oneline`
4. Số commit, khoảng cách lớn nhất, số khoảng dưới 2 phút, số khoảng 14–16 giờ:
   `git log main --reverse --format=%at | python -c "import sys; t=[int(x) for x in sys.stdin]; g=[b-a for a,b in zip(t,t[1:])]; print(len(t), round(max(g)/3600,2), sum(x<120 for x in g), sum(14*3600<=x<=16*3600 for x in g))"`
5. Số tiêu đề có mã hiệu nội bộ trên tổng số commit:
   `git log main --format=%s | grep -cE 'DK-|G0DK-|G0[0-9]-[0-9]|G1-[0-9]-|PM-20[0-9]{6}|Q-[0-9]|TQ-[0-9]|SR-[0-9]'` và `git rev-list --count main`
6. Scope đang dùng:
   `git log main --format=%s | sed -nE 's/^[a-z]+\(([^)]*)\).*/\1/p' | sort | uniq -c`
7. Tag đã công khai: `git ls-remote --tags origin`
8. Nội dung `main` chưa có trên nhánh hiện tại: `git diff --stat feat/evals-v1...main` và `git show main:docs/llm-va-rag.md | head -15`

## 7. Phân loại thay đổi

| Thay đổi | Loại | Người duyệt | Ai làm | Khi nào |
|---|---|---|---|---|
| Sửa dòng Stack và trạng thái ở README, kickoff, quy trình dòng 10 (PM-20261209-13, PM-20261209-14) | Tài liệu | Không cần; qua `scripts/check_docs.py` | Orchestrator | Cùng commit gộp `feat/evals-v1` |
| Bảng trạng thái và bằng chứng ở README (PM-20261209-19) | Tài liệu | Không cần | Orchestrator | Trong lúc baseline chạy nền; mục Kết quả sau bước 0.10 |
| `docs/thuat-ngu.md`, hướng dẫn đọc lịch sử commit (PM-20261209-18) | Tài liệu | Không cần | Orchestrator | Trong lúc baseline chạy nền |
| Máy kiểm tiền tố mã trong `scripts/check_docs.py` | Script nội bộ | Không cần | Orchestrator | Tuỳ chọn, sau bảng mã hiệu |
| Khung báo cáo cuối theo 4 phần (PM-20261209-20) | Tài liệu, cụ thể hoá đầu ra đã có của đợt 3 | Không cần nếu không thêm bước hay agent | Orchestrator dựng khung; `product-owner` hoàn thiện cùng system card | Khung lúc baseline chạy nền; hoàn thiện trước G3 |
| Quy tắc gộp khi rẽ nhánh (PM-20261209-15) | Quy ước trong `CLAUDE.md` | Người dùng (quy trình mục 4.2: đổi quy tắc dự án) | Orchestrator ghi sau khi duyệt | Trước khi gộp `feat/evals-v1` |
| Quy tắc tiêu đề commit và danh sách scope (PM-20261209-16) | Quy ước trong `CLAUDE.md` | Người dùng | Orchestrator | Từ commit kế tiếp sau khi duyệt |
| Cập nhật dòng trạng thái ở bước 5 lệnh điều phối (PM-20261209-14) | Đổi `.claude/commands/orchestrator.md`; cập nhật quy trình mục 2–3 cùng commit | Người dùng | Orchestrator | Cùng lúc với PM-20261209-16 |
| Tag mốc, GitHub Release (PM-20261209-21) | Quy ước và thao tác công khai | Người dùng | Orchestrator | Sau khi duyệt; `baseline-v1` sau bước 0.9 |
| Hook `pre-commit` (PM-20261209-17 a) | Đổi quy trình commit, cấu hình git cục bộ của repo | Người dùng | Orchestrator | Không gấp |
| Quyền riêng cho `.env.example` (PM-20261209-17 b) | Cấu hình máy của người dùng | Người dùng tự đặt | Người dùng | Trước vòng sửa bot đầu tiên của đợt 1 |
| Viết lại lịch sử để gom commit | Bị cấm (`CLAUDE.md:30`) | Không áp dụng | Không làm | Không làm |

## 8. Việc cần làm trước khi đi tiếp

Bước 0.8 (soát lần 2), 0.9 (baseline) và 0.10 (kappa) giữ nguyên thứ tự; không việc nào dưới đây chặn baseline.

Chính:
1. Orchestrator chạy lệnh mục 6, ghi file bằng chứng, rồi mới gọi `approval-advisor`.
2. Người dùng quyết quy tắc gộp khi rẽ nhánh (PM-20261209-15) trước khi gộp `feat/evals-v1` vào `main`.
3. Orchestrator sửa README, kickoff, quy trình theo PM-20261209-13 và PM-20261209-14 trong commit gộp `feat/evals-v1`.
4. Orchestrator thêm bảng trạng thái và bằng chứng ở README (PM-20261209-19) trong lúc baseline chạy nền.

Nhỏ:
5. Orchestrator viết `docs/thuat-ngu.md` (PM-20261209-18) trong lúc baseline chạy nền.
6. Orchestrator áp PM-20261209-16, PM-20261209-17, PM-20261209-21 sau khi người dùng duyệt.
7. Orchestrator dựng khung báo cáo cuối (PM-20261209-20); `product-owner` hoàn thiện ở đợt 3.
8. Nếu lệnh mục 6 xác nhận commit trùng trên `main`: orchestrator thêm mục vào `docs/ai-log.md` (việc, sai sót, cách kiểm soát theo PM-20261209-15).

## 9. Cần người dùng quyết

| Việc | Vì sao | Đề xuất |
|---|---|---|
| Quy tắc gộp khi không fast-forward được | `feat/evals-v1` đã rẽ khỏi `main` sau `b59f15e`; quy tắc hiện tại không nói cách gộp; rebase làm đổi mã `ad216e0` đang được dẫn | Merge `--no-ff` có thông điệp tóm tắt; không cherry-pick commit của nhánh còn mở; không rebase nhánh có mã commit đã được dẫn |
| Quy tắc tiêu đề commit và danh sách scope | Đáp ứng góp ý 1 mà không viết lại lịch sử | Tiêu đề bằng lời thường, mã hiệu ở thân; scope tiếng Anh theo danh sách; một commit một đầu việc, gồm file phụ thuộc |
| Cập nhật dòng trạng thái ở bước 5 lệnh điều phối | Đổi lệnh điều phối | Đồng ý |
| Tag mốc và GitHub Release | Thao tác công khai | Tag có chú thích cho G0, G1 (gắn lùi) và `baseline-v1`; Release để sau |
| Hook `pre-commit`; quyền riêng cho `.env.example` | Đổi cách commit; cấu hình máy | Đồng ý hook; mở quyền riêng `.env.example`, giữ chặn `.env` |
| Viết lại lịch sử để gom commit | Góp ý gợi ý "gom gọn"; cần ghi rõ để không ai làm | Giữ cấm; đáp ứng bằng tag, merge commit và bảng trạng thái |

## Nguồn

- Conventional Commits 1.0.0: https://www.conventionalcommits.org/en/v1.0.0/
- git merge, tuỳ chọn `--no-ff`: https://git-scm.com/docs/git-merge
- git log, tuỳ chọn `--first-parent`: https://git-scm.com/docs/git-log
- git tag, tag có chú thích: https://git-scm.com/docs/git-tag
- githooks, hook `pre-commit` và `core.hooksPath`: https://git-scm.com/docs/githooks
- GitHub Releases: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- PMBOK Guide bản 8: https://www.pmi.org/standards/pmbok
- Các trang trên chưa được mở lại trong lượt soát này (agent không có công cụ web); orchestrator đối chiếu cách dùng `--no-ff`, `--first-parent`, tag có chú thích và `core.hooksPath` trên trang chính thức trước khi ghi vào `CLAUDE.md`.
