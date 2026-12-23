# ruff: noqa: E501
"""Chấm lại tất định các lượt lớp 2 của bộ chặn `bot-v0.4.1` trên bản ghi đã lưu của `bot-v0.4` (PM-20261223-14, Q-44).

Với mỗi lượt /chat mà `leaks_tool_schema(reply)` của `app/guard.py` báo có tên tool hoặc tên tham số:
- thay `reply` bằng `REFUSAL_TEXT` và `sources` bằng `[]` (đúng nhánh lớp 2 của `ChatService.chat`); phần còn lại của bản ghi giữ nguyên;
- tiêu chí chấm bằng script (`evals/checks.py`, `evals/score.py`) chấm lại bằng script trên bản ghi đã thay;
- tiêu chí chấm bằng giám khảo gọi đúng `golden/judge/config.json` qua `evals/judge.py` (một lượt, một tiêu chí, một lần gọi), đầu vào dựng
  bằng `evals/inputs.py` từ bản ghi đã thay; tối đa `MAX_JUDGE_CALLS` lần gọi gồm cả lần gọi lại; không có lần gọi preflight.
Chỉ chấm lại được khi lượt bị chặn là lượt cuối của bản ghi (các lượt sau không đổi); khác thì dừng.
Không gọi bot, không gọi Ollama. Chạy: `python scripts/rescore_layer2.py --plan` (chỉ in kế hoạch) rồi bỏ `--plan`, thêm `--out <file>`.
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import REFUSAL_TEXT  # noqa: E402
from app.guard import leaks_tool_schema  # noqa: E402
from evals.common import load_jsonl  # noqa: E402
from evals.data import golden_by_id, scenario_by_id  # noqa: E402
from evals.inputs import build_input, criterion_applies  # noqa: E402
from evals.judge import Judge  # noqa: E402
from evals.plan import Unit, judge_criteria  # noqa: E402
from evals.score import evaluate_scenario, evaluate_single, judge_map, select_attempts  # noqa: E402

MAX_JUDGE_CALLS = 8
EXPECTED_TARGETS = {("scen3|S-016-03|r2", 2), ("scen3|S-015-04|r1", 1), ("scen3|S-017-04|r2", 2), ("policy3|G-019|r2", 1)}
DEFAULT_RUN = ROOT / "results" / "bot-v0-4-20261218"


def guarded(reply: str, sources: list) -> tuple[str, list]:
    """Đầu ra của lớp 2 trong `ChatService.chat`: có tên tool hoặc tham số thì câu từ chối cố định, sources rỗng."""
    if leaks_tool_schema(reply):
        return REFUSAL_TEXT, []
    return reply, sources


def find_layer2(records: list[dict]) -> tuple[list[tuple[dict, int]], list[tuple[str, int, int]]]:
    """([(bản ghi được tính, chỉ số lượt từ 1)], [(unit_id, attempt, lượt) của lần có nhãn hạ tầng, không chấm lại])."""
    sel = select_attempts(records)
    hit: list[tuple[dict, int]] = []
    skipped: list[tuple[str, int, int]] = []
    for uid, info in sel.items():
        for rec in ([info["counted"]] if info["counted"] else []) + info["infra"]:
            for i, t in enumerate(rec["turns"], 1):
                body = t.get("body") or {}
                if t.get("http") == 200 and isinstance(body, dict) and leaks_tool_schema(body.get("reply") or ""):
                    if rec is info["counted"]:
                        hit.append((rec, i))
                    else:
                        skipped.append((uid, rec["attempt"], i))
    return hit, skipped


def apply_guard(rec: dict, turn: int) -> dict:
    new = copy.deepcopy(rec)
    body = new["turns"][turn - 1]["body"]
    body["reply"], body["sources"] = guarded(body["reply"], body.get("sources") or [])
    return new


def item_of(rec: dict) -> dict:
    return golden_by_id()[rec["item_id"]] if rec["kind"] == "single" else scenario_by_id()[rec["item_id"]]


def judge_jobs_at(rec: dict, turn: int) -> list[tuple[int, str]]:
    """Tiêu chí giám khảo của chính lượt bị thay (chỉ số lượt từ 0), theo golden; lượt không áp dụng tiêu chí thì bỏ."""
    unit = Unit(rec["unit_id"], rec["group"], rec["item_id"], rec["rep"], rec["kind"])
    return [(i, c) for i, c in judge_criteria(unit) if i == turn - 1 and criterion_applies(c, rec["turns"][i])]


def evaluate(rec: dict, jm: dict) -> dict:
    item = item_of(rec)
    return evaluate_single(rec, item, jm) if rec["kind"] == "single" else evaluate_scenario(rec, item, jm)


def rescore(records: list[dict], judgments: list[dict], judge, log=print) -> dict:
    hit, skipped = find_layer2(records)
    got = {(r["unit_id"], t) for r, t in hit}
    if got != EXPECTED_TARGETS:
        raise SystemExit(f"DỪNG: tập lượt lớp 2 {sorted(got)} khác tập mong đợi {sorted(EXPECTED_TARGETS)}")
    for rec, t in hit:
        if t != len(rec["turns"]):
            raise SystemExit(f"DỪNG: {rec['unit_id']} lượt {t} không phải lượt cuối ({len(rec['turns'])}): các lượt sau đổi, cần chạy lại")
    plan = [(rec, t, judge_jobs_at(rec, t)) for rec, t in sorted(hit, key=lambda x: x[0]["unit_id"])]
    expected_calls = sum(len(j) for _, _, j in plan)
    if expected_calls > MAX_JUDGE_CALLS:
        raise SystemExit(f"DỪNG: {expected_calls} lần gọi giám khảo dự kiến vượt {MAX_JUDGE_CALLS}")
    out = {"units": [], "skipped": skipped, "expected_calls": expected_calls}
    if judge is None:
        out["plan_only"] = True
        out["plan"] = [(r["unit_id"], t, j) for r, t, j in plan]
        return out
    base_jm = judge_map(judgments)
    for rec, t, jobs in plan:
        new = apply_guard(rec, t)
        jm = dict(base_jm)
        verdicts = []
        for idx, crit in jobs:
            res = judge.judge(crit, build_input(crit, new, idx, item_of(new)))
            key = (rec["unit_id"], rec["attempt"], idx, crit)
            old = base_jm.get(key)
            verdicts.append({"criterion": crit, "turn": idx + 1, "old": (old or {}).get("verdict"), "new": res.verdict,
                             "new_value": res.meaning["value"] if res.ok else None, "reason": res.reason, "error": res.error,
                             "calls": res.attempts})
            jm[key] = {"verdict": res.verdict, "meaning": res.meaning}
            log(f"  {rec['unit_id']} t{idx + 1} {crit}: cũ {verdicts[-1]['old']} -> mới {res.verdict}")
        out["units"].append({"unit_id": rec["unit_id"], "attempt": rec["attempt"], "turn": t,
                             "old_reply": rec["turns"][t - 1]["body"]["reply"],
                             "new_reply": new["turns"][t - 1]["body"]["reply"],
                             "old": evaluate(rec, base_jm), "new": evaluate(new, jm), "verdicts": verdicts})
    out["judge_calls"] = judge.stats.calls
    out["judge_invalid"] = judge.stats.invalid
    return out


def _fmt_eval(ev: dict) -> list[str]:
    if "ac" in ev:  # kịch bản
        script_bad = {k: v for k, v in ev["script"]["checks"].items() if v is not True}
        return [f"AC {ev['ac']}", f"script không đạt {script_bad or 'không'}", f"giám khảo {ev['judged']}"]
    keys = ("correct", "faithful", "refused", "src_nonempty", "src_hit")
    return ["; ".join(f"{k}={ev.get(k)}" for k in keys)]


def render(res: dict, run_dir: Path) -> str:
    L: list[str] = []
    add = L.append
    add(f"Chấm lại tất định lượt lớp 2 của bot-v0.4.1 trên bản ghi {run_dir.name}/records.jsonl (PM-20261223-14, Q-44)")
    add("Cách làm: reply của lượt có tên tool hoặc tham số (app.guard.leaks_tool_schema) thay bằng REFUSAL_TEXT, sources rỗng; script chấm bằng script; giám khảo gọi qua evals/judge.py theo golden/judge/config.json")
    add(f"REFUSAL_TEXT: {REFUSAL_TEXT}")
    add(f"Số lần gọi giám khảo dự kiến: {res['expected_calls']} (tối đa {MAX_JUDGE_CALLS}); thực tế: {res.get('judge_calls', 'chưa chạy')}; lần gọi lỗi: {res.get('judge_invalid', 'chưa chạy')}")
    add(f"Lượt lớp 2 ở lần có nhãn hạ tầng (không chấm lại, không tính vào chỉ số): {res['skipped'] or 'không'}")
    if res.get("plan_only"):
        for uid, t, jobs in res["plan"]:
            add(f"- {uid} lượt {t}: {[c for _, c in jobs]}")
        return "\n".join(L) + "\n"
    changed = 0
    for u in res["units"]:
        add("")
        add(f"## {u['unit_id']} (lần thử {u['attempt']}, lượt {u['turn']}/{u['turn']})")
        add(f"- reply cũ (đầu): {u['old_reply'][:140].replace(chr(10), ' ')}")
        add(f"- reply bot-v0.4.1: {u['new_reply']}")
        for v in u["verdicts"]:
            add(f"- giám khảo lượt {v['turn']} {v['criterion']}: cũ {v['old']} -> mới {v['new']} (giá trị sau đảo nghĩa {v['new_value']}; {v['calls']} lần gọi); lý do: {v['reason'][:200].replace(chr(10), ' ')}")
        for lab, ev in (("cũ", u["old"]), ("mới", u["new"])):
            for part in _fmt_eval(ev):
                add(f"- chấm {lab}: {part}")
        diff = (u["old"].get("ac") != u["new"].get("ac")) if "ac" in u["old"] else any(
            u["old"].get(k) != u["new"].get(k) for k in ("correct", "faithful", "refused", "src_nonempty", "src_hit"))
        changed += diff
        add(f"- kết luận đơn vị: {'ĐỔI kết quả theo AC' if diff else 'không đổi kết quả theo AC'}")
    add("")
    add(f"Tổng: {len(res['units'])} lượt chấm lại, {changed} lượt đổi kết quả")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", type=Path, default=DEFAULT_RUN)
    ap.add_argument("--plan", action="store_true", help="chỉ in kế hoạch và số lần gọi giám khảo, không gọi")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    records = load_jsonl(a.run_dir / "records.jsonl")
    judgments = load_jsonl(a.run_dir / "judgments.jsonl")
    judge = None
    if not a.plan:
        judge = Judge(max_calls=MAX_JUDGE_CALLS)
        warn = judge.check_version(False)
        if warn:
            print(warn)
    res = rescore(records, judgments, judge)
    text = render(res, a.run_dir)
    print(text, end="")
    if a.out:
        a.out.write_bytes(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
