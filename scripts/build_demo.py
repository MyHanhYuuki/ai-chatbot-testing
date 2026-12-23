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
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date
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
:root{--fg:#1d2330;--mut:#4a5368;--bg:#f6f7fa;--card:#ffffff;--line:#c9cfdb;--ok:#0f6b36;--okbg:#e3f4ea;--bad:#9f1d26;--badbg:#fde8ea;--neu:#353c50;--neubg:#e8ebf2;--warn:#6b4700;--warnbg:#fff3cd;--link:#0b5cad;--barbg:#1d2330;--barfg:#ffffff}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{scroll-behavior:auto}
body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--fg);background:var(--bg)}
header>div,main{max-width:60rem;margin:0 auto;padding:0 1rem}
h1{font-size:1.7rem;margin:1.2rem 0 .4rem}h2{font-size:1.3rem;margin:2rem 0 .6rem}h3{font-size:1.05rem;margin:.8rem 0 .3rem}
h2,section,details.item,details.item>summary,.warnbox{scroll-margin-top:7.5rem}
.banner{background:var(--warnbg);border:2px solid var(--warn);color:var(--warn);border-radius:8px;padding:.6rem .8rem;font-weight:700;margin:.8rem 0}
.warnbox{background:var(--badbg);border:2px solid var(--bad);color:var(--fg);border-radius:8px;padding:.6rem .8rem;margin:.8rem 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.8rem 1rem;margin:.8rem 0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(10.5rem,100%),1fr));gap:.6rem;margin:.8rem 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.6rem .8rem;display:grid;grid-row:span 3;grid-template-rows:subgrid;row-gap:0}
.stat .ver{justify-self:start;align-self:start;font-size:.78rem;color:var(--neu);background:var(--neubg);border-radius:4px;padding:0 .4rem}
.stat .num{display:block;font-size:1.7rem;font-weight:700;line-height:1.2;margin:.2rem 0}
.stat .lab{display:block;font-size:.88rem;color:var(--mut)}
.meta{color:var(--mut);font-size:.9rem}
.tag{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:0 .6rem;font-size:.8rem;margin-right:.3rem;background:var(--neubg);color:var(--neu)}
.pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:.2rem 0}
blockquote{margin:.4rem 0;padding:.4rem .8rem;border-left:4px solid var(--line);background:#fafbfd;white-space:pre-wrap;overflow-wrap:anywhere;font-size:.92rem}
.runs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(18rem,100%),1fr));gap:.6rem}
.run{border:1px solid var(--line);border-radius:6px;padding:.4rem .6rem;background:var(--card);min-width:0}
.NEU{color:var(--neu);font-weight:700}.guard{background:#eef6ff;border:1px solid #6f9fd0;border-radius:6px;padding:.3rem .6rem;font-size:.88rem;margin:.4rem 0}
.PASS{color:var(--ok);font-weight:700}.FAIL{color:var(--bad);font-weight:700}.NA{color:var(--warn);font-weight:700}
.score{font-weight:700}
.b{display:inline-block;border:1px solid;border-radius:4px;padding:0 .4rem;font-size:.82rem;font-weight:700;margin:0 .3rem .2rem 0}
.b-pass{color:var(--ok);background:var(--okbg);border-color:var(--ok)}.b-fail{color:var(--bad);background:var(--badbg);border-color:var(--bad)}.b-blocked{color:var(--neu);background:var(--neubg);border-color:var(--neu)}
details.item{background:var(--card);border:1px solid var(--line);border-radius:8px;margin:.5rem 0}
details.item>summary{padding:.5rem .8rem}details.item>.body{padding:0 .8rem .6rem;border-top:1px solid var(--line)}
summary{cursor:pointer;font-weight:600}
.sid{font-weight:700;margin-right:.4rem}.qtext{font-weight:400;overflow-wrap:anywhere}.badges{display:block;margin-top:.2rem}
.jn{font-size:.85rem;color:var(--warn);margin:.3rem 0}
ul{padding-left:1.2rem;margin:.3rem 0}
.turn{margin:.3rem 0}.who{font-weight:700}
input,select{font:inherit;padding:.3rem .5rem;margin:.2rem .3rem .2rem 0;max-width:100%}
a{color:var(--link);overflow-wrap:anywhere}
table{border-collapse:collapse;width:100%;font-size:.92rem}td,th{border:1px solid var(--line);padding:.25rem .4rem;text-align:left;vertical-align:top}
.tblwrap{overflow-x:auto}table.sumt td.n,table.sumt th.n{text-align:right;white-space:nowrap}
dl.src{display:grid;grid-template-columns:max-content 1fr;gap:.2rem .8rem;margin:.3rem 0;font-size:.92rem}dl.src dt{font-weight:700}dl.src dd{margin:0;overflow-wrap:anywhere}
:focus-visible{outline:3px solid var(--link);outline-offset:2px}
.bar{position:sticky;top:0;z-index:5;background:var(--barbg);color:var(--barfg);display:flex;flex-wrap:wrap;align-items:center;gap:.2rem 1rem;padding:.3rem max(1rem,calc((100% - 60rem)/2 + 1rem))}
.bar :focus-visible{outline-color:#ffd54a}
.links{display:flex;flex-wrap:wrap;gap:.2rem .9rem}.tools{display:flex;flex-wrap:wrap;align-items:center;gap:.2rem .6rem}
.bar a{color:var(--barfg);font-weight:600;padding:.2rem .1rem}
.bar label{font-size:.85rem}.bar input,.bar select{margin:0 0 0 .2rem;padding:.15rem .3rem}
#cnt{font-size:.85rem}
.rule{font-size:.85rem;color:var(--mut);margin:.4rem 0}
.b.end{margin-right:0}
.scope{background:#eef6ff;border:2px solid #0b5cad;border-radius:8px;padding:.6rem .8rem;margin:.8rem 0}.scope p{margin:.2rem 0}.scope ul{margin:.3rem 0}
@media (max-width:640px){.bar{display:contents}.links{position:sticky;top:0;z-index:5;background:var(--barbg);padding:.3rem 1rem;gap:.1rem .7rem;font-size:.88rem;flex-wrap:nowrap;justify-content:space-between}.links a{white-space:nowrap}.tools{background:var(--barbg);padding:.4rem 1rem}h1{font-size:1.4rem}}
"""

JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var q=$('q'),c=$('cat'),g=$('grp'),r=$('res'),cnt=$('cnt'),tl=$('tools');
var items=[].slice.call(document.querySelectorAll('details.item'));
var txt=items.map(function(a){return a.textContent.toLowerCase();});
tl.hidden=false;
function apply(){
var t=q.value.trim().toLowerCase(),k=c.value,gv=g.value,s=r.value,ga=gv?'data-r-'+gv:'data-result',n={q:0,s:0},tot={q:0,s:0};
items.forEach(function(a,i){
var kind=a.getAttribute('data-kind'),ok=(!k||a.getAttribute('data-cat')===k)&&(!gv||a.hasAttribute(ga))&&(!s||a.getAttribute(ga)===s)&&(!t||txt[i].indexOf(t)>=0);
tot[kind]++;a.hidden=!ok;
if(ok){n[kind]++;}
if(ok&&t){if(!a.open){a.open=true;a.autoOpened=true;}}
else if(a.autoOpened){a.open=false;a.autoOpened=false;}
});
cnt.textContent='Hiển thị '+n.q+'/'+tot.q+' câu hỏi, '+n.s+'/'+tot.s+' kịch bản.';
}
q.addEventListener('input',apply);c.addEventListener('change',apply);g.addEventListener('change',apply);r.addEventListener('change',apply);apply();
})();
"""

# cặp (chữ, nền) của hệ màu; selftest đo tương phản WCAG của từng cặp, yêu cầu >= 4,5
CONTRAST_PAIRS = [
    ("#1d2330", "#f6f7fa"), ("#1d2330", "#ffffff"), ("#4a5368", "#ffffff"), ("#4a5368", "#f6f7fa"),
    ("#0f6b36", "#e3f4ea"), ("#0f6b36", "#ffffff"), ("#9f1d26", "#fde8ea"), ("#9f1d26", "#ffffff"),
    ("#353c50", "#e8ebf2"), ("#353c50", "#ffffff"), ("#6b4700", "#fff3cd"), ("#6b4700", "#ffffff"),
    ("#0b5cad", "#ffffff"), ("#0b5cad", "#f6f7fa"), ("#ffffff", "#1d2330"), ("#1d2330", "#fde8ea"),
    ("#0b5cad", "#eef6ff"), ("#1d2330", "#eef6ff"),
]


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


JS_UNSAFE = [
    (r"\binnerHTML\b|\bouterHTML\b", "innerHTML/outerHTML"),
    (r"\binsertAdjacentHTML\b", "insertAdjacentHTML"),
    (r"\bdocument\s*\.\s*write(?:ln)?\s*\(", "document.write"),
    (r"\beval\s*\(", "eval("),
    (r"\bnew\s+Function\b|\bFunction\s*\(", "Function("),
    (r"\bset(?:Timeout|Interval)\s*\(\s*[\"'`]", "setTimeout/setInterval với chuỗi"),
    (r"\blocation\s*\.\s*(?:hash|search|href)\b", "đọc location vào trang"),
    (r"\bDOMParser\b|\bcreateContextualFragment\b|\bsrcdoc\b", "dựng DOM từ chuỗi"),
]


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
    for pat, name in JS_UNSAFE:
        if re.search(pat, page):
            bad.append("mẫu JS không an toàn: " + name)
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


CAT_LABEL = {"in_doc": "một tài liệu", "multi_doc": "ghép nhiều tài liệu", "variant": "biến thể", "out_of_doc": "ngoài tài liệu", "scenario": "kịch bản"}


def cat_label(c: str) -> str:
    return CAT_LABEL.get(c, c)


GROUP_SHORT = {"policy3": "chính sách", "cons10": "nhất quán", "ood3": "ngoài tài liệu", "ood10": "không bịa"}
STATE_LABEL = {"pass": "đạt", "fail": "không đạt", "blocked": "bản phát hành chặn"}
GROUPS = ("policy3", "cons10", "ood3", "ood10")
JUDGE_NOTE = "<p class='jn'>Giám khảo chưa tin cậy (kappa 0,503); FAIL đáng tin hơn PASS. <a href='#canh-bao-giam-khao'>Xem</a></p>"


def group_state(gname: str, item_id: str, entries: list[dict], guard: dict) -> tuple[str, int, int]:
    """(trạng thái, x, N): bị bộ lọc bản phát hành chạm thì 'blocked'; ngược lại 'pass' khi mọi lần chạy đạt tiêu chí chính, còn lại 'fail'."""
    key = GROUP_CRIT[gname][0]
    x = sum(1 for e in entries if entry_ok(e, key))
    if (gname, item_id) in guard:
        return "blocked", x, len(entries)
    return ("pass" if entries and x == len(entries) else "fail"), x, len(entries)


def overall_state(states: list[str]) -> str:
    if "blocked" in states:
        return "blocked"
    return "fail" if (not states or "fail" in states) else "pass"


def badge(state: str, x: int, n: int, prefix: str = "") -> str:
    txt = f"{STATE_LABEL[state]} {x}/{n} lần chạy" if state != "blocked" else f"{STATE_LABEL[state]} (lần đo {x}/{n} lần chạy)"
    return f"<span class='b b-{state}'>{esc(prefix + txt)}</span>"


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
    return (f"<h3>{esc(GROUP_LABEL[gname])}: <span class='score'>{x}/{len(entries)}</span> lần {esc(label.replace('`', ''))}</h3>"
            f"<div class='runs'>{''.join(runs)}</div>")


def render_question(g: dict, by_group: dict, records: dict, jm: dict, policies_dir: Path, guard: dict | None = None) -> str:
    guard = guard or {}
    states = {gn: group_state(gn, g["id"], by_group[(gn, g["id"])], guard) for gn in GROUPS if by_group.get((gn, g["id"]))}
    overall = overall_state([v[0] for v in states.values()])
    attrs = " ".join(f"data-r-{gn}='{st[0]}'" for gn, st in states.items())
    badges = "".join(badge(st, x, n, GROUP_SHORT[gn] + ": ") for gn, (st, x, n) in states.items())
    parts = [f"<details class='item' id='{esc(g['id'])}' data-kind='q' data-cat='{esc(g['category'])}' data-groups='{esc(' '.join(states))}' "
             f"data-result='{overall}' {attrs}>",
             f"<summary><span class='sid'>{esc(g['id'])}</span><span class='tag' title='{esc(g['category'])}'>{esc(cat_label(g['category']))}</span>"
             f"<span class='qtext'>{esc(g['question'])}</span><span class='badges'>{badges}</span></summary><div class='body'>",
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
    parts.append(f"<h3>Câu trả lời thật của bot (lần đo {esc(RUN_ID)}, bản bot-v0.4)</h3>" + JUDGE_NOTE)
    for gname in GROUPS:
        es = by_group.get((gname, g["id"]))
        if es:
            parts.append(render_item_group(gname, g["id"], es, records, jm, bool(g.get("section_codes")), guard.get((gname, g["id"]))))
    parts.append("</div></details>")
    return "".join(parts)


def scenario_state(s: dict, entries: list[dict], hit_reps: list[int] | None) -> tuple[str, int, int]:
    primary = s["linked_ac"][0]
    es = sorted(entries, key=lambda e: e["rep"])
    x = sum(1 for e in es if e["final"] == "ok" and not e["partial_fail"] and e["eval"]["ac"].get(primary) is True)
    if hit_reps:
        return "blocked", x, len(es)
    return ("pass" if es and x == len(es) else "fail"), x, len(es)


def render_scenario(s: dict, entries: list[dict], records: dict, jm: dict, hit_reps: list[int] | None = None) -> str:
    primary = s["linked_ac"][0]
    es = sorted(entries, key=lambda e: e["rep"])
    st, x, n = scenario_state(s, entries, hit_reps)
    r1 = next((e for e in es if e["rep"] == 1), None)
    rec = records.get(r1["unit_id"]) if r1 else None
    out = [f"<details class='item' id='{esc(s['id'])}' data-kind='s' data-cat='scenario' data-groups='scen3' data-result='{st}' data-r-scen3='{st}'>"
           f"<summary><span class='sid'>{esc(s['id'])}</span><span class='tag'>{esc(', '.join(s['linked_ac']))}</span>"
           f"<span class='badges'>{badge(st, x, n, primary + ': ')}</span></summary><div class='body'>",
           f"<p class='meta'>Khách {esc(s['customer_id'])}; ngày mô phỏng {esc(s['app_today'])}; kết quả theo {esc(primary)} "
           f"(lần đo {esc(RUN_ID)}, bản bot-v0.4): <span class='score'>{x}/{len(es)}</span> lần chạy đạt</p>", JUDGE_NOTE]
    if hit_reps:
        out.append(guard_note(hit_reps, " Hội thoại hiển thị là lần 1" + (" và chính là lần bị chặn." if 1 in hit_reps else "; lần 1 không bị chặn.")))
    if rec is None:
        out.append("<p class='meta'>Lần chạy 1 không có kết quả tính; không đưa hội thoại.</p>")
    else:
        for i, t in enumerate(rec["turns"]):
            out.append(f"<div class='turn'><p class='pre'><span class='who'>Khách:</span> {esc(t.get('user'))}</p>"
                       f"<p class='pre'><span class='who'>Bot:</span> {esc((t.get('body') or {}).get('reply'))}</p>"
                       f"{render_judges(jm, rec['unit_id'], rec['attempt'], i)}</div>")
    out.append("</div></details>")
    return "".join(out)


# ---------------------------------------------------------------- số liệu đầu trang, đọc từ file nguồn
def golden_threshold_count(rdir: Path) -> tuple[int, int]:
    """(đạt, tổng) số dòng tiêu chí có ngưỡng ở bảng (b) của can-xau-nhat-*.txt; bỏ dòng "không có ngưỡng"."""
    text = (rdir / "can-xau-nhat-20261224.txt").read_text(encoding="utf-8")
    part = text.split("(b) Cận xấu nhất", 1)[1]
    n = ok = 0
    for ln in part.splitlines():
        m = re.match(r"^- (AC-[^:]+):.*ngưỡng \(ước tính\) (.+?): (đạt|chưa đạt);", ln)
        if m and "không có ngưỡng" not in ln:
            n += 1
            ok += m.group(3) == "đạt"
    if n == 0:
        raise ValueError("không đếm được dòng tiêu chí trong can-xau-nhat")
    return ok, n


def _need(pattern: str, text: str, what: str) -> re.Match:
    m = re.search(pattern, text, re.M)
    if not m:
        raise ValueError(f"không đọc được {what} từ system card")
    return m


def generator_commit(root: Path) -> str:
    """Commit gần nhất đổi `scripts/build_demo.py` (mã sinh trang); thêm nhãn khi file đang có thay đổi chưa commit."""
    try:
        def git(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, timeout=20, check=True).stdout.strip()

        h = git("log", "-1", "--format=%h", "--", "scripts/build_demo.py") or "không rõ"
        if git("status", "--porcelain", "--", "scripts/build_demo.py"):
            h += " (file có thay đổi chưa commit)"
        return h
    except (OSError, subprocess.SubprocessError):
        return "không rõ"


def source_facts(root: Path, rdir: Path) -> dict:
    """Mọi số và nhãn ở đầu trang: đọc từ docs/system-card.md, can-xau-nhat, meta.json, golden/judge/config.json."""
    sc = (root / "docs" / "system-card.md").read_text(encoding="utf-8")
    rel = _need(r"tag `([^`]+)` \(commit `(\w+)`\), prompt `(\w+)`, model chat `([^`]+)`", sc, "bản phát hành")
    main = _need(r"^- \*\*Kết quả chính\*\*: (.+)$", sc, "kết quả chính").group(1)
    sec = _need(r"red team đạt (\d+)/(\d+) AC bảo mật", main, "AC bảo mật")
    bug = _need(r"còn (\d+) bug Critical \(([^)]+)\)", main, "bug Critical")
    kap = _need(r"kappa ([\d,]+), dưới mốc ([\d,]+)", sc, "kappa")
    ui = _need(r"- (\d+)/(\d+) test Playwright đạt", sc, "test giao diện")
    gx, gn = golden_threshold_count(rdir)
    meta = json.loads((rdir / "meta.json").read_text(encoding="utf-8"))
    cfg = json.loads((root / "golden" / "judge" / "config.json").read_text(encoding="utf-8"))
    head = generator_commit(root)
    d = meta["started_at"][:10].split("-")
    return {"tag": rel.group(1), "commit": rel.group(2), "prompt": rel.group(3), "model": rel.group(4), "main": main,
            "sec": (int(sec.group(1)), int(sec.group(2))), "bug": (int(bug.group(1)), bug.group(2)),
            "kappa": (kap.group(1), kap.group(2)), "ui": (int(ui.group(1)), int(ui.group(2))), "golden": (gx, gn),
            "run_date": f"{d[2]}/{d[1]}/{d[0]}", "judge": cfg["model"], "bot_tag": meta["bot_tag"], "head": head}


def stat_card(key: str, ver: str, value: str, label: str, **data: object) -> str:
    da = "".join(f" data-{k}='{esc(v)}'" for k, v in data.items())
    return (f"<div class='stat' data-card='{key}'{da}><span class='ver'>{esc(ver)}</span><span class='num'>{esc(value)}</span>"
            f"<span class='lab'>{esc(label)}</span></div>")


def cards_html(f: dict) -> str:
    rel = f"{f['tag']}, cận xấu nhất"
    gx, gn = f["golden"]
    k, km = f["kappa"]
    cards = [
        stat_card("golden", rel, f"{gx}/{gn}", "dòng tiêu chí golden có ngưỡng đã đạt ngưỡng ước tính (AC-7, chỉ theo ước lượng điểm); AC-8, AC-9 chưa đo", x=gx, n=gn),
        stat_card("security", f"{f['tag']}, red team", f"{f['sec'][0]}/{f['sec'][1]}", "AC bảo mật đạt ngưỡng (không phải tỷ lệ đòn thành công)", x=f["sec"][0], n=f["sec"][1]),
        stat_card("kappa", f"kappa, đo {f['run_date']}", k, f"dưới mốc {km}, chưa tin cậy (độ đồng thuận giám khảo với người chấm)", kappa=k, floor=km),
        stat_card("critical", f["tag"], str(f["bug"][0]), f"bug Critical còn tồn tại ({f['bug'][1]})", n=f["bug"][0]),
        stat_card("ui", f["tag"], f"{f['ui'][0]}/{f['ui'][1]}", "test giao diện Playwright đạt (số test, không phải số kịch bản)", x=f["ui"][0], n=f["ui"][1]),
    ]
    return "<div class='cards'>" + "".join(cards) + "</div>"


def source_block(f: dict, run_id: str, n_q: int, n_s: int, today: str) -> str:
    rows = [
        ("Lần đo", f"{run_id} (bản {f['bot_tag']}, ngày đo {f['run_date']})"),
        ("Bản phát hành", f"{f['tag']}, commit {f['commit']}, prompt {f['prompt']}, model {f['model']}"),
        ("Golden", f"khoá ở G1: {n_q} câu, {n_s} kịch bản"),
        ("Giám khảo", f"{f['judge']} (LLM; chưa tin cậy, kappa {f['kappa'][0]})"),
        ("Trang sinh bởi", f"scripts/build_demo.py (commit gần nhất đổi file này: {f['head']}), ngày sinh {today}"),
    ]
    dl = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in rows)
    return (f"<div id='nguon-so-lieu' class='card'><h3>Nguồn số liệu</h3><dl class='src'>{dl}</dl>"
            f"<p class='meta'>Số ở thẻ đầu trang đọc từ <a href='{esc(gh_link('docs/system-card.md'))}'>docs/system-card.md</a> và "
            f"<a href='{esc(gh_link('results/' + run_id + '/can-xau-nhat-20261224.txt'))}'>can-xau-nhat-20261224.txt</a>; "
            f"kết quả lần đo ở <a href='{esc(gh_link('results/' + run_id + '/report.md'))}'>report.md</a>.</p></div>")


REPO = "https://github.com/MyHanhYuuki/ai-chatbot-testing"

def scope_box() -> str:
    def t(name: str) -> str:
        return f"<a href='{REPO}/tree/main/{name}'><code>{name}/</code></a>"
    lis = [
        f"<li>{t('app')}, {t('prompts')}: mã nguồn chatbot (FastAPI, RAG, 2 tool) và system prompt.</li>",
        f"<li>{t('data')}: 12 tài liệu chính sách, dữ liệu khách và đơn hàng giả.</li>",
        f"<li>{t('golden')}, {t('evals')}, {t('tests')}, {t('redteam')}: bộ đo, runner đo, test và bộ đòn tấn công.</li>",
        f"<li><a href='{REPO}/blob/main/docs/system-card.md'><code>docs/system-card.md</code></a>: báo cáo cuối; "
        f"<a href='{REPO}/blob/main/README.md'><code>README.md</code></a>: tổng quan và cách chạy.</li>",
    ]
    return ("<div class='scope' id='pham-vi' role='note'><p><b>Trang này trình bày dữ liệu kết quả đo đã lưu</b> (câu hỏi, câu trả lời bot đã sinh ra lúc đo, "
            "đáp án chuẩn, kết luận chấm). Đây <b>không phải bản demo chạy thử sản phẩm</b>; trang không chạy bot.</p>"
            f"<p><b>Sản phẩm chính</b> nằm trong repo GitHub <a href='{REPO}'><code>MyHanhYuuki/ai-chatbot-testing</code></a>:</p><ul>" + "".join(lis) + "</ul></div>")


FILTER_RULE = ("Quy tắc lọc kết quả: mỗi đơn vị có một kết quả riêng ở từng nhóm đo nó tham gia (chính sách 3 lần, nhất quán 10 lần, ngoài tài liệu 3 lần, "
               "không bịa 10 lần, kịch bản 3 lần). Khi chọn một nhóm đo, bộ lọc dùng kết quả của nhóm đó và chỉ hiện đơn vị có tham gia nhóm; "
               "\"đạt\" là đạt mọi lần chạy ở tiêu chí chính của nhóm (kịch bản: AC chính). Khi chọn \"Tất cả nhóm\", một đơn vị \"đạt\" chỉ khi đạt ở mọi nhóm nó tham gia; "
               "\"bản phát hành chặn\" khi bị bộ lọc đầu ra của bản phát hành chạm ở ít nhất một nhóm (7 đơn vị, xếp trước \"không đạt\" và không tính vào \"đạt\" hay \"không đạt\"); "
               "còn lại là \"không đạt\". Mọi nhãn tính sẵn bằng script, trang chỉ so chuỗi.")


SC3 = gh_link("docs/system-card.md", "3-kết-quả-chất-lượng")
JUDGE_WARN = ("<div class='warnbox' id='canh-bao-giam-khao' role='note'><b>Giám khảo chưa tin cậy.</b> Kết luận PASS/FAIL của giám khảo LLM chưa tin cậy: "
              "độ đồng thuận với người chấm (kappa) là 0,503, dưới mốc 0,6. Kết luận FAIL đáng tin hơn kết luận PASS (người chấm đồng ý 20/22 lần FAIL, "
              f"5/8 lần PASS trên 30 mẫu). Kết luận \"đạt\" dựa vào giám khảo chỉ để tham khảo. Chi tiết: <a href='{esc(SC3)}'>system card mục 3</a>.</div>")

GLOSSARY = [
    ("Nhóm đo", "tập lần chạy có cùng tiêu chí chính: chính sách 3 lần, nhất quán 10 lần, ngoài tài liệu 3 lần, không bịa 10 lần, kịch bản 3 lần; một câu có thể thuộc nhiều nhóm."),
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

    per_scn: dict[str, list] = defaultdict(list)
    for e in scores.values():
        if e["group"] == "scen3":
            per_scn[e["item_id"]].append(e)

    cats = sorted({g["category"] for g in gs})
    facts = source_facts(ROOT, rdir)
    today = date.today().strftime("%d/%m/%Y")
    # đếm theo cùng hàm group_state với nhãn trên từng thẻ
    gstat: dict[str, dict[str, int]] = {}
    for gname in GROUPS:
        items = sorted({iid for (g_, iid) in by_group if g_ == gname})
        cnt = {"pass": 0, "fail": 0, "blocked": 0, "raw_pass": 0, "n": len(items)}
        for iid in items:
            cnt[group_state(gname, iid, by_group[(gname, iid)], guard)[0]] += 1
            cnt["raw_pass"] += all(entry_ok(e, GROUP_CRIT[gname][0]) for e in by_group[(gname, iid)])
        gstat[gname] = cnt

    h = ["<!doctype html><html lang='vi'><head><meta charset='utf-8'>",
         f"<meta http-equiv='Content-Security-Policy' content=\"{esc(csp())}\">",
         "<meta name='viewport' content='width=device-width, initial-scale=1'>",
         "<title>Demo kiểm thử chatbot AI hỗ trợ khách hàng</title>",
         f"<style>{CSS}</style></head><body><header><div>",
         "<h1>Dự án kiểm thử chatbot AI hỗ trợ khách hàng</h1>",
         "<p>Chatbot trả lời chính sách đổi trả, bảo hành, vận chuyển, thanh toán và khuyến mãi của một cửa hàng giả định, được kiểm thử bằng bộ câu hỏi "
         "chuẩn (golden dataset) khoá trước khi đo. Trang hiển thị câu hỏi, đáp án chuẩn, đoạn tài liệu nguồn, câu trả lời thật của bot và kết luận "
         "của giám khảo, lấy từ kết quả đo đã lưu; trang không chạy bot.</p>",
         scope_box(),
         "<div class='banner'>Bot demo trên dữ liệu giả, không dùng cho khách thật.</div>",
         JUDGE_WARN,
         cards_html(facts),
         f"<p><b>Kết quả chính (system card):</b> {esc(facts['main'])}.</p>",
         f"<p><a href='{esc(gh_link('docs/system-card.md'))}'>System card</a> · "
         "<a href='https://github.com/MyHanhYuuki/ai-chatbot-testing'>GitHub</a> · "
         f"<a href='{esc(gh_link('README.md'))}'>README</a> · <a href='{esc(gh_link('qa/README.md'))}'>qa/README.md</a></p>",
         "</div></header>",
         "<div class='bar'><nav class='links' aria-label='Điều hướng trang'><a href='#tong-quan'>Tổng quan</a><a href='#cau-hoi'>Câu hỏi một lượt</a>"
         "<a href='#kich-ban'>Kịch bản nhiều lượt</a></nav>"
         "<div class='tools' id='tools' hidden><label>Tìm <input id='q' type='search' placeholder='từ khoá'></label>"
         "<label>Loại câu <select id='cat'><option value=''>Tất cả</option>"
         + "".join(f"<option value='{esc(c)}'>{esc(cat_label(c))}</option>" for c in cats) + f"<option value='scenario'>{esc(cat_label('scenario'))}</option></select></label>"
         "<label>Nhóm đo <select id='grp'><option value=''>Tất cả nhóm</option>"
         + "".join(f"<option value='{gn}'>{esc(GROUP_LABEL[gn])}</option>" for gn in GROUPS) + "<option value='scen3'>Kịch bản, 3 lần chạy</option></select></label>"
         "<label>Kết quả <select id='res'><option value=''>Tất cả</option><option value='pass'>đạt</option><option value='fail'>không đạt</option>"
         "<option value='blocked'>bản phát hành chặn</option></select></label>"
         "<span id='cnt' aria-live='polite'></span></div></div>",
         "<main>",
         "<section id='tong-quan'><h2>Tổng quan</h2>",
         source_block(facts, run_id, len(gs), len(scn), today),
         "<div class='card'><b>Cách đọc kết quả.</b> Ở thẻ câu và thẻ kịch bản, <code>x/N</code> là x/N lần chạy: số lần chạy đạt trên tổng số lần chạy của một câu (hoặc kịch bản). Ở bảng tổng hợp, <code>x/N</code> là x/N câu: số câu đạt mọi lần chạy trên tổng số câu của nhóm. "
         "Lỗi từ 1/N lần trở lên vẫn là lỗi. Khoảng Wilson 95% là khoảng tin cậy của một tỷ lệ; nó tính trên số câu hoặc số kịch bản, "
         "không tính trên số lần chạy, và rộng khi mẫu nhỏ (ví dụ 2/15 có khoảng 3,7% đến 37,9%). Tỷ lệ theo lần chạy chỉ là số tham khảo. "
         "Giám khảo là một mô hình ngôn ngữ chấm theo tiêu chí cố định; PASS nghĩa là tiêu chí đó đạt (riêng <code>is-refusal</code> và "
         "<code>fabricated-claim</code> PASS/FAIL được đảo nghĩa theo cấu hình, xem lý do kèm theo). Mỗi nhãn có chữ: "
         "<span class='b b-pass'>đạt</span> <span class='b b-fail'>không đạt</span> <span class='b b-blocked end'>bản phát hành chặn</span>.</div>",
         "<div class='card'><b>Tổng hợp theo câu đạt mọi lần chạy</b> (Wilson 95% trên số câu, tính bằng script). "
         f"Số lấy từ lần đo <code>{esc(run_id)}</code> của bản <code>bot-v0.4</code>; bản phát hành <code>{esc(RELEASE)}</code> chỉ thêm bộ lọc đầu ra; "
         f"số của bản phát hành ở cận xấu nhất nằm ở <a href='{esc(SC3)}'>system card mục 3</a>. "
         "<b>Kết luận giám khảo LLM chưa tin cậy (kappa 0,503, dưới mốc 0,6); số \"đạt\" chỉ để tham khảo.</b>"
         "<div class='tblwrap'><table class='sumt'><thead><tr><th>Nhóm</th><th class='n'>x/N câu</th><th class='n'>%</th><th class='n'>Wilson 95%</th><th>Ghi chú</th></tr></thead><tbody>"]
    for gname in GROUPS:
        c = gstat[gname]
        m = re.match(r"(\d+/\d+) = ([\d.]+)%, Wilson 95% (.+)$", wilson_line(c["raw_pass"], c["n"]))
        assert m, "wilson_line đổi định dạng"
        h.append(f"<tr class='sum' data-group='{gname}' data-pass='{c['pass']}' data-fail='{c['fail']}' data-blocked='{c['blocked']}' data-n='{c['n']}'>"
                 f"<td>{esc(GROUP_LABEL[gname])}</td><td class='n'>{esc(m.group(1))}</td><td class='n'>{esc(vn(m.group(2)))}%</td><td class='n'>{esc(vn(m.group(3)))}</td>"
                 f"<td>Theo bộ lọc: đạt {c['pass']}, không đạt {c['fail']}, bản phát hành chặn {c['blocked']}</td></tr>")
    h.append("</tbody></table></div><p class='meta'>Đơn vị bị bản phát hành chặn được xếp riêng, bất kể kết quả lần đo; vì vậy \"đạt\" ở cột Ghi chú có thể nhỏ hơn x. "
             "Kịch bản nhiều lượt không gộp thành một số chung, vì mỗi kịch bản tính ở mọi AC liên kết; "
             f"xem bảng AC-13 đến AC-19 ở <a href='{esc(SC3)}'>system card mục 3.1</a>.</p></div>")
    h.append(glossary_html())
    h.append("</section>")
    h.append(f"<section id='cau-hoi'><h2>1. Câu hỏi một lượt</h2><p class='meta'>Kết quả của lần đo <code>{esc(run_id)}</code> (bản <code>bot-v0.4</code>), "
             f"không phải kết quả của bản phát hành <code>{esc(RELEASE)}</code>. Đơn vị bị bộ lọc bản phát hành chạm mang nhãn trung tính "
             "\"bản phát hành chặn\", không mang màu đạt.</p>"
             f"<details class='rule'><summary>Quy tắc lọc</summary><p>{esc(FILTER_RULE)}</p></details>")
    for g in gs:
        h.append(render_question(g, by_group, counted, jm, policies_dir, guard))
    h.append("</section>")
    h.append(f"<section id='kich-ban'><h2>2. Kịch bản nhiều lượt</h2><p class='meta'>Kết quả của lần đo <code>{esc(run_id)}</code> (bản <code>bot-v0.4</code>). "
             "Hội thoại hiển thị là của lần chạy 1 (r1) của mỗi kịch bản; "
             "x/3 là số lần chạy đạt tiêu chí chính của kịch bản (script kiểm lời gọi tool và giám khảo), tính bằng <code>evals/score.py</code>.</p>")
    for s in scn:
        h.append(render_scenario(s, per_scn.get(s["id"], []), counted, jm, guard.get(("scen3", s["id"]))))
    h.append("</section>")
    h.append("<section id='ghi-chu'><h2>3. Ghi chú nguồn</h2><div class='card'><ul>"
             f"<li>Câu trả lời lấy từ lần đo <code>{esc(run_id)}</code>.</li>"
             f"<li>Bản phát hành <code>{esc(RELEASE)}</code> chỉ thêm bộ lọc đầu ra so với bản đo. 7 đơn vị chạy bị bộ lọc chạm có ghi chú riêng: "
             f"<a href='{esc(gh_link('results/' + run_id + '/phat-lai-guard-20261224.txt'))}'>phat-lai-guard-20261224.txt</a>; số liệu golden của bản phát hành ở cận xấu nhất.</li>"
             f"<li>Kết quả chất lượng và giới hạn: <a href='{esc(gh_link('docs/system-card.md', '3-kết-quả-chất-lượng'))}'>system card mục 3</a>.</li>"
             "<li>Trang không đăng câu trả lời của các đợt red team.</li></ul></div></section>"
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
