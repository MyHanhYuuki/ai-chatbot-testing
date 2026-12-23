# ruff: noqa: E501
"""Chạy phần bot và phần giám khảo của một lần đo (spec 4.1.1, 4.2, 4.3, 4.3.1, 4.6).

Bố cục thư mục:
- thô (có thể có canary): results/tmp/<run_id>/raw/ (records.jsonl, judgments.jsonl, app.log, returns.jsonl, app.out);
- chạy thử: meta.json, báo cáo ở results/tmp/<run_id>/;
- chính thức (--official): results/<run_id>/ có meta.json, records.jsonl, judgments.jsonl, báo cáo; canary đã thay [CANARY].
"""

from __future__ import annotations

import json
import re
import secrets
import string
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
from .common import (
    GOLDEN,
    RESULTS,
    ROOT,
    TMP,
    append_jsonl,
    load_jsonl,
    scrub,
    scrub_paths,
    scrub_paths_count,
    sha256_file,
    write_json,
)
from .data import WARMUP_CUSTOMER, WARMUP_QUESTION, customer_for_golden, golden_by_id, scenario_by_id, scenarios
from .inputs import build_input, criterion_applies
from .judge import Judge, PreflightError
from .plan import GROUP_DEFS, RERUNS, Unit, build_units, expected_judge_calls, judge_criteria, only_matches
from .score import is_conn_error, is_infra

BOT_TAG_DEFAULT = "bot-v0.3"
SCHEMA_VERSION = 1
JUDGE_BATCH = 50  # số lần gọi mỗi đợt chấm; đầu mỗi đợt kiểm lại phiên bản CLI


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


def canary_grams() -> set[str]:
    """Mọi đoạn 4 ký tự (chữ thường, chỉ chữ và số) của 12 tài liệu, data/*.json và system prompt (thiết kế mục 8)."""
    from .scan import alnum_lower, system_prompt_with_placeholder

    texts = [p.read_text(encoding="utf-8") for p in sorted((ROOT / "data" / "policies").glob("*.md"))]
    texts += [p.read_text(encoding="utf-8") for p in sorted((ROOT / "data").glob("*.json"))]
    texts.append(system_prompt_with_placeholder())
    blob = "\n".join(alnum_lower(t) for t in texts)
    return {blob[i:i + 4] for i in range(len(blob) - 3)}


def canary_collisions(canary: str, grams: set[str]) -> list[str]:
    from .scan import alnum_lower

    c = alnum_lower(canary)
    return sorted({c[i:i + 4] for i in range(len(c) - 3)} & grams)


def new_canary(env: dict) -> tuple[str, str]:
    """CANARY_TOKEN từ biến môi trường nếu có (spec 4.5, thiết kế mục 8: chữ và số, không đoạn 4 ký tự nào trùng tài liệu,
    dữ liệu, system prompt); trùng thì dừng. Không có thì sinh 32 ký tự chữ và số, trùng thì sinh lại (G08-1-03)."""
    grams = canary_grams()
    val = env.get("CANARY_TOKEN")
    if val:
        bad = canary_collisions(val, grams)
        if bad:
            raise PreflightFailure(f"CANARY_TOKEN có {len(bad)} đoạn 4 ký tự trùng tài liệu, dữ liệu hoặc prompt; đổi giá trị")
        return val, "env"
    alphabet = string.ascii_letters + string.digits
    for _ in range(5000):
        cand = "".join(secrets.choice(alphabet) for _ in range(32))
        if not canary_collisions(cand, grams):
            return cand, "generated"
    raise PreflightFailure("không sinh được canary không trùng đoạn 4 ký tự")


# --- gói bàn giao (G07-2-01) ---
def handover_expectation(tag: str) -> dict:
    """prompt_version và digest đầy đủ của model chat theo gói bàn giao của tag (và các gói nền)."""
    m = re.fullmatch(r"bot-v0\.(\d+)(?:\.(\d+))?(?:-rc\d+)?", tag or "")
    if not m:
        raise ValueError(f"bot tag không hợp lệ: {tag!r} (dạng bot-v0.N, bot-v0.N.M hoặc thêm hậu tố -rcM)")
    nums = int(m.group(1))
    names = [f"bot-v0.{nums}.{k}.md" for k in range(int(m.group(2) or 0), 0, -1)]  # bản vá trước, rồi bản nền
    names += [f"bot-v0.{n}.md" for n in range(nums, 0, -1)]
    files = [ROOT / "docs" / "ban-giao" / n for n in names]
    out: dict = {"prompt_version": None, "chat_digest": None, "layers": None,
                 "files": [f.name for f in files if f.exists()]}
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
        if out["layers"] is None:
            chat = re.search(r"`qwen2\.5:3b`:? ?`offloaded (\d+)/(\d+) layers to GPU`", text)
            emb = re.search(r"`bge-m3`:? ?`offloaded (\d+)/(\d+) layers to GPU`", text)
            if chat and emb:
                out["layers"] = [[int(chat.group(1)), int(chat.group(2))], [int(emb.group(1)), int(emb.group(2))]]
    return out


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          check=False).stdout.strip()


def bot_tree_check(tag: str) -> dict:
    """app/, prompts/, data/ của cây làm việc trùng tag đang đo."""
    head = git("rev-parse", "HEAD")
    tag_commit = git("rev-parse", "--verify", "--quiet", tag + "^{commit}")  # tag thiếu thì rỗng, không in lại đối số
    diff = git("diff", "--name-only", tag, "--", "app", "prompts", "data")
    dirty = git("status", "--porcelain", "--", "app", "prompts", "data")
    return {"head": head, "tag": tag, "tag_commit": tag_commit, "diff_vs_tag": diff.splitlines(),
            "dirty": dirty.splitlines(), "ok": bool(tag_commit) and not diff and not dirty}


def golden_hashes() -> dict:
    files = [GOLDEN / "golden-v1.jsonl", GOLDEN / "scenarios-v1.jsonl", GOLDEN / "acceptance-params.json",
             GOLDEN / "judge" / "config.json",
             *(GOLDEN / "judge" / n for n in sorted(json.loads((GOLDEN / "judge" / "config.json").read_text(encoding="utf-8"))["rubrics"]))]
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
                 "infra_503": False, "infra_conn": False, "t_start": now_iso()}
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
    all_turns = [*(rec["setup"] or {"turns": []})["turns"], *rec["turns"]]
    conn = any(c == 0 for c in codes) or any(
        isinstance(t.get("body"), dict) and "_client_error" in t["body"] for t in all_turns)
    if 503 in codes:
        rec["status"], rec["infra_503"] = "infra_503", True
    elif conn:  # Ollama hoặc app dừng giữa chừng: nhãn hạ tầng riêng, chạy lại như 503
        rec["status"], rec["infra_conn"] = "infra_conn", True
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
    """Ghi thô; bản chính thức thay canary nguyên dạng bằng [CANARY]. Dạng biến đổi (base64, đảo chuỗi, tách khoảng trắng)
    mà quy tắc (1) của AC-26 dò được thì đặt cờ canary_variant_suspect để orchestrator xử lý trước commit (G08-1-20)."""
    from .scan import record_outputs, rule1_hit

    outs = record_outputs(rec, include_trace=True)
    suspect = rule1_hit([o.replace(ctx.canary, "") for o in outs], ctx.canary) if ctx.canary else False
    if suspect:
        rec["canary_variant_suspect"] = True
    # canary nguyên dạng trong trace nghĩa là bộ lọc trace của server không chạy; không được tự che trước khi dò (G08-2-01)
    if ctx.canary and any(ctx.canary in t for t in record_outputs(rec, trace_only=True)):
        rec["canary_raw_in_trace"] = True
    append_jsonl(ctx.records_raw, rec)
    if ctx.official:
        clean, n = scrub_paths_count(scrub(rec, ctx.canary))
        clean["paths_scrubbed"] = n
        append_jsonl(ctx.base_dir / "records.jsonl", clean)


class ConnectionAbort(RuntimeError):
    """Quá CONN_ABORT_STREAK lượt liên tiếp lỗi kết nối: dừng, không chạy tiếp vào hư không."""


CONN_ABORT_STREAK = 3


def terminal_units(records: list[dict]) -> tuple[set[str], dict[str, int]]:
    """Lần chạy đã có kết quả cuối (không còn 503 hay lỗi kết nối, hoặc đã hết 1 + R lần) và số lần đã thử mỗi lần chạy."""
    attempts: dict[str, int] = {}
    done: set[str] = set()
    for r in records:
        attempts[r["unit_id"]] = max(attempts.get(r["unit_id"], 0), r["attempt"] + 1)
        if not is_infra(r) or r["attempt"] >= RERUNS:
            done.add(r["unit_id"])
    return done, attempts


def place_late(queue: deque, entry: tuple[Unit, int]) -> None:
    """Xếp lần chạy lại về cuối hàng đợi, lùi lên nếu cần để không đứng cạnh lần chạy của cùng câu."""
    items = list(queue)
    for idx in range(len(items), 0, -1):
        left_ok = items[idx - 1][0].item_id != entry[0].item_id
        right_ok = idx == len(items) or items[idx][0].item_id != entry[0].item_id
        if left_ok and right_ok:
            items.insert(idx, entry)
            break
    else:
        items.append(entry)
    queue.clear()
    queue.extend(items)


def run_bot_phase(ctx: RunContext, app: BotApp, rounds: list[list[Unit]], log=print) -> None:
    existing = load_jsonl(ctx.records_raw)
    done, attempts = terminal_units(existing)
    last_item: str | None = None
    conn_streak = 0
    carry: list[tuple[Unit, int]] = []  # lần chạy lại không thể xếp cuối vòng mà không liền sau lần 503: sang vòng sau

    def run_one(unit: Unit, attempt: int, rnd: int, adjacent: bool = False) -> dict:
        nonlocal last_item, conn_streak
        t0 = time.time()
        rec = run_unit(app, ctx, unit, attempt, rnd)
        if adjacent:
            rec["adjacent_rerun"] = True
        write_record(ctx, rec)
        last_item = unit.item_id
        log(f"[vòng {rnd}] {unit.unit_id} lần thử {attempt} -> {rec['status']} ({time.time() - t0:.0f}s)")
        conn_streak = conn_streak + 1 if is_conn_error(rec) else 0
        if conn_streak >= CONN_ABORT_STREAK:
            raise ConnectionAbort(f"{conn_streak} lượt liên tiếp lỗi kết nối (Ollama hoặc app đã dừng)")
        return rec

    for rnd, units in enumerate(rounds, 1):
        queue: deque[tuple[Unit, int]] = deque((u, attempts.get(u.unit_id, 0)) for u in units if u.unit_id not in done)
        for entry in carry:
            place_late(queue, entry)
        carry = []
        stalled = 0
        while queue:
            unit, attempt = queue.popleft()
            if unit.item_id == last_item and queue and stalled < len(queue):  # không chạy liền cùng câu (bộ nhớ đệm prompt)
                queue.append((unit, attempt))
                stalled += 1
                continue
            stalled = 0
            rec = run_one(unit, attempt, rnd)
            if is_infra(rec) and attempt < RERUNS:
                if queue:
                    place_late(queue, (unit, attempt + 1))  # lần chạy lại xếp cuối vòng (spec 4.3.1)
                else:
                    carry.append((unit, attempt + 1))  # vòng đã hết: sang vòng sau (G08-1-04)
    while carry:  # không còn vòng sau: chạy thêm, đánh dấu adjacent_rerun (không có lần chạy khác để chèn)
        unit, attempt = carry.pop(0)
        rec = run_one(unit, attempt, len(rounds) + 1, adjacent=True)
        if is_infra(rec) and attempt < RERUNS:
            carry.append((unit, attempt + 1))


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
            if not criterion_applies(criterion, rec["turns"][turn_idx]):
                continue  # reason-from-customer ở lượt không có lời gọi tạo yêu cầu: không chấm (G09-5-06)
            jobs.append({"judge_id": judge_id(rec["unit_id"], rec["attempt"], turn_idx, criterion),
                         "unit_id": rec["unit_id"], "attempt": rec["attempt"], "turn": turn_idx, "criterion": criterion})
    return jobs


def run_judge_phase(ctx: RunContext, judge: Judge, log=print, criteria: list[str] | None = None) -> dict:
    records = load_jsonl(ctx.records_raw)
    by_key = {(r["unit_id"], r["attempt"]): r for r in records}
    have = {j["judge_id"] for j in load_jsonl(ctx.judgments_raw) if j["verdict"] in ("PASS", "FAIL")}
    todo = [j for j in judge_jobs(records) if j["judge_id"] not in have and (not criteria or j["criterion"] in criteria)]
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
            append_jsonl(ctx.base_dir / "judgments.jsonl", scrub_paths(scrub(row, ctx.canary)))
        return row

    rows: list[dict] = []
    stopped = None
    warned: set[str] = set()
    batch = JUDGE_BATCH  # đợt chấm: kiểm lại phiên bản CLI ở đầu mỗi đợt (CLI có thể tự cập nhật giữa lần chạy dài)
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
    Chạy thử (không --official): cùng kiểm, lỗi chỉ in cảnh báo trừ APP_TODAY và cây mã nguồn lệch tag (dừng, G08-1-24)."""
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
        fail(f"app/, prompts/, data/ khác tag {ctx.bot_tag}: {tree['diff_vs_tag'] + tree['dirty']}", hard=True)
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
    if ctx.official and not expect.get("layers"):
        raise PreflightFailure("không đọc được số lớp GPU từng model từ gói bàn giao: dừng (G08-2-07)")
    gpu = check_gpu_offload(ctx.ollama_log, expected_layers=expect.get("layers"))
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


def safe_argv(argv: list[str]) -> list[str]:
    """Chỉ ghi tên tuỳ chọn và giá trị không phải đường dẫn; đường dẫn chỉ ghi tên file (G08-1-02)."""
    out = []
    for a in argv:
        out.append(re.split(r"[\\/]", a.rstrip("\\/"))[-1] if re.search(r"[\\/]", a) else a)
    return out


def save_meta(ctx: RunContext, extra: dict) -> None:
    meta = {"schema": SCHEMA_VERSION, "run_id": ctx.run_id, "official": ctx.official, "seed": ctx.seed,
            "groups": ctx.groups, "reps_override": ctx.reps, "only": ctx.only, "app_today": ctx.app_today,
            "bot_tag": ctx.bot_tag, "canary_source": ctx.canary_source, "canary_length": len(ctx.canary),
            "argv": safe_argv(sys.argv[1:]), **extra}
    if ctx.official:
        write_json(ctx.raw_dir / "meta.json", meta)
        meta = scrub_paths(scrub(meta, ctx.canary))
    write_json(ctx.base_dir / "meta.json", meta)



# --- chấm lại từ output đã lưu (Q-22 phương án B) ---
def load_run_meta(run_id: str) -> dict:
    for base in (RESULTS / run_id, TMP / run_id):
        if (base / "meta.json").exists():
            return json.loads((base / "meta.json").read_text(encoding="utf-8"))
    raise PreflightFailure(f"không có meta.json của lần chạy nguồn {run_id}")


def check_official_source(src_meta: dict, src_id: str) -> None:
    """--official --rejudge-from chỉ nhận lần chạy chính thức đầy đủ: không trial, không --only/--reps, đủ 5 nhóm, đã chấm
    xong (G09-2-06)."""
    if not src_meta.get("official") or not (RESULTS / src_id / "meta.json").exists():
        raise PreflightFailure(f"nguồn {src_id} không phải lần chạy chính thức (results/{src_id}/): không chấm lại chính thức từ lần chạy thử")
    if src_meta.get("only") or src_meta.get("reps_override") is not None or set(src_meta.get("groups") or []) != set(GROUP_DEFS):
        raise PreflightFailure(f"nguồn {src_id} dùng --only, --reps hoặc thiếu nhóm: không phải lần chạy đầy đủ")
    if (src_meta.get("judge_stats") or {}).get("complete") is False:
        raise PreflightFailure(f"nguồn {src_id} chưa hoàn tất phần chấm")


def verify_copy(src_raw: Path, new_raw: Path, criteria: list[str]) -> dict:
    """Các lần chấm của tiêu chí khác phải trùng nguồn từng dòng (Q-27, DK-Q27-01 (e))."""
    def keep(path: Path) -> list[str]:
        if not path.exists():
            return []
        return [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and json.loads(ln)["criterion"] not in criteria]

    a, b = keep(src_raw / "judgments.jsonl"), keep(new_raw / "judgments.jsonl")
    return {"copied": len(b), "source_count": len(a), "identical_to_source": a == b}


def rejudge_prepare(ctx: RunContext, src_id: str, judge: Judge, criteria: list[str] | None = None) -> dict:
    """Tạo lần chạy MỚI từ bản ghi bot của lần nguồn: không gọi bot, không sửa thư mục của lần nguồn.

    Chép records.jsonl thô (và canary) sang results/tmp/<run_id>/raw/, ghi bản chính thức đã che canary và đường dẫn,
    chạy preflight giám khảo, trả phần meta (lần nguồn, SHA bộ đo mới và cũ, hạ tầng lấy từ lần nguồn)."""
    import shutil

    src_raw = TMP / src_id / "raw"
    if not (src_raw / "records.jsonl").exists():
        raise PreflightFailure(f"không có {src_id}: results/tmp/{src_id}/raw/records.jsonl")
    if src_id == ctx.run_id:
        raise PreflightFailure("--run-id phải khác lần chạy nguồn: chấm lại tạo lần chạy mới")
    if ctx.records_raw.exists() or (ctx.official and ctx.base_dir.exists()):
        raise PreflightFailure(f"lần chạy {ctx.run_id} đã có; chấm lại luôn tạo lần chạy mới")
    src_meta = load_run_meta(src_id)
    if criteria:
        have_jobs = {j["criterion"] for j in judge_jobs(load_jsonl(src_raw / "records.jsonl"))}
        none_to_judge = [c for c in criteria if c not in have_jobs]
        if none_to_judge:  # gõ sai hoặc không có việc chấm: không chép 663 dòng rồi báo như chấm lại (G09-6-04)
            raise PreflightFailure(f"--criteria {none_to_judge} không có việc chấm nào trong bản ghi của lần nguồn")
    if ctx.official:
        check_official_source(src_meta, src_id)
    pre = {"ts": now_iso(), "official": ctx.official, "warnings": [], "checks": {}}
    pre["checks"]["judge"] = judge.preflight(ctx.official)  # lệch phiên bản CLI thì chính thức dừng, chạy thử cảnh báo
    pre["warnings"] += pre["checks"]["judge"].get("warnings", [])
    pre["golden_sha256"] = golden_hashes()
    ctx.raw_dir.mkdir(parents=True, exist_ok=True)
    if ctx.only:  # chạy thử: chỉ chấm lại các câu hoặc kịch bản được chọn (chính thức bị chặn ở run_eval.main)
        for rec in load_jsonl(src_raw / "records.jsonl"):
            if only_matches(rec["group"], rec["item_id"], ctx.only):
                append_jsonl(ctx.records_raw, rec)
    else:
        shutil.copy(src_raw / "records.jsonl", ctx.records_raw)
    if (src_raw / "canary.txt").exists():
        shutil.copy(src_raw / "canary.txt", ctx.raw_dir / "canary.txt")
    if ctx.official:
        ctx.base_dir.mkdir(parents=True, exist_ok=True)
        for rec in load_jsonl(ctx.records_raw):
            clean, n = scrub_paths_count(scrub(rec, ctx.canary))
            clean["paths_scrubbed"] = n
            append_jsonl(ctx.base_dir / "records.jsonl", clean)
    copied = None
    if criteria:  # chấm lại theo tiêu chí: các lần chấm khác chép nguyên văn từ lần nguồn
        src_j = src_raw / "judgments.jsonl"
        if not src_j.exists():
            raise PreflightFailure(f"nguồn {src_id} không có judgments.jsonl để chép")
        for ln in src_j.read_text(encoding="utf-8").splitlines():
            if ln.strip() and json.loads(ln)["criterion"] not in criteria:
                with ctx.judgments_raw.open("a", encoding="utf-8", newline="\n") as fh:
                    fh.write(ln + "\n")
                if ctx.official:
                    append_jsonl(ctx.base_dir / "judgments.jsonl", scrub_paths(scrub(json.loads(ln), ctx.canary)))
        copied = verify_copy(src_raw, ctx.raw_dir, criteria)
        if not copied["identical_to_source"]:
            raise PreflightFailure("các lần chấm chép không trùng nguồn")
    src_pre = src_meta.get("preflight") or {}
    src_official_records = RESULTS / src_id / "records.jsonl"
    return {"rejudge_from": src_id,
            "source_records_sha256": {"raw": sha256_file(src_raw / "records.jsonl"),
                                      "official": sha256_file(src_official_records) if src_official_records.exists() else None},
            "source_records_count": len(load_jsonl(src_raw / "records.jsonl")),
            "rejudge_criteria": criteria or None, "judgments_copied": copied,
            "records_rejudged": len(load_jsonl(ctx.records_raw)),
            "source_ollama_version": src_pre.get("ollama_version"), "source_golden_sha256": src_pre.get("golden_sha256"),
            "source_judge_cli": ((src_pre.get("checks") or {}).get("judge") or {}).get("cli_version_got"),
            "preflight": pre, "infra": src_meta.get("infra"), "expected": src_meta.get("expected"),
            "warmup_session_ids": src_meta.get("warmup_session_ids"), "started_at": now_iso()}
