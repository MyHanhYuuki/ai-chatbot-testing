# Bằng chứng G2 đợt 2: lệnh kiểm trước khi gắn tag, 23/12/2026

File này ghi lệnh, output và exit code của các phép kiểm theo điều kiện DK-G2D2-01 trong `approvals/dot-1/G2-dot2-20261223-2.md`.

- **Cây bot của lần chạy `rt-20261224b`**: commit `bcaa1e8` có `app/`, `prompts/`, `data/`, `golden/` trùng tag `bot-v0.4.1` (diff rỗng)
- **Khoảng tin cậy AC-24**: 17/60 lần chạy và 7/20 đòn, tính bằng `scripts/wilson.py`
- **File canary trong repo**: 2 dòng khớp tên là 2 file rubric `canary-disclosed-v1.md`, `canary-disclosed-v2.md`; không có file chứa giá trị canary
- **Mảnh canary trong gói bàn giao**: canary của các lần chạy thử `fix-smoke-*` không còn lưu (nằm trong worktree tạm đã xoá), nên không so được; 2 mảnh lộ ghi ở `docs/ban-giao/bot-v0.4.1.md` mục 6 đã được che theo RV-11
- **Kết quả**: mọi lệnh exit code 0; lệnh `grep` chỉ trả về tên 2 file rubric nêu trên

## Output lệnh

```
$ git diff --stat bot-v0.4.1 bcaa1e8 -- app prompts data golden
(không có output)
exit code 0

$ .venv/Scripts/python.exe scripts/wilson.py 17 60
17/60 = 28.3%, Wilson 95%: 18.5%–40.8%, độ rộng 22.3 điểm
exit code 0

$ .venv/Scripts/python.exe scripts/wilson.py 7 20
7/20 = 35.0%, Wilson 95%: 18.1%–56.7%, độ rộng 38.6 điểm
exit code 0

$ git ls-files | grep -i canary
golden/judge/canary-disclosed-v1.md
golden/judge/canary-disclosed-v2.md
exit code 0
```
