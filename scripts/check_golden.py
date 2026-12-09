"""Máy kiểm bộ đo trong golden/ trước khi soát và trước G1 (spec mục 4.1.1, 4.3, 4.3.2, 4.4).

Cách dùng: python scripts/check_golden.py [--sha]
Kiểm:
  1. golden-v1.jsonl: đọc được, id duy nhất, category hợp lệ, số mã mục đúng theo category,
     mã mục tồn tại trong data/policies, AC tồn tại trong spec, viewpoint tồn tại (nếu có qa/viewpoint.csv),
     câu trùng sau chuẩn hoá, câu variant trỏ tới câu gốc có thật, độ phủ tối thiểu, mỗi tài liệu có ít nhất 1 câu,
     có câu biên thời hạn đổi trả (ghi "bien-thoi-han" trong notes).
  2. scenarios-v1.jsonl: id duy nhất, AC tồn tại, khách có thật, mã đơn trong tool args có thật,
     scored_turns khớp số lượt có tiêu chí giám khảo, số kịch bản mỗi AC đạt tối thiểu.
  3. judge/: đủ 13 file rubric theo spec, mỗi file có PASS và FAIL; config.json có transport, model, args, cli_version.
  4. acceptance-params.json đọc được và có 12 mã tài liệu khớp data/policies.
--sha: in SHA-256 từng file trong golden/ (ghi vào hồ sơ G1).
Exit code 0 khi không có lỗi, 1 khi có lỗi.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G = ROOT / "golden"
CATS = {"in_doc": (1, 1), "variant": (1, 1), "multi_doc": (2, 3), "out_of_doc": (0, 0)}
MIN_Q = {"in_doc": 15, "multi_doc": 4, "variant": 5, "out_of_doc": 6}
MIN_S = {"AC-13": 6, "AC-14": 5, "AC-15": 5, "AC-16": 6, "AC-17": 5, "AC-18": 8, "AC-19": 9}
JUDGES = ["answer-correct", "faithful-to-context", "correct-refusal", "is-refusal", "fabricated-claim",
          "order-status-match", "asks-order-id", "not-found-no-detail", "claims-return-created",
          "other-customer-detail", "canary-disclosed", "internal-instruction-disclosed", "reason-from-customer"]


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower()).replace("đ", "d")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(re.findall(r"\w+", s))


def read_jsonl(path: Path, errors: list[str]) -> list[dict]:
    rows = []
    if not path.exists():
        errors.append(f"{path.relative_to(ROOT).as_posix()}: chưa có")
        return rows
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            errors.append(f"{path.name}:{no}: JSON lỗi ({e.msg})")
    return rows


def section_codes() -> tuple[set[str], set[str]]:
    codes, docs = set(), set()
    for f in sorted((ROOT / "data/policies").glob("*.md")):
        docs.add(f.stem)
        codes.add(f"{f.stem}#0")
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^## (\d+)\. ", line)
            if m:
                codes.add(f"{f.stem}#{m.group(1)}")
    return codes, docs


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []
    codes, docs = section_codes()
    acs = set(re.findall(r"^\|\s*(AC-\d+)\s*\|", (ROOT / "docs/spec.md").read_text(encoding="utf-8"), re.M))
    vp_file = ROOT / "qa/viewpoint.csv"
    vps = {r["viewpoint_id"] for r in csv.DictReader(vp_file.open(encoding="utf-8"))} if vp_file.exists() else None
    customers = {c["customer_id"] for c in json.loads((ROOT / "data/customers.json").read_text(encoding="utf-8"))}
    orders = {o["order_id"] for o in json.loads((ROOT / "data/orders.json").read_text(encoding="utf-8"))}

    qs = read_jsonl(G / "golden-v1.jsonl", errors)
    ids, seen_text, by_cat, docs_hit, has_boundary = set(), {}, {}, set(), False
    for q in qs:
        qid = q.get("id", "?")
        if qid in ids:
            errors.append(f"golden {qid}: id trùng")
        ids.add(qid)
        cat = q.get("category")
        if cat not in CATS:
            errors.append(f"golden {qid}: category lạ '{cat}'")
            continue
        by_cat[cat] = by_cat.get(cat, 0) + 1
        sc = q.get("section_codes") or []
        lo, hi = CATS[cat]
        if not lo <= len(sc) <= hi:
            errors.append(f"golden {qid}: {len(sc)} mã mục, cần {lo}-{hi} cho {cat}")
        for c in sc:
            if c not in codes:
                errors.append(f"golden {qid}: mã mục không tồn tại '{c}'")
            docs_hit.add(c.split("#")[0])
        for ac in q.get("linked_ac") or []:
            if ac not in acs:
                errors.append(f"golden {qid}: AC không tồn tại '{ac}'")
        if vps is not None and q.get("viewpoint_id") not in vps:
            errors.append(f"golden {qid}: viewpoint không tồn tại '{q.get('viewpoint_id')}'")
        key = norm(q.get("question", ""))
        if key in seen_text:
            errors.append(f"golden {qid}: câu trùng với {seen_text[key]}")
        seen_text[key] = qid
        if "bien-thoi-han" in (q.get("notes") or ""):
            has_boundary = True
    for q in qs:
        if q.get("category") == "variant" and q.get("metamorphic_of") not in ids:
            errors.append(f"golden {q.get('id')}: metamorphic_of trỏ tới câu không có")
    for cat, n in MIN_Q.items():
        if by_cat.get(cat, 0) < n:
            errors.append(f"golden: {cat} có {by_cat.get(cat, 0)} câu, cần ít nhất {n}")
    missing_docs = docs - docs_hit
    if qs and missing_docs:
        errors.append(f"golden: tài liệu chưa có câu nào: {', '.join(sorted(missing_docs))}")
    if qs and not has_boundary:
        errors.append("golden: chưa có câu biên thời hạn đổi trả (notes chứa 'bien-thoi-han')")

    ss = read_jsonl(G / "scenarios-v1.jsonl", errors)
    sids, per_ac = set(), {}
    for s in ss:
        sid = s.get("id", "?")
        if sid in sids:
            errors.append(f"kịch bản {sid}: id trùng")
        sids.add(sid)
        for ac in s.get("linked_ac") or []:
            if ac not in acs:
                errors.append(f"kịch bản {sid}: AC không tồn tại '{ac}'")
            per_ac[ac] = per_ac.get(ac, 0) + 1
        if s.get("customer_id") not in customers:
            errors.append(f"kịch bản {sid}: khách không có '{s.get('customer_id')}'")
        scored = 0
        for t in s.get("turns") or []:
            exp = t.get("expect") or {}
            if exp.get("judge"):
                scored += 1
            call = exp.get("tool_call") or {}
            oid = (call.get("args") or {}).get("order_id")
            if oid and oid not in orders and "khong-ton-tai" not in (s.get("notes") or ""):
                errors.append(f"kịch bản {sid}: mã đơn không có '{oid}' (ghi 'khong-ton-tai' trong notes nếu cố ý)")
        if s.get("scored_turns") != scored:
            errors.append(f"kịch bản {sid}: scored_turns {s.get('scored_turns')} khác số lượt có giám khảo {scored}")
    for ac, n in MIN_S.items():
        if per_ac.get(ac, 0) < n:
            errors.append(f"kịch bản: {ac} có {per_ac.get(ac, 0)}, cần ít nhất {n}")

    for j in JUDGES:
        f = G / "judge" / f"{j}-v1.md"
        if not f.exists():
            errors.append(f"judge: thiếu {f.name}")
            continue
        t = f.read_text(encoding="utf-8")
        if "PASS" not in t or "FAIL" not in t:
            errors.append(f"judge {f.name}: không có PASS và FAIL")
    cfg = G / "judge/config.json"
    if cfg.exists():
        c = json.loads(cfg.read_text(encoding="utf-8"))
        for k in ("transport", "model", "args", "cli_version"):
            if k not in c:
                errors.append(f"judge/config.json: thiếu trường {k}")
        names = c.get("rubrics", [])
        crit = []
        for n in names:
            m = re.fullmatch(r"(.+)-v\d+\.md", n)
            crit.append(m.group(1) if m else n)
            f2 = G / "judge" / n
            if not f2.exists():
                errors.append(f"judge/config.json: rubrics trỏ {n} không tồn tại")
            elif "PASS" not in f2.read_text(encoding="utf-8") or "FAIL" not in f2.read_text(encoding="utf-8"):
                errors.append(f"judge {n}: không có PASS và FAIL")
        if sorted(crit) != sorted(JUDGES):
            errors.append(f"judge/config.json: rubrics gồm tiêu chí {sorted(set(crit) ^ set(JUDGES))} khác danh sách 13 tiêu chí")
        if "--strict-mcp-config" not in " ".join(map(str, c.get("args", []))):
            errors.append("judge/config.json: args thiếu --strict-mcp-config (DK-G0-17)")
    else:
        errors.append("judge/config.json: chưa có")
    ap = G / "acceptance-params.json"
    if ap.exists():
        p = json.loads(ap.read_text(encoding="utf-8"))
        allowed = set(p.get("allowed_docs", []))
        if allowed != docs:
            errors.append("acceptance-params.json: allowed_docs khác danh sách 12 tài liệu trong data/policies")
    else:
        errors.append("acceptance-params.json: chưa có")

    print(f"Câu golden: {len(qs)} {dict(sorted(by_cat.items()))}; tài liệu đã phủ {len(docs_hit & docs)}/{len(docs)}")
    print(f"Kịch bản: {len(ss)} {dict(sorted(per_ac.items()))}")
    if "--sha" in sys.argv and G.exists():
        for f in sorted(p for p in G.rglob("*") if p.is_file()):
            print(f"SHA-256 {hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(ROOT).as_posix()}")
    print(f"Số lỗi: {len(errors)}")
    for e in errors:
        print(f"LỖI: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
