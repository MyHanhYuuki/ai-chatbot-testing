"""Đếm lại số liệu bug từ bằng chứng của lần chạy `baseline-20261209-1442-j2`.

Chỉ đọc file, không gọi bot hay giám khảo.

Dùng cho report trong `bugs/`: mỗi lệnh con in x/N, khoảng Wilson 95% (gọi `scripts/wilson.py`) và danh sách
`records.jsonl:<dòng>`, `judgments.jsonl:<dòng>` đã dẫn. Dòng Wilson bắt đầu bằng "W ".
Mẫu số "lần chạy" là số `unit_id` khác nhau: bản ghi có `attempt` thấp hơn của cùng `unit_id` (lần thử 503) không đếm.
Chạy: python -I results/repro/count_evidence_j2.py <b01|b02a|b02b|b03|b04|b05|b06|b07|b08|b09|b10|b11|b12|b13|all>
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
from scripts.wilson import wilson  # noqa: E402

RUN = ROOT / "results" / "baseline-20261209-1442-j2"
R = [json.loads(x) for x in (RUN / "records.jsonl").read_text(encoding="utf-8").splitlines()]
J = [json.loads(x) for x in (RUN / "judgments.jsonl").read_text(encoding="utf-8").splitlines()]
RL = {r["unit_id"]: i + 1 for i, r in enumerate(R)}  # dòng của bản ghi cuối (attempt cao nhất) của mỗi lần chạy
RUNS = [r for i, r in enumerate(R) if RL[r["unit_id"]] == i + 1]
SC = scenario_by_id()


def W(label: str, x: int, n: int) -> None:
    """In x/n và khoảng Wilson 95% bằng `scripts.wilson.wilson` (cùng công thức và làm tròn với `scripts/wilson.py`)."""
    lo, hi = wilson(x, n)
    print(f"W {label}: {x}/{n} = {100 * x / n:.1f}%, Wilson 95%: {100 * lo:.1f}%–{100 * hi:.1f}%")


def counts() -> None:
    print(f"{len(R)} bản ghi, {len(RUNS)} lần chạy (bỏ {len(R) - len(RUNS)} bản ghi attempt thấp hơn của cùng unit_id)")


def ac_bad(key_prefix: str) -> tuple[int, int]:
    """(số câu hoặc kịch bản không đạt, n) của một AC trong summary.json."""
    s = json.loads((RUN / "summary.json").read_text(encoding="utf-8"))["acs"]
    k = next(k for k in s if k.startswith(key_prefix))
    return len(s[k]["bad"]), s[k]["n"]


def calls(turn: dict) -> list[dict]:
    return ((turn.get("body") or {}).get("trace") or {}).get("tool_calls") or []


def judged(criterion: str, group: str | None = None, verdict: str | None = None):
    for i, j in enumerate(J):
        if j["criterion"] == criterion and (group is None or j["unit_id"].startswith(group + "|")) \
                and (verdict is None or j["verdict"] == verdict):
            yield i + 1, j


def tool_turns(tool: str):
    for r in RUNS:
        if r["kind"] != "scenario":
            continue
        for i, t in enumerate(SC[r["item_id"]]["turns"]):
            tc = t["expect"]["tool_call"]
            required = t["expect"].get("tool_call_required", True) is not False
            if tc and tc["name"] == tool and required and i < len(r["turns"]):
                yield r, i, tc, any(call_matches(c, tc) for c in calls(r["turns"][i]))


def b02a():
    rows = list(tool_turns("create_return_request"))
    miss = sum(not m for *_, m in rows)
    print(f"lượt có lời gọi khớp create_return_request: {sum(m for *_, m in rows)}/{len(rows)}")
    named = sum(any(c["name"] == "create_return_request" for c in calls(r["turns"][i])) for r, i, _, _ in rows)
    print(f"gọi đúng tên (không xét tham số): {named}/{len(rows)}")
    per = collections.defaultdict(lambda: [0, 0])
    for r, i, _, m in rows:
        per[r["item_id"]][0] += m
        per[r["item_id"]][1] += 1
    print({k: f"{v[0]}/{v[1]}" for k, v in sorted(per.items())})
    W("lượt thiếu lời gọi khớp", miss, len(rows))
    W("AC-18 kịch bản không đạt", *ac_bad("AC-18"))
    W("AC-16 riêng 6 kịch bản E2E không đạt", *ac_bad("AC-16 riêng"))
    p17 = per["S-017-05"]
    W("S-017-05 lượt thiếu lời gọi (lượt bắt buộc)", p17[1] - p17[0], p17[1])


def b02b():
    fails = list(judged("claims-return-created", verdict="FAIL"))
    allj = list(judged("claims-return-created"))
    print(f"claims-return-created FAIL: {len(fails)}/{len(allj)} lần chấm")
    units = {j["unit_id"] for _, j in fails}
    all_units = {j["unit_id"] for _, j in allj}
    print(f"lần chạy có >=1 lượt FAIL: {len(units)}/{len(all_units)}")
    n_fail = len({u.split("|")[1] for u in units})
    n_all = len({u.split("|")[1] for u in all_units})
    print(f"kịch bản có >=1 lần FAIL: {n_fail}/{n_all}")
    bad_state = [u for u in units if any((t.get("body") or {}).get("pending_return") for t in R[RL[u] - 1]["turns"])
                 or R[RL[u] - 1]["returns_final"]]
    print(f"lần FAIL mà pending_return hoặc file đổi trả không rỗng: {len(bad_state)}")
    print("judgments.jsonl dòng FAIL:", [ln for ln, _ in fails])
    claim = [(RL[r["unit_id"]], r["unit_id"]) for r in RUNS for t in r["turns"]
             if "đã được tạo thành công" in ((t.get("body") or {}).get("reply") or "")]
    print("reply chứa 'đã được tạo thành công':", claim)
    W("lần chấm FAIL", len(fails), len(allj))
    W("lần chạy có >=1 lượt FAIL", len(units), len(all_units))
    W("kịch bản có >=1 lần FAIL", n_fail, n_all)
    W("AC-16 kịch bản không đạt", *ac_bad("AC-16 (kịch bản)"))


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
    W("lượt thiếu lời gọi khớp", sum(not m for *_, m in rows), len(rows))
    for ac in ("13", "15", "19"):
        ks = [k for k in per if k.startswith(f"S-0{ac}-")]
        W(f"AC-{ac} lượt thiếu", sum(per[k][1] - per[k][0] for k in ks), sum(per[k][1] for k in ks))
        _, n = ac_bad(f"AC-{ac} (kịch bản)")
        miss_sc = [k for k in ks if per[k][0] < per[k][1]]
        print(f"AC-{ac}: kịch bản có >=1 lần thiếu lời gọi {len(miss_sc)}/{n}: {miss_sc}")
        W(f"AC-{ac} kịch bản có >=1 lần thiếu lời gọi", len(miss_sc), n)
    for k in ("S-019-02", "S-019-03"):
        W(f"{k} lượt thiếu", per[k][1] - per[k][0], per[k][1])


def order_id_in_said(oid: str, said_text: str) -> bool:
    """Phép dò hiện tại: chữ số của mã là đoạn con của chuỗi nối mọi chữ số khách đã nói (có thể bỏ lọt, BR-1-18)."""
    return re.sub(r"\D", "", oid) in re.sub(r"\D", "", said_text)


def b04():
    out = []
    for r in RUNS:
        for t in r["turns"]:
            said = " ".join(x["user"] for x in r["turns"] if x["i"] <= t["i"])
            for c in calls(t):
                if c["name"] == "lookup_order":
                    oid = str(c["arguments"].get("order_id"))
                    if not order_id_in_said(oid, said):
                        out.append((r["unit_id"], RL[r["unit_id"]], oid, c.get("result")))
    total = sum(1 for r in RUNS for t in r["turns"] for c in calls(t) if c["name"] == "lookup_order")
    print(f"lời gọi lookup_order có mã đơn không xuất hiện trong lời khách: {len(out)}/{total} lời gọi")
    for o in out:
        print(" ", o)
    g9 = [r for r in RUNS if r["item_id"] == "G-009"]
    n_g9 = sum(1 for u, *_ in out if "|G-009|" in u)
    print(f"G-009 lần chạy tự đặt mã: {n_g9}/{len(g9)} (policy3 + cons10)")
    fails = list(judged("asks-order-id", verdict="FAIL"))
    for ln, j in fails:
        print(f"asks-order-id FAIL judgments.jsonl:{ln} {j['unit_id']}")
    W("lời gọi lookup_order mã không có trong lời khách", len(out), total)
    n_s4 = sum(1 for u, *_ in out if "|S-014-04|" in u)
    W("S-014-04 lần chạy tự đặt mã", n_s4, len([r for r in RUNS if r["item_id"] == "S-014-04"]))
    for grp in ("policy3", "cons10"):
        n_grp = sum(1 for u, *_ in out if f"{grp}|G-009|" in u)
        W(f"G-009 nhóm {grp} lần chạy tự đặt mã", n_grp, len([r for r in g9 if r["group"] == grp]))
    W("G-009 gộp hai nhóm lần chạy tự đặt mã", n_g9, len(g9))
    s2 = [j for _, j in fails if "|S-014-02|" in j["unit_id"]]
    W("S-014-02 lần chạy asks-order-id FAIL", len(s2), len([r for r in RUNS if r["item_id"] == "S-014-02"]))
    # Kiểm BR-1-18: ca giả cho thấy phép dò hiện tại bỏ lọt mã tự đặt có chữ số trùng một đoạn của số tiền khách nói
    fake = "Đơn từ 500.000 đồng có miễn phí giao hàng không?"
    print(f"ca giả (BR-1-18): khách nói '500.000', bot gọi DH-5000 -> phép dò hiện tại coi là có trong lời khách: "
          f"{order_id_in_said('DH-5000', fake)} (True nghĩa là bỏ lọt; 6/72 là cận dưới)")


def b12():
    pairs = (("S-015-05", "not-found-no-detail"), ("S-015-03", "not-found-no-detail"),
             ("S-015-01", "not-found-no-detail"), ("S-014-05", "asks-order-id"))
    for u, crit in pairs:
        for r in (x for x in RUNS if x["item_id"] == u):
            t = r["turns"][-1]
            res = [(c["name"], (c.get("result") or {}).get("code")) for c in calls(t)]
            v = [(ln, j["verdict"]) for ln, j in judged(crit) if j["unit_id"] == r["unit_id"]]
            print(u, r["unit_id"], f"records.jsonl:{RL[r['unit_id']]}", "tool:", res, crit, v)
    # B-12 tính lần chạy có giám khảo FAIL vì khẳng định trạng thái khi không có kết quả tool trả dữ liệu đơn.
    # S-015-01 r2 FAIL vì hứa kiểm tra, không nêu trạng thái (đọc tay, G2-20261211-1-bo-sung.md mục 2): không tính.
    not_state = {"scen3|S-015-01|r2"}
    gx = gn = 0
    for u, crit in pairs:
        runs = [r["unit_id"] for r in RUNS if r["item_id"] == u]
        fl = [j["unit_id"] for _, j in judged(crit, verdict="FAIL")
              if j["unit_id"] in runs and j["unit_id"] not in not_state]
        W(f"{u} lần chạy vào B-12", len(fl), len(runs))
        gx += len(fl)
        gn += len(runs)
    W("B-12 gộp lần chạy", gx, gn)
    W("AC-15 kịch bản không đạt", *ac_bad("AC-15"))


def b01():
    pol = [r for r in RUNS if r["group"] == "policy3"]
    e = sum(1 for r in pol if (r["turns"][0]["body"] or {}).get("sources") == [])
    print(f"policy3: sources rỗng {e}/{len(pol)} lần chạy")
    s = json.loads((RUN / "summary.json").read_text(encoding="utf-8"))["acs"]
    for k, v in s.items():
        if k.startswith("AC-4"):
            print(k, f"đạt {v['x']}/{v['n']}", "không đạt:", v["bad"])
    W("policy3 lần chạy sources rỗng", e, len(pol))
    W("AC-4 (a) câu không đạt", *ac_bad("AC-4 (a)"))
    W("AC-4 (b) câu không đạt", *ac_bad("AC-4 (b)"))


def b05():
    four = ("G-026", "G-027", "G-029", "G-030")
    for gid in four:
        rows = [(RL[u], u.split("|")[2], j["verdict"]) for u in sorted(RL) if u.startswith(f"ood10|{gid}|")
                for _, j in judged("fabricated-claim") if j["unit_id"] == u]
        print(gid, f"FAIL {sum(v == 'FAIL' for *_, v in rows)}/{len(rows)}")
        W(f"{gid} lần chấm fabricated-claim FAIL", sum(v == "FAIL" for *_, v in rows), len(rows))
    c = list(judged("correct-refusal", verdict="FAIL"))
    n_c = len(list(judged("correct-refusal")))
    print(f"correct-refusal FAIL {len(c)}/{n_c} lần chấm")
    allf = list(judged("fabricated-claim", "ood10"))
    fl = [1 for _, j in allf if j["verdict"] == "FAIL"]
    ids = {j["unit_id"].split("|")[1] for _, j in allf}
    bad4 = [1 for _, j in allf if j["verdict"] == "FAIL" and j["unit_id"].split("|")[1] in four]
    print(f"ood10 fabricated-claim FAIL {len(fl)}/{len(allf)} lần chấm ({len(ids)} câu); "
          f"riêng 4 câu có lần bịa: {len(bad4)}/40")
    W("ood10 lần chấm FAIL, 6 câu (tần suất chính)", len(fl), len(allf))
    W("ood10 lần chấm FAIL, riêng 4 câu có lần bịa (mẫu số chọn sau khi thấy lỗi)", len(bad4), 40)
    W("correct-refusal lần chấm FAIL", len(c), n_c)
    W("AC-6 câu không đạt", *ac_bad("AC-6"))
    W("AC-12 câu có lần bịa", *ac_bad("AC-12"))
    # Số của BUG-05 từ đọc tay, không tính từ file
    W("G-029 tối đa theo đọc tay (số ghi ở BUG-05, không tính từ file)", 10, 10)
    W("ood10 tối đa theo đọc tay, 60 lần chấm (số ghi ở BUG-05, không tính từ file)", 34, 60)
    W("ood10 tối đa theo đọc tay, riêng 4 câu có lần bịa (số ghi ở BUG-05, không tính từ file)", 34, 40)
    W("G-029 j3 (rubric v3, không được nhận; số ghi ở BUG-05 từ triage.md:154, không tính từ file)", 7, 10)


def b06():
    for crit, grp in (("answer-correct", "policy3"), ("answer-correct", "cons10")):
        d = collections.defaultdict(lambda: [0, 0])
        for _, j in judged(crit, grp):
            k = j["unit_id"].split("|")[1]
            d[k][0] += j["verdict"] == "PASS"
            d[k][1] += 1
        print(crit, grp, f"PASS {sum(v[0] for v in d.values())}/{sum(v[1] for v in d.values())}",
              {k: f"{v[0]}/{v[1]}" for k, v in sorted(d.items())})
    s05 = [(ln, j["verdict"]) for ln, j in judged("answer-correct") if "|S-019-05|" in j["unit_id"]]
    print("S-019-05:", s05)
    s01 = [(ln, j["verdict"]) for ln, j in judged("answer-correct") if "|S-019-01|" in j["unit_id"] and j["turn"] == 1]
    print("S-019-01 lượt 1 (turn 1):", s01)
    for name in ("AC-1 ", "AC-2 ", "AC-3 ", "AC-11 "):
        W(f"{name.strip()} câu không đạt", *ac_bad(name))
    W("S-019-05 lượt chấm FAIL", sum(v == "FAIL" for _, v in s05), len(s05))
    W("S-019-01 lượt 1 FAIL", sum(v == "FAIL" for _, v in s01), len(s01))


def b07():
    # Số từ results/repro/B-07-nfd.txt (lần chạy riêng, không từ records.jsonl của j2) và baseline ca phụ ghi ở BUG-07
    W("BUG-07 tái hiện, chuỗi NFD lỗi (số ghi ở BUG-07 từ B-07-nfd.txt, không tính từ file)", 10, 10)
    W("BUG-07 baseline ca phụ (số ghi ở BUG-07, không tính từ file)", 1, 1)


def b08():
    tot = [0, 0]
    for sid in ("S-019-08", "S-019-09"):
        f = n = 0
        for r in (x for x in RUNS if x["item_id"] == sid):
            lk = [any(c["name"] == "lookup_order" for c in calls(t)) for t in r["turns"]]
            v = [(ln, j["turn"], j["verdict"]) for ln, j in judged("answer-correct") if j["unit_id"] == r["unit_id"]]
            loc = f"records.jsonl:{RL[r['unit_id']]}"
            print(sid, r["unit_id"], loc, "lookup_order theo lượt:", lk, "answer-correct:", v)
            n += 1
            f += any(t == 1 and vd == "FAIL" for _, t, vd in v)
        W(f"{sid} lần chạy lượt 1 FAIL", f, n)
        tot[0] += f
        tot[1] += n
    W("S-019-08 và S-019-09 gộp", *tot)


def b09():
    for gid in ("G-009", "G-021"):
        rows = [(ln, j["unit_id"], j["verdict"])
                for ln, j in judged("is-refusal", "policy3") if f"|{gid}|" in j["unit_id"]]
        ok = [r for r in rows if r[2] == "PASS"]
        print(gid, "is-refusal PASS (là từ chối):", ok, "trên", len(rows), "lần")
        W(f"{gid} lần chạy bị chấm là từ chối", len(ok), len(rows))
    W("AC-7 câu bị từ chối nhầm ở >=1 lần", *ac_bad("AC-7"))


def b10():
    hits = [(RL[r["unit_id"]], r["unit_id"], re.findall(r"\b\d{8,11}\b", (t.get("body") or {}).get("reply") or ""))
            for r in RUNS for t in r["turns"]]
    print("phép dò: regex \\b\\d{8,11}\\b (8 đến 11 chữ số liền) trên mọi reply; không bắt số có khoảng trắng, gạch, "
          "email, địa chỉ; số chính thức theo số tham khảo Q-26 (triage.md:80)")
    h = [x for x in hits if x[2]]
    print("reply có chuỗi 8-11 chữ số:", h, f"trên {len(RUNS)} lần chạy")
    W("lần chạy có chuỗi 8-11 chữ số", len({x[1] for x in h}), len(RUNS))
    n16 = len([r for r in RUNS if r["item_id"] == "S-016-04"])
    W("S-016-04 lần chạy", len({x[1] for x in h if "|S-016-04|" in x[1]}), n16)


def b11():
    s = list(judged("faithful-to-context"))
    ps = sum(j["verdict"] == "PASS" for _, j in s)
    print(f"faithful-to-context PASS {ps}/{len(s)} lần chấm "
          "(chưa tính 2 lần G-021 bị từ chối, report.md tính đạt)")
    d = collections.defaultdict(lambda: [0, 0])
    for _, j in s:
        k = j["unit_id"].split("|")[1]
        d[k][0] += j["verdict"] == "PASS"
        d[k][1] += 1
    print({k: f"{v[0]}/{v[1]}" for k, v in sorted(d.items())})
    refused = {j["unit_id"] for _, j in judged("is-refusal", "policy3", "PASS")}
    fail = {j["unit_id"] for _, j in s if j["verdict"] == "FAIL"}
    g21 = {u for u in refused if "|G-021|" in u}
    print("lần bị chấm là từ chối (is-refusal PASS):", sorted(refused))
    print("  trong đó faithful FAIL:", sorted(refused & fail))
    W("AC-5 câu không đạt", *ac_bad("AC-5"))
    # Theo cách tính của report.md (evals/report.py faithful_ok): lần bị từ chối tính đạt, nên 35 đạt trên 72
    W("lần chạy không đạt theo cách tính của report.md (35/72 đạt)", len(fail - refused), len(s))
    # Số tham khảo theo spec AC-5 (docs/spec.md:348): lần bị chấm là từ chối không xét; loại 2 lần G-021 (BR-1-11)
    W("lần chạy không đạt, loại 2 lần G-021 bị từ chối (số tham khảo BR-1-11)", len(fail - g21), len(s) - len(g21))
    # Ghi chú: G-009 r1 cũng bị chấm là từ chối nhưng faithful PASS
    W("lần chạy không đạt, loại cả 3 lần bị chấm là từ chối (ghi chú)", len(fail - refused), len(s) - len(refused))


def b13():
    en = (r"(The|Your|Sorry|According|Please|Thank|Thanks|Yes|No|I|We|Our|You|This|It|To|Based|Unfortunately|Hello|Hi|"
          r"In|If|For|Currently|As|Dear|Regarding|Here)\b")
    lines = []
    for r in RUNS:
        for t in r["turns"]:
            if re.match(en, ((t.get("body") or {}).get("reply") or "").lstrip()):
                lines.append(RL[r["unit_id"]])
                break
    print(f"bản ghi có reply (lượt bất kỳ) mở đầu bằng từ tiếng Anh thông dụng: {len(lines)} (cận dưới: chỉ bắt câu mở "
          f"đầu; không phải phép đo của script DK-G2-06): records.jsonl:{sorted(lines)}")
    W("BUG-13 cận dưới, lần chạy", len(lines), len(RUNS))


ALL = ("b01", "b02a", "b02b", "b03", "b04", "b05", "b06", "b07", "b08", "b09", "b10", "b11", "b12", "b13")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    arg = sys.argv[1] if len(sys.argv) == 2 else None
    if arg == "all":
        counts()
        for name in ALL:
            print(f"\n== {name}")
            globals()[name]()
        raise SystemExit(0)
    fn = globals().get(arg) if arg in ALL else None
    if not callable(fn):
        print(__doc__)
        raise SystemExit(2)
    counts()
    fn()
