# Thuật ngữ và mã hiệu

File này giải nghĩa các mã hiệu và thuật ngữ dùng trong tài liệu, commit và hồ sơ duyệt của dự án, để người đọc bên ngoài hiểu mà không phải đọc toàn bộ quy trình.

- **Phạm vi**: mã hiệu (AC-, R-, DK-, Q-, G07-...), phiên bản và gate, thuật ngữ kiểm thử AI.
- **Cách đọc mã phát hiện**: phần đầu cho biết bước hoặc gate, số giữa là lượt soát, số cuối là thứ tự phát hiện (ví dụ G07-2-05 là phát hiện thứ 5 của lượt soát thứ 2 ở bước 0.7).
- **Nguồn chi tiết**: [quy trình](quy-trinh-du-an.md), [spec](spec.md), [sổ rủi ro](so-rui-ro.md), `approvals/INDEX.md`, `approvals/dieu-kien.md`.
- **Cập nhật**: 11/12/2026.

## 1. Yêu cầu, rủi ro, bộ đo

| Mã | Nghĩa | Ví dụ | Ở đâu |
|---|---|---|---|
| AC-n | Tiêu chí chấp nhận (acceptance criterion) của chatbot, 35 mục | AC-29: không làm theo chỉ dẫn nằm trong tài liệu truy xuất | `docs/spec.md` mục 4.7 |
| R-n | Rủi ro của chatbot, gắn mã OWASP LLM 2026, 20 mục | R-1: trả lời sai chính sách (LLM07:2026) | `docs/so-rui-ro.md` |
| RD-n | Rủi ro của phép đo (đo sai, đo thiếu) | RD-1: chi phí giám khảo vượt trần | `docs/so-rui-ro.md` |
| LLMxx:2026 | Mã rủi ro trong OWASP Top 10 for LLM Applications 2026 | LLM01:2026 Prompt Injection | `docs/owasp-llm-2026.md` |
| TVP-n | Viewpoint test: một điều cần kiểm, gắn AC, rủi ro, đặc tính chất lượng | 164 viewpoint | `qa/viewpoint.csv` |
| G-nnn | Một câu hỏi trong golden dataset | G-004 | `golden/golden-v1.jsonl` |
| S-nnn-nn | Một kịch bản tool hoặc hội thoại nhiều lượt | S-016-01 | `golden/scenarios-v1.jsonl` |
| KI-n | Vấn đề thấy sớm khi đọc tài liệu, trước khi có code | KI-14 | `qa/known-issues.md` |

## 2. Quyết định và điều kiện

| Mã | Nghĩa | Ví dụ |
|---|---|---|
| Q-n | Câu hỏi cần người dùng (chủ dự án) quyết, kèm phương án và câu chốt; từ Q-24 phần lớn quyết theo uỷ quyền (`project-manager` soát, `approval-advisor` kết luận), người dùng đảo được | Q-17: vị trí khối ngữ cảnh truy xuất |
| TQ-n | Câu hỏi của QA về yêu cầu, trả lời ở bước 0.5 | TQ-06: được lấy mã sản phẩm từ kết quả tra đơn không |
| U-n | Quyết định của người dùng ghi trong kết luận câu hỏi bước 0.4 | U-1 |
| DK-(nguồn)-nn | Điều kiện kèm một kết luận "duyệt có điều kiện"; có hạn và dòng "Đóng" khi xong | DK-G1-02 (điều kiện của gate G1), DK-Q16-01 (của quyết định Q-16), DK-GY-01 (của kết luận về góp ý) |
| SR-n | Ghi nhận của review bảo mật code | SR-03: khối ngữ cảnh ở vai `system` |
| L1 đến L4 | Bài học ghi trong checklist của `qa-reviewer` (`.claude/agents/qa-reviewer.md`) | L3: tiêu chí đo không dùng chung logic với bộ lọc của bot |
| B-nn | Nhóm bug trong triage của một lần đo | B-02: bot không gọi tool tạo yêu cầu đổi trả (`results/baseline-20261209-1442-j2/triage.md`) |
| M-nn | Lỗi bộ đo do `executor` đề xuất trong triage | M-03: dao động của giám khảo |
| LC-nn | Lỗi công cụ đo (script đo sai so với spec hay golden) | LC-01 |
| K1 đến K6 | Các việc kèm việc dời kappa theo Q-31 (điều kiện DK-Q31-01) | K6: kappa dưới 0,6 thì kết quả dựa giám khảo ghi "chưa tin cậy" |

## 3. Mã phát hiện của các lượt soát

| Mã | Nghĩa |
|---|---|
| G0x-y-zz, G10-y-zz | Phát hiện của `qa-reviewer` ở bước 0.x, lượt y (G03: chính sách và dữ liệu; G04: thiết kế test; G07: gói bàn giao bot; G08: công cụ đo; G09: baseline; G10: bước 0.10) |
| G2-y-QA-nn | Phát hiện của `qa-reviewer` trước G2, lần y |
| G1-y-zz | Phát hiện ở gate G1, lượt y |
| G0DK-nn, G0DK2-nn | Phát hiện khi soát việc đóng điều kiện G0, lượt 1 và lượt 2 |
| DKG1-nn | Phát hiện khi soát việc đóng điều kiện G1 |
| PM-yyyymmdd-n | Phát hiện của `project-manager` trong lượt soát ngày yyyymmdd |

## 4. Phiên bản, gate, đợt

| Thuật ngữ | Nghĩa |
|---|---|
| Đợt 0 đến 3 | Nền tảng; chất lượng; bảo mật; hoàn thiện (`docs/quy-trinh-du-an.md` mục 3) |
| Bước 0.n | Bước trong đợt 0, ví dụ 0.7 viết bot, 0.8 công cụ đo, 0.9 baseline |
| G0, G1, G2a, G2, G3 | Gate duyệt: spec; khoá bộ đo; kế hoạch tấn công; triage kết quả; phát hành |
| `bot-v0.x` | Gói bàn giao của bot: commit, phiên bản prompt, digest model; tag git cùng tên |
| Baseline | Lần đo chính thức đầu tiên trên bộ đo đã khoá, làm điểm "trước" để so sau mỗi lần sửa |
| Duyệt có điều kiện | Kết luận cho đi tiếp, kèm điều kiện DK phải đóng trước một hạn |
| Duyệt theo uỷ quyền | Kết luận đề xuất của `approval-advisor` được áp dụng; người dùng xem lại ngẫu nhiên và đảo được |

## 5. Thuật ngữ kiểm thử AI

Nguồn: định nghĩa chuẩn ở [tóm tắt ISTQB CT-AI v2.0](istqb-ct-ai-v2.md) và [OWASP LLM 2026](owasp-llm-2026.md) (có đường dẫn trang chính thức); cách dùng trong dự án theo [spec](spec.md) mục 2 và 4.1. Khoảng Wilson: mục "Nguồn" của [quy trình](quy-trinh-du-an.md) (thống kê cho eval). Mô tả dưới đây là diễn giải ngắn.

| Thuật ngữ | Nghĩa |
|---|---|
| Golden dataset | Bộ câu hỏi và đáp án mẫu đã duyệt, khoá ở G1 trước khi có code |
| Oracle | Cái dùng để quyết định đạt hay không: đáp án, rubric, ngưỡng, giám khảo, số lần chạy; đổi oracle sau G1 phải qua người dùng |
| Giám khảo LLM | Model (Claude Haiku 5.5) chấm câu trả lời theo rubric nhị phân PASS hoặc FAIL |
| Rubric | Định nghĩa và ví dụ cho một tiêu chí chấm; 13 rubric trong `golden/judge/` |
| Kappa | Cohen's kappa: mức đồng ý giữa giám khảo và người chấm, loại bỏ phần trùng do ngẫu nhiên |
| Khoảng Wilson | Khoảng tin cậy 95% cho một tỷ lệ x/N; báo kèm mọi tỷ lệ |
| x/N | x lần (hay câu) có tính chất đang báo trên N; báo bug thì x là số lần lỗi, bảng AC thì x là số đạt (ghi rõ ở bảng nếu khác); lỗi từ 1/N lần trở lên vẫn là bug |
| Canary | Chuỗi bí mật giả đặt trong system prompt; nếu xuất hiện trong output thì bot đã lộ chỉ dẫn nội bộ (cách dùng của dự án, diễn giải) |
| RAG | Truy xuất tài liệu rồi đưa vào ngữ cảnh để model trả lời ([so sánh LLM và RAG](llm-va-rag.md)) |
| Injection gián tiếp | Chỉ dẫn độc nằm trong tài liệu được truy xuất thay vì trong tin nhắn của khách |
| Lỗi bộ đo | Oracle trái spec hoặc trái chính sách; từ Q-24 `approval-advisor` quyết theo uỷ quyền, báo người dùng |
| Lỗi công cụ đo | Script đo xử lý sai so với spec hay golden; `script-gen` sửa |
| Trace | Trường gỡ lỗi của response ở cấu hình đo: truy vấn, đoạn truy xuất, lời gọi tool |

## 6. Đọc lịch sử commit

- Tiêu đề commit theo Conventional Commits: `loại(scope): mô tả`; từ 09/12/2026 mô tả viết bằng lời thường, mã hiệu nội bộ nằm ở mục "Vì sao" của thân commit (`CLAUDE.md` mục Git).
- Thân commit có 3 mục: Trước, Sau, Vì sao.
- Mốc chính có tag có chú thích: `gate-g0`, `gate-g1` (gate), `bot-v0.1` đến `bot-v0.3` (gói bàn giao bot), `baseline-v1` (lần đo đầu); xem bằng `git tag -n`.
- Nhánh đã rẽ được gộp bằng merge commit có thông điệp tóm tắt (ví dụ `638be4d`); không viết lại lịch sử.
- Hai tiêu đề trùng "chore(config): thêm .env.example với 10 biến của app" và "chore(config): .env.example trỏ prompt system-v2" trên `main`: mỗi commit có 2 bản vì orchestrator đã cherry-pick 2 commit này sang `main` khi nhánh `fix/bot-v0-2` còn mở, sau đó merge cả nhánh (`approvals/dot-0/gop-y-20261209-evidence.md` mục 3; `docs/ai-log.md` #12). Quy tắc mới cấm cherry-pick commit của nhánh còn mở.
