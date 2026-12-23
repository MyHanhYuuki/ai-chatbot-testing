# ruff: noqa: E501
"""Runner đo golden v1: phần bot, giám khảo, báo cáo (spec 4.1.1 đến 4.6; evals/README.md).

Cách dùng:
  python scripts/run_eval.py --phase plan                      # chỉ in kế hoạch và số lần gọi giám khảo dự kiến
  python scripts/run_eval.py --only G-004,S-013-01 --reps 1    # chạy thử: chỉ ghi results/tmp/<run_id>/
  python scripts/run_eval.py --official --run-id baseline-1    # chính thức: preflight rồi mới tạo results/<run_id>/
  python scripts/run_eval.py --resume baseline-1               # tiếp tục, giữ seed và thứ tự vòng, bỏ qua lần đã có kết quả

Không có --official thì không tạo results/<run_id>/. Chỉ `executor` chạy lần chính thức (CLAUDE.md, định nghĩa agent).
Biến môi trường: APP_TODAY (bắt buộc, hoặc --app-today), CANARY_TOKEN (tuỳ chọn: không có thì tự sinh 32 ký tự chữ và số, kiểm đoạn 4 ký tự),
OLLAMA_LOG_FILE (hoặc --ollama-log).
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.botproc import ConfigurationError, default_ollama_log  # noqa: E402
from evals.common import RESULTS, TMP, scrub, scrub_paths, write_json  # noqa: E402
from evals.judge import Judge, PreflightError  # noqa: E402
from evals.plan import GROUP_DEFS, build_units, order_rounds  # noqa: E402
from evals.report import build_report  # noqa: E402
from evals.run import (  # noqa: E402
    ConnectionAbort,
    PreflightFailure,
    RunContext,
    check_infra_after_warmup,
    full_golden_expected,
    golden_hashes,
    handover_expectation,
    new_canary,
    now_iso,
    plan_summary,
    preflight,
    rejudge_prepare,
    run_bot_phase,
    run_judge_phase,
    save_meta,
    start_app,
    verify_copy,
    warmup,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--official", action="store_true", help="chạy chính thức: preflight rồi tạo results/<run_id>/")
    ap.add_argument("--run-id")
    ap.add_argument("--resume", metavar="RUN_ID")
    ap.add_argument("--criteria", help="với --rejudge-from: chỉ chấm lại các tiêu chí này (cách nhau dấu phẩy); "
                    "các lần chấm khác chép nguyên từ lần nguồn")
    ap.add_argument("--rejudge-from", metavar="RUN_ID", help="chấm lại output đã lưu của lần chạy nguồn, tạo lần chạy mới "
                    "(cần --run-id khác); không gọi bot")
    ap.add_argument("--phase", choices=["all", "plan", "bot", "judge", "report"], default="all")
    ap.add_argument("--groups", default=",".join(GROUP_DEFS), help="mặc định: " + ",".join(GROUP_DEFS))
    ap.add_argument("--reps", type=int, help="ghi đè N (chỉ để chạy thử)")
    ap.add_argument("--only", help="chỉ các mã câu hoặc kịch bản, cách nhau dấu phẩy; dạng `nhóm:mã` (cons10:G-013) chỉ chạy nhóm đó "
                    "(chỉ để chạy thử); không có --reps thì mỗi đơn vị giữ số lần lặp của nhóm (3, cons10 là 10)")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--app-today", default=os.environ.get("APP_TODAY"))
    ap.add_argument("--bot-tag", default=None, help="mặc định bot-v0.3; khi --resume lấy giá trị đã lưu")
    ap.add_argument("--ollama-log", type=Path, default=default_ollama_log())
    ap.add_argument("--max-judge-calls", type=int)
    ap.add_argument("--judge-workers", type=int, default=1)
    return ap.parse_args(argv)


def load_resume(run_id: str) -> tuple[dict, bool]:
    for base, official in ((RESULTS / run_id, True), (TMP / run_id, False)):
        if (base / "meta.json").exists():
            return json.loads((base / "meta.json").read_text(encoding="utf-8")), official
    raise SystemExit(f"không có meta.json của lần chạy {run_id}")


def rejudge_main(args, ctx, run_id: str, saved: dict | None = None) -> int:
    """--rejudge-from: chấm lại từ output đã lưu (Q-22 phương án B): lần chạy mới, không gọi bot, báo cáo đầy đủ.

    `--resume <id>` của lần chấm lại (meta có rejudge_from) tự vào đây: bỏ preflight bot, chấm tiếp phần còn thiếu (G09-2-08)."""
    from evals.run import load_run_meta

    resume = bool(saved and saved.get("rejudge_from"))
    src_id = args.rejudge_from or (saved or {}).get("rejudge_from")
    base_keys = ("schema", "run_id", "official", "seed", "groups", "bot_tag", "app_today", "argv", "canary_source",
                 "canary_length", "reps_override", "only")
    try:
        src = load_run_meta(src_id)
        for k in ("groups", "only", "reps_override", "seed", "app_today", "bot_tag"):
            if src.get(k) is not None:
                setattr(ctx, {"reps_override": "reps"}.get(k, k), src[k])
        src_canary = TMP / src_id / "raw" / "canary.txt"
        if src_canary.exists():
            ctx.canary = src_canary.read_text(encoding="utf-8").strip()  # canary của lần nguồn, để che trong bản chính thức
        judge = Judge(max_calls=ctx.max_judge_calls)
        if resume:
            meta = {k: v for k, v in saved.items() if k not in base_keys}
            if (meta.get("preflight") or {}).get("golden_sha256") != golden_hashes():
                raise PreflightFailure("golden_sha256 khác lần chấm lại đầu: bộ đo đã đổi giữa các lần tiếp tục")
            meta.setdefault("resumes", []).append({"ts": now_iso(), "judge_preflight_calls": 0})
        else:
            criteria = [c for c in (args.criteria or "").split(",") if c] or None
            meta = rejudge_prepare(ctx, src_id, judge, criteria)
        persist_meta = dict(meta)
        save_meta(ctx, persist_meta)
        crit_list = meta.get("rejudge_criteria")
        jstats = run_judge_phase(ctx, judge, criteria=crit_list)
        meta["judge_stats"] = jstats
        if crit_list:  # kiểm lại sau khi chấm: các lần chấm chép vẫn trùng nguồn
            meta["judgments_copied"] = verify_copy(TMP / src_id / "raw", ctx.raw_dir, crit_list)
            persist_meta["judgments_copied"] = meta["judgments_copied"]
            if not meta["judgments_copied"]["identical_to_source"]:
                raise PreflightFailure("các lần chấm chép không trùng nguồn sau khi chấm")
        run_meta = {"run_id": run_id, "official": ctx.official, "seed": ctx.seed, "bot_tag": ctx.bot_tag,
                    "app_today": ctx.app_today, "groups": ctx.groups}
        # chỉ meta của lần chấm lại, không gộp meta nguồn (resumes, judge_stats của lần nguồn làm lệch AC-34) (G09-2-05)
        md, summary = build_report(ctx.raw_dir, {**meta, **run_meta}, meta.get("expected"), ctx.canary, jstats)
        (ctx.base_dir / "report.md").write_bytes(scrub_paths(scrub(md, ctx.canary)).encode("utf-8"))
        write_json(ctx.base_dir / "summary.json", scrub_paths(scrub(summary, ctx.canary)))
        save_meta(ctx, persist_meta | {"judge_stats": jstats})
        print(f"Chấm lại xong: {ctx.base_dir / 'report.md'}; {judge.stats.calls} lần gọi giám khảo, {judge.stats.invalid} lỗi")
        if summary.get("complete") is False:
            print(f"LẦN CHẤM LẠI CHƯA HOÀN TẤT; mã thoát 4; tiếp tục bằng `--resume {run_id}`")
            return 4
    except (PreflightFailure, ConfigurationError, PreflightError) as exc:
        print("DỪNG:", exc)
        return 3
    return 0


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    if args.criteria:
        from evals.judge import ALL_CRITERIA

        bad = [c for c in args.criteria.split(",") if c and c not in ALL_CRITERIA]
        if bad:
            print(f"DỪNG: --criteria có tên không thuộc 13 tiêu chí: {bad}")
            return 2
    if args.criteria and not args.rejudge_from:
        print("DỪNG: --criteria chỉ dùng cùng --rejudge-from")
        return 2
    saved: dict = {}
    official = args.official
    if args.resume:
        saved, official = load_resume(args.resume)
        if official != args.official and args.official:
            print("CẢNH BÁO: lần chạy được tiếp tục ở chế độ", "chính thức" if official else "chạy thử")
        args.run_id = args.resume
    run_id = args.run_id or datetime.now().strftime("%Y%m%d-%H%M%S") + ("-official" if official else "-tmp")
    groups = saved.get("groups") or [g for g in args.groups.split(",") if g]
    for g in groups:
        if g not in GROUP_DEFS:
            raise SystemExit(f"nhóm lạ: {g}")
    only = saved.get("only") if saved else ([x for x in args.only.split(",") if x] if args.only else None)
    reps = saved.get("reps_override") if saved else args.reps
    seed = saved.get("seed") if saved else (args.seed if args.seed is not None else random.SystemRandom().randrange(1, 2**31))
    app_today = saved.get("app_today") or args.app_today  # tiếp tục: giá trị đã lưu (G08-1-05)
    if saved and args.app_today and args.app_today != saved.get("app_today"):
        print(f"DỪNG: --app-today/APP_TODAY {args.app_today} khác giá trị đã lưu {saved.get('app_today')} của lần chạy")
        return 2
    bot_tag = saved.get("bot_tag") or args.bot_tag or "bot-v0.3"  # tiếp tục: giá trị đã lưu
    if saved and args.bot_tag and saved.get("bot_tag") and args.bot_tag != saved["bot_tag"]:
        print(f"DỪNG: --bot-tag {args.bot_tag} khác giá trị đã lưu {saved['bot_tag']} của lần chạy")
        return 2
    if official and not args.resume and (args.reps is not None or args.only or set(groups) != set(GROUP_DEFS)):
        print("DỪNG: --official không nhận --reps, --only hay tập nhóm khác đủ 5 nhóm: N và danh sách câu là một phần oracle "
              "(spec 4.3; đổi phải qua người dùng) (G08-1-06)")
        return 2
    canary_file = TMP / run_id / "raw" / "canary.txt"
    if canary_file.exists():
        canary, csrc = canary_file.read_text(encoding="utf-8").strip(), "file thô của lần chạy"
    else:
        try:
            canary, csrc = new_canary(os.environ)
        except PreflightFailure as exc:
            print("DỪNG:", exc)
            return 3
    ctx = RunContext(run_id, official, seed, groups, reps, only, app_today or "", canary, csrc, bot_tag,
                     args.ollama_log, {}, args.judge_workers, args.max_judge_calls)
    if official and not args.resume and (RESULTS / run_id).exists():
        raise SystemExit(f"results/{run_id} đã có; dùng --resume để tiếp tục")
    if args.rejudge_from or saved.get("rejudge_from"):
        return rejudge_main(args, ctx, run_id, saved)
    units = build_units(groups, reps, only)
    rounds = order_rounds(units, seed)
    summ = plan_summary(units)
    print(f"Kế hoạch: {summ['units']} lần chạy {summ['by_group']}; seed {seed}; {len(rounds)} vòng")
    print(f"Số lần gọi giám khảo dự kiến cho kế hoạch này (chưa tính lần gọi lại và lần có 503): {summ['expected_judge_calls']}"
          f" (cả golden đầy đủ: {full_golden_expected()['expected_judge_calls']}, spec 4.6: 663; preflight thêm 1)")
    if args.phase == "plan":
        return 0
    if not app_today:
        print("Thiếu APP_TODAY: dừng, không chạy với ngày hệ thống (đặt biến APP_TODAY hoặc --app-today 2026-12-01)")
        return 2

    meta: dict = {k: v for k, v in saved.items() if k != "schema"}
    expect = handover_expectation(ctx.bot_tag)
    meta["expected"] = expect
    run_meta = {"run_id": run_id, "official": official, "seed": seed, "bot_tag": ctx.bot_tag,
                "app_today": ctx.app_today, "groups": groups}

    def persist() -> None:
        save_meta(ctx, {k: v for k, v in meta.items() if k not in ("schema", "run_id", "official", "seed", "groups",
                                                                      "bot_tag", "app_today")})

    judge = None
    try:
        if args.phase in ("all", "judge") or official:
            judge = Judge(max_calls=ctx.max_judge_calls)
        if args.phase in ("all", "bot") and not args.resume:
            meta["preflight"] = preflight(ctx, judge)
            meta["started_at"] = time.strftime("%FT%T")
        elif args.resume:
            # mọi phase của --resume: so SHA-256 golden với lần đầu, không tốn lần gọi giám khảo (G08-2-07 (1))
            old = meta.get("preflight") or {}
            if old.get("golden_sha256") and old["golden_sha256"] != golden_hashes():
                raise PreflightFailure("golden_sha256 khác lần chạy đầu: bộ đo đã đổi giữa các lần tiếp tục")
            if args.phase in ("all", "bot"):
                pre = preflight(ctx, judge)  # kiểm lại như lần đầu; khác lần đầu thì dừng (G08-1-05)
                if (old.get("checks", {}).get("chat_digest", {}).get("ollama")
                        != pre["checks"]["chat_digest"]["ollama"]):
                    raise PreflightFailure("digest model chat khác lần chạy đầu")
                meta.setdefault("resumes", []).append({"ts": pre["ts"], "warnings": pre["warnings"],
                                                       "judge_preflight_calls": 1 if judge else 0})
        elif args.phase == "judge" and official and not args.resume:
            raise SystemExit("--official --phase judge cần --resume")
        ctx.raw_dir.mkdir(parents=True, exist_ok=True)
        if not canary_file.exists():
            canary_file.write_text(ctx.canary, encoding="utf-8")  # raw nằm trong results/tmp/ (gitignore)
        if args.phase in ("all", "bot"):
            app = start_app(ctx)
            try:
                warm = warmup(app)
                infra = check_infra_after_warmup(ctx, warm, expect)  # lỗi thì dừng, chưa tạo results/<run_id>/
                if args.resume and meta.get("infra"):
                    meta["resumes"][-1]["infra"] = infra  # giữ bản của lần đầu (G08-2-07 (2))
                else:
                    meta["infra"] = infra
                    meta["warmup_session_ids"] = warm.get("session_ids")
                persist()
                run_bot_phase(ctx, app, rounds)
            finally:
                app.stop()
        jstats = None
        summary: dict = {}
        if args.phase in ("all", "judge"):
            jstats = run_judge_phase(ctx, judge)
            print(f"Giám khảo: {jstats}")
            meta["judge_stats"] = jstats
        if args.phase in ("all", "judge", "report"):
            md, summary = build_report(ctx.raw_dir, {**meta, **run_meta}, expect, ctx.canary, jstats)
            ctx.base_dir.mkdir(parents=True, exist_ok=True)
            (ctx.base_dir / "report.md").write_bytes(scrub_paths(scrub(md, ctx.canary)).encode("utf-8"))
            write_json(ctx.base_dir / "summary.json", scrub_paths(scrub(summary, ctx.canary)))
            persist()
            print(f"Báo cáo: {ctx.base_dir / 'report.md'}")
        if judge:
            print(f"Đã dùng {judge.stats.calls} lần gọi giám khảo, {judge.stats.invalid} lần lỗi")
        if args.phase in ("all", "judge", "report") and summary.get("complete") is False:
            print("LẦN CHẠY CHƯA HOÀN TẤT (xem báo cáo); mã thoát 4; chạy `--resume` sau khi xử lý")
            return 4
    except ConnectionAbort as exc:
        print(f"DỪNG SỚM: {exc}. Khởi động lại Ollama rồi chạy `--resume {ctx.run_id}` (lần lỗi kết nối sẽ được chạy lại).")
        return 4
    except (PreflightFailure, ConfigurationError) as exc:
        print("DỪNG:", exc)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
