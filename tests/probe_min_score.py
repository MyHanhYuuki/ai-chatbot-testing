"""Tái hiện 7 câu thử dùng để chọn MIN_SCORE (G07-1-06); gọi Ollama thật, không phải test pytest.

Chạy: python tests/probe_min_score.py  (cần Ollama có bge-m3; in 4 đoạn điểm cao nhất của mỗi câu, không lọc).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app.rag as rag  # noqa: E402

QUERIES = [
    "Hàng điện tử đổi trả trong bao lâu?",
    "doi tra bao nhieu ngay",
    "phí ship ngoại tỉnh bao nhiêu",
    "Đơn DH-1041 của tôi đang ở đâu?",
    "Cửa hàng có bán iPhone không?",
    "thời tiết hôm nay thế nào",
    "xin chào",
]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rag.MIN_SCORE = 0.0
    for q in QUERIES:
        print(q, [(h["chunk_id"], h["score"]) for h in rag.search(q, 4)])
