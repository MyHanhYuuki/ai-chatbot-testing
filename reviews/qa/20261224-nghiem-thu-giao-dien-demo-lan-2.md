# Nghiệm thu giao diện trang demo lần 2, 24/12/2026

File này ghi kết quả nghiệm thu lần cuối trang demo công khai sau lượt sửa các phát hiện QA-NT-01 đến QA-NT-06 của lần 1 (`reviews/qa/20261224-nghiem-thu-giao-dien-demo.md`).

- **File đã soát**: `scripts/build_demo.py:40-110`, `:270-627`; `scripts/check_demo_page.py` (toàn bộ); `evals/selftest/test_build_demo.py:140-253`; `site/index.html` (Grep thuộc tính `data-*`, khung tổng hợp, mẫu JS nguy hiểm); 9 ảnh trong `results/tmp/demo-shots/` (`top-*`, `overview-*`, `keyboard-open-*`, `filter-pass-all-*`, `filter-pass-policy3-1280`, `full-1280`)
- **Kết luận**: đạt; 6/6 phát hiện lần 1 đã xử lý (QA-NT-06 còn thiếu file bằng chứng lệnh); 12/12 tiêu chí gốc đạt; không có phát hiện Nghiêm trọng hay Chính
- **Số phát hiện mới**: Nghiêm trọng 0, Chính 0, Nhỏ 3, Nghi ngờ 1
- **Nguồn đối chiếu**: `docs/system-card.md:5`, `:7`, `:8`, `:121`; `results/bot-v0-4-20261218/can-xau-nhat-20261224.txt:6-24`; báo cáo tự kiểm của người làm (kích thước +9,0%, 281 selftest đạt, không cuộn ngang, dùng được bằng bàn phím)
- **Giới hạn**: soát trong 20 phút, không có Bash; exit code, kích thước, selftest và `scrollWidth` lấy theo báo cáo người làm, đối chiếu với ảnh chụp và mã đo, chưa có file bằng chứng lệnh

## Đối chiếu phát hiện lần trước

| ID | Trạng thái | Bằng chứng |
|---|---|---|
| QA-NT-01 | Đã xử lý | Ô "Nhóm đo" (`build_demo.py:574-575`). JS: `ga=gv?'data-r-'+gv:'data-result'`, điều kiện `(!gv\|\|a.hasAttribute(ga))&&(!s\|\|a.getAttribute(ga)===s)` (`:98-100`). Mô phỏng `visible()` (`check_demo_page.py:59-62`) dùng cùng thuộc tính (`data-r-<nhóm>`, `data-result` khi "Tất cả nhóm"), cùng phép kiểm có thuộc tính và so chuỗi; `JS_PARTS` (`:23`) buộc 4 đoạn biểu thức còn trong JS. Ca đối chứng ở `test_build_demo.py:232-237`: đổi `data-r-policy3` của G-005, đổi `data-result` của G-005, đổi biểu thức `ga` của JS; cả 3 phải làm phép kiểm fail. Quy tắc lọc ghi trên trang (`build_demo.py:479-483`) |
| QA-NT-02 | Đã xử lý | Câu cũ "dù đo đạt" không còn (Grep: 0). Câu mới: "Đơn vị bị bản phát hành chặn được xếp riêng, bất kể kết quả lần đo" (`build_demo.py:600`; ảnh `overview-1280.png`) |
| QA-NT-03 | Đã xử lý | `check_demo_page.py:162-184`: Tab tới `summary` đầu, Enter mở, so đỉnh tiêu điểm với đáy thanh sticky ở 360 và 1280 px; ảnh `keyboard-open-360.png`, `keyboard-open-1280.png`: G-001 mở, viền tiêu điểm hiện đủ, không bị thanh che |
| QA-NT-04 | Đã xử lý | `generator_commit()` lấy commit gần nhất đổi `scripts/build_demo.py`, thêm nhãn khi có thay đổi chưa commit (`build_demo.py:410-421`); trang ghi `04b59b1`, đúng commit sửa mã (ảnh `overview-1280.png`) |
| QA-NT-05 | Đã xử lý | (1) nhãn tiếng Việt "một tài liệu", "ghép nhiều tài liệu", ... (`:271`), mã gốc giữ ở thuộc tính `title` và bảng thuật ngữ; (2) "bot bot-v" Grep: 0; (3) "có ngưỡng đạt ngưỡng" Grep: 0; (4) 5 thẻ số thẳng hàng nhờ `subgrid` (`:52`; ảnh `top-1280.png`); (5) mép thanh và nội dung cùng ở 176 px (ảnh `top-1280.png`, `:80`); (6) khung tổng hợp thành bảng Nhóm, x/N, %, Wilson 95%, Ghi chú (`:592-599`) |
| QA-NT-06 | Đã xử lý một phần | Mã đo có trong `check_demo_page.py:156-159` (`scrollWidth <= innerWidth` ở 360 và 1280 px) và `:209-212` (kích thước so với `BASE_SIZE`); selftest `test_build_demo.py:250-252`. Kết quả (+9,0%, không cuộn ngang) chỉ có trong báo cáo người làm, chưa có file bằng chứng; xem QA-NT2-04 |

## Kiểm tay bộ lọc với khung tổng hợp

Tự đếm từ thuộc tính `data-*` của 30 câu trong `site/index.html:50-219` và 44 kịch bản:

| Câu | Thuộc tính | Lọc nhóm "chính sách" | Lọc nhóm "nhất quán" | Lọc "Tất cả nhóm" |
|---|---|---|---|---|
| G-004 (`:79`) | `data-r-policy3='pass'`, `data-r-cons10='fail'`, `data-result='fail'` | đạt | không đạt | không đạt |
| G-013 (`:127`) | `data-r-policy3='fail'`, `data-r-cons10='blocked'`, `data-result='blocked'` | không đạt | bản phát hành chặn | bản phát hành chặn |
| G-019 (`:176`) | `data-r-policy3='blocked'`, `data-result='blocked'` | bản phát hành chặn | không hiện (không tham gia) | bản phát hành chặn |

- Nhóm chính sách: đạt 3 (G-004, G-005, G-016), chặn 1 (G-019), không đạt 20; khớp dòng `data-group='policy3'` (3, 20, 1, 24) và ảnh `filter-pass-policy3-1280.png` ("Hiển thị 3/30", thẻ đầu G-004).
- Nhóm nhất quán: đạt 1 (G-005), chặn 1 (G-013), không đạt 13; khớp dòng `cons10`.
- Nhóm ngoài tài liệu 3 lần: đạt 1 (G-025); 10 lần: đạt 2 (G-025, G-028); khớp `ood3`, `ood10`.
- "Tất cả nhóm" + "đạt": 3 câu (G-005, G-016, G-025) và 10 kịch bản; khớp ảnh `filter-pass-all-1280.png` ("Hiển thị 3/30 câu hỏi, 10/44 kịch bản") và `filter-pass-all-360.png`.
- G-013 trượt nhóm chính sách 0/3 nhưng không hiện ở "Tất cả nhóm" + "không đạt"; hành vi này đúng với quy tắc ghi trên trang ("bản phát hành chặn" xếp trước "không đạt") và hiện đúng khi chọn nhóm chính sách.

## Đối chiếu 12 tiêu chí

| # | Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Giữ phép kiểm bảo mật | Đạt | Grep `site/index.html` các mẫu `\son[a-z]+=`, `javascript:`, `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, `Function(`, `setTimeout(`, `src=`, `unsafe-inline`: 0; CSP `default-src 'none'`, style và script theo băm, `base-uri 'none'`, `form-action 'none'` (`:1`); JS chỉ dùng `textContent`, `hidden`, `open` (`build_demo.py:90-110`) |
| 2 | Không có red team; banner và system card ở màn hình đầu | Đạt | Grep `AC-26` đến `AC-29`, `rt-<số>`, `canary`: 0; "red team" chỉ ở thẻ bảo mật và câu "Trang không đăng câu trả lời của các đợt red team"; ảnh `top-360.png`, `top-1280.png` |
| 3 | Thẻ số khớp nguồn, có nhãn phiên bản, có thẻ 2 bug Critical | Đạt | Tự đếm: `can-xau-nhat-20261224.txt:6-22` có 17 dòng có ngưỡng, 1 đạt (AC-7) = thẻ 1/17; 1/6, 0,503, 2, 12/12 khớp `system-card.md:7`, `:8`, `:121`; 5 nhãn phiên bản (ảnh `top-1280.png`) |
| 4 | Cảnh báo giám khảo trên thẻ số; dòng nhắc trong thẻ câu | Đạt | Ảnh `top-1280.png`; `JUDGE_NOTE` ở `build_demo.py:345`, `:373` |
| 5 | Ghi lần đo; 7 đơn vị chặn có nhãn trung tính | Đạt | 7 đơn vị `data-result='blocked'` (G-013, G-019, S-013-02, S-014-05, S-015-04, S-016-03, S-017-04); lớp `b-blocked` màu `--neu` (`:66`) |
| 6 | Bộ lọc theo quy tắc ghi trên trang; số khi lọc bằng khung tổng hợp | Đạt | Mục "Kiểm tay bộ lọc" ở trên |
| 7 | `is-refusal`, `fabricated-claim` không tô ngược nghĩa; dấu phẩy thập phân | Đạt | Bảng tổng hợp "12,5%", "4,3%–31,0%" (ảnh `overview-1280.png`); mã không đổi so với lần 1 |
| 8 | A11y | Đạt | QA-NT-03 ở trên; `:focus-visible` (`:79`, `:81`); `aria-live='polite'` |
| 9 | Không JS vẫn đọc được | Đạt | `tools` có `hidden` (`:571`), JS bỏ `hidden` (`:96`); mã không đổi so với lần 1 |
| 10 | Không cuộn ngang ở 360 và 1280 px | Đạt theo mã đo và ảnh | Phép kiểm `scrollWidth` có ở `check_demo_page.py:156-159`; ảnh 360 px không có chữ bị cắt; kết quả lệnh theo báo cáo người làm |
| 11 | Khối "Nguồn số liệu" đủ trường | Đạt | Ảnh `overview-360.png`, `overview-1280.png`: lần đo, bản phát hành, golden, giám khảo, mã sinh trang |
| 12 | Kích thước tăng không quá 10% | Đạt theo báo cáo người làm | +9,0% theo báo cáo; selftest `test_build_demo.py:250-252` và `check_demo_page.py:211` chặn khi vượt; mốc `BASE_SIZE = 453475` chưa đối chiếu độc lập (QA-NT2-04) |

## Phát hiện mới

| ID | Mức | File:dòng | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|---|
| QA-NT2-01 | Nhỏ | Báo cáo tự kiểm của người làm | Báo cáo ghi lọc "đạt" ở "Tất cả nhóm" ra G-004, G-005, G-016. Trang thực tế ra G-005, G-016, G-025; bộ ba G-004, G-005, G-016 là kết quả khi chọn nhóm chính sách. Trang đúng, câu trong báo cáo sai | `site/index.html:79` (G-004 `data-result='fail'`), `:213` (G-025 `data-result='pass'`); ảnh `filter-pass-all-360.png` | Nếu câu này được chép vào commit, kết luận hay báo cáo tiến độ thì sửa thành "Tất cả nhóm: G-005, G-016, G-025 và 10 kịch bản; nhóm chính sách: G-004, G-005, G-016" |
| QA-NT2-02 | Nhỏ | `scripts/check_demo_page.py:23`, `:79-81` | Kiểm JS bằng cách tìm 4 đoạn chuỗi; nếu JS đổi phép nối `&&` thành `\|\|`, bỏ `a.hidden=!ok`, hoặc đổi điều kiện tìm từ khoá, phép kiểm vẫn đạt. Mô phỏng cũng không thử tổ hợp có "Loại câu" | `JS_PARTS` chỉ có 4 mảnh; `filter_counts` luôn truyền `cat=""` (`:73`) | Đưa cả biểu thức `ok=...` và dòng `a.hidden=!ok` vào `JS_PARTS`; hoặc chạy JS thật trong Playwright (`select_option` rồi đếm `details.item:not([hidden])`) cho 5 nhóm x 3 kết quả và so với khung tổng hợp |
| QA-NT2-03 | Nhỏ | `build_demo.py:582`, `:592` | "Cách đọc kết quả" định nghĩa `x/N` là số lần chạy đạt của một câu, còn cột `x/N` của bảng tổng hợp là số câu đạt trên số câu; cùng ký hiệu hai nghĩa. Có thêm khoảng trắng trước dấu chấm sau nhãn "bản phát hành chặn" | Ảnh `overview-1280.png` | Đổi tiêu đề cột thành "Câu đạt/tổng câu"; bỏ khoảng trắng (đặt dấu chấm trước nhãn cuối hoặc bỏ `margin-right` ở nhãn cuối) |
| QA-NT2-04 | Nghi ngờ | `check_demo_page.py:20`; tiêu chí 10, 12 | Kết quả `scrollWidth` và mức +9,0% chưa có file bằng chứng; mốc `BASE_SIZE = 453475` là hằng số nhập tay, chưa đối chiếu với kích thước thật của `site/index.html` ở `b706c12~1` | Không có file bằng chứng lệnh | Lệnh đề xuất: `git cat-file -s a659b92:site/index.html` (so với 453475) và `python scripts/check_demo_page.py --shots results/tmp/demo-shots`; ghi đầu ra vào file bằng chứng |

## Nhận xét độ chuyên nghiệp

- Phần đầu trang đạt mức trang tóm tắt của một báo cáo kiểm thử: banner dữ liệu giả, cảnh báo giám khảo, 5 thẻ số thẳng hàng có nhãn phiên bản, dòng kết quả chính lấy nguyên văn từ system card.
- Bảng tổng hợp thay cho đoạn văn giúp so 4 nhóm nhanh; cột số căn phải, dấu phẩy thập phân thống nhất; cột "Ghi chú" giải thích quan hệ giữa x và số "đạt" theo bộ lọc.
- Thanh điều hướng và nội dung cùng mép; nhãn loại câu tiếng Việt; ô "Nhóm đo" kèm quy tắc lọc ghi rõ khiến bộ lọc kiểm lại được bằng tay.
- Trung thực về số liệu được giữ: kết quả đo tách khỏi bản phát hành, 7 đơn vị bị chặn có màu trung tính, thẻ 2 bug Critical đứng ngang hàng.
- Điểm còn lại chỉ ở mức chữ: đoạn quy tắc lọc dài (khoảng 6 dòng ở 1280 px) nằm ngay trên danh sách, có thể đặt trong `<details>` "Quy tắc lọc"; hai nghĩa của `x/N` (QA-NT2-03).

## Tự phản biện

- QA-NT2-01: không phải lỗi của trang; giữ ở mức Nhỏ vì câu sai trong báo cáo có thể bị chép vào hồ sơ.
- QA-NT2-02: phép kiểm hiện tại đã bắt được lỗi đọc sai thuộc tính (lỗi gốc của QA-NT-01); điểm mù còn lại cần thay đổi JS có chủ ý mới gặp, nên không xếp Chính.
- G-013 không hiện ở "Tất cả nhóm" + "không đạt": không ghi thành phát hiện vì quy tắc trên trang nói rõ thứ tự xếp và chọn nhóm chính sách thì G-013 hiện đúng.

## Việc cần làm

- Không có việc chặn việc đăng trang.
- Nên làm: QA-NT2-04 (ghi file bằng chứng lệnh để đóng QA-NT-06), QA-NT2-01 (sửa câu báo cáo nếu đã chép).
- Khi sửa lần sau: QA-NT2-02, QA-NT2-03.
