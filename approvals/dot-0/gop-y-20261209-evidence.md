# Bằng chứng soát góp ý bên ngoài về lịch sử commit, 09/12/2026

File này ghi kết quả 8 lệnh git mà `project-manager` đề xuất ở `reviews/pm/20261209-gop-y-ben-ngoai.md` mục 6, để `approval-advisor` kết luận trên số của lệnh thay cho số đếm tay.

- **Người chạy lệnh**: orchestrator, trên `main` tại `b59f15e` và nhánh `feat/evals-v1` tại `1cf0dae`.
- **Kết quả chính**: 73 commit trên `main`; khoảng cách lớn nhất giữa 2 commit liền nhau 11,87 giờ, 0 khoảng 14–16 giờ, 20 khoảng dưới 2 phút; 20/73 tiêu đề có mã hiệu nội bộ; 2 tiêu đề trùng do cherry-pick rồi merge.
- **Giả thuyết của PM**: đúng; `0ebda28` là commit 1 cha (cherry-pick), `272dc02` là merge commit 2 cha.

## Lệnh và kết quả

1. `git log main --format='%h %p %ad %s' --date=iso-local -- .env.example`, exit code 0:
   - `f5b620e` (cha `0ebda28`) 2026-12-09 11:39:01, "chore(config): .env.example trỏ prompt system-v2";
   - `0ebda28` (cha `1bfb9eb`) 2026-12-08 23:26:49, "chore(config): thêm .env.example với 10 biến của app".
2. `git cat-file -p 0ebda28`, `git cat-file -p 272dc02`: `0ebda28` có 1 dòng `parent` (bản cherry-pick của `6b6f471`); `272dc02` có 2 dòng `parent`, tiêu đề "merge: gộp bot-v0.3 vào main".
3. `git log main --format=%s | sort | uniq -d`: 2 tiêu đề trùng, "chore(config): .env.example trỏ prompt system-v2" và "chore(config): thêm .env.example với 10 biến của app"; `git log main --merges --oneline`: 1 merge commit `272dc02`. Nguyên nhân: orchestrator cherry-pick 2 commit `.env.example` của nhánh `fix/bot-v0-2` sang `main`, sau đó merge cả nhánh, nên mỗi commit có 2 bản trên `main`.
4. Khoảng cách thời gian (script Python của PM trên `git log main --reverse --format=%at`): 73 commit, lớn nhất 11,87 giờ, 20 khoảng dưới 120 giây, 0 khoảng 14–16 giờ.
5. Tiêu đề có mã hiệu nội bộ (`DK-`, `G0DK-`, `G0x-y`, `G1-x-`, `PM-2026…`, `Q-n`, `TQ-n`, `SR-n`): 20; `git rev-list --count main`: 73.
6. Scope đang dùng (`git log main --format=%s`, lọc phần trong ngoặc): 21 scope khác nhau; nhiều nhất `approvals`, `review`, `spec` (9 mỗi scope); có scope tiếng Việt và tiếng Anh lẫn nhau (`dieu-phoi` và `orchestrator`, `thiet-ke` và `design`, `giam-khao`, `do-luong`).
7. `git ls-remote --tags origin`: 3 tag `bot-v0.1`, `bot-v0.2`, `bot-v0.3`; chưa có tag mốc gate.
8. `git diff --stat feat/evals-v1...main`: `main` có `docs/llm-va-rag.md` (115 dòng) và 1 dòng README chưa có trên nhánh `feat/evals-v1`.
