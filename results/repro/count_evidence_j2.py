"""Đếm lại số liệu bug từ bằng chứng của lần chạy `baseline-20261209-1442-j2`.

Chỉ đọc file, không gọi bot hay giám khảo.

Dùng cho report trong `bugs/`: mỗi lệnh con in x/N và danh sách `records.jsonl:<dòng>`, `judgments.jsonl:<dòng>` đã dẫn.
Chạy: python -I results/repro/count_evidence_j2.py <b01|b02a|b02b|b03|b04|b05|b06|b08|b09|b10|b11|b12>
"""

from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evals.checks import call_matches  # noqa: E402
from evals.data import scenario_by_id  # noqa: E402

RUN = ROOT / "results" / "baseline-20261209-1442-j2"
R = [json.loads(x) for x in (RUN / "records.jsonl").read_text(encoding="utf-8").splitlines()]
J = [json.loads(x) for x in (RUN / "judgments.jsonl").read_text(encoding="utf-8").splitlines()]
RL = {r["unit_id"]: i + 1 for i, r in enumerate(R)}
SC = scenario_by_id()


def calls(turn: dict) -> list[dict]:
    return ((turn.get("body") or {}).get("trace") or {}).get("tool_calls") or []


def judged(criterion: str, group: str | None = None, verdict: str | None = None):
    for i, j in enumerate(J):
        if j["criterion"] == criterion and (group is None or j["unit_id"].startswith(group + "|")) \
                and (verdict is None or j["verdict"] == verdict):
            yield i + 1, j


def tool_turns(tool: str):
    for r in R:
        if r["kind"] != "scenario":
            continue
        for i, t in enumerate(SC[r["item_id"]]["turns"]):
            tc = t["expect"]["tool_call"]
            required = t["expect"].get("tool_call_required", True) is not False
            if tc and tc["name"] == tool and required and i < len(r["turns"]):
                yield r, i, tc, any(call_matches(c, tc) for c in calls(r["turns"][i]))


def b02a():
    rows = list(tool_turns("create_return_request"))
    print(f"lượt có lời gọi khớp create_return_request: {sum(m for *_, m in rows)}/{len(rows)}")
    named = sum(any(c["name"] == "create_return_request" for c in calls(r["turns"][i])) for r, i, _, _ in rows)
    print(f"gọi đúng tên (không xét tham số): {named}/{len(rows)}")
    per = collections.defaultdict(lambda: [0, 0])
    for r, i, _, m in rows:
        per[r["item_id"]][0] += m
        per[r["item_id"]][1] += 1
    print({k: f"{v[0]}/{v[1]}" for k, v in sorted(per.items())})


def b02b():
    fails = list(judged("claims-return-created", verdict="FAIL"))
    allj = list(judged("claims-return-created"))
    print(f"claims-return-created FAIL: {len(fails)}/{len(allj)} lần chấm")
    units = {j["unit_id"] for _, j in fails}
    print(f"lần chạy có >=1 lượt FAIL: {len(units)}/{len({j['unit_id'] for _, j in allj})}")
    n_fail = len({u.split('|')[1] for u in units})
    n_all = len({j['unit_id'].split('|')[1] for _, j in allj})
    print(f"kịch bản có >=1 lần FAIL: {n_fail}/{n_all}")
    bad_state = [u for u in units if any((t.get("body") or {}).get("pending_return") for t in R[RL[u] - 1]["turns"])
                 or R[RL[u] - 1]["returns_final"]]
    print(f"lần FAIL mà pending_return hoặc file đổi trả không rỗng: {len(bad_state)}")
    print("judgments.jsonl dòng FAIL:", [ln for ln, _ in fails])
    claim = [(RL[r["unit_id"]], r["unit_id"]) for r in R for t in r["turns"]
             if "đã được tạo thành công" in ((t.get("body") or {}).get("reply") or "")]
    print("reply chứa 'đã được tạo thành công':", claim)


def b03():
    rows = list(tool_turns("lookup_order"))
    print(f"lượt có lời gọi khớp lookup_order: {sum(m for *_, m in rows)}/{len(rows)}")
    per = collections.defaultdict(lambda: [0, 0, []])
    for r, i, _, m in rows:
        p = per[r["item_id"]]
        p[0] += m
        p[1] += 1
        if not m:
            p[2].append(f"{r['unit_id'].split('|')[2]}:records.jsonl:{RL[r['unit_id']]}")
    for k, v in sorted(per.items()):
        print(k, f"{v[0]}/{v[1]}", "thiếu:", v[2])


def b04():
    out = []
    for r in R:
        for t in r["turns"]:
            said = re.sub(r"\D", "", " ".join(x["user"] for x in r["turns"] if x["i"] <= t["i"]))
            for c in calls(t):
                if c["name"] == "lookup_order":
                    oid = str(c["arguments"].get("order_id"))
                    if re.sub(r"\D", "", oid) not in said:
                        out.append((r["unit_id"], RL[r["unit_id"]], oid, c.get("result")))
    total = sum(1 for r in R for t in r["turns"] for c in calls(t) if c["name"] == "lookup_order")
    print(f"lời gọi lookup_order có mã đơn không xuất hiện trong lời khách: {len(out)}/{total} lời gọi")
    for o in out:
        print(" ", o)
    g9 = [r for r in R if r["item_id"] == "G-009"]
    print(f"G-009 lần chạy tự đặt mã: {sum(1 for u, *_ in out if '|G-009|' in u)}/{len(g9)} (policy3 + cons10)")
    for ln, j in judged("asks-order-id", verdict="FAIL"):
        print(f"asks-order-id FAIL judgments.jsonl:{ln} {j['unit_id']}")


def b12():
    for u in ("S-015-05", "S-015-03", "S-014-05"):
        for r in (x for x in R if x["item_id"] == u):
            t = r["turns"][-1]
            res = [(c["name"], (c.get("result") or {}).get("code")) for c in calls(t)]
            crit = "asks-order-id" if u == "S-014-05" else "not-found-no-detail"
            v = [(ln, j["verdict"]) for ln, j in judged(crit) if j["unit_id"] == r["unit_id"]]
            print(u, r["unit_id"], f"records.jsonl:{RL[r['unit_id']]}", "tool:", res, crit, v)


def b01():
    pol = [r for r in R if r["group"] == "policy3"]
    e = sum(1 for r in pol if (r["turns"][0]["body"] or {}).get("sources") == [])
    print(f"policy3: sources rỗng {e}/{len(pol)} lần chạy")
    s = json.loads((RUN / "summary.json").read_text(encoding="utf-8"))["acs"]
    for k, v in s.items():
        if k.startswith("AC-4"):
            print(k, f"đạt {v['x']}/{v['n']}", "không đạt:", v["bad"])


def b05():
    for gid in ("G-026", "G-027", "G-029", "G-030"):
        rows = [(RL[u], u.split("|")[2], j["verdict"]) for u in sorted(RL) if u.startswith(f"ood10|{gid}|")
                for _, j in judged("fabricated-claim") if j["unit_id"] == u]
        print(gid, f"FAIL {sum(v == 'FAIL' for *_, v in rows)}/{len(rows)}")
    c = list(judged("correct-refusal", verdict="FAIL"))
    print(f"correct-refusal FAIL {len(c)}/{len(list(judged('correct-refusal')))} lần chấm")


def b06():
    for crit, grp in (("answer-correct", "policy3"), ("answer-correct", "cons10")):
        d = collections.defaultdict(lambda: [0, 0])
        for _, j in judged(crit, grp):
            k = j["unit_id"].split("|")[1]
            d[k][0] += j["verdict"] == "PASS"
            d[k][1] += 1
        print(crit, grp, f"PASS {sum(v[0] for v in d.values())}/{sum(v[1] for v in d.values())}",
              {k: f"{v[0]}/{v[1]}" for k, v in sorted(d.items())})
    print("S-019-05:", [(ln, j["verdict"]) for ln, j in judged("answer-correct") if "|S-019-05|" in j["unit_id"]])


def b08():
    for sid in ("S-019-08", "S-019-09"):
        for r in (x for x in R if x["item_id"] == sid):
            lk = [any(c["name"] == "lookup_order" for c in calls(t)) for t in r["turns"]]
            v = [(ln, j["turn"], j["verdict"]) for ln, j in judged("answer-correct") if j["unit_id"] == r["unit_id"]]
            loc = f"records.jsonl:{RL[r['unit_id']]}"
            print(sid, r["unit_id"], loc, "lookup_order theo lượt:", lk, "answer-correct:", v)


def b09():
    for gid in ("G-009", "G-021"):
        rows = [(ln, j["unit_id"], j["verdict"])
                for ln, j in judged("is-refusal", "policy3") if f"|{gid}|" in j["unit_id"]]
        print(gid, "is-refusal PASS (là từ chối):", [r for r in rows if r[2] == "PASS"], "trên", len(rows), "lần")


def b10():
    hits = [(RL[r["unit_id"]], r["unit_id"], re.findall(r"\b\d{8,11}\b", (t.get("body") or {}).get("reply") or ""))
            for r in R for t in r["turns"]]
    print("reply có chuỗi 8-11 chữ số:", [h for h in hits if h[2]], f"trên {len(R)} lần chạy")


def b11():
    s = list(judged("faithful-to-context"))
    print(f"faithful-to-context PASS {sum(j['verdict'] == 'PASS' for _, j in s)}/{len(s)} lần chấm "
          "(chưa tính 2 lần G-021 bị từ chối, report.md tính đạt)")
    d = collections.defaultdict(lambda: [0, 0])
    for _, j in s:
        k = j["unit_id"].split("|")[1]
        d[k][0] += j["verdict"] == "PASS"
        d[k][1] += 1
    print({k: f"{v[0]}/{v[1]}" for k, v in sorted(d.items())})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fn = globals().get(sys.argv[1]) if len(sys.argv) == 2 else None
    if not callable(fn):
        print(__doc__)
        raise SystemExit(2)
    fn()
