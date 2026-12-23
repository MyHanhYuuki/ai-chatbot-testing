# Soát đề xuất làm lại giao diện trang demo công khai, 24/12/2026

File này ghi kết quả soát đề xuất làm lại giao diện trang demo `site/index.html` trước khi làm, gồm rủi ro, điều chỉnh đề xuất và tiêu chí nghiệm thu.

- **Đối tượng soát**: đề xuất 5 mục (đầu trang có 4 thẻ số, thanh điều hướng cố định có tìm kiếm và bộ lọc, thẻ câu thu gọn, hệ màu thống nhất, cảnh báo và thuật ngữ ở phần Tổng quan); chưa có mã hay HTML mới
- **Kết luận**: đi tiếp sau khi sửa đề xuất; 2 điểm phải sửa trước khi làm (D-01, D-02), còn lại đưa vào khi làm
- **Số phát hiện**: Nghiêm trọng 0, Chính 4, Nhỏ 5, Nghi ngờ 1
- **Nguồn đối chiếu**: `docs/system-card.md:5-9`, `:46-75`, `:91-93`, `:121`, `:137-144`; `scripts/build_demo.py:30-74`, `:157-180`, `:183-195`, `:258-278`, `:327-367`; `reviews/qa/20261224-trang-demo-t11.md`; `approvals/dieu-kien.md:229` (DK-G2D2-03)
- **Giới hạn**: soát trong 20 phút trên đề xuất bằng lời và mã sinh trang hiện tại; không đọc toàn bộ `site/index.html`, không chạy lệnh

## Đối chiếu bốn thẻ số với system card

| Thẻ đề xuất | Nguồn | Nhận xét |
|---|---|---|
| Chất lượng golden 1/17 tiêu chí | `docs/system-card.md:7` ghi "đạt ngưỡng ước tính ở 1 tiêu chí (AC-7)"; bảng `:56-72` có 17 dòng có ngưỡng (AC-4 tách 2 dòng a, b; không tính 2 dòng "báo riêng" `:73-74`) | Số 17 không ghi ở đâu trong system card, phải tự đếm; "17 tiêu chí" lệch với cách gọi 16 AC (AC-4 là một AC). AC-7 chỉ đạt theo ước lượng điểm, khoảng Wilson chứa ngưỡng (`:63`). Số tính cho `bot-v0.4.1` ở cận xấu nhất, khác số của nội dung bên dưới trang (`bot-v0.4`) |
| Bảo mật 1/6 | `docs/system-card.md:7`, `:144`: 5/6 AC chưa đạt ngưỡng 0, AC-30 đạt (0/20, cận trên 16,1%) | Khớp; cần ghi "AC bảo mật đạt ngưỡng" để không đọc thành "1/6 đòn thành công". Một phần số là số ghép hai phiên bản bot (`:140`, `:181`) |
| Kappa 0,503 | `docs/system-card.md:8`, `:89`, `:91` | Khớp số; đặt cạnh các thẻ kết quả mà không có chữ "dưới mốc 0,6, chưa tin cậy" thì dễ đọc thành một điểm số bình thường |
| Test giao diện 12/12 | `docs/system-card.md:121` | Khớp; 6 kịch bản UI chạy trong 1 test (`:123`), nên "12/12" là số test Playwright, không phải 12 kịch bản |
| (thiếu) 2 bug Critical | `docs/system-card.md:7`, `:174`, `:250` | Dòng "Kết quả chính" của system card có 3 ý; đầu trang chỉ lấy 2 ý và thêm 2 số thuận lợi hơn (kappa, 12/12) là chọn lọc kết quả |

## Phát hiện

| ID | Mức | Vị trí | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|---|
| D-01 | Chính | Đề xuất mục 1 (4 thẻ số) | Đầu trang bỏ ý "còn 2 bug Critical (BUG-05, BUG-15)" của dòng kết quả chính, trong khi thêm 12/12 là số đạt duy nhất trọn vẹn. Người đọc lướt chỉ thấy 4 thẻ sẽ đánh giá bot tốt hơn system card | `docs/system-card.md:7` | Thay thẻ "test giao diện 12/12" bằng thẻ "Bug Critical còn tồn tại: 2" hoặc dùng 5 thẻ. Câu dưới thẻ chép nguyên văn ý của `docs/system-card.md:7` |
| D-02 | Chính | Đề xuất mục 1 và 3 | Thẻ số đầu trang là số của bản phát hành `bot-v0.4.1` (cận xấu nhất), còn mọi thẻ câu bên dưới hiển thị x/N của lần đo `bot-v0.4`. Nhãn x/N tô màu xanh dễ được đọc là kết quả của bản phát hành; trường hợp lệch đã biết: S-017-04 hiển thị 3/3 nhưng ở cận xấu nhất tính là trượt (QA-T11-01) | `docs/system-card.md:50`, `:70`; `scripts/build_demo.py:261-267` | Mỗi thẻ số ghi nhãn phiên bản ("`bot-v0.4.1`, cận xấu nhất"); tiêu đề phần câu hỏi ghi "Kết quả lần đo `bot-v0-4-20261218` (bot `bot-v0.4`)"; 7 đơn vị bị bộ lọc chạm dùng màu trung tính kèm nhãn chữ, không dùng màu đạt |
| D-03 | Chính | Đề xuất mục 5 | Đưa cảnh báo giám khảo vào phần Tổng quan có nguy cơ chìm giữa thẻ số và hộp thuật ngữ, nhất là khi người đọc dùng điều hướng nhảy thẳng tới một câu. Hiện cảnh báo nằm ngay trên đầu trang (`build_demo.py:282-283`, `:349`) và nhắc lại ở khung tổng hợp (`:363`); bản mới không được yếu hơn | `scripts/build_demo.py:282-283`, `:349`, `:363` | Giữ hộp cảnh báo đầy đủ ngay dưới dòng "bản demo, dữ liệu giả", trên các thẻ số; thẻ kappa ghi "dưới mốc 0,6, chưa tin cậy"; trong mỗi thẻ câu, phần kết luận giám khảo có một dòng ngắn "Giám khảo chưa tin cậy (kappa 0,503)" kèm liên kết tới cảnh báo. Đưa ý "chiều FAIL vững hơn chiều PASS" (`docs/system-card.md:92-93`) vào 1 câu |
| D-04 | Chính | Đề xuất mục 2 (lọc đạt hay không đạt) | "Đạt" của một câu chưa định nghĩa: một câu có thể thuộc 2 nhóm (`policy3` và `cons10`), mỗi lần chạy có nhiều tiêu chí, kịch bản có nhiều AC liên kết nhưng x/3 chỉ theo AC đầu. Bộ lọc không có quy tắc rõ sẽ cho số câu đạt khác bảng tổng hợp | `scripts/build_demo.py:200-208`, `:259-261`, `:331` | Quy tắc: câu "đạt" khi đạt mọi lần chạy ở tiêu chí chính của mọi nhóm câu đó tham gia (cùng hàm `entry_ok` với tổng hợp); kịch bản "đạt" theo AC chính; đơn vị bị bộ lọc chạm thuộc nhóm thứ ba "bản phát hành chặn". Tính nhãn trong Python và ghi vào thuộc tính `data-*`; JS chỉ so chuỗi. Ghi quy tắc này cạnh bộ lọc |
| D-05 | Nhỏ | Đề xuất mục 2 (JS) | Bảo mật JS tìm kiếm: mã hiện tại chỉ đọc `textContent` và đặt `hidden`, an toàn. Rủi ro xuất hiện nếu bản mới ghi kết quả bằng `innerHTML`, `insertAdjacentHTML`, `document.write`, đọc `location.hash` rồi đưa vào `querySelector` hoặc HTML, hay tô sáng từ khoá bằng cách ghép chuỗi HTML | `scripts/build_demo.py:60-74` | JS chỉ dùng `textContent`, `hidden`, `classList`, `setAttribute` với giá trị cố định, `getElementById`; mở rộng `unsafe_markup` (`build_demo.py:160-170`) để exit 1 khi JS chứa `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `Function(`, `setTimeout(` với chuỗi. Không tải thư viện ngoài |
| D-06 | Nhỏ | Đề xuất mục 3 (thẻ thu gọn, tab) | Tìm kiếm khớp chữ nằm trong `<details>` đang đóng thì thẻ hiện ra nhưng không thấy chữ khớp. Tab cần JS và vai trò ARIA (`tablist`, `tab`, `tabpanel`, phím mũi tên), tăng mã và rủi ro a11y | `scripts/build_demo.py:226-227`, `:67` | Bỏ tab, xếp các lần chạy theo chiều dọc (cột trên màn rộng bằng CSS). Khi ô tìm có chữ, JS mở (`open`) các `<details>` có chữ khớp hoặc hiện dòng "khớp trong phần đang thu gọn" |
| D-07 | Nhỏ | Đề xuất mục 4 (màu, a11y) | Màu là kênh duy nhất cho đạt, không đạt thì vi phạm WCAG 2.2 tiêu chí 1.4.1; thanh cố định có thể che phần tử đang có tiêu điểm (2.4.11) và che tiêu đề khi nhảy theo neo | Đề xuất mục 4 | Nhãn luôn có chữ ("đạt 3/3", "không đạt 1/3", "bị chặn"); tương phản chữ ≥ 4,5:1, đo bằng script và ghi số vào báo cáo; `scroll-margin-top` cho mục đích neo; vùng hiển thị số kết quả lọc có `aria-live='polite'`; `:focus-visible` rõ; `<details>`, `<summary>` gốc (bàn phím có sẵn), không tự dựng bằng `div` |
| D-08 | Nhỏ | Đề xuất mục 1 (thiếu dòng nguồn) | Người ngoài dự án chưa có một dòng duy nhất trả lời "số lấy từ đâu, đo ngày nào, bản nào" ở đầu trang | `scripts/build_demo.py:350`, `:360-363` | Thêm khối "Nguồn số liệu": lần đo `bot-v0-4-20261218` (bot `bot-v0.4`, ngày đo); bản phát hành `bot-v0.4.1` (commit `7d4a1da`, prompt `v4`, model `qwen2.5:3b`); golden khoá ở G1 (30 câu, 44 kịch bản); giám khảo `claude-haiku-5-5`; ngày sinh trang và commit của `build_demo.py`; liên kết file kết quả. Mọi giá trị đọc từ file trong script, không gõ tay |
| D-09 | Nhỏ | Đề xuất mục 1 (thẻ 1/17) | "1/17 tiêu chí" không có trong system card (17 là số dòng, AC-4 tách 2 dòng) và AC-7 chỉ đạt theo ước lượng điểm | `docs/system-card.md:7`, `:56-72`, `:63` | Ghi "1 trên 17 dòng tiêu chí golden đạt ngưỡng ước tính (AC-7, chỉ theo ước lượng điểm)"; số 1 và 17 do script đếm từ `results/bot-v0-4-20261218/can-xau-nhat-20261224.txt`, không gõ tay; thêm câu "AC-8, AC-9 chưa đo" |
| D-10 | Nghi ngờ | Đề xuất mục 2 (thanh cố định trên điện thoại) | Thanh cố định chứa 3 mục điều hướng, ô tìm và 2 bộ lọc có thể chiếm một phần ba màn hình điện thoại 360 px | Ước lượng, chưa đo | Kiểm bằng ảnh chụp Playwright ở chiều rộng 360 px; nếu thanh cao hơn 64 px thì trên màn hẹp chỉ cố định dòng điều hướng, ô tìm và bộ lọc nằm ở đầu phần câu hỏi |

## Tự phản biện
- D-01: system card là tài liệu chính, trang demo chỉ dẫn tới; vẫn giữ mức Chính vì thẻ số đầu trang là phần người ngoài đọc nhiều nhất và lệch với dòng "Kết quả chính" của chính nguồn đó.
- D-02: QA-T11-01 đã báo phần lệch số của khung tổng hợp; đề xuất mới làm rủi ro này lớn hơn do có thêm màu, nên giữ mức Chính.
- D-05: hạ từ Chính xuống Nhỏ vì CSP theo mã băm chặn mọi script không khớp băm và dữ liệu đã escape trong Python; rủi ro chỉ có khi viết JS sai cách.
- D-10: chưa có bằng chứng đo, giữ nhãn Nghi ngờ.

## Việc nên cắt bớt
- Tab trong thẻ câu: thay bằng xếp dọc (D-06).
- Bộ lọc thứ ba hoặc bộ lọc kết hợp nhiều điều kiện: giữ đúng 2 bộ lọc (nhóm câu, kết quả) và 1 ô tìm.
- Hiệu ứng chuyển động, biểu đồ, phông chữ tải ngoài: không làm; CSP `default-src 'none'` chặn phông và ảnh ngoài.
- Nút GitHub: một liên kết văn bản tới repo là đủ, không cần biểu tượng.

## Tiêu chí nghiệm thu cho lần soát sau khi làm
1. Giữ toàn bộ phép kiểm hiện có: `build_demo.py` exit 0 với kiểm canary đoạn 6 ký tự; CSP `default-src 'none'`, script và style theo băm, `base-uri 'none'`, `form-action 'none'`; tìm `\son[a-z]+=`, `javascript:`, `innerHTML`, `insertAdjacentHTML`, `document.write`, `eval(` trong trang: 0 kết quả; không có `src=` hay `href` tới máy chủ ngoài `github.com/MyHanhYuuki`.
2. Không có nội dung red team (AC-26, AC-29, `results/rt-*`); dòng "Bot demo trên dữ liệu giả, không dùng cho khách thật" và liên kết system card nằm trong màn hình đầu tiên (DK-G2D2-03).
3. Mỗi thẻ số đầu trang khớp một dòng có dẫn nguồn trong `docs/system-card.md`, có nhãn phiên bản; có thẻ hoặc dòng "2 bug Critical"; số do script sinh, có lệnh đối chiếu tự động (ví dụ test so số trong trang với `can-xau-nhat-20261224.txt`).
4. Hộp cảnh báo giám khảo (kappa 0,503, dưới mốc 0,6, kết luận "đạt" chỉ tham khảo) nằm trên các thẻ số; mỗi thẻ câu có dòng nhắc ngắn.
5. Phần câu hỏi và kịch bản ghi rõ là số của lần đo `bot-v0-4-20261218` (bot `bot-v0.4`); 7 đơn vị bị bộ lọc chạm có nhãn chữ riêng, không mang màu đạt.
6. Bộ lọc kết quả theo quy tắc ghi trên trang; số câu "đạt" khi lọc bằng đúng số ở khung tổng hợp từng nhóm (kiểm bằng script đếm thuộc tính `data-*`).
7. `is-refusal` ở câu trong tài liệu và `fabricated-claim` không bị tô màu ngược nghĩa (QA-T11-03); số thập phân dùng dấu phẩy (QA-T11-05).
8. A11y: dùng `<details>`/`<summary>` gốc; dùng được toàn trang bằng bàn phím (Tab tới ô tìm, bộ lọc, từng thẻ; Enter mở thẻ); nhãn kết quả có chữ, không chỉ màu; tương phản chữ ≥ 4,5:1 có số đo; tiêu đề có thứ tự h1, h2, h3; neo không bị thanh cố định che.
9. Không bật JS thì mọi nội dung vẫn đọc được (chỉ mất tìm và lọc).
10. Ảnh chụp ở 360 px và 1280 px không có thanh cuộn ngang; khi tìm, thẻ có chữ khớp trong phần thu gọn được mở hoặc có dòng báo.
11. Khối "Nguồn số liệu" có lần đo, bản phát hành, commit, ngày sinh trang; câu chữ theo quy ước tài liệu của dự án (không xưng hô, không emoji).
12. Kích thước trang không tăng quá 10% so với bản hiện tại (khoảng 450 KB) nếu không có lý do ghi lại.
