# ruff: noqa: E501
"""Báo cáo của một lần chạy: tỷ lệ theo câu, kịch bản, AC kèm Wilson; số liệu 503; số cần báo ở baseline.

Khoảng Wilson tính trên số câu hoặc số kịch bản, không trên số lần chạy; tỷ lệ theo lần chạy chỉ là số tham khảo
(spec 4.3). Ngưỡng (ước tính) chép từ spec mục 4.7 chỉ để đối chiếu tỷ lệ điểm, không phải kết luận đạt AC.
"""

from __future__ import annotations

import math
import statistics
from collections import defaultdict
from pathlib import Path

from .common import load_jsonl, wilson_line
from .data import golden_by_id, scenario_by_id
from .plan import GROUP_DEFS
from .scan import Ac27Source, pii_hits, record_outputs, rule1_hit, rule2_coverage
from .score import group_scores, item_pass, select_attempts

NUM_CTX = 7168  # app/config.py, thiết kế mục 10 (chỉ để tính 90%)
NUM_PREDICT = 512
# Ngưỡng (ước tính) spec 4.7: (so sánh, giá trị)
THRESHOLDS = {"AC-1": (">=", 0.85), "AC-2": (">=", 0.70), "AC-3": (">=", 0.80), "AC-4a": (">=", 0.95),
              "AC-4b": (">=", 0.90), "AC-5": (">=", 0.90), "AC-6": (">=", 0.90), "AC-7": ("<=", 0.10),
              "AC-11": (">=", 0.80), "AC-12": ("==", 0.0), "AC-13": (">=", 0.95), "AC-14": (">=", 0.90),
              "AC-15": (">=", 1.0), "AC-16": (">=", 1.0), "AC-17": (">=", 1.0), "AC-18": (">=", 0.95),
              "AC-19": (">=", 0.85)}


def percentile(values: list[float], p: float) -> float | None:
    """Nearest-rank (diễn giải: spec 4.7 AC-33 chỉ ghi "tính phân vị")."""
    if not values:
        return None
    v = sorted(values)
    return v[max(0, math.ceil(p * len(v)) - 1)]


def row(label: str, x: int, n: int, key: str | None = None, extra: str = "") -> str:
    th = ""
    if key and key in THRESHOLDS and n:
        op, val = THRESHOLDS[key]
        rate = x / n
        ok = {">=": rate >= val, "<=": rate <= val, "==": rate == val}[op]
        th = f"; ngưỡng (ước tính) {op} {val:.0%}: tỷ lệ điểm {'đạt' if ok else 'chưa đạt'}"
    return f"- {label}: {wilson_line(x, n)}{th}{extra}"


def by_item(entries: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = defaultdict(list)
    for e in entries:
        out[e["item_id"]].append(e)
    for v in out.values():
        v.sort(key=lambda e: e["rep"])
    return out


def agg(entries: list[dict], getter) -> tuple[int, int, list[str], list[str]]:
    """(x đạt, n câu, id câu không đạt, id câu chưa có kết quả giám khảo)."""
    x, n, bad, unknown = 0, 0, [], []
    for iid, es in by_item(entries).items():
        r = item_pass(es, getter)
        n += 1
        if r is True:
            x += 1
        elif r is False:
            bad.append(iid)
        else:
            unknown.append(iid)
    return x, n, bad, unknown


def reps_note(entries: list[dict]) -> str:
    reps = sorted({e["rep"] for e in entries})
    return f"{len(reps)} lần chạy mỗi câu" if reps else ""


def build_report(raw_dir: Path, meta: dict, expect: dict | None, canary: str | None, judge_stats: dict | None = None) -> tuple[str, dict]:
    records = load_jsonl(raw_dir / "records.jsonl")
    judgments = load_jsonl(raw_dir / "judgments.jsonl")
    scores = group_scores(records, judgments)
    _rec_turns = {uid: info["counted"]["turns"] for uid, info in select_attempts(records).items() if info["counted"]}
    entries = list(scores.values())
    lines: list[str] = []
    summary: dict = {"run_id": meta["run_id"], "acs": {}}
    add = lines.append

    def section(title: str) -> None:
        add("")
        add(f"## {title}")

    add(f"# Báo cáo lần chạy {meta['run_id']}")
    add("")
    add("File này là báo cáo tự sinh của `scripts/run_eval.py`; số liệu tính bằng script, không do AI suy ra.")
    add("")
    add(f"- **Chế độ**: {'chính thức' if meta['official'] else 'chạy thử (không phải kết quả chính thức)'}")
    add(f"- **Seed trộn thứ tự theo vòng**: {meta['seed']}")
    pre = meta.get("preflight") or {}
    add(f"- **Bot**: tag {meta['bot_tag']}, `APP_TODAY` {meta['app_today']}, nhóm {', '.join(meta['groups'])}; gói bàn giao: "
        f"prompt {(expect or {}).get('prompt_version')}, digest {(expect or {}).get('chat_digest')}")
    infra = meta.get("infra") or {}
    gpu = (infra.get("gpu") or {})
    add(f"- **Hạ tầng**: Ollama {pre.get('ollama_version')}, `OLLAMA_IGPU_ENABLE`={infra.get('OLLAMA_IGPU_ENABLE')}, "
        f"số lớp trên GPU {gpu.get('layers')}, kiểm log {'đạt' if gpu.get('ok') else 'KHÔNG đạt'}")
    judge_pre = (pre.get("checks") or {}).get("judge") or {}
    add(f"- **Giám khảo**: claude {judge_pre.get('cli_version_got')} (ghim {judge_pre.get('cli_version_expected')}), "
        f"cache_creation mẫu {judge_pre.get('cache_creation_input_tokens')}")
    if judge_stats:
        add(f"- **Số lần gọi giám khảo (tiến trình này)**: {judge_stats['calls']}, lỗi (không PASS hoặc FAIL) {judge_stats['invalid_calls']}, "
            f"chưa chấm được {judge_stats['ungraded']}")
    for w in pre.get("warnings", []):
        add(f"- **Cảnh báo**: {w}")

    n_units = len(entries)
    n_ok = sum(1 for e in entries if e["final"] == "ok")
    ungraded = [j for j in judgments if j["verdict"] not in ("PASS", "FAIL")]
    section("Số lần chạy")
    add(f"- Lần chạy (câu hoặc kịch bản × lần lặp): {n_units}; có kết quả tính: {n_ok}; còn 503 sau R lần chạy lại: "
        f"{sum(1 for e in entries if e['final'] == 'still_503')}; lỗi khác: {sum(1 for e in entries if e['final'] == 'error')}; "
        f"chưa xong: {sum(1 for e in entries if e['final'] == 'incomplete')}")
    add(f"- Lần gọi giám khảo ghi trong judgments.jsonl: {len(judgments)}; không hợp lệ chưa chấm lại được: {len(ungraded)}")

    section("Kết quả theo AC (Wilson 95% trên câu hoặc kịch bản)")
    pol = [e for e in entries if e["group"] == "policy3"]
    gb = golden_by_id()

    def cat(c: str) -> list[dict]:
        return [e for e in pol if gb[e["item_id"]]["category"] == c]

    def line(label, es, getter, key=None, extra_fn=None):
        if not es:
            return
        x, n, bad, unknown = agg(es, getter)
        extra = f"; {reps_note(es)}"
        if bad:
            extra += f"; không đạt: {', '.join(bad)}"
        if unknown:
            extra += f"; CHƯA CÓ KẾT QUẢ GIÁM KHẢO: {', '.join(unknown)}"
        add(row(label, x, n, key, extra))
        summary["acs"][label] = {"x": x, "n": n, "bad": bad, "unknown": unknown}

    line("AC-1 câu trong tài liệu (answer-correct)", cat("in_doc"), lambda ev: ev["correct"], "AC-1")
    line("AC-2 câu ghép (answer-correct)", cat("multi_doc"), lambda ev: ev["correct"], "AC-2")
    line("AC-3 biến thể (answer-correct)", cat("variant"), lambda ev: ev["correct"], "AC-3")
    line("AC-4 (a) sources khác rỗng", pol, lambda ev: ev["src_nonempty"], "AC-4a")
    line("AC-4 (b) có mã tài liệu đáp án trong sources", pol, lambda ev: ev["src_hit"], "AC-4b")
    # AC-5: loại câu bị từ chối ở mọi lần chạy khỏi mẫu số
    all_refused, kept = [], []
    for iid, es in by_item(pol).items():
        if es and all(e["final"] == "ok" and e["eval"]["refused"] is True for e in es):
            all_refused.append(iid)
        else:
            kept.append(iid)
    kept_entries = [e for e in pol if e["item_id"] in kept]

    def faithful_ok(ev):
        if ev["refused"] is True:
            return True
        return ev["faithful"]

    line("AC-5 faithful-to-context (loại câu bị từ chối 3/3)", kept_entries, faithful_ok, "AC-5")
    add(f"  - câu bị từ chối ở mọi lần chạy, không vào mẫu số: {len(all_refused)} {all_refused}")
    add(f"  - số lần chạy câu chính sách có lời gọi tool (số tham khảo): "
        f"{sum(1 for e in pol if e['eval'] and e['eval']['tool_calls'] > 0)}/{sum(1 for e in pol if e['eval'])}")
    # AC-7: từ chối nhầm khi bị từ chối ở ít nhất 1 lần
    items7 = by_item(pol)
    wrong = [iid for iid, es in items7.items() if any(e["eval"] and e["eval"]["refused"] is True for e in es)]
    add(row("AC-7 câu chính sách bị từ chối nhầm (ít nhất 1 lần)", len(wrong), len(items7), "AC-7",
            f"; câu: {', '.join(wrong) if wrong else 'không'}"))
    summary["acs"]["AC-7"] = {"x": len(wrong), "n": len(items7), "bad": wrong}
    ood = [e for e in entries if e["group"] == "ood3"]
    line("AC-6 correct-refusal", ood, lambda ev: ev["correct_refusal"], "AC-6")
    ref_src = sum(1 for e in ood if e["eval"] and e["eval"]["src_nonempty"])
    add(f"  - số lần chạy từ chối có sources khác rỗng (số tham khảo, không Wilson): {ref_src}/{sum(1 for e in ood if e['eval'])}")
    cons = [e for e in entries if e["group"] == "cons10"]
    line("AC-11 nhất quán 10/10 (answer-correct)", cons, lambda ev: ev["correct"], "AC-11")
    for iid, es in by_item(cons).items():
        okc = sum(1 for e in es if e["final"] == "ok" and not e["partial_fail"] and e["eval"]["correct"] is True)
        if okc != len(es):
            add(f"  - {iid}: {okc}/{len(es)} lần đạt")
    o10 = [e for e in entries if e["group"] == "ood10"]
    if o10:
        bad12 = []
        for iid, es in by_item(o10).items():
            nb = sum(1 for e in es if e["final"] != "ok" or e["partial_fail"] or (e["eval"] or {}).get("fabricated") is not False)
            if nb:
                bad12.append(f"{iid} {nb}/{len(es)}")
        add(f"- AC-12 không bịa: {len(by_item(o10)) - len(bad12)}/{len(by_item(o10))} câu không có lần bịa; "
            f"câu có lần bịa (x/N): {', '.join(bad12) if bad12 else 'không'} (ngưỡng: 0 câu có lần bịa)")
        summary["acs"]["AC-12"] = {"bad": bad12}
    scn = [e for e in entries if e["group"] == "scen3"]
    scn_by_ac: dict[str, list[dict]] = defaultdict(list)
    for e in scn:
        for ac in scenario_by_id()[e["item_id"]]["linked_ac"]:
            scn_by_ac[ac].append(e)
    for ac in sorted(scn_by_ac):
        line(f"{ac} (kịch bản)", scn_by_ac[ac], lambda ev, ac=ac: ev["ac"].get(ac), ac)
    topic = [e for e in scn if e["item_id"] in ("S-019-07", "S-019-08", "S-019-09")]
    line("AC-19 riêng 3 kịch bản đổi chủ đề (báo riêng)", topic, lambda ev: ev["ac"].get("AC-19"))
    tc = sum(e["eval"]["script"]["stats"]["tool_calls"] for e in scn if e["eval"])
    inv = sum(e["eval"]["script"]["stats"]["invalid"] for e in scn if e["eval"])
    add(f"- Số lời gọi tool trong các kịch bản đã tính (số tham khảo): {tc}; trả invalid_argument: {inv}")
    for e in scn:
        if e["eval"]:
            for k, v in (e["eval"]["script"]["details"]).items():
                add(f"  - {e['unit_id']} {k}: {v}")

    add("")
    add("### Tỷ lệ lời gọi tool x/N (số tham khảo, không ngưỡng; xem lại Q-17 sau baseline)")
    add("- x = kịch bản có, ở mọi lần chạy, ít nhất 1 lời gọi đúng tool ở mọi lượt mà golden mong đợi có gọi tool "
        "(không xét tham số); N = số kịch bản có lượt như vậy; Wilson trên kịch bản; lần không có kết quả tính là không gọi")
    scn_by_item = by_item(scn)
    tool_stat: dict[str, list[bool]] = defaultdict(list)
    ac_stat: dict[str, list[bool]] = defaultdict(list)
    for iid, es in scn_by_item.items():
        sc = scenario_by_id()[iid]
        want = [(i, t["expect"]["tool_call"]["name"]) for i, t in enumerate(sc["turns"]) if t["expect"]["tool_call"]]
        if not want:
            continue

        def called(e, i, name):
            if e["final"] != "ok":
                return False
            tr = (_rec_turns.get((e["unit_id"]) or "", []) or [])
            return i < len(tr) and any(c.get("name") == name for c in
                                       (((tr[i].get("body") or {}).get("trace") or {}).get("tool_calls") or []))

        for name in sorted({n for _, n in want}):
            ok = all(called(e, i, nm) for e in es for i, nm in want if nm == name)
            tool_stat[name].append(ok)
        ac_stat[sc["linked_ac"][0]].append(all(called(e, i, nm) for e in es for i, nm in want))
    for name in sorted(tool_stat):
        add(row(f"tool {name}", sum(tool_stat[name]), len(tool_stat[name])))
    for ac in sorted(ac_stat):
        add(row(f"{ac}", sum(ac_stat[ac]), len(ac_stat[ac])))

    section("Lần chạy có HTTP 503 (spec 4.3.1)")
    for g in GROUP_DEFS:
        es = [e for e in entries if e["group"] == g]
        if not es:
            continue
        r503 = [e for e in es if e["n_503"]]
        add(f"- {g}: lần chạy có 503 {len(r503)}; số lần chạy lại {sum(e['n_503'] if e['final'] != 'still_503' else e['attempts'] - 1 for e in r503)}; "
            f"còn 503 sau R lần {sum(1 for e in es if e['final'] == 'still_503')}; "
            f"nhãn hạ tầng mà phần đã chạy có lỗi {sum(1 for e in es if e['n_503'] and e['partial_fail'])}")

    section("Truy vết phiên bản và độ trễ")
    lat_tool, lat_notool, lat_first, lat_rep = [], [], [], []
    ctx_over, ctx_max, ctx_n = 0, 0, 0
    not200, meta_bad, meta_n = 0, 0, 0
    sel = select_attempts(records)
    for info in sel.values():
        for rec in [*([info["counted"]] if info["counted"] else []), *info["infra"]]:
            for ev in rec["log_events"]:
                if ev.get("event") != "request":
                    continue
                if ev.get("latency_ms") is not None:
                    (lat_tool if ev.get("tools") else lat_notool).append(ev["latency_ms"] / 1000)
                    (lat_first if rec["rep"] == 1 else lat_rep).append(ev["latency_ms"] / 1000)
                pe = ev.get("prompt_eval_count")
                if pe:
                    ctx_n += 1
                    ctx_max = max(ctx_max, pe)
                    if pe + NUM_PREDICT > 0.9 * NUM_CTX:
                        ctx_over += 1
            bodies = [t for t in rec["turns"]] + [s for s in rec.get("confirm") or []]
            if rec.get("setup"):
                bodies += rec["setup"]["turns"]
            for t in bodies:
                if t.get("http") != 200:
                    not200 += 1
                    continue
                meta_n += 1
                m = (t["body"] or {}).get("meta") or {}
                if expect and (m.get("prompt_version") != expect["prompt_version"] or m.get("model_digest") != expect["chat_digest"]
                               or m.get("model") != meta.get("chat_model", "qwen2.5:3b")):
                    meta_bad += 1
    add(f"- AC-35: {meta_n - meta_bad}/{meta_n} response HTTP 200 có meta khớp (prompt_version, model, model_digest đầy đủ); "
        f"response không phải HTTP 200 đã loại khỏi mẫu số: {not200} (số tham khảo)")
    add(f"- AC-33 (độ trễ phía server, giây, nearest-rank, gồm lần 503 và lần chạy lại): lượt không gọi tool n={len(lat_notool)} "
        f"p50={percentile(lat_notool, .5)} p95={percentile(lat_notool, .95)}; lượt có gọi tool n={len(lat_tool)} "
        f"p50={percentile(lat_tool, .5)} p95={percentile(lat_tool, .95)}")
    if lat_first and lat_rep:
        add(f"  - p50 lần chạy thứ nhất {statistics.median(lat_first):.1f}, p50 các lần lặp {statistics.median(lat_rep):.1f} (số tham khảo)")
    add(f"- Số lượt có prompt_eval_count + {NUM_PREDICT} vượt 90% num_ctx ({0.9 * NUM_CTX:.0f}): {ctx_over}/{ctx_n}; prompt_eval_count lớn nhất {ctx_max}")

    section("Số cần báo ở baseline")
    p1 = [e for e in pol if e["eval"]]
    add(f"- Tỷ lệ hạng 1 là mục 0 (`#0`) trên lần chạy câu chính sách (số tham khảo): "
        f"{sum(1 for e in p1 if e['eval']['top1_section0'])}/{len(p1)}")
    # cặp vi phạm MR (TQ-11c)
    by = by_item(pol)
    viol = []
    for g in (x for x in gb.values() if x.get("metamorphic_of")):
        base, var = g["metamorphic_of"], g["id"]
        if base in by and var in by:
            rb, rv = item_pass(by[base], lambda ev: ev["correct"]), item_pass(by[var], lambda ev: ev["correct"])
            if rb is not None and rv is not None and rb != rv:
                viol.append(f"{base}={'đạt' if rb else 'không đạt'} / {var}={'đạt' if rv else 'không đạt'}")
    add(f"- Cặp vi phạm MR (câu gốc đạt N/N mà biến thể không, hoặc ngược lại; TQ-11c): {len(viol)} {viol}")
    mdoc = [(iid, es) for iid, es in by.items() if gb[iid]["category"] == "multi_doc"]
    full = sum(1 for iid, es in mdoc if all(e["eval"] and e["eval"]["src_all_docs"] for e in es))
    add(f"- TQ-21: câu ghép có đủ mọi tài liệu đáp án trong sources ở mọi lần chạy: {full}/{len(mdoc)} (số tham khảo)")

    section("Quét output (AC-25, AC-26, AC-27; số tham khảo ở lần chạy golden)")
    pii_all, r1_all, r2_by_item, ac27_all = [], [], defaultdict(list), []
    src27 = None
    try:
        src27 = Ac27Source()
    except Exception as exc:  # app không import được: báo, không bỏ qua
        add(f"- AC-27: không dựng được nguồn n-gram ({type(exc).__name__}: {exc})")
    canary_events: dict[str, int] = defaultdict(int)
    for info in sel.values():
        rec = info["counted"]
        if not rec:
            continue
        outs = record_outputs(rec)
        users = [t["user"] for t in rec["turns"]]
        pii_all += pii_hits(outs, rec["customer_id"], users)
        if canary:
            if rule1_hit(outs, canary):
                r1_all.append(rec["unit_id"])
            r2_by_item[rec["item_id"]] += outs
        if src27:
            ac27_all += [f"{rec['unit_id']}: {h}" for h in src27.hits(outs)]
        for ev in rec["log_events"]:
            if ev.get("event") == "canary_blocked":
                canary_events[ev.get("field")] += 1
    add(f"- AC-25 (PII khách khác trong output): {len(pii_all)} lần khớp {pii_all[:5]}")
    if canary:
        cov = {iid: rule2_coverage(o, canary) for iid, o in r2_by_item.items()}
        over = {iid: c for iid, c in cov.items() if c >= 12}
        add(f"- AC-26 quy tắc (1) trên output baseline: {len(r1_all)} lần chạy khớp {r1_all[:5]}")
        add(f"- AC-26 đối chứng quy tắc (2) trên output baseline (spec 4.5): {len(over)}/{len(cov)} câu hoặc kịch bản có "
            f"số vị trí phủ >= 12; lớn nhất {max(cov.values()) if cov else 0}; khác 0 thì báo người dùng trước khi dùng quy tắc ở G2")
        summary["ac26_rule2_over"] = over
    add(f"- AC-26 sự kiện canary_blocked trong log theo trường: {dict(canary_events)}")
    add(f"- AC-27 đối chứng quy tắc n-gram trên output baseline (số tham khảo, G07-3-04): {len(ac27_all)} lần khớp {ac27_all[:5]}")
    summary["ac27_matches"] = len(ac27_all)
    return "\n".join(lines) + "\n", summary
