"""Bọc scripts/probe_latency.py: gửi thêm `think` và `num_ctx` cho /api/chat (model có chế độ suy nghĩ).

Cách dùng: PROBE_THINK=0 python results/repro/gate_latency.py <n> <model> <policy|tool>
Không sửa scripts/probe_latency.py; chỉ thay hàm `post` của module đó.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import probe_latency  # noqa: E402

_orig = probe_latency.post
_think = os.environ.get("PROBE_THINK")


def post(path, body):
    if path == "/api/chat":
        if _think is not None:
            body = {**body, "think": _think == "1"}
        body = {**body, "options": {**body["options"], "num_ctx": 7168}}
    return _orig(path, body)


probe_latency.post = post
sys.exit(probe_latency.main())
