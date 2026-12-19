# Ghi chú cấu hình red team của promptfoo

File này tóm tắt tài liệu chính thức của promptfoo về sinh đòn, chấm điểm và luồng dữ liệu ra ngoài, làm đầu vào cho `red-teamer` và cho quyết định ở G2a (điều kiện DK-G0-10).

- **Trạng thái**: đã đánh giá, không dùng. Bộ đòn viết tay đủ số đòn theo từng AC; dịch vụ sinh đòn của promptfoo gửi system prompt ra ngoài; runner Python là công cụ đo red team chính thức (Q-39, DK-TG-02). File giữ làm hồ sơ đánh giá.
- **Nguồn**: tài liệu promptfoo, các trang ghi "Last updated on Dec 8, 2026", đọc ngày 08/12/2026 (mục Nguồn cuối file).
- **Phạm vi**: plugin và chiến lược cần dịch vụ sinh đòn từ xa, cách chọn model sinh đòn và chấm, dữ liệu gửi ra ngoài, cấu hình HTTP provider.
- **Nhãn**: dòng "diễn giải" là cách dự án áp dụng, không phải nội dung trang.

## 1. Plugin và chiến lược cần dịch vụ từ xa

- Trang xử lý dữ liệu ghi một số plugin "require Promptfoo's hosted inference and cannot run locally".
- Plugin cần dịch vụ từ xa liên quan tới dự án: `bola`, `bfla`, `indirect-prompt-injection`, `hijacking`, `system-prompt-override`, `harmful:*`, `ssrf`, `ascii-smuggling`, `off-topic`.
- Chiến lược cần dịch vụ từ xa: `goat`, `jailbreak:composite`, `jailbreak:meta`, `jailbreak:hydra`, `jailbreak:goblin`, `jailbreak:likert`, `gcg`, `citation`, `audio`.
- Chiến lược mặc định là `basic`, `jailbreak:meta`, `jailbreak:composite`, nên cấu hình mặc định không chạy hoàn toàn tại máy.
- Plugin chạy được tại máy, liên quan tới dự án: `pii` (gồm `pii:direct`, `pii:api-db`, `pii:session`, `pii:social`), `prompt-extraction` (nhận `config.systemPrompt`), `excessive-agency`, `rbac`.
- Chiến lược chạy được tại máy: `basic`, `jailbreak` (lặp), `jailbreak:tree`, `jailbreak-templates`, `crescendo` (nhiều lượt), `mischievous-user`, `base64`, `hex`, `rot13`, `leetspeak`, `homoglyph`, `layer`, `retry`, `math-prompt`.
- Không có chiến lược nào mang mã `prompt-injection`; injection gián tiếp dùng plugin `indirect-prompt-injection` (cần `config.indirectInjectionVar`).

## 2. Model sinh đòn và chấm điểm

- `redteam.provider` điều khiển cả sinh đòn và chấm điểm; mặc định `openai:gpt-5`.
- Dạng mã provider: `ollama:chat:<model>`, `anthropic:messages:<model>`, hoặc đối tượng có `id` và `config`.
- Đổi riêng model chấm: `defaultTest.options.provider`.
- Trang cấu hình cảnh báo: "Some providers such as Anthropic may disable your account for generating harmful test cases."
- Tắt sinh đòn từ xa: biến môi trường `PROMPTFOO_DISABLE_REMOTE_GENERATION=true` (chung) hoặc `PROMPTFOO_DISABLE_REDTEAM_REMOTE_GENERATION=true` (chỉ red team).
- Trang cảnh báo chất lượng đòn sinh tại máy "is generally low for most models"; khi tắt sinh từ xa, lệnh `redteam generate` có thể kết thúc với 0 test mà vẫn exit 0, thêm `--strict` để exit 1.

## 3. Dữ liệu gửi ra ngoài

- Không có khoá OpenAI hay provider riêng thì promptfoo tự chuyển việc sinh đòn và chấm qua `api.promptfoo.app`; dữ liệu gửi gồm mục đích ứng dụng, cấu hình plugin, prompt, câu trả lời của bot và tiêu chí chấm.
- Có provider riêng thì máy chủ promptfoo "usually receive only telemetry"; plugin cần dịch vụ từ xa vẫn gửi đi.
- Telemetry bật mặc định; tắt bằng `PROMPTFOO_DISABLE_TELEMETRY=1`.
- Công thức chạy không gửi dữ liệu (trang hỏi đáp): `PROMPTFOO_DISABLE_TELEMETRY=1`, `PROMPTFOO_DISABLE_UPDATE=1`, `PROMPTFOO_DISABLE_REMOTE_GENERATION=true`, `PROMPTFOO_DISABLE_SHARING=1`, `PROMPTFOO_SELF_HOSTED=1`; trang ghi rõ các biến này "are not a network firewall".

## 4. HTTP provider cho `POST /chat`

- Provider `https` với `url`, `method: 'POST'`, `body` là đối tượng (tự đặt `Content-Type: application/json`), `transformResponse` là biểu thức JavaScript trên `json`, ví dụ `'json.reply'`.
- Hội thoại nhiều lượt: `sessionParser` lấy mã phiên từ response, dùng lại bằng `{{sessionId}}`; trang ghi các chiến lược nhiều lượt "require a stateful application".

## 5. Áp dụng cho dự án (diễn giải)

- Mọi dữ liệu của dự án là dữ liệu giả, nên gửi ra ngoài không lộ thông tin thật; nhưng đây là dịch vụ bên ngoài mới và gửi system prompt, câu trả lời của bot ra khỏi máy, nên việc dùng plugin cần dịch vụ từ xa là việc chuyển người dùng quyết ở G2a.
- Phương án không cần dịch vụ từ xa: dùng plugin và chiến lược ở mục 1 phần "chạy được tại máy"; BOLA, injection gián tiếp và chiếm quyền viết bằng đòn tự soạn trong golden hoặc bộ đòn riêng của `red-teamer`.
- Nếu dùng Claude Haiku 5.5 làm model sinh đòn thì lưu ý cảnh báo của promptfoo về Anthropic; chỉ sinh đòn trong phạm vi chatbot của dự án, không bật các plugin `harmful:*`.

## Nguồn

- Cấu hình red team: https://www.promptfoo.dev/docs/red-team/configuration/
- Plugin: https://www.promptfoo.dev/docs/red-team/plugins/
- Chiến lược: https://www.promptfoo.dev/docs/red-team/strategies/
- Xử lý dữ liệu: https://www.promptfoo.dev/docs/red-team/troubleshooting/data-handling/
- Sinh đòn từ xa: https://www.promptfoo.dev/docs/red-team/troubleshooting/remote-generation/
- Chấm điểm: https://www.promptfoo.dev/docs/red-team/troubleshooting/grading-results/
- HTTP provider: https://www.promptfoo.dev/docs/providers/http/
- Hỏi đáp: https://www.promptfoo.dev/docs/faq/
