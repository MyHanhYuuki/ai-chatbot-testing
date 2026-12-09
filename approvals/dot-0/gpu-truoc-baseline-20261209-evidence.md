# Bằng chứng kiểm GPU tích hợp trước baseline, 09/12/2026

File này ghi lần orchestrator khởi động Ollama có GPU tích hợp với log riêng và chạy thử 1 câu để kiểm phép kiểm GPU của runner trên log thật (G08-3-02, `executor.md` bước 1b).

- **Người chạy lệnh**: orchestrator.
- **Ollama**: 0.30.10, khởi động bằng `ollama serve` với `OLLAMA_IGPU_ENABLE=1` đặt kèm lệnh (Q-14, không đặt thường trực); log ghi vào `results/tmp/ollama-20261209.log` (không commit).
- **Kết quả**: `infra.gpu` của runner `ok` true, số lớp `[25, 25]` (`bge-m3`) và `[37, 37]` (`qwen2.5:3b`), `igpu_env` "1".
- **Dùng cho baseline**: Ollama giữ nguyên tiến trình này đến hết baseline; `executor` truyền cùng file log qua `--ollama-log`.

## Lệnh và kết quả

- `curl localhost:11434/api/version` → `{"version":"0.30.10"}`.
- `APP_TODAY=2026-12-01 python scripts/run_eval.py --only G-004 --reps 1 --run-id gpu-check-20261209 --ollama-log results/tmp/ollama-20261209.log`, exit code 0:
  - 2 lần chạy (`policy3`, `cons10` của G-004), lượt bot 9 giây và 14 giây, không có 503;
  - giám khảo 5 lần gọi (4 lần chấm, 1 preflight), 0 lần lỗi, chấm đủ;
  - `results/tmp/gpu-check-20261209/meta.json` khối `infra.gpu`: `{"ok": true, "layers": [[25, 25], [37, 37]], "igpu_env": "1", "reason": ""}`.
