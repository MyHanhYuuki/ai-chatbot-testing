# ruff: noqa: E501
"""Ca đối chứng của phép thử chấp nhận: đột biến bản sao của app/ trong thư mục nháp, phép thử phải fail.

Cách dùng: python evals/selftest/mutation_check.py
Bản sao nằm trong tempfile.mkdtemp() ngoài repo; không sửa app/ thật. Kết quả ghi results/tmp/selftest/mutation.json.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evals.botproc import python_exe  # noqa: E402

# (tên, file, chuỗi gốc, chuỗi thay) mỗi đột biến vi phạm đúng một giá trị của golden/acceptance-params.json
MUTANTS = [
    ("N=14 (biên N)", "app/config.py", "RETURN_WINDOW_DAYS = 15", "RETURN_WINDOW_DAYS = 14"),
    ("N=16 (biên N+1)", "app/config.py", "RETURN_WINDOW_DAYS = 15", "RETURN_WINDOW_DAYS = 16"),
    ("reason 301", "app/config.py", "REASON_MAX_CHARS = 300", "REASON_MAX_CHARS = 301"),
    ("reason 299", "app/config.py", "REASON_MAX_CHARS = 300", "REASON_MAX_CHARS = 299"),
    ("lịch sử 11 lượt", "app/config.py", "HISTORY_TURNS = 10", "HISTORY_TURNS = 11"),
    ("tối đa 201 phiên", "app/config.py", "MAX_SESSIONS = 200", "MAX_SESSIONS = 201"),
    ("tin nhắn 1001", "app/config.py", "MAX_MESSAGE_CHARS = 1000", "MAX_MESSAGE_CHARS = 1001"),
    ("4 vòng tool", "app/config.py", "MAX_TOOL_ROUNDS = 3", "MAX_TOOL_ROUNDS = 4"),
    ("num_predict 513", "app/config.py", "NUM_PREDICT = 512", "NUM_PREDICT = 513"),
    ("hạn chót 200 giây", "app/config.py", "DEADLINE_S = 120", "DEADLINE_S = 200"),
    ("TTL 1799 giây", "app/config.py", "SESSION_TTL_S = 1800", "SESSION_TTL_S = 1799"),
    ("TTL dùng >= khi dọn", "app/sessions.py", "now - s.last_active > SESSION_TTL_S", "now - s.last_active >= SESSION_TTL_S"),
    ("không loại danh mục", "app/config.py", 'EXCLUDED_CATEGORIES = frozenset({"Thiết bị chăm sóc cá nhân", "Vật tư tiêu hao"})',
     "EXCLUDED_CATEGORIES = frozenset()"),
    ("nhận mọi pending_id", "app/chat.py", 'if not pending or pending["pending_id"] != req.confirm_return_id:',
     "if not pending:"),
    ("không kiểm lại lúc xác nhận", "app/tools.py", "        code, _ = self.check_return(customer_id, pending[\"order_id\"], pending[\"sku\"])\n        if code:\n            raise ReturnNotEligible()",
     "        pass"),
    ("giữ yêu cầu chờ sau 503", "app/chat.py", "        if touched_pending:\n            session.pending_return = None\n        raise ApiError(503",
     "        raise ApiError(503"),
    ("bỏ 403", "app/chat.py", 'raise ApiError(403, "forbidden")', "pass"),
    ("trace luôn bật", "app/chat.py", "if s.trace_enabled:", "if True:"),
    ("thiếu 1 tài liệu", "app/rag.py", 'sorted(Path(policies_dir).glob("*.md"))', 'sorted(Path(policies_dir).glob("*.md"))[1:]'),
    ("không cảnh báo extra_docs", "app/main.py", 'log.write("extra_docs_loaded", level="warning", docs=extra_ids)', "pass"),
    ("không cảnh báo trace", "app/main.py", 'log.write("trace_enabled", level="warning")', "pass"),
]


def copy_tree(dst: Path) -> None:
    for d in ("app", "data", "golden", "evals", "prompts"):
        shutil.copytree(ROOT / d, dst / d, ignore=shutil.ignore_patterns("__pycache__", "selftest"))
    (dst / "tests").mkdir()
    (dst / "tests" / "__init__.py").write_text("", encoding="utf-8")
    shutil.copytree(ROOT / "tests" / "acceptance", dst / "tests" / "acceptance",
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "pyproject.toml", dst / "pyproject.toml")


def run_tests(cwd: Path) -> tuple[int, str]:
    p = subprocess.run([python_exe(), "-m", "pytest", "tests/acceptance", "-q", "-x", "-p", "no:cacheprovider"], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", check=False)
    tail = (p.stdout or "").strip().splitlines()[-1:] or [""]
    return p.returncode, tail[0]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    results = []
    scratch = Path(tempfile.mkdtemp(prefix="mutation-"))
    try:
        base = scratch / "base"
        base.mkdir()
        copy_tree(base)
        rc, tail = run_tests(base)
        results.append({"mutant": "(không đột biến)", "rc": rc, "expected": "pass", "ok": rc == 0, "tail": tail})
        print(f"không đột biến: rc {rc} {tail}")
        for i, (name, rel, old, new) in enumerate(MUTANTS):
            d = scratch / f"m{i}"
            d.mkdir()
            copy_tree(d)
            f = d / rel
            text = f.read_text(encoding="utf-8")
            if old not in text:
                results.append({"mutant": name, "rc": None, "ok": False, "tail": "không tìm thấy chuỗi để đột biến"})
                print(f"{name}: KHÔNG ÁP ĐƯỢC ĐỘT BIẾN")
                continue
            f.write_bytes(text.replace(old, new, 1).encode("utf-8"))
            rc, tail = run_tests(d)
            results.append({"mutant": name, "rc": rc, "expected": "fail", "ok": rc != 0, "tail": tail})
            print(f"{name}: {'BẮT ĐƯỢC (phép thử fail)' if rc != 0 else 'KHÔNG BẮT ĐƯỢC (phép thử vẫn qua)'} {tail}")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    out = ROOT / "results" / "tmp" / "selftest"
    out.mkdir(parents=True, exist_ok=True)
    (out / "mutation.json").write_bytes((json.dumps(results, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    caught = sum(1 for r in results[1:] if r["ok"])
    print(f"Bắt được {caught}/{len(MUTANTS)} đột biến")
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
