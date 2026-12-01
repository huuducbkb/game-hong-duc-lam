"""Sinh sơ đồ nhánh TƯƠNG TÁC cho bản thảo (nhúng thẳng vào trang HTML).

Bản cũ (`phan_tich_nhanh` trong `export_ban_thao.py`) chỉ vẽ **điểm rẽ đầu
tiên** rồi gộp các điểm rẽ còn lại vào một dòng "hội tụ" — người đọc không thấy
cốt truyện rẽ ở đâu nữa. Hàm đó vẫn giữ cho bản Markdown (chữ thuần).

Ở đây làm ba việc:
  1. Sơ đồ toàn cảnh: mọi đoạn, mọi điểm rẽ, mọi chỗ hội tụ — xếp theo tầng.
  2. Bảng chọn đường: bấm từng lựa chọn như đang chơi, thấy cờ nhận được,
     thấy lựa chọn nào bị khoá vì thiếu cờ.
  3. Lọc bản thảo: bật một nút là chỉ còn đoạn nằm trên đường đang chọn.

Toạ độ tính từ dữ liệu, không viết tay.
"""

from __future__ import annotations

import json
import re

# Kích thước một ô trong sơ đồ (px). Đủ nhỏ để 4 nhánh vừa iPad dọc.
O_RONG = 132
O_CAO = 62
CACH_NGANG = 26
CACH_DOC = 18


def _cau_dau(ke: str, dai: int = 96) -> str:
    """Câu đầu của lời kể, cắt gọn — dùng làm nhãn ngắn trong sơ đồ."""
    t = re.sub(r"\s+", " ", (ke or "").split("\n")[0]).strip()
    t = t.replace("*", "")
    if len(t) <= dai:
        return t
    cat = t[:dai]
    if " " in cat:
        cat = cat[:cat.rfind(" ")]
    return cat + "…"


def _chu_cua_lua_chon(lc: dict, ket: str | None = None) -> str:
    """Nhãn hiện trên sơ đồ.

    Lựa chọn vào trận đánh rẽ theo KẾT QUẢ trận chứ không theo ý người chọn, nên
    phải ghi rõ "→ thắng" / "→ thua"; để trơn thì người đọc tưởng đó là hai lựa
    chọn khác nhau.
    """
    chu = lc.get("chu") or ""
    return f"{chu} → {ket}" if ket else chu


def nhan_cua_canh(d: dict, dich: str) -> str:
    """Nhãn của lối đi từ đoạn `d` tới đoạn `dich` (dùng cho dòng sơ đồ dạng chữ)."""
    for lc in d.get("lua_chon", []):
        if lc.get("den") == dich:
            return _chu_cua_lua_chon(lc)
        for khoa in ("thang", "thua"):
            if (lc.get("tran_dau") or {}).get(khoa) == dich:
                return _chu_cua_lua_chon(lc, "thắng" if khoa == "thang" else "thua")
    return dich


def _lc_cua_doan(d: dict, trong: set) -> list[dict]:
    """Danh sách lối đi hiện trên ô sơ đồ (gồm cả nhánh thắng/thua của trận đánh)."""
    ra = []
    for lc in d.get("lua_chon", []):
        common = {"co": _co_cua_lua_chon(lc), "khoa": _khoa_cua_lua_chon(lc)}
        if lc.get("den") and lc["den"] in trong:
            ra.append({"chu": _chu_cua_lua_chon(lc), "den": lc["den"], **common})
        for khoa in ("thang", "thua"):
            dich = (lc.get("tran_dau") or {}).get(khoa)
            if dich and dich in trong:
                ra.append({"chu": _chu_cua_lua_chon(lc, "thắng" if khoa == "thang" else "thua"),
                           "den": dich, **common})
    return ra


def _co_cua_lua_chon(lc: dict) -> list[str]:
    return list((lc.get("hieu_ung") or {}).get("co_su_kien") or [])


def _khoa_cua_lua_chon(lc: dict) -> list[str]:
    return list((lc.get("dieu_kien") or {}).get("co_su_kien") or [])


def _co_canh(a: str, b: str, theo: dict) -> list[str]:
    for lc in theo[a].get("lua_chon", []):
        dich = [lc.get("den")] + [(lc.get("tran_dau") or {}).get(k) for k in ("thang", "thua")]
        if b in dich:
            return _co_cua_lua_chon(lc)


def dich_cua(theo: dict, i: str) -> list[str]:
    """Mọi đoạn đi tới được từ đoạn `i`.

    Lựa chọn thường đi tới `den`. Lựa chọn vào trận đánh KHÔNG có `den` mà rẽ theo
    kết quả trận (`tran_dau.thang` / `tran_dau.thua`) — bỏ sót vế này thì sơ đồ
    mất 4 đoạn kết trận của chương 2.
    """
    ra = []
    for lc in theo[i].get("lua_chon", []):
        if lc.get("den"):
            ra.append(lc["den"])
        for khoa in ("thang", "thua"):
            if (lc.get("tran_dau") or {}).get(khoa):
                ra.append(lc["tran_dau"][khoa])
    return ra


def tai_du_lieu(ch: dict, doan_dau: str) -> dict:
    """Gom mọi thứ trang cần, dạng JSON gọn. Toạ độ tính luôn ở đây."""
    theo = {d["id"]: d for d in ch["doan"]}
    if doan_dau not in theo:
        return {"nut": [], "canh": [], "dau": None, "rong": 0, "cao": 0}

    # Chỉ giữ đoạn đi được từ đoạn đầu của nhánh này.
    trong, cho = set(), [doan_dau]
    while cho:
        i = cho.pop()
        if i in trong or i not in theo:
            continue
        trong.add(i)
        for dich in dich_cua(theo, i):
            cho.append(dich)

    thu_tu = [d["id"] for d in ch["doan"] if d["id"] in trong]
    canh = [(i, j) for i in thu_tu for j in dich_cua(theo, i) if j in trong]

    # Tầng = đường dài nhất từ gốc, để mũi tên không bao giờ đi ngược lên.
    sau: dict[str, int] = {}

    def _sau(i: str, dang: set) -> int:
        if i in sau:
            return sau[i]
        if i in dang:
            return 0
        dang.add(i)
        con = [j for j in dich_cua(theo, i) if j in trong]
        sau[i] = 0 if not con else 1 + max(_sau(j, dang) for j in con)
        dang.discard(i)
        return sau[i]

    for i in thu_tu:
        _sau(i, set())
    sau_max = max(sau.values()) if sau else 0
    tang = {i: sau_max - sau[i] for i in thu_tu}

    # Hàng: con nằm cùng hàng với cha khi còn trống → đường thẳng, dễ nhìn.
    cha: dict[str, list[str]] = {i: [] for i in thu_tu}
    for a, b in canh:
        cha[b].append(a)
    hang: dict[str, int] = {}
    da_dung: dict[int, set] = {}
    for i in sorted(thu_tu, key=lambda x: (tang[x], thu_tu.index(x))):
        t = tang[i]
        dung = da_dung.setdefault(t, set())
        chon = next((hang[p] for p in cha[i] if p in hang and hang[p] not in dung), None)
        if chon is None:
            chon = 0
            while chon in dung:
                chon += 1
        hang[i] = chon
        dung.add(chon)

    nut = []
    for so, i in enumerate(thu_tu, 1):
        d = theo[i]
        nut.append({
            "id": i,
            "so": so,
            "ten": d.get("boi_canh") or i,
            "hoi": d.get("hoi") or "",
            "tat": _cau_dau(d.get("ke") or ""),
            "x": hang[i] * (O_RONG + CACH_NGANG),
            "y": tang[i] * (O_CAO + CACH_DOC),
            "lc": _lc_cua_doan(d, trong),
            "het": bool(d.get("ket_thuc")),
            "tu_luyen": bool(d.get("mo_tu_luyen")),
        })

    return {
        "nut": nut,
        "canh": [{"tu": a, "den": b} for a, b in canh],
        "dau": doan_dau,
        "rong": (max(hang.values()) + 1) * (O_RONG + CACH_NGANG) - CACH_NGANG if hang else 0,
        "cao": (max(tang.values()) + 1) * (O_CAO + CACH_DOC) - CACH_DOC if tang else 0,
    }


# --------------------------------------------------------------- phần HTML

CSS_SD = """
.sd{margin:18px 0 26px;padding:14px;background:rgba(255,253,246,.72);
  border:1px solid rgba(40,34,26,.15);border-radius:12px}
.sd-dau h4{margin:0 0 6px;font-size:14px;letter-spacing:1.2px;color:#a8352a;
  text-transform:uppercase}
.sd-phu{margin:0 0 10px;font-size:13px;color:#6d6454;line-height:1.55}
.sd-congcu{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:8px}
.sd-congcu button{font-family:inherit;font-size:12.5px;padding:5px 10px;border-radius:7px;
  border:1px solid rgba(168,53,42,.3);background:rgba(168,53,42,.08);color:#a8352a;
  cursor:pointer;font-weight:600}
.sd-congcu button:active{background:rgba(168,53,42,.2)}
.sd-loc{font-size:12.5px;color:#3a342b;display:flex;gap:5px;align-items:center;
  margin-left:auto;background:rgba(40,34,26,.05);padding:5px 9px;border-radius:7px}
.sd-dem{font-size:12px;color:#6d6454;width:100%}
.sd-khung{overflow:auto;max-height:460px;border:1px solid rgba(40,34,26,.12);
  border-radius:9px;background:rgba(255,255,255,.5);-webkit-overflow-scrolling:touch}
.sd-ve{transform-origin:0 0}
.sd-ve svg{display:block;transform-origin:0 0}
.sd-o{cursor:pointer}
.sd-o rect{fill:#fffdf6;stroke:rgba(40,34,26,.28);stroke-width:1.2}
.sd-o:hover rect{stroke:#a8352a;stroke-width:2}
.sd-o.di rect{fill:#fdf0ec;stroke:#a8352a;stroke-width:2.4}
.sd-o.dang rect{fill:#a8352a;stroke:#5c1a14}
.sd-o text{font-family:"Noto Serif",serif;font-size:10.5px;fill:#3a342b;
  pointer-events:none}
.sd-o .s-so{font-size:9.5px;font-weight:700;fill:#a8352a;
  font-family:ui-monospace,Menlo,monospace}
.sd-o.dang .s-so,.sd-o.dang text{fill:#fff8ef}
.sd-o .s-het{font-size:9.5px;fill:#7a6a52}
.sd-c{fill:none;stroke:rgba(40,34,26,.26);stroke-width:1.3}
.sd-c.di{stroke:#a8352a;stroke-width:2.6}
.sd-duong{margin-top:10px;padding-top:10px;border-top:1px dashed rgba(40,34,26,.18)}
.sd-nhan{font-size:11.5px;letter-spacing:1.2px;text-transform:uppercase;
  color:#a8352a;font-weight:700;margin-bottom:7px}
.sd-vet{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:9px}
.sd-vet button{font-family:inherit;font-size:11.5px;padding:3px 8px;border-radius:99px;
  border:1px solid rgba(168,53,42,.3);background:rgba(168,53,42,.1);color:#7c2a20;
  cursor:pointer}
.sd-chon{display:flex;flex-direction:column;gap:6px}
.sd-chon button{font-family:inherit;font-size:13.5px;text-align:left;padding:10px 12px;
  border-radius:9px;border:1px solid rgba(40,34,26,.16);background:#fffdf6;
  color:#1b1915;cursor:pointer;line-height:1.45}
.sd-chon button:active{background:rgba(168,53,42,.1)}
.sd-chon button.khoa{opacity:.55;cursor:not-allowed;border-style:dashed}
.sd-chon .nhan-co{display:inline-block;font-size:10.5px;font-weight:700;
  color:#fff;background:#3f7d4e;border-radius:99px;padding:1px 7px;margin-left:6px;
  vertical-align:1px}
.sd-chon .nhan-khoa{display:inline-block;font-size:10.5px;color:#8a5a12;
  background:rgba(200,150,40,.18);border-radius:99px;padding:1px 7px;margin-left:6px}
.sd-chon .sd-het{text-align:center;color:#a8352a;letter-spacing:3px;font-size:13px;
  padding:10px;font-weight:600}
.sd-co{display:flex;flex-wrap:wrap;gap:5px;margin-top:9px}
.sd-co span{font-size:11px;font-family:ui-monospace,Menlo,monospace;
  background:rgba(63,125,78,.14);color:#2f6b45;border:1px solid rgba(63,125,78,.3);
  border-radius:99px;padding:2px 8px}
.doan-an{display:none !important}
.doan-nhay{animation:sd-nhay 1.6s ease}
@keyframes sd-nhay{0%,100%{background:transparent}30%{background:rgba(168,53,42,.12)}}
"""

JS_SD = """
(function(){
  var D = JSON.parse(document.getElementById('sd-data').textContent);
  var theo = {}, thuTu = [];
  D.nut.forEach(function(n){ theo[n.id] = n; thuTu.push(n.id); });
  if (!D.dau) return;

  var svg = document.getElementById('sd-svg');
  var ve = document.getElementById('sd-ve');
  var NS = 'http://www.w3.org/2000/svg';
  var R = __RONG__, C = __CAO__;
  var duong = [D.dau];
  var thuPhong = 1;

  function el(t, a){
    var e = document.createElementNS(NS, t);
    for (var k in a) e.setAttribute(k, a[k]);
    return e;
  }

  function veSoDo(){
    svg.setAttribute('width', D.rong + 4);
    svg.setAttribute('height', D.cao + 4);
    svg.innerHTML = '';
    D.canh.forEach(function(c){
      var a = theo[c.tu], b = theo[c.den];
      if (!a || !b) return;
      var x1 = a.x + R/2, y1 = a.y + C, x2 = b.x + R/2, y2 = b.y;
      var giua = Math.max(14, (y2 - y1)/2);
      svg.appendChild(el('path', {
        d: 'M' + x1 + ',' + y1 + ' C' + x1 + ',' + (y1+giua) + ' ' +
           x2 + ',' + (y2-giua) + ' ' + x2 + ',' + y2,
        'class': 'sd-c', 'data-tu': c.tu, 'data-den': c.den
      }));
    });
    D.nut.forEach(function(n){
      var g = el('g', {'class': 'sd-o', 'data-id': n.id});
      g.appendChild(el('rect', {x: n.x, y: n.y, width: R, height: C}));
      var t1 = el('text', {x: n.x + 7, y: n.y + 13, 'class': 's-so'});
      t1.textContent = n.so + (n.het ? ' · HẾT' : '');
      g.appendChild(t1);
      var ten = n.ten.length > 26 ? n.ten.slice(0, 25) + '…' : n.ten;
      var t2 = el('text', {x: n.x + 7, y: n.y + 27});
      t2.textContent = ten;
      g.appendChild(t2);
      var t3 = el('text', {x: n.x + 7, y: n.y + 41, 'class': 's-het'});
      t3.textContent = n.lc.length ? (n.lc.length + ' lựa chọn')
                                   : (n.het ? 'kết chương' : 'hết nhánh');
      g.appendChild(t3);
      var t4 = el('text', {x: n.x + 7, y: n.y + 53, 'class': 's-het'});
      t4.textContent = n.id;
      g.appendChild(t4);
      g.addEventListener('click', function(){ nhayToi(n.id); });
      svg.appendChild(g);
    });
    toSang();
  }

  function toSang(){
    var tren = {}, canhDi = {};
    duong.forEach(function(id){ tren[id] = 1; });
    for (var i = 0; i + 1 < duong.length; i++) canhDi[duong[i] + '>' + duong[i+1]] = 1;
    Array.prototype.forEach.call(svg.querySelectorAll('.sd-c'), function(p){
      var k = p.getAttribute('data-tu') + '>' + p.getAttribute('data-den');
      p.setAttribute('class', 'sd-c' + (canhDi[k] ? ' di' : ''));
    });
    Array.prototype.forEach.call(svg.querySelectorAll('.sd-o'), function(g){
      var id = g.getAttribute('data-id');
      var lop = 'sd-o';
      if (tren[id]) lop += ' di';
      if (id === duong[duong.length - 1]) lop += ' dang';
      g.setAttribute('class', lop);
    });
  }

  function coDangCo(){
    var co = {};
    for (var i = 0; i + 1 < duong.length; i++){
      var a = theo[duong[i]];
      (a.lc || []).forEach(function(lc){
        if (lc.den === duong[i+1]) (lc.co || []).forEach(function(c){ co[c] = 1; });
      });
    }
    return co;
  }

  function veDuong(){
    var cuoi = theo[duong[duong.length - 1]];
    var vet = document.getElementById('sd-vet');
    vet.innerHTML = '';
    duong.forEach(function(id, i){
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = (i + 1) + '. ' + (theo[id] ? theo[id].ten : id);
      b.title = 'Cắt về bước này';
      b.addEventListener('click', function(){ duong = duong.slice(0, i + 1); capNhat(); });
      vet.appendChild(b);
    });
    document.getElementById('sd-buoc').textContent =
      '(bước ' + duong.length + ' · ' + cuoi.id + ')';

    var co = coDangCo();
    var chon = document.getElementById('sd-chon');
    chon.innerHTML = '';
    if (!cuoi.lc.length){
      var h = document.createElement('div');
      h.className = 'sd-het';
      h.textContent = cuoi.het ? '— HẾT CHƯƠNG —' : '— HẾT NHÁNH —';
      chon.appendChild(h);
    }
    cuoi.lc.forEach(function(lc){
      var thieu = (lc.khoa || []).filter(function(k){ return !co[k]; });
      var b = document.createElement('button');
      b.type = 'button';
      var ten = document.createElement('span');
      ten.textContent = lc.chu;
      b.appendChild(ten);
      (lc.co || []).forEach(function(c){
        var s = document.createElement('span');
        s.className = 'nhan-co';
        s.textContent = '✦ ' + c;
        b.appendChild(s);
      });
      if (thieu.length){
        b.className = 'khoa';
        var s2 = document.createElement('span');
        s2.className = 'nhan-khoa';
        s2.textContent = '🔒 cần cờ: ' + thieu.join(', ');
        b.appendChild(s2);
      } else {
        b.addEventListener('click', function(){ duong.push(lc.den); capNhat(); });
      }
      chon.appendChild(b);
    });

    var hop = document.getElementById('sd-co');
    hop.innerHTML = '';
    Object.keys(co).forEach(function(c){
      var s = document.createElement('span');
      s.textContent = c;
      hop.appendChild(s);
    });
  }

  function locBai(){
    var bat = document.getElementById('sd-loc-bai').checked;
    var tren = {}, tong = 0, hien = 0;
    duong.forEach(function(id){ tren[id] = 1; });
    Array.prototype.forEach.call(document.querySelectorAll('.doan'), function(s){
      tong++;
      var an = bat && !tren[s.getAttribute('data-id')];
      s.classList.toggle('doan-an', an);
      if (!an) hien++;
    });
    var dem = document.getElementById('sd-dem');
    dem.textContent = D.nut.length + ' đoạn · ' + D.canh.length + ' nhánh nối · ' +
      D.nut.filter(function(n){ return n.lc.length > 1; }).length + ' điểm rẽ' +
      (bat ? ' · đang hiện ' + hien + '/' + tong + ' đoạn' : '');
  }

  function capNhat(){
    toSang();
    veDuong();
    locBai();
    try { history.replaceState(null, '', '#duong=' + duong.join(',')); } catch (e) {}
  }

  function nhayToi(id){
    var d = document.getElementById('doan-' + id);
    if (!d) return;
    document.getElementById('sd-loc-bai').checked = false;
    locBai();
    d.scrollIntoView({behavior: 'smooth', block: 'start'});
    d.classList.remove('doan-nhay');
    void d.offsetWidth;
    d.classList.add('doan-nhay');
  }

  function datPhong(p){
    thuPhong = Math.min(1.6, Math.max(0.35, p));
    ve.style.width = (D.rong * thuPhong) + 'px';
    ve.style.height = (D.cao * thuPhong) + 'px';
    svg.style.transform = 'scale(' + thuPhong + ')';
  }

  function vuaKhung(){
    var k = document.getElementById('sd-khung');
    datPhong(Math.min(1, (k.clientWidth - 14) / D.rong));
  }

  Array.prototype.forEach.call(
    document.querySelectorAll('.sd-congcu button'), function(b){
      b.addEventListener('click', function(){
        var v = b.getAttribute('data-sd');
        if (v === 'thu') datPhong(thuPhong - 0.15);
        else if (v === 'phong') datPhong(thuPhong + 0.15);
        else if (v === 'vua') vuaKhung();
        else if (v === 'dau'){ duong = [D.dau]; capNhat(); }
      });
    });
  document.getElementById('sd-loc-bai').addEventListener('change', locBai);

  var m = /#duong=([^&]+)/.exec(location.hash);
  if (m){
    var ds = m[1].split(',').filter(function(x){ return theo[x]; });
    if (ds.length && ds[0] === D.dau){
      var hop = [ds[0]];
      for (var i = 1; i < ds.length; i++){
        var a = theo[hop[hop.length - 1]];
        if (!(a.lc || []).some(function(l){ return l.den === ds[i]; })) break;
        hop.push(ds[i]);
      }
      duong = hop;
    }
  }

  veSoDo();
  veDuong();
  locBai();
  vuaKhung();
})();
"""


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def so_do_html(dl: dict, ten_nhanh: str) -> str:
    """Khối HTML tự chứa: khung sơ đồ + bảng chọn đường + JS + CSS."""
    if not dl.get("nut"):
        return ""
    du_lieu = json.dumps(dl, ensure_ascii=False).replace("</", "<\\/")
    js = JS_SD.replace("__RONG__", str(O_RONG)).replace("__CAO__", str(O_CAO))
    return (
        '<div class="sd" id="sd-goc">'
        '<div class="sd-dau">'
        f'<h4>Sơ đồ nhánh — {_esc(ten_nhanh)}</h4>'
        '<p class="sd-phu">Bấm một ô để nhảy tới đoạn đó. Bấm lựa chọn ở khung '
        '<b>Đường đang đi</b> để đi theo nhánh như đang chơi — sơ đồ tô đỏ đường '
        'vừa chọn, cờ nhận được hiện thành nhãn.</p>'
        '</div>'
        '<div class="sd-congcu">'
        '<button type="button" data-sd="thu">−</button>'
        '<button type="button" data-sd="phong">+</button>'
        '<button type="button" data-sd="vua">Vừa khung</button>'
        '<button type="button" data-sd="dau">Về bước đầu</button>'
        '<label class="sd-loc"><input type="checkbox" id="sd-loc-bai">'
        ' Chỉ hiện đoạn trên đường này</label>'
        '<span class="sd-dem" id="sd-dem"></span>'
        '</div>'
        '<div class="sd-khung" id="sd-khung">'
        '<div class="sd-ve" id="sd-ve"><svg id="sd-svg"></svg></div>'
        '</div>'
        '<div class="sd-duong">'
        '<div class="sd-nhan">Đường đang đi <span id="sd-buoc"></span></div>'
        '<div class="sd-vet" id="sd-vet"></div>'
        '<div class="sd-chon" id="sd-chon"></div>'
        '<div class="sd-co" id="sd-co"></div>'
        '</div>'
        '</div>'
        f'<script type="application/json" id="sd-data">{du_lieu}</script>'
        f'<script>{js}</script>'
    )


# ------------------------------------------------------- sơ đồ chữ (Markdown)

def so_do_chu(dl: dict) -> list[str]:
    """Bảng điểm rẽ + bảng hội tụ cho bản Markdown.

    Cây thụt lề sâu 27 tầng thì trên iPad không đọc nổi, nên bản chữ dùng hai
    bảng: mọi điểm rẽ (kèm cờ và khoá) và mọi chỗ các đường nhập lại. Đủ thông
    tin để lần theo cốt truyện bằng mắt, không cần cuộn ngang.
    """
    if not dl.get("nut"):
        return []
    theo = {n["id"]: n for n in dl["nut"]}
    cha: dict[str, list[str]] = {i: [] for i in theo}
    for c in dl["canh"]:
        cha[c["den"]].append(c["tu"])

    dong = ["**Điểm rẽ** — mỗi dòng là một chỗ cốt truyện tách ra.", "",
            "| # | Tại đoạn | Chọn | Đi tới | Cờ nhận | Khoá |",
            "|---|---|---|---|---|---|"]
    so = 0
    for n in dl["nut"]:
        if len(n["lc"]) < 2:
            continue
        so += 1
        for k, lc in enumerate(n["lc"]):
            ma = chr(0x2460 + k)
            dong.append(
                f"| {so if k == 0 else ''} "
                f"| {f'{n['id']} · {n['ten']}' if k == 0 else ''} "
                f"| {ma} {lc['chu'].replace('|', '/')} "
                f"| `{lc['den']}` "
                f"| {', '.join(lc['co']) or '—'} "
                f"| {', '.join(lc['khoa']) or '—'} |")
    dong.append("")

    nhap = [(i, v) for i, v in cha.items() if len(v) > 1]
    if nhap:
        dong += ["**Chỗ các đường nhập lại** — từ đây mọi đường đi chung.", "",
                 "| Đoạn | Các đường cùng dẫn tới |", "|---|---|"]
        for i, v in nhap:
            dong.append(f"| `{i}` · {theo[i]['ten']} | "
                        + ", ".join(f"`{x}`" for x in v) + " |")
        dong.append("")

    cuoi = [n for n in dl["nut"] if not n["lc"]]
    if cuoi:
        dong.append("**Đoạn kết:** " + ", ".join(f"`{n['id']}`" for n in cuoi) + ".")
        dong.append("")
    return dong
