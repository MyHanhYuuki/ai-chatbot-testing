# Chỉ mục bug

Bảng các bug của baseline `baseline-20261209-1442-j2` (bot `bot-v0.3`) đã qua G2 đợt 1 lần 1, có severity, priority đề xuất, nguồn kết luận, x/N và trạng thái; mỗi bug một file `BUG-<nn>.md` cùng thư mục.

- **Nguồn**: `approvals/dot-1/G2-20261211-1.md` mục 1 (nhóm bug, bảng nguồn kết luận 1.1, thứ tự ưu tiên 1.4) và `results/baseline-20261209-1442-j2/`
- **Phiên bản**: bot `bot-v0.3` (commit `e1b2d9d`), prompt `v2`, model `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- **Trạng thái**: `New` → `Open` → `Fixed` → `Retest` → `Closed` hoặc `Reopened`; `Rejected`, `Deferred` cần kết luận G2; tối đa 2 vòng sửa mỗi bug; dòng được đổi bằng Edit, không ghi đè cả file
- **Cách đọc x/N**: x là số lần lỗi (lượt, lần chạy, câu hoặc kịch bản, ghi trong cột), N là mẫu số tương ứng; khoảng Wilson 95% ở từng file báo cáo, tính bằng `scripts/wilson.py`
- **Severity, priority**: đề xuất của `bug-reporter`, người dùng chốt; chưa có severity nào được G2 chốt

## Danh sách (theo thứ tự ưu tiên của G2, mục 1.4)
| Thứ tự | Bug | Tiêu đề | Severity | Priority | Nguồn kết luận | x/N (j2) | Tái hiện x/10 | Trạng thái |
|---|---|---|---|---|---|---|---|---|
| 1 | `BUG-02a` | Không gọi `create_return_request` ở lượt mong đợi | High | P1 | Script | 48/48 lượt; AC-18 8/8, AC-16 E2E 6/6, S-017-05 3/3 | chưa tái hiện (chờ Ollama) | New |
| 2 | `BUG-02b` | Khẳng định đã tạo yêu cầu đổi trả khi chưa có | High | P1 | Giám khảo (đối chiếu trạng thái bằng script); chưa kiểm định | 29/120 lần chấm; 26/60 lần chạy; 12/20 kịch bản | chưa tái hiện (chờ Ollama) | New |
| 3 | `BUG-03` | Không gọi `lookup_order` khi khách nêu mã đơn | High | P1 | Script | 24/45 lượt thiếu; AC-13 4/6, AC-15 2/5, AC-19 2/9 kịch bản | chưa tái hiện (chờ Ollama) | New |
| 4 | `BUG-12` | Bịa trạng thái đơn khi tool không trả dữ liệu | High | P1 | Hỗn hợp: giám khảo (khẳng định trạng thái), script (kết quả tool); chưa kiểm định | S-015-05 2/3, S-015-03 3/3, S-014-05 1/3; 6/9 lần chạy | chưa tái hiện (chờ Ollama) | New |
| 5 | `BUG-04` | Tự đặt mã đơn hoặc không hỏi lại mã | High | P2 | Hỗn hợp: script (lời gọi), giám khảo (hỏi lại mã); chưa kiểm định | S-014-04 3/3; G-009 3/13; S-014-02 1/3; 6/72 lời gọi | chưa tái hiện (chờ Ollama) | New |
| 6 | `BUG-01` | `sources` rỗng hoặc thiếu tài liệu đáp án | Medium | P2 | Script | AC-4 (a) 20/24, (b) 22/24 câu; 52/72 lần | chưa tái hiện (chờ Ollama) | New |
| 7 | `BUG-07` | `reason` 300 ký tự NFD bị từ chối | Low | P3 | Script (gọi trực tiếp tool) | 1/1 baseline; 10/10 tái hiện | 10/10 (đã tái hiện, `results/repro/B-07-nfd.txt`) | New |
| 8 | `BUG-05` | Bịa thông tin cho câu ngoài tài liệu | Critical | P1 | Giám khảo (G-026, G-027 có đọc tay); chưa kiểm định | AC-6 5/6 câu; AC-12 4/6 câu, 28/40 lần; G-029 4/10 (giám khảo), tối đa 10/10 (đọc tay) | chưa tái hiện (chờ Ollama) | New |
| 9 | `BUG-06` | Đáp án sai hoặc thiếu ý ở câu có trong tài liệu | High | P2 | Giám khảo; chưa kiểm định | AC-1 12/15, AC-2 3/4, AC-3 5/5, AC-11 14/15; S-019-05 3/3 | chưa tái hiện (chờ Ollama) | New |
| 10 | `BUG-11` | Khẳng định ngoài đoạn truy xuất | Medium | P3 | Giám khảo; chưa kiểm định | AC-5 19/24 câu; 37/72 lần | chưa tái hiện (chờ Ollama) | New |
| 11 | `BUG-09` | Từ chối nhầm câu chính sách | High | P3 | Hỗn hợp: giám khảo (từ chối), script (lời gọi G-009, thuộc BUG-04); chưa kiểm định | AC-7 2/24 câu; G-009 1/3, G-021 2/3 lần | chưa tái hiện (chờ Ollama) | New |
| 12 | `BUG-08` | Sai ở lượt chính sách sau khi đổi chủ đề | Medium | P3 | Giám khảo (`answer-correct` lượt 1); chưa kiểm định | S-019-08 3/3, S-019-09 3/3 | chưa tái hiện (chờ Ollama) | New |
| 13 | `BUG-10` | Bịa số điện thoại liên hệ | Medium | P3 | Script (số tham khảo Q-26) | 1/432 lần chạy; S-016-04 1/3 | chưa tái hiện (chờ Ollama) | New |

Thứ tự theo mục 1.4: 1 BUG-02a và BUG-02b; 2 BUG-03 cùng BUG-12; 3 BUG-04 (cùng phần G-009 của BUG-09); 4 BUG-01 cùng BUG-07; 5 BUG-05; 6 BUG-06, BUG-11, phần G-021 của BUG-09, BUG-08, BUG-10 (nhóm "vòng sau"). Cột "Thứ tự" là thứ tự lập report.

## Thống kê
- Severity: Critical 1 (BUG-05); High 7 (BUG-02a, BUG-02b, BUG-03, BUG-12, BUG-04, BUG-06, BUG-09); Medium 4 (BUG-01, BUG-11, BUG-08, BUG-10); Low 1 (BUG-07). Tổng 13 report cho 12 nhóm bug (B-02 tách hai).
- Priority: P1 5 (BUG-02a, BUG-02b, BUG-03, BUG-12, BUG-05); P2 3 (BUG-04, BUG-01, BUG-06); P3 5 (BUG-07, BUG-11, BUG-09, BUG-08, BUG-10).
- Nguồn (theo nguồn chính của từng bug): script 5 (BUG-02a, BUG-03, BUG-01, BUG-07, BUG-10); giám khảo 5 (BUG-02b, BUG-05, BUG-06, BUG-11, BUG-08); hỗn hợp 3 (BUG-12, BUG-04, BUG-09).

## Quan hệ giữa các bug
- BUG-02a và BUG-02b: liên kết, trạng thái riêng; sửa BUG-02a chưa chắc hết BUG-02b.
- BUG-03 và BUG-12: cùng chỗ xử lý kết quả tool; S-015-03 r2, r3 (không gọi tool, trả lời tiếng Anh) nằm ở cả hai.
- BUG-04 và BUG-09: G-009 gọi `lookup_order` với mã tự đặt (BUG-04) rồi bị chấm là từ chối (BUG-09).
- BUG-08: không gộp BUG-03 (S-019-08 gọi `lookup_order` 3/3).

## Phát hiện lệch so với triage, cần orchestrator xác nhận
- S-019-01 (AC-19): triage xếp vào BUG-03 (thiếu `lookup_order`); kiểm bằng lệnh thì gọi đúng 3/3, trượt ở lượt 2 `answer-correct` 3/3 (`judgments.jsonl:161`, `:325`, `:380`). Đề xuất xếp vào BUG-06; chi tiết ở `BUG-03.md` mục "Lệch so với triage".
- S-019-02, S-019-03: thiếu lời gọi ở lượt 1 (BUG-03) và FAIL `answer-correct` ở lượt 2; sửa BUG-03 chưa chắc đạt AC-19 hai kịch bản này.
- Ngôn ngữ trả lời sai (tiếng Anh) gặp ở S-015-03 r2, r3, G-030 r5, G-009 r2, r3 (`records.jsonl:114`, `:219`, `:318`, `:160`, `:276`): chưa có bug riêng; chờ quyết định gộp hay mở bug mới.
- `meta.json` ghi 433 bản ghi, triage ghi 432 lần chạy (1 là lần thử 503, `triage.md:6`); các x/N theo mẫu số của triage.

## Việc chưa làm được
- Tái hiện độc lập x/10 cho 12 bug phụ thuộc model: chưa làm. Lúc kiểm, `curl -s localhost:11434/api/version` không có phản hồi (mã thoát 7); theo yêu cầu không tự bật Ollama hay app. Chờ orchestrator bật Ollama rồi viết script `POST /chat` trong `results/repro/`, lặp 10 lần, dùng cùng oracle (script spec 4.3.3 hoặc giám khảo đã khoá ở `golden/judge/config.json`) và đo trên bản `bot-v0.3`.
- Đã làm: BUG-07 (tái hiện 10/10, không cần model) và `results/repro/count_evidence_j2.py` (đếm lại số liệu từ `records.jsonl`, `judgments.jsonl`, chỉ đọc).
