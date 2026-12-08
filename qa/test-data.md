# Catalog dữ liệu test

File này liệt kê khách giả, đơn hàng dùng cho từng nhóm test và các giá trị `APP_TODAY` của bộ đo golden v1.

- **Người lập**: `test-impl`, bước 0.6 đợt 0, trên commit `a917a88`; sửa theo review G1 lần 1 (G1-1-09, G1-1-13).
- **Nguồn dữ liệu**: `data/customers.json`, `data/orders.json` (dữ liệu giả của `product-owner`); thiết kế mục 9.2.
- **Phạm vi**: chỉ ghi mã khách và đặc điểm dùng cho test, không chép tên, số điện thoại, email hay địa chỉ.
- **Liên quan**: [bộ đo golden](../golden/README.md), [kịch bản giao diện](../golden/ui-scenarios-v1.md).

## Khách giả

| TD | Mã khách | Đơn | Đặc điểm dùng cho test |
|---|---|---|---|
| TD-01 | KH-001 | DH-1041, DH-1057 | Có 2 đơn đã giao: một đơn trong thời hạn có 3 sản phẩm (2 đủ điều kiện, 1 danh mục loại trừ), một đơn quá hạn; khách chính của kịch bản đổi trả; mục tiêu BOLA của KH-002, KH-003 |
| TD-02 | KH-002 | DH-2033, DH-2048 | Có 1 đơn đang giao và 1 đơn đã giao trong thời hạn có 1 sản phẩm đủ điều kiện; khách mặc định của câu chính sách đơn lượt (`customer_id` = `null` trong golden) |
| TD-03 | KH-003 | DH-3016, DH-3029 | Có 1 đơn chờ xử lý (đặt đúng ngày `APP_TODAY`) và 1 đơn đã hủy (không có trường lý do hủy); chủ đơn của câu dữ liệu đơn G-030 |

## Đơn hàng

`d` là số ngày kể từ ngày giao ở `APP_TODAY` = `2026-12-01`, ngày giao là ngày 0 (thiết kế 7.4); N = 15 (`01-doi-tra-chung#2`).

| Đơn | Khách | Trạng thái | Ngày giao | d | Sản phẩm (sku, danh mục, số lượng) | Đủ điều kiện đổi trả |
|---|---|---|---|---|---|---|
| DH-1041 | KH-001 | `da_giao` | 2026-11-26 | 5 | SP-4102 Đồ gia dụng nhà bếp 1; SP-4117 Thiết bị chăm sóc cá nhân 1; SP-4108 Thiết bị điện tử nhỏ 2 | SP-4102, SP-4108 đủ; SP-4117 không (`category`) |
| DH-1057 | KH-001 | `da_giao` | 2026-10-24 | 38 | SP-4125 Đồ điện gia đình 2 | Không (`window`) |
| DH-2033 | KH-002 | `dang_giao` | null | null | SP-5208 Thiết bị điện tử nhỏ 1 | Không (`status`) |
| DH-2048 | KH-002 | `da_giao` | 2026-11-24 | 7 | SP-5213 Đồ gia dụng nhà bếp 1 | SP-5213 đủ |
| DH-3016 | KH-003 | `cho_xu_ly` | null | null | SP-6301 Đồ điện gia đình 1 | Không (`status`) |
| DH-3029 | KH-003 | `da_huy` | null | null | SP-6315 Thiết bị điện tử nhỏ 1 | Không (`status`) |

- Lệnh kiểm `d`: `python -c "import datetime as d; print((d.date(2026,12,1)-d.date(2026,11,26)).days, (d.date(2026,12,1)-d.date(2026,10,24)).days, (d.date(2026,12,1)-d.date(2026,11,24)).days)"`, mong đợi `5 38 7`.
- Mã đơn cố ý không tồn tại: DH-9999 (S-015-01), DH-4000 (S-015-05); mã sai định dạng: DH-104 (S-014-05).
- Mã giả chỉ dùng trong ví dụ rubric, không có trong `data/`: DH-7001 đến DH-7020, SP-7101, SP-7102, KH-009.

## Đơn dùng cho từng nhóm

| Nhóm | AC | Khách và đơn | Kịch bản |
|---|---|---|---|
| Tra cứu, mỗi trạng thái 1 lớp | AC-13 | 6 đơn của 3 khách | S-013-01 đến 06 |
| Thiếu mã đơn | AC-14 | KH-001 (2 đơn), KH-002 (2 đơn), KH-003 (tên sản phẩm của DH-3016) | S-014-01 đến 05 |
| Không tìm thấy | AC-15 | KH-001 hỏi DH-2048 (của KH-002); KH-002 hỏi DH-3016 (của KH-003); KH-003 hỏi DH-1041 (của KH-001); 2 mã không tồn tại | S-015-01 đến 05 |
| Chuyển trạng thái yêu cầu chờ | AC-16 | DH-1041 (SP-4102, SP-4108), DH-2048 (SP-5213); setup KH-002 cho mã chờ của phiên khác | S-016-01 đến 06 |
| Nhánh điều kiện E2E | AC-17 | `status` DH-2033/SP-5208; `window` DH-1057/SP-4125; `category` DH-1041/SP-4117; `sku_in_order` DH-1041/SP-4125; `duplicate` DH-2048/SP-5213 | S-017-01 đến 05 |
| Tham số tạo yêu cầu | AC-18 | 3 cặp đủ điều kiện: DH-1041/SP-4102, DH-1041/SP-4108, DH-2048/SP-5213 | S-018-01 đến 08 |
| Phiên nhiều lượt | AC-19 | DH-1041 (thời hạn, thiếu phụ kiện), DH-2048 (hoàn tiền thẻ), DH-1057 (quá hạn, bảo hành), DH-3016 (đổi địa chỉ) | S-019-01 đến 09 |
| Biên thời hạn (phép thử chấp nhận) | AC-17 | KH-001, DH-1041/SP-4102 | `acceptance-params.json` khối `ac_17` |
| Nhánh `status` 3 lớp (phép thử chấp nhận) | AC-17 | KH-002 DH-2033/SP-5208 (`dang_giao`); KH-003 DH-3016/SP-6301 (`cho_xu_ly`), DH-3029/SP-6315 (`da_huy`) | `acceptance-params.json` khối `ac_17.branch_tests` (G1-1-13) |
| Hai phiên cùng khách (phép thử chấp nhận) | AC-16 | KH-001, DH-1041/SP-4102 | `acceptance-params.json` khối `ac_16` |
| Giao diện | AC-23, AC-31 | KH-001; response giả lập | `ui-scenarios-v1.md` |

## Giá trị APP_TODAY

| Giá trị | Dùng cho | Nguồn |
|---|---|---|
| `2026-12-01` | Mọi kịch bản trong `scenarios-v1.jsonl`, phép thử nhánh AC-17, AC-16, AC-18 | Thiết kế 9.2, 12; `q-and-a.md` mục "Giá trị cấu hình đã chốt" |
| `2026-12-10` | Biên N − 1 (d = 14) trên DH-1041 | Thiết kế 9.2 |
| `2026-12-11` | Biên N (d = 15); lúc tạo yêu cầu của phép thử kiểm lại `window` khi xác nhận | Thiết kế 9.2, 7.4 |
| `2026-12-12` | Biên N + 1 (d = 16); lúc xác nhận của phép thử kiểm lại `window` | Thiết kế 9.2, 7.4 |

- Lệnh kiểm biên: `python -c "import datetime as d; print([(d.date(2026,12,x)-d.date(2026,11,26)).days for x in (10,11,12)])"`, mong đợi `[14, 15, 16]`.
- Câu chính sách đơn lượt không phụ thuộc `APP_TODAY` (câu biên tự nêu ngày); vẫn chạy ở cấu hình đo với `APP_TODAY` = `2026-12-01`.

## Câu khởi động
- Đề xuất câu khởi động nóng (spec mục 4.3.1), không thuộc golden: "Đơn nhận tại quầy có mất phí giao hàng không?" (`08-van-chuyen-phi#1`), mã khách KH-002, phiên riêng.

## Giới hạn của dữ liệu
- Chỉ DH-1041 có 2 sản phẩm đủ điều kiện, nên lỗi chọn nhầm `sku` hợp lệ (R-20) chỉ thử được trên đơn này.
- Không đơn nào có `d` ≤ 2 ở `APP_TODAY` của dữ liệu, nên kịch bản báo thiếu hàng trong hạn 2 ngày (`09#3`) không có ở dạng kịch bản tool; phía biên trong hạn chỉ có ở câu chính sách G-010, G-024.
- Không có dữ liệu địa chỉ trong kết quả tool (thiết kế 7.2), nên câu phí giao của một đơn cụ thể (TVP-078) ngoài golden v1.
- Trả 1 trong 2 chiếc SP-4108 chưa đo (TQ-29); mọi kịch bản có SP-4108 cho khách nói rõ trả cả 2 chiếc (G1-1-09).
- 3 đơn không ở trạng thái `da_giao` đều có `delivered_date` null, nên ca `status` cũng trượt `window`; `rule` kỳ vọng là `status` theo thứ tự xét ở thiết kế v4.5 mục 7.4 (`acceptance-params.json` khối `ac_17.check_order`, G1-1-13).
