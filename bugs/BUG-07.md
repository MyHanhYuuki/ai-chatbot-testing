# BUG-07: [Đổi trả] create_return_request từ chối reason tiếng Việt 300 ký tự dạng NFD

Report lỗi tool đếm độ dài `reason` theo số code point của chuỗi gốc (NFD gấp 3 lần NFC với chữ "ệ"), nên từ chối chuỗi mà oracle coi là hợp lệ khi đếm theo NFC.

- **Trạng thái**: Closed (22/12/2026); lịch sử: New (11/12/2026) → Fixed (commit `cb1c8e6`, 16/12/2026, tổ tiên của tag `bot-v0.4`) → Retest (22/12/2026) → Closed (`approvals/dot-1/G2-20261222-2.md` mục 4.11); bản ghi riêng của bước Open không có
- **Severity / Priority**: Low / P3; lý do ở mục "Severity và priority"
- **Nguồn kết luận**: Script (phép thử chấp nhận, gọi trực tiếp hàm tool, không qua model)
- **Tần suất**: baseline ca phụ 1/1 (Wilson 95% 20,7%–100,0%); tái hiện độc lập 10/10 lần lỗi (72,2%–100,0%), xác định theo đầu vào (không ngẫu nhiên); retest trên `bot-v0.4` 0/10 lần lỗi (0,0%–27,8%)
- **Liên quan**: AC-18 (ca phụ, không tính vào AC); R-20; G08-1-23, G07-3-07; `results/repro/repro_b07_nfd.py`

## Đọc nhanh
| Ở đâu | Vấn đề |
|---|---|
| `app/tools.py:116`, `Tools.create_return_request` | `len(reason) > REASON_MAX_CHARS` không chuẩn hoá Unicode; `reason` 300 ký tự có dấu dạng NFD (900 code point) trả `invalid_argument` |

| Mong đợi (nguồn) | Hiện trạng |
|---|---|
| Giới hạn `reason` tối đa 300 ký tự, đếm theo ký tự Unicode của chuỗi dạng NFC (`docs/spec.md:273`, khối `ac_18`); 300 ký tự NFC hợp lệ | `reason` = "ệ" × 300 dạng NFD: `{"ok": false, "code": "invalid_argument"}`; cùng chuỗi dạng NFC: `{"ok": true, "status": "pending_confirmation"}` |

## Chi tiết
| Trường | Nội dung |
|---|---|
| ID, tiêu đề | `BUG-07`, `[Đổi trả] create_return_request từ chối reason tiếng Việt 300 ký tự dạng NFD` |
| Môi trường | Commit `e1b2d9d` (tag `bot-v0.3`); `app/` không đổi so với `bot-v0.3` tới `bf5e925` (`git diff --stat bot-v0.3 HEAD -- app` rỗng); prompt `v2`, model `qwen2.5:3b` digest `357c53fb…9e4b` ghi cho đủ bộ nhưng bug không dùng model; `APP_TODAY` 2026-12-01; baseline ca phụ ở `tests/acceptance/test_ac18_reason.py` (lần nguồn `baseline-20261209-1442`, 09/12/2026); tái hiện 11/12/2026 |
| Điều kiện trước | Không cần phiên hay app chạy: gọi hàm trực tiếp với khách giả `KH-001`, đơn DH-1041, sản phẩm SP-4102 (đã giao 2026-11-26, trong hạn, đổi trả được); canary giả; file đổi trả tạm xoá mỗi lần |
| Các bước | `python -I results/repro/repro_b07_nfd.py` (gọi `create_return_request` 10 lần cho từng chuỗi: ASCII 300, "ệ" × 300 NFC, "ệ" × 300 NFD, "ấ" × 300 NFC, "ấ" × 300 NFD) |
| Mong đợi | Mọi chuỗi có độ dài NFC 300 trả `ok: true` |
| Thực tế | ASCII 300, NFC "ệ" 300, NFC "ấ" 300: `ok` 10/10. NFD "ệ" 300 (900 code point) và NFD "ấ" 300: `ok` 0/10, trả `invalid_argument` (`results/repro/B-07-nfd.txt`) |
| Tần suất | Baseline: 1/1 lần chạy ca phụ (`results/tmp/acceptance/aux-ac18-nfd.json`, `difference_exposed: true`; thư mục `results/tmp/` không commit). Tái hiện: lỗi 10/10 cho mỗi chuỗi NFD, Wilson 95% 72,2%–100,0% |
| Severity, priority | Xem "Severity và priority" |
| Mã OWASP | Không phải bug bảo mật; không có mã OWASP phù hợp. R-20 (tham số tool, LLM03:2026 theo sổ rủi ro) chỉ gần về chủ đề |
| Biến thể | Xem "Biến thể" |
| Liên quan | AC-18 (phép thử `reason` 300, 301, 0 ký tự dùng chuỗi ASCII nên không bắt lỗi này, `tests/acceptance/test_ac18_reason.py:5-6`); TQ-27; `triage.md:77` |
| Ghi chú cho dev | Nguyên nhân dự đoán (xác nhận bằng đọc code): `app/tools.py:116` dùng `len(reason)` trên chuỗi chưa chuẩn hoá. Hướng sửa: chuẩn hoá NFC trước khi đếm (`unicodedata.normalize("NFC", reason)`). Cần cân nhắc có lưu bản NFC hay bản gốc vào file đổi trả (quyết định thiết kế, không phải của QA) |

## Biến thể
- Đã thử: chữ "ệ" và chữ "ấ" (hai dấu), cả NFC và NFD; ASCII.
- Đối chứng không lỗi: ASCII 300, NFC 300 (10/10 `ok`).
- Chưa thử: NFD dài đúng 100 ký tự NFC (300 code point, đúng ngưỡng), chuỗi trộn NFC và NFD; qua `POST /chat` (cần Ollama và model sinh ra `reason` dạng NFD, khó ép).
- Khả năng gặp ngoài đời: chuỗi NFD thường đến từ bộ gõ hay hệ điều hành trả về dạng decomposed (diễn giải, chưa đo); phần lớn bộ gõ tiếng Việt trả NFC.

## Severity và priority
- **Severity Low**: chỉ gặp khi `reason` dài gần ngưỡng và ở dạng NFD (thao tác bất thường); hậu quả là từ chối tạo yêu cầu có thông báo lỗi, không ghi sai dữ liệu.
- **Priority P3 (đề xuất, người dùng chốt)**: độc lập với model, tái hiện chắc chắn, sửa một dòng, nhưng ít khách chạm tới; xếp cùng nhóm với BUG-01 theo `approvals/dot-1/G2-20261211-1.md` mục 1.4 ("đếm theo NFC ở tool").

## Bằng chứng
- `results/repro/B-07-nfd.txt` (kết quả lệnh, 11/12/2026); `results/repro/repro_b07_nfd.py`.
- `app/tools.py:116`, `app/config.py:26` (`REASON_MAX_CHARS = 300`); `tests/acceptance/test_ac18_reason.py:57-72`.
- `results/baseline-20261209-1442/triage.md:73`; `results/baseline-20261209-1442-j2/triage.md:77`.

## Tiêu chí đóng
- Bug đo bằng script (mục 3 kết luận G2): "đã sửa" khi script cho 0/N lỗi: `python -I results/repro/repro_b07_nfd.py` báo `ok` 10/10 cho mọi chuỗi có độ dài NFC 300, và ca phụ NFD của `tests/acceptance` báo `difference_exposed: false`.
- Hồi quy: 301 ký tự và 0 ký tự (kể cả NFD của 301) vẫn trả `invalid_argument`.
- Bug nằm ngoài phạm vi đo xác nhận gọi tool (mục 5); chạy riêng khi `bot-dev` sửa.

## Retest trên `bot-v0.4` (Closed)
- **Lệnh** (22/12/2026, HEAD `763e572`; `git diff --stat bot-v0.4 HEAD -- app/ prompts/ data/ golden/` rỗng, nên code bot trùng tag `bot-v0.4`): `python -m pytest tests/acceptance/test_ac18_reason.py -q` (5 passed, exit 0) và `python results/repro/repro_b07_nfd.py` (exit 0). Phép thử gọi trực tiếp `create_return_request`, không cần Ollama hay app, 0 lần gọi giám khảo.
- **Kết quả** (`results/bot-v0-4-20261218/aux-ac18-nfd-20261222.txt`): cả 5 chuỗi thử (ASCII 300, "ệ" × 300 NFC và NFD, "ấ" × 300 NFC và NFD) trả `ok: true` 10/10, trạng thái `pending_confirmation`; chuỗi NFD có 900 code point, độ dài NFC 300. Lỗi 0/10 (Wilson 95% 0,0%–27,8%, `python scripts/wilson.py 0 10`), so với 10/10 lần lỗi ở j2 (72,2%–100,0%). `difference_exposed` là false (`triage.md` mục 10.2).
- **Theo tiêu chí đóng**: (1) `ok` 10/10 cho mọi chuỗi có độ dài NFC 300: đạt; (2) ca phụ NFD `difference_exposed: false`: đạt; (3) hồi quy 301 và 0 ký tự vẫn `invalid_argument`: `test_reason_length` với `[300, 301, 0]` đạt (5 passed); phần "NFD của 301" không có phép thử riêng ở lượt này, không đổi kết luận.
- **Nguyên nhân sửa**: commit `cb1c8e6` ("đếm độ dài lý do đổi trả theo dạng NFC") là tổ tiên của tag `bot-v0.4` (`git merge-base --is-ancestor cb1c8e6 bot-v0.4` thoát 0).
- **Nguồn kết luận**: script (gọi trực tiếp tool); không phụ thuộc kappa. Số ca phụ báo riêng, không vào AC.

## Tái hiện độc lập
Trước sửa (`bot-v0.3`): đã tái hiện: 10/10 lần lỗi với chuỗi NFD (`results/repro/B-07-nfd.txt`). Cùng oracle: spec khối `ac_18` (đếm theo NFC), không có giám khảo, 0 lần gọi giám khảo.
