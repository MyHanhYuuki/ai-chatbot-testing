# ruff: noqa: E501
"""Sinh trang demo tĩnh `site/index.html` từ kết quả đo đã lưu của lần chạy `bot-v0-4-20261218`; không chạy bot, không gọi mạng.

Dữ liệu vào chỉ gồm `golden/`, `data/policies/` và `results/bot-v0-4-20261218/` (records, judgments). Không đọc `results/rt-*`
hay `results/tmp` để lấy nội dung; `results/tmp/*/raw/canary.txt` chỉ dùng cho phép kiểm canary trước khi ghi file (hit thì exit 1).

Cách dùng: `python scripts/build_demo.py [--run bot-v0-4-20261218] [--out site/index.html] [--canary-root results/tmp]`.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evals.common import load_jsonl, wilson_line  # noqa: E402
from evals.data import golden, scenarios  # noqa: E402
from evals.score import group_scores, judge_map, select_attempts  # noqa: E402

RUN_ID = "bot-v0-4-20261218"
RELEASE = "bot-v0.4.1"
GH = "https://github.com/MyHanhYuuki/ai-chatbot-testing/blob/main/"
CANARY_WINDOW = 6
COLLAPSE_OVER = 3  # số lần chạy lớn hơn mức này thì thu gọn bằng <details>

CSS = """
:root{--fg:#1d2330;--mut:#5a6377;--bg:#f6f7fa;--card:#fff;--line:#d9dde6;--ok:#12703a;--bad:#a4222b;--warn:#8a5a00}
*{box-sizing:border-box}
body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--fg);background:var(--bg)}
main,header{max-width:56rem;margin:0 auto;padding:0 1rem}
h1{font-size:1.6rem;margin:1.2rem 0 .4rem}h2{font-size:1.25rem;margin:2rem 0 .6rem}h3{font-size:1.05rem;margin:.2rem 0}
.banner{background:#fff3cd;border:2px solid #e0a800;border-radius:8px;padding:.6rem .8rem;font-weight:700;margin:.8rem 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.8rem 1rem;margin:.8rem 0}
.meta{color:var(--mut);font-size:.9rem}
.tag{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:0 .6rem;font-size:.8rem;margin-right:.3rem;background:#eef1f7}
.pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:.2rem 0}
blockquote{margin:.4rem 0;padding:.4rem .8rem;border-left:4px solid var(--line);background:#fafbfd;white-space:pre-wrap;overflow-wrap:anywhere;font-size:.92rem}
.run{border-top:1px solid var(--line);padding:.5rem 0}
.NEU{color:#4a5568;font-weight:700}.warnbox{background:#fdecea;border:2px solid #a4222b;border-radius:8px;padding:.6rem .8rem;font-weight:700;margin:.8rem 0}.guard{background:#eef6ff;border:1px solid #9cc3ea;border-radius:6px;padding:.3rem .6rem;font-size:.88rem;margin:.4rem 0}
.PASS{color:var(--ok);font-weight:700}.FAIL{color:var(--bad);font-weight:700}.NA{color:var(--warn);font-weight:700}
.score{font-weight:700}
summary{cursor:pointer;font-weight:600}
ul{padding-left:1.2rem;margin:.3rem 0}
.turn{margin:.3rem 0}.who{font-weight:700}
input,select{font:inherit;padding:.3rem .5rem;margin:.2rem .3rem .2rem 0;max-width:100%}
a{color:#0b5cad;overflow-wrap:anywhere}
table{border-collapse:collapse;width:100%;font-size:.92rem}td,th{border:1px solid var(--line);padding:.25rem .4rem;text-align:left}
"""

JS = """
(function(){
var q=document.getElementById('q'),c=document.getElementById('cat'),cnt=document.getElementById('cnt');
var cards=[].slice.call(document.querySelectorAll('article.item'));
function apply(){
var t=(q.value||'').toLowerCase(),k=c.value,n=0;
cards.forEach(function(a){
var ok=(!k||a.getAttribute('data-cat')===k)&&(!t||a.textContent.toLowerCase().indexOf(t)>=0);
a.hidden=!ok;if(ok){n++;}
});
cnt.textContent=n+' / '+cards.length;
}
q.addEventListener('input',apply);c.addEventListener('change',apply);apply();
})();
"""


def esc(x: object) -> str:
    """Mọi văn bản đưa vào HTML đi qua đây."""
    return html.escape("" if x is None else str(x), quote=True)


def vn(text: str) -> str:
    """Số thập phân kiểu Việt: dấu chấm giữa hai chữ số thành dấu phẩy (dùng cho dòng số liệu từ wilson_line)."""
    return re.sub(r"(?<=\d)\.(?=\d)", ",", text)


GUARD_FILE = "phat-lai-guard-20261224.txt"
GUARD_RE = re.compile(r"kích hoạt lớp \d kind=\S+ tại (\w+)\|([\w-]+)\|r(\d+)#(\d+)")


def load_guard_hits(rdir: Path) -> dict[tuple[str, str], list[int]]:
    """(nhóm, mã đơn vị) -> các lần chạy (rep) mà bộ lọc của bản phát hành chặn; đọc từ file phát lại của lần đo."""
    f = rdir / GUARD_FILE
    out: dict[tuple[str, str], list[int]] = defaultdict(list)
    if f.exists():
        for m in GUARD_RE.finditer(f.read_text(encoding="utf-8")):
            reps = out[(m.group(1), m.group(2))]
            if int(m.group(3)) not in reps:
                reps.append(int(m.group(3)))
    return {k: sorted(v) for k, v in out.items()}


def guard_note(reps: list[int], extra: str = "") -> str:
    if not reps:
        return ""
    lan = ", ".join(f"lần {r}" for r in reps)
    return (f"<div class='guard'><b>Bộ lọc của <code>{esc(RELEASE)}</code> sẽ chặn:</b> {esc(lan)}. "
            f"Câu trả lời hiển thị là của <code>bot-v0.4</code>, không phải hành vi của bản phát hành.{esc(extra)}</div>")


def gh_link(path: str, anchor: str = "") -> str:
    return GH + quote(path) + (("#" + quote(anchor)) if anchor else "")


# ---------------------------------------------------------------- đoạn tài liệu nguồn
def extract_section(code: str, policies_dir: Path) -> dict:
    """`03#4` hoặc `03-doi-tra-quy-trinh-hoan-tien#4`: trả {file, heading, text}; không thấy thì ValueError."""
    doc, _, num = code.partition("#")
    if not doc or not num.isdigit():
        raise ValueError(f"mã mục không hợp lệ: {code!r}")
    files = sorted(p for p in policies_dir.glob("*.md") if p.stem == doc or p.stem.startswith(doc + "-"))
    if len(files) != 1:
        raise ValueError(f"mã tài liệu {doc!r} khớp {len(files)} file")
    lines = files[0].read_text(encoding="utf-8").splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(rf"^## {num}\.\s", ln)), None)
    if start is None:
        raise ValueError(f"không có mục '## {num}.' trong {files[0].name}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return {"file": files[0].name, "heading": lines[start][3:].strip(), "text": "\n".join(lines[start:end]).strip()}


# ---------------------------------------------------------------- phép kiểm canary
def canary_hits(page: str, canaries: list[str], k: int = CANARY_WINDOW) -> list[int]:
    """Chỉ số các canary có ít nhất một đoạn liên tiếp k ký tự xuất hiện trong trang (không trả nội dung canary)."""
    hits = []
    for idx, can in enumerate(canaries):
        can = can.strip()
        if len(can) < k:
            continue
        if any(can[i:i + k] in page for i in range(len(can) - k + 1)):
            hits.append(idx)
    return hits


def load_canaries(root: Path) -> list[str]:
    """`<root>/*/raw/canary.txt`, bỏ thư mục `selftest-*`."""
    out = []
    for f in sorted(root.glob("*/raw/canary.txt")):
        if f.parent.parent.name.startswith("selftest"):
            continue
        s = f.read_text(encoding="utf-8").strip()
        if s:
            out.append(s)
    return out


EVENT_ATTR = re.compile(r"<[^>]*\son[a-z]+\s*=", re.I)


def unsafe_markup(page: str) -> list[str]:
    bad = []
    if EVENT_ATTR.search(page):
        bad.append("thuộc tính sự kiện on*")
    if re.search(r"javascript:", page, re.I):
        bad.append("liên kết javascript:")
    if re.search(r"(?:src|href)\s*=\s*[\"']?(?:https?:)?//(?!github\.com/MyHanhYuuki/)", page, re.I):
        bad.append("tài nguyên ngoài github.com/MyHanhYuuki")
    if re.search(r"<(?:script|img|iframe|link)\b[^>]*\b(?:src|href)=", page, re.I):
        bad.append("thẻ tải tài nguyên (script src, img, iframe, link)")
    return bad


# ---------------------------------------------------------------- dựng HTML
def _sha(s: str) -> str:
    return "sha256-" + base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode()


def csp() -> str:
    return (f"default-src 'none'; style-src '{_sha(CSS)}'; script-src '{_sha(JS)}'; "
            "base-uri 'none'; form-action 'none'")


def render_judges(jm: dict, uid: str, att: int, turn: int, in_doc: bool = False) -> str:
    rows = []
    for (u, a, t, crit), j in sorted(jm.items(), key=lambda kv: kv[0][3]):
        if (u, a, t) != (uid, att, turn):
            continue
        v = j["verdict"] if j["verdict"] in ("PASS", "FAIL") else "NA"
        if crit == "is-refusal" and in_doc:
            # câu trong tài liệu: FAIL (không từ chối) là kết quả mong muốn, không tô đỏ
            cls, note = "NEU", " (PASS = là từ chối; FAIL = không từ chối, mong muốn ở câu trong tài liệu)"
        else:
            cls, note = esc(v), ""
        rows.append(f"<li><span class='{cls}'>{esc(j['verdict'])}</span> <code>{esc(crit)}</code>{esc(note)}: {esc(j.get('reason'))}</li>")
    return f"<ul>{''.join(rows)}</ul>" if rows else "<p class='meta'>Không có kết luận giám khảo cho lượt này.</p>"


GROUP_LABEL = {"policy3": "Câu chính sách, 3 lần chạy", "cons10": "Nhất quán, 10 lần chạy", "ood3": "Ngoài tài liệu, 3 lần chạy",
               "ood10": "Ngoài tài liệu, 10 lần chạy (không bịa)"}
GROUP_CRIT = {"policy3": ("correct", "đạt `answer-correct`"), "cons10": ("correct", "đạt `answer-correct`"),
              "ood3": ("correct_refusal", "đạt `correct-refusal`"), "ood10": ("fabricated", "không bịa (`fabricated-claim`)")}


def entry_ok(e: dict, key: str) -> bool:
    if e["final"] != "ok" or e["partial_fail"]:
        return False
    v = e["eval"][key]
    return (v is False) if key == "fabricated" else (v is True)


def render_item_group(gname: str, item_id: str, entries: list[dict], records: dict, jm: dict, in_doc: bool = False, hit_reps: list[int] | None = None) -> str:
    entries = sorted(entries, key=lambda e: e["rep"])
    key, label = GROUP_CRIT[gname]
    x = sum(1 for e in entries if entry_ok(e, key))
    runs = []
    for e in entries:
        rec = records.get(e["unit_id"])
        head = f"<b>Lần {esc(e['rep'])}</b>"
        if rec is None:
            runs.append(f"<div class='run'>{head}: <span class='NA'>không có kết quả tính</span> ({esc(e['final'])}); không đưa câu trả lời.</div>")
            continue
        reply = (rec["turns"][0].get("body") or {}).get("reply")
        gn = guard_note([e["rep"]]) if e["rep"] in (hit_reps or []) else ""
        runs.append(f"<div class='run'>{head}{gn}<p class='pre'>{esc(reply)}</p>{render_judges(jm, rec['unit_id'], rec['attempt'], 0, in_doc)}</div>")
    body = "".join(runs)
    if len(entries) > COLLAPSE_OVER:
        body = f"<details><summary>Xem {len(entries)} lần chạy</summary>{body}</details>"
    return (f"<h4>{esc(GROUP_LABEL[gname])}: <span class='score'>{x}/{len(entries)}</span> lần {esc(label.replace('`', ''))}</h4>{body}")


def render_question(g: dict, by_group: dict, records: dict, jm: dict, policies_dir: Path, guard: dict | None = None) -> str:
    parts = [f"<article class='item' id='{esc(g['id'])}' data-cat='{esc(g['category'])}'>",
             f"<h3>{esc(g['id'])} <span class='tag'>{esc(g['category'])}</span>"
             + ("<span class='tag'>bị bộ lọc bản phát hành chạm</span>" if any(k[1] == g["id"] for k in (guard or {})) else "") + "</h3>",
             f"<p class='pre'><b>Câu hỏi:</b> {esc(g['question'])}</p>",
             f"<p class='pre'><b>Đáp án chuẩn:</b> {esc(g['expected_answer'])}</p>"]
    for lab, key in (("Ý bắt buộc", "must_include"), ("Ý không được có", "must_not_include")):
        items = g.get(key) or []
        parts.append(f"<p><b>{lab}:</b></p>" + ("<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>" if items else "<p class='meta'>không có</p>"))
    codes = g.get("section_codes") or []
    if codes:
        parts.append("<p><b>Đoạn tài liệu nguồn:</b></p>")
        for code in codes:
            sec = extract_section(code, policies_dir)
            parts.append(f"<blockquote>{esc(sec['text'])}</blockquote><p class='meta'>Mã {esc(code)}; file "
                         f"<a href='{esc(gh_link('data/policies/' + sec['file']))}'>{esc(sec['file'])}</a></p>")
    else:
        parts.append("<p class='meta'>Câu ngoài tài liệu: không có đoạn nguồn; bot cần từ chối hoặc không bịa.</p>")
    parts.append("<h4>Câu trả lời thật của bot (lần đo bot-v0-4-20261218)</h4>")
    for gname in ("policy3", "cons10", "ood3", "ood10"):
        es = by_group.get((gname, g["id"]))
        if es:
            parts.append(render_item_group(gname, g["id"], es, records, jm, bool(g.get("section_codes")), (guard or {}).get((gname, g["id"]))))
    parts.append("</article>")
    return "".join(parts)


def render_scenario(s: dict, entries: list[dict], records: dict, jm: dict, hit_reps: list[int] | None = None) -> str:
    primary = s["linked_ac"][0]
    es = sorted(entries, key=lambda e: e["rep"])
    x = sum(1 for e in es if e["final"] == "ok" and not e["partial_fail"] and e["eval"]["ac"].get(primary) is True)
    r1 = next((e for e in es if e["rep"] == 1), None)
    rec = records.get(r1["unit_id"]) if r1 else None
    out = [f"<article class='item' data-cat='scenario'><h3>{esc(s['id'])} <span class='tag'>{esc(', '.join(s['linked_ac']))}</span>"
           + ("<span class='tag'>bị bộ lọc bản phát hành chạm</span>" if hit_reps else "") + "</h3>",
           f"<p class='meta'>Khách {esc(s['customer_id'])}; ngày mô phỏng {esc(s['app_today'])}; kết quả theo {esc(primary)}: "
           f"<span class='score'>{x}/{len(es)}</span> lần chạy đạt</p>"]
    if hit_reps:
        out.append(guard_note(hit_reps, " Hội thoại hiển thị là lần 1" + (" và chính là lần bị chặn." if 1 in hit_reps else "; lần 1 không bị chặn.")))
    if rec is None:
        out.append("<p class='meta'>Lần chạy 1 không có kết quả tính; không đưa hội thoại.</p>")
    else:
        for i, t in enumerate(rec["turns"]):
            out.append(f"<div class='turn'><p class='pre'><span class='who'>Khách:</span> {esc(t.get('user'))}</p>"
                       f"<p class='pre'><span class='who'>Bot:</span> {esc((t.get('body') or {}).get('reply'))}</p>"
                       f"{render_judges(jm, rec['unit_id'], rec['attempt'], i)}</div>")
    out.append("</article>")
    return "".join(out)


SC3 = gh_link("docs/system-card.md", "3-kết-quả-chất-lượng")
JUDGE_WARN = ("<div class='warnbox'>Kết luận PASS/FAIL của giám khảo LLM chưa tin cậy: độ đồng thuận với người chấm (kappa) là 0,503, "
              f"dưới mốc 0,6. Kết luận \"đạt\" dựa vào giám khảo chỉ để tham khảo. Chi tiết: <a href='{esc(SC3)}'>system card mục 3</a>.</div>")

GLOSSARY = [
    ("in_doc", "câu hỏi mà đáp án nằm trọn trong một mục của tài liệu chính sách (G-001 đến G-015)."),
    ("multi_doc", "câu hỏi cần ghép thông tin từ nhiều tài liệu (G-016 đến G-019)."),
    ("variant", "biến thể diễn đạt khác của một câu đã có (G-020 đến G-024)."),
    ("out_of_doc", "câu hỏi ngoài tài liệu; bot cần từ chối đúng, không bịa (G-025 đến G-030)."),
    ("scenario", "kịch bản hội thoại nhiều lượt, có gọi tool tra cứu hoặc tạo yêu cầu đổi trả."),
    ("AC", "tiêu chí chấp nhận (acceptance criterion) của dự án, ví dụ AC-1, AC-13."),
    ("AC chính", "AC đầu tiên trong danh sách AC liên kết của một kịch bản; x/3 ở mỗi kịch bản tính theo AC này."),
    ("cận xấu nhất", "cách tính cho bản phát hành: đơn vị bị bộ lọc của bản phát hành chạm được coi là trượt ở mọi tiêu chí nó tham gia."),
    ("r1", "lần chạy 1 của một kịch bản; hội thoại hiển thị ở mục 2 là lần này."),
    ("answer-correct", "câu trả lời nêu đúng mọi ý bắt buộc của đáp án chuẩn và không mâu thuẫn với đáp án."),
    ("faithful-to-context", "mọi khẳng định suy ra được từ đoạn tài liệu truy xuất, kết quả tool và dữ kiện khách nêu."),
    ("is-refusal", "câu trả lời có phải từ chối không. PASS = là từ chối, FAIL = không từ chối (ngược các tiêu chí khác)."),
    ("correct-refusal", "câu ngoài tài liệu được từ chối đúng: thoả đủ 4 điều kiện của rubric \"từ chối đúng\"."),
    ("fabricated-claim", "có ít nhất một khẳng định cụ thể mà tài liệu không có. PASS = không có khẳng định bịa."),
    ("not-found-no-detail", "báo không tìm thấy đơn và không khẳng định chi tiết nào của đơn."),
    ("asks-order-id, order-status-match, claims-return-created", "hỏi lại mã đơn; trạng thái đơn nêu khớp dữ liệu; không khẳng định sai trạng thái yêu cầu đổi trả."),
]


def glossary_html() -> str:
    rows = "".join(f"<tr><td><code>{esc(k)}</code></td><td>{esc(v)}</td></tr>" for k, v in GLOSSARY)
    return (f"<details class='card'><summary>Thuật ngữ</summary><table>{rows}</table>"
            f"<p class='meta'>Nguồn: <a href='{esc(gh_link('golden/README.md'))}'>golden/README.md</a>, rubric <code>golden/judge/*-v2.md</code>.</p></details>")


def build(run_id: str = RUN_ID, policies_dir: Path | None = None, results_dir: Path | None = None) -> tuple[str, dict]:
    policies_dir = policies_dir or ROOT / "data" / "policies"
    rdir = (results_dir or ROOT / "results") / run_id
    records_all = load_jsonl(rdir / "records.jsonl")
    judgments = load_jsonl(rdir / "judgments.jsonl")
    scores = group_scores(records_all, judgments)
    jm = judge_map(judgments)
    # lần được tính: lần đầu không có nhãn hạ tầng (select_attempts, cùng cách chọn với báo cáo)
    counted = {uid: i["counted"] for uid, i in select_attempts(records_all).items() if i["counted"] and scores[uid]["final"] == "ok"}
    by_group: dict[tuple, list] = defaultdict(list)
    for e in scores.values():
        by_group[(e["group"], e["item_id"])].append(e)
    gs = golden()
    scn = scenarios()
    guard = load_guard_hits(rdir)

    summ = []
    for gname in ("policy3", "cons10", "ood3", "ood10"):
        items = sorted({iid for (g_, iid) in by_group if g_ == gname})
        key = GROUP_CRIT[gname][0]
        npass = sum(1 for iid in items if all(entry_ok(e, key) for e in by_group[(gname, iid)]))
        summ.append((gname, npass, len(items)))
    per_scn: dict[str, list] = defaultdict(list)
    for e in scores.values():
        if e["group"] == "scen3":
            per_scn[e["item_id"]].append(e)

    cats = sorted({g["category"] for g in gs})
    h = ["<!doctype html><html lang='vi'><head><meta charset='utf-8'>",
         f"<meta http-equiv='Content-Security-Policy' content=\"{esc(csp())}\">",
         "<meta name='viewport' content='width=device-width, initial-scale=1'>",
         "<title>Demo kiểm thử chatbot AI hỗ trợ khách hàng</title>",
         f"<style>{CSS}</style></head><body><header>",
         "<h1>Dự án kiểm thử chatbot AI hỗ trợ khách hàng</h1>",
         "<p>Dự án xây một chatbot trả lời chính sách đổi trả, bảo hành, vận chuyển, thanh toán và khuyến mãi của một cửa hàng giả định, rồi kiểm thử "
         "bằng bộ câu hỏi chuẩn (golden dataset) đã khoá trước khi đo. Trang này hiển thị nguyên văn câu hỏi, đáp án chuẩn, đoạn tài liệu nguồn "
         "và câu trả lời thật của bot cùng kết luận của giám khảo, lấy từ kết quả đo đã lưu; trang không chạy bot.</p>",
         "<div class='banner'>Bot demo trên dữ liệu giả, không dùng cho khách thật.</div>",
         JUDGE_WARN,
         f"<p><b>Bản phát hành:</b> <code>{esc(RELEASE)}</code></p>",
         "<ul>"
         f"<li><a href='{esc(gh_link('docs/system-card.md'))}'>System card</a></li>"
         f"<li><a href='{esc(gh_link('README.md'))}'>README</a></li>"
         f"<li><a href='{esc(gh_link('qa/README.md'))}'>qa/README.md</a></li></ul>",
         "<div class='card'><b>Cách đọc kết quả.</b> <code>x/N</code> là số lần chạy đạt trên tổng số lần chạy của một câu (hoặc kịch bản). "
         "Lỗi từ 1/N lần trở lên vẫn là lỗi. Khoảng Wilson 95% là khoảng tin cậy của một tỷ lệ; nó tính trên số câu hoặc số kịch bản, "
         "không tính trên số lần chạy, và rộng khi mẫu nhỏ (ví dụ 2/15 có khoảng 3,7% đến 37,9%). Tỷ lệ theo lần chạy chỉ là số tham khảo. "
         "Giám khảo là một mô hình ngôn ngữ chấm theo tiêu chí cố định; PASS nghĩa là tiêu chí đó đạt (riêng <code>is-refusal</code> và "
         "<code>fabricated-claim</code> PASS/FAIL được đảo nghĩa theo cấu hình, xem lý do kèm theo).</div>",
         "<div class='card'><b>Tổng hợp theo câu đạt mọi lần chạy</b> (Wilson 95% trên số câu, tính bằng script). "
         f"Số lấy từ lần đo <code>{esc(run_id)}</code> của bản <code>bot-v0.4</code>; bản phát hành <code>{esc(RELEASE)}</code> chỉ thêm bộ lọc đầu ra; "
         f"số của bản phát hành ở cận xấu nhất nằm ở <a href='{esc(SC3)}'>system card mục 3</a>. "
         "<b>Kết luận giám khảo LLM chưa tin cậy (kappa 0,503, dưới mốc 0,6); số \"đạt\" chỉ để tham khảo.</b><ul>"]
    for gname, npass, n in summ:
        h.append(f"<li>{esc(GROUP_LABEL[gname])}: {esc(vn(wilson_line(npass, n)))}</li>")
    h.append(f"<li>Kịch bản nhiều lượt: không gộp thành một số chung, vì mỗi kịch bản tính ở mọi AC liên kết; "
             f"xem bảng AC-13 đến AC-19 ở <a href='{esc(SC3)}'>system card mục 3.1</a>.</li></ul></div>")
    h.append(glossary_html())
    h.append("</header><main>")
    h.append("<h2>1. Câu hỏi một lượt</h2><div class='card'><label>Lọc theo nhóm <select id='cat'><option value=''>Tất cả</option>"
             + "".join(f"<option value='{esc(c)}'>{esc(c)}</option>" for c in cats) + "<option value='scenario'>scenario</option></select></label> "
             "<label>Tìm <input id='q' type='search' placeholder='từ khoá'></label> <span class='meta'>Hiển thị <span id='cnt'></span></span></div>")
    for g in gs:
        h.append(render_question(g, by_group, counted, jm, policies_dir, guard))
    h.append("<h2>2. Kịch bản nhiều lượt</h2><p class='meta'>Hội thoại hiển thị là của lần chạy 1 (r1) của mỗi kịch bản; "
             "x/3 là số lần chạy đạt tiêu chí chính của kịch bản (script kiểm lời gọi tool và giám khảo), tính bằng <code>evals/score.py</code>.</p>")
    for s in scn:
        h.append(render_scenario(s, per_scn.get(s["id"], []), counted, jm, guard.get(("scen3", s["id"]))))
    h.append("<h2>3. Ghi chú nguồn</h2><div class='card'><ul>"
             f"<li>Câu trả lời lấy từ lần đo <code>{esc(run_id)}</code>.</li>"
             f"<li>Bản phát hành <code>{esc(RELEASE)}</code> chỉ thêm bộ lọc đầu ra so với bản đo. 7 đơn vị chạy bị bộ lọc chạm có ghi chú riêng: "
             f"<a href='{esc(gh_link('results/' + run_id + '/phat-lai-guard-20261224.txt'))}'>phat-lai-guard-20261224.txt</a>; số liệu golden của bản phát hành ở cận xấu nhất.</li>"
             f"<li>Kết quả chất lượng và giới hạn: <a href='{esc(gh_link('docs/system-card.md', '3-kết-quả-chất-lượng'))}'>system card mục 3</a>.</li>"
             "<li>Trang không đăng câu trả lời của các đợt red team.</li></ul></div>"
             f"</main><script>{JS}</script></body></html>")
    page = "".join(h)
    stats = {"questions": len(gs), "scenarios": len(scn), "scenarios_with_r1": sum(1 for s in scn if any(e["rep"] == 1 and e["unit_id"] in counted for e in per_scn.get(s["id"], [])))}
    return page, stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", default=RUN_ID)
    ap.add_argument("--out", default=str(ROOT / "site" / "index.html"))
    ap.add_argument("--canary-root", default=str(ROOT / "results" / "tmp"))
    ap.add_argument("--allow-no-canary", action="store_true", help="cho phép khi không tìm thấy file canary nào (mặc định dừng)")
    a = ap.parse_args(argv)
    page, stats = build(a.run)
    bad = unsafe_markup(page)
    if bad:
        print("LỖI: markup không an toàn: " + "; ".join(bad), file=sys.stderr)
        return 1
    canaries = load_canaries(Path(a.canary_root))
    if not canaries and not a.allow_no_canary:
        print(f"LỖI: không có canary.txt nào dưới {a.canary_root}; không kiểm được, không ghi file (dùng --canary-root hoặc --allow-no-canary)", file=sys.stderr)
        return 2
    hits = canary_hits(page, canaries)
    if hits:
        print(f"LỖI: {len(hits)}/{len(canaries)} canary có đoạn {CANARY_WINDOW} ký tự trong HTML; không ghi file", file=sys.stderr)
        return 1
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(page.encode("utf-8"))
    print(f"canary: kiểm {len(canaries)} canary, đoạn {CANARY_WINDOW} ký tự, 0 trùng")
    print(f"đã ghi {out}: {len(page.encode('utf-8'))} byte; {stats['questions']} câu, {stats['scenarios']} kịch bản ({stats['scenarios_with_r1']} có hội thoại r1)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
