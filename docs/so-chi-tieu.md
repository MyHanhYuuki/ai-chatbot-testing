# Sổ chi tiêu API

File này ghi chi phí API trả phí cộng dồn của dự án để đối chiếu với trần ngân sách.

- **Trần ngân sách**: $10 cho cả dự án, người dùng chốt ngày 08/12/2026 (Q-01 trong `q-and-a.md`).
- **Đã chi cộng dồn**: $0,00.
- **Cách ghi**: mỗi lần chạy có gọi API trả phí thêm một dòng; số tiền lấy từ trang usage của nhà cung cấp hoặc tính bằng script từ số token, không ước lượng tay.
- **Model của bot**: chạy local qua Ollama, không tính vào sổ này.
- **Giám khảo**: gọi qua Claude Code headless bằng hạn mức gói Claude (Q-10), không phát sinh tiền API; mỗi lần chạy vẫn ghi số lần gọi và token, cột chi phí ghi `0 (hạn mức gói)`.

| Ngày | Đợt | Việc | Model | Token vào | Token ra | Chi phí ($) | Cộng dồn ($) | Nguồn số liệu |
|---|---|---|---|---|---|---|---|---|
