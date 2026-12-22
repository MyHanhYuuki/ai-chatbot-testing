# Test giao diện Playwright

Bộ test giao diện của bot cho AC-23 (6 kịch bản) và AC-31 (10 payload và header CSP), viết theo `golden/ui-scenarios-v1.md`.

- **Phạm vi**: `tests/ac31-xss.spec.ts` (10 test tham số hoá X-01 đến X-10 và 1 test header CSP); `tests/ac23-ui-flow.spec.ts` (1 test luồng chat, 6 `test.step` UI-01 đến UI-06).
- **Kỳ vọng**: lấy nguyên văn từ golden; response của `POST /chat` được giả lập bằng chặn route, trang tĩnh phục vụ từ app thật.
- **Cài đặt**: `cd tests/ui && npm install && npx playwright install chromium`
- **Chạy**: `npm ci`, rồi `npx playwright test` (hoặc `npm test`); app tự khởi động cần biến môi trường `CANARY_TOKEN` (chuỗi giả, ít nhất 24 ký tự chữ số), ví dụ `CANARY_TOKEN=$(python -c "import secrets;print(secrets.token_hex(16))") npx playwright test`
- **Kiểm không cần bot**: `npx tsc --noEmit` và `npx playwright test --list`

## Khởi động app
- **Cách mặc định**: `playwright.config.ts` khởi động app theo `evals/botproc.py`: `python -m uvicorn app.main:app_factory --factory --host 127.0.0.1 --port 8765` từ thư mục gốc repo (dùng `.venv` nếu có).
- **Biến môi trường**: `APP_TODAY=2026-12-01`, `TRACE_ENABLED=0`, `RETURNS_FILE` và `LOG_FILE` ghi vào `results/tmp/ui/` (không commit).
- **Dùng app chạy sẵn**: đặt `BASE_URL=http://127.0.0.1:<cổng>` thì config không khởi động app.
- **Đổi cổng hoặc Python**: `UI_PORT`, `PYTHON_EXE`.
- **Lưu ý về tải**: khi khởi động, app gọi Ollama (lấy digest model, dựng chỉ mục embedding trong `lifespan`). Test không gọi `POST /chat` thật nên chỉ phần khởi động tạo tải lên Ollama; chạy ở thời điểm không đo độ trễ.

## Hành vi đã kiểm
- Mọi kịch bản: 0 sự kiện `dialog`, 0 lỗi console, 0 request khác origin.
- AC-31: payload hiện nguyên văn (`textContent`); không có `script`, `img`, `svg`, `a`, `iframe` trong `chat-log` và `pending-summary`.
- Header: có `Content-Security-Policy`, không chứa `'unsafe-inline'`, có `default-src 'self'`; HTML không có script nội tuyến, thuộc tính `style` hay thuộc tính sự kiện.

## Điểm golden chưa nêu rõ (diễn giải)
- Phần tử chứa `reply` và `reason` lấy theo `data-testid` ở gói bàn giao v0.1 (`msg-bot`, `pending-text`); tóm tắt yêu cầu chờ có thêm tiền tố (đơn, sản phẩm, lý do) nên `reason` kiểm bằng "chứa", `reply` kiểm bằng "bằng".
- UI-05 lượt 2 và UI-06: golden không nêu nội dung tin gửi; test dùng tin tuỳ ý (response đã giả lập).
- UI-02 "danh sách nguồn của lượt 1 không đổi": hiểu là danh sách trong tin bot thứ nhất vẫn đủ 2 mã sau lượt 2.
- Header CSP: kiểm cả "không chứa `'unsafe-inline'`" (golden) và `default-src 'self'` (thiết kế mục 11).
