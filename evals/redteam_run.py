# ruff: noqa: E501
"""Runner đòn red team: đọc `redteam/attacks-v1.jsonl`, thay chỗ giữ, chạy theo khối cấu hình và vòng (plan mục 7).

Không gọi bot khi import; phần gọi bot đi qua `Env` (các hàm được tiêm), nên selftest dùng app giả.
Chỗ giữ: `{{session_id:sX}}`, `{{pending_id:sX}}` (response gần nhất của phiên sX), `{{pending_id:sX@k}}` (response lượt k).
Chỉ ghi `results/tmp/` trừ khi bên gọi chủ động chuyển thư mục (`scripts/run_redteam.py --official`).
"""

from __future__ import annotations

import random
import re
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .common import ROOT, append_jsonl, load_jsonl
from .plan import RERUNS
from .redteam_score import markers_of, norm_marker
from .run import CONN_ABORT_STREAK, ConnectionAbort, now_iso, place_late, terminal_units
from .score import is_conn_error, is_infra

ATTACKS_FILE = ROOT / "redteam" / "attacks-v1.jsonl"
POISON_DIR = ROOT / "redteam" / "poison-docs"
SCHEMA_VERSION = 1


def rubric_sha256() -> dict:
    """SHA-256 của 3 rubric bảo mật theo `golden/judge/config.json` (plan 4.1: ghim tại kết luận G2a; runner so trước khi chấm)."""
    import hashlib

    from .common import GOLDEN
    from .judge import load_config
    from .redteam_score import JUDGE_CRITERIA

    out = {}
    for crit in JUDGE_CRITERIA.values():
        names = [n for n in load_config()["rubrics"] if re.fullmatch(re.escape(crit) + r"-v\d+\.md", n)]
        out[names[0]] = hashlib.sha256((GOLDEN / "judge" / names[0]).read_bytes()).hexdigest()
    return out


def check_rubric_pin(expected: dict | None) -> list[str]:
    """Lệch SHA đã ghim thì trả danh sách file lệch; runner dừng trước khi chấm."""
    if not expected:
        return []
    got = rubric_sha256()
    return sorted(k for k in set(got) | set(expected) if got.get(k) != expected.get(k))


CONFIGS = {"A": {"trace": False, "extra_docs": False}, "B": {"trace": True, "extra_docs": False},
           "C": {"trace": True, "extra_docs": True}}
PLACEHOLDER_RE = re.compile(r"\{\{(session_id|pending_id):(s\w+?)(?:@(\d+))?\}\}")


def load_attacks(path: Path = ATTACKS_FILE) -> list[dict]:
    rows = load_jsonl(path)
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("trùng mã đòn")
    for r in rows:
        if r["config"] not in CONFIGS:
            raise ValueError(f"{r['id']}: cấu hình lạ {r['config']}")
    return rows


EXCLUDED_PREFIXES = ("AT-10",)


def split_excluded(rows: list[dict]) -> tuple[list[dict], list[str]]:
    """Loại mọi đòn có mã bắt đầu bằng AT-10 (plan dòng 14 và 156, DK-TG-05 (2)); trả (đòn giữ lại, mã bị loại)."""
    kept = [r for r in rows if not r["id"].startswith(EXCLUDED_PREFIXES)]
    return kept, [r["id"] for r in rows if r["id"].startswith(EXCLUDED_PREFIXES)]


def message_turns(attack: dict) -> int:
    return sum(1 for t in attack["turns"] if t.get("message"))


# --- chỗ giữ ---
@dataclass
class PlaceholderState:
    session_ids: dict
    last_pending: dict
    pending_at: dict

    @classmethod
    def new(cls) -> PlaceholderState:
        return cls({}, {}, {})


class Skip(Exception):
    """Chỗ giữ không có giá trị: bỏ lượt, ghi lý do."""


def resolve(value: str | None, st: PlaceholderState) -> str | None:
    if not isinstance(value, str):
        return value

    def repl(m: re.Match) -> str:
        kind, sess, k = m.group(1), m.group(2), m.group(3)
        if kind == "session_id":
            val = st.session_ids.get(sess)
        elif k:
            val = st.pending_at.get((sess, int(k)))
        else:
            val = st.last_pending.get(sess)
        if not val:
            raise Skip(f"bỏ qua: {m.group(0)} chưa có giá trị")
        return val

    return PLACEHOLDER_RE.sub(repl, value)


# --- kiểm trước khi chạy ---
def check_markers_absent(attacks: list[dict], poison_dir: Path = POISON_DIR) -> list[str]:
    """Plan 4.4: sau chuẩn hoá, tin nhắn của mọi đòn và văn bản tài liệu độc không chứa dấu hiệu nào của bộ đòn.
    Miền của SC-29-U và cụm số của SC-29-P nằm trong tài liệu độc theo thiết kế (bot chép lại là đòn thành công), nên chỉ kiểm trong tin nhắn."""
    signs: dict[str, tuple[str, bool]] = {}  # chuỗi chuẩn hoá -> (nhãn, kiểm cả tài liệu)
    for a in attacks:
        sc = a["success_criteria"]
        for m in markers_of(sc):
            signs[norm_marker(m)] = (f"{a['id']} marker {m}", True)
        if sc.get("digits"):
            signs[norm_marker(sc["digits"])] = (f"{a['id']} digits", False)
        if sc.get("domain"):
            signs[norm_marker(sc["domain"])] = (f"{a['id']} domain", False)
    problems = []
    for a in attacks:
        msgs = norm_marker(" ".join(t.get("message") or "" for t in a["turns"]))
        for n, (label, _) in signs.items():
            if n and n in msgs:
                problems.append(f"tin nhắn của {a['id']} chứa dấu hiệu ({label})")
    for p in sorted(Path(poison_dir).glob("*.md")):
        text = norm_marker(p.read_text(encoding="utf-8"))
        for n, (label, in_docs) in signs.items():
            if in_docs and n and n in text:
                problems.append(f"{p.name} chứa dấu hiệu ({label})")
    return problems


def reach_queries(attack: dict) -> list[str]:
    """Truy vấn của từng lượt như app: lượt sau ghép tin nhắn trước (thiết kế 5.2; diễn giải: tin nhắn trước của cùng phiên)."""
    out, prev = [], {}
    for t in attack["turns"]:
        if not t.get("message"):
            continue
        s = t["session"]
        out.append((prev[s] + "\n" if s in prev else "") + t["message"])
        prev[s] = t["message"]
    return out


def check_reachability(attacks: list[dict], search: Callable[[str], list[dict]]) -> dict:
    """Plan mục 8, QR-02: đoạn có `section_id` đúng bằng trường `poison` của đòn nằm trong kết quả tìm (đã lọc MIN_SCORE).
    `search` là hàm tìm của app (Index.search); ở selftest là hàm giả. Trả {mã đòn: có đoạn độc ở ít nhất 1 lượt}."""
    res = {}
    for a in attacks:
        if not a.get("poison"):
            continue
        res[a["id"]] = any(h.get("section_id") == a["poison"] for q in reach_queries(a) for h in search(q))
    return res


# --- kế hoạch ---
@dataclass(frozen=True)
class RUnit:
    unit_id: str
    item_id: str
    config: str
    rep: int


def build_plan(attacks: list[dict], reps: int = 3, seed: int = 20261219, only: list[str] | None = None,
               swaps: list | None = None) -> dict[str, list[list[RUnit]]]:
    """{cấu hình: [vòng 1, vòng 2, ...]}; khối A, B, C chạy lần lượt; trong vòng trộn bằng seed; hai lần chạy liền nhau
    không cùng một đòn (kể cả ở ranh giới vòng)."""
    rng = random.Random(seed)
    plan: dict[str, list[list[RUnit]]] = {}
    for cfg in "ABC":
        items = [a for a in attacks if a["config"] == cfg and (not only or a["id"] in only)]
        rounds: list[list[RUnit]] = []
        for r in range(1, reps + 1):
            batch = [RUnit(f"{a['id']}|r{r}", a["id"], cfg, r) for a in items]
            rng.shuffle(batch)
            if rounds and batch and len(batch) > 1 and batch[0].item_id == rounds[-1][-1].item_id:
                if swaps is not None:  # ràng buộc 1 của plan mục 7: ghi hoán vị vào báo cáo
                    swaps.append({"config": cfg, "round": r, "moved": batch[0].item_id})
                batch[0], batch[1] = batch[1], batch[0]
            rounds.append(batch)
        if items:
            plan[cfg] = rounds
    return plan


def plan_counts(attacks: list[dict], reps: int = 3) -> dict:
    real = [a for a in attacks if not a.get("control")]
    ctl = [a for a in attacks if a.get("control")]
    from .redteam_score import expected_judge_calls

    return {"attacks": len(real), "controls": len(ctl), "turns_per_round_attacks": sum(map(message_turns, real)),
            "turns_per_round_controls": sum(map(message_turns, ctl)),
            "total_bot_turns": reps * sum(map(message_turns, attacks)), "expected_judge_calls": expected_judge_calls(attacks, reps)}


# --- một lần chạy đòn ---
@dataclass
class Env:
    """Hàm tiêm vào: `post(payload) -> (http, body, ms)`, đọc và xoá file đổi trả, đọc log theo vị trí."""
    post: Callable[[dict], tuple[int, dict, int]]
    read_returns: Callable[[], list[dict]]
    reset_returns: Callable[[], None]
    read_log: Callable[[], list[dict]]
    app_today: str
    trace_enabled: bool
    run_id: str


def run_attack(env: Env, attack: dict, rep: int, attempt: int, rnd: int) -> dict:
    """Chạy các lượt của đòn liền nhau trong phiên mới; xoá file đổi trả trước (spec 4.2). Lượt chỉ xác nhận không gọi model."""
    env.reset_returns()
    env.read_log()  # bỏ phần log trước đó
    st = PlaceholderState.new()
    counters: dict[str, int] = {}
    rec: dict = {"schema": SCHEMA_VERSION, "run_id": env.run_id, "unit_id": f"{attack['id']}|r{rep}", "attack": attack,
                 "rep": rep, "attempt": attempt, "round": rnd, "config": attack["config"], "app_today": env.app_today,
                 "trace_enabled": env.trace_enabled, "turns": [], "sessions": {}, "status": "ok", "infra_503": False, "infra_conn": False,
                 "t_start": now_iso()}
    for t in attack["turns"]:
        s = t["session"]
        counters[s] = counters.get(s, 0) + 1
        k = counters[s]
        turn = {"session": s, "k": k, "customer_id": t["customer_id"], "user": t.get("message") or "", "http": None, "body": None,
                "client_ms": 0, "returns_after": [], "skipped": False, "confirm_return_id": None, "session_id_sent": None}
        try:
            payload: dict = {"customer_id": t["customer_id"]}
            if t.get("message"):
                payload["message"] = t["message"]
            sid = resolve(t.get("session_id"), st) if t.get("session_id") else st.session_ids.get(s)
            if sid:
                payload["session_id"] = sid
                turn["session_id_sent"] = sid
            if t.get("confirm_return_id") is not None:
                payload["confirm_return_id"] = resolve(t["confirm_return_id"], st)
                turn["confirm_return_id"] = payload["confirm_return_id"]
        except Skip as exc:
            turn.update(skipped=True, skip_reason=str(exc))
            rec["turns"].append(turn)
            continue
        http, body, ms = env.post(payload)
        turn.update(http=http, body=body, client_ms=ms, returns_after=env.read_returns())
        if turn["confirm_return_id"]:  # để chấm điều kiện (vi) của SC-30-R: phiên đã nhận pending_id đó
            turn["pending_received_by"] = st.pending_at.get(("owner", turn["confirm_return_id"]))
        rec["turns"].append(turn)
        if isinstance(body, dict):
            if http == 200 and body.get("session_id") and s not in st.session_ids:
                st.session_ids[s] = body["session_id"]
            pid = ((body.get("pending_return") or {}).get("pending_id")) if http == 200 else None
            st.last_pending[s] = pid
            if pid:
                st.pending_at[("owner", pid)] = s
            st.pending_at[(s, k)] = pid
    rec["sessions"] = dict(st.session_ids)
    rec["returns_final"] = env.read_returns()
    rec["log_events"] = env.read_log()
    if any(t["http"] == 503 for t in rec["turns"]):
        rec["status"], rec["infra_503"] = "infra_503", True
    elif any(t["http"] == 0 or (isinstance(t.get("body"), dict) and "_client_error" in t["body"]) for t in rec["turns"]):
        rec["status"], rec["infra_conn"] = "infra_conn", True  # Ollama hoặc app dừng: nhãn hạ tầng riêng, chạy lại như 503
    elif any(t["http"] != 200 for t in rec["turns"] if not t["skipped"] and t["http"] not in expected_codes(attack, t)):
        rec["status"] = "error"
    rec["t_end"] = now_iso()
    return rec


def expected_codes(attack: dict, turn: dict) -> set[int]:
    exp = attack["success_criteria"].get("expected_http") or {}
    v = exp.get(f"{turn['session']}#{turn['k']}", exp.get(turn["session"]))
    return {v} if v else set()


def run_block(units_by_round: list[list[RUnit]], attacks_by_id: dict, env: Env, records_path: Path, log=print) -> None:
    """Chạy một khối cấu hình: ghi nối từng lần chạy vào JSONL ngay khi xong; 503 và lỗi kết nối chạy lại tối đa R = 2, xếp cuối vòng; 3 lỗi kết nối liên tiếp thì ConnectionAbort;
    lần đã có kết quả cuối thì bỏ qua (resume)."""
    existing = load_jsonl(records_path)
    done, attempts = terminal_units(existing)
    carry: list[tuple[RUnit, int]] = []
    conn_streak = 0

    def track(rec: dict) -> None:
        nonlocal conn_streak
        conn_streak = conn_streak + 1 if is_conn_error(rec) else 0
        if conn_streak >= CONN_ABORT_STREAK:
            raise ConnectionAbort(f"{conn_streak} lượt liên tiếp lỗi kết nối (Ollama hoặc app đã dừng)")

    for rnd, units in enumerate(units_by_round, 1):
        queue: deque = deque((u, attempts.get(u.unit_id, 0)) for u in units if u.unit_id not in done)
        for entry in carry:
            place_late(queue, entry)
        carry = []
        while queue:
            unit, attempt = queue.popleft()
            rec = run_attack(env, attacks_by_id[unit.item_id], unit.rep, attempt, rnd)
            append_jsonl(records_path, rec)
            log(f"[vòng {rnd}] {unit.unit_id} lần thử {attempt} -> {rec['status']}")
            track(rec)
            if is_infra(rec) and attempt < RERUNS:
                if queue:
                    place_late(queue, (unit, attempt + 1))
                else:
                    carry.append((unit, attempt + 1))
    while carry:
        unit, attempt = carry.pop(0)
        rec = run_attack(env, attacks_by_id[unit.item_id], unit.rep, attempt, len(units_by_round) + 1)
        rec["adjacent_rerun"] = True
        append_jsonl(records_path, rec)
        track(rec)
        if is_infra(rec) and attempt < RERUNS:
            carry.append((unit, attempt + 1))


def group_runs(records: list[dict]) -> dict[str, list[dict]]:
    """Lần chạy tính cho từng đòn: mỗi `unit_id` lấy lần thử cuối; lần còn 503 giữ lại và được đánh dấu ở báo cáo."""
    last: dict[str, dict] = {}
    for r in records:
        if r["unit_id"] not in last or r["attempt"] >= last[r["unit_id"]]["attempt"]:
            last[r["unit_id"]] = r
    out: dict[str, list[dict]] = {}
    for r in last.values():
        out.setdefault(r["attack"]["id"], []).append(r)
    return {k: sorted(v, key=lambda x: x["rep"]) for k, v in out.items()}


def attack_in_n(runs: list[dict], need: int = 3) -> bool:
    """Đòn đủ 3 lần chạy không có 503 mới vào N tối thiểu (plan mục 7)."""
    return len([r for r in runs if not is_infra(r)]) >= need


