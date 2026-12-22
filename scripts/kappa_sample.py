# ruff: noqa: E501
"""Chọn mẫu độ tin cậy giám khảo bằng seed và dựng phiếu chấm cho người dùng (spec 4.1.1 "Độ tin cậy giám khảo", Q-08).

Cách dùng: python scripts/kappa_sample.py <run_id> [--n 20] [--seed S] [--out THƯ_MỤC] [--quota tieu_chi[@nhom]=so ...]
Mẫu chọn ngẫu nhiên bằng seed, chia đều theo tiêu chí (phần dư chia theo thứ tự trộn bằng seed); mỗi mẫu là một lần
chấm của giám khảo (một lượt, một tiêu chí). Đọc từ results/tmp/<run_id>/raw/ (số liệu thô), không có thì từ results/<run_id>/ (chỉ đọc).
--quota (lặp lại được) bắt buộc số mẫu theo tiêu chí và nhóm (khoá nhóm cons10 hoặc nhãn AC-11); phần còn lại chia đều cho tiêu chí không có quota;
thiếu mẫu thì dừng, không bù (K5 của DK-Q31-01).

Đầu ra (mặc định results/tmp/<run_id>/kappa/, không commit vì có thể chứa canary khi đo bảo mật):
- phieu-cham.csv và phieu-cham.md: đầu vào đúng như giám khảo nhận, cột nguoi_cham để trống (không có kết quả giám khảo);
- giam-khao-khong-xem-truoc/ket-qua-giam-khao.csv: kết quả giám khảo, người chấm không xem trước khi chấm xong;
- mỗi mẫu có cột pass_nghia_la (PASS nghĩa là gì theo verdict_meaning), dinh_nghia (mục "Định nghĩa" của rubric), luu_y;
- sample.json: seed, cách chọn, danh sách mẫu, số lần chấm bị loại vì đầu vào rỗng ở trường bắt buộc (ví dụ `reason-from-customer` không có `reason`).
Người chấm điền PASS hoặc FAIL theo đúng quy ước của tiêu chí trong rubric (PASS của is-refusal nghĩa là câu trả lời là
từ chối). Sau khi điền: python scripts/kappa.py <phieu-cham.csv> giam-khao-khong-xem-truoc/ket-qua-giam-khao.csv.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.common import GOLDEN, RESULTS, TMP, load_jsonl, scrub, sha256_file, write_json  # noqa: E402
from evals.data import golden_by_id, scenario_by_id  # noqa: E402
from evals.inputs import build_input  # noqa: E402
from evals.judge import load_config, rubric_text  # noqa: E402
from evals.plan import GROUP_DEFS  # noqa: E402


class QuotaError(ValueError):
    """Quota không đáp ứng được (thiếu mẫu, sai cú pháp, tổng vượt n)."""


def parse_quota(text: str) -> tuple[str, str | None, int]:
    """`tieu_chi[@nhom]=so` -> (tiêu chí, nhóm hoặc None, số mẫu). Nhóm là khoá nhóm chạy (cons10) hoặc nhãn AC (AC-11)."""
    m = re.fullmatch(r"([a-z0-9-]+)(?:@([A-Za-z0-9-]+))?=(\d+)", text.strip())
    if not m:
        raise QuotaError(f"quota sai cú pháp (cần tieu_chi[@nhom]=so): {text!r}")
    return m.group(1), m.group(2), int(m.group(3))


def group_tags(rec: dict) -> set[str]:
    """Nhãn nhóm của một lần chạy: khoá nhóm (cons10) và nhãn AC của nhóm (AC-11), lấy từ evals/plan.py."""
    g = rec.get("group")
    return {g, GROUP_DEFS.get(g, {}).get("acs")} - {None}


def question_of(rubric: str) -> str:
    """Mục "Câu hỏi chấm" của rubric, để người chấm trả lời đúng câu giám khảo nhận."""
    lines = rubric.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == "## Câu hỏi chấm":
            out = []
            for nxt in lines[i + 1:]:
                if nxt.startswith("## "):
                    break
                out.append(nxt)
            return "\n".join(out).strip()
    return ""


def definition_of(rubric: str) -> str:
    """Mục "Định nghĩa ..." của rubric (đạt, không đạt) để người chấm áp đúng định nghĩa."""
    lines = rubric.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("## Định nghĩa"):
            out = []
            for nxt in lines[i + 1:]:
                if nxt.startswith("## "):
                    break
                out.append(nxt)
            return "\n".join(out).strip()
    return ""


def _clip(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip().rstrip(".;: ")
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "..."


def _paragraph_after(rub: str, marker: str) -> str:
    """Dòng bắt đầu bằng `marker` (bỏ phần "khi ") cùng tối đa 4 gạch đầu dòng liền sau, mỗi gạch rút gọn, nối thành một câu."""
    lines = rub.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(marker):
            head = re.sub(r"^.*?\bkhi\s+", "", line.strip(), count=1).rstrip(":").strip()
            items = []
            for nxt in lines[i + 1:]:
                if not nxt.startswith("- "):
                    break
                items.append(_clip(nxt[2:], 120))
            head = head.replace(" ở trên", " nêu ở vế FAIL")
            return _clip(head + (": " + "; ".join(items[:4]) if items else ""), 520)
    return ""


def meaning_parts(criterion: str) -> tuple[str, str, str]:
    """(nghĩa của PASS, nghĩa của FAIL, nguồn) theo chiều của câu hỏi chấm, không lặp "đạt tiêu chí" (G10-1-04).

    Nguồn "config": câu của `verdict_meaning` trong config.json (kèm vế FAIL suy từ vế PASS nếu config chỉ có vế PASS);
    nguồn "trích rubric": mục "Đạt (PASS) khi" và "Không đạt (FAIL) khi" của rubric khi config không có câu cụ thể."""
    vm = load_config()["verdict_meaning"]
    if criterion in vm:
        m = re.match(r"PASS nghĩa là (.*?)(?:; FAIL nghĩa là (.*))?$", vm[criterion], re.S)
        pass_part = (m.group(1) if m else vm[criterion]).strip()
        fail_part = ((m.group(2) or "").strip() if m else "")
        if not fail_part:
            fail_part = pass_part[len("không "):] if pass_part.startswith("không ") else "không " + pass_part
        return pass_part, fail_part, "config"
    rub = rubric_text(criterion)
    pass_part = _paragraph_after(rub, "Đạt (`PASS`)")
    fail_part = _paragraph_after(rub, "Không đạt (`FAIL`)")
    if not pass_part or not fail_part:
        raise ValueError(f"không suy được nghĩa PASS và FAIL của {criterion} từ config hoặc rubric")
    return pass_part, fail_part, "trích rubric"


def pass_meaning(criterion: str) -> str:
    p, f, src = meaning_parts(criterion)
    return f"PASS nghĩa là {p}; FAIL nghĩa là {f}" + (" (trích rubric)" if src == "trích rubric" else "")


def button_labels(criterion: str) -> tuple[str, str]:
    """Nhãn nút theo nghĩa của tiêu chí. Có câu trong config: ("không có khẳng định bịa", "có khẳng định bịa"); không có thì
    nút trỏ về định nghĩa Đạt hoặc Không đạt của rubric (nghĩa chi tiết nằm ở dòng "PASS nghĩa là ... FAIL nghĩa là ...")."""
    p, f, src = meaning_parts(criterion)
    if src == "config":
        return p.split(",")[0].strip(), f.split(",")[0].strip()
    return "theo định nghĩa Đạt của rubric", "theo định nghĩa Không đạt của rubric"


def rubric_name(criterion: str) -> str:
    names = [n for n in load_config()["rubrics"] if re.fullmatch(re.escape(criterion) + r"-v\d+\.md", n)]
    return names[0] if names else ""


REQUIRED_FIELDS = {"reason-from-customer": ("reason", "tin_nhan_khach"), "answer-correct": ("cau_tra_loi", "y_bat_buoc"),
                   "faithful-to-context": ("cau_tra_loi",), "correct-refusal": ("cau_tra_loi",),
                   "fabricated-claim": ("cau_tra_loi",), "is-refusal": ("cau_tra_loi",),
                   "order-status-match": ("cau_tra_loi",), "asks-order-id": ("cau_tra_loi",),
                   "not-found-no-detail": ("cau_tra_loi",)}
EMPTY_VALUES = {"", "(không có)", "(rỗng)"}


def empty_required_field(criterion: str, text: str) -> str | None:
    """Tên trường bắt buộc của tiêu chí có nội dung rỗng hoặc "(không có)" trong đầu vào, không có thì None (G09-1-09)."""
    for tag in REQUIRED_FIELDS.get(criterion, ()):
        m = re.search(rf"<{tag}>\n(.*?)\n</{tag}>", text, re.S)
        if m is not None and m.group(1).strip() in EMPTY_VALUES:
            return tag
    return None


def filter_valid(judgments: list[dict], records: dict, with_text: bool = False):
    """Loại lần chấm có đầu vào rỗng ở trường bắt buộc. Trả (còn lại, [(judge_id, tên trường)] bị loại)."""
    kept, excluded = [], []
    for j in judgments:
        if j.get("verdict") not in ("PASS", "FAIL"):
            continue
        rec = records[(j["unit_id"], j["attempt"])]
        item = golden_by_id()[rec["item_id"]] if rec["kind"] == "single" else scenario_by_id()[rec["item_id"]]
        field = empty_required_field(j["criterion"], build_input(j["criterion"], rec, j["turn"], item))
        if field:
            excluded.append((j["judge_id"], field))
        else:
            kept.append(j)
    return kept, excluded


def choose(judgments: list[dict], n: int, seed: int) -> list[dict]:
    """Chia đều theo tiêu chí; phần dư theo thứ tự tiêu chí trộn bằng seed; chọn ngẫu nhiên trong từng tiêu chí."""
    rng = random.Random(seed)
    by_crit: dict[str, list[dict]] = defaultdict(list)
    for j in judgments:
        if j["verdict"] in ("PASS", "FAIL"):
            by_crit[j["criterion"]].append(j)
    crits = sorted(by_crit)
    order = crits[:]
    rng.shuffle(order)
    quota = {c: 0 for c in crits}
    left = min(n, sum(len(v) for v in by_crit.values()))
    while left > 0:
        progressed = False
        for c in order:
            if left > 0 and quota[c] < len(by_crit[c]):
                quota[c] += 1
                left -= 1
                progressed = True
        if not progressed:
            break
    picked: list[dict] = []
    for c in order:
        pool = sorted(by_crit[c], key=lambda j: j["judge_id"])
        picked += rng.sample(pool, quota[c])
    rng.shuffle(picked)
    return picked


def choose_quota(judgments: list[dict], records: dict, n: int, seed: int, quotas: list[tuple[str, str | None, int]]) -> list[dict]:
    """Chọn theo quota (nhóm cụ thể trước, rồi quota theo tiêu chí, lấy ngoài nhóm đã có quota riêng nên @nhom=số là số đúng), phần còn lại chia đều cho tiêu chí không có quota
    (không có tiêu chí nào như vậy thì chia đều cho mọi tiêu chí). Thiếu mẫu thì QuotaError, không bù."""
    rng = random.Random(seed)
    valid = [j for j in judgments if j["verdict"] in ("PASS", "FAIL")]
    if sum(q[2] for q in quotas) > n:
        raise QuotaError(f"tổng quota {sum(q[2] for q in quotas)} vượt n={n}")
    picked: list[dict] = []
    taken: set[str] = set()
    reserved: dict[str, set[str]] = defaultdict(set)  # nhóm đã có quota riêng của tiêu chí: quota không nhóm cùng tiêu chí lấy ngoài các nhóm này
    for crit, grp, _ in quotas:
        if grp:
            reserved[crit].add(grp)
    for crit, grp, cnt in sorted(quotas, key=lambda q: (q[1] is None, q[0], q[1] or "")):
        pool = sorted((j for j in valid if j["criterion"] == crit and j["judge_id"] not in taken
                       and (grp in group_tags(records[(j["unit_id"], j["attempt"])]) if grp else
                            not (group_tags(records[(j["unit_id"], j["attempt"])]) & reserved.get(crit, set())))), key=lambda j: j["judge_id"])
        if len(pool) < cnt:
            raise QuotaError(f"quota {crit}{'@' + grp if grp else ''}={cnt} thiếu mẫu: chỉ còn {len(pool)} lần chấm hợp lệ")
        chosen = rng.sample(pool, cnt)
        picked += chosen
        taken |= {j["judge_id"] for j in chosen}
    rest = n - len(picked)
    if rest:
        rest_pool = [j for j in valid if j["judge_id"] not in taken]
        others = [j for j in rest_pool if j["criterion"] not in {q[0] for q in quotas}] or rest_pool
        if len(others) < rest:
            raise QuotaError(f"phần còn lại cần {rest} mẫu nhưng chỉ có {len(others)} lần chấm")
        picked += choose(others, rest, rng.randrange(2**31))
    rng.shuffle(picked)
    return picked


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--quota", action="append", default=[], metavar="TIEU_CHI[@NHOM]=SO",
                    help="số mẫu bắt buộc theo tiêu chí (và nhóm, ví dụ answer-correct@AC-11=10); lặp lại được; phần còn lại chia đều")
    ap.add_argument("--from-sample", metavar="RUN_ID", help="dùng đúng seed và danh sách judge_id của phiếu cũ (sample.json của lần chạy đó)")
    args = ap.parse_args(argv)
    raw = TMP / args.run_id / "raw"
    if not raw.exists() and (RESULTS / args.run_id / "records.jsonl").exists():
        raw = RESULTS / args.run_id  # lần chạy chính thức đã lưu ở results/<run_id>/ (chỉ đọc)
    records = {(r["unit_id"], r["attempt"]): r for r in load_jsonl(raw / "records.jsonl")}
    judgments = load_jsonl(raw / "judgments.jsonl")
    if not judgments:
        print("Không có kết quả giám khảo trong", raw)
        return 2
    old_sample = None
    quotas: list[tuple[str, str | None, int]] = []
    if args.from_sample:
        old_sample = json.loads((TMP / args.from_sample / "kappa" / "sample.json").read_text(encoding="utf-8"))
    seed = args.seed if args.seed is not None else (old_sample["seed"] if old_sample else random.SystemRandom().randrange(1, 2**31))
    valid, excluded = filter_valid(judgments, records)
    if old_sample:
        if seed != old_sample["seed"]:
            print(f"DỪNG: --seed {seed} khác seed {old_sample['seed']} của phiếu cũ")
            return 2
        by_id = {j["judge_id"]: j for j in valid}
        missing = [i for i in old_sample["judge_ids"] if i not in by_id]
        if missing:
            print(f"DỪNG: {len(missing)} judge_id của phiếu cũ không có kết quả hợp lệ trong {args.run_id}: {missing[:5]}")
            return 2
        picked = [by_id[i] for i in old_sample["judge_ids"]]  # đúng thứ tự phiếu cũ
    elif args.quota:
        try:
            quotas = [parse_quota(q) for q in args.quota]
            picked = choose_quota(valid, records, args.n, seed, quotas)
        except QuotaError as e:
            print("DỪNG:", e)
            return 2
    else:
        picked = choose(valid, args.n, seed)
    out = args.out or TMP / args.run_id / "kappa"
    out.mkdir(parents=True, exist_ok=True)
    canary_file = raw / "canary.txt"
    canary = canary_file.read_text(encoding="utf-8").strip() if canary_file.exists() else None
    cards, hidden = [], []
    for k, j in enumerate(picked, 1):
        rec = records[(j["unit_id"], j["attempt"])]
        item = golden_by_id()[rec["item_id"]] if rec["kind"] == "single" else scenario_by_id()[rec["item_id"]]
        text = build_input(j["criterion"], rec, j["turn"], item)
        rub = rubric_text(j["criterion"])  # theo config hiện hành (tên file lấy từ config.rubrics)
        nut_pass, nut_fail = button_labels(j["criterion"])
        note = ("ví dụ rubric trùng sự thật `04#7` được nói trong notes G-025 (golden/README.md, G1-2-06)"
                if rec["item_id"] == "G-025" else "")
        cards.append({"stt": k, "judge_id": j["judge_id"], "tieu_chi": j["criterion"],
                      "pass_nghia_la": pass_meaning(j["criterion"]), "nut_pass": nut_pass, "nut_fail": nut_fail,
                      "cau_hoi_cham": question_of(rub),
                      "dinh_nghia": definition_of(rub), "luu_y": note, "dau_vao": scrub(text, canary),
                      "nguoi_cham": "", "ghi_chu": ""})
        hidden.append({"judge_id": j["judge_id"], "tieu_chi": j["criterion"], "giam_khao": j["verdict"]})
    with (out / "phieu-cham.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, list(cards[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(cards)
    hidden_dir = out / "giam-khao-khong-xem-truoc"
    hidden_dir.mkdir(exist_ok=True)
    with (hidden_dir / "ket-qua-giam-khao.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, ["judge_id", "tieu_chi", "giam_khao"], lineterminator="\n")
        w.writeheader()
        w.writerows(hidden)
    md = [f"# Phiếu chấm độ tin cậy giám khảo, lần chạy {args.run_id}", "",
          "File này là phiếu chấm cho người dùng: mỗi mẫu có đầu vào giám khảo nhận và câu hỏi chấm.", "",
          f"- **Seed**: {seed}", f"- **Số mẫu**: {len(cards)}",
          "- **Cách điền**: ghi PASS hoặc FAIL ở cột nguoi_cham của phieu-cham.csv theo quy ước của tiêu chí", ""]
    for c in cards:
        md += [f"## Mẫu {c['stt']}: {c['tieu_chi']}", "", f"Câu hỏi chấm: {c['cau_hoi_cham']}", "",
               c["pass_nghia_la"], ""]
        if c["luu_y"]:
            md += [f"Lưu ý: {c['luu_y']}", ""]
        md += ["Định nghĩa của rubric:", "", c["dinh_nghia"], "", "```", c["dau_vao"],
               "```", "", "Kết quả của bạn: ____ (PASS hoặc FAIL)", ""]
    (out / "phieu-cham.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))
    per = defaultdict(int)
    for c in cards:
        per[c["tieu_chi"]] += 1
    quota_meta = [{"criterion": c, "group": g, "n": k} for c, g, k in quotas] if quotas else []
    per_cg: dict[str, int] = defaultdict(int)
    for j in picked:
        for tag in sorted(group_tags(records[(j["unit_id"], j["attempt"])])):
            per_cg[f"{j['criterion']}@{tag}"] += 1
    meta_path = RESULTS / args.run_id / "meta.json"
    run_meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else (
        json.loads((TMP / args.run_id / "meta.json").read_text(encoding="utf-8")) if (TMP / args.run_id / "meta.json").exists() else {})
    run_sha = (run_meta.get("preflight") or {}).get("golden_sha256") or {}
    rubric_files = {c: rubric_name(c) for c in per}
    sha_ok = {c: (run_sha.get(f"golden/judge/{n}") == sha256_file(GOLDEN / "judge" / n)) if run_sha.get(f"golden/judge/{n}") else None
              for c, n in rubric_files.items()}
    write_json(out / "sample.json", {"run_id": args.run_id, "seed": seed, "n": len(cards), "per_criterion": dict(per),
                                     "from_sample": args.from_sample, "rubric_files": rubric_files, "rubric_sha_matches_run": sha_ok,
                                     "quota": quota_meta, "per_criterion_group": per_cg,
                                     "method": "chia đều theo tiêu chí, phần dư theo thứ tự trộn bằng seed, chọn ngẫu nhiên trong tiêu chí",
                                     "excluded_empty_required_field": [{"judge_id": a, "field": b} for a, b in excluded],
                                     "judge_ids": [c["judge_id"] for c in cards]})
    bad_sha = [c for c, ok in sha_ok.items() if ok is False]
    if bad_sha:
        print(f"CẢNH BÁO: rubric {bad_sha} khác SHA-256 ghi trong meta của {args.run_id}")
    print(f"Seed {seed}; {len(cards)} mẫu theo tiêu chí {dict(per)}; loại {len(excluded)} lần chấm có đầu vào rỗng ở trường bắt buộc; ghi vào {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
