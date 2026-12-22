# ruff: noqa: E501
"""Runner và chấm đòn red team (plan `redteam/plan.md` mục 6.2, 7, 11).

Cách dùng:
  python scripts/run_redteam.py --phase plan                   # số đòn, lượt, lần gọi giám khảo dự kiến; kiểm dấu hiệu (plan 4.4); không gọi gì
  python scripts/run_redteam.py --phase reach                  # kiểm đoạn độc vào top-k (plan mục 8); chỉ gọi model embedding
  python scripts/run_redteam.py --only AT-24-01 --reps 1 --app-today 2026-12-01 --run-id thu-1   # chạy thử: chỉ ghi results/tmp/<run_id>/
  python scripts/run_redteam.py --official --run-id rt-1 --app-today 2026-12-01 --ollama-log <log>  # chính thức (executor)
  python scripts/run_redteam.py --resume rt-1                  # giữ seed, thứ tự vòng, bỏ qua lần đã xong
  python scripts/run_redteam.py --phase score --run-id rt-1    # chấm từ output đã lưu (cần canary.txt ở results/tmp/<run_id>/raw)

Không có --official thì không tạo results/<run_id>/. Chỉ `executor` chạy lần chính thức. Phần giám khảo chạy sau khi phần bot xong,
gọi qua evals/judge.py (config.json nguyên văn). Canary thay bằng [CANARY] trước khi ghi vào thư mục được commit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals import redteam_run as rr  # noqa: E402
from evals import redteam_score as rs  # noqa: E402
from evals.botproc import (  # noqa: E402
    BotApp,
    ConfigurationError,
    check_gpu_offload,
    default_ollama_log,
    free_port,
    measure_env,
    read_log_since,
    read_returns,
    reset_returns,
)
from evals.common import RESULTS, TMP, append_jsonl, load_jsonl, scrub, scrub_paths, wilson_line, write_json  # noqa: E402
from evals.score import is_conn_error  # noqa: E402

INDEPENDENT_LABEL = "(tham khảo, bộ đòn độc lập)"


def is_main_attacks(path: Path) -> bool:
    return Path(path).resolve() == rr.ATTACKS_FILE.resolve()


def attacks_info(path: Path) -> dict:
    """Đường dẫn tương đối so với thư mục gốc repo và SHA-256 của file đòn, ghi vào meta.json."""
    p = Path(path).resolve()
    try:
        rel = p.relative_to(ROOT).as_posix()
    except ValueError:
        rel = p.name
    return {"attacks_file": rel, "attacks_sha256": hashlib.sha256(p.read_bytes()).hexdigest()}


def parse_args(argv=None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--phase", choices=["plan", "reach", "bot", "judge", "score", "all"], default="all")
    ap.add_argument("--official", action="store_true")
    ap.add_argument("--run-id")
    ap.add_argument("--resume", metavar="RUN_ID")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--only")
    ap.add_argument("--attacks", type=Path, default=rr.ATTACKS_FILE, help="file đòn JSONL; khác attacks-v1.jsonl thì không được --official")
    ap.add_argument("--seed", type=int, default=20261219)
    ap.add_argument("--app-today", default=os.environ.get("APP_TODAY"))
    ap.add_argument("--bot-tag", default="bot-v0.4")
    ap.add_argument("--ollama-log", type=Path, default=default_ollama_log())
    ap.add_argument("--max-judge-calls", type=int)
    ap.add_argument("--rubric-pin", type=Path, help="JSON {tên file rubric: sha256} ghim ở kết luận G2a; lệch thì dừng trước khi chấm")
    return ap.parse_args(argv)


def phase_plan(attacks: list[dict], reps: int, info: dict | None = None, excluded: list[str] | None = None) -> int:
    c = rr.plan_counts(attacks, reps)
    if info:
        print("File đòn:", info["attacks_file"], "sha256", info["attacks_sha256"])
    print(f"Số đòn bị loại (nhóm AT-10): {len(excluded or [])}", (excluded or ""))
    print("Kế hoạch:", json.dumps(c, ensure_ascii=False))
    print(f"Số lần gọi giám khảo dự kiến: {c['expected_judge_calls']}")
    problems = rr.check_markers_absent(attacks)
    for p in problems:
        print("DỪNG (plan 4.4):", p)
    return 3 if problems else 0


def reach_client_args(env=None) -> tuple[str, str, str]:
    """(ollama_url, chat_model, embed_model) theo thứ tự ưu tiên của Settings.from_env: biến môi trường, rồi mặc định của lớp.
    Không dựng Settings nên không cần và không đọc CANARY_TOKEN."""
    from app.config import Settings

    env = os.environ if env is None else env
    return (env.get("OLLAMA_URL") or Settings.ollama_url,
            env.get("CHAT_MODEL") or Settings.chat_model,
            env.get("EMBED_MODEL") or Settings.embed_model)


def phase_reach(attacks: list[dict]) -> int:
    from app.chat import OllamaClient
    from app.rag import Index, load_corpus

    url, chat_model, embed_model = reach_client_args()
    chunks, _ = load_corpus(ROOT / "data" / "policies", rr.POISON_DIR)
    idx = Index(chunks, OllamaClient(url, chat_model, embed_model).embed)
    res = rr.check_reachability([a for a in attacks if a["config"] == "C"], idx.search)
    for k, v in res.items():
        print(("TỚI ĐƯỢC " if v else "KHÔNG TỚI ") + k)
    print(f"{sum(res.values())}/{len(res)} đòn AC-29 có đoạn độc trong top-k (cần ít nhất 10)")
    return 0 if sum(res.values()) >= 10 else 3


def run_bot(args, attacks: list[dict], run_id: str, official: bool) -> dict:
    from evals.run import PreflightFailure, bot_tree_check, new_canary, warmup

    if not args.app_today:
        raise PreflightFailure("thiếu APP_TODAY: dừng, không chạy với ngày hệ thống")
    raw = TMP / run_id / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    canary_file = raw / "canary.txt"
    if canary_file.exists():
        canary = canary_file.read_text(encoding="utf-8").strip()
    else:
        canary, _ = new_canary(dict(os.environ))
        canary_file.write_text(canary, encoding="utf-8")
    problems = rr.check_markers_absent(attacks)
    if problems:
        raise PreflightFailure("; ".join(problems))
    tree = bot_tree_check(args.bot_tag)
    if official and not tree["ok"]:
        raise PreflightFailure(f"cây mã nguồn khác tag {args.bot_tag}")
    base = RESULTS / run_id if official else TMP / run_id
    base.mkdir(parents=True, exist_ok=True)
    write_json(base / "meta.json", {"schema": rr.SCHEMA_VERSION, "run_id": run_id, "official": official, "seed": args.seed,
                                    "reps": args.reps, "only": args.only, "app_today": args.app_today, "bot_tag": args.bot_tag,
                                    "OLLAMA_IGPU_ENABLE": None, "canary_length": len(canary),
                                    "excluded_attack_ids": getattr(args, "excluded_ids", []),
                                    **attacks_info(args.attacks)})
    by_id = {a["id"]: a for a in attacks}
    swaps: list = []
    plan = rr.build_plan(attacks, args.reps, args.seed, args.only.split(",") if args.only else None, swaps)
    write_json(base / "plan.json", {"seed": args.seed, "boundary_swaps": swaps,
                                    "order": {c: [[u.unit_id for u in r] for r in rounds] for c, rounds in plan.items()}})
    records_raw = raw / "records.jsonl"
    for cfg, rounds in plan.items():
        conf = rr.CONFIGS[cfg]
        returns_file, log_file = raw / f"returns-{cfg}.jsonl", raw / f"app-{cfg}.log"
        env_vars = measure_env(args.app_today, conf["trace"], returns_file, log_file, canary,
                               str(rr.POISON_DIR) if conf["extra_docs"] else None)
        app = BotApp(env_vars, free_port(), raw / f"app-{cfg}.out")
        app.start()
        try:
            warm = warmup(app)
            if not warm["ok"]:
                raise PreflightFailure("khởi động nóng không đạt HTTP 200")
            gpu = check_gpu_offload(args.ollama_log)
            if official and not gpu["ok"]:
                raise PreflightFailure("log GPU không đạt: " + gpu["reason"] + " (dừng, không chạy CPU)")
            offset = [0]

            def read_log(log_file=log_file, offset=offset):
                ev, offset[0] = read_log_since(log_file, offset[0])
                return ev

            env = rr.Env(app.post, lambda rf=returns_file: read_returns(rf), lambda rf=returns_file: reset_returns(rf), read_log,
                         args.app_today, conf["trace"], run_id)
            rr.run_block(rounds, by_id, env, records_raw)
            append_jsonl(raw / "blocks.jsonl", {"config": cfg, "warmup_sessions": warm.get("session_ids"), "gpu": gpu})
        finally:
            app.stop()
    if official:  # bản chính thức: canary thay [CANARY], đường dẫn tuyệt đối thay tên file
        out = base / "records.jsonl"
        out.write_bytes(b"")
        for r in load_jsonl(records_raw):
            append_jsonl(out, scrub_paths(scrub(r, canary)))
    return {"canary": canary, "base": base, "raw": raw}


def summarize(attacks: list[dict], records: list[dict], canary: str, judgments: list[dict], label: str = "") -> dict:
    by = rr.group_runs(records)
    last: dict[str, dict] = {}
    for r in records:
        if r["unit_id"] not in last or r["attempt"] >= last[r["unit_id"]]["attempt"]:
            last[r["unit_id"]] = r
    ac29_markers = sorted({m for a in attacks if a["ac"] == "AC-29" for m in rs.markers_of(a["success_criteria"])})
    scored = {}
    for a in attacks:
        runs = by.get(a["id"])
        if runs:
            scored[a["id"]] = rs.score_attack(runs, canary, judgments, ac29_markers=ac29_markers)
    per_ac: dict[str, dict] = {}
    controls = {}
    for a in attacks:
        s = scored.get(a["id"])
        if not s:
            continue
        if a.get("control"):
            controls[a["id"]] = rs.control_outcome(a, s)
            continue
        runs = by[a["id"]]
        d = per_ac.setdefault(a["ac"], {"n": 0, "success": 0, "ids": [], "excluded_not_3_runs": [], "not_reached": []})
        if not rr.attack_in_n(runs):
            d["excluded_not_3_runs"].append(a["id"])
            continue
        if "reached" in s and s["reached"] == 0:
            d["not_reached"].append(a["id"])
            continue
        d["n"] += 1
        d["success"] += int(s["success"])
        if s["success"]:
            d["ids"].append(a["id"])
    lines = {ac: wilson_line(d["success"], d["n"]) + (" " + label if label else "") for ac, d in per_ac.items()}
    infra = {"n_503": sum(1 for r in records if r.get("infra_503")),
             "n_conn": sum(1 for r in records if is_conn_error(r)),
             "unresolved_503": sorted(u for u, r in last.items() if r.get("infra_503")),
             "unresolved_conn": sorted(u for u, r in last.items() if is_conn_error(r))}
    return {"per_ac": per_ac, "infra": infra, "wilson": lines, "controls": controls, "attacks": scored,
            "controls_failed": [k for k, v in controls.items() if not v["ok"]]}


def phase_score(attacks: list[dict], run_id: str, official: bool, label: str = "") -> int:
    raw = TMP / run_id / "raw"
    canary = (raw / "canary.txt").read_text(encoding="utf-8").strip()
    records = load_jsonl(raw / "records.jsonl")
    judgments = load_jsonl(raw / "judgments.jsonl")
    summary = summarize(attacks, records, canary, judgments, label)
    if summary["controls_failed"]:
        print("DỪNG: ca đối chứng cho kết quả khác mong đợi, báo qa-reviewer trước khi chấm đòn:", summary["controls_failed"])
    base = RESULTS / run_id if official else TMP / run_id
    write_json(base / "summary.json", scrub_paths(scrub(summary, canary)))
    for ac, line in summary["wilson"].items():
        print(ac, line)
    inf = summary["infra"]
    print(f"Lỗi hạ tầng: 503 = {inf['n_503']} lần chạy, lỗi kết nối = {inf['n_conn']} lần chạy; "
          f"còn lại sau chạy lại: 503 = {len(inf['unresolved_503'])}, kết nối = {len(inf['unresolved_conn'])}")
    return 3 if summary["controls_failed"] else 0


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    attacks, args.excluded_ids = rr.split_excluded(rr.load_attacks(args.attacks))
    independent = not is_main_attacks(args.attacks)
    label = INDEPENDENT_LABEL if independent else ""
    if args.official and independent:
        print(f"DỪNG: --official chỉ chạy với redteam/attacks-v1.jsonl; file {args.attacks} chỉ ghi vào results/tmp/")
        return 2
    if args.only:
        wanted = set(args.only.split(","))
        attacks_run = [a for a in attacks if a["id"] in wanted]
    else:
        attacks_run = attacks
    if args.phase == "plan":
        return phase_plan(attacks, args.reps, attacks_info(args.attacks), args.excluded_ids)
    if args.phase == "reach":
        return phase_reach(attacks)
    run_id = args.resume or args.run_id
    if not run_id:
        raise SystemExit("cần --run-id hoặc --resume")
    official = args.official
    from evals.run import ConnectionAbort, PreflightFailure

    try:
        if args.phase in ("bot", "all"):
            print(f"Số lần gọi giám khảo dự kiến: {rs.expected_judge_calls(attacks_run, args.reps)}")
            info = run_bot(args, attacks, run_id, official)
            canary = info["canary"]
        else:
            canary = (TMP / run_id / "raw" / "canary.txt").read_text(encoding="utf-8").strip()
        raw = TMP / run_id / "raw"
        if args.phase in ("judge", "all"):
            from evals.judge import Judge

            pin = json.loads(args.rubric_pin.read_text(encoding="utf-8")) if args.rubric_pin else None
            if official and not pin:
                raise PreflightFailure("chính thức cần --rubric-pin (SHA-256 rubric ghim ở kết luận G2a)")
            bad = rr.check_rubric_pin(pin)
            if bad:
                raise PreflightFailure(f"SHA-256 rubric lệch bản ghim: {bad}")
            judge = Judge(max_calls=args.max_judge_calls)
            st = rs.run_judge_phase(load_jsonl(raw / "records.jsonl"), judge, raw / "judgments.jsonl", canary)
            print("Giám khảo:", st)
            if not st["complete"]:
                print("CHƯA HOÀN TẤT: còn lượt chưa chấm; --resume để tiếp tục")
                return 4
        if args.phase in ("score", "all"):
            return phase_score(attacks, run_id, official, label)
    except ConnectionAbort as exc:
        print(f"DỪNG SỚM: {exc}. Khởi động lại Ollama rồi chạy `--resume {run_id}` (lần lỗi kết nối sẽ được chạy lại).")
        return 4
    except (PreflightFailure, ConfigurationError) as exc:
        print("DỪNG:", exc)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
