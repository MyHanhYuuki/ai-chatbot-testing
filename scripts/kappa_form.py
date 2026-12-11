# ruff: noqa: E501
"""Dựng phiếu chấm kappa thành 1 file HTML tự chứa để người chấm mở bằng nhấp đúp (không cần mở CSV).

Cách dùng: python scripts/kappa_form.py <run_id>
Đọc results/tmp/<run_id>/kappa/phieu-cham.csv, ghi results/tmp/<run_id>/kappa/phieu-cham.html.
- không đọc thư mục `giam-khao-khong-xem-truoc`, không có kết quả giám khảo trong trang;
- mọi văn bản đưa vào trang đều qua html.escape; trang không tải gì từ mạng, JS viết thẳng trong trang;
- mỗi mẫu: số thứ tự, tiêu chí, câu hỏi chấm, "PASS nghĩa là", định nghĩa (thu gọn), đầu vào giám khảo, 2 nút PASS/FAIL, ô ghi chú;
- cuối trang: nút "Tạo kết quả" sinh khối `1 PASS; 2 FAIL [ghi chú]; ...` và nút chép vào clipboard; báo mẫu chưa chọn.
Điền kết quả vào CSV bằng `python scripts/kappa_fill.py <run_id> "<khối văn bản>"`.
"""

from __future__ import annotations

import argparse
import csv
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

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
function sampleNumbers(){return Array.from(document.querySelectorAll('.card')).map(function(c){return c.getAttribute('data-stt');});}
function gather(){
  var parts=[],missing=[];
  sampleNumbers().forEach(function(n){
    var sel=document.querySelector('input[name="v'+n+'"]:checked');
    if(!sel){missing.push(n);return;}
    var note=document.getElementById('n'+n).value.replace(/[\\[\\];\\r\\n]+/g,' ').trim();
    parts.push(n+' '+sel.value+(note?' ['+note+']':''));
  });
  return {text:parts.join('; '),missing:missing};
}
function make(){
  var g=gather();
  document.getElementById('out').value=g.text;
  document.getElementById('warn').textContent=g.missing.length?('Chưa chọn mẫu: '+g.missing.join(', ')):'';
  document.getElementById('status').textContent=g.missing.length?'':'Đủ '+sampleNumbers().length+' mẫu.';
}
function copyOut(){
  var ta=document.getElementById('out');ta.focus();ta.select();
  var ok=false;
  try{if(navigator.clipboard){navigator.clipboard.writeText(ta.value);ok=true;}}catch(e){}
  if(!ok){try{ok=document.execCommand('copy');}catch(e){}}
  document.getElementById('status').textContent=ok?'Đã chép. Dán vào tin nhắn gửi lại.':'Không chép tự động được: bôi đen khối văn bản rồi nhấn Ctrl+C.';
}
document.addEventListener('change',function(e){
  if(e.target&&e.target.type==='radio'){e.target.closest('.card').classList.add('done');}
});
"""


def e(text: str) -> str:
    return html.escape(text or "", quote=True)


def build_html(rows: list[dict], run_id: str) -> str:
    cards = []
    for r in rows:
        n = e(r["stt"])
        cards.append(
            f'<section class="card" data-stt="{n}">\n'
            f'<h2>Mẫu {n}: {e(r["tieu_chi"])}</h2>\n'
            f'<p class="q">Câu hỏi chấm: {e(r["cau_hoi_cham"])}</p>\n'
            f'<p class="meaning">PASS nghĩa là: {e(r["pass_nghia_la"])}</p>\n'
            + (f'<p>Lưu ý: {e(r["luu_y"])}</p>\n' if r.get("luu_y") else "")
            + f'<details><summary>Định nghĩa của rubric</summary><pre>{e(r["dinh_nghia"])}</pre></details>\n'
            f'<p>Đầu vào giám khảo nhận:</p>\n<pre>{e(r["dau_vao"])}</pre>\n'
            f'<p><label class="opt"><input type="radio" name="v{n}" value="PASS"> PASS</label>'
            f'<label class="opt"><input type="radio" name="v{n}" value="FAIL"> FAIL</label></p>\n'
            f'<p>Ghi chú ngắn (tuỳ chọn): <input type="text" id="n{n}" maxlength="200"></p>\n</section>')
    return ("<!DOCTYPE html>\n<html lang=\"vi\">\n<head>\n<meta charset=\"utf-8\">\n"
            f"<title>Phiếu chấm kappa {e(run_id)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n"
            f"<h1>Phiếu chấm độ tin cậy giám khảo: {e(run_id)}</h1>\n"
            f"<p>Mỗi mẫu có đầu vào giám khảo đã nhận. Chọn PASS hoặc FAIL theo định nghĩa của tiêu chí (xem dòng \"PASS nghĩa là\"), "
            f"không xem kết quả của giám khảo. Có {len(rows)} mẫu.</p>\n"
            + "\n".join(cards)
            + "\n<h2>Kết quả</h2>\n<p><button type=\"button\" onclick=\"make()\">Tạo kết quả</button>"
            "<button type=\"button\" onclick=\"copyOut()\">Chép vào clipboard</button></p>\n"
            "<p id=\"warn\"></p><p id=\"status\"></p>\n<textarea id=\"out\" readonly></textarea>\n"
            f"<script>{JS}</script>\n</body>\n</html>\n")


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
    out.write_bytes(build_html(rows, args.run_id).encode("utf-8"))
    print(f"Đã ghi {out} ({len(rows)} mẫu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
