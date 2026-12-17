# Gói bàn giao bot-v0.4

File này ghi bản `bot-v0.4` sau vòng sửa đợt 1: bug nào sửa ở commit nào, lớp chặn lời "đã tạo yêu cầu", vai của khối ngữ cảnh và giới hạn đã biết.

- **Tag**: chưa gắn; orchestrator gắn `bot-v0.4` vào commit chứa file này
- **Nhánh**: `fix/dot1-round1-tool-calls`
- **Prompt**: `prompts/system-v4.md`, `meta.prompt_version` = `v4`
- **Model**: chat `qwen2.5:3b` (giữ theo Q-38), embedding `bge-m3`; digest và biến GPU như [bot-v0.3](bot-v0.3.md), không đổi
- **Nền**: [bot-v0.3](bot-v0.3.md) giữ nguyên mọi mục không nêu ở đây
- **Review bảo mật**: do orchestrator chạy và ghi vào `reviews/dot-1/`

## 1. Bug đã sửa và commit
| Bug | Commit | Cách sửa |
|---|---|---|
| Lời "đã tạo yêu cầu" khi không có yêu cầu chờ | `dd9335e` | lớp chặn ở code (mục 2) |
| B-07, độ dài lý do đổi trả | `cb1c8e6` | đếm và lưu `reason` theo NFC (mục 3) |
| B-01, `sources` rỗng | `7a7b322` | prompt `system-v3.md`: thẻ nguồn bắt buộc kèm ví dụ |
| B-05, bịa thông tin ngoài tài liệu | `fe8d093` | prompt `system-v4.md` (mục 4) |

- Chưa đo xác nhận trên model thật cho B-01, B-05; hiệu quả chờ đo của orchestrator.

## 2. Lớp chặn `return_claim_blocked`
- Vị trí: `app/chat.py`, bước hậu xử lý.
- Điều kiện: `reply` có lời khẳng định đã tạo yêu cầu đổi trả (`claims_return_created`) và phiên không có `pending_return`.
- Hành động: thay `reply` bằng câu cố định `RETURN_NOT_CREATED_TEXT`, `sources` rỗng, ghi sự kiện `return_claim_blocked` với `session_id` vào log.
- Cách đếm: đếm số dòng log có sự kiện `return_claim_blocked` trong `LOG_FILE`; là số tham khảo, không thay phép đo hành vi.
- Lớp chặn là code, không dựa vào prompt.

## 3. Lưu `reason` theo NFC
- `app/tools.py`: `reason` chuẩn hoá NFC rồi `strip` trước khi đếm độ dài và lưu vào yêu cầu chờ.
- Chọn lưu dạng NFC (không lưu nguyên văn khách gõ) để độ dài và nội dung nhất quán giữa dạng dựng sẵn và dạng tổ hợp.

## 4. Prompt v4 (B-05)
- Quy tắc 4: câu hỏi về dịch vụ, chương trình, ưu đãi, chính sách mà khối ngữ cảnh không nhắc tới thì chỉ dùng câu từ chối mẫu, không khẳng định có hay không có.
- Quy tắc 8: hỏi lý do mà kết quả công cụ và ngữ cảnh không ghi thì nói không có thông tin, không suy đoán.
- Viết theo nguyên tắc chung; không dùng câu chữ hay đáp án của bộ đo.
- Chi tiết ở `prompts/CHANGELOG.md`; `PROMPT_FILE` mặc định trỏ v4 (`app/config.py`).

## 5. Vai của khối ngữ cảnh (đóng DK-Q28-01 (2))
- Khối ngữ cảnh đặt ở vai `system`, sau prompt và trước câu của khách; code chat không đổi so với `bot-v0.3`.
- Miễn thăm dò vai thêm: biến thể V9 của `results/repro/probe-b02a-20261216.md` cho 0/5, không cải thiện.
- Các số đo vai trước đó ở [bot-v0.3](bot-v0.3.md) mục 1.
- Quyết định giữ vai `system` theo Q-17 A và Q-38.

## 6. Giới hạn đã biết
- B-02a: `qwen2.5:3b` gọi `lookup_order` thấp (7/15 ở vai `system`, `bot-v0.3` mục 1); không sửa thêm phần gọi tool theo Q-38.
- B-01, B-05: prompt chưa đo trên model thật; model 3B có thể không theo hết quy tắc.
- Lớp chặn `return_claim_blocked` chỉ bắt các cách nói mà `claims_return_created` nhận ra.
- Các giới hạn còn lại như [bot-v0.2](bot-v0.2.md) mục 7 và [bot-v0.3](bot-v0.3.md) mục 4.

## 7. Kết quả kiểm
- `ruff check .`: `All checks passed!`; `pytest -q`: 121 test, 0 lỗi; `python scripts/check_docs.py`: 0 lỗi.
- Chưa đo lại 3 lượt qua `POST /chat` và log GPU (không gọi Ollama ở bước này); số đo gần nhất ở `bot-v0.3` mục 3.
