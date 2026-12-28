#!/usr/bin/env python3
"""Dựng Xưởng ảnh TĨNH cho GitHub Pages: docs/xuong/index.html.

Xưởng tĩnh có: prompt từng ảnh + nút copy + tải .txt, bố cục theo từng chương,
trạng thái ảnh đã có / còn thiếu, hướng dẫn gửi ảnh qua Issue, thư viện ảnh mẫu.

Chạy: python3 tools/xuong/build_xuong.py
Tự chạy lại trong GitHub Action sau mỗi lần nhận ảnh để cập nhật trạng thái.
"""

from __future__ import annotations

import html as H
import json
import os
import sys
import urllib.parse

import sys as _sys, pathlib as _pathlib
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent.parent.parent / "game"))
from tai_san import co_gi, duong as duong_tai_san  # gốc tài nguyên nặng

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

import tools_server as TS  # noqa: E402

REPO = "huuducbkb/game-hong-duc-lam"
OUT = os.path.join(ROOT, "docs", "xuong", "index.html")
TXT_DIR = os.path.join(ROOT, "docs", "xuong", "txt")
ten_sach = TS.ten_sach

# Tên tệp gộp prompt, để dán một lần vào chat AI thay vì copy từng ảnh.
TEN_TXT_GOP = {
    "c1-mon-phai": "c1-nguyen-van-tung-anh.txt",
    "c2-tieu-hoi": "c2-nguyen-van-tung-anh.txt",
}


def co_anh(a: dict) -> bool:
    return co_gi("scene/" + a["file"]) or co_gi("ui/" + a["file"])


def _the_anh(a: dict) -> str:
    co = co_anh(a)
    doan = TS.doan_cua(a["key"])
    noi = ", ".join(doan) if doan else "—"
    nhan = ("<span class='badge chac'>✅ đã có</span>" if co
            else "<span class='badge thieu'>⬜ còn thiếu</span>")
    so = TS.so_hien_thi().get(a["key"], "?")
    gop = H.escape(TS.prompt_gui_ai(a))
    sid = "p-" + a["key"].replace("_", "-")
    tid = sid + "-t"
    k = a["key"]
    return f"""
<article class="asset{' done' if co else ''}" id="{sid}">
  <header>
    <span class="so">{so}</span>
    <b>{H.escape(ten_sach(a))}</b>
    {nhan}
    <span class="ratio">{H.escape(a['ratio'])}</span>
  </header>
  <div class="meta">
    <div><span class="k">mã</span> <code>{a['key']}</code></div>
    <div><span class="k">dùng ở</span> {H.escape(noi)}</div>
    <div><span class="k">lưu là</span> <code>{a['file']}</code></div>
  </div>
  <textarea readonly rows="5" id="{tid}">{gop}</textarea>
  <div class="row">
    <button class="cp" onclick="cpText('{tid}', this)">📋 Copy prompt ảnh</button>
    <button class="dl" onclick="taiTxt('{tid}', '{k}.txt')">⬇️ .txt</button>
  </div>
  <div class="gui-o" data-key="{k}" data-file="{a['file']}">
    <label class="gui-dan" for="f-{sid}">
      <input class="gui-file" type="file" id="f-{sid}" accept="image/*"
             data-key="{k}" data-file="{a['file']}">
      <span class="gui-nhac">📤 Chạm để chọn ảnh — tự nén và gửi</span>
    </label>
    <div class="gui-hang">
      <button class="gui-kt" type="button"
              title="Xem ảnh đã vào game chưa — không cần tải lại trang">🔄 Kiểm tra</button>
    </div>
    <div class="gui-tt" hidden></div>
    <img class="gui-game" alt="" hidden>
  </div>
</article>"""


def _the_nhom(nhom: dict) -> str:
    """Một nhóm cảnh: prompt gộp cả nhóm + từng ảnh trong nhóm."""
    theo_key = {a["key"]: a for a in TS.ASSETS}
    ds = [theo_key[k] for k in nhom["keys"] if k in theo_key]
    if not ds:
        return ""
    so_map = TS.so_hien_thi()
    con = sum(1 for a in ds if not co_anh(a))
    sid = "g-" + nhom["ma"]
    tid = sid + "-t"
    if nhom.get("mau"):
        ten_mau = ", ".join(TS.ANH_MAU_TEN.get(k, k) for k in nhom["mau"])
        nhac = f'<b>Đính kèm:</b> <span class="mau">{H.escape(ten_mau)}</span>'
    else:
        nhac = '<b>Đính kèm:</b> <span class="muted">không cần</span>'
    nhan_so = " · ".join(so_map.get(a["key"], "?") for a in ds)
    gop = H.escape(TS.build_gop_prompt_canh(nhom))
    nut_nhom = ("" if len(ds) < 2 else
                f'<label class="gui nhom-gui" for="f-nhom-{nhom["ma"]}"'
                f' style="display:inline-block;cursor:pointer;position:relative">'
                f'<input class="gui-file" type="file" multiple id="f-nhom-{nhom["ma"]}"'
                f' data-nhom="{nhom["ma"]}" data-keys="{",".join(nhom["keys"])}"'
                f' accept="image/*">'
                f'📤 Gửi ảnh cho CẢ NHÓM này ({len(ds)} ảnh)</label>')
    the_anh = "\n".join(_the_anh(a) for a in ds)
    return f"""
<section class="nhom" id="{sid}">
  <h3>{H.escape(nhom['ten'])}
    <span class="dem">{len(ds) - con}/{len(ds)} đã có</span></h3>
  <p class="mota">{H.escape(nhom['mota'])} <span class="so-ds">({nhan_so})</span></p>
  <div class="use">{nhac}</div>
  {nut_nhom}
  <details class="gop" open>
    <summary>🎬 Prompt vẽ CẢ NHÓM ({len(ds)} ảnh) — dán 1 lần, AI vẽ lần lượt</summary>
    <textarea readonly rows="9" id="{tid}">{gop}</textarea>
    <div class="row">
      <button class="cp" onclick="cpText('{tid}', this)">📋 Copy prompt cả nhóm</button>
      <button class="dl" onclick="taiTxt('{tid}', '{nhom['ma']}.txt')">⬇️ .txt</button>
    </div>
  </details>
  <div class="ds-anh">{the_anh}</div>
</section>"""


def _chia_lo(ds: list, moi_lo: int = 3) -> list:
    return [ds[i:i + moi_lo] for i in range(0, len(ds), moi_lo)]


def _the_lo(ds: list, phan: dict, mau: list) -> str:
    """Các lô tối đa 3 ảnh, mỗi lô một prompt gộp + nút copy riêng."""
    if len(ds) < 2:
        return ""
    lo = _chia_lo(ds)
    than = []
    for i, nhom in enumerate(lo, 1):
        tid = f"lo-{phan['ma']}-{i}"
        dau = (i - 1) * 3 + 1
        cuoi = dau + len(nhom) - 1
        prompt = TS.build_gop_prompt_lo(
            nhom, f'phần {phan["ten"]} — lô {i} ({len(nhom)} ảnh)', mau=mau)
        than.append(f"""
    <details class="lo">
      <summary>Lô {i} (ảnh {dau}–{cuoi}) — {len(nhom)} ảnh</summary>
      <textarea readonly rows="7" id="{tid}">{H.escape(prompt)}</textarea>
      <div class="row">
        <button class="cp" onclick="cpText('{tid}', this)">📋 Copy lô 3 ảnh</button>
        <button class="dl" onclick="taiTxt('{tid}', '{tid}.txt')">⬇️ .txt</button>
      </div>
    </details>""")
    return f"""
  <details class="gop-lo">
    <summary>📦 Prompt theo lô 3 ảnh — {len(lo)} lô (tối ưu Boba AI)</summary>
    <div class="lo-list">{''.join(than)}</div>
  </details>"""


def _the_phan(phan: dict) -> str:
    ds_nhom = [n for n in TS.NHOM_CANH if n["phan"] == phan["ma"]]
    theo_key = {a["key"]: a for a in TS.ASSETS}
    keys = [k for n in ds_nhom for k in n["keys"]]
    ds_all = [theo_key[k] for k in keys if k in theo_key]
    mau = []
    for n in ds_nhom:
        for k in n.get("mau") or []:
            if k not in mau:
                mau.append(k)
    tong = sum(len(n["keys"]) for n in ds_nhom)
    con = sum(1 for n in ds_nhom for k in n["keys"]
              if not co_anh(next(a for a in TS.ASSETS if a["key"] == k)))
    pid = "phan-" + phan["ma"]
    tid = pid + "-t"
    gop = H.escape(TS.build_gop_prompt_phan(phan["ma"]))
    lo_html = _the_lo(ds_all, phan, mau)
    than = "\n".join(_the_nhom(n) for n in ds_nhom)
    if not than.strip():
        return f"""
<section class="phan" id="{pid}">
  <h2>{phan['icon']} {H.escape(phan['ten'])}
    <span class="dem">đang viết lại</span></h2>
  <p class="mota">Phần này đang được viết lại. Bộ cảnh cũ đã lưu trữ; chưa có cảnh mới để vẽ.</p>
</section>"""
    return f"""
<section class="phan" id="{pid}">
  <h2>{phan['icon']} {H.escape(phan['ten'])}
    <span class="dem">{tong - con}/{tong} đã có</span></h2>
  <p class="mota">{H.escape(phan['mota'])}</p>
  <details class="gop-phan">
    <summary>📦 Prompt vẽ TOÀN BỘ phần này ({tong} ảnh) — dán 1 lần cho cả phần</summary>
    <textarea readonly rows="10" id="{tid}">{gop}</textarea>
    <div class="row">
      <button class="cp" onclick="cpText('{tid}', this)">📋 Copy prompt toàn phần</button>
      <button class="dl" onclick="taiTxt('{tid}', '{phan['ma']}.txt')">⬇️ .txt</button>
    </div>
  </details>
  {lo_html}
  {than}
</section>"""


def _the_mau(a: dict) -> str:
    """Một ảnh mẫu: xem + tải + prompt vẽ lại + ô gửi ảnh mới."""
    co = co_anh(a)
    k, sid = a["key"], "mau-" + a["key"]
    ten = TS.ANH_MAU_TEN.get(a["key"], ten_sach(a))
    duong = duong_tai_san("scene/" + a["file"])
    anh = (f'<img class="mau-anh" src="{duong}" alt="{H.escape(ten)}" loading="lazy">'
           if co else '<div class="mau-anh thieu-anh">chưa có ảnh</div>')
    return f"""
<article class="mau-the{' thieu' if not co else ''}">
  {anh}
  <div class="mau-than">
    <b>{H.escape(ten)}</b> <span class="muted">{a['file']}</span>
    <a class="dl" href="{duong}" download="{a['file']}">⬇️ Tải ảnh</a>
    <details class="gop">
      <summary>📋 Prompt vẽ lại ảnh mẫu này</summary>
      <textarea readonly rows="7" id="m-{k}" onclick="this.select()">{H.escape(a['prompt'])}</textarea>
      <div class="row">
        <button class="cp" onclick="cpText('m-{k}', this)">📋 Copy prompt</button>
        <button class="dl" onclick="taiTxt('m-{k}', '{k}.txt')">⬇️ .txt</button>
      </div>
    </details>
    <div class="gui-o" data-key="{k}" data-file="{a['file']}">
      <label class="gui-dan" for="f-{sid}">
        <input class="gui-file" type="file" id="f-{sid}" accept="image/*"
               data-key="{k}" data-file="{a['file']}">
        <span class="gui-nhac">📤 Gửi ảnh mẫu mới — tự nén và gửi</span>
      </label>
      <div class="gui-hang">
        <button class="gui-kt" type="button">🔄 Kiểm tra</button>
      </div>
      <div class="gui-tt" hidden></div>
      <img class="gui-game" alt="" hidden>
    </div>
  </div>
</article>"""


def _thu_vien() -> str:
    ds = [a for a in TS.ASSETS if a["key"] in TS.THU_VIEN_THU_TU]
    ds.sort(key=lambda a: TS.THU_VIEN_THU_TU.index(a["key"]))
    return "\n".join(_the_mau(a) for a in ds)


def _muc_luc() -> str:
    """Mục lục nhanh: nhảy tới từng phần / nhóm cảnh."""
    dong = []
    for p in TS.XUONG_PHAN:
        ds = [n for n in TS.NHOM_CANH if n["phan"] == p["ma"]]
        con = []
        for n in ds:
            con.append(f'<a href="#g-{n["ma"]}">{H.escape(n["ten"])}</a>')
        dong.append(f"""
<div class="ml-phan">
  <a class="ml-ten" href="#phan-{p['ma']}">{p['icon']} {H.escape(p['ten'])}</a>
  <div class="ml-con">{' · '.join(con)}</div>
</div>""")
    return "\n".join(dong)


def _inbox() -> str:
    """Hộp nhận ảnh — sắp theo từng phần/nhóm cảnh, chỉ liệt kê ảnh còn thiếu."""
    khoi = []
    so_map = TS.so_hien_thi()
    for p in TS.XUONG_PHAN:
        ds = [a for a in TS.ASSETS
              if TS.phan_cua(a["key"]) == p["ma"] and not co_anh(a)]
        if not ds:
            continue
        hang = "\n".join(
            f"<tr><td>{so_map.get(a['key'],'?')}</td><td><code>{a['key']}</code></td>"
            f"<td>{H.escape(ten_sach(a))}</td>"
            f"<td class='muted'>{H.escape(', '.join(TS.doan_cua(a['key'])) or '—')}</td>"
            f"<td><a class='dl tm-nho' href='#p-{a['key'].replace('_','-')}'"
            f" title='Tới thẻ ảnh để gửi'>→ thẻ</a></td></tr>"
            for a in ds)
        khoi.append(f"""
<div class="inbox-khoi">
  <h3>{p['icon']} {H.escape(p['ten'])} <span class="dem">{len(ds)} ảnh chờ</span></h3>
  <table><thead><tr><th>#</th><th>mã</th><th>loại</th><th>dùng ở</th><th>up</th></tr></thead>
  <tbody>{hang}</tbody></table>
</div>""")
    if not khoi:
        return "<p class='ok'>🎉 Tất cả ảnh đã có — không còn gì chờ!</p>"
    return "\n".join(khoi)


def _dem_prompt(ma: str) -> int:
    """Số prompt trong bản gộp của một phần — đếm dòng đánh số "1. ", "2. "…"""
    return sum(1 for d in TS.build_gop_prompt_phan(ma).splitlines() if d[:1].isdigit() and ". " in d[:5])


def build() -> str:
    tong = len(TS.ASSETS)
    con = sum(1 for a in TS.ASSETS if not co_anh(a))
    khoi_html = "\n".join(_the_phan(p) for p in TS.XUONG_PHAN)
    return TEMPLATE.replace("__TONG__", str(tong)).replace("__CON__", str(con)) \
        .replace("__DA_CO__", str(tong - con)) \
        .replace("__P1__", str(_dem_prompt("c1-mon-phai"))) \
        .replace("__P2__", str(_dem_prompt("c2-tieu-hoi"))) \
        .replace("__MUC_LUC__", _muc_luc()).replace("__KHOI__", khoi_html) \
        .replace("__THUVIEN__", _thu_vien()).replace("__INBOX__", _inbox())


TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Xưởng ảnh — Hồng Đức Tu Tiên Lộ</title>
<style>
:root{--bg:#111a2b;--card:#182337;--ink:#e8e6df;--muted:#93a0b8;--gold:#ffd98a;
  --jade:#6fe0c0;--line:#2b3b57;--seal:#a8352a}
*{box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--bg);
  color:var(--ink);margin:0 auto;padding:18px;max-width:760px;line-height:1.55;-webkit-text-size-adjust:100%}
h1{font-size:20px;color:var(--gold);margin:6px 0 2px}
.nhom{background:transparent;border:0;padding:0;margin:26px 0}
.nhom h3{font-size:14.5px;color:#dbe4f3;margin:0 0 4px;display:flex;flex-wrap:wrap;
  gap:8px;align-items:baseline;border-left:3px solid var(--jade);padding-left:9px}
.nhom .so-ds{color:var(--muted);font-size:11.5px;font-weight:400}
.phan{margin:34px 0}
.phan>h2{font-size:18px;color:var(--gold);border-bottom:2px solid var(--line);
  padding-bottom:8px;margin-top:38px}
.phan>.mota{font-size:13px;color:var(--muted);margin:6px 0 4px}
details.gop-lo{margin:10px 0 16px;border:1px solid #31456a;border-radius:9px;
  background:#101c2e;padding:9px 11px}
details.gop-lo>summary{color:var(--jade);font-size:13px;cursor:pointer}
.lo-list{display:grid;gap:8px;margin-top:9px}
details.lo{border:1px solid #2b3d5c;border-radius:8px;background:#0d1726;padding:7px 9px}
details.lo summary{color:#dbe4f3;font-size:12.5px;cursor:pointer}
details.lo textarea{margin-top:7px}
details.gop,details.gop-phan{margin:10px 0 16px;border:1px solid var(--line);
  border-radius:10px;background:#0e1726;padding:10px 12px}
details.gop summary,details.gop-phan summary{color:var(--jade);font-size:13px;
  font-weight:600;padding:2px 0}
details.gop-phan{margin:14px 0 22px;background:#101c2e;border-color:#31456a}
.ds-anh{display:flex;flex-direction:column;gap:12px}
.muc-luc{background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:12px 14px;margin:14px 0}
.ml-phan{margin:9px 0}
.ml-ten{color:var(--gold);font-weight:600;font-size:13.5px;text-decoration:none}
.ml-con{font-size:12.5px;margin:3px 0 0 4px;line-height:1.9}
.ml-con a{color:#9fb2cf;text-decoration:none;border-bottom:1px dotted #3d5170}
.ml-con a:hover{color:var(--jade)}
.mau{color:var(--gold);font-weight:600}
.mau-the{display:flex;gap:12px;align-items:flex-start;background:#0f1728;border:1px solid var(--line);
  border-radius:12px;padding:10px;margin:10px 0}
.mau-the.thieu{border-color:#a05a2a}
.mau-anh{width:110px;height:147px;object-fit:cover;border-radius:8px;background:#0a1220;flex:0 0 auto}
.mau-anh.thieu-anh{display:flex;align-items:center;justify-content:center;color:var(--muted);
  font-size:12px;text-align:center;border:1px dashed var(--line)}
.mau-than{flex:1 1 auto;min-width:0}
.mau-than .dl{display:inline-block;margin-left:8px;font-size:12.5px}
.mau-than details.gop{margin:8px 0 0}
@media(max-width:430px){.mau-the{flex-direction:column}.mau-anh{width:100%;height:220px}}
.use{font-size:12.5px;color:var(--muted);margin:4px 0 8px}
h2{font-size:16px;color:var(--jade);margin:30px 0 6px;display:flex;flex-wrap:wrap;
  gap:8px;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:7px}
h3{font-size:14px;color:#cbd4e4;margin:16px 0 6px}
p,li,td{font-size:13.5px;color:#cbd4e4}
.muted{color:var(--muted)}
code{background:#0a1220;padding:1px 6px;border-radius:4px;color:var(--jade);font-size:12px}
a{color:var(--jade)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}
.dem{font-size:11px;color:var(--muted);background:#0a1220;padding:2px 8px;border-radius:99px}
.mota{font-size:12.5px;color:var(--muted);margin:4px 0 10px}
.asset{background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:13px;margin:12px 0;border-left:3px solid var(--jade)}
.asset.done{border-left-color:#2f8f5a;opacity:.72}
.asset header{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:14px}
.so{font-size:11px;color:#3a2600;background:var(--gold);padding:2px 7px;border-radius:99px;font-weight:700}
.ratio{font-size:11px;color:var(--muted);background:#0a1220;padding:2px 8px;border-radius:99px}
.badge{font-size:11px;padding:2px 8px;border-radius:99px}
.badge.chac{background:#12351f;color:#7fe0a8}
.badge.thieu{background:#2a150d;color:#ffb98a}
.meta{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12px;color:var(--muted);margin:8px 0}
.meta .k{color:#7f8ca3}
textarea{width:100%;font-size:12.5px;line-height:1.5;background:#0a1220;color:#dfe7f5;
  border:1px solid var(--line);border-radius:8px;padding:10px;resize:vertical;
  font-family:ui-monospace,Menlo,monospace}
button{font-family:inherit;font-size:13.5px;font-weight:600;border:0;border-radius:9px;
  padding:10px 14px;cursor:pointer}
.row{display:flex;gap:8px;margin-top:8px}
.cp{flex:1;background:linear-gradient(135deg,#f7b32b,#ffd166);color:#3a2600}
.cp.done{background:#2f8f5a;color:#eafff3}
.gui{display:block;text-align:center;margin-top:8px;background:#1d2b45;color:var(--gold);
  border:1px dashed #4a628c;border-radius:9px;padding:10px 14px;font-size:13.5px;
  font-weight:600;text-decoration:none}
.gui:hover{background:#243757;border-color:var(--gold)}
.gui.nhom-gui{margin:8px 0 4px;font-size:13px}
.gui.thu-muc{background:#2a2338;border-color:#6b5a8c;color:#d9c7ff;font-size:12.5px;
  padding:9px 12px}
.gui.thu-muc:hover{background:#352c48;border-color:#a68cf0;color:#efe6ff}
.gui.thu-muc code{font-size:11.5px;color:#c9b6ff}
.ket-noi{margin:12px 0}
/* Ô chọn/kéo ảnh bìa */
.tha-anh{display:flex;flex-direction:column;align-items:center;gap:7px;
  padding:22px 14px;border:2px dashed #33415a;border-radius:12px;
  background:#0e1726;cursor:pointer;text-align:center;
  transition:border-color .15s,background .15s}
.tha-anh:hover,.tha-anh.hot,.tha-anh:focus-visible{border-color:#3d9970;background:#101f33;outline:none}
.tha-anh input{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.tha-anh-icon{font-size:26px;line-height:1}
.tha-anh-chu{font-size:14px;color:#7fe0a8}
.tha-anh-chu small{display:block;color:#8b98ab;font-size:12px;margin-top:2px}
.thanh{margin-top:10px;height:8px;border-radius:99px;background:#0a1220;overflow:hidden}
.thanh-ruot{height:100%;width:0;border-radius:99px;
  background:linear-gradient(90deg,#3d9970,#7fe0a8);transition:width .25s}
.ket-noi input{width:100%;font-size:13px;padding:9px 10px;border-radius:8px;
  border:1px solid var(--line);background:#0a1220;color:#dfe7f5;
  font-family:ui-monospace,Menlo,monospace}
.ket-noi .row{flex-wrap:wrap}
.ket-noi button{background:#1d2b45;color:var(--gold);border:1px solid #4a628c}
.ket-noi button:hover{background:#243757}
.gui-o{margin-top:10px;border:1px solid var(--line);border-radius:10px;padding:10px;background:#0e1726}
.gui-dan{display:block;position:relative;border:2px dashed var(--line);border-radius:9px;
  text-decoration:none;color:inherit;
  padding:22px 12px;text-align:center;cursor:pointer;color:var(--muted);font-size:13.5px;
  transition:.15s;-webkit-tap-highlight-color:transparent}
.gui-dan:hover,.gui-dan.act{border-color:var(--jade);color:var(--jade)}
.gui-file{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;
  font-size:0;border:0;padding:0}
.gui-nhac,.gui-xem{pointer-events:none}
.gui-xem{max-width:100%;max-height:260px;border-radius:8px;display:block;margin:0 auto}
.gui-gui{flex:1;background:linear-gradient(135deg,#f7b32b,#ffd166);
  color:#3a2600;padding:14px;border-radius:9px;font-weight:700;border:0;cursor:pointer;
  font-size:15px;font-family:inherit}
.gui-gui:disabled{opacity:.45;cursor:not-allowed}
.gui-hang{display:flex;gap:8px;margin-top:8px}
.gui-kt{flex:0 0 auto;background:#1d2b45;color:var(--jade);border:1px solid #4a628c;
  border-radius:9px;padding:14px 13px;font-weight:600;cursor:pointer;font-size:14px;
  font-family:inherit;white-space:nowrap}
.gui-kt:hover{background:#243757;border-color:var(--jade)}
.gui-kt.dang{opacity:.6;cursor:wait}
.gui-game{max-width:100%;max-height:280px;border-radius:8px;display:block;margin:8px auto 0;
  border:1px solid #2f8f5a}
.gui-tt{margin-top:7px;font-size:12.5px}
.gui-tt .ok,.gui-tt .warn{display:block;padding:8px 10px;border-radius:8px}
.gui-tt .muted{display:block}
.nhac-cho{margin:12px 0;padding:10px 12px;border-radius:10px;background:#16233a;
  border:1px solid #2c4468;font-size:13px}
.nhac-cho .ok{display:block;color:#7fe0b0;margin:3px 0}
.nhac-cho .warn{display:block;color:#ffcf7a;margin:3px 0}
.dl.tm-nho{padding:5px 10px;font-size:12px;white-space:nowrap}
.dl{background:linear-gradient(135deg,#2f8f7a,#6fe0c0);color:#04231c;text-decoration:none;
  display:inline-block;padding:10px 14px;border-radius:9px;font-size:13.5px;font-weight:600;
  text-align:center;border:0;cursor:pointer;font-family:inherit}
.big{display:block;text-align:center;margin:10px 0;font-size:15px;padding:14px}
.ok{background:#12351f;border:1px solid #2f8f5a;padding:12px;border-radius:10px;color:#7fe0a8;font-size:13px}
.warn{background:#3a1a10;border:1px solid #a05a2a;padding:12px;border-radius:10px;color:#ffb98a;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.item{background:#0f1728;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.item.thieu{border-color:#a05a2a}
.item img{width:100%;height:150px;object-fit:cover;display:block;background:#0a1220}
.item .cap{padding:8px;font-size:12px;display:flex;flex-direction:column;gap:5px}
.inbox-khoi{margin:14px 0}
table{width:100%;border-collapse:collapse;font-size:12.5px;table-layout:fixed}
th,td{text-align:left;padding:5px 6px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
td code{overflow-wrap:anywhere}
th:nth-child(1),td:nth-child(1){width:2.4em}
th:nth-child(5),td:nth-child(5){width:3.6em}
th{color:var(--muted);font-weight:600;font-size:11.5px}
ol{padding-left:20px}
ol li{margin:5px 0}
.steps code{font-size:12px}
details{margin:14px 0}
summary{cursor:pointer;color:var(--jade);font-size:13.5px;padding:6px 0}
.nav-noi{position:fixed;right:12px;bottom:16px;display:flex;flex-direction:column;gap:8px;z-index:80}
.nav-noi a{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-size:20px;line-height:1;text-decoration:none;background:rgba(29,43,69,.92);border:1px solid #4a628c;
  color:#ffd98a;box-shadow:0 2px 10px rgba(0,0,0,.45);-webkit-tap-highlight-color:transparent}
.nav-noi a:active{background:#2b3d5c}
</style>
</head>
<body>
<a id="dau-trang"></a>

<h1>Xưởng ảnh</h1>
<div id="nhac-cho" class="nhac-cho" hidden></div>
<p class="muted">Hồng Đức Tu Tiên Lộ · đã có <b>__DA_CO__/__TONG__</b> ảnh, còn thiếu
<b>__CON__</b>. Công việc của bạn: <b>copy prompt → vẽ → chạm ô 📤 chọn ảnh</b>. Phần còn lại tự động.</p>

<h2>⚡ Cách làm — 2 bước</h2>
<div class="card">
  <ol class="steps">
    <li><b>Copy prompt</b>: bấm <b>📋 Copy</b> — có 3 mức: <b>prompt từng ảnh</b>,
        <b>prompt cả nhóm cảnh</b>, hoặc <b>prompt toàn bộ một phần</b>. Dán vào AI tạo ảnh (Gemini…).
        Nhớ chọn đúng <b>tỷ lệ</b> ghi trên thẻ.
        Muốn dán một lần cho cả phần thì tải sẵn:
        <a href="txt/c1-nguyen-van-tung-anh.txt" download>Chương 1 (__P1__ prompt)</a> ·
        <a href="txt/c2-nguyen-van-tung-anh.txt" download>Chương 2 (__P2__ prompt)</a>.</li>
    <li><b>Vẽ ảnh</b>: nếu thẻ ghi <b>đính kèm ảnh mẫu</b>, tải ảnh mẫu ở mục
        <a href="#thuvien">📚 Thư viện ảnh mẫu</a> và đính kèm để giữ mặt nhân vật.</li>
    <li><b>Gửi ảnh</b>: chạm ô <b>📤 Chạm để chọn ảnh</b> ngay dưới prompt, chọn ảnh
        trong thư viện. Trang <b>tự nén rồi tự đưa lên</b> — không cần đặt tên, không
        cần mở Issue. Bot tự ghép ảnh vào đúng đoạn rồi cập nhật game (1–2 phút).
        Nút <b>🔄 Kiểm tra</b> cho biết ảnh đã vào game chưa.</li>
  </ol>
  <p class="muted" style="font-size:12.5px">Gửi nhiều ảnh một lúc thì dùng nút
  <b>📤 Gửi ảnh cho CẢ NHÓM</b> ở đầu mỗi nhóm — chọn nhiều ảnh <b>đúng thứ tự</b>
  như danh sách mã. Không cần đổi tên ảnh, không cần gõ gì thêm.</p>

  <div class="ket-noi">
    <p class="mota" style="margin-bottom:6px"><b>🔑 Kết nối GitHub (bắt buộc để gửi)</b> —
    dán token một lần, dùng chung cho cả Xưởng ảnh, Xưởng âm thanh và Xưởng video trên
    cùng tên miền này. Quyền cần: <b>Contents = Read and write</b>.
    Token chỉ lưu trong trình duyệt này (<code>localStorage</code>), không gửi đi đâu ngoài GitHub.</p>
    <input id="gh-token" type="password" autocomplete="off" spellcheck="false"
           placeholder="github_pat_… hoặc ghp_… (quyền: Contents = Read and write)">
    <div class="row">
      <button type="button" onclick="ghLuuToken()">💾 Lưu &amp; kiểm tra</button>
      <button type="button" onclick="ghQuenToken()">🗑️ Quên token</button>
      <a class="dl" style="text-decoration:none" target="_blank"
         href="https://github.com/settings/personal-access-tokens/new?name=xuong-anh&amp;description=D%C3%A1n%20%E1%BA%A3nh%20v%C3%A0o%20X%C6%B0%E1%BB%9Fng&amp;contents=write">🔗 Tạo token (quyền Contents: Read and write)</a>
    </div>
    <div class="gui-tt" id="gh-tt" hidden></div>
  </div>

  <div class="ket-noi" style="margin-top:14px">
    <p class="mota" style="margin-bottom:8px"><b>🖼️ Ảnh bìa trang game</b> — tấm ảnh hiện ra đầu tiên
    khi mở game, kèm nút <b>Vào game</b> màu đỏ. Ảnh dọc (dọc điện thoại) là đẹp nhất:
    <b>1080 × 1920</b>. Chọn ảnh trong thư viện là xong, trang tự nén rồi đưa lên.</p>
    <label class="tha-anh" id="bia-o" tabindex="0" for="bia-file">
      <input type="file" id="bia-file" accept="image/*">
      <span class="tha-anh-icon">🖼️</span>
      <span class="tha-anh-chu">Chạm để chọn ảnh bìa<small>hoặc kéo ảnh vào đây</small></span>
    </label>
    <div class="thanh" id="bia-thanh" hidden><div class="thanh-ruot" id="bia-ruot"></div></div>
    <div class="gui-tt" id="bia-tt" hidden></div>
    <img id="bia-xem" alt="" hidden
         style="width:100%;max-width:200px;margin-top:10px;border-radius:10px;display:block">
    <p class="muted" style="font-size:12px;margin-top:8px">Ảnh đang dùng:
      <a href="../assets/bia.jpg" target="_blank" id="bia-link">xem</a> ·
      nếu chưa úp thì trang dùng ảnh nền có sẵn.</p>
  </div>

  <details>
    <summary>Ảnh đi đâu?</summary>
    <p class="muted" style="font-size:12.5px">Ảnh được đẩy lên một <b>nhánh tạm</b> trên
    GitHub, bot xử lý rồi chỉ giữ bản cuối trong <code>docs/assets/</code> và xoá nhánh.
    Nhờ vậy file thô không nằm trong lịch sử của <code>main</code>.</p>
  </details>
</div>

<h2>🗺️ Mục lục</h2>
<div class="muc-luc">
__MUC_LUC__
</div>

<h2>📥 Hộp nhận ảnh — theo phần</h2>
<div class="card">
  <p class="mota">Danh sách ảnh <b>còn thiếu</b>, xếp theo từng phần. Vẽ xong ảnh nào thì
  ảnh đó biến khỏi danh sách này.</p>
  __INBOX__
</div>

<h2>🎨 Prompt theo phần · nhóm cảnh · từng ảnh</h2>
<p class="muted" style="font-size:12.5px">Mỗi phần có prompt gộp <b>toàn phần</b>, các <b>lô 3 ảnh</b>
(tối ưu Boba AI); mỗi nhóm cảnh có prompt gộp <b>cả nhóm</b>; mỗi ảnh có prompt <b>riêng</b>.
Dán cái nào cũng được — AI vẽ lần lượt.</p>
__KHOI__

<h2 id="thuvien">📚 Thư viện ảnh mẫu — 4 nhân vật/đồ vật</h2>
<div class="card">
  <p class="mota">Bốn ảnh này là <b>khuôn mặt chuẩn</b>: đính kèm chúng mỗi khi vẽ ảnh cảnh
  để nhân vật giữ nguyên mặt qua mọi cảnh, mọi chương. Trên iPad: bấm giữ ảnh →
  <b>“Lưu vào Ảnh”</b>, hoặc bấm <b>⬇️ Tải ảnh</b>.</p>
  <p class="mota">Muốn <b>vẽ lại</b> ảnh mẫu: mở <b>📋 Prompt vẽ lại</b> của thẻ đó, copy, dán vào AI,
  rồi gửi ảnh mới ngay trong thẻ — ảnh cũ sẽ được thay.</p>
  <div class="ds-mau">__THUVIEN__</div>
</div>

<script src="../assets/tai-san.js"></script>
<script src="../assets/xuong-gui.js"></script>
<script>
function cpText(id, btn){
  const ta=document.getElementById(id);
  if(!ta){return;}
  const val=(ta.value!==undefined?ta.value:ta.textContent)||'';
  const nhan=btn.textContent;
  const done=()=>{btn.classList.add('done');btn.textContent='✅ Đã copy';
    setTimeout(()=>{btn.classList.remove('done');btn.textContent=nhan;},1600);};
  const duPhong=()=>{
    const tam=document.createElement('textarea');
    tam.value=val; tam.style.position='fixed'; tam.style.top='-1000px'; tam.style.opacity='0';
    document.body.appendChild(tam); tam.focus(); tam.select();
    let ok=false; try{ok=document.execCommand('copy');}catch(e){}
    tam.remove(); if(ok){done();}
  };
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(val).then(done).catch(duPhong);
  } else { duPhong(); }
}
function taiTxt(id, ten){
  const txt=document.getElementById(id).value;
  const blob=new Blob([txt],{type:'text/plain;charset=utf-8'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob); a.download=ten||'prompt.txt';
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),4000);
}

/* ================= Kết nối GitHub (token trong máy) ================= */
const GH_REPO='huuducbkb/game-hong-duc-lam';
const GH_BRANCH='main';
const GH_LS='hdttl_gh_token';

function ghToken(){ return localStorage.getItem(GH_LS)||''; }

function ghHienTT(el, loai, html){
  el.hidden=false;
  el.innerHTML = `<span class="${loai}">${html}</span>`;
}

async function ghLuuToken(){
  const inp=document.getElementById('gh-token');
  const tt=document.getElementById('gh-tt');
  const t=(inp.value||'').trim();
  if(!t){ ghHienTT(tt,'warn','⚠️ Chưa dán token.'); return; }
  ghHienTT(tt,'muted','Đang kiểm tra token…');
  try{
    const r=await fetch(`https://api.github.com/repos/${GH_REPO}`,{
      headers:{'Authorization':`Bearer ${t}`,'Accept':'application/vnd.github+json'}});
    if(!r.ok){ ghHienTT(tt,'warn',`⚠️ Token không dùng được (HTTP ${r.status}). Kiểm tra lại quyền Contents: Read and write.`); return; }
    const j=await r.json();
    if(j.permissions && j.permissions.push === false){
      ghHienTT(tt,'warn','⚠️ Token chưa có quyền ghi (cần Contents: Read and write). Tạo lại token rồi thử lại.');
      return;
    }
    localStorage.setItem(GH_LS,t);
    ghHienTT(tt,'ok',`✅ Đã kết nối <b>${j.full_name}</b>. Giờ chạm ô 📤 ở mỗi thẻ để gửi ảnh.`);
  }catch(e){ ghHienTT(tt,'warn',`⚠️ Lỗi kết nối: ${e}`); }
}

function ghQuenToken(){
  localStorage.removeItem(GH_LS);
  const inp=document.getElementById('gh-token'); if(inp) inp.value='';
  ghHienTT(document.getElementById('gh-tt'),'muted','Đã quên token trong trình duyệt này.');
}

/* Nén ảnh ngay trên máy: giữ PNG (có trong suốt), còn lại JPEG. */
function ghNenAnh(file, maxCanh=1600, q=0.9){
  return new Promise((res,rej)=>{
    const url=URL.createObjectURL(file);
    const im=new Image();
    im.onload=()=>{
      URL.revokeObjectURL(url);
      let {width:w,height:h}=im;
      const tiLe=Math.min(1, maxCanh/Math.max(w,h));
      w=Math.round(w*tiLe); h=Math.round(h*tiLe);
      const cv=document.createElement('canvas'); cv.width=w; cv.height=h;
      const cx=cv.getContext('2d');
      cx.drawImage(im,0,0,w,h);
      const giuPng = file.type==='image/png';
      cv.toBlob(b=>b?res({blob:b,duoi:giuPng?'png':'jpg'}):rej(new Error('nén lỗi')),
                giuPng?'image/png':'image/jpeg', q);
    };
    im.onerror=()=>{ URL.revokeObjectURL(url); rej(new Error('không đọc được ảnh')); };
    im.src=url;
  });
}

function blobB64(blob){
  return new Promise((res,rej)=>{
    const r=new FileReader();
    r.onload=()=>res(r.result.split(',')[1]);
    r.onerror=()=>rej(new Error('đọc file lỗi'));
    r.readAsDataURL(blob);
  });
}

async function ghLaySha(duong){
  const t=ghToken();
  const r=await fetch(`https://api.github.com/repos/${GH_REPO}/contents/${duong}?ref=${GH_BRANCH}`,
    {headers:{'Authorization':`Bearer ${t}`,'Accept':'application/vnd.github+json'}});
  if(r.status===200){ const j=await r.json(); return j.sha||null; }
  return null; // 404 = file chưa có
}

async function ghPutAnh(duong, b64, thayThe, onProgress){
  const t=ghToken();
  const body={message:`Xưởng: ${thayThe?'thay':'thêm'} ảnh ${duong.split('/').slice(-2,-1)[0]}`,
              content:b64, branch:GH_BRANCH};
  const sha=await ghLaySha(duong);
  if(sha) body.sha=sha;
  if(window.XG && XG.xhrPut) return XG.xhrPut(`/repos/${GH_REPO}/contents/${duong}`, JSON.stringify(body), onProgress);
  const r=await fetch(`https://api.github.com/repos/${GH_REPO}/contents/${duong}`,{
    method:'PUT',
    headers:{'Authorization':`Bearer ${t}`,'Accept':'application/vnd.github+json',
             'Content-Type':'application/json'},
    body:JSON.stringify(body)});
  if(!r.ok){
    let loi='';
    try{ const j=await r.json(); loi=j.message||''; }catch(e){}
    throw new Error(`HTTP ${r.status}${loi?' — '+loi:''}`);
  }
  return !!sha;
}

/* ================= Ảnh bìa trang game ================= */
/* Nén ngay trên máy rồi đưa lên docs/assets/bia.jpg. Màn bìa trong play.html
   đọc đúng đường dẫn này, thiếu file thì tự lùi về ảnh nền có sẵn. */
(function oBia(){
  const o=document.getElementById('bia-o');
  if(!o) return;
  const inp=document.getElementById('bia-file');
  const thanh=document.getElementById('bia-thanh');
  const ruot=document.getElementById('bia-ruot');
  const tt=document.getElementById('bia-tt');
  const xem=document.getElementById('bia-xem');
  let dangGui=false;

  async function gui(file){
    if(dangGui) return;
    if(!file || !file.type.startsWith('image/')){
      ghHienTT(tt,'warn','⚠️ Chọn đúng file ảnh (JPG, PNG, HEIC…).'); return;
    }
    if(!ghToken()){
      ghHienTT(tt,'warn','⚠️ Chưa kết nối GitHub. Dán token ở mục <b>🔑 Kết nối GitHub</b> phía trên rồi thử lại.');
      return;
    }
    dangGui=true;
    thanh.hidden=false; ruot.style.width='12%';
    let pid='';
    if(window.XGProg){ XGProg.batDau('Đang úp ảnh bìa…',1); pid=XGProg.them(file.name||'bia.jpg'); }
    try{
      ghHienTT(tt,'muted','Đang nén ảnh trên máy…');
      // 1440 đủ nét cho màn hình điện thoại, file nhỏ để mở game nhanh.
      const {blob}=await ghNenAnh(file,1440,0.86);
      ruot.style.width='55%';
      ghHienTT(tt,'muted',`Đang đưa lên (${(blob.size/1024).toFixed(0)} KB)…`);
      await ghPutAnh('docs/assets/bia.jpg', await blobB64(blob), true, p=>{
        if(pid) XGProg.capNhat(pid,'dang',p);
      });
      ruot.style.width='100%';
      if(pid) XGProg.capNhat(pid,'xong');
      if(window.XGProg){ XGProg.ketThuc(); XGProg.theoDoiWorkflow({workflow:'pages.yml',label:'Pages'}); }
      xem.src=URL.createObjectURL(blob); xem.hidden=false;
      const url='../assets/bia.jpg';
      const lk=document.getElementById('bia-link'); if(lk) lk.href=url;
      ghHienTT(tt,'ok','✅ Đã đưa ảnh bìa lên. Chờ ~1–2 phút để trang cập nhật, rồi mở game xem.');
    }catch(e){
      ruot.style.width='0';
      if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,e.message||e);
      if(window.XGProg) XGProg.ketThuc();
      ghHienTT(tt,'warn',`⚠️ Lỗi: ${e.message||e}. Thử lại giúp ta.`);
    }
    dangGui=false;
  }

  ['dragenter','dragover'].forEach(t=>o.addEventListener(t,e=>{e.preventDefault();o.classList.add('hot');}));
  ['dragleave','drop'].forEach(t=>o.addEventListener(t,e=>{e.preventDefault();o.classList.remove('hot');}));
  o.addEventListener('drop',e=>{
    const f=e.dataTransfer&&e.dataTransfer.files&&e.dataTransfer.files[0];
    if(f) gui(f);
  });
  inp.addEventListener('change',()=>{ if(inp.files&&inp.files[0]) gui(inp.files[0]); });
})();

/* ---- Kiểm tra ảnh đã vào game chưa (không cần tải lại trang) ----
   Nguồn sự thật là danh mục trên kho (docs/assets/tai-san-co-gi.json), không
   phải git: từ 2026-12-16 ảnh cảnh nằm trên Hugging Face, docs/assets/scene/
   trong git chỉ còn .gitkeep nên hỏi GitHub Contents API là 404 hết. */
const DANH_MUC='../assets/tai-san-co-gi.json';
const TS={tep:new Set(), bam:{}, cap_nhat:''};
let tsLuc=0;

/* taiSan() chỉ đổi gốc khi đường dẫn có "assets/" — nên luôn dựng từ đó. */
function taiSanDuong(trongAssets){
  const duong='assets/'+trongAssets;
  return window.taiSan ? window.taiSan(duong) : '../'+duong;
}
/* Ảnh cảnh (bc_, vt_, nv_) lên kho ở scene/; còn lại là ảnh giao diện nằm
   ngay trong repo ở docs/assets/ui/ (Pages phục vụ trực tiếp, khỏi qua kho). */
function laAnhCanh(tenFile){ return /^(bc_|vt_|nv_)/.test(tenFile); }

async function napDanhMuc(batBuoc){
  if(!batBuoc && tsLuc && Date.now()-tsLuc<3000) return TS;
  const r=await fetch(`${DANH_MUC}?v=${Date.now()}`,{cache:'no-store'});
  if(!r.ok) throw new Error(`HTTP ${r.status} khi đọc danh mục`);
  const d=await r.json();
  TS.tep=new Set(d.tep||[]);
  TS.bam=d.bam||{};
  TS.cap_nhat=d.cap_nhat||'';
  tsLuc=Date.now();
  return TS;
}

/* Giữ dạng trả về cũ ({sha, ngay}) để phần theo dõi không phải sửa.
   `sha` là dấu nội dung tệp trên kho (bam) — đổi khi ảnh được thay bản mới. */
async function ghCommitAnh(tenFile){
  await napDanhMuc();
  if(!laAnhCanh(tenFile)){
    const duong='../assets/ui/'+tenFile;
    const r=await fetch(duong,{method:'HEAD',cache:'no-store'});
    return r.ok ? {sha:'cuc-bo', ngay:'', duong:duong} : null;
  }
  const trong='scene/'+tenFile;
  if(!TS.tep.has(trong)) return null;
  return {sha: TS.bam[trong] || TS.cap_nhat || 'co', ngay: TS.cap_nhat,
          duong: taiSanDuong(trong)};
}

async function kiemTraAnh(hop, imLang){
  const tenFile=hop.dataset.file;
  const tt=hop.querySelector('.gui-tt');
  const nut=hop.querySelector('.gui-kt');
  const im=hop.querySelector('.gui-game');
  if(nut){ nut.classList.add('dang'); }
  if(!imLang) ghHienTT(tt,'muted','Đang đọc danh mục tài nguyên…');
  try{
    const kq=await ghCommitAnh(tenFile);
    if(!kq){
      im.hidden=true; im.removeAttribute('src'); im.dataset.sha='';
      ghHienTT(tt,'muted','⬜ Chưa có trong game. Gửi ảnh — trang tự báo khi ảnh vào (bot cần ~1–2 phút).');
      return {co:false};
    }
    im.dataset.sha=kq.sha;
    im.src=kq.duong+(kq.sha && kq.sha!=='cuc-bo' ? '?v='+kq.sha : '');
    im.hidden=false;
    // Đổi nhãn trên thẻ cho khớp (không cần tải lại trang).
    const the=hop.closest('article');
    if(the){
      the.classList.add('done');
      const nh=the.querySelector('header .badge');
      if(nh){ nh.className='badge chac'; nh.textContent='✅ đã có'; }
    }
    if(kq.sha==='cuc-bo'){
      ghHienTT(tt,'ok','✅ Đã có trong game — ảnh giao diện nằm trong repo, không qua kho.');
      return {co:true, sha:kq.sha};
    }
    const khi=new Date(kq.ngay);
    const gio=isNaN(khi)?kq.ngay:khi.toLocaleString('vi-VN',{hour:'2-digit',minute:'2-digit',
      day:'2-digit',month:'2-digit'});
    ghHienTT(tt,'ok',`✅ Đã vào game · ${gio} · <code>${kq.sha}</code> — ảnh dưới là bản trên kho.`);
    return {co:true, sha:kq.sha};
  }catch(e){
    ghHienTT(tt,'warn',`⚠️ Không kiểm tra được: ${e}`);
    return {co:null};
  }finally{
    if(nut) nut.classList.remove('dang');
  }
}

/* Mở trang là chỉnh nhãn ✅/⬜ theo danh mục thật, khỏi phải bấm từng thẻ. */
async function capNhatNhan(){
  try{ await napDanhMuc(true); }catch(e){ return; }
  document.querySelectorAll('article .gui-o[data-file]').forEach(hop=>{
    const ten=hop.dataset.file;
    if(!laAnhCanh(ten)) return;
    const the=hop.closest('article');
    const nh=the && the.querySelector('header .badge');
    if(!nh) return;
    const co=TS.tep.has('scene/'+ten);
    the.classList.toggle('done',co);
    nh.className='badge '+(co?'chac':'thieu');
    nh.textContent=co?'✅ đã có':'⬜ còn thiếu';
  });
}

/* ---- Nhớ ảnh đang chờ: mở lại trang là biết kết quả, kể cả đã đóng tab ---- */
const CHO_KHOA='hdttl_cho_anh';

function choDoc(){
  try{ const ds=JSON.parse(localStorage.getItem(CHO_KHOA)||'[]'); return Array.isArray(ds)?ds:[]; }
  catch(e){ return []; }
}
function choGhi(ds){ try{ localStorage.setItem(CHO_KHOA, JSON.stringify(ds)); }catch(e){} }
function choThem(ma, tenFile, shaTruoc){
  const ds=choDoc().filter(x=>x.ma!==ma);
  ds.push({ma:ma, file:tenFile, sha:shaTruoc||'', luc:Date.now()});
  choGhi(ds);
}
function choXoa(ma){ choGhi(choDoc().filter(x=>x.ma!==ma)); }

function gioLuc(ms){
  const d=new Date(ms);
  return d.toLocaleString('vi-VN',{hour:'2-digit',minute:'2-digit',day:'2-digit',month:'2-digit'});
}

async function kiemChoCu(){
  const ds=choDoc();
  if(!ds.length) return;
  const conLai=[], daVao=[];
  for(const muc of ds){
    let sha='';
    try{ const kq=await ghCommitAnh(muc.file); sha=kq?kq.sha:''; }
    catch(e){ conLai.push(muc); continue; }
    if(sha && sha!==muc.sha){
      daVao.push(muc);
      const hop=document.querySelector(`.gui-o[data-key="${muc.ma}"]`);
      if(hop) await kiemTraAnh(hop,true);
    }else{ conLai.push(muc); }
  }
  choGhi(conLai);
  const khung=document.getElementById('nhac-cho');
  if(!khung) return;
  const phan=[];
  if(daVao.length){
    phan.push(`<span class="ok">🔔 ${daVao.length} ảnh gửi lúc ${gioLuc(daVao[0].luc)} đã vào game: <code>${daVao.map(m=>m.ma).join(', ')}</code></span>`);
  }
  const tre=conLai.filter(m=>Date.now()-m.luc > 15*60*1000);
  if(tre.length){
    phan.push(`<span class="warn">⚠️ ${tre.length} ảnh gửi từ lâu vẫn chưa vào game: ${tre.map(m=>`${m.ma} (${gioLuc(m.luc)})`).join(', ')} — bấm 🔄 Kiểm tra ở thẻ đó hoặc xem tab Actions.</span>`);
  }
  if(!phan.length) return;
  khung.innerHTML=phan.join('');
  khung.hidden=false;
}

/* ---- Tự theo dõi: gửi xong thì tự báo "đã vào game", không cần bấm ---- */
const HAN_THEO_DOI = 10*60*1000;   // 10 phút

function demGiay(bd){ return Math.round((Date.now()-bd)/1000); }

async function shaTep(tenFile){
  try{ const kq=await ghCommitAnh(tenFile); return kq?kq.sha:''; }catch(e){ return ''; }
}

/* ---- Theo dõi bot: phân loại lỗi, giãn nhịp, dừng sớm khi bot hỏng ----
   Regex ở đây không dùng ký tự thoát, vì chuỗi này nằm trong TEMPLATE không phải raw. */
const LOI_TOKEN='token', LOI_RATE='rate', LOI_MANG='mang';
const NHIP_THUONG=10000, NHIP_CHAM=30000;
const TOKEN_HET='🔑 Token GitHub hết hạn hoặc sai quyền — dán token mới ở mục 🔑 Kết nối GitHub rồi bấm 🔄 Kiểm tra.';

function phanLoaiLoi(e){
  const s=String((e&&e.message)||e||'');
  if(s.indexOf('401')>=0 || /unauthor/i.test(s)) return LOI_TOKEN;
  if(s.indexOf('403')>=0 || s.indexOf('429')>=0 || s.indexOf('giới hạn lượt gọi')>=0) return LOI_RATE;
  return LOI_MANG;
}

async function tinhTrangBot(){
  const hd={'Accept':'application/vnd.github+json'};
  const t=ghToken(); if(t) hd['Authorization']=`Bearer ${t}`;
  const r=await fetch(`https://api.github.com/repos/${GH_REPO}/actions/workflows/xuong-anh.yml/runs?per_page=1`,{headers:hd});
  if(r.status===401) throw new Error('HTTP 401');
  if(r.status===403||r.status===429) throw new Error('GitHub tạm giới hạn lượt gọi');
  if(!r.ok) throw new Error('HTTP '+r.status);
  const d=await r.json();
  return (d.workflow_runs||[])[0]||null;
}

/* Lượt chạy mới nhất của workflow đã hỏng thì trả câu cảnh báo, không thì ''. */
async function botHongGi(bd){
  let run=null;
  try{ run=await tinhTrangBot(); }
  catch(e){ if(phanLoaiLoi(e)===LOI_TOKEN) throw e; return ''; }
  if(!run) return '';
  const luc=new Date(run.created_at).getTime();
  if(isNaN(luc) || luc < bd-120000) return '';      // lượt cũ, không liên quan
  if(run.status==='completed' &&
     (run.conclusion==='failure'||run.conclusion==='cancelled'||run.conclusion==='timed_out')){
    return `❌ Bot xử lý lỗi (lượt #${run.run_number}, ${run.conclusion}) — mở tab Actions xem chi tiết rồi gửi lại ảnh.`;
  }
  return '';
}

async function theoDoiMot(hop, shaTruoc){
  const tt=hop.querySelector('.gui-tt');
  const bd=Date.now();
  let cho=NHIP_THUONG, lan=0;
  while(Date.now()-bd < HAN_THEO_DOI){
    await new Promise(r=>setTimeout(r,cho));
    lan++;
    if(lan===1 || lan%3===0){                        // ~30 giây/lần: xem bot có hỏng không
      let canh='';
      try{ canh=await botHongGi(bd); }
      catch(e){ ghHienTT(tt,'warn',TOKEN_HET); return false; }
      if(canh){ ghHienTT(tt,'warn',canh); return false; }
    }
    let kq=null, loi=null;
    try{ kq=await ghCommitAnh(hop.dataset.file); }catch(e){ loi=e; }
    if(loi){
      const loai=phanLoaiLoi(loi);
      if(loai===LOI_TOKEN){ ghHienTT(tt,'warn',TOKEN_HET); return false; }
      cho=NHIP_CHAM;
      ghHienTT(tt,'warn',`⚠️ ${loai===LOI_RATE?'GitHub giới hạn lượt gọi':'Mất mạng'} — tự thử lại mỗi 30 giây (đã chờ ${demGiay(bd)}s). Ảnh vẫn nằm trong hàng chờ.`);
      continue;
    }
    cho=NHIP_THUONG;
    if(kq && kq.sha!==shaTruoc){ choXoa(hop.dataset.key); await kiemTraAnh(hop,true); return true; }
    ghHienTT(tt,'muted',`⏳ Bot đang xử lý · ${demGiay(bd)}s — trang tự báo, không cần bấm.`);
  }
  ghHienTT(tt,'warn','⚠️ Quá 10 phút chưa thấy cập nhật. Bấm 🔄 Kiểm tra, hoặc xem tab Actions xem bot có lỗi.');
  return false;
}

async function theoDoiNhom(tt, hops, shasTruoc){
  const bd=Date.now();
  const con=new Set(hops.map(h=>h.dataset.key));
  const theoKey={}; hops.forEach(h=>{ theoKey[h.dataset.key]=h; });
  let cho=NHIP_THUONG, lan=0;
  while(con.size && Date.now()-bd < HAN_THEO_DOI){
    await new Promise(r=>setTimeout(r,cho));
    lan++;
    if(lan===1 || lan%3===0){
      let canh='';
      try{ canh=await botHongGi(bd); }
      catch(e){ ghHienTT(tt,'warn',TOKEN_HET); return false; }
      if(canh){ ghHienTT(tt,'warn',canh); return false; }
    }
    let loiNhip=null;
    for(const k of [...con]){
      const hop=theoKey[k];
      let kq=null, loi=null;
      try{ kq=await ghCommitAnh(hop.dataset.file); }catch(e){ loi=e; }
      if(loi){
        if(phanLoaiLoi(loi)===LOI_TOKEN){ ghHienTT(tt,'warn',TOKEN_HET); return false; }
        loiNhip=loi;
        continue;
      }
      if(kq && kq.sha!==(shasTruoc[k]||'')){ con.delete(k); choXoa(k); await kiemTraAnh(hop,true); }
    }
    cho = loiNhip ? NHIP_CHAM : NHIP_THUONG;
    if(loiNhip){
      ghHienTT(tt,'warn',`⚠️ ${phanLoaiLoi(loiNhip)===LOI_RATE?'GitHub giới hạn lượt gọi':'Mất mạng'} — tự thử lại mỗi 30 giây (đã chờ ${demGiay(bd)}s). Còn ${con.size}/${hops.length} ảnh chờ.`);
    }else if(con.size){
      ghHienTT(tt,'muted',`⏳ Bot đang xử lý · ${hops.length-con.size}/${hops.length} ảnh đã vào game · ${demGiay(bd)}s`);
    }
  }
  if(con.size) ghHienTT(tt,'warn',
    `⚠️ Còn ${con.size}/${hops.length} ảnh chưa thấy cập nhật sau 10 phút — bấm 🔄 Kiểm tra ở thẻ đó.`);
  else ghHienTT(tt,'ok',`✅ Cả ${hops.length} ảnh đã vào game.`);
}

function khoiTaoO(){
  capNhatNhan();
  kiemChoCu();
  document.querySelectorAll('.gui-kt').forEach(kt=>{
    const hop=kt.closest('.gui-o');
    if(hop) kt.addEventListener('click',()=>kiemTraAnh(hop,false));
  });
  // Chạm ô chọn ảnh là gửi luôn: nén trên máy rồi đẩy lên nhánh tạm.
  document.querySelectorAll('.gui-file[data-key]').forEach(inp=>{
    inp.addEventListener('change',()=>{
      const hop=inp.closest('.gui-o');
      if(hop && inp.files && inp.files[0]) guiAnhMot(hop, inp.files[0]);
    });
  });
  // Gửi cả nhóm: thứ tự ảnh chọn phải khớp danh sách mã.
  document.querySelectorAll('.gui-file[data-nhom]').forEach(inp=>{
    inp.addEventListener('change',()=>{
      const keys=(inp.dataset.keys||'').split(',').filter(Boolean);
      const ds=[...(inp.files||[])];
      const tt=inp.closest('.nhom')?.querySelector('.gui-tt')||null;
      if(!ds.length) return;
      if(ds.length!==keys.length){
        const o=document.createElement('div');
        o.className='gui-tt';
        o.innerHTML=`<span class="warn">⚠️ Nhóm có ${keys.length} ảnh nhưng bạn chọn ${ds.length}. Chọn lại đủ ${keys.length} ảnh đúng thứ tự.</span>`;
        inp.closest('.nhom').prepend(o);
        inp.value='';                 // nhả ô chọn để chọn lại đủ số ảnh
        return;
      }
      guiNhom(inp, keys, ds, tt);
    });
  });
}

async function guiAnhMot(hop, file){
  const tt=hop.querySelector('.gui-tt');
  const key=hop.dataset.key;
  const inp=hop.querySelector('.gui-file');
  if(hop.dataset.dangGui==='1') return;        // đang gửi thì bỏ qua lần chọn thứ hai
  if(!ghToken()){
    ghHienTT(tt,'warn','⚠️ Chưa kết nối GitHub. Dán token ở mục 🔑 Kết nối GitHub phía trên.');
    if(inp) inp.value='';
    return;
  }
  hop.dataset.dangGui='1';
  let pid='';
  if(window.XGProg){
    XGProg.batDau('Đang úp ảnh…',1);
    pid=XGProg.them(file.name||key);
  }
  try{
    ghHienTT(tt,'muted','Đang chuẩn bị…');
    const shaTruoc=await shaTep(hop.dataset.file);
    choThem(key, hop.dataset.file, shaTruoc);
    const nhanh=await XG.taoNhanh();
    await XG.guiAnh(nhanh, file, key, m=>ghHienTT(tt,'muted',m), p=>{
      if(pid) XGProg.capNhat(pid,'dang',p);
    });
    await XG.baoXong(nhanh,'xuong-inbox');
    if(pid) XGProg.capNhat(pid,'xong');
    if(window.XGProg){
      XGProg.ketThuc();
      XGProg.theoDoiWorkflow({workflow:'xuong-anh.yml', label:'Bot xưởng ảnh'});
    }
    ghHienTT(tt,'muted','⏳ Đã gửi. Bot đang xử lý — trang tự báo khi ảnh vào game.');
    theoDoiMot(hop, shaTruoc);
  }catch(e){
    if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,XG.loi(e));
    if(window.XGProg) XGProg.ketThuc();
    ghHienTT(tt,'warn','⚠️ '+XG.loi(e));
  }finally{
    // Nhả ô chọn kể cả khi lỗi, để chọn lại được đúng tệp đó (change vẫn kích hoạt).
    hop.dataset.dangGui='';
    if(inp) inp.value='';
  }
}

async function guiNhom(inp, keys, ds, tt){
  const khu=inp.closest('.nhom');
  if(!tt){ tt=document.createElement('div'); tt.className='gui-tt'; khu.prepend(tt); }
  try{
    if(!ghToken()){ ghHienTT(tt,'warn','⚠️ Chưa kết nối GitHub. Dán token ở mục 🔑 Kết nối GitHub phía trên.'); return; }
    const hops=keys.map(k=>document.querySelector(`.gui-o[data-key="${k}"]`)).filter(Boolean);
    const shasTruoc={};
    for(const hop of hops){
      shasTruoc[hop.dataset.key]=await shaTep(hop.dataset.file);
      choThem(hop.dataset.key, hop.dataset.file, shasTruoc[hop.dataset.key]);
    }
    let ids=[];
    if(window.XGProg){
      XGProg.batDau('Đang úp '+ds.length+' ảnh…',ds.length);
      ids=ds.map((f,i)=>XGProg.them(f.name||keys[i]));
    }
    const nhanh=await XG.taoNhanh();
    for(let i=0;i<ds.length;i++){
      ghHienTT(tt,'muted',`Đang gửi ${i+1}/${ds.length}: <code>${keys[i]}</code>…`);
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      await XG.guiAnh(nhanh, ds[i], keys[i], null, p=>{
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',p);
      });
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong');
    }
    await XG.baoXong(nhanh,'xuong-inbox');
    if(window.XGProg){
      XGProg.ketThuc();
      XGProg.theoDoiWorkflow({workflow:'xuong-anh.yml', label:'Bot xưởng ảnh'});
    }
    ghHienTT(tt,'muted',`⏳ Đã gửi ${ds.length} ảnh. Bot đang xử lý — trang tự báo từng thẻ.`);
    theoDoiNhom(tt, hops, shasTruoc);
  }catch(e){
    if(window.XGProg){
      const f=document.querySelector('.xg-progress-file.dang');
      if(f) XGProg.capNhat(f.dataset.xgId,'loi',0,XG.loi(e));
      XGProg.ketThuc();
    }
    ghHienTT(tt,'warn','⚠️ '+XG.loi(e));
  }
  finally{ inp.value=''; }
}

khoiTaoO();
</script>
<a id="cuoi-trang"></a>
<div class="nav-noi">
  <a href="#" onclick="window.scrollTo({top:0,behavior:'smooth'});return false" title="Lên đầu trang" aria-label="Lên đầu trang">⬆︎</a>
  <a href="#" onclick="window.scrollTo({top:document.documentElement.scrollHeight,behavior:'smooth'});return false" title="Xuống cuối trang" aria-label="Xuống cuối trang">⬇︎</a>
</div>
</body></html>
"""


def xuat_txt_gop() -> list:
    """Ghi bản gộp prompt từng phần ra tệp .txt (giống hệt nội dung ô textarea)."""
    os.makedirs(TXT_DIR, exist_ok=True)
    ds = []
    for ma, ten in TEN_TXT_GOP.items():
        duong = os.path.join(TXT_DIR, ten)
        with open(duong, "w", encoding="utf-8") as f:
            f.write(TS.build_gop_prompt_phan(ma).rstrip() + "\n")
        ds.append(duong)
    return ds


def build_va_ghi() -> str:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    html = "\n".join(line.rstrip() for line in build().splitlines()) + "\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    xuat_txt_gop()
    return OUT


def main() -> None:
    print(f"Đã dựng {build_va_ghi()}")


if __name__ == "__main__":
    main()
