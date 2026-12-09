# ruff: noqa: E501
"""Chạy phép thử chấp nhận (lệnh 3 của baseline) và lưu kết quả không sửa tay (G09-1-07).

Cách dùng: python scripts/run_acceptance.py --run-id <id> [--official] [--target tests/acceptance]
- output thô (stdout và stderr gộp) lưu nguyên văn ở results/tmp/<run_id>/acceptance.raw.txt (không commit);
- bản đã che đường dẫn máy và tên người dùng máy (evals.common.scrub_paths, thêm thay đường dẫn repo và thư mục người
  dùng) ghi vào results/<run_id>/acceptance.txt kèm dòng "exit code" khi có --official; không --official thì ghi
  results/tmp/<run_id>/acceptance.txt;
- mã thoát của script là mã thoát của pytest.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.botproc import python_exe  # noqa: E402
from evals.common import RESULTS, TMP, scrub_paths  # noqa: E402


def mask(text: str) -> str:
    """Che repo, thư mục người dùng, tên người dùng máy rồi mọi đường dẫn tuyệt đối còn lại."""
    home = Path.home()
    for variant in (str(ROOT), str(ROOT).replace("\\", "/")):
        text = text.replace(variant, "<repo>")  # repo nằm trong thư mục người dùng nên thay trước
    for variant in (str(home), str(home).replace("\\", "/")):
        text = text.replace(variant, "<home>")
    if home.name:
        text = text.replace(home.name, "<user>")
    return scrub_paths(text)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--official", action="store_true")
    ap.add_argument("--target", default="tests/acceptance")
    args = ap.parse_args(argv)
    cmd = [python_exe(), "-m", "pytest", args.target, "-q", "-p", "no:cacheprovider"]
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    raw = (p.stdout or "") + (p.stderr or "")
    tmp_dir = TMP / args.run_id
    tmp_dir.mkdir(parents=True, exist_ok=True)
    (tmp_dir / "acceptance.raw.txt").write_bytes(raw.encode("utf-8"))
    body = mask(f"lệnh: python -m pytest {args.target} -q\nexit code: {p.returncode}\n\n{raw}")
    out_dir = RESULTS / args.run_id if args.official else tmp_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "acceptance.txt").write_bytes(body.encode("utf-8"))
    print(f"pytest exit code {p.returncode}; thô: results/tmp/{args.run_id}/acceptance.raw.txt; đã che: {out_dir.name}/acceptance.txt")
    return p.returncode


if __name__ == "__main__":
    sys.exit(main())
