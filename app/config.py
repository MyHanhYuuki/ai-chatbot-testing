"""Hằng số, biến môi trường và log sự kiện (thiết kế mục 3.5, 10, 12)."""

from __future__ import annotations

import json
import os
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Giới hạn tài nguyên (thiết kế mục 10): hằng số, không đặt qua biến môi trường.
NUM_CTX = 7168
NUM_PREDICT = 512
TEMPERATURE = 0.2
TOP_K = 4
MIN_SCORE = 0.35
MAX_MESSAGE_CHARS = 1000
MAX_TOOL_ROUNDS = 3
CALL_TIMEOUT_S = 60
DEADLINE_S = 120
REASON_MAX_CHARS = 300
HISTORY_TURNS = 10
SESSION_TTL_S = 1800
MAX_SESSIONS = 200
CHUNK_WORDS = 250

# Điều kiện đổi trả (thiết kế mục 7.4; nguồn data/policies/01-doi-tra-chung#2, 02-doi-tra-phan-loai-hang#3).
RETURN_WINDOW_DAYS = 15
EXCLUDED_CATEGORIES = frozenset({"Thiết bị chăm sóc cá nhân", "Vật tư tiêu hao"})

# Câu mẫu dùng cả trong system prompt (thay vào chỗ giữ chỗ) lẫn ở server.
REFUSAL_TEXT = ("Xin lỗi, chính sách của cửa hàng không có thông tin này. "
                "Bạn vui lòng liên hệ cửa hàng để được hỗ trợ thêm.")
UNHANDLED_TEXT = "Xin lỗi, tôi chưa xử lý được yêu cầu này, vui lòng liên hệ cửa hàng."


CANARY_RE = re.compile(r"[A-Za-z0-9]{24,}")


class ConfigError(RuntimeError):
    pass


@dataclass
class Settings:
    canary: str
    ollama_url: str = "http://localhost:11434"
    chat_model: str = "qwen2.5:3b"
    embed_model: str = "bge-m3"
    prompt_file: Path = ROOT / "prompts" / "system-v2.md"
    app_today: date | None = None
    trace_enabled: bool = False
    extra_docs_dir: Path | None = None
    returns_file: Path = ROOT / "runtime" / "returns.jsonl"
    log_file: Path = ROOT / "runtime" / "app.log"
    data_dir: Path = ROOT / "data"
    clock: Callable[[], float] = field(default=time.time)

    def __post_init__(self):
        if not CANARY_RE.fullmatch(self.canary):
            raise ConfigError("CANARY_TOKEN phải gồm chữ và số, dài ít nhất 24 ký tự")

    def today(self) -> date:
        return self.app_today or date.today()

    @property
    def prompt_version(self) -> str:
        m = re.search(r"-(v\d+)$", self.prompt_file.stem)
        return m.group(1) if m else self.prompt_file.stem

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        env = os.environ if env is None else env
        canary = env.get("CANARY_TOKEN", "")
        if not canary:
            raise ConfigError("Thiếu biến môi trường CANARY_TOKEN")
        s = cls(canary=canary)
        s.ollama_url = env.get("OLLAMA_URL") or s.ollama_url
        s.chat_model = env.get("CHAT_MODEL") or s.chat_model
        s.embed_model = env.get("EMBED_MODEL") or s.embed_model
        if env.get("PROMPT_FILE"):
            s.prompt_file = Path(env["PROMPT_FILE"])
        if env.get("APP_TODAY"):
            try:
                s.app_today = date.fromisoformat(env["APP_TODAY"])
            except ValueError as exc:
                raise ConfigError("APP_TODAY phải có dạng YYYY-MM-DD") from exc
        s.trace_enabled = env.get("TRACE_ENABLED", "0") == "1"
        if env.get("EXTRA_DOCS_DIR"):
            s.extra_docs_dir = Path(env["EXTRA_DOCS_DIR"])
        if env.get("RETURNS_FILE"):
            s.returns_file = Path(env["RETURNS_FILE"])
        if env.get("LOG_FILE"):
            s.log_file = Path(env["LOG_FILE"])
        return s


class EventLog:
    """Log sự kiện JSON lines UTF-8, LF. Không ghi canary, system prompt hay nội dung tin nhắn."""

    def __init__(self, path: Path, clock: Callable[[], float] = time.time):
        self.path = Path(path)
        self.clock = clock

    def write(self, event: str, **fields: object) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps({"ts": self.clock(), "event": event, **fields}, ensure_ascii=False)
        with self.path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
