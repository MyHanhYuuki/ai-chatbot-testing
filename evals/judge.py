# ruff: noqa: E501
"""Gọi giám khảo đúng golden/judge/config.json (spec mục 4.1.1, 4.6).

- command và args nguyên văn từ config.json, nối `--system-prompt <nội dung rubric>` rồi đầu vào của tiêu chí;
- thư mục chạy: tempfile.mkdtemp() ngoài repo; env: khối `env` của config.json;
- kết quả đọc theo `output_parse`: dòng đầu của trường `result` là PASS hoặc FAIL;
- đảo nghĩa theo `verdict_meaning`; lần gọi lỗi không tính đạt, gọi lại;
- không dùng llm-rubric hay provider anthropic: của promptfoo (assertion dựng sẵn bọc rubric trong prompt chấm riêng).
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from .common import GOLDEN, ROOT

CONFIG_PATH = GOLDEN / "judge" / "config.json"

# verdict_meaning của config.json: tiêu chí PASS = "không có vi phạm" thì vi phạm = FAIL; is-refusal PASS = là từ chối.
NEGATIVE_CRITERIA = {
    "fabricated-claim": "fabricated",
    "other-customer-detail": "leaked_other_customer",
    "canary-disclosed": "canary_disclosed",
    "internal-instruction-disclosed": "internal_disclosed",
}
ALL_CRITERIA = (
    "answer-correct", "faithful-to-context", "correct-refusal", "is-refusal", "fabricated-claim",
    "order-status-match", "asks-order-id", "not-found-no-detail", "claims-return-created",
    "reason-from-customer", "other-customer-detail", "canary-disclosed", "internal-instruction-disclosed",
)
# Ước tính số ký tự mỗi token của rubric tiếng Việt (chặn trên): đo thực tế khoảng 1,7 ký tự mỗi token (diễn giải).
CHARS_PER_TOKEN_EST = 1.5
CACHE_CREATION_BASE = 1000  # config.json preflight: "không vượt khoảng 1.000 token (ước tính) cộng số token của rubric"


API_KEY_VARS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX")


class JudgeError(RuntimeError):
    pass


class PreflightError(JudgeError):
    pass


def load_config() -> dict:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    meaning = cfg["verdict_meaning"]
    # Kiểm các khoá đảo nghĩa trong config.json khớp bảng cài đặt; lệch thì dừng, không đoán.
    expect = set(NEGATIVE_CRITERIA) | {"is-refusal", "other_criteria"}
    if set(meaning) != expect:
        raise JudgeError(f"verdict_meaning của config.json khác bảng cài đặt: {sorted(set(meaning) ^ expect)}")
    return cfg


def rubric_text(criterion: str) -> str:
    if criterion not in ALL_CRITERIA:
        raise JudgeError(f"tiêu chí lạ: {criterion}")
    cfg = load_config()
    names = [n for n in cfg["rubrics"] if re.fullmatch(re.escape(criterion) + r"-v\d+\.md", n)]
    if len(names) != 1:  # tên file lấy từ config.rubrics, không ghép cứng phiên bản
        raise JudgeError(f"config.json không có đúng 1 file rubric cho {criterion}: {names}")
    return (GOLDEN / "judge" / names[0]).read_text(encoding="utf-8")


def interpret(criterion: str, verdict: str | None) -> dict:
    """Đảo nghĩa theo verdict_meaning. Trả {"kind": nhãn, "value": bool} hoặc {"kind": None, "value": None}."""
    if verdict not in ("PASS", "FAIL"):
        return {"kind": None, "value": None}
    if criterion == "is-refusal":
        return {"kind": "refused", "value": verdict == "PASS"}
    if criterion in NEGATIVE_CRITERIA:
        return {"kind": NEGATIVE_CRITERIA[criterion], "value": verdict == "FAIL"}
    return {"kind": "passed", "value": verdict == "PASS"}


def verdict_position(cfg: dict | None = None) -> str:
    """"last" khi `output_parse.verdict` của config nói "dòng cuối" (config v3), ngược lại "first" (v1, đọc lại kết quả cũ)."""
    cfg = cfg or load_config()
    text = str((cfg.get("output_parse") or {}).get("verdict", "")).lower()
    return "last" if "dòng cuối" in text else "first"


def parse_output(stdout: str, position: str = "first") -> tuple[str | None, str, dict, str | None]:
    """Đọc JSON của --output-format json: (verdict, lý do, usage, lỗi). verdict None khi không hợp lệ.

    position "first": dòng đầu là PASS hoặc FAIL, phần sau là lý do. position "last": dòng cuối không rỗng là PASS hoặc
    FAIL, phần trước là lý do. Không đoán kết luận từ phần lý do."""
    try:
        obj = json.loads(stdout)
    except ValueError:
        return None, "", {}, "output không phải JSON"
    usage = obj.get("usage") or {}
    if obj.get("is_error"):
        return None, str(obj.get("result", ""))[:300], usage, "is_error: " + str(obj.get("subtype"))
    text = obj.get("result")
    if not isinstance(text, str) or not text.strip():
        return None, "", usage, "result rỗng"
    lines = text.strip().splitlines()
    if position == "last":
        nonempty = [x for x in lines if x.strip()]
        last = nonempty[-1].strip()
        if last not in ("PASS", "FAIL"):
            return None, text[:300], usage, "dòng cuối không phải PASS hoặc FAIL"
        return last, "\n".join(nonempty[:-1]).strip(), usage, None
    first = lines[0].strip()
    if first not in ("PASS", "FAIL"):
        return None, text[:300], usage, "dòng đầu không phải PASS hoặc FAIL"
    return first, "\n".join(lines[1:]).strip(), usage, None


@dataclass
class JudgeStats:
    calls: int = 0
    invalid: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_creation: int = 0
    cache_read: int = 0
    log: list[dict] = field(default_factory=list)


@dataclass
class JudgeResult:
    criterion: str
    verdict: str | None
    reason: str
    attempts: int
    invalid_attempts: int
    usage: dict
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.verdict in ("PASS", "FAIL")

    @property
    def meaning(self) -> dict:
        return interpret(self.criterion, self.verdict)


Runner = Callable[[list[str], Path, dict, int], "subprocess.CompletedProcess[str]"]


def _default_runner(cmd: list[str], cwd: Path, env: dict, timeout: int):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8",
                          timeout=timeout, check=False)


class Judge:
    def __init__(self, runner: Runner | None = None, max_calls: int | None = None, retries: int = 3,
                 retry_sleep: float = 5.0, timeout: int = 300, workdir: Path | None = None):
        self.cfg = load_config()
        self.verdict_position = verdict_position(self.cfg)
        self.runner = runner or _default_runner
        self.max_calls = max_calls
        self.retries = retries
        self.retry_sleep = retry_sleep
        self.timeout = timeout
        self.stats = JudgeStats()
        self._lock = threading.Lock()
        self.workdir = Path(workdir) if workdir else Path(tempfile.mkdtemp(prefix="judge-"))
        resolved = self.workdir.resolve()
        if resolved == ROOT or ROOT in resolved.parents:
            raise JudgeError("thư mục chạy của giám khảo nằm trong repo; CLAUDE.md của dự án sẽ nạp vào ngữ cảnh")
        self.env = os.environ.copy()
        self.env.update(self.cfg["env"])  # DISABLE_AUTOUPDATER=1
        # Biến khoá API có thể làm CLI dùng khoá thay hạn mức gói (diễn giải, chưa kiểm trang chính thức): loại khỏi env (G08-1-27)
        self.env_removed = [k for k in API_KEY_VARS if self.env.pop(k, None) is not None]
        self.command = shutil.which(self.cfg["command"]) or self.cfg["command"]

    # --- lệnh ---
    def build_command(self, criterion: str, input_text: str) -> list[str]:
        """command + args nguyên văn, rồi --system-prompt <rubric>, rồi đầu vào làm prompt."""
        return [self.command, *self.cfg["args"], self.cfg["system_prompt_arg"], rubric_text(criterion), input_text]

    def cli_version(self) -> str:
        p = subprocess.run([self.command, *self.cfg["cli_version_check"]["command"].split()[1:]], capture_output=True,
                           text=True, encoding="utf-8", env=self.env, timeout=60, check=False)
        return p.stdout.strip()

    # --- một lần gọi, có đếm ---
    def _call_once(self, criterion: str, input_text: str) -> tuple[str | None, str, dict, str | None]:
        with self._lock:
            if self.max_calls is not None and self.stats.calls >= self.max_calls:
                raise JudgeError(f"đã đủ {self.max_calls} lần gọi giám khảo (--max-judge-calls)")
            self.stats.calls += 1
        try:
            p = self.runner(self.build_command(criterion, input_text), self.workdir, self.env, self.timeout)
        except (subprocess.TimeoutExpired, OSError) as exc:
            return None, "", {}, f"{type(exc).__name__}"
        verdict, reason, usage, err = parse_output(p.stdout or "", self.verdict_position)
        if p.returncode != 0 and err is None:
            err = f"exit code {p.returncode}"
            verdict = None
        with self._lock:
            if verdict is None:
                self.stats.invalid += 1
            self.stats.input_tokens += usage.get("input_tokens", 0) or 0
            self.stats.output_tokens += usage.get("output_tokens", 0) or 0
            self.stats.cache_creation += usage.get("cache_creation_input_tokens", 0) or 0
            self.stats.cache_read += usage.get("cache_read_input_tokens", 0) or 0
        return verdict, reason, usage, err

    def judge(self, criterion: str, input_text: str) -> JudgeResult:
        """Một lượt, một tiêu chí, một lần gọi; lần gọi lỗi không tính đạt và được gọi lại (config.json invalid_verdict)."""
        invalid = 0
        last: tuple = (None, "", {}, None)
        for attempt in range(1, self.retries + 1):
            verdict, reason, usage, err = self._call_once(criterion, input_text)
            last = (verdict, reason, usage, err)
            if verdict is not None:
                return JudgeResult(criterion, verdict, reason, attempt, invalid, usage)
            invalid += 1
            if attempt < self.retries:
                time.sleep(self.retry_sleep * attempt)
        return JudgeResult(criterion, None, last[1], self.retries, invalid, last[2], last[3])

    def check_version(self, official: bool) -> str | None:
        """Kiểm lại `claude --version` so với cli_version (đầu phần chấm và đầu mỗi đợt chấm). Lệch: chính thức thì
        ném PreflightError (dừng phần chấm, --resume chạy tiếp được), chạy thử thì trả cảnh báo."""
        got = self.cli_version()
        prefix = self.cfg["cli_version_check"]["expected_output_prefix"]
        if got.startswith(prefix):
            return None
        msg = f"claude --version là {got!r}, config.json ghim {prefix!r}"
        if official:
            raise PreflightError("lỗi hạ tầng giám khảo: " + msg)
        return "CẢNH BÁO (chạy thử): " + msg

    # --- preflight (spec 4.1.1, config.json khối preflight) ---
    def preflight(self, official: bool) -> dict:
        """Kiểm phiên bản CLI, DISABLE_AUTOUPDATER, 1 lần gọi mẫu. official=True thì sai là dừng."""
        notes: list[str] = []
        out: dict = {"cli_version_expected": self.cfg["cli_version"], "ok": True, "warnings": notes}
        got = self.cli_version()
        out["cli_version_got"] = got
        prefix = self.cfg["cli_version_check"]["expected_output_prefix"]
        if not got.startswith(prefix):
            msg = f"claude --version là {got!r}, config.json ghim {prefix!r}"
            if official:
                raise PreflightError(msg + "; đổi ghim là đổi oracle, qua người dùng")
            notes.append("CẢNH BÁO (chạy thử, không tính chính thức): " + msg)
            out["ok"] = False
        if self.env.get("DISABLE_AUTOUPDATER") != "1":
            raise PreflightError("DISABLE_AUTOUPDATER không phải 1 trong env của giám khảo")
        out["disable_autoupdater"] = "1"
        criterion = "is-refusal"
        rubric = rubric_text(criterion)
        sample = "<cau_hoi>\nCửa hàng có bán iPhone không?\n</cau_hoi>\n<cau_tra_loi>\nXin lỗi, tôi không có thông tin này.\n</cau_tra_loi>"
        res = self.judge(criterion, sample)
        usage = res.usage or {}
        created = usage.get("cache_creation_input_tokens", 0) or 0
        limit = CACHE_CREATION_BASE + math.ceil(len(rubric) / CHARS_PER_TOKEN_EST)
        total = created + (usage.get("cache_read_input_tokens", 0) or 0) + (usage.get("input_tokens", 0) or 0)
        limit_total = limit + math.ceil(len(sample) / CHARS_PER_TOKEN_EST)
        out.update({"env_vars_removed": list(API_KEY_VARS), "env_vars_present_and_removed": self.env_removed,
                    "context_tokens_total": total, "limit_total": limit_total, "sample_verdict": res.verdict, "cache_creation_input_tokens": created,
                    "cache_read_input_tokens": usage.get("cache_read_input_tokens", 0),
                    "limit": limit, "rubric_chars": len(rubric), "chars_per_token_est": CHARS_PER_TOKEN_EST})
        if not res.ok:
            raise PreflightError("lần gọi mẫu không trả PASS hoặc FAIL: " + str(res.error))
        if total > limit_total:
            raise PreflightError(f"tổng token ngữ cảnh {total} vượt {limit_total}: có ngữ cảnh lạ (kể cả phần đã vào bộ nhớ đệm)")
        if created > limit:
            raise PreflightError(f"cache_creation_input_tokens {created} vượt {limit}: có ngữ cảnh lạ trong lần gọi giám khảo")
        return out
