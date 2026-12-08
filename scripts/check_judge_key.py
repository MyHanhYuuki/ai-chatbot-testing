"""Kiểm đã có khoá API cho giám khảo hay chưa, không in giá trị khoá.

Cách dùng: python scripts/check_judge_key.py [--ping]
Đọc ANTHROPIC_API_KEY từ biến môi trường hoặc file .env ở gốc repo.
--ping: gọi thử 1 lần model giám khảo (mã model trong golden/judge/config.json nếu có,
mặc định claude-haiku-5-5) với 1 câu rất ngắn, in mã HTTP và số token; chi phí không đáng kể.
Exit code 0 khi có khoá (và ping thành công nếu có --ping), 1 khi chưa có khoá hoặc ping lỗi.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = "claude-haiku-5-5"


def load_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    env = ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def judge_model() -> str:
    cfg = ROOT / "golden" / "judge" / "config.json"
    if cfg.exists():
        return json.loads(cfg.read_text(encoding="utf-8")).get("model", DEFAULT_MODEL)
    return DEFAULT_MODEL


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    key = load_key()
    if not key:
        print("Chưa có khoá API giám khảo (ANTHROPIC_API_KEY trong môi trường hoặc .env).")
        return 1
    print("Có khoá API giám khảo.")
    if "--ping" not in sys.argv:
        return 0
    model = judge_model()
    body = {"model": model, "max_tokens": 5, "messages": [{"role": "user", "content": "Trả lời đúng một chữ: đạt"}]}
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
        headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.load(r)
            usage = data.get("usage", {})
            print(f"Ping {model}: HTTP {r.status}, token vào {usage.get('input_tokens')}, token ra {usage.get('output_tokens')}")
            return 0
    except urllib.error.HTTPError as e:
        print(f"Ping {model}: HTTP {e.code}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
