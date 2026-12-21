#!/usr/bin/env python3
"""Dựng Xưởng VIDEO tĩnh cho GitHub Pages: docs/xuong-video/index.html.

Song song với Xưởng ảnh (tools/xuong/build_xuong.py), nhưng dành cho trailer intro:
  · prompt TỔNG (14 ảnh, dán 1 lần)
  · prompt theo PHẦN (mở / tiên giới / sức mạnh / mất mát / kết)
  · prompt từng CẢNH, kèm timecode, chuyển động camera, chữ trên hình
  · prompt NHẠC
  · bảng dựng CapCut + thông số xuất file
  · mục riêng Khoái Lạc Oa (media ảnh/video, tách khỏi 14 cảnh trailer)

Chạy: python3 tools/xuong/build_xuong_video.py
"""

from __future__ import annotations

import html as H
import os
import sys

import sys as _sys, pathlib as _pathlib
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent.parent.parent / "game"))
from tai_san import co_gi, duong as duong_tai_san  # gốc tài nguyên nặng

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import xuong_video as V  # noqa: E402
import xuong_khoai_lac as K  # noqa: E402

REPO = "huuducbkb/game-hong-duc-lam"
OUT = os.path.join(ROOT, "docs", "xuong-video", "index.html")
XEM_TRUOC = os.path.join(ROOT, "docs", "assets", "video", "xem-truoc.mp4")
INTRO_MP4 = os.path.join(ROOT, "docs", "assets", "video", "intro.mp4")


def _o_gui(c: dict) -> str:
    """Ô chọn ảnh trailer: tự nén rồi gửi lên nhánh tạm, bot đưa vào docs/assets/video/."""
    k = c["key"]
    return f"""
  <div class="gui-o" data-key="{k}" data-file="{c['file']}">
    <label class="gui-dan" for="f-{k}">
      <input class="gui-file" type="file" id="f-{k}" accept="image/*"
             data-key="{k}" data-file="{c['file']}">
      <span class="gui-nhac">📤 Chạm để chọn ảnh — tự nén và gửi</span>
    </label>
    <div class="gui-hang">
      <button class="gui-kt" type="button" data-kiem
              title="Xem ảnh đã lên trang chưa — không cần tải lại">🔄 Kiểm tra</button>
    </div>
    <div class="gui-tt" hidden></div>
    <img class="gui-game" alt="" hidden>
  </div>"""

def _the_canh(c: dict) -> str:
    moc = V.moc_thoi_gian()[c["key"]]
    co = V.da_co(c)
    sid = "c-" + c["key"]
    tid = sid + "-t"
    aid = sid + "-a"
    nhan = ("<span class='badge chac'>✅ đã có</span>" if co
            else "<span class='badge thieu'>⬜ còn thiếu</span>")
    anh = (f'<img class="xem" src="{duong_tai_san("video/" + c["file"])}" alt="" loading="lazy">'
           if co else "")
    chu = (f'<div class="chu"><span class="k">chữ trên hình</span> {H.escape(c["chu"])}</div>'
           if c.get("chu") else '<div class="chu"><span class="k">chữ trên hình</span> —</div>')
    return f"""
<article class="canh{' done' if co else ''}" id="{sid}">
  <header>
    <span class="so">{moc['bat_dau']}–{moc['ket_thuc']}</span>
    <b>{H.escape(c['ten'])}</b>
    {nhan}
    <span class="ratio">{c['giay']}s</span>
  </header>
  <div class="meta">
    <div><span class="k">mã</span> <code>{c['key']}</code></div>
    <div><span class="k">lưu là</span> <code>{c['file']}</code></div>
    <div><span class="k">camera</span> {H.escape(c['chuyen_dong'])}</div>
    <div><span class="k">chuyển cảnh</span> {H.escape(c['chuyen_canh'])}</div>
  </div>
  {chu}
  {anh}
  <textarea readonly rows="6" id="{tid}">{H.escape(V.prompt_canh(c))}</textarea>
  <div class="row">
    <button class="cp" onclick="cpText('{tid}', this)">📋 Copy prompt ảnh</button>
    <button class="dl" onclick="taiTxt('{tid}', '{c['key']}.txt')">⬇️ .txt</button>
  </div>
  <details class="phu">
    <summary>🎬 Prompt chuyển động (nếu bạn dùng công cụ ảnh → video)</summary>
    <textarea readonly rows="4" id="{aid}">{H.escape(V.prompt_am_thanh(c))}</textarea>
    <div class="row">
      <button class="cp" onclick="cpText('{aid}', this)">📋 Copy prompt chuyển động</button>
    </div>
  </details>
  {_o_gui(c)}
</article>"""


def _the_phan(p: dict) -> str:
    ds = V.canh_cua_phan(p["ma"])
    con = sum(1 for c in ds if not V.da_co(c))
    pid = "phan-" + p["ma"]
    tid = pid + "-t"
    return f"""
<section class="phan" id="{pid}">
  <h2>{p['icon']} {H.escape(p['ten'])}
    <span class="dem">{len(ds) - con}/{len(ds)} đã có</span></h2>
  <p class="mota">{H.escape(p['mota'])}</p>
  <label class="dl big" for="f-phan-{p['ma']}" style="display:inline-block;cursor:pointer;position:relative">
    <input class="gui-file" type="file" multiple id="f-phan-{p['ma']}"
           data-nhom="{p['ma']}" data-keys="{','.join(c['key'] for c in ds)}" accept="image/*">
    📤 Gửi ảnh cho CẢ PHẦN này ({len(ds)} ảnh)</label>
  <details class="gop-phan">
    <summary>📦 Prompt vẽ TOÀN BỘ phần này ({len(ds)} ảnh) — dán 1 lần cho cả phần</summary>
    <textarea readonly rows="10" id="{tid}">{H.escape(V.build_gop_prompt_phan(p['ma']))}</textarea>
    <div class="row">
      <button class="cp" onclick="cpText('{tid}', this)">📋 Copy prompt toàn phần</button>
      <button class="dl" onclick="taiTxt('{tid}', '{p['ma']}.txt')">⬇️ .txt</button>
    </div>
  </details>
  <div class="ds-anh">{"".join(_the_canh(c) for c in ds)}</div>
</section>"""


def _bang_canh() -> str:
    hang = []
    for c in V.CANH_VIDEO:
        m = V.moc_thoi_gian()[c["key"]]
        hang.append(
            f"<tr><td>{m['bat_dau']}–{m['ket_thuc']}</td><td>{c['giay']}s</td>"
            f"<td><a href='#c-{c['key']}'>{H.escape(c['ten'])}</a></td>"
            f"<td class='muted'>{H.escape(c['chuyen_dong'])}</td></tr>")
    return ("<table><thead><tr><th>thời gian</th><th>dài</th><th>cảnh</th>"
            "<th>camera</th></tr></thead><tbody>" + "".join(hang) + "</tbody></table>")


def _bang_nhac() -> str:
    return ("<table><thead><tr><th>mốc</th><th>làm gì</th></tr></thead><tbody>"
            + "".join(f"<tr><td><code>{H.escape(a)}</code></td><td>{H.escape(b)}</td></tr>"
                      for a, b, _en in V.GOI_Y_NHAC)
            + "</tbody></table>")


def _klo_nhan(co_anh: bool, co_video: bool) -> str:
    a = ("<span class='badge chac'>✅ Đã có ảnh</span>" if co_anh
         else "<span class='badge thieu'>⬜ Chưa có ảnh</span>")
    v = ("<span class='badge chac'>✅ Đã có video</span>" if co_video
         else "<span class='badge thieu'>⬜ Chưa có video (sẵn sàng úp)</span>")
    return f"<div class='klo-status'>{a}{v}</div>"


def _klo_anh(file: str, ti_le: str, cho: str) -> str:
    co = K.co_anh(file)
    if co:
        inner = (f'<img src="{K.duong_anh(file)}" alt="" loading="lazy" '
                 'onerror="this.hidden=true;this.nextElementSibling.hidden=false">')
        span = f'<span class="klo-anh-cho" hidden>⬜ Chưa tải được ảnh<br>{H.escape(cho)}</span>'
    else:
        inner = ""
        span = f'<span class="klo-anh-cho">⬜ Chưa có ảnh<br>{H.escape(cho)}</span>'
    ti_le_css = "9/16" if ti_le.startswith("9:16") else "3/4"
    return (f'<div class="klo-anh" style="--klo-ti-le:{ti_le_css}">{inner}{span}</div>'
            f'<div class="klo-file"><code>{H.escape(file)}</code> · {H.escape(ti_le)}</div>')


def _klo_video(base: str, ti_le: str) -> str:
    if K.co_video(base):
        mp4 = K.duong_video(base, "mp4")
        webm = K.duong_video(base, "webm")
        return (f'<video class="klo-video-xem" controls playsinline preload="metadata">'
                f'<source src="{mp4}" type="video/mp4"><source src="{webm}" type="video/webm">'
                f'</video><div class="klo-file">Video: <code>{H.escape(base)}.mp4/webm</code> · {H.escape(ti_le)}</div>')
    return (f'<div class="klo-video-cho">🎬 <b>Chưa có video (sẵn sàng úp)</b> · '
            f'<code>{H.escape(base)}.mp4/webm</code> · {H.escape(ti_le)}</div>')


def _klo_prompt(ma: str, prompt: str, nhan: str) -> str:
    tid = f"klo-{ma}-t"
    return f"""
  <details class="gop-phan">
    <summary>📋 Copy prompt ảnh — {H.escape(nhan)}</summary>
    <textarea readonly rows="9" id="{tid}">{H.escape(prompt)}</textarea>
    <div class="row">
      <button class="cp" onclick="cpText('{tid}', this)">📋 Copy prompt ảnh</button>
      <button class="dl" onclick="taiTxt('{tid}', '{tid}.txt')">⬇️ .txt</button>
    </div>
  </details>"""


def _klo_khu(khu: dict) -> str:
    ma = khu["ma"]
    npc_html = ""
    if khu.get("npc"):
        the = []
        for npc in khu["npc"]:
            nma = npc["ma"]
            the.append(f"""
    <div class="klo-npc">
      {_klo_nhan(K.co_anh(npc['anh']), K.co_video(npc['video']))}
      {_klo_anh(npc['anh'], '3:4 dọc (900×1200)', 'chân dung')}
      <div class="klo-npc-ten">#{npc.get('so', '')} · {H.escape(npc['ten'])}</div>
      <div class="klo-npc-mo">{H.escape(npc['chung_toc'])} · {H.escape(npc['tinh_cach'])}</div>
      <div class="klo-npc-pc">{H.escape(npc['trang_phuc'])}</div>
      {_klo_prompt('npc-' + nma, K.prompt_npc(npc), npc['ten'])}
      {_klo_video(npc['video'], '3:4 dọc')}
    </div>""")
        npc_html = (f'<h3 class="klo-phu">Chân dung · {len(khu["npc"])} giai nhân trưởng thành</h3>'
                    '<div class="klo-npc-grid">' + "".join(the) + "</div>")

    return f"""
<article class="klo-khu" id="klo-{ma}">
  <header>
    <b>{khu['icon']} {H.escape(khu['ten'])}</b>
    <span class="ratio">9:16</span>
  </header>
  <p class="mota">{H.escape(khu['mo_ta'])}</p>
  {_klo_nhan(K.co_anh(khu['anh_nen']), K.co_video(khu['video']))}
  {_klo_anh(khu['anh_nen'], '9:16 dọc (1080×1920)', 'ảnh nền')}
  {_klo_prompt('bg-' + ma, K.prompt_nen(khu), 'ảnh nền ' + khu['ten'])}
  {_klo_video(khu['video'], '9:16 dọc')}
  {npc_html}
  <details class="gop-phan">
    <summary>📦 Prompt vẽ TOÀN BỘ khu {H.escape(khu['ten'])} ({1 + len(khu.get('npc', []))} ảnh)</summary>
    <textarea readonly rows="14" id="klo-{ma}-gop-t">{H.escape(K.build_gop_prompt(khu))}</textarea>
    <div class="row">
      <button class="cp" onclick="cpText('klo-{ma}-gop-t', this)">📋 Copy prompt cả khu</button>
      <button class="dl" onclick="taiTxt('klo-{ma}-gop-t', 'klo-{ma}.txt')">⬇️ .txt</button>
    </div>
  </details>
</article>"""


def _khoai_lac_oa() -> str:
    return f"""
<section class="phan klo" id="phan-khoai-lac-oa">
  <h2>🔞 Khoái Lạc Oa <span class="dem">3 khu · 25 giai nhân · media riêng</span></h2>
  <p class="mota">Khu media riêng cho <b>Khoái Lạc Oa 🔞</b> — <b>không trộn</b> với 14 cảnh trailer.
  Ảnh nền 9:16, chân dung 3:4, video chờ 9:16/3:4. Ảnh/video chưa có thì hiện placeholder gọn,
  không vỡ bố cục. Gắn file thật vào <code>docs/assets/klo/</code> đúng tên bên dưới.</p>
  <div class="klo-note">Prompt ảnh trong khu này dùng đúng khối <b>SHARED ART STYLE 2D eastern fantasy</b>
  mới nhất của Xưởng ảnh. 25 chân dung đều là <b>phụ nữ trưởng thành</b>, tỷ lệ gương mặt tự nhiên,
  không chibi/anime, không chữ/logo/viền khung. Không dùng lại style thủy mặc cũ.</div>
  <div class="klo-legend"><span class="badge chac">✅ Đã có ảnh</span>
    <span class="badge thieu">⬜ Chưa có video (sẵn sàng úp)</span></div>
  {''.join(_klo_khu(k) for k in K.KHU)}
</section>"""


def _muc_luc() -> str:
    dong = []
    for p in V.PHAN_VIDEO:
        con = " · ".join(
            f'<a href="#c-{c["key"]}">{H.escape(c["ten"])}</a>'
            for c in V.canh_cua_phan(p["ma"]))
        dong.append(f"""
<div class="ml-phan">
  <a class="ml-ten" href="#phan-{p['ma']}">{p['icon']} {H.escape(p['ten'])}</a>
  <div class="ml-con">{con}</div>
</div>""")
    klo = " · ".join(
        f'<a href="#klo-{k["ma"]}">{k["icon"]} {H.escape(k["ten"])}</a>' for k in K.KHU)
    dong.append(f"""
<div class="ml-phan">
  <a class="ml-ten" href="#phan-khoai-lac-oa">🔞 Khoái Lạc Oa — media riêng</a>
  <div class="ml-con">{klo}</div>
</div>""")
    return "\n".join(dong)


def _con_thieu() -> str:
    thieu = [c for c in V.CANH_VIDEO if not V.da_co(c)]
    if not thieu:
        return "<p class='ok'>🎉 Đủ 14 ảnh — dựng video được rồi!</p>"
    hang = "".join(
        f"<tr><td>{V.moc_thoi_gian()[c['key']]['bat_dau']}</td>"
        f"<td><code>{c['key']}</code></td><td>{H.escape(c['ten'])}</td>"
        f"<td class='muted'><code>{c['file']}</code></td></tr>" for c in thieu)
    return ("<table><thead><tr><th>mốc</th><th>mã</th><th>cảnh</th><th>lưu là</th></tr></thead>"
            f"<tbody>{hang}</tbody></table>")


def _xem_truoc() -> str:
    """Khối xem trước: video dựng tự động từ 14 ảnh — có trên kho là hiện.

    Không kiểm mỗi đĩa: từ bản chuyển kho, `docs/assets/video/` trong git rỗng.
    """
    if not co_gi("video/xem-truoc.mp4"):
        return ""
    if not all(V.da_co(c) for c in V.CANH_VIDEO):
        return ""
    return f"""
<h2>🎬 Xem trước</h2>
<div class="card">
  <p class="mota">Dựng tự động từ <b>14 ảnh</b> theo đúng timecode và chuyển động camera
  trong bảng bên dưới — <b>{V.mmss(V.tong_giay())}</b>, 720×1280, chưa có nhạc.
  Đây là bản nháp để bạn duyệt bố cục và nhịp; bản cuối dựng trong CapCut sẽ nét hơn
  và có nhạc.</p>
  <video controls playsinline preload="metadata" width="100%"
         style="border-radius:10px;border:1px solid var(--line);display:block;background:#000">
    <source src="{duong_tai_san("video/xem-truoc.mp4")}" type="video/mp4">
    Trình duyệt không phát được video. <a href="{duong_tai_san("video/xem-truoc.mp4")}">Tải về</a>.
  </video>
  <div class="row">
    <a class="dl" href="{duong_tai_san("video/xem-truoc.mp4")}" download>⬇️ Tải video xem trước</a>
  </div>
</div>
"""


def _up_video() -> str:
    """Gửi video intro ngay trên trang: cắt mảnh 8 MB, đẩy lên nhánh tạm."""
    if os.path.exists(INTRO_MP4):
        mb = os.path.getsize(INTRO_MP4) / 1024 / 1024
        hien_tai = (f'<div class="phim-xem"><video controls playsinline preload="metadata" '
                    f'src="{duong_tai_san("video/intro.mp4")}"></video></div>'
                    f'<p class="mota">Đang phát bản <b>{mb:.1f} MB</b> ở đầu game. '
                    f'Chọn video mới để thay.</p>')
    elif co_gi("video/intro.mp4"):
        hien_tai = (f'<div class="phim-xem"><video controls playsinline preload="metadata" '
                    f'src="{duong_tai_san("video/intro.mp4")}"></video></div>'
                    f'<p class="mota">Đang phát bản trên kho ở đầu game. '
                    f'Chọn video mới để thay.</p>')
    else:
        hien_tai = ('<p class="mota">Chưa có video. Chọn video là game tự phát ở màn '
                    'giới thiệu.</p>')
    return f"""
<h2>🎬 Video intro</h2>
<div class="card">
  {hien_tai}
  <p class="mota">Xuất từ CapCut: <b>MP4 · H.264 · 1080×1920</b>. Chạm ô dưới, chọn video.
  Trang tự cắt thành mảnh 8 MB rồi đưa lên; bot ghép lại, nén xuống ~14 MB và đưa vào game.
  Video gốc không nằm trong lịch sử kho.</p>
  <label class="gui-dan" for="f-video">
    <input class="gui-file" type="file" id="f-video" accept="video/*">
    <span class="gui-nhac">📤 Chạm để chọn video — tự cắt mảnh và gửi</span>
  </label>
  <div class="thanh" id="video-thanh" hidden><div class="thanh-ruot" id="video-ruot"></div></div>
  <div class="gui-tt" id="video-tt" hidden></div>
  <p class="muted" style="font-size:12.5px">Cần token GitHub (mục 🔑 bên dưới).
  Video tới khoảng 500 MB; bot xử lý vài phút.</p>
</div>
"""

def build() -> str:
    tong = len(V.CANH_VIDEO)
    co = V.so_da_co()
    khoi = "".join(_the_phan(p) for p in V.PHAN_VIDEO)
    return (TEMPLATE
            .replace("__TONG__", str(tong))
            .replace("__DA_CO__", str(co))
            .replace("__CON__", str(tong - co))
            .replace("__GIAY__", str(V.tong_giay()))
            .replace("__MMSS__", V.mmss(V.tong_giay()))
            .replace("__MUC_LUC__", _muc_luc())
            .replace("__BANG_CANH__", _bang_canh())
            .replace("__BANG_NHAC__", _bang_nhac())
            .replace("__CON_THIEU__", _con_thieu())
            .replace("__PROMPT_TONG__", H.escape(V.build_gop_prompt_tat_ca()))
            .replace("__PROMPT_NHAC__", H.escape(V.prompt_nhac()))
            .replace("__KHOI__", khoi)
            .replace("__KHOAI_LAC_OA__", _khoai_lac_oa())
            .replace("__XEM_TRUOC__", _xem_truoc())
            .replace("__UP_VIDEO__", _up_video()))


TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Xưởng video — Hồng Đức Tu Tiên Lộ</title>
<style>
:root{--bg:#111a2b;--card:#182337;--ink:#e8e6df;--muted:#93a0b8;--gold:#ffd98a;
  --jade:#6fe0c0;--line:#2b3b57;--seal:#a8352a}
*{box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--bg);
  color:var(--ink);margin:0 auto;padding:18px;max-width:760px;line-height:1.55;-webkit-text-size-adjust:100%}
h1{font-size:20px;color:var(--gold);margin:6px 0 2px}
h2{font-size:16px;color:var(--jade);margin:30px 0 6px;display:flex;flex-wrap:wrap;
  gap:8px;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:7px}
p,li,td,th{font-size:13.5px;color:#cbd4e4}
.muted{color:var(--muted)}
code{background:#0a1220;padding:1px 6px;border-radius:4px;color:var(--jade);font-size:12px}
a{color:var(--jade)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}
.dem{font-size:11px;color:var(--muted);background:#0a1220;padding:2px 8px;border-radius:99px}
.mota{font-size:12.5px;color:var(--muted);margin:4px 0 10px}
.ok{color:#7fe0a8}
table{width:100%;border-collapse:collapse;margin:8px 0;font-size:12.5px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line)}
th{color:var(--muted);font-weight:600;font-size:11.5px;text-transform:uppercase;letter-spacing:.5px}
.phan{margin:34px 0}
.phan>h2{font-size:18px;color:var(--gold);border-bottom:2px solid var(--line);
  padding-bottom:8px;margin-top:38px}
.phan>.mota{font-size:13px;color:var(--muted);margin:6px 0 4px}
.klo{border-top:2px solid #5a2b43;padding-top:8px}
.klo>h2{color:#ffb3c8;border-bottom-color:#5a2b43}
.klo-note{margin:10px 0 4px;padding:9px 11px;border:1px solid #5a2b43;border-radius:9px;
  background:#211522;color:#e7c7d4;font-size:12.5px}
.klo-legend{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 2px}
.klo-khu{background:#1d1725;border:1px solid #4a2b3d;border-radius:12px;padding:13px;
  margin:14px 0;border-left:3px solid #b05a7a}
.klo-khu>header{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:14px}
.klo-status{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.klo-anh{position:relative;width:100%;max-width:230px;aspect-ratio:var(--klo-ti-le,9/16);
  margin:8px auto 5px;border:1px solid var(--line);border-radius:9px;overflow:hidden;
  background:linear-gradient(160deg,#2a1b2b,#120d18)}
.klo-anh img{width:100%;height:100%;object-fit:cover;display:block}
.klo-anh [hidden]{display:none!important}
.klo-anh-cho{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  padding:10px;text-align:center;font-size:11.5px;line-height:1.45;color:#c9a9ba}
.klo-file{font-size:11px;color:var(--muted);text-align:center;line-height:1.5}
.klo-file code{font-size:10.5px}
.klo-video-cho{margin:8px 0;padding:9px 10px;border:1px dashed #5a3b4d;border-radius:8px;
  background:#160f1c;font-size:11.5px;line-height:1.5;color:#c9a9ba}
.klo-video-xem{display:block;width:100%;max-width:260px;margin:8px auto;border-radius:9px;
  border:1px solid var(--line);background:#000}
.klo-phu{font-size:13px;color:#ffb3c8;margin:18px 0 6px}
.klo-npc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;
  margin:8px 0}
.klo-npc{min-width:0;padding:10px;border:1px solid #3d2a3b;border-radius:10px;background:#160f1c}
.klo-npc .klo-anh{max-width:none;aspect-ratio:3/4;margin:6px 0}
.klo-npc-ten{font-size:13px;font-weight:600;color:var(--ink)}
.klo-npc-mo{font-size:11px;color:var(--muted);margin:2px 0 4px}
.klo-npc-pc{font-size:10.5px;line-height:1.45;color:#b9a8b7;margin:0 0 4px}
.klo-npc .gop-phan{margin:8px 0 6px}
details.gop,details.gop-phan,details.phu{margin:10px 0 16px;border:1px solid var(--line);
  border-radius:10px;background:#0e1726;padding:10px 12px}
details.gop summary,details.gop-phan summary,details.phu summary{color:var(--jade);font-size:13px;
  font-weight:600;padding:2px 0;cursor:pointer}
details.gop-phan{margin:14px 0 22px;background:#101c2e;border-color:#31456a}
details.phu{margin:8px 0 0;background:#0b1420}
.ds-anh{display:flex;flex-direction:column;gap:12px}
.muc-luc{background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:12px 14px;margin:14px 0}
.ml-phan{margin:9px 0}
.ml-ten{color:var(--gold);font-weight:600;font-size:13.5px;text-decoration:none}
.ml-con{font-size:12.5px;margin:3px 0 0 4px;line-height:1.9}
.ml-con a{color:#9fb2cf;text-decoration:none;border-bottom:1px dotted #3d5170}
.ml-con a:hover{color:var(--jade)}
.canh{background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:13px;margin:12px 0;border-left:3px solid var(--jade)}
.canh.done{border-left-color:#2f8f5a;opacity:.78}
.canh header{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:14px}
.so{font-size:11px;color:#3a2600;background:var(--gold);padding:2px 7px;border-radius:99px;font-weight:700}
.ratio{font-size:11px;color:var(--muted);background:#0a1220;padding:2px 8px;border-radius:99px}
.badge{font-size:11px;padding:2px 8px;border-radius:99px}
.badge.chac{background:#12351f;color:#7fe0a8}
.badge.thieu{background:#2a150d;color:#ffb98a}
.meta{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12px;color:var(--muted);margin:8px 0}
.meta .k,.chu .k{color:#7f8ca3}
.chu{font-size:12.5px;margin:6px 0;color:#e4d9b8}
.xem{width:100%;max-width:240px;display:block;margin:8px 0;border-radius:8px;
  border:1px solid var(--line)}
textarea{width:100%;font-size:12.5px;line-height:1.5;background:#0a1220;color:#dfe7f5;
  border:1px solid var(--line);border-radius:8px;padding:10px;resize:vertical;
  font-family:ui-monospace,Menlo,monospace}
button{font-family:inherit;font-size:13.5px;font-weight:600;border:0;border-radius:9px;
  padding:10px 14px;cursor:pointer}
.row{display:flex;gap:8px;margin-top:8px}
.cp{flex:1;background:linear-gradient(135deg,#f7b32b,#ffd166);color:#3a2600}
.cp.done{background:#2f8f5a;color:#eafff3}
.dl{background:#1d2b45;color:var(--gold);border:1px solid #4a628c;padding:10px 14px;
  border-radius:9px;font-size:13px;font-weight:600;text-decoration:none;cursor:pointer}
.big{display:block;text-align:center;margin:10px 0;border-style:dashed}
.steps li{margin:7px 0}
.tha{display:flex;flex-direction:column;align-items:center;gap:6px;margin-top:12px;
 padding:26px 14px;border:2px dashed var(--line);border-radius:12px;cursor:pointer;
 background:#0e1726;text-align:center;transition:border-color .15s,background .15s}
.tha:hover,.tha.hot{border-color:var(--jade);background:#101f33}
.tha:focus-visible{outline:2px solid var(--jade);outline-offset:2px}
.tha input{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.tha-icon{font-size:26px;line-height:1}
.tha-chu{font-size:14px;color:var(--jade)}
.tha-chu small{color:var(--muted);font-size:12px}
.thanh{margin-top:12px;height:8px;border-radius:99px;background:#0a1220;overflow:hidden}
.thanh-ruot{height:100%;width:0;border-radius:99px;
 background:linear-gradient(90deg,var(--jade),#7fe0a8);transition:width .25s}
.phim-xem video{width:100%;max-width:300px;border-radius:10px;border:1px solid var(--line);
 display:block;background:#000}
.gui-o{margin-top:10px;border:1px solid var(--line);border-radius:10px;padding:10px;background:#0e1726}
.gui-dan{display:block;position:relative;border:2px dashed var(--line);border-radius:9px;
  padding:18px 12px;text-align:center;color:var(--muted);cursor:pointer}
.gui-dan:hover,.gui-dan.act{border-color:var(--jade);color:var(--jade)}
.gui-file{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;
  -webkit-appearance:none;font-size:0}
.gui-nhac,.gui-xem{pointer-events:none}
.gui-xem{max-width:100%;max-height:260px;border-radius:8px;display:block;margin:0 auto}
.gui-gui{flex:1;background:linear-gradient(135deg,#f7b32b,#ffd166);color:#3a2600}
a.gui-gui{display:block;text-align:center;text-decoration:none;padding:10px 14px;border-radius:9px;font-size:13.5px;font-weight:600}
.gui-gui:disabled{opacity:.45;cursor:not-allowed}
.gui-hang{display:flex;gap:8px;margin-top:8px}
.gui-kt{flex:0 0 auto;background:#1d2b45;color:var(--jade);border:1px solid #4a628c;
  font-size:13px;font-weight:600}
.gui-kt:hover{background:#243757;border-color:var(--jade)}
.gui-kt.dang{opacity:.6;cursor:wait}
.gui-game{max-width:100%;max-height:280px;border-radius:8px;display:block;margin:8px auto 0;
  border:1px solid var(--line)}
.gui-tt{margin-top:7px;font-size:12.5px}
.nhac-cho{margin:12px 0;padding:10px 12px;border-radius:10px;background:#16233a;
  border:1px solid #2c4468;font-size:13px}
.nhac-cho .ok{display:block;color:#7fe0b0;margin:3px 0}
.nhac-cho .warn{display:block;color:#ffcf7a;margin:3px 0}
.gui-tt .ok,.gui-tt .warn,.gui-tt .muted{display:block;padding:8px 10px;border-radius:8px}
.gui-tt .ok{background:#12351f;color:#7fe0a8}
.gui-tt .warn{background:#2a150d;color:#ffb98a}
.gui-tt .muted{background:#0a1220;color:var(--muted)}
.hang-loat{margin-top:10px}
.hang-loat .gui-dan{padding:26px 12px}
.lo-ds{margin:8px 0 0;font-size:12.5px;color:var(--muted)}
.lo-ds div{padding:3px 0;border-bottom:1px solid #1a2740}
.lo-ds .ok{color:#7fe0a8}
.lo-ds .warn{color:#ffb98a}
.nav-noi{position:fixed;right:12px;bottom:16px;display:flex;flex-direction:column;gap:8px;z-index:80}
.nav-noi a{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-size:20px;line-height:1;text-decoration:none;background:rgba(29,43,69,.92);border:1px solid #4a628c;
  color:#ffd98a;box-shadow:0 2px 10px rgba(0,0,0,.45);-webkit-tap-highlight-color:transparent}
.nav-noi a:active{background:#2b3d5c}
</style>
</head>
<body>
<a id="dau-trang"></a>

<h1>Xưởng video</h1>
<div id="nhac-cho" class="nhac-cho" hidden></div>
<p class="muted">Hồng Đức Tu Tiên Lộ · trailer intro <b>__GIAY__ giây</b> (<b>__MMSS__</b>) ·
<b>__TONG__</b> cảnh · đã có <b>__DA_CO__</b>, còn thiếu <b>__CON__</b>.</p>

__XEM_TRUOC__

__UP_VIDEO__

<h2>⚡ Cách làm</h2>
<div class="card">
  <ol class="steps">
    <li><b>Kết nối GitHub</b> (một lần): dán token ở mục <b>🔑 Kết nối GitHub</b> bên dưới.</li>
    <li><b>Vẽ ảnh</b>: bấm <b>📋 Copy prompt tổng</b> (một lần cho cả 14 ảnh) hoặc copy
        prompt từng cảnh. Dán vào AI tạo ảnh. <b>Tỉ lệ bắt buộc 9:16 dọc</b> — không phải 3:4.</li>
    <li><b>Gửi ảnh</b>: ngay trên mỗi thẻ cảnh có ô <b>📤 Chạm để chọn ảnh</b> —
        chọn ảnh trong thư viện là trang tự nén rồi gửi lên, <b>không cần đặt tên,
        không cần mở Issue</b>.</li>
    <li><b>Dựng trong CapCut</b>: theo bảng thời gian bên dưới — mỗi cảnh đúng số giây,
        camera theo cột "camera", chuyển cảnh theo cột "chuyển cảnh".</li>
    <li><b>Xuất file</b>: MP4, H.264, 1080×1920, 30fps, 8–10 Mbps, <b>dưới 15 MB</b>.</li>
  </ol>
  <p class="muted" style="font-size:12.5px">Ảnh trailer <b>không dùng chung</b> với ảnh trong game.
  Ảnh game là thẻ 3:4 chừa chỗ cho chữ; ảnh trailer là khung 9:16 điện ảnh.
  Cắt ảnh game ra làm trailer sẽ mất bố cục và lộ khung.</p>
</div>

<h2>📤 Gửi ảnh</h2>
<div class="card">
  <p class="mota">Mỗi thẻ cảnh có ô <b>📤 Chạm để chọn ảnh</b>. Chọn ảnh là gửi luôn —
  trang nén trên máy rồi đưa lên đúng tên file.</p>
  <p class="mota">Gửi nhiều ảnh: bấm nút <b>📤 Gửi ảnh cho CẢ PHẦN</b> ở đầu mỗi phần,
  chọn ảnh <b>đúng thứ tự</b> như danh sách mã. Không cần đổi tên ảnh.</p>
  <p class="muted" style="font-size:12.5px">Ảnh đi qua một nhánh tạm; bot xử lý xong chỉ giữ
  bản cuối trong <code>docs/assets/video/</code>.</p>
</div>

<div class="card" id="ket-noi">
  <p class="mota" style="margin-bottom:6px"><b>🔑 Kết nối GitHub (bắt buộc để gửi)</b> —
  dán token một lần, dùng chung cho cả Xưởng ảnh, Xưởng âm thanh và Xưởng video trên
  cùng tên miền này. Quyền cần: <b>Contents = Read and write</b>. Token chỉ lưu trong
  trình duyệt này, không gửi đi đâu ngoài GitHub.</p>
  <input id="gh-token" type="password" autocomplete="off" spellcheck="false"
         placeholder="github_pat_… hoặc ghp_… (quyền: Contents = Read and write)"
         style="width:100%;font-size:13px;padding:9px 10px;border-radius:8px;border:1px solid var(--line);background:#0a1220;color:#dfe7f5">
  <div class="row" style="margin-top:8px">
    <button type="button" class="gui-kt" onclick="ghLuuToken()">💾 Lưu &amp; kiểm tra</button>
    <button type="button" class="gui-kt" onclick="ghQuenToken()">🗑️ Quên token</button>
    <a class="dl" style="text-decoration:none" target="_blank"
       href="https://github.com/settings/personal-access-tokens/new?name=xuong-video&amp;description=Video%20intro&amp;contents=write">🔗 Tạo token</a>
  </div>
  <div class="gui-tt" id="gh-tt" hidden></div>
</div>

<h2>🎯 Prompt TỔNG — dán 1 lần, vẽ cả 14 ảnh</h2>
<div class="card">
  <p class="mota">Dán nguyên khối này vào AI chat. Nó vẽ lần lượt từng cảnh, đúng thứ tự video.
  Nếu AI dừng giữa chừng, nhắn <b>"tiếp tục"</b> để lấy phần còn lại.</p>
  <textarea readonly rows="14" id="tong-t">__PROMPT_TONG__</textarea>
  <div class="row">
    <button class="cp" onclick="cpText('tong-t', this)">📋 Copy prompt tổng</button>
    <button class="dl" onclick="taiTxt('tong-t', 'prompt-tong-trailer.txt')">⬇️ .txt</button>
  </div>
</div>

<h2>🎵 Prompt nhạc nền</h2>
<div class="card">
  <p class="mota">Mô tả nhạc khớp đúng nhịp 72 giây của trailer. Dùng để tìm nhạc có sẵn
  hoặc đưa cho công cụ tạo nhạc.</p>
  <textarea readonly rows="12" id="nhac-t">__PROMPT_NHAC__</textarea>
  <div class="row">
    <button class="cp" onclick="cpText('nhac-t', this)">📋 Copy prompt nhạc</button>
    <button class="dl" onclick="taiTxt('nhac-t', 'prompt-nhac.txt')">⬇️ .txt</button>
  </div>
  __BANG_NHAC__
</div>

<h2>🗺️ Mục lục</h2>
<div class="muc-luc">
__MUC_LUC__
</div>

<h2>📋 Bảng dựng — thời gian từng cảnh</h2>
<div class="card">
  <p class="mota">Cộng lại đúng <b>__GIAY__ giây</b>. Đây là bảng để dựng trong CapCut.</p>
  __BANG_CANH__
</div>

<h2>📥 Ảnh còn thiếu</h2>
<div class="card">
  __CON_THIEU__
</div>

<h2>🎨 Prompt theo phần · từng cảnh</h2>
<p class="muted" style="font-size:12.5px">Mỗi phần có prompt gộp <b>toàn phần</b>; mỗi cảnh có prompt
<b>riêng</b> kèm timecode, camera và chữ trên hình.</p>
__KHOI__

__KHOAI_LAC_OA__

<h2>📌 Ghi chú dựng phim</h2>
<div class="card">
  <ul>
    <li><b>Nhịp</b>: chậm ở 15 giây đầu, bùng ở cảnh tiên giới (0:15), lặng trước tiêu đề (0:56).</li>
    <li><b>Cắt thẳng</b> ở các chỗ đánh dấu — đừng dùng dissolve hết, sẽ mất lực.</li>
    <li><b>Ken Burns</b>: mỗi ảnh phóng 105–118% và dịch chậm. Ảnh đứng yên trông như slide.</li>
    <li><b>Chữ</b>: font serif nét mảnh (Noto Serif, Playfair Display). Cỡ nhỏ, nhiều khoảng trống.</li>
    <li><b>Bản quyền</b>: cuối video ghi <i>"Đồng nhân lấy bối cảnh Phàm Nhân Tu Tiên."</i></li>
  </ul>
</div>

<script src="../assets/tai-san.js"></script>
<script src="../assets/xuong-gui.js"></script>
<script>
/* ===== Gửi ảnh/video lên nhánh tạm (XG) ===== */
const GH_REPO='huuducbkb/game-hong-duc-lam';
/* Nguồn sự thật là danh mục trên kho, không phải git: từ 2026-12-16
   video nằm trên Hugging Face, docs/assets/video/ trong git chỉ còn .gitkeep. */
const DANH_MUC='../assets/tai-san-co-gi.json';
const TS={tep:new Set(), bam:{}, cap_nhat:''};
let tsLuc=0;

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
  const el=document.getElementById(id);
  const txt=(el.value!==undefined?el.value:el.textContent)||'';
  const blob=new Blob([txt],{type:'text/plain;charset=utf-8'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob); a.download=ten||'prompt.txt';
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),4000);
}

function ghHienTT(el, loai, html){
  if(!el) return;
  el.hidden=false;
  el.innerHTML = `<span class="${loai}">${html}</span>`;
}

/* taiSan() chỉ đổi gốc khi đường dẫn có "assets/" — nên luôn dựng từ đó. */
function taiSanDuong(trongAssets){
  const duong='assets/'+trongAssets;
  return window.taiSan ? window.taiSan(duong) : '../'+duong;
}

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

async function kiemTraAnh(hop, imLang){
  const tenFile=hop.dataset.file;
  const tt=hop.querySelector('.gui-tt');
  const nut=hop.querySelector('.gui-kt');
  const im=hop.querySelector('.gui-game');
  if(nut) nut.classList.add('dang');
  if(!imLang) ghHienTT(tt,'muted','Đang đọc danh mục tài nguyên…');
  try{
    await napDanhMuc();
    const trong='video/'+tenFile;
    if(!TS.tep.has(trong)){
      im.hidden=true; im.removeAttribute('src');
      ghHienTT(tt,'muted','⬜ Chưa có trên trang. Chọn ảnh để gửi — trang tự báo khi ảnh lên (bot cần ~1–2 phút).');
      return {co:false};
    }
    const bam=TS.bam[trong]||TS.cap_nhat||'';
    im.src=taiSanDuong(trong)+(bam?'?v='+bam:'');
    im.hidden=false;
    const the=hop.closest('article');
    if(the){
      the.classList.add('done');
      const nh=the.querySelector('header .badge');
      if(nh){ nh.className='badge chac'; nh.textContent='✅ đã có'; }
    }
    ghHienTT(tt,'ok',`✅ Đã lên trang · <code>${bam}</code> — ảnh dưới là bản trên kho.`);
    return {co:true};
  }catch(e){
    ghHienTT(tt,'warn',`⚠️ Không kiểm tra được: ${e}`);
    return {co:null};
  }finally{
    if(nut) nut.classList.remove('dang');
  }
}

/* Mở trang là chỉnh nhãn ✅/⬜ theo danh mục thật. */
async function capNhatNhan(){
  try{ await napDanhMuc(true); }catch(e){ return; }
  document.querySelectorAll('article .gui-o[data-file]').forEach(hop=>{
    const the=hop.closest('article');
    const nh=the && the.querySelector('header .badge');
    if(!nh) return;
    const co=TS.tep.has('video/'+hop.dataset.file);
    the.classList.toggle('done',co);
    nh.className='badge '+(co?'chac':'thieu');
    nh.textContent=co?'✅ đã có':'⬜ còn thiếu';
  });
}

function ghToken(){ return XG.token(); }

async function ghLuuToken(){
  const inp=document.getElementById('gh-token');
  const tt=document.getElementById('gh-tt');
  const t=(inp.value||'').trim() || ghToken();
  if(!t){ XG.hienTT(tt,'warn','⚠️ Chưa dán token.'); return; }
  XG.hienTT(tt,'muted','Đang kiểm tra token…');
  try{
    const j=await XG.kiemToken(t);
    XG.luuToken(t);
    if(inp) inp.value='';
    XG.hienTT(tt,'ok',`✅ Đã kết nối <b>${j.full_name}</b>. Giờ chạm ô 📤 để gửi ảnh hoặc video.`);
  }catch(e){ XG.hienTT(tt,'warn','⚠️ '+XG.loi(e)); }
}

function ghQuenToken(){
  XG.quenToken();
  const inp=document.getElementById('gh-token'); if(inp) inp.value='';
  XG.hienTT(document.getElementById('gh-tt'),'muted','Đã quên token trong trình duyệt này.');
}

async function guiAnhMot(hop, file){
  const tt=hop.querySelector('.gui-tt');
  const key=hop.dataset.key;
  if(!ghToken()){ XG.hienTT(tt,'warn','⚠️ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.'); return; }
  try{
    XG.hienTT(tt,'muted','Đang chuẩn bị…');
    const shaTruoc=await shaTep(hop.dataset.file);
    choThem(key, hop.dataset.file, shaTruoc);
    const nhanh=await XG.taoNhanh();
    await XG.guiAnh(nhanh, file, key, m=>XG.hienTT(tt,'muted',m));
    await XG.baoXong(nhanh,'xuong-inbox');
    const inp=hop.querySelector('.gui-file'); if(inp) inp.value='';
    XG.hienTT(tt,'muted','⏳ Đã gửi. Bot đang xử lý — trang tự báo khi ảnh lên trang.');
    theoDoiMot(hop, shaTruoc);
  }catch(e){ XG.hienTT(tt,'warn','⚠️ '+XG.loi(e)); }
}

async function guiNhom(inp, keys, ds, tt){
  const khu=inp.closest('.phan');
  if(!tt){ tt=document.createElement('div'); tt.className='gui-tt'; khu.prepend(tt); }
  if(!ghToken()){ XG.hienTT(tt,'warn','⚠️ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.'); return; }
  try{
    const hops=keys.map(k=>document.querySelector(`.gui-o[data-key="${k}"]`)).filter(Boolean);
    const shasTruoc={};
    for(const hop of hops){
      shasTruoc[hop.dataset.key]=await shaTep(hop.dataset.file);
      choThem(hop.dataset.key, hop.dataset.file, shasTruoc[hop.dataset.key]);
    }
    const nhanh=await XG.taoNhanh();
    for(let i=0;i<ds.length;i++){
      XG.hienTT(tt,'muted',`Đang gửi ${i+1}/${ds.length}: <code>${keys[i]}</code>…`);
      await XG.guiAnh(nhanh, ds[i], keys[i]);
    }
    await XG.baoXong(nhanh,'xuong-inbox');
    inp.value='';
    XG.hienTT(tt,'muted',`⏳ Đã gửi ${ds.length} ảnh. Bot đang xử lý — trang tự báo từng thẻ.`);
    theoDoiNhom(tt, hops, shasTruoc);
  }catch(e){ XG.hienTT(tt,'warn','⚠️ '+XG.loi(e)); }
}

async function guiVideo(file){
  const tt=document.getElementById('video-tt');
  const thanh=document.getElementById('video-thanh');
  const ruot=document.getElementById('video-ruot');
  if(!ghToken()){ XG.hienTT(tt,'warn','⚠️ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.'); return; }
  if(!file) return;
  if(thanh){ thanh.hidden=false; if(ruot) ruot.style.width='5%'; }
  try{
    const nhanh=await XG.taoNhanh();
    await XG.guiVideo(nhanh, file, m=>{
      XG.hienTT(tt,'muted',m);
      if(ruot) ruot.style.width=Math.min(95, parseFloat(ruot.style.width||'5')+7)+'%';
    });
    if(ruot) ruot.style.width='100%';
    XG.hienTT(tt,'ok','✅ Đã gửi video. Bot ghép, nén rồi đưa vào game — chờ vài phút rồi tải lại trang.');
    const inp=document.getElementById('f-video'); if(inp) inp.value='';
  }catch(e){ XG.hienTT(tt,'warn','⚠️ '+XG.loi(e)); if(ruot) ruot.style.width='0'; }
}

/* ---- Nhớ ảnh đang chờ: mở lại trang là biết kết quả, kể cả đã đóng tab ---- */
const CHO_KHOA='hdttl_cho_video';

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
    const sha=await shaTep(muc.file);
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
    phan.push(`<span class="ok">🔔 ${daVao.length} ảnh gửi lúc ${gioLuc(daVao[0].luc)} đã lên trang: <code>${daVao.map(m=>m.ma).join(', ')}</code></span>`);
  }
  const tre=conLai.filter(m=>Date.now()-m.luc > 15*60*1000);
  if(tre.length){
    phan.push(`<span class="warn">⚠️ ${tre.length} ảnh gửi từ lâu vẫn chưa lên trang: ${tre.map(m=>`${m.ma} (${gioLuc(m.luc)})`).join(', ')} — bấm 🔄 Kiểm tra ở thẻ đó hoặc xem tab Actions.</span>`);
  }
  if(!phan.length) return;
  khung.innerHTML=phan.join('');
  khung.hidden=false;
}

/* ---- Tự theo dõi: gửi xong thì tự báo "đã lên trang", không cần bấm ---- */
const HAN_THEO_DOI = 10*60*1000;   // 10 phút

function demGiay(bd){ return Math.round((Date.now()-bd)/1000); }

async function shaTep(tenFile){
  try{ await napDanhMuc(); }catch(e){ return ''; }
  const trong='video/'+tenFile;
  return TS.tep.has(trong) ? (TS.bam[trong]||TS.cap_nhat||'co') : '';
}

async function theoDoiMot(hop, shaTruoc){
  const tt=hop.querySelector('.gui-tt');
  const bd=Date.now();
  while(Date.now()-bd < HAN_THEO_DOI){
    await new Promise(r=>setTimeout(r,10000));
    const sha=await shaTep(hop.dataset.file);
    if(sha && sha!==shaTruoc){ choXoa(hop.dataset.key); await kiemTraAnh(hop,true); return true; }
    XG.hienTT(tt,'muted',`⏳ Bot đang xử lý · ${demGiay(bd)}s — trang tự báo, không cần bấm.`);
  }
  XG.hienTT(tt,'warn','⚠️ Quá 10 phút chưa thấy cập nhật. Bấm 🔄 Kiểm tra, hoặc xem tab Actions xem bot có lỗi.');
  return false;
}

async function theoDoiNhom(tt, hops, shasTruoc){
  const bd=Date.now();
  const con=new Set(hops.map(h=>h.dataset.key));
  const theoKey={}; hops.forEach(h=>{ theoKey[h.dataset.key]=h; });
  while(con.size && Date.now()-bd < HAN_THEO_DOI){
    await new Promise(r=>setTimeout(r,10000));
    for(const k of [...con]){
      const hop=theoKey[k];
      const sha=await shaTep(hop.dataset.file);
      if(sha && sha!==(shasTruoc[k]||'')){ con.delete(k); choXoa(k); await kiemTraAnh(hop,true); }
    }
    if(con.size) XG.hienTT(tt,'muted',
      `⏳ Bot đang xử lý · ${hops.length-con.size}/${hops.length} ảnh đã lên trang · ${demGiay(bd)}s`);
  }
  if(con.size) XG.hienTT(tt,'warn',
    `⚠️ Còn ${con.size}/${hops.length} ảnh chưa thấy cập nhật sau 10 phút — bấm 🔄 Kiểm tra ở thẻ đó.`);
  else XG.hienTT(tt,'ok',`✅ Cả ${hops.length} ảnh đã lên trang.`);
}

function khoiTaoKiemTra(){
  capNhatNhan();
  kiemChoCu();
  document.querySelectorAll('[data-kiem]').forEach(nut=>{
    nut.addEventListener('click',()=>kiemTraAnh(nut.closest('.gui-o'), false));
  });
  document.querySelectorAll('.gui-file[data-key]').forEach(inp=>{
    inp.addEventListener('change',()=>{
      const hop=inp.closest('.gui-o');
      if(hop && inp.files && inp.files[0]) guiAnhMot(hop, inp.files[0]);
    });
  });
  document.querySelectorAll('.gui-file[data-nhom]').forEach(inp=>{
    inp.addEventListener('change',()=>{
      const keys=(inp.dataset.keys||'').split(',').filter(Boolean);
      const ds=[...(inp.files||[])];
      if(!ds.length) return;
      if(ds.length!==keys.length){
        const tt=document.createElement('div'); tt.className='gui-tt';
        tt.innerHTML=`<span class="warn">⚠️ Phần có ${keys.length} ảnh nhưng bạn chọn ${ds.length}. Chọn lại đủ ${keys.length} ảnh đúng thứ tự.</span>`;
        inp.closest('.phan').prepend(tt);
        return;
      }
      guiNhom(inp, keys, ds, null);
    });
  });
  const fv=document.getElementById('f-video');
  if(fv) fv.addEventListener('change',()=>{ if(fv.files && fv.files[0]) guiVideo(fv.files[0]); });
}

document.addEventListener('DOMContentLoaded',khoiTaoKiemTra);
</script>
<a id="cuoi-trang"></a>
<div class="nav-noi">
  <a href="#" onclick="window.scrollTo({top:0,behavior:'smooth'});return false" title="Lên đầu trang" aria-label="Lên đầu trang">⬆︎</a>
  <a href="#" onclick="window.scrollTo({top:document.documentElement.scrollHeight,behavior:'smooth'});return false" title="Xuống cuối trang" aria-label="Xuống cuối trang">⬇︎</a>
</div>
</body></html>
"""


def build_va_ghi() -> str:
    """Dựng trang và ghi ra đĩa. Trả đường dẫn file."""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    os.makedirs(V.VIDEO_DIR, exist_ok=True)
    html = "\n".join(line.rstrip() for line in build().splitlines()) + "\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    return OUT


if __name__ == "__main__":
    duong_dan = build_va_ghi()
    print(f"Đã dựng {duong_dan}")
    print(f"  {len(V.CANH_VIDEO)} cảnh · {V.tong_giay()}s · đã có {V.so_da_co()} ảnh")
