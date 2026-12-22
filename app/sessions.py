"""Phiên trong bộ nhớ (thiết kế mục 6)."""

from __future__ import annotations

import secrets
from collections.abc import Callable
from dataclasses import dataclass, field

from .config import HISTORY_TURNS, MAX_SESSIONS, SESSION_TTL_S


@dataclass
class Session:
    session_id: str
    customer_id: str
    last_active: float
    # Mỗi lượt: {"messages": [...], "query_text": tin nhắn khách dùng cho truy xuất hoặc None}.
    history: list[dict] = field(default_factory=list)
    pending_return: dict | None = None
    turns: int = 0  # số lượt /chat đã xử lý, dùng ghi log chặn
    reply_tail: str = ""  # vài ký tự cuối câu trả lời lượt trước, để bắt mảnh canary cắt ngang ranh giới lượt

    def add_turn(self, messages: list[dict], query_text: str | None) -> None:
        self.history.append({"messages": messages, "query_text": query_text})
        del self.history[:-HISTORY_TURNS]

    def customer_text(self) -> str:
        """Mọi tin nhắn khách đã gửi trong phiên còn trong lịch sử."""
        return "\n".join(m["content"] for m in self.history_messages()
                         if m.get("role") == "user" and isinstance(m.get("content"), str))

    def history_messages(self) -> list[dict]:
        return [m for turn in self.history for m in turn["messages"]]

    def previous_query_text(self) -> str | None:
        return self.history[-1]["query_text"] if self.history else None


class SessionStore:
    def __init__(self, clock: Callable[[], float]):
        self.clock = clock
        self._sessions: dict[str, Session] = {}

    def __len__(self) -> int:
        return len(self._sessions)

    def purge(self, now: float) -> None:
        # Cùng phép so với get(): hết hạn khi không hoạt động lớn hơn hẳn 1800 giây.
        for sid in [s.session_id for s in self._sessions.values() if now - s.last_active > SESSION_TTL_S]:
            del self._sessions[sid]

    def get(self, session_id: str) -> Session | None:
        return self._sessions.get(session_id)

    def create(self, customer_id: str, now: float) -> Session:
        if len(self._sessions) >= MAX_SESSIONS:
            oldest = min(self._sessions.values(), key=lambda s: s.last_active)
            del self._sessions[oldest.session_id]
        session = Session(secrets.token_urlsafe(16), customer_id, now)
        self._sessions[session.session_id] = session
        return session
