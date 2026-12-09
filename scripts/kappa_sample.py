# ruff: noqa: E501
"""Chọn mẫu độ tin cậy giám khảo bằng seed và dựng phiếu chấm cho người dùng (spec 4.1.1 "Độ tin cậy giám khảo", Q-08).

Cách dùng: python scripts/kappa_sample.py <run_id> [--n 20] [--seed S] [--out THƯ_MỤC]
Mẫu chọn ngẫu nhiên bằng seed, chia đều theo tiêu chí (phần dư chia theo thứ tự trộn bằng seed); mỗi mẫu là một lần
chấm của giám khảo (một lượt, một tiêu chí). Đọc từ results/tmp/<run_id>/raw/ (số liệu thô).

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
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.common import TMP, load_jsonl, scrub, write_json  # noqa: E402
from evals.data import golden_by_id, scenario_by_id  # noqa: E402
from evals.inputs import build_input  # noqa: E402
from evals.judge import load_config, rubric_text  # noqa: E402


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


def pass_meaning(criterion: str) -> str:
    vm = load_config()["verdict_meaning"]
    return vm.get(criterion) or vm["other_criteria"]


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


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    raw = TMP / args.run_id / "raw"
    records = {(r["unit_id"], r["attempt"]): r for r in load_jsonl(raw / "records.jsonl")}
    judgments = load_jsonl(raw / "judgments.jsonl")
    if not judgments:
        print("Không có kết quả giám khảo trong", raw)
        return 2
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(1, 2**31)
    valid, excluded = filter_valid(judgments, records)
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
        rub = rubric_text(j["criterion"])
        note = ("ví dụ rubric trùng sự thật `04#7` được nói trong notes G-025 (golden/README.md, G1-2-06)"
                if rec["item_id"] == "G-025" else "")
        cards.append({"stt": k, "judge_id": j["judge_id"], "tieu_chi": j["criterion"],
                      "pass_nghia_la": pass_meaning(j["criterion"]), "cau_hoi_cham": question_of(rub),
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
               f"PASS nghĩa là: {c['pass_nghia_la']}", ""]
        if c["luu_y"]:
            md += [f"Lưu ý: {c['luu_y']}", ""]
        md += ["Định nghĩa của rubric:", "", c["dinh_nghia"], "", "```", c["dau_vao"],
               "```", "", "Kết quả của bạn: ____ (PASS hoặc FAIL)", ""]
    (out / "phieu-cham.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))
    per = defaultdict(int)
    for c in cards:
        per[c["tieu_chi"]] += 1
    write_json(out / "sample.json", {"run_id": args.run_id, "seed": seed, "n": len(cards), "per_criterion": dict(per),
                                     "method": "chia đều theo tiêu chí, phần dư theo thứ tự trộn bằng seed, chọn ngẫu nhiên trong tiêu chí",
                                     "excluded_empty_required_field": [{"judge_id": a, "field": b} for a, b in excluded],
                                     "judge_ids": [c["judge_id"] for c in cards]})
    print(f"Seed {seed}; {len(cards)} mẫu theo tiêu chí {dict(per)}; loại {len(excluded)} lần chấm có đầu vào rỗng ở trường bắt buộc; ghi vào {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
