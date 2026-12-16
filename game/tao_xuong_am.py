"""Sinh trang Xưởng âm thanh từ game/du_lieu_am.py.

Chạy: python3 game/tao_xuong_am.py
Ra:   docs/xuong-am/index.html

Trang sinh sẵn (không gọi API lúc dựng) để mở được cả khi chưa có mạng, và để
workflow chỉ cần chạy lại script này khi thêm nhóm tiếng mới.

Trang chia theo chương: mỗi chương một khối gấp/mở, trong đó chia đề mục.
Danh sách chương lấy từ `du_lieu_am.CHUONG`, nên thêm chương là thêm dữ liệu,
không sửa mẫu trang.

ĐỪNG SỬA TAY docs/xuong-am/index.html: workflow chạy lại script này sau mỗi lần
gửi file tiếng, mọi thay đổi tay sẽ mất. Muốn đổi cảnh/prompt thì sửa
`du_lieu_am*.py` và `prompt_am*.py` rồi chạy lại script.
"""
import datetime
import html
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from du_lieu_am import CANH, CHUONG, NHOM, TEN_NHOM, canh_theo_nhom
from prompt_am import PROMPT

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(GOC, "docs", "xuong-am", "index.html")
JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "xuong_am.js")

# Tên file trên đĩa: <ma>.mp3 trong docs/assets/am/
DUONG = "assets/am/"
# Ảnh cảnh trong game, bản thu nhỏ 300px (gốc 900px nặng gấp 10 lần).
ANH = "/assets/scene/nho/"
# Ảnh xem trước lấy từ gốc tài nguyên (Hugging Face khi đã chuyển), còn tên
# file hiển thị trong <code> giữ nguyên dạng đường dẫn trong repo.
from tai_san import duong as _duong_tai_san
ANH_URL = _duong_tai_san("scene/nho/")


_DS = None


def danh_sach():
    """Mã cảnh/nhóm đã có file tiếng trên đĩa, đọc từ danh-sach.json.

    Giữ cả `v` (mã băm nội dung) chứ không chỉ lấy tên: trang phải biết bản trên
    trang đã đổi chưa. Chỉ so tên file thì file cũ nằm đó là lần nào cũng báo
    "đã có", kể cả khi bản vừa gửi chưa hề lên trang.
    """
    global _DS
    if _DS is None:
        import json
        p = os.path.join(GOC, "docs", "assets", "am", "danh-sach.json")
        try:
            d = json.load(io.open(p, encoding="utf-8"))
            _DS = d if isinstance(d, dict) else {}
        except Exception:  # noqa: BLE001 - thiếu/hỏng thì coi như chưa có gì
            _DS = {}
    return _DS


def da_co():
    return set(danh_sach())


TRUYEN = {}


def doc_truyen():
    """Đoạn truyện của từng cảnh, đọc từ game/chapters/chuong*.json.

    Khoá là tên ảnh (bc_cho_01.jpg) vì đó là thứ nối cảnh âm thanh với cốt truyện.
    Một ảnh có thể xuất hiện ở nhiều đoạn — gom hết, giữ thứ tự trong chương.
    """
    import glob
    import json
    if TRUYEN:
        return TRUYEN
    for p in sorted(glob.glob(os.path.join(GOC, "game", "chapters", "chuong*.json"))):
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except Exception:  # noqa: BLE001 - file hỏng thì bỏ qua, không chặn sinh trang
            continue
        for doan in d.get("doan", []):
            anh = (doan.get("hinh_anh") or {}).get("anh")
            if anh and doan.get("ke"):
                TRUYEN.setdefault(anh, []).append(doan)
    return TRUYEN


def esc(s):
    return html.escape(str(s), quote=True)


def _doan_van(chu):
    """Một đoạn truyện: escape rồi đổi *nhấn mạnh* thành chữ nghiêng."""
    ra = []
    for p in chu.split("\n\n"):
        p = p.strip()
        if not p:
            continue
        p = esc(p).replace("\n", "<br>")
        p = re.sub(r"\*([^*]+)\*", r'<em class="nghieng">\1</em>', p)
        lop = ' class="he-thong"' if p.startswith("👁") else ""
        ra.append(f"<p{lop}>{p}</p>")
    return "\n".join(ra)


def khoi_truyen(n):
    """Khối cốt truyện của cảnh, đóng sẵn cho gọn trang."""
    ds = doc_truyen().get(n["anh"]) or []
    if not ds:
        return ""
    phan = []
    for doan in ds:
        bc = doan.get("boi_canh") or ""
        dau = f'<p class="truyen-boi">{esc(bc)}</p>' if bc else ""
        phan.append(dau + _doan_van(doan["ke"]))
    so_ky = sum(len(d["ke"]) for d in ds)
    dem = f'{len(ds)} đoạn · {so_ky} ký tự' if len(ds) > 1 else f'{so_ky} ký tự'
    return f"""<details class="truyen">
  <summary>
    <span class="truyen-dau">📖 Cốt truyện cảnh này</span>
    <span class="truyen-dem">{dem}</span>
  </summary>
  <div class="truyen-than">
    {"".join(phan)}
  </div>
</details>"""


def khoi_prompt(n):
    """Khối prompt tạo tiếng của một cảnh."""
    ma = n["ma"]
    p = PROMPT.get(ma)
    if not p:
        return ""
    nut = (f'<button type="button" class="cp" '
           f'onclick="cpChu(this,{esc(repr(p))})">📋 Chép prompt</button>')
    n_ky = len(p)
    dem = (f'<span class="dem-ky{" qua" if n_ky > 450 else ""}">'
           f'{n_ky}/450 ký tự</span>')
    # Suy từ chính prompt, không từ nhóm: cảnh nền cũng có NPC nói.
    so_cau = len(re.findall(r"「[^」]+」", p))
    if so_cau:
        ghi_chu = (f'Có {so_cau} câu thoại tiếng Hoa trong ngoặc 「」, kèm tuổi và '
                   f'chất giọng để máy không tự đoán.')
    else:
        ghi_chu = ''
    duoi = f'<p class="mota" style="margin:6px 0 0">{ghi_chu}</p>' if ghi_chu else ''
    return f"""<label class="nhan">Prompt tạo tiếng — dán vào công cụ tạo âm thanh</label>
<div class="prompt" id="p-{ma}">{esc(p)}</div>
<div class="row">{nut}{dem}</div>
{duoi}"""


def the_canh(n, i):
    ma = n["ma"]
    anh = n["anh"]
    ds = danh_sach()
    co = ma in ds
    # Mã băm bản đang có trên trang. Trang đem số này so với bản vừa gửi để biết
    # tiếng mới đã lên thật hay chưa — chỉ so tên file là không đủ.
    ban = (ds.get(ma) or {}).get("v", "")
    if ma in ds:
        trang_thai = "✅ Đã có tiếng riêng cho cảnh này."
        nhan = '<span class="badge chac" data-badge>✅ đã có</span>'
        lop = "canh done"
    else:
        trang_thai = "⬜ Chưa có tiếng — cảnh này đang im. Gửi file ở dưới để thêm."
        nhan = '<span class="badge thieu" data-badge>⬜ chưa có</span>'
        lop = "canh"
    return f"""
<article class="{lop}" id="c-{ma}" data-ma="{ma}" data-file="{n['file']}" data-co="{1 if co else 0}" data-ban="{ban}">
  <header>
    <span class="so">{i}</span>
    <b>{esc(n['ten'])}</b>
    <code>{ma}</code>
    {nhan}
  </header>

  <figure class="anh-mot" onclick="xemAnh(this)">
    <img loading="lazy" src="{ANH_URL}{esc(anh)}" alt="{esc(n['ten'])}">
    <figcaption>{esc(anh)} — bấm để xem to</figcaption>
  </figure>

  <p class="mota">{esc(n['mota'])}</p>
  <div class="meta">
    <div><span class="k">lưu là</span> <code>{DUONG}{esc(n['file'])}</code></div>
    <div><span class="k">dài</span> <code>{n['giay']} giây</code></div>
  </div>

  {khoi_truyen(n)}

  {khoi_prompt(n)}

  <label class="nhan">Nghe thử bản đang dùng trong game</label>
  <div class="nghe" data-nghe>
    <audio controls playsinline preload="none" data-audio hidden></audio>
    <span class="chua" data-chua>{esc(trang_thai)}</span>
  </div>

  <div class="gui" data-gui data-file="{n['file']}" data-ma="{ma}">
    <p class="muted" style="margin:0 0 8px">Chọn file rồi bấm Gửi — trang tự đưa lên, bot tự cắt và nén.</p>
    <label class="tha-am">
      <input type="file" data-chon accept="audio/*,video/*,.mp3,.wav,.m4a,.aac,.ogg,.flac,.mp4,.mov,.webm">
      <span class="tha-am-icon">🎧</span>
      <span class="tha-am-chu">Chạm để chọn file gửi<small>tự nén và đưa lên</small></span>
    </label>
    <div class="thanh" data-thanh hidden><div class="thanh-ruot" data-ruot></div></div>
    <div class="row">
      <button type="button" class="gui-kt" data-gui-kt disabled>📤 Gửi file này</button>
      <button type="button" class="gui-kt phu" data-kiem>🔄 Kiểm tra</button>
    </div>
    <div class="gui-tt" data-tt hidden></div>
  </div>
</article>"""


# Khối chương (accordion) + thanh "cảnh chưa có tiếng" thêm sau này. Để ngoài
# f-string: CSS/JS đầy dấu ngoặc nhọn, nhét vào f-string thì phải nhân đôi từng cái.
THEM_CSS = """.chuong{background:#0e1726;border:1px solid var(--line);border-radius:12px;margin:16px 0}.chuong-dau{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;padding:12px 14px;cursor:pointer;list-style:none;-webkit-tap-highlight-color:transparent;user-select:none}.chuong-dau::-webkit-details-marker{display:none}.chuong-dau::before{content:"▸";color:var(--jade);font-size:15px;line-height:1;transition:transform .15s;display:inline-block}.chuong[open]>.chuong-dau::before{transform:rotate(90deg)}.chuong[open]>.chuong-dau{border-bottom:1px solid var(--line)}.chuong-ten{font-size:15.5px;font-weight:700;color:var(--gold)}.chuong-dem{font-size:12px;color:var(--jade);background:#0a1220;border:1px solid var(--line);padding:2px 9px;border-radius:99px;margin-left:auto;font-variant-numeric:tabular-nums}.chuong-than{padding:4px 12px 12px}.chuong-than>h2:first-child{margin-top:14px}.chuong-nut{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0}.chuong-nut button{font-size:12px;padding:5px 11px}.ml{display:flex;flex-direction:column;gap:7px;margin:10px 0 0}.ml-nhom{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.ml-nhan{font-size:11.5px;color:var(--gold);font-weight:600;margin-right:2px}.thieu-nhanh{background:#0e1726;border:1px solid #4a3525;border-radius:12px;padding:11px 14px;margin:12px 0}.thieu-tieu{font-size:12.5px;color:var(--warn);font-weight:600;margin-bottom:7px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}.thieu-tieu.du{color:#7fe0a8;margin-bottom:0}.thieu-ds{display:flex;flex-wrap:wrap;gap:6px}.thieu-nut{font-size:11.5px;padding:4px 9px;border-radius:99px;background:#1b1612;border:1px solid #593b27;color:var(--warn);cursor:pointer;font-family:ui-monospace,Menlo,monospace}.thieu-nut:hover{background:#2b211a;border-color:var(--warn)}.canh.noi-bat{outline:2px solid var(--gold);box-shadow:0 0 0 4px rgba(255,217,138,.25);transition:outline .2s,box-shadow .2s}"""

THEM_JS = """function moTatCaChuong(mo){document.querySelectorAll('details.chuong').forEach(d=>{d.open=!!mo;});}function moChuongChua(el){const d=el&&el.closest('details.chuong');if(d&&!d.open)d.open=true;}document.querySelectorAll('.ml a[href^="#"]').forEach(a=>{a.addEventListener('click',e=>{const id=a.getAttribute('href').slice(1);const muc=document.getElementById(id);if(!muc)return;e.preventDefault();moChuongChua(muc);requestAnimationFrame(()=>muc.scrollIntoView({behavior:'smooth',block:'start'}));});});function capNhatChuongVaThieu(){document.querySelectorAll('details.chuong').forEach(d=>{const ds=d.querySelectorAll('article.canh');const co=d.querySelectorAll('article.canh[data-co="1"]').length;const dem=d.querySelector('[data-chuong-dem]');if(dem)dem.textContent=`${co} / ${ds.length} đã có`;});const thieu=[...document.querySelectorAll('article.canh[data-co="0"]')];const hop=document.getElementById('thieu-nhanh');if(!hop)return;hop.innerHTML='';const tieu=document.createElement('div');tieu.className=thieu.length?'thieu-tieu':'thieu-tieu du';tieu.textContent=thieu.length?`⚠️ Chưa có âm thanh (${thieu.length} cảnh):`:'✅ Đã đủ âm thanh cho tất cả các cảnh!';hop.appendChild(tieu);if(!thieu.length)return;const ds=document.createElement('div');ds.className='thieu-ds';thieu.forEach(a=>{const so=a.querySelector('.so')?.textContent?.trim()||'';const ma=a.querySelector('header code')?.textContent?.trim()||a.id.replace(/^c-/,'');const nut=document.createElement('button');nut.type='button';nut.className='thieu-nut';nut.textContent=`${so}. ${ma}`;nut.addEventListener('click',()=>{moChuongChua(a);requestAnimationFrame(()=>{a.scrollIntoView({behavior:'smooth',block:'center'});a.classList.add('noi-bat');clearTimeout(a._nbTimer);a._nbTimer=setTimeout(()=>a.classList.remove('noi-bat'),2000);});});ds.appendChild(nut);});hop.appendChild(ds);}const _tdCo=new MutationObserver(muts=>{if(muts.some(m=>m.attributeName==='data-co'))capNhatChuongVaThieu();});document.querySelectorAll('article.canh').forEach(a=>_tdCo.observe(a,{attributes:true,attributeFilter:['data-co']}));capNhatChuongVaThieu();

"""


def muc_luc():
    """Mục lục chia theo chương: mỗi chương một dòng, mỗi đề mục một nút nhảy."""
    dong = []
    for _, ten_chuong, _, ds_nhom in CHUONG:
        nut = [f'<a href="#n-{ma}">{esc(TEN_NHOM[ma])}</a>'
               for ma in ds_nhom if canh_theo_nhom(ma)]
        if not nut:
            continue
        nhan = ten_chuong.split(" — ")[0] + ":"
        dong.append(f'<div class="ml-nhom"><span class="ml-nhan">{esc(nhan)}</span>'
                    + "".join(nut) + "</div>")
    return "".join(dong)


def khoi_chuong():
    """Từng chương là một khối gấp/mở được, đếm số cảnh đã có tiếng."""
    da_co = danh_sach()
    dem = 0
    khoi = []
    for ma_chuong, ten_chuong, tien_to, ds_nhom in CHUONG:
        phan = []
        so_canh = 0
        so_co = 0
        for ma_nhom in ds_nhom:
            ds_nhom_canh = canh_theo_nhom(ma_nhom)
            if not ds_nhom_canh:
                continue
            phan.append(f'<h2 id="n-{ma_nhom}">{esc(tien_to + TEN_NHOM[ma_nhom])}'
                        f'<span class="dem">{len(ds_nhom_canh)} cảnh</span></h2>')
            for n in ds_nhom_canh:
                dem += 1
                so_canh += 1
                so_co += 1 if n["ma"] in da_co else 0
                phan.append(the_canh(n, dem))
        if not phan:
            continue
        # Mở sẵn chương mới nhất: người dùng đang làm chương đó, khỏi phải bấm.
        mo = "" if ma_chuong == CHUONG[0][0] else " open"
        khoi.append(
            f'<details class="chuong" id="{ma_chuong}"{mo}>'
            f'<summary class="chuong-dau">'
            f'<span class="chuong-ten">{esc(ten_chuong)}</span>'
            f'<span class="chuong-dem" data-chuong-dem="{ma_chuong}">'
            f'{so_co} / {so_canh} đã có</span></summary>'
            f'<div class="chuong-than">\n' + "\n".join(phan) + "\n</div></details>")
    return "\n".join(khoi)


NGUON_TEM = ("du_lieu_am.py", "du_lieu_am_ch2.py", "prompt_am.py",
             "prompt_am_ch2.py", "tao_xuong_am.py", "xuong_am.js")


def tem_ban():
    """Mốc mtime mới nhất của các tệp nguồn — để biết trang đang xem là bản nào."""
    moc = 0
    for ten in NGUON_TEM:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), ten)
        if os.path.exists(p):
            moc = max(moc, os.path.getmtime(p))
    return datetime.datetime.fromtimestamp(moc).strftime("%d/%m/%Y %H:%M")


def sinh():
    ds = khoi_chuong()
    so = len(CANH)

    js = io.open(JS, encoding="utf-8").read()
    js = (js.replace("__REPO__", "huuducbkb/game-hong-duc-lam")
            .replace("__DIR__", DUONG))
    tem = tem_ban()
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Xưởng âm thanh — Hồng Đức Tu Tiên Lộ</title>
<style>
:root{{--bg:#111a2b;--card:#182337;--ink:#e8e6df;--muted:#93a0b8;--gold:#ffd98a;
  --jade:#6fe0c0;--line:#2b3b57;--seal:#a8352a;--warn:#ffb98a}}
*{{box-sizing:border-box}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--bg);
  color:var(--ink);margin:0 auto;padding:18px;max-width:760px;line-height:1.55;
  -webkit-text-size-adjust:100%}}
h1{{font-size:20px;color:var(--gold);margin:6px 0 2px}}
h2{{font-size:16px;color:var(--jade);margin:30px 0 6px;display:flex;flex-wrap:wrap;
  gap:8px;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:7px}}
p,li,td,th{{font-size:13.5px;color:#cbd4e4}}
.muted{{color:var(--muted)}}
code{{background:#0a1220;padding:1px 6px;border-radius:4px;color:var(--jade);font-size:12px}}
a{{color:var(--jade)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}}
.mota{{font-size:12.5px;color:var(--muted);margin:4px 0 10px}}
.ok{{color:#7fe0a8}} .warn{{color:var(--warn)}}
.canh{{background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:13px;margin:12px 0;border-left:3px solid var(--jade)}}
.canh.done{{border-left-color:#2f8f5a}}
.canh header{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:14px}}
.so{{font-size:11px;color:#3a2600;background:var(--gold);padding:2px 7px;
  border-radius:99px;font-weight:700}}
.badge{{font-size:11px;padding:2px 8px;border-radius:99px}}
.badge.chac{{background:#12351f;color:#7fe0a8}}
.badge.thieu{{background:#2a150d;color:var(--warn)}}
.meta{{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12px;color:var(--muted);margin:8px 0}}
.meta .k{{color:#7f8ca3}}
.nhan{{display:block;font-size:12px;color:var(--muted);margin:12px 0 5px;font-weight:600}}
textarea{{width:100%;font-size:12.5px;line-height:1.5;background:#0a1220;color:#dfe7f5;
  border:1px solid var(--line);border-radius:8px;padding:10px;resize:vertical;
  font-family:ui-monospace,Menlo,monospace}}
.row{{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}}
button{{font:inherit;font-size:12.5px;padding:7px 12px;border-radius:8px;cursor:pointer;
  background:#1d2c44;color:var(--ink);border:1px solid var(--line)}}
button:active{{transform:translateY(1px)}}
button:disabled{{opacity:.45;cursor:not-allowed}}
button.phu{{background:transparent}}
.cp{{background:#243a2c;border-color:#2f6b4f;color:#a9f0c4}}
.dl{{background:transparent}}
.nghe{{margin:4px 0 0}}
.dem-ky{{font-size:11.5px;color:var(--muted);margin-left:auto;align-self:center;
  font-variant-numeric:tabular-nums}}
.dem-ky.qua{{color:#ff9a8a;font-weight:600}}
.prompt{{background:#0a1220;border:1px solid var(--line);border-radius:8px;padding:10px;
  font-size:12.5px;line-height:1.6;color:#dfe7f5;white-space:pre-wrap;
  font-family:ui-monospace,Menlo,monospace;-webkit-user-select:text;user-select:text}}
.nghe audio{{width:100%;margin-top:6px}}
.chua{{font-size:12.5px;color:var(--muted)}}
.tha-am{{display:flex;flex-direction:column;align-items:center;gap:4px;
  background:#0a1220;border:1px dashed #3d5170;border-radius:10px;padding:18px 12px;
  cursor:pointer;text-align:center;margin-top:4px}}
.tha-am:active{{background:#0d1826}}
.tha-am input[type=file]{{display:none}}
.tha-am-icon{{font-size:24px;line-height:1}}
.tha-am-chu{{font-size:13px;color:#cbd4e4}}
.tha-am-chu small{{display:block;font-size:11.5px;color:var(--muted);margin-top:2px}}
.tha-am.co-file{{border-color:var(--jade);border-style:solid;background:#0d1f1a}}
.thanh{{height:6px;background:#0a1220;border-radius:99px;overflow:hidden;margin-top:8px}}
.thanh-ruot{{height:100%;width:0;background:var(--jade);transition:width .2s}}
.gui-tt{{font-size:12.5px;margin-top:8px;min-height:1em}}
.gui-kt.dang{{opacity:.6}}
.tom-tat{{background:#0e1726;border:1px solid var(--line);border-radius:12px;padding:12px 14px;
  margin:12px 0;font-size:13px}}
.tom-tat b{{color:var(--gold)}}
.anh-mot{{margin:10px 0 0;cursor:pointer}}
.anh-mot img{{width:100%;max-width:300px;aspect-ratio:3/4;object-fit:cover;
  border-radius:9px;display:block;border:1px solid var(--line);background:#0a1220}}
.anh-mot figcaption{{font-size:10.5px;color:var(--muted);margin-top:3px}}
.dem{{font-size:11.5px;color:var(--muted);font-weight:400}}
.tk.mo{{background:#131f2e;border-color:#3a4d66;color:#a8bdd6}}
.luoi-anh{{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin:2px 0 0}}
.luoi-anh figure{{margin:0;cursor:pointer}}
.luoi-anh img{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:7px;
  display:block;border:1px solid var(--line);background:#0a1220}}
.luoi-anh figcaption{{font-size:10.5px;color:var(--muted);line-height:1.3;margin-top:3px}}
.xem-anh{{position:fixed;inset:0;z-index:50;display:none;align-items:center;
  justify-content:center;padding:16px;background:rgba(6,10,18,.94)}}
.xem-anh.mo{{display:flex}}
.xem-anh img{{max-width:100%;max-height:82vh;border-radius:10px}}
.xem-anh .nen{{position:absolute;inset:0}}
.xem-anh .chu{{position:absolute;bottom:14px;left:0;right:0;text-align:center;
  font-size:13px;color:#dfe7f5;padding:0 16px}}
.truyen{{background:#0d1626;border:1px solid var(--line);border-radius:9px;margin:10px 0 0}}
.truyen summary{{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;
  padding:10px 12px;cursor:pointer;font-size:12.5px;list-style:none;
  -webkit-tap-highlight-color:transparent}}
.truyen summary::-webkit-details-marker{{display:none}}
.truyen summary::before{{content:"▸";color:var(--jade);font-size:12px;line-height:1;
  transition:transform .15s;display:inline-block}}
.truyen[open] summary::before{{transform:rotate(90deg)}}
.truyen[open] summary{{border-bottom:1px solid var(--line)}}
.truyen-dau{{color:var(--gold);font-weight:600}}
.truyen-dem{{font-size:11px;color:var(--muted);margin-left:auto}}
.truyen-than{{padding:10px 12px 12px}}
.truyen-than p{{margin:0 0 9px;font-size:13px;line-height:1.62;color:#d5dce9}}
.truyen-than p:last-child{{margin-bottom:0}}
.truyen-than p.he-thong{{color:var(--jade);font-size:12.5px}}
.truyen-than .nghieng{{font-style:italic;color:#b9c6dd}}
.truyen-boi{{font-size:11.5px !important;color:var(--muted) !important;
  text-transform:none;margin-bottom:7px !important}}
.tukhoa{{display:flex;flex-wrap:wrap;gap:7px;margin:2px 0 0}}
.tk{{background:#0e1c2a;border:1px solid #2b4a63;color:#9fd8e8;font-size:12px;
  padding:6px 11px;border-radius:99px;font-family:ui-monospace,Menlo,monospace}}
.tk:active{{background:#12303f}}
.tk.da{{background:#123a2c;border-color:#2f6b4f;color:#a9f0c4}}
.ml{{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}}
.ml a{{font-size:12px;background:#0e1726;border:1px solid var(--line);border-radius:99px;
  padding:3px 10px;text-decoration:none;color:#9fb2cf}}
.gh{{background:#0e1726;border:1px solid #31456a;border-radius:10px;padding:12px 14px;margin:12px 0}}
.gh input{{width:100%;font-size:12.5px;background:#0a1220;color:#dfe7f5;
  border:1px solid var(--line);border-radius:8px;padding:9px;margin:6px 0}}
.gh-tt{{font-size:12.5px;margin-top:6px}}
.ket-noi{{background:#0e1726;border:1px solid #31456a;border-radius:12px;
  padding:14px;margin:14px 0}}
.ket-noi input{{width:100%;font-size:12.5px;background:#0a1220;color:#dfe7f5;
  border:1px solid var(--line);border-radius:8px;padding:9px;margin:6px 0}}
footer{{margin-top:34px;padding-top:14px;border-top:1px solid var(--line);
  font-size:12px;color:var(--muted)}}
.nav-noi{{position:fixed;right:12px;bottom:16px;display:flex;flex-direction:column;gap:8px;z-index:80}}
.nav-noi a{{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-size:20px;line-height:1;text-decoration:none;background:rgba(29,43,69,.92);border:1px solid #4a628c;
  color:#ffd98a;box-shadow:0 2px 10px rgba(0,0,0,.45);-webkit-tap-highlight-color:transparent}}
.nav-noi a:active{{background:#2b3d5c}}
{THEM_CSS}
</style>
</head>
<body>

<h1>Xưởng âm thanh</h1>
<p class="muted">Tiếng nền cho từng cảnh. Chọn cảnh, copy prompt, tạo tiếng bằng công cụ anh
   thích, rồi chọn file ngay trên trang — game tự dùng bản của anh.</p>

<div class="tom-tat">
  <b>{so} cảnh, mỗi cảnh một file riêng.</b> Mỗi ảnh trong game là một cảnh, có tiếng
  riêng, prompt riêng và đoạn truyện riêng để anh đọc trước khi làm. Cảnh nào chưa có
  file thì im — không lấy tiếng của cảnh khác, không chèn nhạc tổng hợp.
  <div class="chuong-nut"><button type="button" onclick="moTatCaChuong(true)">Mở tất cả</button><button type="button" onclick="moTatCaChuong(false)">Thu gọn tất cả</button></div>
  <div class="ml">{muc_luc()}</div>
</div>

<h2>Cách làm</h2>
<div class="card">
  <ol style="margin:0;padding-left:20px">
    <li>Mở <b>📖 Cốt truyện cảnh này</b> để đọc đúng đoạn truyện của cảnh — biết
        ai đang ở đó, chuyện gì đang xảy ra, tiếng gì phải nghe được.</li>
    <li>Nhìn <b>ảnh</b> bên cạnh để chắc đúng ngữ cảnh anh cần.</li>
    <li>Copy <b>prompt</b> và dán vào công cụ tạo âm thanh của anh.</li>
    <li>Tải file về máy. <b>Dài bao nhiêu cũng được</b> — 2 phút, 5 phút, không sao.</li>
    <li>Quay lại đây, chạm ô <b>chọn file</b> dưới đúng cảnh, chọn file tiếng rồi bấm
        <b>📤 Gửi file này</b>. Trang tự đưa file lên — không cần mở Issue, không cần đặt tên.</li>
    <li>Bot tự cắt theo <b>độ dài ghi trên cảnh</b>, chuyển mp3, cân âm lượng, rồi ghép vào game.</li>
    <li><b>Gửi được cả video.</b> Chọn video (mp4, mov, webm…); trang tự trích tiếng
    rồi chỉ gửi đoạn mp3. Video gốc không lên kho. Video dưới <b>5 MB</b>
    (giải mã trên điện thoại); lớn hơn thì cắt bớt trước.</li>
  </ol>

  <div class="card" style="background:#0e1726;margin:10px 0 0;padding:12px">
    <p style="margin:0;font-size:12.5px"><b>Về độ dài:</b> mỗi cảnh ghi rõ
    <b>dài bao nhiêu giây</b> ngay dưới tên cảnh — cảnh bối cảnh 10 giây, cảnh có thoại
    3–6 giây, có cảnh chỉ 2 giây. Anh gửi file dài bao nhiêu cũng được, hệ thống tự lấy
    đoạn đầu dài đúng bằng số đó. <b>Tiếng không lặp lại</b> — phát một lần rồi thôi.</p>
  </div>

  <p class="muted" style="margin:10px 0 0">
    Định dạng nhận: <code>mp3</code>, <code>wav</code>, <code>m4a</code>, <code>ogg</code>,
    <code>flac</code>, hoặc video <code>mp4</code>/<code>mov</code>/<code>webm</code>.
    File gửi tới <b>25 MB</b>; lớn hơn thì nén bớt trước. Sau khi
    gửi, bot tự cắt theo độ dài của cảnh, chuyển về mp3 96 kbps và cân âm lượng về −18 LUFS.
  </p>
</div>

<div class="ket-noi">
  <p class="mota" style="margin-bottom:6px"><b>🔑 Kết nối GitHub (bắt buộc để gửi)</b> —
  dán token một lần, dùng chung cho cả Xưởng ảnh, Xưởng âm thanh và Xưởng video trên
  cùng tên miền này. Quyền cần: <b>Contents = Read and write</b>. Token chỉ lưu
  trong trình duyệt này (<code>localStorage</code>), không gửi đi đâu ngoài GitHub.</p>
  <input id="gh-token" type="password" autocomplete="off" spellcheck="false"
         placeholder="github_pat_… hoặc ghp_… (quyền: Contents = Read and write)">
  <div class="row">
    <button type="button" onclick="ghLuuToken()">💾 Lưu &amp; kiểm tra</button>
    <button type="button" class="phu" onclick="ghQuenToken()">🗑️ Quên token</button>
    <a class="dl" style="text-decoration:none;padding:7px 12px;border:1px solid var(--line);border-radius:8px"
       target="_blank"
       href="https://github.com/settings/personal-access-tokens/new?name=xuong-am&amp;description=Ti%E1%BA%BFng%20c%E1%BA%A3nh%20cho%20game&amp;contents=write">🔗 Tạo token (quyền Contents: Read and write)</a>
  </div>
  <div class="gui-tt" id="gh-tt" hidden></div>
  <p class="muted" style="font-size:12px;margin:8px 0 0">
    Chạm ô chọn file dưới mỗi cảnh rồi bấm <b>📤 Gửi file này</b>. File được đẩy lên
    một nhánh tạm; bot xử lý xong thì chỉ giữ bản mp3 cuối trong <code>docs/assets/am/</code>.
  </p>
</div>

<div class="thieu-nhanh" id="thieu-nhanh"></div>

{ds}

<footer>
  Trang này sinh tự động từ <code>game/du_lieu_am.py</code>.<br>
  Bản sinh từ nguồn cập nhật <b>{tem}</b> — nếu thấy ngày cũ hơn bản mới nhất
  thì Safari đang giữ bản trong bộ nhớ đệm, mở lại kèm <code>?v=2</code>.<br>
  Tiếng do AI tạo (OpenHands) soạn prompt; bản ghi là do anh tạo và tải lên.<br>
  Nén mp3 trong trình duyệt dùng <a href="lamejs.NOTICE.txt">lamejs</a> (LAME, LGPL-3.0).
</footer>

<div class="xem-anh" id="xem-anh" onclick="dongAnh()">
  <div class="nen"></div>
  <img id="xem-anh-img" alt="">
  <div class="chu" id="xem-anh-chu"></div>
</div>

<script src="../assets/tai-san.js"></script>
<script src="../assets/xuong-gui.js"></script>
<script src="lamejs.js"></script>
<script>
function xemAnh(fig){{
  const img = fig.querySelector('img');
  const chu = fig.querySelector('figcaption');
  const hop = document.getElementById('xem-anh');
  document.getElementById('xem-anh-img').src = img.src.replace('/nho/', '/');
  document.getElementById('xem-anh-chu').textContent = chu ? chu.textContent : '';
  hop.classList.add('mo');
}}
function dongAnh(){{
  document.getElementById('xem-anh').classList.remove('mo');
}}
document.addEventListener('keydown', e => {{ if(e.key === 'Escape') dongAnh(); }});
{js}
{THEM_JS}
</script>
<div class="nav-noi">
  <a href="#" onclick="window.scrollTo({{top:0,behavior:'smooth'}});return false" title="Lên đầu trang" aria-label="Lên đầu trang">⬆︎</a>
  <a href="#" onclick="window.scrollTo({{top:document.documentElement.scrollHeight,behavior:'smooth'}});return false" title="Xuống cuối trang" aria-label="Xuống cuối trang">⬇︎</a>
</div>
</body>
</html>
"""


if __name__ == "__main__":
    os.makedirs(os.path.dirname(RA), exist_ok=True)
    io.open(RA, "w", encoding="utf-8").write(sinh())
    print("da sinh", RA, os.path.getsize(RA), "bytes")
