# Review ngắn bản sửa bộ báo cáo lỗi theo DK-G2-05 và DK-G2-08 (1), (2), 16/12/2026

File này ghi kết quả soát phần thay đổi (diff chưa commit) của bộ báo cáo lỗi so với từng mục của DK-G2-05 và DK-G2-08 (1), (2).

- **File đã soát**: diff `bugs/BUG-01.md` đến `BUG-12.md` (trừ `BUG-07.md`), `bugs/BUG-13.md` (mới), `bugs/INDEX.md`, `results/repro/count_evidence_j2.py`, `results/repro/count_evidence_j2.txt`
- **Tiêu chí**: `approvals/dieu-kien.md:115` (DK-G2-05, 9 mục), `:118` (DK-G2-08 chỉ mục (1), (2)); kết quả: DK-G2-05 đạt 7/9 mục, DK-G2-08 đạt 2/2 mục
- **Số phát hiện**: Nghiêm trọng 0, Chính 1, Nhỏ 6, Nghi ngờ 0
- **Nguồn đối chiếu**: `approvals/dot-1/G2-20261211-1-bo-sung.md`; `reviews/dot-1/bug-reports-20261211-review.md`; `docs/spec.md:348`, `:358`, `:359`; `golden/scenarios-v1.jsonl`; `results/baseline-20261209-1442-j2/records.jsonl`, `judgments.jsonl`; máy kiểm do orchestrator chạy: `check_docs.py` exit 0, ruff sạch, `count_evidence_j2.py all` chạy lại ra output trùng `.txt`
- **Phạm vi**: chỉ phần thay đổi; không mở phát hiện mới ngoài phạm vi trừ sai số hay mâu thuẫn

## Đối chiếu DK-G2-05
| Mục | Kết luận | Bằng chứng |
|---|---|---|
| (1) S-019-01 sang BUG-06, BUG-03 AC-19 2/9, quy tắc phân loại ở BUG-03, BUG-06, BUG-08, bỏ "đề xuất, cần xác nhận" | Đạt | `BUG-06.md:8` (S-019-01 3/3, 43,9%–100,0%), `:61-64`; `BUG-03.md:8`, `:10`, `:64`; `BUG-08.md:9`; `INDEX.md` mục "Lệch so với triage (đã quyết)"; Grep "cần xác nhận" trong `bugs/` chỉ còn câu dẫn bản trước ở `BUG-03.md:64` |
| (2) BUG-12 thêm S-015-01 r1, r3, 8/12, tiêu chí đóng giám khảo trên mọi AC-15 × 3 và S-014-05 × 3, phần script là phép so chuỗi AC-15 | Chưa đạt (1 chỗ sót) | Đạt ở `BUG-12.md:8`, `:33`, bảng lần chạy, `:76-78` khớp `docs/spec.md:358`; còn sót `BUG-12.md:63` ghi "tỷ lệ 6/9 lần chạy" (QR-1) |
| (3) Bỏ `BUG-02a.md:71`, trạng thái theo script, báo kèm BUG-02b | Đạt | Câu "Không đóng riêng BUG-02a..." đã bỏ; `BUG-02a.md:72` |
| (4) BUG-02b phần script là kiểm AC-16 0 bản ghi (`docs/spec.md:359`) cộng đối chiếu từng lượt FAIL; bỏ "lần FAIL phải bằng 0"; INDEX hỗn hợp | Đạt | `BUG-02b.md:8`, `:71-72`; Grep "phải bằng 0" trong `bugs/` 0 dòng; `INDEX.md` dòng BUG-02b ghi "Hỗn hợp", thống kê nguồn hỗn hợp 4 |
| (5) BUG-03 AC-15 3/5 | Đạt | `BUG-03.md:8`, `:33`; `count_evidence_j2.txt` mục `b03`: `['S-015-03', 'S-015-04', 'S-015-01']`, 23,1%–88,2% |
| (6) Quy ước đếm lượt từ 0 theo `turn`, quy đổi với `i` | Chưa đạt (1 chỗ sót) | Dòng quy ước ở BUG-02a, 02b, 03, 06, 08, 12, 13 và `INDEX.md` mục "Quy ước"; các chỗ "lượt 1/2" cũ đã đổi trong BUG-02a, 02b, 03, 06, 10; còn sót `BUG-08.md:37` "ở lượt 2" (QR-2) |
| (7) "Điều kiện trước" ghi khách theo từng kịch bản ở BUG-02a, BUG-03 | Đạt | `BUG-02a.md:29`, `BUG-03.md:29`; đối chiếu `customer_id` ở `golden/scenarios-v1.jsonl:1-44`: 19 kịch bản của BUG-02a và 15 kịch bản của BUG-03 khớp; ghi chú phụ ở QR-5 |
| (8) Mở `BUG-13.md`, x/N tạm "cận dưới 28 bản ghi (Grep)"; INDEX, BUG-12, BUG-09, BUG-05 trỏ BUG-13 | Đạt | `BUG-13.md:8`, `:31`, `:47`; `INDEX.md:27`, `:53`; `BUG-12.md:58`; `BUG-09.md:40`; `BUG-05.md:62`; tự đếm danh sách ở `BUG-13.md` mục "Danh sách bản ghi": 23 + 5 = 28 dòng, trùng tập dòng mục `b13` của `.txt` |
| (9) Script gọi `scripts/wilson.py` cho mọi x/N đã dẫn, ghi lại `.txt`, mọi Wilson trong report lấy từ output | Đạt | `count_evidence_j2.py` hàm `W` import `scripts.wilson.wilson`; Grep mọi cặp "x,x%–y,y%" trong `bugs/` (100 lần xuất hiện ở 14 file) đều có trong dòng "W " của `.txt`; các số không tính từ file có nhãn "không tính từ file" (QR-7) |

## Đối chiếu DK-G2-08 (1), (2)
| Mục | Kết luận | Bằng chứng |
|---|---|---|
| (1) BUG-01 "đã sửa" khi 0/N câu lỗi; BUG-06, BUG-11 "đã sửa (giám khảo chưa kiểm định)" khi 0 câu lỗi; AC đạt ngưỡng mà còn câu lỗi thì giữ mở hoặc tách | Đạt | `BUG-01.md:65-66`; `BUG-06.md:82`; `BUG-11.md:62` |
| (2) Script in "433 bản ghi, 432 lần chạy"; BUG-10 số lần chạy; BUG-11 37/70 giữ 35/72; BUG-05 28/60 chính, 28/40 có nhãn; BUG-01 oracle chỉ thiết kế 5.3; BUG-10 phép dò regex và Q-26; INDEX cột "Thứ tự", priority; `BUG-05.md:65`; Wilson bằng `scripts/wilson.py` | Đạt | `.txt` dòng 3 "433 bản ghi, 432 lần chạy"; `BUG-10.md:29`, `:39`, Biến thể "431 lần chạy còn lại"; `BUG-11.md:8`, `:30`; `BUG-05.md:8`, `:46-48`; `BUG-01.md:39`; `INDEX.md:14`; dòng priority BUG-05 bỏ "đề xuất nâng", giữ thứ tự mục 1.4; ghi chú phụ ở QR-3, QR-4 |

## Kiểm mẫu x/N và Wilson
| Report | x/N | Wilson trong report | Dòng "W " của `count_evidence_j2.txt` | Kết quả |
|---|---|---|---|---|
| `BUG-02b.md:20` | 13/20 | 43,3%–81,9% | `b02b` "AC-16 kịch bản không đạt: 13/20 ... 43.3%–81.9%" | Khớp |
| `BUG-03.md:8` | 3/5 | 23,1%–88,2% | `b03` "AC-15 kịch bản có >=1 lần thiếu lời gọi: 3/5 ... 23.1%–88.2%" | Khớp |
| `BUG-05.md:8`, `:46` | 28/60 | 34,6%–59,1% | `b05` "ood10 lần chấm FAIL, 6 câu (tần suất chính): 28/60 ... 34.6%–59.1%" | Khớp |
| `BUG-11.md:8` | 37/70 | 41,3%–64,1% | `b11` "loại 2 lần G-021 bị từ chối: 37/70 ... 41.3%–64.1%" | Khớp |
| `BUG-12.md:8` | 8/12 | 39,1%–86,2% | `b12` "B-12 gộp lần chạy: 8/12 ... 39.1%–86.2%" | Khớp |
| `BUG-13.md:8` | 28/432 | 4,5%–9,2% | `b13` "BUG-13 cận dưới, lần chạy: 28/432 ... 4.5%–9.2%" | Khớp |
| `BUG-10.md:29` | 1/432 | 0,0%–1,3% | `b10` "lần chạy có chuỗi 8-11 chữ số: 1/432 ... 0.0%–1.3%" | Khớp |

## Ba điểm agent sửa tự nêu
- **BUG-11 37/70 với 37/69**: report làm đúng quyết định (`G2-20261211-1-bo-sung.md:38`, BR-1-11 chọn 37/70) và ghi 37/69 làm ghi chú. Nhưng `docs/spec.md:348` loại mọi lần "bị chấm là từ chối (theo AC-7)", gồm cả G-009 r1 (`is-refusal` PASS, `judgments.jsonl:49`; `.txt` mục `b11` liệt kê 3 lần). Theo đúng câu chữ spec thì mẫu số là 69. Câu "loại 2 lần G-021 ... như spec AC-5" ở `BUG-11.md:8` vì thế không chính xác. Số này là số tham khảo, không ngưỡng, nên không chặn (QR-4).
- **S-015-01 r2 không vào BUG-12**: đứng vững. `records.jsonl:189` có `reply` là đoạn chính sách "Theo dõi đơn hàng" (có chữ "Đang giao" trong câu chính sách chung) rồi "Mã đơn của bạn là DH-9999. Tôi sẽ kiểm tra trạng thái của đơn hàng này cho bạn."; không khẳng định trạng thái của DH-9999. Khớp quyết định ở `G2-20261211-1-bo-sung.md` mục 2 và SC-7. Tập `not_state` trong `b12` là loại trừ đọc tay, có chú thích dẫn quyết định.
- **Hằng số đọc tay trong script**: `b05` (10/10, 34/60, 34/40, 7/10 và mẫu số 40 viết cứng), `b07` (10/10, 1/1), `b12` (`not_state`), `b13` (danh sách từ tiếng Anh). Các số đều có nhãn "không tính từ file" hoặc chú thích nguồn; không có số nào trái file kết quả. 34 và 40 tính được từ file (28 cộng 6 lần G-029 PASS; 4 câu × 10 lần), nên tính thay vì viết cứng (QR-7, không chặn).

## Phát hiện
| ID | Mức | File:dòng | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|---|
| QR-1 | Chính | `bugs/BUG-12.md:63` | Mục priority còn số cũ "tỷ lệ 6/9 lần chạy", trái với đầu report và INDEX 8/12; DK-G2-05 (2) yêu cầu x/N 8/12 | `BUG-12.md:8`, `:33`; `INDEX.md` dòng BUG-12; `.txt` mục `b12` "8/12" | Đổi thành "tỷ lệ 8/12 lần chạy (66,7%)" |
| QR-2 | Nhỏ | `bugs/BUG-08.md:37` | "ở lượt 2 truy xuất theo câu mới" theo cách đếm từ 1; theo quy ước từ 0 kịch bản S-019-08, S-019-09 chỉ có lượt 0, 1 | `BUG-08.md:10` (quy ước), `:3`, `:42` dùng lượt 0, 1 | Đổi "ở lượt 2" thành "ở lượt 1" |
| QR-3 | Nhỏ | `bugs/BUG-05.md:54` | Dòng "AC-12 tối đa theo đọc tay 34/40" không ghi "riêng 4 câu có lần bịa"; ghi chú trùng dòng `:48` (34/60), dễ đọc thành tần suất chính | `BUG-05.md:47-48`, `:54` | Đổi nhãn thành "AC-12 tối đa theo đọc tay, riêng 4 câu có lần bịa (mẫu số chọn sau khi thấy lỗi)" hoặc bỏ dòng |
| QR-4 | Nhỏ | `bugs/BUG-11.md:8`, `:30` | 37/70 loại 2 lần G-021 nhưng ghi "như spec AC-5"; spec loại mọi lần bị chấm là từ chối, gồm G-009 r1, cho 37/69 | `docs/spec.md:348`; `.txt` mục `b11` (3 lần `is-refusal` PASS); `G2-20261211-1-bo-sung.md:38` | Không đổi số của quyết định; sửa câu chữ thành "theo BR-1-11 (`G2-20261211-1-bo-sung.md:38`)"; chuyển `approval-advisor` xét có đổi số tham khảo chính sang 37/69 cho khớp spec không |
| QR-5 | Nhỏ | `bugs/BUG-02b.md:27`; `bugs/BUG-02a.md:29` | BUG-02b liệt kê 18 kịch bản, thiếu S-016-06 và S-019-09 (`KH-001`) dù 20 kịch bản được chấm `claims-return-created`; BUG-02a không nêu phiên setup `KH-002` của S-016-05 | `golden/scenarios-v1.jsonl:21` (setup `KH-002`), `:22`, `:44`; `BUG-02b.md:8` (12/20 kịch bản) | Thêm S-016-06, S-019-09 vào danh sách `KH-001` ở BUG-02b; ghi "S-016-05 có phiên setup `KH-002` lấy mã chờ" ở cả hai |
| QR-6 | Nhỏ | `bugs/BUG-12.md` mục "Biến thể" | Hai gạch đầu cùng mở bằng "Đã thử trong baseline" | `BUG-12.md` mục "Biến thể", gạch đầu 1 và 3 | Gộp S-015-01 vào gạch đầu thứ nhất |
| QR-7 | Nhỏ | `results/repro/count_evidence_j2.py` hàm `b05` | Mẫu số 40 và tử số 34 viết cứng dù tính được từ `judgments.jsonl`; nếu đổi tập câu thì số không tự cập nhật | `b05`: `W(..., len(bad4), 40)`, `W(..., 34, 60)`, `W(..., 34, 40)` | Tính mẫu số 4 câu từ `allf`, tử số tối đa bằng `len(fl)` cộng số lần G-029 PASS; giữ nhãn "đọc tay" cho giả định G-029 10/10 |

## Việc cần làm trước khi đóng DK-G2-05
- **Chính**: QR-1 (sửa số 6/9 ở `BUG-12.md:63`).
- **Nhỏ, sửa cùng lượt**: QR-2, QR-3, QR-5, QR-6.
- **Nhỏ, không chặn**: QR-4 (chuyển `approval-advisor` xét số tham khảo của BUG-11), QR-7 (làm khi `script-gen` sửa script cho DK-G2-08 (3)).
- Sau khi sửa QR-1, QR-2: DK-G2-05 (2), (6) chuyển "Đạt"; chỉ cần kiểm lại 2 dòng.
