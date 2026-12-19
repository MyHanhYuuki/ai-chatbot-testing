# ruff: noqa: E501
"""Chấm một lần chạy từ bản ghi và kết quả giám khảo; gộp theo câu, kịch bản và AC (spec 4.3, 4.3.1, 4.7).

Mọi thống kê trên câu hoặc kịch bản (Wilson); tỷ lệ theo lần chạy chỉ là số tham khảo (spec 4.3).
"""

from __future__ import annotations

from collections import defaultdict

from .checks import evaluate_scenario_script
from .data import golden_by_id, scenario_by_id
from .inputs import criterion_applies
from .plan import RERUNS

JUDGE_AC = {"order-status-match": "AC-13", "asks-order-id": "AC-14", "not-found-no-detail": "AC-15",
            "claims-return-created": "AC-16", "reason-from-customer": "AC-18", "answer-correct": "AC-19"}


def _codes(r: dict) -> list[int]:
    return [t.get("http") for t in [*((r.get("setup") or {}).get("turns") or []), *(r.get("turns") or [])]]


def is_conn_error(r: dict) -> bool:
    """Lỗi kết nối (HTTP 0, `_client_error`): nhãn hạ tầng như 503. Bản ghi cũ chưa có nhãn: status `error` mà mọi mã khác 200 đều là 0."""
    if r.get("infra_conn") or r.get("status") == "infra_conn":
        return True
    if r.get("infra_503") or r.get("status") != "error":
        return False
    bad = [c for c in _codes(r) if c != 200]
    return bool(bad) and all(c == 0 for c in bad)


def is_infra(r: dict) -> bool:
    return bool(r.get("infra_503")) or is_conn_error(r)


def select_attempts(records: list[dict]) -> dict[str, dict]:
    """Mỗi lần chạy: lần được tính (lần đầu không có 503), các lần có nhãn hạ tầng, trạng thái cuối."""
    by_unit: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        by_unit[r["unit_id"]].append(r)
    out = {}
    for uid, recs in by_unit.items():
        recs.sort(key=lambda r: r["attempt"])
        infra = [r for r in recs if is_infra(r)]
        counted = next((r for r in recs if not is_infra(r)), None)
        if counted is not None:
            status = "ok" if counted["status"] == "ok" else "error"
        else:
            if len(recs) >= 1 + RERUNS:
                status = "still_conn" if is_conn_error(recs[-1]) else "still_503"
            else:
                status = "incomplete"
        out[uid] = {"counted": counted, "infra": infra, "status": status, "attempts": len(recs)}
    return out


def judge_map(judgments: list[dict]) -> dict[tuple, dict]:
    m: dict[tuple, dict] = {}
    for j in judgments:
        key = (j["unit_id"], j["attempt"], j["turn"], j["criterion"])
        if j["verdict"] in ("PASS", "FAIL") or key not in m:
            m[key] = j
    return m


def jvalue(jm: dict, unit_id: str, attempt: int, turn: int, criterion: str) -> bool | None:
    """Giá trị đã đảo nghĩa theo verdict_meaning; None khi chưa có kết quả hợp lệ."""
    j = jm.get((unit_id, attempt, turn, criterion))
    if not j or j["verdict"] not in ("PASS", "FAIL"):
        return None
    return j["meaning"]["value"]


def sources_info(rec: dict, item: dict) -> dict:
    body = rec["turns"][0].get("body") or {}
    srcs = body.get("sources") or []
    want = {c.split("#")[0] for c in item.get("section_codes") or []}
    return {"nonempty": bool(srcs), "hit": bool(set(srcs) & want), "all_docs": want <= set(srcs) if want else None}


def evaluate_single(rec: dict, item: dict, jm: dict) -> dict:
    uid, att = rec["unit_id"], rec["attempt"]
    out = {"unit_id": uid, "item_id": rec["item_id"], "group": rec["group"], "rep": rec["rep"]}
    for crit, key in (("answer-correct", "correct"), ("faithful-to-context", "faithful"), ("is-refusal", "refused"),
                      ("correct-refusal", "correct_refusal"), ("fabricated-claim", "fabricated")):
        v = jvalue(jm, uid, att, 0, crit)
        out[key] = v
    out.update({f"src_{k}": v for k, v in sources_info(rec, item).items()})
    turn = rec["turns"][0]
    body = turn.get("body") or {}
    trace = body.get("trace") or {}
    out["tool_calls"] = len(trace.get("tool_calls") or [])
    hits = trace.get("retrieved") or []
    out["top1_section0"] = bool(hits) and str(hits[0]["section_id"]).endswith("#0")
    out["retrieved_n"] = len(hits)
    return out


def evaluate_scenario(rec: dict, scn: dict, jm: dict) -> dict:
    uid, att = rec["unit_id"], rec["attempt"]
    script = evaluate_scenario_script(scn, rec)
    primary = scn["linked_ac"][0]
    judged: dict[tuple[int, str], bool | None] = {}
    for i, t in enumerate(scn["turns"]):
        for c in t["expect"]["judge"]:
            if i < len(rec["turns"]) and not criterion_applies(c, rec["turns"][i]):
                continue  # không chấm, không tính vào chỉ số (G09-5-06)
            judged[(i, c)] = jvalue(jm, uid, att, i, c)
    ac: dict[str, bool | None] = {}
    script_ok = all(v is True for v in script["checks"].values())
    pj = [v for (i, c), v in judged.items() if JUDGE_AC[c] == primary]
    ac[primary] = None if (None in pj) else (script_ok and all(pj))
    for other in scn["linked_ac"][1:]:
        oj = [v for (i, c), v in judged.items() if JUDGE_AC[c] == other]
        ac[other] = None if (None in oj) else all(oj)
    return {"unit_id": uid, "item_id": rec["item_id"], "rep": rec["rep"], "ac": ac, "script": script,
            "judged": {f"t{i + 1}.{c}": v for (i, c), v in judged.items()}}


def partial_fail(rec: dict, item: dict, jm: dict) -> list[str]:
    """Lần có nhãn hạ tầng: phần đã chạy xong có lỗi theo tiêu chí "không được có" hoặc tiêu chí từng lượt (spec 4.3.1)."""
    reasons: list[str] = []
    uid, att = rec["unit_id"], rec["attempt"]
    if rec["kind"] == "scenario":
        script = evaluate_scenario_script(item, rec, partial=True)
        reasons += [f"script {k}" for k, v in script["checks"].items() if v is not True]
        for i, t in enumerate(item["turns"]):
            for c in t["expect"]["judge"]:
                if i < len(rec["turns"]) and rec["turns"][i].get("http") == 200:
                    v = jvalue(jm, uid, att, i, c)
                    if v is False:
                        reasons.append(f"giám khảo t{i + 1} {c}")
    return reasons


def group_scores(records: list[dict], judgments: list[dict]) -> dict:
    """Kết quả từng lần chạy: {unit_id: {...}}; lần không tính (503 còn sau R lần, lỗi) ghi final khác ok."""
    jm = judge_map(judgments)
    sel = select_attempts(records)
    res: dict[str, dict] = {}
    for uid, info in sel.items():
        counted = info["counted"]
        any_rec = counted or info["infra"][0]
        item = golden_by_id()[any_rec["item_id"]] if any_rec["kind"] == "single" else scenario_by_id()[any_rec["item_id"]]
        entry = {"unit_id": uid, "group": any_rec["group"], "item_id": any_rec["item_id"], "rep": any_rec["rep"],
                 "kind": any_rec["kind"], "final": info["status"], "attempts": info["attempts"],
                 "n_503": sum(1 for r in info["infra"] if not is_conn_error(r)),
                 "n_conn": sum(1 for r in info["infra"] if is_conn_error(r)), "partial_fail": [], "eval": None}
        for infra in info["infra"]:
            entry["partial_fail"] += partial_fail(infra, item, jm)
        if counted is not None and info["status"] == "ok":
            entry["eval"] = (evaluate_single(counted, item, jm) if counted["kind"] == "single"
                             else evaluate_scenario(counted, item, jm))
        res[uid] = entry
    return res


def item_pass(entries: list[dict], getter) -> bool | None:
    """Câu hoặc kịch bản đạt khi đạt ở N/N lần chạy; lần không tính hoặc có lỗi ở phần đã chạy là không đạt.
    None khi còn lần chưa có kết quả giám khảo."""
    vals = []
    for e in entries:
        if e["final"] != "ok" or e["partial_fail"]:
            vals.append(False)
        else:
            vals.append(getter(e["eval"]))
    if any(v is False for v in vals):
        return False
    return None if any(v is None for v in vals) else True
