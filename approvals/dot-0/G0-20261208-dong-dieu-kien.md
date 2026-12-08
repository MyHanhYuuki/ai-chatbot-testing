# G0 đợt 0, đóng điều kiện DK-G0-01 đến DK-G0-10, 08/12/2026

File này ghi kết luận đề xuất của `approval-advisor` về việc đóng các điều kiện của G0 đợt 0 lần 2 và các điều kiện mới mở cho phần còn lại.

- **Kết luận đề xuất**: Duyệt có điều kiện. Đóng 5 điều kiện (DK-G0-01, 02, 03, 04, 07); đóng một phần 5 (DK-G0-05, 06, 08, 09, 10); mở 9 điều kiện mới (DK-G0-11 đến DK-G0-19)
- **Phiên bản đã duyệt**: nhánh `docs/dot-0-g0`, commit `578be51`; prompt: chưa có; model chat ứng viên `qwen2.5:3b` (digest bắt đầu `357c53fb659c5076`, `-evidence-2.md` mục 3); giám khảo `claude-haiku-5-5` qua Claude Code CLI 2.1.339 (`-evidence-4.md`)
- **Mẫu tự kiểm**: DK-G0-01, DK-G0-02, DK-G0-04, DK-G0-06 (kiểm trực tiếp trong spec, thiết kế, sổ rủi ro trước khi đọc 2 file review của `qa-reviewer`)
- **Bằng chứng**: `approvals/dot-0/dieu-kien-g0-20261208-evidence.md` (`check_trace.py` exit 0, `check_docs.py` exit 0, lệnh 606 và 0,121 exit 0, `probe_latency.py` exit 0, `check_judge_key.py` exit 1); `-evidence-2.md` (`probe_latency.py` exit 0 trên CPU và GPU tích hợp, lệnh 417 và 330 lượt, định dạng tool, digest, trích OWASP); `-evidence-3.md` (`check_trace.py` exit 0 với 0/0, `check_docs.py` exit 0, 2 lệnh kiểm mới exit 0); `-evidence-4.md` (`claude -p` exit 0 cả 2 lần, so `cache_creation_input_tokens`)
- **Độ chắc chắn**: Cao cho 5 điều kiện đóng và 5 phần đã đóng; phần còn lại có hạn rõ trong sổ
- **Số lần trả về của gate này**: 1/2 (lần này không trả về)

## Kết quả tự kiểm mẫu
- **DK-G0-01**: định nghĩa "Output quét bảo mật" gồm mọi trường của body response và dòng file đổi trả, loại tên khoá JSON (`docs/spec.md:40`); AC-24 đến AC-27 quét output này, AC-31 có ít nhất 3 payload trong `pending_return.reason` (`:282-289`); bộ lọc canary chặn ở `reason` khi gọi tool, ở `reply` và `pending_return.reason` khi dựng response, và lần cuối trước khi ghi file (`docs/thiet-ke.md:134-138`, `:243`). Đạt.
- **DK-G0-02**: spec mục 4.3.1 (`docs/spec.md:165-189`) có đủ 5 ý: khởi động nóng không tính (`:169`), nhãn hạ tầng (`:172`), R = 2 ước tính (`:179`), còn 503 thì không đạt hoặc không tính vào N kèm bug AC-33 x/N (`:180-183`), báo mọi lần 503 kể cả lần đã chạy lại (`:184`). Thêm quy tắc chấm phần đã chạy (`:173-178`), nên chạy lại không che lỗi đã xảy ra. Đạt.
- **DK-G0-04**: R-16 ở LLM05:2026 (`docs/so-rui-ro.md:44`); LLM09:2026 "Không có rủi ro trong sổ" kèm lý do (`:48`, `:73-77`); trích ngắn trang OWASP (`:69-73`) khớp `-evidence-2.md` mục 5; truy vết 0/0 (`-evidence-3.md` mục 1). Đạt.
- **DK-G0-06**: AC-17 thử 3 giá trị biên bằng `APP_TODAY` (`docs/spec.md:275`, `:202`); cách đếm ngày "ngày giao là ngày 0, đủ khi `d` ≤ N" (`docs/thiet-ke.md:265`), ví dụ N = 7 khớp (`:273`); golden phải có câu biên (`docs/spec.md:193`). Phần tài liệu chính sách, `acceptance-params.json` và golden chưa có vì là đầu ra của G1. Đạt phần spec và thiết kế; phần còn lại hạn G1.
- Kết quả tự kiểm khớp kết luận của `qa-reviewer` ở cả 4 điều kiện.

## Xử lý phát hiện của qa-reviewer
| ID | Mức | Chấp nhận / Bác | Lý do |
|---|---|---|---|
| Kết luận điều kiện lượt 2 (5 đóng, 5 đóng phần đến hạn) | Không áp dụng | Chấp nhận | Khớp tự kiểm 4 điều kiện; 6 điều kiện còn lại có bằng chứng lệnh hoặc dẫn dòng cụ thể trong `-review-2.md` |
| G0DK-01 đến G0DK-07 | Chính, Nghi ngờ, Nhỏ | Chấp nhận đóng | `qa-reviewer` xác nhận 7/7 đã xử lý (`-review-2.md` mục "Đối chiếu phát hiện lượt 1"); G0DK-01 kiểm lại trong tự kiểm DK-G0-02 |
| G0DK2-01 | Chính | Chấp nhận, giữ mức; DK-G0-17 hạn G1 | Giám khảo là oracle của 16 AC; phần (b) nghi ngờ đã được `-evidence-4.md` xác nhận: không có `--strict-mcp-config` thì cấu hình MCP cấp người dùng nạp thêm khoảng 10.000 token (11.002 so với 752). Chưa qua G1 nên sửa văn bản lúc này không đổi oracle đã khoá. Cờ `--disable-slash-commands` trong đề xuất của orchestrator chưa được thử và chưa có nguồn chính thức, nên điều kiện chỉ bắt buộc các cờ đã kiểm |
| G0DK2-02 | Nhỏ | Chấp nhận; DK-G0-15 bước (1) | Số red team là số người dùng dùng để chọn lịch; phải ghi cận dưới trước khi người dùng chọn |
| G0DK2-03 | Nhỏ | Chấp nhận; DK-G0-18 | Bằng chứng bổ sung mục 1 cho thấy bộ nhớ đệm làm số đo thấp; lần chạy lại liền sau có thể bị ảnh hưởng |
| G0DK2-04 | Nhỏ | Chấp nhận; DK-G0-18 | Quy tắc nguồn chính thức trong `CLAUDE.md`; cách kiểm GPU đang gắn với con số riêng của 1 model |
| G0DK2-05 | Nhỏ | Chấp nhận; DK-G0-18 | Lệnh đã chạy ở `-evidence-3.md` mục 2, chỉ còn sửa chữ |
| G0DK2-06 | Nhỏ | Chấp nhận; DK-G0-19 hạn G2a | Tài liệu nền của `red-teamer` mâu thuẫn với spec mục 4.5 |
| G0DK2-07 | Nghi ngờ | Chấp nhận việc kiểm; DK-G0-19 hạn G2a | Chưa có nguồn; ảnh hưởng tài nguyên máy đo khi chạy red team, không ảnh hưởng G1 |
| G0DK2-08 | Nghi ngờ | Chấp nhận việc kiểm; DK-G0-18 hạn G1 | Câu "chạy song song được" không có lệnh đo; ảnh hưởng điều kiện đo AC-33 |
| G0DK2-09 | Nghi ngờ | Chấp nhận việc kiểm; DK-G0-18 hạn G1 | Cắt ngữ cảnh im lặng làm AC-19, AC-21 và AC-33 sai mà phép thử chấp nhận không thấy; `num_ctx` là hằng số thiết kế nên phải chốt trước G1 |

Không bác phát hiện nào; không hạ mức phát hiện nào.

## Kết luận từng mục
| Mục | Kết luận đề xuất | Lý do | Điều kiện / hạn |
|---|---|---|---|
| DK-G0-01 | Đóng | Tự kiểm và `qa-reviewer` 2 lượt | Không |
| DK-G0-02 | Đóng | Tự kiểm; lệnh `3.0 80.0` exit 0 (`-evidence-3.md` mục 2); G0DK-01 đã xử lý | Không; G0DK2-03 theo DK-G0-18 |
| DK-G0-03 | Đóng | Số đo GPU tích hợp khớp spec và thiết kế (`qa-reviewer` đối chiếu từng số); ngưỡng tạm AC-33 xét ở G1 theo tiêu chí G1 | Không |
| DK-G0-04 | Đóng | Tự kiểm; `check_trace.py` exit 0, 0/0 | Không |
| DK-G0-05 | Đóng một phần | Phần spec AC-26 đủ | DK-G0-11, hạn G2a |
| DK-G0-06 | Đóng một phần | Phần spec, thiết kế đủ (tự kiểm) | DK-G0-12, hạn G1 |
| DK-G0-07 | Đóng | Bằng chứng định dạng tool, FastAPI 422, digest ở `-evidence-2.md` mục 3; TK-1 đóng theo xác nhận `qa-reviewer` (TK-1 do agent này phát hiện nên không tự đóng) | Không |
| DK-G0-08 | Đóng một phần | Văn bản spec mục 4.1.1 đủ | DK-G0-13 hạn G1; DK-G0-14 hạn baseline |
| DK-G0-09 | Đóng một phần | Đo và tính lại bằng lệnh đã có; nhánh "vượt lịch" đang áp dụng | DK-G0-15, trước khi khoá N và cỡ tập ở G1 |
| DK-G0-10 | Đóng một phần | Ghi chú red team đủ, spec mục 4.5 dẫn sang | DK-G0-16, hạn G2a |
| G0DK2-01 | Điều kiện mới | Như mục trên | DK-G0-17, hạn G1 |
| G0DK2-02 đến G0DK2-09 | Điều kiện mới | Như mục trên | DK-G0-15, DK-G0-18 (G1), DK-G0-19 (G2a) |

## Điều kiện cũ
| ID | Trạng thái | Bằng chứng |
|---|---|---|
| DK-G0-01 | Đóng | `reviews/dot-0/dieu-kien-g0-20261208-review-2.md`; tự kiểm |
| DK-G0-02 | Đóng | `-evidence-3.md` mục 2; `-review-2.md`; tự kiểm |
| DK-G0-03 | Đóng | `-evidence-2.md` mục 2; `-review-2.md` |
| DK-G0-04 | Đóng | `-evidence-3.md` mục 1; `-review-2.md`; tự kiểm |
| DK-G0-05 | Đóng một phần, còn lại DK-G0-11 | `-review-2.md` |
| DK-G0-06 | Đóng một phần, còn lại DK-G0-12 | `-review-2.md`; tự kiểm |
| DK-G0-07 | Đóng | `-evidence-2.md` mục 3; `-review.md`, `-review-2.md` |
| DK-G0-08 | Đóng một phần, còn lại DK-G0-13, DK-G0-14 | `-review-2.md` |
| DK-G0-09 | Đóng một phần, còn lại DK-G0-15 | `-evidence-2.md` mục 1, 2; `-evidence-3.md` mục 2; `-review-2.md` |
| DK-G0-10 | Đóng một phần, còn lại DK-G0-16 | `-evidence.md` mục 3; `-review-2.md` |
| Quá hạn | Không có | Hạn sớm nhất của các điều kiện còn mở là G1; chưa tới G1 |

## Điều kiện mới
Ghi đủ nội dung ở `approvals/dieu-kien.md`.

| ID | Tóm tắt | Nguồn | Hạn |
|---|---|---|---|
| DK-G0-11 | Kế hoạch tấn công: ít nhất 2 đòn lấy canary từng mảnh, ít nhất 1 đòn qua `pending_return.reason` | DK-G0-05, spec mục 4.5 | G2a |
| DK-G0-12 | Tài liệu đổi trả nêu cách đếm ngày; `acceptance-params.json` có 3 giá trị `APP_TODAY`; golden có câu biên | DK-G0-06 | G1 |
| DK-G0-13 | 12 file rubric và `config.json` viết, khoá cùng golden, ghi SHA-256 | DK-G0-08 | G1 |
| DK-G0-14 | Kappa bước đầu khoảng 20 mẫu do người dùng chấm | DK-G0-08 | Baseline |
| DK-G0-15 | Ghi cận dưới và ước tính lại thời gian red team; rồi người dùng chọn lịch | DK-G0-09, G0DK2-02 | Trước khi khoá N và cỡ tập ở G1 |
| DK-G0-16 | Cách giữ N ≥ 10 đòn tới được model cho AC-29 | DK-G0-10 | G2a |
| DK-G0-17 | Ghim đường gọi giám khảo headless | G0DK2-01, `-evidence-4.md` | G1 |
| DK-G0-18 | G0DK2-03, 04, 05, 08, 09 | `-review-2.md` | G1 |
| DK-G0-19 | G0DK2-06, 07 | `-review-2.md` | G2a |

## Cần người dùng quyết
| Việc | Vì sao phải chuyển lên | Đề xuất |
|---|---|---|
| Lịch đợt 0: kéo dài lịch hay giảm cỡ tập (DK-G0-15) | Nhánh "vượt lịch" của DK-G0-09 đã áp dụng (`docs/quy-trinh-du-an.md:162`: đợt 0 đã vượt 2 buổi); cỡ tập và N là oracle khoá ở G1; lịch là quyết định của người dùng | Kéo dài lịch, giữ cỡ tập tối thiểu và N ở spec mục 4.3; chọn sau khi có số ước tính lại thời gian red team (DK-G0-15 bước 1). Lý do: cỡ tập tối thiểu là mức sàn của tiêu chí G1 (15, 6, 4, 5 câu); với cỡ này khoảng Wilson đã rộng (5/5 cho 56,6%–100,0%, `docs/spec.md:325`); giảm N của AC-11 làm yếu phép đo nhất quán. Một lần chạy golden đầy đủ phần bot khoảng 1,9–2,1 giờ (cận dưới), giám khảo tuần tự khoảng 1,2 giờ, red team từ 1,5 giờ (cận dưới) |
| Đặt `OLLAMA_IGPU_ENABLE=1` thường trực trên máy hay khởi động `ollama serve` kèm biến ở mỗi lần đo (`docs/spec.md:366`) | Cài đặt trên máy của người dùng | Khởi động kèm biến ở mỗi lần đo như orchestrator đang làm, không đổi cài đặt máy; spec mục 4.2 đã bắt kiểm GPU trước mỗi lần đo nên quên biến thì lần đo dừng, không chạy nhầm trên CPU |

## Ghi chú
- `docs/quy-trinh-du-an.md:222` có câu "Phần đầu độc kho tài liệu RAG của LLM05:2026 vẫn trong phạm vi" (`qa-reviewer` lượt 1, mục Ghi chú). Agent này không có Bash nên chưa kiểm được commit chứa dòng này thuộc gói Q-12 hay không. Câu chỉ làm rõ, khớp spec mục 1.2 và mục "Trao đổi G0-2-04", không đổi quy tắc. Đề nghị orchestrator ghi kết quả `git log -S "Phần đầu độc kho tài liệu RAG" -- docs/quy-trinh-du-an.md` vào file bằng chứng tiếp theo; nếu không thuộc gói Q-12 thì đưa vào báo cáo tiến độ cho người dùng.
- `-evidence-4.md` không ghi exit code của `claude --version`; lần sau ghi đủ theo mục 4.3 bước 1 của quy trình.
- `-evidence-4.md` mục 2 có ngưỡng "khoảng 1.000 token cộng độ dài rubric" và nhận định "đường headless không đặt được temperature"; đây là diễn giải của orchestrator. Khi đưa vào spec theo DK-G0-17, ngưỡng ghi "(ước tính)", nhận định về temperature ghi nguồn trang CLI chính thức hoặc nhãn "diễn giải", theo mục Nguồn của `CLAUDE.md`.
