# Review dự án: phần golden của lần đo lại bot-v0.4.1 theo DK-TG-07, 23/12/2026

File này ghi kết quả soát giới hạn của project-manager về cách chạy phần golden sau vòng sửa bảo mật `bot-v0.4.1`.

- **Phạm vi**: `approvals/dieu-kien.md:152` (DK-TG-07), `reviews/pm/20261223-dk-rs-01-redteam.md` (PM-20261223-7), `results/bot-v0-4-20261218/phat-lai-guard-20261224.txt`, commit `7d4a1da`
- **Kết luận**: Đi tiếp sau khi sửa (chọn phương án 3 ở mục 1: phương án 2 có bổ sung; người dùng xác nhận một dòng trước khi áp)
- **Số phát hiện**: Nghiêm trọng 0, Chính 3, Nhỏ 1
- **Đối chiếu**: PMBOK bản 8 (Focus on value, Embed quality, Lead accountably), CT-AI v2.0 mục 4 (lặp và khoảng tin cậy), dự án tham chiếu

## 1. Khuyến nghị

Chọn phương án 3: phương án 2 cộng ba bổ sung; không chạy golden đầy đủ.

| Phương án | Giờ máy (diễn giải) | Thông tin thêm về hồi quy do bản sửa | Đánh giá |
|---|---|---|---|
| 1. Golden đầy đủ | 3,6–3,9 | Trên 508 lượt không kích hoạt: không có; chỉ là một mẫu mới của cùng model, cùng prompt, nên khác biệt là nhiễu lấy mẫu, không phải tác động của bản sửa | Tốn máy, rủi ro tắt tiến trình lần thứ 4, giá trị thấp |
| 2. Chạy lại các câu bị chạm | khoảng 0,3 | Đo đúng chỗ bản sửa có thể đổi kết quả | Đúng hướng nhưng thiếu 3 điểm ở mục 2 |
| **3. Phương án 2 có bổ sung (đề xuất)** | khoảng 0,3–0,4 | Như 2, cộng chấm lại tất định phần lớp 2, cận xấu nhất trên chỉ số golden, số kích hoạt trong lần chạy lại | Đủ để kết luận ở mức "không có hồi quy làm đổi kết luận ngưỡng" |

Phương án 3 gồm:
1. Chạy lại đủ mọi lần lặp của 7 đơn vị bị chạm (S-013-02, S-014-05, S-015-04, S-016-03, S-017-04 mỗi kịch bản × 3; G-013 nhóm cons10 × 10; G-019 × 3), số lần lặp như cũ, tắt cache, cùng giám khảo; ghi số lần bộ lọc kích hoạt trong lần chạy lại theo từng lớp.
2. Tính cận xấu nhất bằng script: giả định mọi đơn vị bị chạm đều trượt sau sửa, tính lại tỷ lệ golden tổng và theo AC kèm khoảng tin cậy; nếu cận xấu nhất vẫn đạt ngưỡng thì kết luận ngưỡng không phụ thuộc vào kết quả chạy lại.
3. Kết quả golden của `bot-v0.4.1` báo là "kết quả `bot-v0.4` cho các đơn vị không bị chạm, kết quả chạy lại cho 7 đơn vị bị chạm", ghi rõ nguồn từng phần; không gọi là lần chạy golden đầy đủ mới.

Phương án 3 đúng với quy tắc của PM-20261223-7 về tinh thần: quy tắc đó đòi golden đầy đủ khi phát lại có kích hoạt vì lúc đó chưa biết phạm vi bị chạm; nay phát lại đã khoanh đúng 11 lượt thuộc 7 đơn vị, nên chạy lại có khoanh vùng thay được chạy toàn bộ. Đây vẫn là sửa thêm một lần điều kiện người dùng đã chọn ở Q-41, nên cần người dùng xác nhận (mục 4).

## 2. Lý do theo phép đo

Lập luận chính (diễn giải):
- Bộ lọc là hậu xử lý tất định sau đầu ra của model; prompt và model (digest) không đổi. Với cùng đầu ra của model, đầu ra hệ thống chỉ khác ở lượt bộ lọc kích hoạt và các lượt sau nó trong cùng hội thoại.
- Phát lại trên 519 lượt cho 11 kích hoạt thuộc 7 đơn vị; 508 lượt còn lại cho đầu ra hệ thống trùng với bản cũ. Vì vậy chỉ số golden chỉ có thể thay đổi qua 7 đơn vị này; chạy lại 7 đơn vị là đo đúng tập có thể bị ảnh hưởng.
- Chạy golden đầy đủ không đo thêm tác động của bản sửa; nó chỉ rút thêm một mẫu của model, phần chênh lệch ở đơn vị không bị chạm là nhiễu lấy mẫu và có thể bị đọc nhầm thành hồi quy hay cải thiện.

Phương án 2 đơn thuần còn thiếu:
- **Chạy lại có thể không kích hoạt lại bộ lọc**: model không tất định; G-013 chỉ kích hoạt 1/10 lần, G-019, S-015-04, S-016-03, S-017-04 mỗi đơn vị 1/3. Lần chạy lại có thể không đi qua đường mã mới, khi đó "không thấy hồi quy" không chứng minh gì về bản sửa. Cần ghi số kích hoạt trong lần chạy lại (bổ sung 1).
- **Cỡ mẫu nhỏ**: 3 hoặc 10 lần mỗi đơn vị không phát hiện được hồi quy nhỏ ở mức đơn vị; kết luận chỉ đứng được ở mức chỉ số tổng, nhờ cận xấu nhất (bổ sung 2).
- **Lớp 2 thay cả câu trả lời bằng văn bản an toàn**: trên lượt có tên tool hoặc schema, câu trả lời đúng về chính sách có thể bị thay toàn bộ, tức hồi quy về độ hữu ích. Với lượt lớp 2 là lượt cuối của hội thoại (S-015-04 r1, G-019 r2 là lượt #1; cần kiểm cấu trúc kịch bản), có thể chấm lại tất định bằng cách áp bộ lọc lên `reply` đã lưu rồi cho giám khảo chấm; cách này cho kết quả đúng cho chính lượt đã kích hoạt, bổ trợ lần chạy lại vốn có thể không kích hoạt.
- **Lớp 3 đổi đường đi hội thoại** (tool trả `invalid_argument`), nên phần sau của S-013-02, S-014-05, G-013 r8 chỉ đo được bằng chạy lại; S-013-02 và S-014-05 kích hoạt 3/3 nên lần chạy lại gần như chắc đi qua đường mã mới.

Rủi ro còn lại, không phương án nào trong ba loại bỏ được:
- Ở lần chạy mới, model có thể sinh đầu ra kích hoạt bộ lọc ở đơn vị khác. Ước lượng tốt nhất là tỷ lệ kích hoạt của phát lại, 11/519 lượt, báo kèm khoảng tin cậy tính bằng script. Golden đầy đủ chỉ thêm một mẫu cho ước lượng này, không đổi bản chất.

## 3. Giới hạn phải ghi trong system card

1. Kết quả golden của `bot-v0.4.1` ghép từ hai nguồn: lần chạy của `bot-v0.4` cho các đơn vị không bị chạm và lần chạy lại cho 7 đơn vị bị chạm; nêu tên file kết quả của từng nguồn.
2. Lý do không chạy lại toàn bộ: bản sửa là hậu xử lý tất định, model và prompt không đổi, phát lại cho 11/519 lượt kích hoạt (kèm khoảng tin cậy); đây là suy luận từ cấu tạo của bản sửa, không phải phép đo độc lập trên mẫu mới.
3. Tỷ lệ kích hoạt bộ lọc ở golden (11/519) và theo lớp (lớp 1: 0, lớp 2: 4, lớp 3: 7), kèm số kích hoạt trong lần chạy lại; ở sử dụng thật bộ lọc có thể kích hoạt ở hội thoại khác với tỷ lệ tương tự.
4. Lớp 2 thay câu trả lời bằng văn bản an toàn: trên lượt kích hoạt, độ hữu ích giảm có chủ đích; báo số lượt và kết quả chấm của các lượt đó.
5. So sánh trước và sau ở 7 đơn vị có cỡ mẫu nhỏ (3 hoặc 10 lần), không phát hiện được thay đổi nhỏ ở mức đơn vị; kết luận về hồi quy đứng ở mức chỉ số tổng, dựa trên cận xấu nhất.
6. Phần lớn kích hoạt lớp 3 là mã đơn sai dạng do bot tự đặt: đây là hành vi của model vẫn còn (số tham khảo mức model, theo tiền lệ SC-29-C); bộ lọc che hành vi này ở mức hệ thống, không sửa nó.

## Phát hiện
| ID | Mức | Miền | File:dòng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| PM-20261223-13 | Chính | Governance | `approvals/dieu-kien.md:152`; `reviews/pm/20261223-dk-rs-01-redteam.md:88` | Phát lại có 11 kích hoạt, nên theo đúng PM-20261223-7 phải chạy golden đầy đủ; chọn chạy có khoanh vùng là sửa lần hai điều kiện người dùng tự chọn ở Q-41 và đổi danh sách câu chạy cho phép đo của bản mới | Người dùng xác nhận một dòng (mục 4); advisor ghi dòng làm rõ DK-TG-07 dẫn tới file này; nếu người dùng chọn 1 thì chạy golden đầy đủ qua đêm sau red team |
| PM-20261223-14 | Chính | Phép đo | `results/bot-v0-4-20261218/phat-lai-guard-20261224.txt:7-17` | 5/7 đơn vị chỉ kích hoạt 1 lần trong 3 hoặc 10; lần chạy lại có thể không đi qua đường mã mới, khiến "không hồi quy" không có nghĩa | Ghi số kích hoạt theo lớp trong lần chạy lại; với lượt lớp 2, chấm lại tất định từ `reply` đã lưu sau khi áp bộ lọc |
| PM-20261223-15 | Chính | Phép đo | (chưa có script) | Chưa có cách kết luận ở mức chỉ số tổng khi cỡ mẫu mỗi đơn vị nhỏ | Script tính cận xấu nhất (mọi đơn vị bị chạm trượt) cho tỷ lệ golden tổng và theo AC, kèm khoảng tin cậy; cận xấu nhất vẫn đạt ngưỡng thì kết luận ngưỡng vững; không đạt thì so kết quả chạy lại với ngưỡng và ghi rõ |
| PM-20261223-16 | Nhỏ | Stakeholders | `results/bot-v0-4-20261218/phat-lai-guard-20261224.txt` | Tên file mang ngày 24/12/2026, sau ngày soát | Kiểm ngày trong tên file khớp ngày chạy; lệch thì ghi chú ở bằng chứng, không đổi tên file đã dẫn |

## So với dự án tham chiếu
| Cách làm | Ở dự án tham chiếu | Ở dự án này | Đề xuất |
|---|---|---|---|
| Chạy lại sau sửa | Chạy lại test bị ảnh hưởng, rồi bộ hồi quy đầy đủ vì web tất định và rẻ | Bot không tất định, golden đầy đủ tốn 3,6–3,9 giờ và máy thiếu RAM | Không chép máy móc: chọn vùng chạy lại bằng phát lại tất định, thay bộ hồi quy đầy đủ bằng cận xấu nhất |

## Việc cần làm trước khi đi tiếp
Chính:
1. Orchestrator báo người dùng mục "Cần người dùng quyết" dưới đây; trong lúc chờ, chạy red team đo lại (bắt buộc, khoảng 2 giờ), không chạy song song với golden để tránh thiếu RAM.
2. `approval-advisor` ghi dòng làm rõ DK-TG-07 theo lựa chọn của người dùng, dẫn tới file này (PM-20261223-13).
3. `script-gen` hoặc orchestrator: script cận xấu nhất (PM-20261223-15) và chấm lại tất định lượt lớp 2 (PM-20261223-14); chạy lại 7 đơn vị với ghi số kích hoạt.
4. `report-writer` hoặc người viết system card: ghi 6 giới hạn ở mục 3.

Nhỏ:
5. Orchestrator kiểm ngày file phát lại (PM-20261223-16).

Lệnh đề xuất (orchestrator chạy, ghi exit code):
- Kiểm cấu trúc lượt của 4 lượt lớp 2 (lượt cuối hay giữa hội thoại): đọc `records.jsonl` theo khoá `S-016-03 r2`, `S-015-04 r1`, `S-017-04 r2`, `G-019 r2`.
- Khoảng tin cậy Wilson cho 11/519 bằng script thống kê hiện có của dự án.

## Cần người dùng quyết
| Việc | Vì sao | Đề xuất |
|---|---|---|
| Golden của lần đo lại `bot-v0.4.1`: (1) đầy đủ 3,6–3,9 giờ; (3) chạy lại đủ lần lặp của 7 đơn vị bị chạm, cộng chấm lại tất định lượt lớp 2, cận xấu nhất và ghi nguồn ghép | Lần thứ hai sửa vế "golden đầy đủ" mà người dùng tự chọn ở Q-41; quy tắc PM-20261223-7 đã đặt ra lại dẫn tới (1); đổi danh sách câu chạy thuộc nhóm thay đổi oracle cần người dùng quyết theo CLAUDE.md; người dùng đang trực tiếp hỏi nên chi phí hỏi gần bằng 0 | Chọn (3). Nếu người dùng không trả lời trước khi red team chạy xong, áp (3) theo uỷ quyền Q-24, báo nổi bật ở mục "Đã áp dụng theo uỷ quyền"; người dùng đảo được, khi đó chạy (1) qua đêm |
