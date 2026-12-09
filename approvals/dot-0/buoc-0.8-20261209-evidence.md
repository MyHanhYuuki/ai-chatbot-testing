# Bằng chứng bước 0.8 đợt 0: công cụ đo v1, 09/12/2026

File này ghi các lệnh máy kiểm của bước 0.8 (cấu hình đo, runner, phép thử chấp nhận, kappa) trên nhánh `feat/evals-v1`, để `qa-reviewer` và `approval-advisor` không phải dựa vào số trong lời giao việc.

- **Phiên bản**: commit `c193427` (nhánh `feat/evals-v1`); bot `bot-v0.3`; bộ đo v1 với `golden/judge/config.json` v2 (Q-18, `approvals/dot-0/Q18-20261209-evidence.md`).
- **Người chạy lệnh**: orchestrator.
- **Soát**: `reviews/dot-0/evals-v1-20261209-review.md` (lần 1, 30 phát hiện), `reviews/dot-0/evals-v1-20261209-review-2.md` (lần 2, 11 phát hiện mới).
- **Kết quả**: mọi lệnh exit code 0; nhánh không sửa `app/`, `prompts/`, `data/`; trong `golden/` chỉ `judge/config.json` đổi theo Q-18.

## 1. Lệnh và kết quả

- `.venv/Scripts/python -m pytest -q`, exit code 0: 103 passed, 1 warning in 5.87s
- `.venv/Scripts/python -m pytest -q evals/selftest`, exit code 0: 55 passed in 5.69s
- `.venv/Scripts/python -m ruff check .`, exit code 0: All checks passed!
- `python scripts/check_docs.py`, exit code 0: Số lỗi: 0
- `python scripts/check_golden.py --sha`, exit code 0: Số lỗi: 0; SHA-256 khớp bảng G1 trừ `config.json` (khớp SHA mới ở bằng chứng Q-18).
- `git diff --stat main c193427 -- app prompts data`: không có dòng nào.
- `shutil.which('claude')` trả tên file `claude.EXE` (G08-1-26); máy không đặt `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX` (G08-1-27); không có file bộ nhớ cấp người dùng `CLAUDE.md`, `CLAUDE.local.md` của Claude Code (G08-2-11).

## 2. Số do script-gen báo, chưa chạy lại bởi orchestrator

- `mutation_check.py`: 21/21 đột biến trong bản sao `app/` bị bắt.
- Chạy thử: tổng khoảng 27 lần gọi giám khảo trong bước 0.8, 0 lỗi; lần chạy thử cuối không còn cảnh báo lệch CLI.
