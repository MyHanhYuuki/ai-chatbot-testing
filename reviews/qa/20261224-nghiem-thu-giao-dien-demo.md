# Nghiệm thu giao diện trang demo làm lại, 24/12/2026

File này ghi kết quả nghiệm thu trang demo làm lại (commit `b706c12`) theo 12 tiêu chí ở `reviews/qa/20261224-de-xuat-lam-lai-giao-dien-demo.md` mục "Tiêu chí nghiệm thu".

- **File đã soát**: `site/index.html` (đọc theo đoạn bằng Grep), `scripts/build_demo.py:40-119`, `:121-330`, `:380-601`, `scripts/check_demo_page.py:40-95`, 11 ảnh chụp trong `results/tmp/demo-shots/`
- **Kết luận**: đạt có điều kiện; không có phát hiện Nghiêm trọng; QA-NT-02 (sửa 1 câu) nên làm trước khi đăng, các điều kiện còn lại đóng sau khi đăng
- **Số phát hiện**: Nghiêm trọng 0, Chính 2, Nhỏ 3, Nghi ngờ 1
- **Nguồn đối chiếu**: `docs/system-card.md:5-8`, `:83`, `:121`; báo cáo tự kiểm của người làm (12/12 tiêu chí, kích thước tăng 8,4%, 18 cặp màu, `check_demo_page.py` exit 0, 281 selftest đạt)
- **Giới hạn**: soát trong 25 phút, không có Bash; kết quả lệnh (exit code, kích thước file, selftest) lấy theo báo cáo của người làm, chưa kiểm độc lập

## Đối chiếu 12 tiêu chí

| # | Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Giữ phép kiểm bảo mật | Đạt | Grep `\son[a-z]+=`, `javascript:`, `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, `Function(`, `setTimeout(` trong `site/index.html`: 0 kết quả; `src=`: 0; CSP ở `site/index.html:1` có `default-src 'none'`, style và script theo băm, `base-uri 'none'`, `form-action 'none'`; `unsafe_markup` mở rộng theo D-05 (`build_demo.py:201-229`). Exit 0 và kiểm canary theo báo cáo người làm |
| 2 | Không có red team; banner và system card ở màn hình đầu | Đạt | Grep `AC-26`, `AC-29`, `rt-2`, `canary`: 0; "red team" chỉ ở thẻ bảo mật và câu "Trang không đăng câu trả lời của các đợt red team" (`site/index.html:266`); ảnh `top-360.png`, `top-1280.png` có banner và liên kết "system card mục 3" |
| 3 | Thẻ số khớp system card, có nhãn phiên bản, có thẻ 2 bug Critical, có đối chiếu tự động | Đạt | 5 thẻ (`build_demo.py:436-442`); số đọc bằng regex từ `docs/system-card.md:5`, `:7`, `:8`, `:121` và `can-xau-nhat-20261224.txt` (`build_demo.py:402-423`); `check_demo_page.py:60-79` đếm lại độc lập và kiểm nhãn phiên bản |
| 4 | Hộp cảnh báo giám khảo trên thẻ số; dòng nhắc trong mỗi thẻ câu | Đạt | Thứ tự banner, `JUDGE_WARN`, `cards_html` (`build_demo.py:541-543`); dòng nhắc `JUDGE_NOTE` có liên kết `#canh-bao-giam-khao` (`:273`), xuất hiện ở mọi khối câu trả lời (Grep `site/index.html`) |
| 5 | Ghi rõ lần đo; 7 đơn vị bị bộ lọc chạm có nhãn riêng, không màu đạt | Đạt | Grep `data-result='blocked'`: 7 (G-013, G-019 và 5 kịch bản AC-13 đến AC-17, `site/index.html:126`, `:175`, `:221`, `:228`, `:238`); lớp `b-blocked` dùng màu trung tính `--neu` (`build_demo.py:66`); tiêu đề phần ghi lần đo `bot-v0-4-20261218` (`:579`, `:586`) |
| 6 | Bộ lọc theo quy tắc ghi trên trang; số "đạt" khi lọc bằng số ở khung tổng hợp | Không đạt (một phần) | Quy tắc có trên trang (`build_demo.py:461-464`); thuộc tính `data-r-<nhóm>` khớp khung tổng hợp (tự đếm: policy3 đạt 3 = G-004, G-005, G-016; cons10 đạt 1; ood3 đạt 1; ood10 đạt 2). Nhưng bộ lọc trên trang không đọc `data-r-<nhóm>`; xem QA-NT-01 |
| 7 | `is-refusal`, `fabricated-claim` không tô ngược nghĩa; số thập phân dấu phẩy | Đạt | `is-refusal` ở câu trong tài liệu dùng lớp trung tính `NEU` kèm chú thích (`build_demo.py:248-250`); `fabricated-claim` PASS = không bịa, tô xanh đúng nghĩa (thuật ngữ `:486`); hàm `vn()` (`:126-128`); ảnh `scrolled-360.png` có "6,7%", "1,2%–29,8%" |
| 8 | A11y | Đạt một phần | `<details>`/`<summary>` gốc; nhãn có chữ; `:focus-visible` (`build_demo.py:78`, `:80`); `scroll-margin-top:5rem` lớn hơn chiều cao thanh cố định khoảng 74 px ở 1280 px (`:47`, ảnh `scrolled-1280.png`); `aria-live='polite'` (`:556`); tiêu đề h1, h2, h3 đúng thứ tự. Chưa kiểm dùng bằng bàn phím; xem QA-NT-03 |
| 9 | Không JS vẫn đọc được | Đạt | Thanh tìm và lọc có thuộc tính `hidden` (`build_demo.py:551`), JS mới bỏ `hidden` (`:95`); ảnh `nojs-360.png` hiển thị đủ phần đầu trang |
| 10 | Không thanh cuộn ngang ở 360 và 1280 px; tìm mở thẻ thu gọn | Đạt theo ảnh | Ảnh `search-1280.png`: tìm "hoàn tiền" tự mở thẻ (`build_demo.py:102-103`); ảnh 360 px không thấy chữ bị cắt ở mép phải. Ảnh chụp không chứng minh `scrollWidth` không vượt `innerWidth`; xem QA-NT-06 |
| 11 | Khối "Nguồn số liệu" đủ trường | Đạt | `build_demo.py:446-458`; ảnh `search-360.png` có lần đo, ngày đo, bản phát hành, commit, prompt, model, golden, giám khảo, ngày sinh trang. Commit ghi là commit cha; xem QA-NT-04 |
| 12 | Kích thước tăng không quá 10% | Chưa kiểm độc lập | Theo báo cáo người làm: tăng 8,4%; xem QA-NT-06 |

## Phát hiện

| ID | Mức | File:dòng | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|---|
| QA-NT-01 | Chính | `scripts/build_demo.py:99`, `:285-288`, `:552-553`; `scripts/check_demo_page.py:81-89` | Phép kiểm của tiêu chí 6 kiểm thuộc tính mà bộ lọc không dùng. JS lọc theo `data-cat` (loại câu: `in_doc`, `multi_doc`, ...) và `data-result` (trạng thái gộp mọi nhóm), còn `check_demo_page.py` đếm `data-r-<nhóm>`. Lọc "đạt" trên trang ra 3 câu (G-005, G-016, G-025), không khớp số nào ở khung tổng hợp (policy3 3, cons10 1, ood3 1, ood10 2). G-004 (chính sách 3/3) và G-028 (không bịa 10/10) hiện dưới "không đạt"; G-013 trượt nhóm chính sách 0/3 nhưng biến mất khỏi bộ lọc "không đạt" vì trạng thái "chặn" được ưu tiên. Phép kiểm sẽ vẫn exit 0 nếu JS lọc sai | `site/index.html:78` (G-004 `data-result='fail' data-r-policy3='pass'`), `:126` (G-013), `:218` (G-028) | Chọn một trong hai: (a) đổi "Nhóm câu" thành nhóm đo (Chính sách 3 lần, Nhất quán 10 lần, Ngoài tài liệu 3 lần, Không bịa 10 lần, Kịch bản); khi chọn nhóm, JS so `data-r-<nhóm>`; (b) giữ bộ lọc, thêm câu cạnh bộ lọc: "Lọc theo trạng thái gộp mọi nhóm; số theo từng nhóm ở khung tổng hợp". Với cả hai cách, `check_demo_page.py` phải mô phỏng đúng biểu thức lọc của JS (cùng thuộc tính), có ca đối chứng làm hỏng JS để thấy phép kiểm fail |
| QA-NT-02 | Chính | `scripts/build_demo.py:574`; `site/index.html:49` | Câu "(đơn vị bị chặn xếp riêng dù đo đạt)" sai với cả hai câu hỏi bị chặn: G-019 nhóm chính sách đo 0/3, G-013 nhóm nhất quán đo 0/10. Người đọc hiểu rằng bản phát hành chặn những câu bot đã trả lời đúng, tức kết quả đo tốt hơn thực tế | Badge `site/index.html:126` "nhất quán: bản phát hành chặn (lần đo 0/10)", `:175` "chính sách: bản phát hành chặn (lần đo 0/3)" | Thay bằng "(đơn vị bị bộ lọc chạm xếp riêng, không tính vào đạt hay không đạt, bất kể kết quả lần đo)" |
| QA-NT-03 | Nhỏ | Tiêu chí 8 | Chưa có bằng chứng dùng toàn trang bằng bàn phím và tiêu điểm không bị thanh cố định che (WCAG 2.2 tiêu chí 2.4.11) | Báo cáo tự kiểm của người làm | Thêm test Playwright: Tab tới ô tìm, 2 ô chọn, rồi `summary` đầu tiên; Enter mở thẻ; với phần tử có tiêu điểm, kiểm `getBoundingClientRect().top` lớn hơn đáy thanh cố định ở 360 và 1280 px |
| QA-NT-04 | Nhỏ | `scripts/build_demo.py:416`, `:452` | "HEAD lúc sinh a659b92" là commit cha, chưa chứa `build_demo.py` mới của `b706c12`; dòng nguồn không chỉ ra được mã đã sinh trang | Ảnh `search-360.png`, khối Nguồn số liệu | Ghi thêm mã băm nội dung của `build_demo.py` (`git hash-object`) hoặc nhãn "cây làm việc có thay đổi chưa commit" khi `git status --porcelain` khác rỗng |
| QA-NT-05 | Nhỏ | `scripts/build_demo.py:322`, `:439`, `:437`, `:79`, `:579` | Trình bày: (1) mã nội bộ `in_doc`, `multi_doc`, `variant`, `out_of_doc`, `scenario` làm nhãn hiển thị và tùy chọn lọc; (2) "bot bot-v0.4" lặp chữ; (3) nhãn thẻ golden "có ngưỡng đạt ngưỡng" lặp từ; (4) nhãn phiên bản thẻ kappa xuống 2 dòng nên số 0,503 thấp hơn các thẻ khác; (5) thanh cố định lệch trái 1rem so với nội dung ở 1280 px; (6) khung tổng hợp là 4 dòng chữ gần giống nhau, khó so | Ảnh `top-1280.png` (thẻ kappa, mép thanh 162 px so với nội dung 176 px), `scrolled-1280.png`, `scrolled-360.png` | (1) nhãn tiếng Việt "Một tài liệu", "Nhiều tài liệu", "Biến thể", "Ngoài tài liệu", "Kịch bản", mã gốc giữ trong bảng thuật ngữ; (2) "bản `bot-v0.4`"; (3) "dòng tiêu chí golden đạt ngưỡng ước tính"; (4) nhãn ngắn "kappa, lần đo 18/12/2026"; (5) padding thanh `calc((100% - 60rem)/2 + 1rem)`; (6) đổi khung tổng hợp thành bảng: Nhóm, x/N, %, Wilson 95%, đạt, không đạt, chặn |
| QA-NT-06 | Nghi ngờ | Tiêu chí 10, 12 | Kích thước tăng 8,4% và không có thanh cuộn ngang chưa kiểm độc lập; ảnh chụp không cho thấy `scrollWidth` | Không có file bằng chứng lệnh | Lệnh đề xuất: `git cat-file -s a659b92:site/index.html` và `git cat-file -s b706c12:site/index.html`; trong Playwright ở 360 và 1280 px: `document.documentElement.scrollWidth <= window.innerWidth`, ghi kết quả vào file bằng chứng |

## Nhận xét độ chuyên nghiệp của trình bày

- Bố cục mới có thứ bậc rõ: tiêu đề, mô tả, banner dữ liệu giả, cảnh báo giám khảo, 5 thẻ số, dòng kết quả chính, liên kết; phần đầu đọc như trang tóm tắt của một báo cáo kiểm thử, khác hẳn bản cũ.
- Hệ màu tiết chế và nhất quán (xanh đạt, đỏ không đạt, xám trung tính cho "chặn", vàng cho cảnh báo); nhãn luôn có chữ; thẻ câu thu gọn giúp danh sách 30 câu và 44 kịch bản quét nhanh được.
- Trung thực về số liệu: mỗi thẻ có nhãn phiên bản, chú thích "không phải tỷ lệ đòn thành công", "số test, không phải số kịch bản", thẻ 2 bug Critical đứng ngang hàng các thẻ khác.
- Điểm còn kéo độ chuyên nghiệp xuống: mã nội bộ dạng snake_case trên giao diện, các lỗi câu chữ nhỏ, thẻ kappa lệch hàng, khung tổng hợp dạng đoạn văn dày (QA-NT-05). Các điểm này không sai về nội dung nhưng là chỗ người ngoài nhận ra đầu tiên.

## Tự phản biện

- QA-NT-01: tiêu chí 6 ghi "kiểm bằng script đếm thuộc tính `data-*`", và script có đếm `data-*`; vẫn giữ mức Chính vì ý của tiêu chí là số khi lọc khớp khung tổng hợp, và phép kiểm hiện tại không fail được khi bộ lọc sai. Không xếp Nghiêm trọng vì sai lệch làm số "đạt" hiện ra ít hơn, không làm bot trông tốt hơn.
- QA-NT-02: câu có thể đọc theo nghĩa "kể cả khi đo đạt"; với S-017-04 (lần đo 3/3) nghĩa này đúng. Vẫn giữ Chính vì câu đặt trong khung tổng hợp câu hỏi, nơi cả hai đơn vị bị chặn đều trượt.
- QA-NT-06: không hạ thành phát hiện chắc chắn vì không có bằng chứng sai, chỉ thiếu bằng chứng.

## Việc cần làm

- Trước khi đăng: QA-NT-02 (sửa 1 câu ở `build_demo.py:574`, sinh lại trang, chạy `check_demo_page.py`).
- Điều kiện đóng sau khi đăng: QA-NT-01, QA-NT-03, QA-NT-06.
- Nên làm khi sửa lần sau: QA-NT-04, QA-NT-05.
