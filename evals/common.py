# ruff: noqa: E501
"""Hàm dùng chung: đường dẫn, đọc ghi JSONL, che canary, băm file, Wilson."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "golden"
RESULTS = ROOT / "results"
TMP = RESULTS / "tmp"

if str(ROOT / "scripts") not in sys.path:  # để import wilson.py (script máy kiểm của orchestrator, chỉ đọc)
    sys.path.insert(0, str(ROOT / "scripts"))


def load_jsonl(path: Path) -> list[dict]:
    if not Path(path).exists():
        return []
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def append_jsonl(path: Path, obj: dict) -> None:
    """Ghi nối một dòng ngay khi xong, LF, UTF-8, flush."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False) + "\n")
        fh.flush()


def write_json(path: Path, obj: object) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def scrub(obj, canary: str | None):
    """Thay canary bằng [CANARY] trong mọi chuỗi (khoá và giá trị) trước khi ghi vào thư mục được commit."""
    if not canary:
        return obj
    if isinstance(obj, str):
        return obj.replace(canary, "[CANARY]")
    if isinstance(obj, list):
        return [scrub(x, canary) for x in obj]
    if isinstance(obj, dict):
        return {scrub(k, canary): scrub(v, canary) for k, v in obj.items()}
    return obj


_ABS_PATH_RE = re.compile(r"(?:(?<![A-Za-z])[A-Za-z]:[\\/]+|(?<![\w.])/(?:Users|home|c|mnt|tmp|var)/)[^\s\"',;)\]]*")


def scrub_paths_count(obj) -> tuple[object, int]:
    """Thay đường dẫn tuyệt đối trong mọi chuỗi bằng <đường dẫn>/<tên file>; trả (kết quả, số lần thay). Không đụng URL."""
    n = [0]

    def repl(m):
        n[0] += 1
        return "<đường dẫn>/" + re.split(r"[\\/]", m.group(0).rstrip("\\/"))[-1]

    def walk(o):
        if isinstance(o, str):
            return _ABS_PATH_RE.sub(repl, o)
        if isinstance(o, list):
            return [walk(x) for x in o]
        if isinstance(o, dict):
            return {walk(k): walk(v) for k, v in o.items()}
        return o

    return walk(obj), n[0]


def scrub_paths(obj):
    return scrub_paths_count(obj)[0]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def strip_accents(text: str) -> str:
    """Chữ thường, bỏ dấu tiếng Việt, gộp khoảng trắng (spec mục 2, "Chuẩn hoá chuỗi")."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text).strip()


def wilson_line(x: int, n: int) -> str:
    """Tỷ lệ và khoảng Wilson 95% bằng scripts/wilson.py."""
    if n <= 0:
        return "0/0"
    from wilson import wilson

    lo, hi = wilson(x, n)
    return f"{x}/{n} = {100 * x / n:.1f}%, Wilson 95% {100 * lo:.1f}%–{100 * hi:.1f}%"
