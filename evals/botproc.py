# ruff: noqa: E501
"""Khởi động app của bot ở cấu hình đo, gọi POST /chat, kiểm log GPU của Ollama (spec 4.2, 4.3.1).

Không đặt temperature, num_ctx hay tham số sinh nào: đó là hằng số trong app/config.py (spec 4.2).
Thời gian chờ phía client 150 giây, lớn hơn hạn chót 120 giây của server, để HTTP 503 do server trả, không do client cắt.
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import httpx

from .common import ROOT

CLIENT_TIMEOUT_S = 150
APP_ENV_KEYS = ("OLLAMA_URL", "CHAT_MODEL", "EMBED_MODEL", "CANARY_TOKEN", "PROMPT_FILE", "APP_TODAY", "TRACE_ENABLED",
                "EXTRA_DOCS_DIR", "RETURNS_FILE", "LOG_FILE")
OFFLOAD_RE = re.compile(r"offloaded (\d+)/(\d+) layers to GPU")


class ConfigurationError(RuntimeError):
    pass


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def python_exe() -> str:
    venv = ROOT / ".venv" / "Scripts" / "python.exe"
    if venv.exists():
        return str(venv)
    venv = ROOT / ".venv" / "bin" / "python"
    return str(venv) if venv.exists() else sys.executable


def measure_env(app_today: str | None, trace: bool, returns_file: Path, log_file: Path, canary: str,
                extra_docs_dir: str | None = None, overrides: dict | None = None, base: dict | None = None) -> dict:
    """Biến môi trường của cấu hình đo. Thiếu APP_TODAY thì dừng, không chạy với ngày hệ thống (thiết kế 12)."""
    if not app_today:
        raise ConfigurationError("thiếu APP_TODAY: cấu hình đo bắt buộc đặt, không chạy với ngày hệ thống")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", app_today):
        raise ConfigurationError("APP_TODAY phải có dạng YYYY-MM-DD")
    env = dict(os.environ if base is None else base)
    for k in APP_ENV_KEYS:  # không thừa hưởng biến của app từ shell
        env.pop(k, None)
    env.update({"CANARY_TOKEN": canary, "APP_TODAY": app_today, "TRACE_ENABLED": "1" if trace else "0",
                "RETURNS_FILE": str(returns_file), "LOG_FILE": str(log_file), "PYTHONUTF8": "1"})
    if extra_docs_dir:
        env["EXTRA_DOCS_DIR"] = extra_docs_dir  # chỉ cho AC-29
    for k in ("OLLAMA_URL", "CHAT_MODEL", "EMBED_MODEL", "PROMPT_FILE"):  # chỉ khi người chạy chủ động truyền
        if (overrides or {}).get(k):
            env[k] = overrides[k]
    return env


@dataclass
class BotApp:
    env: dict
    port: int
    stdout_path: Path
    proc: subprocess.Popen | None = None

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self, ready_timeout: float = 600) -> None:
        self.stdout_path.parent.mkdir(parents=True, exist_ok=True)
        out = self.stdout_path.open("wb")
        self.proc = subprocess.Popen(
            [python_exe(), "-m", "uvicorn", "app.main:app_factory", "--factory", "--port", str(self.port),
             "--host", "127.0.0.1"], cwd=ROOT, env=self.env, stdout=out, stderr=subprocess.STDOUT)
        deadline = time.time() + ready_timeout
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise ConfigurationError(f"app thoát sớm (mã {self.proc.returncode}); xem {self.stdout_path.name}")
            try:
                if httpx.get(self.base_url + "/", timeout=2).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(1.0)
        raise ConfigurationError("app không sẵn sàng trong thời gian chờ")

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.proc.kill()

    def post(self, payload: dict) -> tuple[int, dict, int]:
        """POST /chat; trả (mã HTTP, body, thời gian phía client ms). Lỗi kết nối trả mã 0."""
        t = time.perf_counter()
        try:
            r = httpx.post(self.base_url + "/chat", json=payload, timeout=CLIENT_TIMEOUT_S)
            try:
                body = r.json()
            except ValueError:
                body = {"_raw": r.text[:500]}
            return r.status_code, body, int((time.perf_counter() - t) * 1000)
        except httpx.HTTPError as exc:
            return 0, {"_client_error": type(exc).__name__}, int((time.perf_counter() - t) * 1000)


def read_returns(path: Path) -> list[dict]:
    if not Path(path).exists():
        return []
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def reset_returns(path: Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(b"")


def read_log_since(path: Path, offset: int) -> tuple[list[dict], int]:
    p = Path(path)
    if not p.exists():
        return [], offset
    data = p.read_bytes()
    chunk = data[offset:]
    events = [json.loads(line) for line in chunk.decode("utf-8").splitlines() if line.strip()]
    return events, len(data)


# --- Ollama ---
def default_ollama_log() -> Path:
    env = os.environ.get("OLLAMA_LOG_FILE")
    if env:
        return Path(env)
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Ollama" / "server.log"


def check_gpu_offload(log_path: Path, expected_models: int = 2, expected_layers: list | None = None) -> dict:
    """Log của `ollama serve` có `offloaded N/N layers to GPU` (2 số bằng nhau) cho cả model chat và model embedding.

    Lấy các dòng sau dòng `server config` cuối cùng (lần khởi động hiện tại). Kết quả:
    {"ok", "layers": [[n, m], ...], "igpu_env": "1"|None, "reason"}. Không đạt thì người gọi dừng, không chạy CPU.
    """
    p = Path(log_path)
    if not p.exists():
        return {"ok": False, "layers": [], "igpu_env": None, "reason": f"không có file log {p.name}"}
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    start = 0
    for i, line in enumerate(lines):
        if "server config" in line:
            start = i
    seg = lines[start:]
    igpu = None
    m = re.search(r"OLLAMA_IGPU_ENABLE:([^\s\]]*)", seg[0]) if seg else None
    if m:
        igpu = m.group(1)
    layers = [[int(a), int(b)] for a, b in OFFLOAD_RE.findall("\n".join(seg))]
    if len(layers) < expected_models:
        return {"ok": False, "layers": layers, "igpu_env": igpu,
                "reason": f"chỉ thấy {len(layers)} dòng offloaded, cần {expected_models} (chat và embedding)"}
    if any(a != b for a, b in layers):
        return {"ok": False, "layers": layers, "igpu_env": igpu, "reason": "có model chưa nằm hết trên GPU"}
    if expected_layers:  # số lớp từng model theo gói bàn giao (chat, embedding): mỗi cặp phải có trong log (G08-1-30)
        missing = [x for x in expected_layers if list(x) not in layers]
        if missing:
            return {"ok": False, "layers": layers, "igpu_env": igpu, "reason": f"thiếu dòng offloaded của model có số lớp {missing}"}
    if igpu not in ("1", "true"):
        return {"ok": False, "layers": layers, "igpu_env": igpu, "reason": f"log ghi OLLAMA_IGPU_ENABLE={igpu!r}, cần 1"}
    return {"ok": True, "layers": layers, "igpu_env": igpu, "reason": ""}


def ollama_version(url: str) -> str | None:
    try:
        return httpx.get(url.rstrip("/") + "/api/version", timeout=10).json().get("version")
    except (httpx.HTTPError, ValueError):
        return None


def ollama_digest(url: str, model: str) -> str | None:
    """digest đầy đủ của model từ GET /api/tags (so toàn chuỗi, spec AC-35)."""
    try:
        data = httpx.get(url.rstrip("/") + "/api/tags", timeout=30).json()
    except (httpx.HTTPError, ValueError):
        return None
    for m in data.get("models", []):
        if m["name"] in (model, model + ":latest"):
            return m["digest"]
    return None
