# Review dự án: phương án cho Q-10 (khoá API giám khảo), 08/12/2026

File này ghi kết quả soát cấp dự án của project-manager về cách xử lý Q-10 khi máy chưa có khoá API cho giám khảo Claude Haiku 5.5.

- **Phạm vi**: `q-and-a.md` (Q-01, Q-02, Q-08, Q-10), `docs/quy-trinh-du-an.md` mục 3, 4.1, 4.2, 7, 8; `docs/spec.md` mục 4.1, 4.1.1, 4.6, AC-34; `docs/so-chi-tieu.md`; `scripts/probe_latency.py`; `.gitignore`; nhánh `docs/dot-0-g0`, commit d40a483
- **Kết luận**: Đi tiếp
- **Số phát hiện**: Nghiêm trọng 0, Chính 2, Nhỏ 2
- **Đối chiếu**: PMBOK bản 8, CT-AI v2.0, dự án tham chiếu

## Tóm tắt khuyến nghị

- Chọn phương án D: giữ phương án A (Haiku 5.5, Q-02 không đổi), thêm mốc quyết định ở G1 và phương án dự phòng có số đo.
- Q-10 hiện không chặn việc nào: chính sách, golden, rubric, bot đều làm được khi chưa có khoá.
- G1 khoá mã model `claude-haiku-5-5`, không cần khoá API; khoá API chỉ bắt buộc khi chạy baseline.
- Mốc quyết định thật là G1: đổi giám khảo trước G1 thì chỉ sửa spec; đổi sau G1 là đổi oracle, phải khoá lại và soát lại.
- Không đề xuất phương án B lúc này: đảo quyết định của người dùng (Q-02) khi chưa có thông tin mới, và ước tính thời gian chạy vượt dấu hiệu rủi ro "quá 3 giờ" (mục 8 quy trình).
- Không làm phương án C đầy đủ: rubric theo spec 4.1.1 đã không phụ thuộc model, chỉ `golden/judge/config.json` khác; viết 2 bản cấu hình dễ gây nhầm bản nào được khoá ở G1.

## So sánh phương án

| Tiêu chí | A: Haiku 5.5, người dùng tạo khoá | B: giám khảo local khác họ | C: chuẩn bị cả hai | D (đề xuất): A + mốc G1 + dự phòng có điều kiện |
|---|---|---|---|---|
| Chi phí API | Khoảng $0,121 mỗi lần chạy golden (spec 4.6), trong trần $10 | $0 | Như A hoặc B | Như A, thêm khoảng $0,01 cho lần chạy thử rubric (PM-20261208-25) |
| Thời gian mỗi lần chạy golden (phần giám khảo, ước tính, diễn giải) | Gọi API, vài phút đến vài chục phút | 606 lần x 10–30 giây: khoảng 1,7–5,1 giờ, chưa tính thời gian bot | Như A hoặc B | Như A |
| RAM | Không dùng RAM máy | gemma3:4b khoảng 3,4 GB, bot + bge-m3 khoảng 3,4 GB, RAM trống khoảng 5,2 GB: không nạp cùng lúc, phải chạy 2 pha (thu output bot, dỡ model, rồi chấm) | Như B nếu chọn B | Không phát sinh |
| Chất lượng phép đo (diễn giải) | Model API lớn hơn, khả năng hiểu tiếng Việt và tiêu chí tinh (faithfulness, canary biến đổi) tốt hơn; rủi ro kappa < 0,6 thấp hơn | Model 4B chấm tiếng Việt, rủi ro kappa < 0,6 cao hơn; kappa chỉ biết ở baseline, khi đó sửa giám khảo là đổi oracle sau G1 | Như A hoặc B | Như A, thêm kiểm rubric trước G1 |
| Quản trị (mục 4.2) | Không cần quyết mới: Q-01, Q-02 đã duyệt dùng API trả phí trong trần; chỉ cần người dùng thao tác tài khoản | Đảo Q-02 của người dùng và là việc do trợ lý đề xuất: phải người dùng quyết | Không cần quyết, nhưng tốn công và gây nhầm khi khoá | Không cần quyết mới cho phần A; phần kiểm rubric trước G1 là việc do trợ lý đề xuất, chuyển người dùng |
| Phụ thuộc người dùng | Có: tạo khoá, nạp tiền | Không | Có | Có, nhưng chỉ chặn baseline |

Lệnh kiểm (chờ orchestrator chạy):
- Thời gian phần giám khảo local: `python -c "print(round(606*10/3600,2), round(606*20/3600,2), round(606*30/3600,2))"` (kỳ vọng 1.68 3.37 5.05).
- Chi phí chạy thử rubric 12 tiêu chí x 4 ví dụ: `python -c "print(round(48*1500*0.10/1e6 + 48*100*0.50/1e6, 4))"` (kỳ vọng 0.0096).

## Phát hiện

| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261208-24 | Chính | Schedule, Risk | `docs/quy-trinh-du-an.md:182`; `docs/spec.md:325`; `q-and-a.md:22` | Rủi ro "Chưa có khoá API" chỉ có dấu hiệu kích hoạt ở baseline và cách giảm là "báo trước". Mốc quyết định thật là G1: nếu đến baseline vẫn không có khoá thì đổi giám khảo đã là đổi oracle sau G1, phải khoá lại rubric, cấu hình, SHA-256 và soát lại | Dòng 182: dấu hiệu kích hoạt "nộp G1 mà `.env` chưa có khoá"; cách giảm "hỏi lại người dùng giữ Haiku 5.5 (chờ khoá, chỉ chặn baseline) hay đổi giám khảo local, kèm số đo độ trễ giám khảo local". Ghi mốc này vào Q-10 và spec dòng 325 |
| PM-20261208-25 | Chính | Governance (embed quality) | `docs/spec.md:93-103`; `docs/quy-trinh-du-an.md:56-57` | Rubric và prompt giám khảo được khoá ở G1 mà chưa từng được giám khảo chạy thử. Lỗi định dạng đầu ra (dòng `PASS`/`FAIL`), ví dụ mâu thuẫn hay câu hỏi chấm mơ hồ chỉ lộ ra ở baseline, khi sửa đã là đổi oracle | Thêm máy kiểm trước G1: giám khảo chấm chính các ví dụ đạt, không đạt trong 12 file rubric (khoảng 48 lần gọi, khoảng $0,01), mọi ví dụ phải ra đúng nhãn; kết quả vào bằng chứng G1. Đây không phải kappa (ví dụ do QA viết), chỉ là kiểm rubric chạy được. Cần khoá API trước G1, nên đây là lý do để mời người dùng tạo khoá sớm; không có khoá thì G1 ghi rõ chưa chạy thử |
| PM-20261208-26 | Nhỏ | Finance | `docs/quy-trinh-du-an.md:164` | Ghi "khoảng $0,11" mỗi lần chạy golden; spec 4.6 sau DK-G0-07 đã tính lại là $0,121 (606 lần gọi) | Sửa thành "khoảng $0,121 (spec mục 4.6)" |
| PM-20261208-27 | Nhỏ | Stakeholders, bảo mật | `q-and-a.md:22` | Q-10 chưa nêu cách người dùng đưa khoá vào máy; rủi ro người dùng dán khoá vào khung chat, khoá nằm trong lịch sử phiên | Hướng dẫn gửi người dùng ghi rõ: tự tạo `.env`, không dán khoá vào chat; script kiểm khoá chỉ in "có" hoặc "không" |

## So với dự án tham chiếu

| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| File mẫu biến môi trường | Có `.env.example`, README có bảng biến môi trường | `.gitignore` đã chừa `.env.example` nhưng chưa có file; `bot-dev` mới được giao tạo ở bước code | Tạo `.env.example` ngay với dòng `ANTHROPIC_API_KEY=` để người dùng chép |
| Che bí mật trong log | Log API che bí mật | Spec 4.5 che canary; chưa nói tới khoá API trong log | Script giám khảo không ghi header hay khoá vào log (giao `script-gen` khi viết cấu hình đo) |
| CI và bí mật | CI chạy bản cục bộ không cần secrets | CI ở đợt 3 chưa thiết kế | Ghi chú cho đợt 3: CI chỉ chạy máy kiểm, không gọi giám khảo, để không cần secrets |

## Việc cần làm trước khi đi tiếp

Orchestrator tự làm ngay (không vượt quyền, không đổi oracle, không chi tiền):
1. Không đổi Q-02, không dừng dự án: tiếp tục bước kế tiếp của đợt 0 (chính sách, golden, rubric) vì không bước nào cần khoá trước G1.
2. Gửi người dùng một hướng dẫn ngắn cho Q-10 (6 bước), kèm 2 mốc: mốc mềm trước khi nộp G1 (để chạy thử rubric), mốc cứng trước baseline:
   - đăng nhập trang quản trị Anthropic;
   - nạp tín dụng trả trước không quá $10 và tắt tự động nạp thêm nếu có (diễn giải: tín dụng trả trước tự làm trần; orchestrator cần kiểm lại trên trang tài liệu chính thức trước khi gửi);
   - đặt hạn mức chi tiêu bằng $10 nếu trang quản trị có;
   - tạo một khoá riêng cho dự án;
   - tự tạo file `.env` ở thư mục gốc repo với dòng `ANTHROPIC_API_KEY=<khoá>`;
   - không dán khoá vào khung chat; báo "đã xong" để orchestrator chạy script kiểm.
3. Tạo `.env.example` (một dòng giữ chỗ); `.gitignore` dòng 6–8 đã chặn `.env` và `.env.*`, chừa `.env.example`.
4. Viết `scripts/check_judge_key.py`: đọc `.env`, in "có khoá" hoặc "chưa có khoá", không in giá trị hay tiền tố; tuỳ chọn `--ping` gọi 1 lần `max_tokens` 1 để xác nhận khoá và mã model `claude-haiku-5-5` hợp lệ, ghi chi phí vào `docs/so-chi-tieu.md`.
5. Sửa `docs/quy-trinh-du-an.md` dòng 164 (PM-20261208-26) và dòng 182 (PM-20261208-24); cập nhật Q-10 trong `q-and-a.md` với 2 mốc và hướng dẫn.
6. Mỗi báo cáo tiến độ giữ dòng "Q-10: chờ người dùng" cho tới khi script kiểm báo có khoá.

Orchestrator làm có điều kiện (chỉ khi bắt đầu bước `test-impl` viết rubric mà vẫn chưa có khoá):
7. Thêm chế độ `judge` vào `scripts/probe_latency.py` (prompt khoảng 1.500 token, đầu ra ngắn `PASS`/`FAIL` + lý do), tải `gemma3:4b`, dỡ bot trước khi đo, đo 5 lần; ghi p50, max và RAM vào bằng chứng G1 để người dùng có số khi quyết ở mốc G1. Không tải `llama3.1:8b`: khoảng 4,9 GB gần hết RAM trống, và `qwen2.5:7b` cùng cỡ đã mất khoảng 56 giây mỗi lượt.

Việc người dùng làm:
8. Tạo khoá theo hướng dẫn ở bước 2.

## Cần người dùng quyết

| Việc | Vì sao | Đề xuất |
|---|---|---|
| Thêm máy kiểm "giám khảo chạy thử trên ví dụ của rubric" trước G1 (PM-20261208-25) | Việc do trợ lý đề xuất, thêm bước vào quy trình (mục 4.2) | Đồng ý; chi phí khoảng $0,01, giảm khả năng phải đổi oracle sau G1 |
| Nếu đến lúc nộp G1 vẫn chưa có khoá: giữ Haiku 5.5 hay đổi giám khảo local (PM-20261208-24) | Đảo Q-02 là quyết định của người dùng; sau G1 là đổi oracle | Chưa cần quyết bây giờ; orchestrator hỏi lại ở mốc G1 kèm số đo từ bước 7 |
