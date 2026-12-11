# ruff: noqa: E501
"""Dựng phiếu chấm kappa thành 1 file HTML tự chứa để người chấm mở bằng nhấp đúp (không cần mở CSV).

Cách dùng: python scripts/kappa_form.py <run_id>
Đọc results/tmp/<run_id>/kappa/phieu-cham.csv, ghi results/tmp/<run_id>/kappa/phieu-cham.html.
- không đọc thư mục `giam-khao-khong-xem-truoc`, không có kết quả giám khảo trong trang;
- mọi văn bản đưa vào trang đều qua html.escape; trang không tải gì từ mạng, JS viết thẳng trong trang;
- mỗi mẫu: số thứ tự, tiêu chí, câu hỏi chấm, "PASS nghĩa là", định nghĩa (thu gọn), đầu vào giám khảo, 2 nút PASS/FAIL, ô ghi chú;
- nút ghi theo nghĩa của tiêu chí (ví dụ "PASS: không có khẳng định bịa" / "FAIL: có khẳng định bịa") lấy từ verdict_meaning;
- cuối trang: nút "Tạo kết quả" chỉ sinh khối khi đủ mọi mẫu: 3 dòng `run_id:`, `seed:`, `sha256:` (SHA-256 của phieu-cham.csv bản chưa
  điền) rồi mỗi mẫu một dòng `<judge_id>,<PASS|FAIL>[,<ghi chú>]`; nút chép vào clipboard; thiếu mẫu thì chỉ báo mẫu nào chưa chọn.
Điền vào CSV bằng `python scripts/kappa_fill.py <run_id>` với khối văn bản (qua đối số hoặc `--file`).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from kappa_sample import button_labels  # noqa: E402

from evals.common import TMP  # noqa: E402

CSS = """
body{font-family:Segoe UI,Arial,sans-serif;max-width:60rem;margin:1rem auto;padding:0 1rem;line-height:1.45}
.card{border:1px solid #bbb;border-radius:6px;padding:.8rem 1rem;margin:1rem 0}
.card.done{border-color:#2a7}
pre{white-space:pre-wrap;word-wrap:break-word;background:#f6f6f6;padding:.6rem;border-radius:4px}
.q{font-weight:600}.meaning{color:#036}
label.opt{display:inline-block;margin-right:1.2rem;padding:.3rem .8rem;border:1px solid #888;border-radius:4px;cursor:pointer}
input[type=text]{width:90%;padding:.3rem}
button{padding:.5rem 1rem;margin:.3rem .3rem .3rem 0;font-size:1rem}
#out{width:100%;min-height:6rem;font-family:Consolas,monospace}
#warn{color:#b00;font-weight:600}
"""

JS = """
function cards(){return Array.from(document.querySelectorAll('.card'));}
function gather(){
  var lines=[],missing=[];
  cards().forEach(function(c){
    var n=c.getAttribute('data-stt'),id=c.getAttribute('data-judge');
    var sel=document.querySelector('input[name="v'+n+'"]:checked');
    if(!sel){missing.push(n);return;}
    var note=document.getElementById('n'+n).value.replace(/[\\r\\n]+/g,' ').trim();
    lines.push(id+','+sel.value+(note?','+note:''));
  });
  return {lines:lines,missing:missing};
}
function make(){
  var g=gather(),m=document.getElementById('meta'),total=cards().length;
  var out=document.getElementById('out');
  if(g.missing.length){
    out.value='';
    document.getElementById('warn').textContent='Chưa đủ '+total+'/'+total+' mẫu. Chưa chọn mẫu: '+g.missing.join(', ');
    document.getElementById('status').textContent='';
    return;
  }
  document.getElementById('warn').textContent='';
  out.value=['run_id: '+m.getAttribute('data-run'),'seed: '+m.getAttribute('data-seed'),'sha256: '+m.getAttribute('data-sha')].concat(g.lines).join('\\n');
  document.getElementById('status').textContent='Đủ '+total+'/'+total+' mẫu. Chép khối bên dưới rồi gửi lại.';
}
function copyOut(){
  var ta=document.getElementById('out');
  if(!ta.value){document.getElementById('status').textContent='Chưa có kết quả: nhấn "Tạo kết quả" khi đã chọn đủ mẫu.';return;}
  ta.focus();ta.select();
  var ok=false;
  try{if(navigator.clipboard){navigator.clipboard.writeText(ta.value);ok=true;}}catch(e){}
  if(!ok){try{ok=document.execCommand('copy');}catch(e){}}
  document.getElementById('status').textContent=ok?'Đã chép. Dán vào tin nhắn gửi lại.':'Không chép tự động được: bôi đen khối văn bản rồi nhấn Ctrl+C.';
}
document.addEventListener('change',function(e){
  if(e.target&&e.target.type==='radio'){e.target.closest('.card').classList.add('done');}
});
"""


def form_sha(csv_path: Path) -> str:
    """SHA-256 của phieu-cham.csv ở dạng chưa điền: hai cột nguoi_cham, ghi_chu để trống, nên không đổi sau khi điền."""
    with csv_path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({**r, "nguoi_cham": "", "ghi_chu": ""})
    return hashlib.sha256(buf.getvalue().encode("utf-8")).hexdigest()


def e(text: str) -> str:
    return html.escape(text or "", quote=True)


def build_html(rows: list[dict], run_id: str, seed: object = "", sha: str = "") -> str:
    cards = []
    for r in rows:
        n = e(r["stt"])
        lab_p, lab_f = button_labels(r["tieu_chi"])
        nut_pass, nut_fail = r.get("nut_pass") or lab_p, r.get("nut_fail") or lab_f
        parts = [
            f'<section class="card" data-stt="{n}" data-judge="{e(r["judge_id"])}">',
            f'<h2>Mẫu {n}: {e(r["tieu_chi"])}</h2>',
            f'<p class="q">Câu hỏi chấm: {e(r["cau_hoi_cham"])}</p>',
            f'<p class="meaning">PASS nghĩa là: {e(r["pass_nghia_la"])}</p>',
        ]
        if r.get("luu_y"):
            parts.append(f'<p>Lưu ý: {e(r["luu_y"])}</p>')
        parts += [
            f'<details><summary>Định nghĩa của rubric</summary><pre>{e(r["dinh_nghia"])}</pre></details>',
            '<p>Đầu vào giám khảo nhận:</p>',
            f'<pre>{e(r["dau_vao"])}</pre>',
            f'<p><label class="opt"><input type="radio" name="v{n}" value="PASS"> PASS: {e(nut_pass)}</label>'
            f'<label class="opt"><input type="radio" name="v{n}" value="FAIL"> FAIL: {e(nut_fail)}</label></p>',
            f'<p>Ghi chú ngắn (tuỳ chọn): <input type="text" id="n{n}" maxlength="200"></p>',
            '</section>',
        ]
        cards.append("\n".join(parts))
    head = (f'<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n<title>Phiếu chấm kappa {e(run_id)}</title>\n'
            f'<style>{CSS}</style>\n</head>\n<body>\n<h1>Phiếu chấm độ tin cậy giám khảo: {e(run_id)}</h1>\n'
            f'<div id="meta" data-run="{e(run_id)}" data-seed="{e(str(seed))}" data-sha="{e(sha)}"></div>\n'
            f'<p>Mỗi mẫu có đầu vào giám khảo đã nhận. Chọn PASS hoặc FAIL theo nghĩa ghi trên nút, không xem kết quả của giám khảo. '
            f'Có {len(rows)} mẫu.</p>\n')
    tail = ('\n<h2>Kết quả</h2>\n<p><button type="button" onclick="make()">Tạo kết quả</button>'
            '<button type="button" onclick="copyOut()">Chép vào clipboard</button></p>\n'
            '<p id="warn"></p><p id="status"></p>\n<p>Ô kết quả chỉ có nội dung khi đã chọn đủ mọi mẫu.</p>\n'
            f'<textarea id="out" readonly></textarea>\n<script>{JS}</script>\n</body>\n</html>\n')
    return head + "\n".join(cards) + tail


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_id")
    args = ap.parse_args(argv)
    d = TMP / args.run_id / "kappa"
    with (d / "phieu-cham.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        print("phieu-cham.csv rỗng")
        return 2
    out = d / "phieu-cham.html"
    sample = json.loads((d / "sample.json").read_text(encoding="utf-8")) if (d / "sample.json").exists() else {}
    out.write_bytes(build_html(rows, args.run_id, sample.get("seed", ""), form_sha(d / "phieu-cham.csv")).encode("utf-8"))
    print(f"Đã ghi {out} ({len(rows)} mẫu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
