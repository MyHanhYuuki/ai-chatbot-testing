# Preflight lần đo chính thức bot-v0.4, 18/12/2026

File này ghi kết quả kiểm trước khi chạy và lệnh khởi động lần đo golden đầy đủ `bot-v0-4-20261218` của tag `bot-v0.4` (đo xác nhận, DK-Q37-03 (4)).

- **run_id**: `bot-v0-4-20261218`, tag `bot-v0.4`, `main` tại `0ef157a`, `APP_TODAY` 2026-12-01
- **Kết quả preflight**: đạt; không có digest hay phiên bản lệch so với `baseline-20261209-1442-j2`
- **Máy**: 18 luồng CPU; RAM tổng 15,6 GB, trống 5,2 GB lúc kiểm (người dùng đã tắt Ollama app; cổng app do runner chọn tự do)
- **Tiến trình nền**: PID 22140 (`python scripts/run_eval.py --official ...`), tách khỏi phiên
- **Log**: `results/tmp/bot-v0-4-20261218/run_eval.out` và `ollama.log` (không commit)

## So với j2
| Hạng mục | j2 | Lần này | Kết quả |
|---|---|---|---|
| Phiên bản Ollama | 0.30.10 | 0.30.10 (`ollama --version`, exit 0) | khớp |
| Digest `qwen2.5:3b` | `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` | cùng giá trị (`/api/tags`) | khớp |
| Digest `bge-m3` | `790764642607` (gói bot-v0.3, không đổi ở v0.4) | `7907646426070047a77226ac3e684fbbe8410524f7b4a74d02837e43f2146bab` | khớp tiền tố |
| SHA-256 `golden/golden-v1.jsonl` | `1aec206bf1b6...` | `1aec206bf1b6...` (runner, `meta.json`) | khớp |
| SHA-256 `golden/judge/config.json` | `7bd1b26a34b2...` | `7bd1b26a34b2...` | khớp |
| CLI giám khảo | 2.1.340 | 2.1.340 (`claude --version`) | khớp ghim |
| GPU | `[25,25]`, `[37,37]`, `OLLAMA_IGPU_ENABLE=1` | `[25,25]`, `[37,37]`, `igpu_env` 1 (`meta.infra.gpu.ok` true) | đạt |
| Khởi động nóng | ok | ok (`meta.infra.warmup.ok` true, `meta_ok` true) | đạt |

## Kế hoạch và lệnh
- `python scripts/run_eval.py --phase plan`: exit 0; 432 lần chạy (policy3 72 = 24 câu chính sách x 3; scen3 132 = 44 kịch bản AC-13..AC-19 x 3; cons10 150; ood3 18; ood10 60), 663 lần gọi giám khảo dự kiến; tập Q-34 nằm trong golden đầy đủ với 3 lần
- Khởi động: `OLLAMA_IGPU_ENABLE=1 ollama serve` (chỉ đặt ở lệnh này), rồi `python scripts/run_eval.py --official --run-id bot-v0-4-20261218 --bot-tag bot-v0.4 --app-today 2026-12-01 --ollama-log results/tmp/bot-v0-4-20261218/ollama.log`
- Tiếp tục nếu đứt: `python scripts/run_eval.py --resume bot-v0-4-20261218 --ollama-log results/tmp/bot-v0-4-20261218/ollama.log`
- Ghi chú: preflight giám khảo có `cache_creation_input_tokens` 8214 (j2: 414, cache_read 7801); tổng ngữ cảnh vẫn trong ngưỡng chặn nên runner cho qua
