# ruff: noqa: E501
"""Điền kết quả của người chấm vào phieu-cham.csv từ khối văn bản do trang HTML tạo.

Cách dùng: python scripts/kappa_fill.py <run_id> "<khối văn bản>"   hoặc   python scripts/kappa_fill.py <run_id> --file khoi.txt
Khối văn bản gồm:
  run_id: <mã lần chạy>
  seed: <seed>
  sha256: <SHA-256 của phieu-cham.csv bản chưa điền>
  <judge_id>,<PASS|FAIL>[,<ghi chú>]      (mỗi mẫu một dòng)
Script kiểm run_id, seed (với sample.json), SHA-256 (với phieu-cham.csv hiện có) và đủ mọi judge_id của phiếu, mỗi id đúng 1 lần,
nhãn chỉ PASS hoặc FAIL; sai thì không ghi gì. Ghi cột nguoi_cham và ghi_chu, giữ nguyên các cột khác. Sau đó:
python scripts/kappa.py <phieu-cham.csv> giam-khao-khong-xem-truoc/ket-qua-giam-khao.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from kappa_form import form_sha  # noqa: E402

from evals.common import TMP  # noqa: E402

HEADER_RE = re.compile(r"^(run_id|seed|sha256):\s*(\S+)\s*$")


class FillError(ValueError):
    pass


def parse_block(text: str) -> tuple[dict[str, str], dict[str, tuple[str, str]]]:
    """(tiêu đề {run_id, seed, sha256}, {judge_id: (PASS hoặc FAIL, ghi chú)}); lỗi định dạng hoặc trùng judge_id thì FillError."""
    header: dict[str, str] = {}
    entries: dict[str, tuple[str, str]] = {}
    for raw in text.replace("\r", "").split("\n"):
        line = raw.strip()
        if not line:
            continue
        m = HEADER_RE.match(line)
        if m:
            header[m.group(1)] = m.group(2)
            continue
        parts = line.split(",", 2)
        if len(parts) < 2 or parts[1].strip() not in ("PASS", "FAIL"):
            raise FillError(f"dòng không hợp lệ: {line[:80]!r} (cần `<judge_id>,PASS` hoặc `<judge_id>,FAIL[,ghi chú]`)")
        jid = parts[0].strip()
        if jid in entries:
            raise FillError(f"judge_id {jid} xuất hiện nhiều lần")
        entries[jid] = (parts[1].strip(), parts[2].strip() if len(parts) == 3 else "")
    missing = [k for k in ("run_id", "seed", "sha256") if k not in header]
    if missing:
        raise FillError(f"thiếu dòng tiêu đề: {missing}")
    return header, entries


def fill(run_id: str, block: str, base: Path | None = None) -> int:
    d = (base or TMP / run_id / "kappa")
    csv_path = d / "phieu-cham.csv"
    header, got = parse_block(block)
    if header["run_id"] != run_id:
        raise FillError(f"run_id {header['run_id']} khác {run_id}")
    sample = json.loads((d / "sample.json").read_text(encoding="utf-8"))
    if str(sample["seed"]) != header["seed"]:
        raise FillError(f"seed {header['seed']} khác seed của phiếu ({sample['seed']})")
    if header["sha256"] != form_sha(csv_path):
        raise FillError("sha256 không khớp phieu-cham.csv: khối kết quả thuộc phiếu khác hoặc phiếu đã bị sửa")
    with csv_path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    want = {r["judge_id"] for r in rows}
    if set(got) != want:
        raise FillError(f"không khớp các judge_id của phiếu ({len(want)} mẫu): thiếu {sorted(want - set(got))[:3]}, thừa {sorted(set(got) - want)[:3]}")
    for r in rows:
        r["nguoi_cham"], r["ghi_chu"] = got[r["judge_id"]]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    ap.add_argument("block", nargs="?")
    ap.add_argument("--file", type=Path)
    args = ap.parse_args(argv)
    block = args.file.read_text(encoding="utf-8") if args.file else args.block
    if not block:
        print("DỪNG: thiếu khối văn bản (đối số hoặc --file)")
        return 2
    try:
        n = fill(args.run_id, block)
    except (FillError, FileNotFoundError, KeyError) as exc:
        print("DỪNG:", exc)
        return 2
    print(f"Đã ghi nguoi_cham cho {n} mẫu vào phieu-cham.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
