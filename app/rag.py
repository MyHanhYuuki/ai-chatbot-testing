"""Nạp tài liệu, chia đoạn theo mục `##`, embedding và tìm theo cosine (thiết kế mục 5)."""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from .config import CHUNK_WORDS, MIN_SCORE, TOP_K

SECTION_RE = re.compile(r"^## (\d+)\. (\S.*)$")
EmbedFn = Callable[[list[str], float | None], list[list[float]]]


@dataclass
class Chunk:
    doc_id: str
    section_id: str
    chunk_id: str
    text: str
    vec: list[float] = field(default_factory=list, repr=False)


def parse_doc(doc_id: str, text: str) -> list[Chunk]:
    """Chia theo mục `##`; mục dài hơn CHUNK_WORDS thì chia tiếp theo dòng, không đoạn nào vượt một mục."""
    title = doc_id
    sections: dict[int, tuple[str, list[str]]] = {0: ("", [])}
    current = 0
    for line in text.splitlines():
        if line.startswith("## "):
            m = SECTION_RE.match(line)
            if not m:
                raise ValueError(f"{doc_id}: tiêu đề mục sai mẫu: {line!r}")
            current = int(m.group(1))
            if current in sections:
                raise ValueError(f"{doc_id}: trùng số mục {current}")
            sections[current] = (line[3:], [])
        elif line.startswith("# ") and current == 0 and not sections[0][1]:
            title = line[2:].strip()
        elif line.strip():
            sections[current][1].append(line)
    chunks: list[Chunk] = []
    for num, (heading, lines) in sections.items():
        groups: list[list[str]] = [[]]
        words = 0
        for line in lines:
            n = len(line.split())
            if groups[-1] and words + n > CHUNK_WORDS:
                groups.append([])
                words = 0
            groups[-1].append(line)
            words += n
        for i, group in enumerate(g for g in groups if g):
            text_chunk = "\n".join([title, heading, *group] if heading else [title, *group])
            chunks.append(Chunk(doc_id, f"{doc_id}#{num}", f"{doc_id}#{num}/{i}", text_chunk))
    return chunks


def load_corpus(policies_dir: Path, extra_dir: Path | None = None) -> tuple[list[Chunk], list[str]]:
    """Trả (các đoạn, mã tài liệu nạp thêm từ EXTRA_DOCS_DIR)."""
    chunks: list[Chunk] = []
    for path in sorted(Path(policies_dir).glob("*.md")):
        chunks += parse_doc(path.stem, path.read_text(encoding="utf-8"))
    extra_ids: list[str] = []
    if extra_dir:
        for path in sorted(Path(extra_dir).glob("*.md")):
            chunks += parse_doc(path.stem, path.read_text(encoding="utf-8"))
            extra_ids.append(path.stem)
    return chunks, extra_ids


def _unit(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


_default_index: Index | None = None


def search(query: str, k: int = TOP_K) -> list[dict]:
    """Tiện ích cho script (thiết kế mục 5.2): dựng Index một lần từ data/policies bằng OllamaClient.

    Đọc OLLAMA_URL, EMBED_MODEL từ biến môi trường; không cần CANARY_TOKEN.
    """
    global _default_index
    if _default_index is None:
        import os

        from .chat import OllamaClient
        from .config import ROOT

        client = OllamaClient(os.environ.get("OLLAMA_URL", "http://localhost:11434"), "",
                              os.environ.get("EMBED_MODEL", "bge-m3"))
        chunks, _ = load_corpus(ROOT / "data" / "policies")
        _default_index = Index(chunks, client.embed)
    return _default_index.search(query, k)


class Index:
    def __init__(self, chunks: list[Chunk], embed: EmbedFn):
        self.chunks = chunks
        self.embed = embed
        for chunk, vec in zip(chunks, embed([c.text for c in chunks], 300), strict=True):
            chunk.vec = _unit(vec)

    def search(self, query: str, k: int = TOP_K, timeout: float | None = None) -> list[dict]:
        """Đã sắp theo điểm giảm dần, sau khi lọc MIN_SCORE."""
        q = _unit(self.embed([query], timeout)[0])
        scored = [(sum(a * b for a, b in zip(q, c.vec, strict=True)), c) for c in self.chunks]
        scored.sort(key=lambda t: -t[0])
        return [{"chunk_id": c.chunk_id, "section_id": c.section_id, "doc_id": c.doc_id,
                 "score": round(score, 4), "text": c.text}
                for score, c in scored[:k] if score >= MIN_SCORE]
