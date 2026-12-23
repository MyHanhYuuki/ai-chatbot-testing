"""Máy kiểm tài liệu trước khi giao cho agent soát.

Cách dùng: python scripts/check_docs.py [đường dẫn ...]
Không truyền đường dẫn thì kiểm mọi file .md trong repo (trừ .git).
Các kiểm tra:
  1. Mở đầu file: "# Tiêu đề", 1 câu mô tả, rồi 3-6 dòng "- **Nhãn**: giá trị" (CLAUDE.md, mục Tài liệu).
  2. Không có emoji hay icon.
  3. Riêng tư: không có đường dẫn máy, email thật, chuỗi giống khoá API.
  4. Link Markdown tương đối trỏ tới file có thật.
  5. Dòng bảng không bị cắt (bắt đầu bằng "|" thì phải kết thúc bằng "|").
  6. Không có ký tự xuống dòng CRLF.
Exit code 0 khi không có lỗi, 1 khi có lỗi.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__", ".playwright-mcp"}
# Chỉ CLAUDE.md được miễn kiểm mở đầu (file quy ước, có cấu trúc riêng).
OPENING_EXEMPT = {"CLAUDE.md"}

EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U00002B00-\U00002BFF✅❌⚠️]"
)
PRIVACY = [
    (re.compile(r"\b[A-Za-z]:[\\/]+Users[\\/]+(?!<)", re.I), "đường dẫn máy Windows"),
    (re.compile(r"(?<![\w.])/(?:c|home|Users)/[A-Za-z0-9_.-]+/", re.I), "đường dẫn máy"),
    (re.compile(r"\bsk-ant-[A-Za-z0-9_-]{8,}"), "chuỗi giống khoá API Anthropic"),
    (re.compile(r"\b(?:api[_-]?key|secret|token)\s*[:=]\s*['\"][A-Za-z0-9_-]{16,}['\"]", re.I), "chuỗi giống khoá bí mật"),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
EMAIL_OK = ("example.com", "example.org", "example.net", "users.noreply.github.com", "anthropic.com")
LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")
LABEL = re.compile(r"^- \*\*[^*]+\*\*: \S")


def md_files(args: list[str]) -> list[Path]:
    if args:
        return [Path(a).resolve() for a in args]
    out = []
    for p in ROOT.rglob("*.md"):
        if not SKIP_DIRS.intersection(p.relative_to(ROOT).parts):
            out.append(p)
    return sorted(out)


def check_opening(lines: list[str]) -> str | None:
    i = 0
    if lines and lines[0].strip() == "---":  # frontmatter của agent
        i = lines.index("---", 1) + 1 if "---" in lines[1:] else 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or not lines[i].startswith("# "):
        return "không bắt đầu bằng '# Tiêu đề'"
    i += 1
    while i < len(lines) and (not lines[i].strip() or lines[i].startswith("[![")):
        i += 1  # bỏ qua dòng trống và dòng huy hiệu (badge) ngay dưới tiêu đề
    if i >= len(lines) or lines[i].startswith(("-", "#", "|", ">")):
        return "thiếu câu mô tả ngay sau tiêu đề"
    i += 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    n = 0
    while i < len(lines) and LABEL.match(lines[i]):
        n += 1
        i += 1
    if not 3 <= n <= 6:
        return f"có {n} dòng '- **Nhãn**: giá trị' sau câu mô tả, cần 3-6"
    return None


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []
    files = md_files(sys.argv[1:])
    for path in files:
        rel = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name
        raw = path.read_bytes()
        if b"\r\n" in raw:
            errors.append(f"{rel}: có CRLF")
        text = raw.decode("utf-8")
        lines = text.replace("\r\n", "\n").split("\n")
        if path.name not in OPENING_EXEMPT:
            msg = check_opening(lines)
            if msg:
                errors.append(f"{rel}:1: mở đầu: {msg}")
        in_code = False
        for no, line in enumerate(lines, 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
            if EMOJI.search(line):
                errors.append(f"{rel}:{no}: có emoji hoặc icon")
            for pat, what in PRIVACY:
                if pat.search(line):
                    errors.append(f"{rel}:{no}: riêng tư: {what}")
            for m in EMAIL.finditer(line):
                if not m.group(1).lower().endswith(EMAIL_OK):
                    errors.append(f"{rel}:{no}: riêng tư: email '{m.group(0)}'")
            if in_code:
                continue
            s = line.strip()
            if s.startswith("|") and not s.endswith("|"):
                errors.append(f"{rel}:{no}: dòng bảng bị cắt")
            for target in LINK.findall(line):
                if re.match(r"^[a-z]+:", target):
                    continue
                if not (path.parent / target).resolve().exists():
                    errors.append(f"{rel}:{no}: link hỏng '{target}'")
    print(f"Số file kiểm: {len(files)}")
    print(f"Số lỗi: {len(errors)}")
    for e in errors:
        print(f"LỖI: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
