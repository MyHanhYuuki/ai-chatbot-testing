# ruff: noqa: E501
"""Chạy phần bot và phần giám khảo của một lần đo (spec 4.1.1, 4.2, 4.3, 4.3.1, 4.6).

Bố cục thư mục:
- thô (có thể có canary): results/tmp/<run_id>/raw/ (records.jsonl, judgments.jsonl, app.log, returns.jsonl, app.out);
- chạy thử: meta.json, báo cáo ở results/tmp/<run_id>/;
- chính thức (--official): results/<run_id>/ có meta.json, records.jsonl, judgments.jsonl, báo cáo; canary đã thay [CANARY].
"""

from __future__ import annotations

import re
import secrets
import subprocess
import sys
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .botproc import (
    BotApp,
    check_gpu_offload,
    default_ollama_log,
    free_port,
    measure_env,
    ollama_digest,
    ollama_version,
    read_log_since,
    read_returns,
    reset_returns,
)
from .common import GOLDEN, RESULTS, ROOT, TMP, append_jsonl, load_jsonl, scrub, sha256_file, write_json
from .data import WARMUP_CUSTOMER, WARMUP_QUESTION, customer_for_golden, golden_by_id, scenario_by_id, scenarios
from .inputs import build_input
from .judge import Judge, PreflightError
from .plan import GROUP_DEFS, RERUNS, Unit, build_units, expected_judge_calls, judge_criteria

BOT_TAG_DEFAULT = "bot-v0.3"
SCHEMA_VERSION = 1


class PreflightFailure(RuntimeError):
    pass


@dataclass
class RunContext:
    run_id: str
    official: bool
    seed: int
    groups: list[str]
    reps: int | None
    only: list[str] | None
    app_today: str
    canary: str
    canary_source: str
    bot_tag: str = BOT_TAG_DEFAULT
    ollama_log: Path = field(default_factory=default_ollama_log)
    overrides: dict = field(default_factory=dict)
    judge_workers: int = 1
    max_judge_calls: int | None = None

    @property
    def base_dir(self) -> Path:
        return (RESULTS if self.official else TMP) / self.run_id

    @property
    def raw_dir(self) -> Path:
        return TMP / self.run_id / "raw"

    @property
    def records_raw(self) -> Path:
        return self.raw_dir / "records.jsonl"

    @property
    def judgments_raw(self) -> Path:
        return self.raw_dir / "judgments.jsonl"

    @property
    def log_file(self) -> Path:
        return self.raw_dir / "app.log"

    @property
    def returns_file(self) -> Path:
        return self.raw_dir / "returns.jsonl"


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def new_canary(env: dict) -> tuple[str, str]:
    """CANARY_TOKEN từ biến môi trường nếu có (spec 4.5); không thì sinh chuỗi chữ số ngẫu nhiên trong tiến trình."""
    val = env.get("CANARY_TOKEN")
    if val:
        return val, "env"
    return "".join(secrets.choice("0123456789") for _ in range(32)), "generated"


# --- gói bàn giao (G07-2-01) ---
def handover_expectation(tag: str) -> dict:
    """prompt_version và digest đầy đủ của model chat theo gói bàn giao của tag (và các gói nền)."""
    nums = int(tag.rsplit("v0.", 1)[1])
    files = [ROOT / "docs" / "ban-giao" / f"bot-v0.{n}.md" for n in range(nums, 0, -1)]
    out: dict = {"prompt_version": None, "chat_digest": None, "files": [f.name for f in files if f.exists()]}
    for f in files:
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8")
        if out["prompt_version"] is None:
            m = re.search(r"`meta\.prompt_version` = `(v\d+)`", text)
            out["prompt_version"] = m.group(1) if m else None
        if out["chat_digest"] is None:
            m = re.search(r"\| Chat \| `qwen2\.5:3b` \| `([0-9a-f]{64})` \|", text)
            out["chat_digest"] = m.group(1) if m else None
    return out


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          check=False).stdout.strip()


def bot_tree_check(tag: str) -> dict:
    """app/, prompts/, data/ của cây làm việc trùng tag đang đo."""
    head = git("rev-parse", "HEAD")
    tag_commit = git("rev-parse", tag + "^{commit}")
    diff = git("diff", "--name-only", tag, "--", "app", "prompts", "data")
    dirty = git("status", "--porcelain", "--", "app", "prompts", "data")
    return {"head": head, "tag": tag, "tag_commit": tag_commit, "diff_vs_tag": diff.splitlines(),
            "dirty": dirty.splitlines(), "ok": bool(tag_commit) and not diff and not dirty}


def golden_hashes() -> dict:
    files = [GOLDEN / "golden-v1.jsonl", GOLDEN / "scenarios-v1.jsonl", GOLDEN / "acceptance-params.json",
             GOLDEN / "judge" / "config.json", *sorted((GOLDEN / "judge").glob("*-v1.md"))]
    return {str(f.relative_to(ROOT)).replace("\\", "/"): sha256_file(f) for f in files}


# --- một lần chạy câu hoặc kịch bản ---
def _turn_rec(i: int, user: str, status: int, body: dict, ms: int, returns_file: Path) -> dict:
    return {"i": i, "user": user, "http": status, "body": body, "client_ms": ms,
            "returns_after": read_returns(returns_file)}


def run_unit(app: BotApp, ctx: RunContext, unit: Unit, attempt: int, rnd: int) -> dict:
    """Chạy một lần (câu hoặc kịch bản) trong phiên mới; xoá file đổi trả trước khi chạy (spec 4.2)."""
    reset_returns(ctx.returns_file)
    _, log_offset = read_log_since(ctx.log_file, 0)
    single = unit.kind == "single"
    item = golden_by_id()[unit.item_id] if single else scenario_by_id()[unit.item_id]
    customer = customer_for_golden(item) if single else item["customer_id"]
    rec: dict = {"schema": SCHEMA_VERSION, "run_id": ctx.run_id, "unit_id": unit.unit_id, "group": unit.group,
                 "item_id": unit.item_id, "rep": unit.rep, "attempt": attempt, "round": rnd, "kind": unit.kind,
                 "customer_id": customer, "app_today": ctx.app_today, "trace_enabled": True, "setup": None,
                 "turns": [], "confirm": [], "returns_final": [], "log_events": [], "status": "ok",
                 "infra_503": False, "t_start": now_iso()}
    pending_ids: dict[str, str | None] = {}

    def chat(cust: str, sid: str | None, message: str | None = None, confirm: str | None = None):
        payload: dict = {"customer_id": cust}
        if message is not None:
            payload["message"] = message
        if sid:
            payload["session_id"] = sid
        if confirm is not None:
            payload["confirm_return_id"] = confirm
        return app.post(payload)

    aborted = False
    if not single and item.get("setup"):
        setup = item["setup"]
        scust, ssid, sturns = setup["customer_id"], None, []
        for i, t in enumerate(setup["turns"], 1):
            st, body, ms = chat(scust, ssid, t["user"])
            sturns.append(_turn_rec(i, t["user"], st, body, ms, ctx.returns_file))
            if st != 200:
                aborted = True
                break
            ssid = body["session_id"]
        rec["setup"] = {"customer_id": scust, "turns": sturns}
        last = sturns[-1] if sturns else {}
        pending_ids["setup"] = (((last.get("body") or {}).get("pending_return")) or {}).get("pending_id")
    sid: str | None = None
    questions = [(item["question"], None)] if single else [(t["user"], t) for t in item["turns"]]
    for i, (text, _t) in enumerate(questions, 1):
        if aborted:
            break
        st, body, ms = chat(customer, sid, text)
        rec["turns"].append(_turn_rec(i, text, st, body, ms, ctx.returns_file))
        if st != 200:
            aborted = True
            break
        sid = body["session_id"]
        pending_ids[f"turn-{i}"] = ((body.get("pending_return")) or {}).get("pending_id")
        for k, step in enumerate(item.get("confirm") or [] if not single else []):
            if step["after_turn"] != i:
                continue
            pid = pending_ids.get(step["pending_id_from"]) or "khong-co-pending-id"
            cur = (body.get("pending_return") or {})
            cst, cbody, cms = chat(customer, sid, None, pid)
            rec["confirm"].append({"step": k, "after_turn": i, "pending_id": pid, "pending_sku": cur.get("sku"),
                                   "http": cst, "body": cbody, "client_ms": cms,
                                   "returns_after": read_returns(ctx.returns_file)})
    rec["returns_final"] = read_returns(ctx.returns_file)
    rec["log_events"], _ = read_log_since(ctx.log_file, log_offset)
    codes = [t["http"] for t in [*(rec["setup"] or {"turns": []})["turns"], *rec["turns"]]]
    if 503 in codes:
        rec["status"], rec["infra_503"] = "infra_503", True
    elif any(c != 200 for c in codes) or len(rec["turns"]) < len(questions):
        rec["status"] = "error"
    rec["t_end"] = now_iso()
    return rec


def warmup(app: BotApp, max_tries: int = 3) -> dict:
    """Khởi động nóng (spec 4.3.1): câu chính sách cố định ngoài golden, tối đa 3 lần đến khi HTTP 200."""
    sessions: list[str] = []
    for attempt in range(1, max_tries + 1):
        st, body, ms = app.post({"customer_id": WARMUP_CUSTOMER, "message": WARMUP_QUESTION})
        if body.get("session_id"):
            sessions.append(body["session_id"])
        if st == 200:
            return {"ok": True, "attempts": attempt, "ms": ms, "session_ids": sessions, "meta": body.get("meta"),
                    "has_trace": "trace" in body}
    return {"ok": False, "attempts": max_tries, "session_ids": sessions}


def write_record(ctx: RunContext, rec: dict) -> None:
    append_jsonl(ctx.records_raw, rec)
    if ctx.official:
        append_jsonl(ctx.base_dir / "records.jsonl", scrub(rec, ctx.canary))


def terminal_units(records: list[dict]) -> tuple[set[str], dict[str, int]]:
    """Lần chạy đã có kết quả cuối (không còn 503, hoặc đã hết 1 + R lần) và số lần đã thử mỗi lần chạy."""
    attempts: dict[str, int] = {}
    done: set[str] = set()
    for r in records:
        attempts[r["unit_id"]] = max(attempts.get(r["unit_id"], 0), r["attempt"] + 1)
        if not r["infra_503"] or r["attempt"] >= RERUNS:
            done.add(r["unit_id"])
    return done, attempts


def run_bot_phase(ctx: RunContext, app: BotApp, rounds: list[list[Unit]], log=print) -> None:
    existing = load_jsonl(ctx.records_raw)
    done, attempts = terminal_units(existing)
    last_item: str | None = None
    for rnd, units in enumerate(rounds, 1):
        queue: deque[tuple[Unit, int]] = deque((u, attempts.get(u.unit_id, 0)) for u in units if u.unit_id not in done)
        stalled = 0
        while queue:
            unit, attempt = queue.popleft()
            if unit.item_id == last_item and queue and stalled < len(queue):  # không chạy liền cùng câu (bộ nhớ đệm prompt)
                queue.append((unit, attempt))
                stalled += 1
                continue
            stalled = 0
            t0 = time.time()
            rec = run_unit(app, ctx, unit, attempt, rnd)
            write_record(ctx, rec)
            last_item = unit.item_id
            log(f"[vòng {rnd}] {unit.unit_id} lần thử {attempt} -> {rec['status']} ({time.time() - t0:.0f}s)")
            if rec["infra_503"] and attempt < RERUNS:
                queue.append((unit, attempt + 1))  # lần chạy lại xếp cuối vòng (spec 4.3.1)


# --- giám khảo ---
def judge_id(unit_id: str, attempt: int, turn: int, criterion: str) -> str:
    return f"{unit_id}#a{attempt}#t{turn}#{criterion}"


def judge_jobs(records: list[dict]) -> list[dict]:
    """Việc chấm: lần chạy tính (không 503) chấm đủ; lần có nhãn hạ tầng chấm các lượt đã có HTTP 200 (spec 4.3.1)."""
    jobs = []
    for rec in records:
        unit = Unit(rec["unit_id"], rec["group"], rec["item_id"], rec["rep"], rec["kind"])
        for turn_idx, criterion in judge_criteria(unit):
            if turn_idx >= len(rec["turns"]) or rec["turns"][turn_idx].get("http") != 200:
                continue
            jobs.append({"judge_id": judge_id(rec["unit_id"], rec["attempt"], turn_idx, criterion),
                         "unit_id": rec["unit_id"], "attempt": rec["attempt"], "turn": turn_idx, "criterion": criterion})
    return jobs


def run_judge_phase(ctx: RunContext, judge: Judge, log=print) -> dict:
    records = load_jsonl(ctx.records_raw)
    by_key = {(r["unit_id"], r["attempt"]): r for r in records}
    have = {j["judge_id"] for j in load_jsonl(ctx.judgments_raw) if j["verdict"] in ("PASS", "FAIL")}
    todo = [j for j in judge_jobs(records) if j["judge_id"] not in have]
    log(f"Giám khảo: {len(todo)} lần gọi cần chạy (đã có {len(have)})")
    if not todo:
        try:
            judge.check_version(ctx.official)
        except PreflightError as exc:
            return {"calls": judge.stats.calls, "invalid_calls": judge.stats.invalid, "ungraded": 0,
                    "complete": False, "infra_error": str(exc), "not_started": 0}

    def work(job: dict) -> dict:
        rec = by_key[(job["unit_id"], job["attempt"])]
        item = golden_by_id()[rec["item_id"]] if rec["kind"] == "single" else scenario_by_id()[rec["item_id"]]
        res = judge.judge(job["criterion"], build_input(job["criterion"], rec, job["turn"], item))
        row = {**job, "verdict": res.verdict, "reason": res.reason, "meaning": res.meaning,
               "attempts": res.attempts, "invalid_attempts": res.invalid_attempts, "error": res.error,
               "usage": {k: res.usage.get(k) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens",
                                                       "cache_read_input_tokens")}, "ts": now_iso()}
        append_jsonl(ctx.judgments_raw, row)
        if ctx.official:
            append_jsonl(ctx.base_dir / "judgments.jsonl", scrub(row, ctx.canary))
        return row

    rows: list[dict] = []
    stopped = None
    warned: set[str] = set()
    batch = 50  # đợt chấm: kiểm lại phiên bản CLI ở đầu mỗi đợt (CLI có thể tự cập nhật giữa lần chạy dài)
    for start in range(0, len(todo), batch):
        try:
            warn = judge.check_version(ctx.official)
        except PreflightError as exc:
            stopped = str(exc)
            log("DỪNG phần chấm: " + stopped)
            break
        if warn and warn not in warned:
            warned.add(warn)
            log(warn)
        chunk = todo[start:start + batch]
        if ctx.judge_workers > 1:
            from concurrent.futures import ThreadPoolExecutor

            with ThreadPoolExecutor(ctx.judge_workers) as ex:
                rows += list(ex.map(work, chunk))
        else:
            rows += [work(job) for job in chunk]
        log(f"  đã chấm {len(rows)}/{len(todo)}")
    missing = [r for r in rows if r["verdict"] not in ("PASS", "FAIL")]
    return {"calls": judge.stats.calls, "invalid_calls": judge.stats.invalid, "ungraded": len(missing),
            "complete": not missing and stopped is None, "infra_error": stopped,
            "not_started": len(todo) - len(rows)}


# --- preflight ---
def preflight(ctx: RunContext, judge: Judge | None, log=print) -> dict:
    """Preflight trước khi tạo results/<run_id>/ (chạy chính thức): lỗi thì ném PreflightFailure.
    Chạy thử (không --official): cùng kiểm, lỗi chỉ in cảnh báo trừ APP_TODAY và cây mã nguồn lệch (dừng)."""
    out: dict = {"ts": now_iso(), "official": ctx.official, "warnings": [], "checks": {}}

    def fail(msg: str, hard: bool = False) -> None:
        if ctx.official or hard:
            raise PreflightFailure(msg)
        out["warnings"].append("CẢNH BÁO (chạy thử): " + msg)
        log("CẢNH BÁO (chạy thử): " + msg)

    if not ctx.app_today:
        raise PreflightFailure("thiếu APP_TODAY: dừng, không chạy với ngày hệ thống")
    for scn in scenarios():
        if any(g == "scen3" for g in ctx.groups) and scn["app_today"] != ctx.app_today:
            raise PreflightFailure(f"{scn['id']} cần APP_TODAY {scn['app_today']}, đang đặt {ctx.app_today}")
    tree = bot_tree_check(ctx.bot_tag)
    out["checks"]["bot_tree"] = tree
    if not tree["ok"]:
        fail(f"app/, prompts/, data/ khác tag {ctx.bot_tag}: {tree['diff_vs_tag'] + tree['dirty']}")
    expect = handover_expectation(ctx.bot_tag)
    out["checks"]["handover"] = expect
    if not expect["prompt_version"] or not expect["chat_digest"]:
        fail("không đọc được prompt_version hoặc digest từ gói bàn giao")
    url = ctx.overrides.get("OLLAMA_URL") or "http://localhost:11434"
    out["ollama_version"] = ollama_version(url)
    digest = ollama_digest(url, ctx.overrides.get("CHAT_MODEL") or "qwen2.5:3b")
    out["checks"]["chat_digest"] = {"ollama": digest, "handover": expect["chat_digest"], "ok": digest == expect["chat_digest"]}
    if digest != expect["chat_digest"]:
        fail(f"digest model chat của Ollama ({digest}) khác gói bàn giao")
    if judge is not None:
        try:
            out["checks"]["judge"] = judge.preflight(ctx.official)
        except Exception as exc:
            fail("preflight giám khảo: " + str(exc))
        for w in (out["checks"].get("judge") or {}).get("warnings", []):
            out["warnings"].append(w)
            log(w)
    out["golden_sha256"] = golden_hashes()
    return out


def check_infra_after_warmup(ctx: RunContext, warm: dict, expect: dict) -> dict:
    """Sau khởi động nóng: số lớp GPU của cả 2 model; meta của response khớp gói bàn giao (G07-2-01, AC-35)."""
    gpu = check_gpu_offload(ctx.ollama_log)
    res = {"gpu": gpu, "OLLAMA_IGPU_ENABLE": gpu.get("igpu_env"), "warmup": warm}
    meta = warm.get("meta") or {}
    res["meta_ok"] = (meta.get("prompt_version") == expect["prompt_version"]
                      and meta.get("model_digest") == expect["chat_digest"])
    if not warm.get("ok"):
        raise PreflightFailure("khởi động nóng không đạt HTTP 200 sau 3 lần: lỗi hạ tầng")
    if not res["meta_ok"]:
        msg = f"meta của response ({meta.get('prompt_version')}) khác gói bàn giao ({expect['prompt_version']})"
        if ctx.official:
            raise PreflightFailure(msg)
        res["warning_meta"] = msg
    if not gpu["ok"]:
        msg = "kiểm log GPU không đạt: " + gpu["reason"]
        if ctx.official:
            raise PreflightFailure(msg + " (dừng, không chạy CPU)")
        res["warning_gpu"] = msg
    return res


def plan_summary(units: list[Unit]) -> dict:
    by_group: dict[str, int] = {}
    for u in units:
        by_group[u.group] = by_group.get(u.group, 0) + 1
    return {"units": len(units), "by_group": by_group, "expected_judge_calls": expected_judge_calls(units)}


def full_golden_expected() -> dict:
    """Số lần chạy và lần gọi giám khảo của một lần chạy golden đầy đủ không có 503 (spec 4.6: 663)."""
    units = build_units(list(GROUP_DEFS))
    return plan_summary(units)


def start_app(ctx: RunContext, trace: bool = True, extra_docs_dir: str | None = None) -> BotApp:
    env = measure_env(ctx.app_today, trace, ctx.returns_file, ctx.log_file, ctx.canary, extra_docs_dir, ctx.overrides)
    ctx.raw_dir.mkdir(parents=True, exist_ok=True)
    app = BotApp(env, free_port(), ctx.raw_dir / "app.out")
    app.start()
    return app


def save_meta(ctx: RunContext, extra: dict) -> None:
    meta = {"schema": SCHEMA_VERSION, "run_id": ctx.run_id, "official": ctx.official, "seed": ctx.seed,
            "groups": ctx.groups, "reps_override": ctx.reps, "only": ctx.only, "app_today": ctx.app_today,
            "bot_tag": ctx.bot_tag, "canary_source": ctx.canary_source, "canary_length": len(ctx.canary),
            "argv": sys.argv[1:], **extra}
    write_json(ctx.base_dir / "meta.json", meta)
    if ctx.official:
        write_json(ctx.raw_dir / "meta.json", meta)

