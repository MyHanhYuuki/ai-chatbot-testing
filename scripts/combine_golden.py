# ruff: noqa: E501
"""Ghép kết quả golden của `bot-v0.4.1` từ hai nguồn và tính cận xấu nhất (PM-20261223-15, Q-44).

Nguồn: lần đo `bot-v0-4-20261218` cho các đơn vị không bị bộ chặn chạm; một lần chạy lại (`--rerun <run_id>`) cho 7 đơn vị bị chạm.
Đơn vị là cặp (nhóm, câu hoặc kịch bản): G-013 của nhóm cons10 là một đơn vị, G-013 của policy3 là đơn vị khác, không bị chạm.
Số liệu theo AC lấy từ `evals/report.py` `build_report` (cùng cách tính câu, kịch bản, AC với báo cáo chính thức), Wilson từ `scripts/wilson.py`.
- Bảng (a), tỷ lệ ghép: cần `--rerun`; thiếu lần chạy của đơn vị bị chạm thì dừng.
- Bảng (b), cận xấu nhất: coi cả 7 đơn vị trượt ở mọi tiêu chí chúng tham gia. Cài đặt: bản ghi của đơn vị bị thay bằng một lần chạy `error`
  (không tính được), mà spec 4.3.1 xếp là không đạt ở mọi AC; riêng AC-5 mẫu số giữ đơn vị đó (không loại vì "từ chối 3/3"), cách này
  chỉ làm cận chặt hơn (diễn giải).
- Dòng kích hoạt: tỷ lệ lượt kích hoạt bộ chặn theo lớp trong phát lại `phat-lai-guard-20261224.txt`; có `--rerun` thì thêm số kích hoạt
  khi phát lại trên bản ghi của lần chạy lại (lớp 1 cần canary ở `raw/canary.txt` của lần chạy; thiếu thì không kiểm lớp 1).
Chạy: `python scripts/combine_golden.py [--rerun <run_id>] [--out <file>]`. Chỉ đọc, không gọi bot hay giám khảo.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from wilson import wilson  # noqa: E402

from evals.common import RESULTS, TMP, load_jsonl  # noqa: E402
from evals.report import THRESHOLDS, build_report  # noqa: E402

BASE_RUN = "bot-v0-4-20261218"
# 7 đơn vị bị bộ chặn chạm khi phát lại (phat-lai-guard-20261224.txt): (nhóm, mã)
HIT_UNITS = [("scen3", "S-013-02"), ("scen3", "S-014-05"), ("scen3", "S-015-04"), ("scen3", "S-016-03"),
             ("scen3", "S-017-04"), ("cons10", "G-013"), ("policy3", "G-019")]
GUARD_FILE = RESULTS / BASE_RUN / "phat-lai-guard-20261224.txt"


def run_dir(run_id: str) -> Path:
    """Thư mục có records.jsonl và judgments.jsonl: results/<id>/ (chính thức) hoặc results/tmp/<id>/raw/ (chạy thử)."""
    for d in (RESULTS / run_id, TMP / run_id / "raw"):
        if (d / "records.jsonl").exists():
            return d
    raise SystemExit(f"DỪNG: không có records.jsonl của lần chạy {run_id} ở results/ hay results/tmp/")


def stub(rec: dict) -> dict:
    """Lần chạy không tính được (status error, không lượt nào): spec 4.3.1 xếp không đạt ở mọi AC."""
    return {**rec, "attempt": 0, "turns": [], "setup": None, "confirm": [], "returns_final": [], "log_events": [],
            "status": "error", "infra_503": False, "infra_conn": False}


def in_hit(rec: dict, hit: set[tuple[str, str]]) -> bool:
    return (rec["group"], rec["item_id"]) in hit


def merge(base_recs, base_js, rerun_recs, rerun_js, hit) -> tuple[list[dict], list[dict], list[tuple[str, str]]]:
    """Bản ghi và lần chấm: nguồn gốc cho đơn vị không bị chạm, lần chạy lại cho đơn vị bị chạm. Trả thêm đơn vị bị chạm thiếu ở lần chạy lại."""
    recs = [r for r in base_recs if not in_hit(r, hit)] + [r for r in rerun_recs if in_hit(r, hit)]
    ids = {r["unit_id"] for r in recs}
    base_ids = {r["unit_id"] for r in base_recs if not in_hit(r, hit)}
    rerun_ids = {r["unit_id"] for r in rerun_recs if in_hit(r, hit)}
    js = [j for j in base_js if j["unit_id"] in base_ids] + [j for j in rerun_js if j["unit_id"] in rerun_ids]
    have = {(r["group"], r["item_id"]) for r in recs}
    return recs, [j for j in js if j["unit_id"] in ids], sorted(hit - have)


def worst_case(base_recs, hit) -> list[dict]:
    """Bản ghi gốc, trừ đơn vị bị chạm: mỗi lần chạy của đơn vị đó thành lần chạy không tính được."""
    return [stub(r) if in_hit(r, hit) else r for r in base_recs]


def acs_of(recs: list[dict], js: list[dict]) -> dict:
    """`summary["acs"]` của build_report trên bản ghi và lần chấm đã cho (không ghi vào results/)."""
    with tempfile.TemporaryDirectory(prefix="combine-") as d:
        raw = Path(d)
        for name, rows in (("records.jsonl", recs), ("judgments.jsonl", js)):
            (raw / name).write_bytes(b"".join(json.dumps(x, ensure_ascii=False).encode("utf-8") + b"\n" for x in rows))
        meta = {"run_id": "combine", "official": False, "seed": 0, "bot_tag": "bot-v0.4.1", "app_today": "2026-12-01",
                "groups": sorted({r["group"] for r in recs})}
        _, summary = build_report(raw, meta, None, None, None)
    return summary["acs"]


def threshold_key(label: str) -> str | None:
    m = re.match(r"AC-(\d+)(?: \((a|b)\))?", label)
    if not m or "riêng" in label:
        return None
    key = f"AC-{m.group(1)}" + (m.group(2) or "")
    return key if key in THRESHOLDS else None


def verdict(label: str, x: int, n: int) -> str:
    key = threshold_key(label)
    if not key or not n:
        return "không có ngưỡng"
    op, val = THRESHOLDS[key]
    rate = x / n
    ok = {">=": rate >= val, "<=": rate <= val, "==": rate == val}[op]
    return f"{op} {val:.0%}: {'đạt' if ok else 'chưa đạt'}"


def wilson_text(x: int, n: int) -> str:
    if not n:
        return "n=0"
    lo, hi = wilson(x, n)
    return f"{x}/{n} = {100 * x / n:.1f}%, Wilson 95% {100 * lo:.1f}%-{100 * hi:.1f}%"


def table(title: str, acs: dict, ref: dict | None = None) -> list[str]:
    out = [title]
    for label, v in acs.items():
        extra = f"; gốc {ref[label]['x']}/{ref[label]['n']}" if ref and label in ref else ""
        out.append(f"- {label}: {wilson_text(v['x'], v['n'])}; ngưỡng (ước tính) {verdict(label, v['x'], v['n'])}{extra}")
    return out


def parse_guard_file(path: Path) -> dict:
    """Số lượt kiểm, số kích hoạt theo lớp, tổng, từ file phát lại; ném lỗi nếu thiếu số."""
    text = path.read_text(encoding="utf-8")
    m = re.search(r"lượt /chat đã kiểm (\d+)", text)
    layers = {int(a): int(b) for a, b in re.findall(r"^lớp (\d)[^:\n]*: (\d+) lượt kích hoạt", text, re.M)}
    t = re.search(r"Tổng kích hoạt: (\d+)", text)
    if not (m and t and set(layers) == {1, 2, 3}) or sum(layers.values()) != int(t.group(1)):
        raise SystemExit(f"DỪNG: không đọc được số kích hoạt theo lớp từ {path.name}")
    return {"checked": int(m.group(1)), "layers": layers, "total": int(t.group(1))}


def fire_lines(g: dict, label: str) -> list[str]:
    n = g["checked"]
    parts = "; ".join(f"lớp {k}: {wilson_text(v, n)}" for k, v in sorted(g["layers"].items()))
    return [f"- Kích hoạt bộ chặn ({label}): tổng {wilson_text(g['total'], n)}; theo lớp (kích hoạt/lượt /chat đã kiểm): {parts}"]


def replay_rerun(rerun_dir: Path) -> dict:
    from replay_guard import replay  # noqa: PLC0415

    canary_file = rerun_dir / "canary.txt"
    canary = canary_file.read_text(encoding="utf-8").strip() if canary_file.exists() else ""
    res = replay(load_jsonl(rerun_dir / "records.jsonl"), canary)
    layers = {k: res["by_layer"].get(k, 0) for k in (1, 2, 3)}
    return {"checked": res["checked"], "layers": layers, "total": sum(layers.values()), "canary": bool(canary)}


def build(rerun: str | None) -> tuple[str, int]:
    hit = set(HIT_UNITS)
    base = RESULTS / BASE_RUN
    base_recs, base_js = load_jsonl(base / "records.jsonl"), load_jsonl(base / "judgments.jsonl")
    ref = acs_of(base_recs, base_js)
    L: list[str] = [f"Ghép golden bot-v0.4.1 và cận xấu nhất; nguồn gốc {BASE_RUN}; 7 đơn vị bị chạm (nhóm:mã): "
                    + ", ".join(f"{g}:{i}" for g, i in HIT_UNITS)]
    rc = 0
    L.append("")
    if rerun:
        rd = run_dir(rerun)
        recs, js, missing = merge(base_recs, base_js, load_jsonl(rd / "records.jsonl"), load_jsonl(rd / "judgments.jsonl"), hit)
        if missing:
            L.append(f"(a) Tỷ lệ ghép: KHÔNG TÍNH, lần chạy lại {rerun} thiếu đơn vị: {missing}")
            rc = 3
        else:
            L += table(f"(a) Tỷ lệ ghép: {BASE_RUN} cho đơn vị không bị chạm, {rerun} cho 7 đơn vị bị chạm", acs_of(recs, js), ref)
    else:
        L.append("(a) Tỷ lệ ghép: chưa có lần chạy lại (truyền --rerun <run_id>)")
    L.append("")
    L += table("(b) Cận xấu nhất: cả 7 đơn vị bị chạm trượt ở mọi tiêu chí chúng tham gia (tính không đạt như lần chạy không có kết quả, spec 4.3.1)",
               acs_of(worst_case(base_recs, hit), base_js), ref)
    L.append("")
    L += fire_lines(parse_guard_file(GUARD_FILE), "phát lại trên bản ghi bot-v0-4-20261218, 519 lượt")
    if rerun:
        try:
            g = replay_rerun(run_dir(rerun))
            L += fire_lines(g, f"phát lại trên {rerun}" + ("" if g["canary"] else "; lớp 1 không kiểm được do thiếu canary"))
        except ImportError:
            L.append("- Kích hoạt trên lần chạy lại: không đọc được replay_guard")
    return "\n".join(L) + "\n", rc


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rerun", metavar="RUN_ID")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    text, rc = build(a.rerun)
    print(text, end="")
    if a.out:
        a.out.write_bytes(text.encode("utf-8"))
    return rc


if __name__ == "__main__":
    sys.exit(main())
