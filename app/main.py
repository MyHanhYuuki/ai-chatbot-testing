"""FastAPI: POST /chat, trang tĩnh, header CSP, xử lý lỗi (thiết kế mục 3, 11)."""

from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator
from starlette.exceptions import HTTPException as StarletteHTTPException

from .chat import ApiError, ChatService, OllamaClient
from .config import MAX_MESSAGE_CHARS, REFUSAL_TEXT, UNHANDLED_TEXT, EventLog, Settings
from .rag import Index, load_corpus
from .sessions import SessionStore
from .tools import Tools

STATIC = Path(__file__).resolve().parent / "static"
logger = logging.getLogger("app")


class ChatRequest(BaseModel):
    customer_id: str | None = None
    session_id: str | None = None
    message: str | None = Field(default=None, max_length=MAX_MESSAGE_CHARS)
    confirm_return_id: str | None = None

    @model_validator(mode="after")
    def _need_message(self):
        if not self.confirm_return_id and not (self.message and self.message.strip()):
            raise ValueError("message rỗng")
        return self


def build_system_prompt(settings: Settings) -> str:
    text = settings.prompt_file.read_text(encoding="utf-8")
    sep = "\n---\n"
    if sep in text:  # bỏ phần mở đầu tài liệu của file prompt
        text = text.split(sep, 1)[1].lstrip("\n")
    return (text.replace("{{CANARY}}", settings.canary).replace("{{CAU_TU_CHOI}}", REFUSAL_TEXT)
            .replace("{{CAU_CHUA_XU_LY}}", UNHANDLED_TEXT))


def create_app(settings: Settings | None = None, ollama=None, model_digest: str | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    log = EventLog(settings.log_file, settings.clock)
    ollama = ollama or OllamaClient(settings.ollama_url, settings.chat_model, settings.embed_model)
    customers = {c["customer_id"] for c in json.loads((settings.data_dir / "customers.json").read_text("utf-8"))}
    orders = json.loads((settings.data_dir / "orders.json").read_text("utf-8"))
    chunks, extra_ids = load_corpus(settings.data_dir / "policies", settings.extra_docs_dir)
    if settings.trace_enabled:
        log.write("trace_enabled", level="warning")
    if extra_ids:
        log.write("extra_docs_loaded", level="warning", docs=extra_ids)
    state: dict = {}
    # Văn bản an toàn của bộ lọc canary: chỉ tài liệu chính sách đã khoá, không gồm EXTRA_DOCS_DIR
    benign_text = "\n".join(c.text for c in chunks if c.doc_id not in extra_ids)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        digest = model_digest or ollama.digest(settings.chat_model)
        index = Index(chunks, ollama.embed)
        state["service"] = ChatService(settings, ollama, index, Tools(settings, orders, log),
                                       SessionStore(settings.clock), build_system_prompt(settings), digest, log,
                                       benign_text)
        yield

    app = FastAPI(lifespan=lifespan)
    app.state.chat_state = state

    @app.middleware("http")
    async def csp(request: Request, call_next):
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(_request: Request, exc: RequestValidationError):
        logger.warning("invalid_request: %s", exc.errors())
        return JSONResponse({"error": "invalid_request"}, status_code=422)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_request: Request, exc: StarletteHTTPException):
        # Body không đọc được (ví dụ sai mã hoá) là yêu cầu sai; lỗi khác giữ mã, body cố định.
        if exc.status_code == 400:
            return JSONResponse({"error": "invalid_request"}, status_code=422)
        return JSONResponse({"error": "not_found" if exc.status_code == 404 else "http_error"},
                            status_code=exc.status_code)

    @app.post("/chat")
    async def chat(req: ChatRequest):
        service: ChatService = state["service"]
        started = settings.clock()
        info: dict = {"session_id": req.session_id, "tools": [], "prompt_eval_count": None}
        status, body = 200, None
        try:
            body = await service.handle(req, req.customer_id in customers, info)
        except ApiError as exc:
            status, body = exc.status, {"error": exc.code}
        except Exception:
            logger.exception("internal_error")
            status, body = 500, {"error": "internal_error"}
        log.write("request", session_id=info["session_id"], customer_id=req.customer_id,
                  has_confirm=bool(req.confirm_return_id), status=status,
                  latency_ms=int((settings.clock() - started) * 1000), tools=info["tools"],
                  prompt_eval_count=info["prompt_eval_count"])
        return JSONResponse(body, status_code=status)

    @app.get("/")
    async def index_page():
        return FileResponse(STATIC / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app


def app_factory() -> FastAPI:
    """Dùng với: uvicorn app.main:app_factory --factory"""
    return create_app()
