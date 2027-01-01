#!/usr/bin/env python3
"""Dựng Xưởng VIDEO tĩnh cho GitHub Pages: docs/xuong-video/index.html.

Trang chỉ còn mục **Khoái Lạc Oa 🔞**:
  · 3 khu: Thanh Âm quán, Đổ phường, Di Hồng Viện
  · 3 ảnh nền 9:16 + 25 chân dung 3:4 + 25 slot video chờ
  · prompt ảnh lấy từ `tools/xuong/xuong_khoai_lac.py` (SHARED ART STYLE mới nhất)

Bản trailer cũ (14 cảnh) đã lưu ở `tools/luu-tru/xuong-video-trailer/`.

Chạy: python3 tools/xuong/build_xuong_video.py
"""

from __future__ import annotations

import html as H
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "xuong"))

import xuong_khoai_lac as K  # noqa: E402
import taq_album as TAQ_ALBUM_MOD  # noqa: E402
from game import engine as E  # noqa: E402

OUT = os.path.join(ROOT, "docs", "xuong-video", "index.html")

GH_UP = "https://github.com/huuducbkb/game-hong-duc-lam/upload/main/docs/assets/klo"
TAQ_ALBUM = TAQ_ALBUM_MOD.manifest_tu_thu_muc(os.path.join(ROOT, "docs", "assets", "klo"))

# 4 món đặc biệt có album Xuân Thu Đồ riêng theo từng tiểu nhị.
TAQ_DAC_BIET = ("goi_ngo_sen", "pho_ga", "ruou_bau_da", "nem_cong")
TAQ_XTD_THU_MUC = os.path.join(ROOT, "docs", "assets", "klo", "xuan-thu-do")


def _klo_nhan(co_anh: bool, co_video: bool, slot: str) -> str:
    a = ("<span class='badge chac' data-klo-badge='anh'>✅ Đã có ảnh</span>" if co_anh
         else "<span class='badge thieu' data-klo-badge='anh'>⬜ Chưa có ảnh</span>")
    v = ("<span class='badge chac' data-klo-badge='video'>✅ Đã có video</span>" if co_video
         else "<span class='badge thieu' data-klo-badge='video'>⬜ Chưa có video (sẵn sàng úp)</span>")
    return f"<div class='klo-status' data-klo-slot='{H.escape(slot)}'>{a}{v}</div>"


def _klo_up_anh(file: str, slot: str, ti_le: str) -> str:
    ten = os.path.basename(file)
    ti_le_so = "9/16" if ti_le.startswith("9:16") else "3/4"
    return f"""
  <div class="klo-up" data-klo-up="anh" data-klo-slot="{H.escape(slot)}"
       data-klo-file="{H.escape(ten)}" data-klo-ti-le="{ti_le_so}"
       data-klo-src="{H.escape(K.duong_anh(file))}">
    <label class="klo-up-nut">📤 Úp ảnh
      <input type="file" accept="image/jpeg,image/png,image/webp" data-klo-input="anh">
    </label>
    <div class="gui-hang">
      <button class="gui-kt" type="button" onclick="kloKiemTra(this.closest('[data-klo-up]'))"
              title="Kiểm tra file, tên slot, định dạng và tỷ lệ khung hình">🔄 Kiểm tra</button>
    </div>
    <div class="klo-kt-tt" hidden></div>
    <div class="klo-up-tt" hidden></div>
    <div class="klo-thanh" hidden><div class="klo-thanh-ruot"></div></div>
    <div class="klo-up-dich">Đích: <code>docs/assets/klo/{H.escape(ten)}</code> ·
      <a href="{GH_UP}" target="_blank" rel="noopener">Mở GitHub ↗</a></div>
  </div>"""


def _klo_up_video(base: str, slot: str, ti_le: str) -> str:
    ten = os.path.basename(base)
    ti_le_so = "9/16" if ti_le.startswith("9:16") else "3/4"
    return f"""
  <div class="klo-up" data-klo-up="video" data-klo-slot="{H.escape(slot)}"
       data-klo-file="{H.escape(ten)}" data-klo-ti-le="{ti_le_so}"
       data-klo-src-mp4="{H.escape(K.duong_video(base, 'mp4'))}"
       data-klo-src-webm="{H.escape(K.duong_video(base, 'webm'))}">
    <label class="klo-up-nut">📤 Úp video
      <input type="file" accept="video/mp4,video/webm" data-klo-input="video">
    </label>
    <div class="gui-hang">
      <button class="gui-kt" type="button" onclick="kloKiemTra(this.closest('[data-klo-up]'))"
              title="Kiểm tra file, tên slot, định dạng và tỷ lệ khung hình">🔄 Kiểm tra</button>
    </div>
    <div class="klo-kt-tt" hidden></div>
    <div class="klo-up-tt" hidden></div>
    <div class="klo-thanh" hidden><div class="klo-thanh-ruot"></div></div>
    <div class="klo-up-dich">Đích: <code>docs/assets/klo/{H.escape(ten)}.mp4</code> hoặc
      <code>.webm</code> · <a href="{GH_UP}" target="_blank" rel="noopener">Mở GitHub ↗</a></div>
  </div>"""


def _klo_anh(file: str, ti_le: str, cho: str, slot: str) -> str:
    co = K.co_anh(file)
    if co:
        inner = (f'<img data-klo-anh-img src="{K.duong_anh(file)}" alt="" loading="lazy" '
                 'onerror="this.hidden=true;this.nextElementSibling.hidden=false">')
        span = f'<span class="klo-anh-cho" data-klo-anh-cho hidden>⬜ Chưa tải được ảnh<br>{H.escape(cho)}</span>'
    else:
        inner = ""
        span = f'<span class="klo-anh-cho" data-klo-anh-cho>⬜ Chưa có ảnh<br>{H.escape(cho)}</span>'
    ti_le_css = "9/16" if ti_le.startswith("9:16") else "3/4"
    return (f'<div class="klo-anh" data-klo-anh-khung style="--klo-ti-le:{ti_le_css}">{inner}{span}</div>'
            f'<div class="klo-file"><code>{H.escape(file)}</code> · {H.escape(ti_le)}</div>'
            + _klo_up_anh(file, slot, ti_le))


def _klo_video(base: str, ti_le: str, slot: str) -> str:
    if K.co_video(base):
        mp4 = K.duong_video(base, "mp4")
        webm = K.duong_video(base, "webm")
        hien = (f'<div class="klo-video-khung" data-klo-video-khung>'
                f'<video class="klo-video-xem" data-klo-video-xem controls playsinline preload="metadata">'
                f'<source src="{mp4}" type="video/mp4"><source src="{webm}" type="video/webm">'
                f'</video></div><div class="klo-file">Video: <code>{H.escape(base)}.mp4/webm</code> · {H.escape(ti_le)}</div>')
    else:
        hien = (f'<div class="klo-video-khung" data-klo-video-khung>'
                f'<div class="klo-video-cho" data-klo-video-cho>🎬 <b>Chưa có video (sẵn sàng úp)</b> · '
                f'<code>{H.escape(base)}.mp4/webm</code> · {H.escape(ti_le)}</div></div>')
    return hien + _klo_up_video(base, slot, ti_le)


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
      {_klo_nhan(K.co_anh(npc['anh']), K.co_video(npc['video']), 'npc-' + nma)}
      {_klo_anh(npc['anh'], '3:4 dọc (900×1200)', 'chân dung', 'npc-' + nma)}
      <div class="klo-npc-ten">#{npc.get('so', '')} · {H.escape(npc['ten'])}</div>
      <div class="klo-npc-mo">{H.escape(npc['chung_toc'])} · {H.escape(npc['tinh_cach'])} · {H.escape(npc.get('tuoi') or '18–20')} tuổi</div>
      <div class="klo-npc-pc">{H.escape(npc['trang_phuc'])}</div>
      {_klo_prompt('npc-' + nma, K.prompt_npc(npc), npc['ten'])}
      {_klo_video(npc['video'], '3:4 dọc', 'npc-' + nma)}
    </div>""")
        npc_html = (f'<h3 class="klo-phu" id="klo-25-giai-nhan">Chân dung · {len(khu["npc"])} giai nhân trưởng thành (18–20 tuổi)</h3>'
                    '<div class="klo-npc-grid">' + "".join(the) + "</div>")

    return f"""
<article class="klo-khu" id="klo-{ma}">
  <header>
    <b>{khu['icon']} {H.escape(khu['ten'])}</b>
    <span class="ratio">9:16</span>
  </header>
  <p class="mota">{H.escape(khu['mo_ta'])}</p>
  {_klo_nhan(K.co_anh(khu['anh_nen']), K.co_video(khu['video']), 'khu-' + ma)}
  {_klo_anh(khu['anh_nen'], '9:16 dọc (1080×1920)', 'ảnh nền', 'khu-' + ma)}
  {_klo_prompt('bg-' + ma, K.prompt_nen(khu), 'ảnh nền ' + khu['ten'])}
  {_klo_video(khu['video'], '9:16 dọc', 'khu-' + ma)}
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


def _klo_lo_item(tid: str, nhan: str, prompt: str) -> str:
    return f"""
    <details class="lo">
      <summary>{H.escape(nhan)}</summary>
      <textarea readonly rows="8" id="{tid}">{H.escape(prompt)}</textarea>
      <div class="row">
        <button class="cp" onclick="cpText('{tid}', this)">📋 Copy lô 3 ảnh</button>
        <button class="dl" onclick="taiTxt('{tid}', '{tid}.txt')">⬇️ .txt</button>
      </div>
    </details>"""


def _klo_lo_html() -> str:
    npc = next((k["npc"] for k in K.KHU if k["ma"] == "di_hong_vien"), [])
    lo_npc = K.chia_lo(npc)
    than = [_klo_lo_item("klo-lo-nen", "Lô 3 nền (1–3) — 3 ảnh", K.build_gop_prompt_lo_nen())]
    for i, nhom in enumerate(lo_npc, 1):
        dau = (i - 1) * 3 + 1
        cuoi = dau + len(nhom) - 1
        than.append(_klo_lo_item(
            f"klo-lo-npc-{i}", f"Lô {i} (chân dung {dau}–{cuoi}) — {len(nhom)} ảnh",
            K.build_gop_prompt_lo_npc(nhom)))
    return f"""
  <details class="gop-lo klo-lo">
    <summary>📦 Prompt theo lô 3 ảnh — 1 lô 3 nền + {len(lo_npc)} lô chân dung (tối ưu Boba AI)</summary>
    <div class="lo-list">{''.join(than)}</div>
  </details>"""


def _khoai_lac_oa() -> str:
    return f"""
<section class="phan klo" id="phan-khoai-lac-oa">
  <h2>🔞 Khoái Lạc Oa <span class="dem">3 khu · 25 giai nhân · 8 món Gọi món · media riêng</span></h2>
  <p class="mota">Khu media riêng cho <b>Khoái Lạc Oa 🔞</b>.
  Ảnh nền 9:16, chân dung 3:4, video chờ 9:16/3:4. Ảnh/video chưa có thì hiện placeholder gọn,
  không vỡ bố cục. Dán token ở mục <b>🔑 Kết nối GitHub</b> rồi chạm <b>Úp ảnh / Úp video</b>:
  trang tự nén và đưa file lên đúng slot trong <code>docs/assets/klo/</code>.</p>
  <div class="klo-note">Prompt ảnh trong khu này dùng đúng khối <b>SHARED ART STYLE 2D eastern fantasy</b>
  mới nhất của Xưởng ảnh. 25 chân dung đều là <b>phụ nữ trưởng thành 18–20 tuổi</b>, tỷ lệ gương mặt và vóc dáng người lớn rõ ràng,
  phong cách <b>hoa khôi lầu xanh</b> thanh lịch, mỗi người một kiểu cắt may/chất liệu riêng, không chibi/anime,
  không chữ/logo/viền khung. Không dùng lại style thủy mặc cũ.</div>
  <div class="card ket-noi" id="ket-noi-github">
    <p class="mota" style="margin-bottom:6px"><b>🔑 Kết nối GitHub (bắt buộc để gửi)</b> —
    dán token một lần, dùng chung cho cả Xưởng ảnh và Xưởng video trên cùng tên miền này.
    Quyền cần: <b>Contents = Read and write</b>. Token chỉ lưu trong trình duyệt này
    (<code>localStorage</code>), không gửi đi đâu ngoài GitHub.</p>
    <input id="gh-token" type="password" autocomplete="off" spellcheck="false"
           placeholder="github_pat_… hoặc ghp_… (quyền: Contents = Read and write)">
    <div class="row">
      <button type="button" onclick="ghLuuToken()">💾 Lưu &amp; kiểm tra</button>
      <button type="button" onclick="ghQuenToken()">🗑️ Quên token</button>
      <a class="dl" style="text-decoration:none" target="_blank"
         href="https://github.com/settings/personal-access-tokens/new?name=xuong-video&amp;description=Up%20anh%20video%20Khoai%20Lac%20Oa&amp;contents=write">🔗 Tạo token (Contents: Read &amp; write)</a>
    </div>
    <div class="gui-tt" id="gh-tt" hidden></div>
  </div>
  <div class="klo-legend"><span class="badge chac">✅ Đã có ảnh</span>
    <span class="badge thieu">⬜ Chưa có video (sẵn sàng úp)</span></div>
  <div class="klo-nhay"><b>Nhảy nhanh:</b>
    <a href="#klo-thanh_am_quan">🫖 Thanh Âm quán</a>
    <a href="#klo-do_phuong">🎲 Đổ phường</a>
    <a href="#klo-di_hong_vien">👩🏻‍❤️‍💋‍👩🏼 Di Hồng Viện</a>
    <a href="#klo-25-giai-nhan">25 giai nhân</a></div>
  <div class="klo-tong-ket">
    <div><b>Kiểm tra tất cả</b> <span id="klo-tong-ket-tt">Chưa kiểm tra.</span></div>
    <button class="gui-kt" id="klo-kt-tat-ca" type="button" onclick="kloKiemTraTatCa()">🔄 Kiểm tra tất cả</button>
  </div>
  {_klo_lo_html()}
  {''.join(_klo_khu(k) for k in K.KHU)}
</section>"""



def _taq_up_anh(file: str, slot: str) -> str:
    ten = os.path.basename(file)
    base = os.path.splitext(ten)[0]
    ma = slot.replace("taq-mon-", "", 1)
    return f"""
  <div class="klo-up" data-klo-up="anh" data-klo-inbox="1" data-klo-slot="{H.escape(slot)}"
       data-klo-album="1" data-taq-ma="{H.escape(ma)}"
       data-klo-file="{H.escape(ten)}" data-klo-ti-le="3/4"
       data-klo-src="{H.escape(K.duong_anh(file))}">
    <label class="klo-up-nut">📤 Úp nhiều ảnh (album)
      <input type="file" multiple accept="image/*,.png,.jpg,.jpeg,.webp" data-klo-input="anh">
    </label>
    <div class="gui-hang">
      <button class="gui-kt" type="button" onclick="kloKiemTra(this.closest('[data-klo-up]'))"
              title="Kiểm tra tên slot và tỷ lệ 3:4">🔄 Kiểm tra</button>
    </div>
    <div class="klo-kt-tt" hidden></div>
    <div class="klo-up-tt" hidden></div>
    <div class="klo-thanh" hidden><div class="klo-thanh-ruot"></div></div>
    <div class="klo-up-dich">Gốc album: <code>xuong-inbox/taq-mon/{H.escape(base)}.&lt;ext&gt;</code>
      hoặc <code>{H.escape(base)}_NN.&lt;ext&gt;</code><br>
      Đích PNG: <code>docs/assets/klo/{H.escape(ten)}</code> · tự nối tiếp <code>_02</code>, <code>_03</code>… ·
      <a href="{GH_UP}" target="_blank" rel="noopener">Mở GitHub ↗</a></div>
    <label class="klo-alpha"><input type="checkbox" data-klo-alpha>
      PNG đã tách nền — đưa thẳng, không qua AI</label>
    <div class="klo-note">Chọn nhiều tấm cùng lúc. .jpg / .webp / .png — GitHub Actions tự tách nền AI
      &amp; căn 3:4; tick PNG đã tách nền để giữ alpha và up thẳng.</div>
  </div>"""


def _taq_xtd_html(key: str) -> str:
    return f"""
    <div class="taq-xtd" data-taq-xtd="{H.escape(key)}" hidden>
      <div class="taq-xtd-head"><b data-taq-xtd-ten>—</b> <span data-taq-xtd-dem>0 tranh</span>
        <button type="button" class="taq-xtd-dong" data-taq-xtd-ma="{H.escape(key)}"
                onclick="taqXtdDon(this.dataset.taqXtdMa)"
                title="Rà lại manifest theo file thật trên GitHub, gỡ mục đã bị xoá">🧹 Dọn mục thiếu</button>
        <button type="button" class="taq-xtd-dong" data-taq-xtd-ma="{H.escape(key)}"
                onclick="taqXtdAn(this.dataset.taqXtdMa)">✕ Đóng</button></div>
      <div class="taq-xtd-note">Tranh gốc <b>Xuân Thu Đồ</b> riêng của tiểu nhị này — <b>không</b> tách nền,
        giữ nguyên bối cảnh &amp; tỉ lệ gốc. Lưu ở <code>docs/assets/klo/xuan-thu-do/</code>.
        Ảnh HD giữ nguyên độ phân giải; chỉ phóng khi ảnh nhỏ hơn 1200 px.</div>
      <div class="taq-xtd-loc" data-taq-xtd-loc>
        <label><input type="checkbox" data-taq-xtd-wm checked> 🧽 Xoá watermark</label>
        <label><input type="checkbox" data-taq-xtd-net checked> ✨ Làm nét</label>
        <label>dải đáy <input type="number" min="0" max="25" step="1" value="0" data-taq-xtd-dai>%</label>
      </div>
      <div class="taq-ty-le" data-taq-xtd-tyle>📐 Tỷ lệ đẹp: <b>2:3</b> (1024×1536) hoặc <b>3:4</b> (900×1200 / 1080×1440) · giữ nguyên ảnh gốc</div>
      <label class="taq-xtd-up">📜 Úp nhiều tranh
        <input type="file" multiple accept="image/*,.png,.jpg,.jpeg,.webp" data-taq-xtd-input></label>
      <div class="taq-xtd-thumbs" data-taq-xtd-thumbs></div>
      <div class="taq-xtd-tt" data-taq-xtd-tt hidden></div>
    </div>"""


def _taq_lat_html(key: str) -> str:
    return f"""
    <div class="taq-xtd taq-lat" data-taq-lat="{H.escape(key)}" hidden>
      <div class="taq-xtd-head"><b data-taq-lat-ten>—</b> <span data-taq-lat-dem>0 clip</span>
        <button type="button" class="taq-xtd-dong" data-taq-lat-ma="{H.escape(key)}"
                onclick="taqLatAn(this.dataset.taqLatMa)">✕ Đóng</button></div>
      <div class="taq-xtd-note"><b>Lưu Ảnh Thạch</b> — album video riêng của tiểu nhị này, bán trong game
        với giá <b>20 LT</b> (mở 1 lần, xem lại 0 LT). Video đưa lên <b>nguyên byte</b>, không nén lại:
        <code>docs/assets/klo/luu-anh-thach/</code>. Clip nặng quá 100 MB thì dán URL trực tiếp.</div>
      <div class="taq-ty-le" data-taq-lat-tyle>📐 Tỷ lệ đẹp: <b>9:16</b> (720×1280 / 1080×1920) hoặc <b>2:3</b> · .mp4 H.264 &lt; 25 MB/clip (nặng hơn dán URL)</div>
      <label class="taq-xtd-up">🎬 Úp nhiều video (.mp4/.webm/.mov)
        <input type="file" multiple accept="video/mp4,video/webm,video/quicktime,.mp4,.webm,.mov" data-taq-lat-input></label>
      <div class="taq-xtd-loc" data-taq-lat-url-hop>
        <textarea data-taq-lat-url rows="2" placeholder="Dán URL video trực tiếp (.mp4/.webm), mỗi dòng 1 link"
                  style="width:100%;padding:6px 7px;border-radius:7px;border:1px solid #3d2a3b;background:#0a1220;color:#e8e6df;font-size:11px"></textarea>
        <button type="button" class="taq-album-btn" data-taq-lat-ma="{H.escape(key)}"
                onclick="taqLatThemUrl(this.dataset.taqLatMa)">＋ Thêm URL</button>
      </div>
      <div class="taq-xtd-thumbs" data-taq-lat-thumbs></div>
      <div class="taq-xtd-tt" data-taq-lat-tt hidden></div>
    </div>"""


def _taq_album_html(key: str, base: str, album: list[str], dac_biet: bool = False) -> str:
    thumbs = []
    for ten in album:
        src = K.duong_anh(ten)
        thumbs.append(
            f'<span class="taq-album-thumb" data-taq-album-thumb="{H.escape(ten)}" '
            f'data-taq-ma="{H.escape(key)}" data-taq-ten="{H.escape(ten)}" '
            f'onclick="taqAlbumToggleChon(this.dataset.taqMa,this.dataset.taqTen)">'
            f'<img src="{H.escape(src)}" alt="" loading="lazy">'
            f'<button type="button" class="taq-album-tick" aria-label="Chọn {H.escape(ten)}" '
            f'onclick="event.stopPropagation();taqAlbumToggleChon(this.parentNode.dataset.taqMa,this.parentNode.dataset.taqTen)"></button>'
            f'<button type="button" class="taq-album-xoa" data-taq-ma="{H.escape(key)}" '
            f'data-taq-ten="{H.escape(ten)}" onclick="event.stopPropagation();taqAlbumXoa(this)" '
            f'title="Xoá {H.escape(ten)}">✕</button></span>')
    rong = (f'<span class="taq-album-rong">Chưa có ảnh — up ảnh đầu tiên cho món này.</span>'
            if not album else '')
    xtd = _taq_xtd_html(key) if dac_biet else ""
    lat = _taq_lat_html(key) if dac_biet else ""
    co_xtd = ' data-taq-xtd-co="1"' if dac_biet else ""
    co_lat = ' data-taq-lat-co="1"' if dac_biet else ""
    return f"""
    <div class="taq-album" data-taq-album="{H.escape(key)}" data-taq-base="{H.escape(base)}"{co_xtd}{co_lat}>
      <div class="taq-album-head"><b data-taq-album-count>{len(album)} ảnh</b>
        <span>Album tiểu nhị · bốc ngẫu nhiên</span></div>
      <div class="taq-album-thumbs" data-taq-album-thumbs>{''.join(thumbs)}{rong}</div>
      <div class="taq-album-tt" data-taq-album-tt hidden></div>
    </div>{xtd}{lat}"""


def _taq_anh(file: str, slot: str) -> str:
    co = K.co_anh(file)
    if co:
        inner = (f'<img data-klo-anh-img src="{K.duong_anh(file)}" alt="" loading="lazy" '
                 'onerror="this.hidden=true;this.nextElementSibling.hidden=false">')
        span = '<span class="klo-anh-cho" data-klo-anh-cho hidden>⬜ Chưa tải được PNG</span>'
    else:
        inner = ""
        span = '<span class="klo-anh-cho" data-klo-anh-cho>⬜ Chưa có PNG<br>tách nền</span>'
    key = slot.replace("taq-mon-", "", 1)
    album = TAQ_ALBUM.get(key, [])
    return (f'<div class="klo-anh" data-klo-anh-khung style="--klo-ti-le:3/4">{inner}{span}</div>'
            f'<div class="klo-file"><code>{H.escape(file)}</code> · PNG 3:4</div>'
            + _taq_up_anh(file, slot)
            + _taq_album_html(key, os.path.basename(file), album, key in TAQ_DAC_BIET))


def _taq_img(path: str) -> str:
    return (path or "").replace("../", "", 1)


TAQ_OUTFIT = [
    "pale lotus-pink and cream Vietnamese giao lĩnh / tứ thân, soft flowing silk, modest fully lined bodice; holding a steaming celadon lotus teacup",
    "pastel butter-yellow and cream Vietnamese yếm with a translucent ivory outer blouse, modest fully lined; holding a tray of golden mung bean cakes",
    "pale jade-green and pearl-white Vietnamese tứ thân, modest fully lined; holding a porcelain bowl of lotus-seed longan sweet soup",
    "deep plum-purple and antique-gold Vietnamese áo dài / giao lĩnh, modest fully lined; standing beside an earthenware wine pitcher and purple-glazed cups",
    "coral-peach and soft mint-green Vietnamese giao lĩnh, modest fully lined; holding a dish of Vietnamese lotus-stem salad with shrimp and pork",
    "warm cinnamon-brown and cream lightweight Vietnamese áo nhật bình, modest fully lined; holding a steaming blue-and-white chicken pho bowl",
    "vermilion-red and warm amber Vietnamese tứ thân with a golden yếm, modest fully lined; holding a ceramic gourd wine flask",
    "royal-gold and emerald-green lightweight Vietnamese áo tấc / giao lĩnh, modest fully lined; presenting an opulent lacquered platter of royal spring rolls",
]


def _taq_prompt_lo(ds: list) -> str:
    so = "2 images" if len(ds) == 2 else "3 images"
    dong = [
        f'TASK: Create {so} for the "Gọi món" menu of the Vietnamese cultivation game '
        '"Hồng Đức Tu Tiên Lộ" — Thanh Âm quán.',
        "PURE TRANSPARENT BACKGROUND — isolated character cutout only, NO background scenery, "
        "NO room, NO border.",
        "",
        "SHARED ART STYLE (apply to EVERY image): " + K.TSA.STYLE_MOI,
        "",
        K.ADULT_RULE,
        "",
        "SAME SERVER GIRL RULE: use the SAME Vietnamese serving girl in every image — one consistent "
        "adult face, warm friendly dimples on both cheeks, dark hair in a neat traditional updo, "
        "natural adult proportions. She is 18–20 years old and clearly an adult. Only her Vietnamese "
        "costume and the dish she presents change between images.",
        "",
        "FRAMING: 3:4 vertical character cutout, three-quarter upper body, head and face clearly "
        "visible, centered with a little transparent margin; no floor, no furniture, no scenery.",
        "",
        K.TEXT_RULE,
        "",
    ]
    for i, (file, ten, outfit) in enumerate(ds, 1):
        dong += [
            f"{i}. {file} — {ten}",
            f"   Outfit: {outfit}.",
            "",
        ]
    return "\n".join(dong)


def _taq_lo_item(tid: str, nhan: str, prompt: str) -> str:
    return f"""
      <details class="lo">
        <summary>{H.escape(nhan)}</summary>
        <textarea readonly rows="10" id="{tid}">{H.escape(prompt)}</textarea>
        <div class="row">
          <button class="cp" onclick="cpText('{tid}', this)">📋 Copy lô Boba AI</button>
          <button class="dl" onclick="taiTxt('{tid}', '{tid}.txt')">⬇️ .txt</button>
        </div>
      </details>"""


def _taq_lo_html() -> str:
    lo = [E.TAQ_MON[0:3], E.TAQ_MON[3:6], E.TAQ_MON[6:8]]
    than = []
    for i, nhom in enumerate(lo, 1):
        dau = E.TAQ_MON.index(nhom[0])
        ds = [(_taq_img(m["img"]), m["name"], TAQ_OUTFIT[dau + j])
              for j, m in enumerate(nhom)]
        than.append(_taq_lo_item(
            f"taq-lo-{i}", f"Lô {i} — món {dau + 1}–{dau + len(nhom)} ({len(nhom)} ảnh)",
            _taq_prompt_lo(ds)))
    return f"""
  <details class="gop-lo klo-lo">
    <summary>📦 Prompt Boba AI theo lô — 3 lô ảnh PNG tách nền (1–3 · 4–6 · 7–8)</summary>
    <div class="lo-list">{''.join(than)}</div>
  </details>"""


def _taq_kho_html() -> str:
    return f"""
  <div class="klo-kho-chung" id="taq-kho-chung">
    <h3 class="klo-phu">📚 Kho clip chung — xáo trộn & chống lặp</h3>
    <p class="mota">Dán hàng loạt, mỗi dòng một link. <b>Kho thường</b> dùng cho mọi món;
    <b>Kho đặc biệt</b> chỉ dùng cho 4 món ⭐ Đặc biệt (20/25/30/35 LT).</p>
    <label class="klo-npc-ten" for="taq-kho-thuong">Kho thường (kho_thuong)</label>
    <textarea id="taq-kho-thuong" data-taq-kho="kho_thuong" rows="5"
              placeholder="Mỗi dòng một link YouTube / TikTok / Vimeo / Dailymotion / MP4 / MP3 / M4A"
              style="width:100%;padding:8px;border-radius:8px;border:1px solid #3d2a3b;background:#0a1220;color:#e8e6df;font-size:11px"
              oninput="taqDemKho()"></textarea>
    <div class="taq-kho-dem" data-taq-kho-dem="kho_thuong">Chưa có link.</div>
    <label class="klo-npc-ten" for="taq-kho-dac-biet" style="margin-top:10px">Kho đặc biệt (kho_dac_biet)</label>
    <textarea id="taq-kho-dac-biet" data-taq-kho="kho_dac_biet" rows="5"
              placeholder="Mỗi dòng một link YouTube / TikTok / Vimeo / Dailymotion / MP4 / MP3 / M4A"
              style="width:100%;padding:8px;border-radius:8px;border:1px solid #3d2a3b;background:#0a1220;color:#e8e6df;font-size:11px"
              oninput="taqDemKho()"></textarea>
    <div class="taq-kho-dem" data-taq-kho-dem="kho_dac_biet">Chưa có link.</div>
    <div class="row" style="margin-top:10px">
      <button class="gui-kt" id="taq-luu-kho" type="button" onclick="taqLuuVideo()">💾 Lưu kho clip lên GitHub</button>
    </div>
    <div class="taq-kho-dem" id="taq-kho-tt">Bản nháp chỉ nằm trên máy cho tới khi bấm Lưu kho clip lên GitHub.</div>
    <div class="klo-note">Link rút gọn <b>vt.tiktok.com</b> chưa có <code>/video/&lt;ID&gt;</code>
    sẽ bị cảnh báo và không được tính là TikTok hợp lệ.</div>
    <div class="klo-note" style="color:#ffcf8a">⚠ Safari iOS: chỉ file MP3/MP4 trực tiếp mới chạy nền ổn định khi chuyển sang app khác; iframe YouTube bị Apple/YouTube chặn chạy nền.</div>
  </div>"""


def _taq_mon_section() -> str:
    the = []
    for idx, m in enumerate(E.TAQ_MON, 1):
        slot = "taq-mon-" + m["id"]
        file = _taq_img(m["img"])
        the.append(f"""
    <div class="klo-npc" id="taq-mon-{H.escape(m['id'])}">
      <div class="klo-status" data-klo-slot="{H.escape(slot)}">
        <span class="badge {'chac' if K.co_anh(file) else 'thieu'}" data-klo-badge="anh">
          {'✅ Đã có PNG' if K.co_anh(file) else '⬜ Chưa có PNG'}</span>
      </div>
      {_taq_anh(file, slot)}
      <div class="klo-npc-ten">{m['icon']} #{idx} · {H.escape(m['name'])}{' · ⭐ Đặc biệt' if m.get('dacBiet') else ''}</div>
      <div class="klo-npc-mo">{m['price']} linh thạch · {'Toàn bộ kho' if m['maxClips'] == 0 else 'tối đa ' + str(m['maxClips']) + ' clip'} · PNG tách nền</div>
      <div class="klo-npc-pc">{H.escape(m['desc'])}</div>
      <div style="display:flex;flex-direction:column;gap:4px;margin-top:7px">
        <textarea data-taq-video="{H.escape(m['id'])}" data-taq-ten="{H.escape(m['name'])}"
                  data-taq-max="{m['maxClips']}" rows="3" placeholder="Mỗi dòng một URL MP4/WebM/MP3/M4A hoặc TikTok (tối đa {m['maxClips']})"
                  autocomplete="off" spellcheck="false"
                  style="width:100%;padding:6px 7px;border-radius:7px;border:1px solid #3d2a3b;background:#0a1220;color:#e8e6df;font-size:10.5px"></textarea>
      </div>
    </div>""")
    return f"""
<section class="phan" id="phan-goi-mon">
  <h2>🍵 Gọi món — Thanh Âm quán <span class="dem">8 slot ảnh · tự tách nền 3:4 · video JSON</span></h2>
  <p class="mota">8 slot ảnh cho menu Gọi món. Úp <b>.jpg / .webp / .png</b>; GitHub Actions
  tự tách nền AI và căn <b>3:4 (900×1200)</b>, ghi đè PNG đích. Danh sách video từng món lưu ở
  <code>docs/assets/klo/taq-mon-video.json</code>; mỗi món tối đa theo <code>maxClips</code>.</p>
  <div class="klo-note">Video có thể là link <b>MP4/WebM/MP3/M4A</b> hoặc link <b>TikTok</b>.
  Mỗi dòng một URL; dán tối đa <b>maxClips</b> rồi bấm <b>💾 Lưu danh sách video</b>.</div>
  <div class="klo-tong-ket">
    <div><b>Danh sách video món</b> <span id="taq-video-tt">Chưa tải.</span></div>
    <button class="gui-kt" type="button" onclick="taqLuuVideo()">💾 Lưu danh sách video</button>
  </div>
  <div class="klo-npc-grid">{''.join(the)}</div>
  <script type="application/json" id="taq-album-nhap">{json.dumps(TAQ_ALBUM, ensure_ascii=False).replace('</', '<\\/')}</script>
  {_taq_lo_html()}
  {_taq_kho_html()}
  <details class="gop-phan">
    <summary>📄 Xem JSON video từng món</summary>
    <textarea readonly rows="14" id="taq-video-json"></textarea>
    <div class="row"><button class="cp" type="button" onclick="taqTaiJson()">🔄 Tải lại JSON</button></div>
  </details>
</section>"""



def _muc_luc() -> str:
    dong = " · ".join(
        f'<a href="#klo-{k["ma"]}">{k["icon"]} {H.escape(k["ten"])}</a>' for k in K.KHU)
    dong += ' · <a href="#klo-25-giai-nhan">25 giai nhân</a> · <a href="#phan-goi-mon">🍵 Gọi món</a>'
    return f"""
<div class="ml-phan">
  <a class="ml-ten" href="#phan-khoai-lac-oa">🔞 Khoái Lạc Oa — media riêng</a>
  <div class="ml-con">{dong}</div>
</div>"""


def build() -> str:
    return (TEMPLATE
            .replace("__MUC_LUC__", _muc_luc())
            .replace("__KHOAI_LAC_OA__", _khoai_lac_oa() + _taq_mon_section()))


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
  color:var(--ink);margin:0 auto;padding:18px 18px calc(96px + env(safe-area-inset-bottom,0px));
  max-width:760px;line-height:1.55;-webkit-text-size-adjust:100%}
[id]{scroll-margin-top:12px}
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
.taq-album-xtd{position:absolute;left:2px;bottom:2px;border:1px solid #7c4a1a;background:rgba(60,26,8,.86);color:#ffd98a;font-size:9px;line-height:1;padding:2px 3px;border-radius:5px;cursor:pointer;z-index:2;font-family:inherit}
.taq-album-lat{position:absolute;left:2px;bottom:20px;border:1px solid #1e5f7c;background:rgba(8,40,60,.88);color:#a5e4ff;font-size:9px;line-height:1;padding:2px 3px;border-radius:5px;cursor:pointer;z-index:2;font-family:inherit}
.taq-lat-thumb video{width:100%;height:100%;object-fit:cover;border-radius:8px;background:#05070a}
.taq-lat[hidden]{display:none}
.taq-xtd{margin:6px 0 2px;border:1px solid #6b4a1f;border-radius:9px;background:#14100a;padding:7px}
.taq-xtd[hidden]{display:none}
.taq-xtd-head{display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:10.5px;color:#b9a8b7;margin-bottom:5px}
.taq-xtd-head b{color:#ffd98a;font-size:11px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.taq-xtd-dong{border:1px solid #5d4160;background:#1f1526;color:#f5e6ef;border-radius:7px;padding:3px 7px;font-size:10px;cursor:pointer;font-family:inherit}
.taq-xtd-note{font-size:10px;line-height:1.45;color:#b9a8b7;margin-bottom:6px}
.taq-xtd-note code{color:#ffd98a}
.taq-xtd-up{display:inline-flex;align-items:center;gap:5px;border:1px dashed #7c4a1a;background:rgba(60,26,8,.5);color:#ffd98a;border-radius:8px;padding:5px 9px;font-size:10.5px;cursor:pointer;margin-bottom:6px}
.taq-xtd-up input{display:none}
.taq-ty-le{display:block;font-size:10px;line-height:1.5;
  color:#ffe6a8;background:rgba(70,52,10,.42);border:1px solid #6b5320;border-left:3px solid #d8a63c;
  border-radius:7px;padding:5px 7px;margin:0 0 6px}
.taq-ty-le b{color:#fff2c4}
.taq-xtd-loc{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 7px;font-size:10.5px;color:#b9a8b7}
.taq-xtd-loc label{display:inline-flex;align-items:center;gap:4px;cursor:pointer}
.taq-xtd-loc input[type=checkbox]{width:13px;height:13px;accent-color:#c2843a;cursor:pointer}
.taq-xtd-loc input[type=number]{width:42px;background:#0c0910;color:#ffd98a;border:1px solid #5d4160;border-radius:6px;padding:2px 4px;font-size:10.5px;font-family:inherit;text-align:center}
.taq-album-xu-ly{position:absolute;left:2px;bottom:2px;border:1px solid #7c4a1a;background:rgba(60,26,8,.86);color:#ffd98a;font-size:9px;line-height:1;padding:2px 3px;border-radius:5px;cursor:pointer;z-index:2;font-family:inherit}
.taq-album-wm{position:absolute;right:2px;bottom:2px;border:1px solid #2f5a7c;background:rgba(8,32,50,.86);color:#9fd8ff;font-size:9px;line-height:1;padding:2px 3px;border-radius:5px;cursor:pointer;z-index:2;font-family:inherit}
.taq-wm{position:fixed;inset:0;z-index:100000;background:rgba(6,4,8,.95);display:flex;align-items:center;justify-content:center;padding:8px}
.taq-wm[hidden]{display:none}
.taq-wm-hop{background:#160f1b;border:1px solid #5d4160;border-radius:10px;padding:10px;width:100%;max-width:min(96vw,760px);max-height:96vh;overflow:auto}
.taq-wm-head{display:flex;gap:8px;align-items:center;justify-content:space-between;font-size:12px;color:#ffd98a;margin-bottom:6px}
.taq-wm-head b{font-size:12.5px}
.taq-wm-note{font-size:10px;color:#b9a8b7;line-height:1.45;margin-bottom:8px}
.taq-wm-stage{position:relative;display:inline-block;max-width:100%;line-height:0;touch-action:none}
.taq-wm-stage img{display:block;max-width:100%;max-height:68vh;width:auto;height:auto}
.taq-wm-stage canvas{position:absolute;left:0;top:0;width:100%;height:100%;cursor:crosshair;touch-action:none}
.taq-wm-badge{position:absolute;left:8px;top:8px;z-index:3;background:rgba(22,101,52,.92);color:#dcfce7;
  border:1px solid rgba(134,239,172,.6);border-radius:999px;padding:3px 9px;font-size:10.5px;line-height:1.4;
  font-weight:600;pointer-events:none}
.taq-wm-chon{display:flex;gap:6px;flex-wrap:wrap;margin-top:9px}
.taq-wm-chon button{border:1px solid #3c5c72;background:#10202c;color:#bde3ff;border-radius:7px;padding:4px 7px;font-size:10px;font-family:inherit;cursor:pointer}
.taq-wm-chon button:active{transform:scale(.97)}
.taq-wm-btns{display:flex;gap:8px;margin-top:9px;flex-wrap:wrap}
.taq-wm-tt{font-size:10.5px;margin-top:7px;line-height:1.4}
.taq-wm-tt[hidden]{display:none}
.taq-wm-lup{margin-top:9px;border:1px solid #3c5c72;border-radius:9px;background:#0c1620;padding:6px}
.taq-wm-lup[hidden]{display:none}
.taq-wm-lup-head{font-size:10px;color:#9fd8ff;margin-bottom:5px;line-height:1.4}
.taq-wm-lup-chon{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px}
.taq-wm-lup-chon button{border:1px solid #3c5c72;background:#10202c;color:#bde3ff;border-radius:7px;padding:4px 7px;font-size:10px;font-family:inherit;cursor:pointer}
.taq-wm-lup-chon button.chon{border-color:#ffd98a;color:#ffd98a;background:#22180c}
.taq-wm-chon button.chon{border-color:#ffd98a;color:#ffd98a;background:#22180c}
.taq-wm-lup-khung{position:relative;line-height:0;touch-action:none}
.taq-wm-lup-khung canvas{display:block;width:100%;height:190px;cursor:crosshair;touch-action:none;border-radius:6px;background:#000}
.taq-wm-sosanh{display:flex;gap:8px;margin-top:9px}
.taq-wm-sosanh[hidden]{display:none}
.taq-wm-sosanh figure{margin:0;flex:1 1 0;min-width:0}
.taq-wm-sosanh figcaption{font-size:9.5px;color:#b9a8b7;margin-bottom:3px}
.taq-wm-sosanh img{width:100%;border-radius:6px;display:block;background:#000}
.taq-wm-chu{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap;align-items:center}
.taq-wm-chu input{flex:1 1 140px;min-width:0;background:#0c1620;border:1px solid #3c5c72;color:#e8f4ff;border-radius:7px;padding:6px 8px;font-size:11px;font-family:inherit}
.taq-wm-chu button{border:1px solid #ffd98a;background:#22180c;color:#ffd98a;border-radius:7px;padding:5px 9px;font-size:10.5px;font-family:inherit;cursor:pointer}
.taq-wm-chu button:active{transform:scale(.97)}
.taq-wm-nav{display:flex;gap:6px;align-items:center;margin-top:8px;font-size:10.5px;color:#b9a8b7;flex-wrap:wrap}
.taq-wm-nav button{border:1px solid #3c5c72;background:#10202c;color:#bde3ff;border-radius:7px;padding:4px 8px;font-size:10.5px;font-family:inherit;cursor:pointer}
.taq-wm-nav button:active{transform:scale(.97)}
.taq-wm-prog{margin-top:8px}
.taq-wm-prog[hidden]{display:none}
.taq-wm-prog-thanh{height:8px;border-radius:5px;background:#0c1620;border:1px solid #3c5c72;overflow:hidden}
.taq-wm-prog-thanh i{display:block;height:100%;width:0;background:linear-gradient(90deg,#ffd98a,#7ce7a8);transition:width .18s linear}
.taq-wm-prog-nhan{font-size:10px;color:#9fd8ff;margin-top:3px;display:flex;justify-content:space-between;gap:8px}
.taq-xtd-thumbs{display:flex;flex-wrap:wrap;gap:5px}
.taq-xtd-thumb{width:52px;height:69px}
.taq-xtd-tt{margin-top:5px;font-size:10.5px;line-height:1.4;color:#ffcf8a}
.taq-xtd-tt .ok{color:#6ee7b7}.taq-xtd-tt .warn{color:#ffcf8a}.taq-xtd-tt .muted{color:#b9a8b7}
.taq-album{margin:6px 0 2px;border:1px solid #3d2a3b;border-radius:9px;background:#0f0b15;padding:7px}
.taq-album-head{display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:10.5px;color:#b9a8b7;margin-bottom:5px}
.taq-album-head b{color:#ffd98a;font-size:11.5px}
.taq-album-thumbs{display:flex;flex-wrap:wrap;gap:5px}
.taq-album-thumb{position:relative;width:44px;height:58px;border-radius:6px;overflow:hidden;background:#1b1220;border:1px solid #4a3550}
.taq-album-thumb img{width:100%;height:100%;object-fit:cover;display:block}
.taq-album-xoa{position:absolute;top:2px;right:2px;width:17px;height:17px;border-radius:50%;border:1px solid rgba(255,255,255,.4);background:rgba(40,10,15,.82);color:#fff;font-size:11px;line-height:1;padding:0;cursor:pointer}
.taq-album-rong{font-size:10px;color:#b9a8b7;line-height:1.4;padding:2px 0}
.taq-album-tt{margin-top:5px;font-size:10.5px;line-height:1.4;color:#ffcf8a}
.taq-album-tt .ok{color:#6ee7b7}.taq-album-tt .warn{color:#ffcf8a}.taq-album-tt .muted{color:#b9a8b7}
.taq-album-bar{display:flex;align-items:center;justify-content:space-between;gap:6px;margin:0 0 6px;flex-wrap:wrap}
.taq-album-bar-btns{display:flex;align-items:center;gap:6px}
.taq-album-btn{border:1px solid #5d4160;background:#1f1526;color:#f5e6ef;border-radius:7px;padding:4px 8px;font-size:10.5px;cursor:pointer;font-family:inherit}
.taq-album-btn-del{border-color:#9f1239;background:rgba(159,18,57,.85);color:#fff;font-weight:600}
.taq-album-btn-del:disabled{opacity:.4;cursor:not-allowed}
.taq-album-thumb{cursor:pointer}
.taq-album-thumb.chon{border-color:#fb7185;box-shadow:0 0 0 1.5px #fb7185}
.taq-album-tick{position:absolute;top:2px;left:2px;width:19px;height:19px;border-radius:5px;border:1.5px solid rgba(255,255,255,.78);background:rgba(18,12,24,.72);color:#fff;font-size:12px;font-weight:700;line-height:16px;text-align:center;padding:0;cursor:pointer;z-index:2}
.taq-album-thumb.chon .taq-album-tick{background:#e11d48;border-color:#fecdd3}
.taq-album-thumb.chon img{opacity:.72}
.klo-nhay{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:10px 0 4px;
  font-size:12px;color:#c9a9ba}
.klo-nhay b{color:#ffb3c8;font-size:12px}
.klo-nhay a{color:#f0c6d5;text-decoration:none;border-bottom:1px dotted #7a4560;padding:2px 0}
.klo-up{margin:8px 0 4px;padding:8px;border:1px solid #3d2a3b;border-radius:8px;background:#120d18}
.klo-up-nut{display:block;text-align:center;padding:9px 10px;border:1px dashed #7a4560;border-radius:8px;
  color:#ffb3c8;font-size:12.5px;font-weight:600;cursor:pointer;-webkit-tap-highlight-color:transparent}
.klo-up-nut:active{background:#241522}
.klo-up-nut input{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.klo-thanh{margin-top:6px;height:7px;border-radius:99px;background:#0a1220;overflow:hidden}
.klo-thanh-ruot{height:100%;width:0;border-radius:99px;
  background:linear-gradient(90deg,#7a4560,#ff9fbe);transition:width .2s}
.klo-up-tt{margin-top:6px;font-size:11.5px;line-height:1.5}
.klo-up-tt .ok{display:block;color:#7fe0a8}
.klo-up-tt .warn{display:block;color:#ffcf7a}
.klo-up-tt .muted{display:block;color:#c9a9ba}
.klo-video-khung{width:100%;max-width:260px;margin:8px auto}
.klo-up-dich{margin-top:6px;font-size:10.5px;line-height:1.5;color:#b9a8b7;text-align:center;
  overflow-wrap:anywhere;word-break:break-all;max-width:100%;min-width:0}
.klo-up-dich code{font-size:10px;overflow-wrap:anywhere;word-break:break-all}
.klo-file{overflow-wrap:anywhere;word-break:break-all;max-width:100%;min-width:0}
.klo-file code{overflow-wrap:anywhere;word-break:break-all}
.klo-up-dich a{color:#9fd8ff;text-decoration:none;white-space:nowrap}
.klo-alpha{display:flex;align-items:flex-start;gap:6px;margin-top:6px;font-size:10.5px;
  line-height:1.4;color:#c9a9ba;overflow-wrap:anywhere}
.klo-alpha input{flex:0 0 auto;margin-top:2px}
.gui-hang{display:flex;gap:8px;margin-top:8px}
.gui-kt{flex:0 0 auto;background:#1d2b45;color:var(--jade);border:1px solid #4a628c;
  padding:8px 12px;border-radius:9px;font-size:12.5px;font-weight:600;cursor:pointer}
.gui-kt:hover{background:#243757;border-color:var(--jade)}
.gui-kt.dang{opacity:.6;cursor:wait}
.klo-kt-tt{margin-top:6px;font-size:11.5px;line-height:1.5;padding:7px 9px;border-radius:7px;
  border:1px solid #3d2a3b;background:#0b1420}
.klo-kt-tt.dat{color:#7fe0a8;border-color:#2f8f5a;background:#0f2619}
.klo-kt-tt.loi{color:#ffcf7a;border-color:#7a4d2b;background:#25170d}
.klo-kt-tt.dang{color:#c9a9ba}
.klo-tong-ket{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;justify-content:space-between;
  margin:12px 0 6px;padding:10px 12px;border:1px solid #5a2b43;border-radius:10px;background:#1d1725}
.klo-tong-ket b{color:#ffb3c8;font-size:13px}
.klo-tong-ket span{font-size:11.5px;color:#c9a9ba}
.klo-tong-ket .ok{color:#7fe0a8}
.klo-tong-ket .warn{color:#ffcf7a}
details.gop-lo{margin:10px 0 16px;border:1px solid #31456a;border-radius:9px;
  background:#101c2e;padding:9px 11px}
details.gop-lo>summary{color:var(--jade);font-size:13px;cursor:pointer}
.lo-list{display:grid;gap:8px;margin-top:9px}
details.lo{border:1px solid #2b3d5c;border-radius:8px;background:#0d1726;padding:7px 9px}
details.lo summary{color:#dbe4f3;font-size:12.5px;cursor:pointer}
details.lo textarea{margin-top:7px}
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
.nav-noi{position:fixed;right:12px;bottom:calc(18px + env(safe-area-inset-bottom,0px));
  display:flex;flex-direction:column;gap:8px;z-index:120}
.nav-noi a{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-size:20px;line-height:1;text-decoration:none;background:rgba(29,43,69,.96);border:1px solid #6b4a62;
  color:#ffd98a;box-shadow:0 2px 12px rgba(0,0,0,.55);-webkit-tap-highlight-color:transparent}
.nav-noi a:active{background:#3a2435}
@media (max-width:640px){.nav-noi{bottom:calc(72px + env(safe-area-inset-bottom,0px))}}
@media (max-width:520px){
  #phan-goi-mon .klo-npc-grid{grid-template-columns:1fr}
  .klo-up-dich,.klo-file{overflow-wrap:anywhere;word-break:break-all;max-width:100%}
}
</style>
</head>
<body>
<a id="dau-trang"></a>

<h1>Xưởng video</h1>
<div id="nhac-cho" class="nhac-cho" hidden></div>
<p class="muted">Hồng Đức Tu Tiên Lộ · <b>Khoái Lạc Oa 🔞</b> · 3 khu · 25 giai nhân · 25 slot video · 8 món Gọi món.</p>

<div class="card">
  <p class="mota">Khu media riêng cho <b>Khoái Lạc Oa</b>. Ảnh nền <b>9:16</b>, chân dung
  <b>3:4</b>, video chờ <b>9:16/3:4</b>. Thiếu file thì hiện placeholder gọn, không vỡ bố cục.
  Gắn file thật vào <code>docs/assets/klo/</code> đúng tên bên dưới.</p>
</div>

<h2>🗺️ Mục lục</h2>
<div class="muc-luc">
__MUC_LUC__
</div>

__KHOAI_LAC_OA__

<a id="cuoi-trang"></a>
<div class="nav-noi">
  <a href="#" onclick="window.scrollTo({top:0,behavior:'smooth'});return false" title="Lên đầu trang" aria-label="Lên đầu trang">⬆︎</a>
  <a href="#" onclick="window.scrollTo({top:document.documentElement.scrollHeight,behavior:'smooth'});return false" title="Xuống cuối trang" aria-label="Xuống cuối trang">⬇︎</a>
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


/* ===== Khoái Lạc Oa: úp ảnh/video từng slot qua GitHub Contents API ===== */
const KLO_RAW='https://raw.githubusercontent.com/huuducbkb/game-hong-duc-lam/main/';
const KLO_TEP_KHOA='hdttl_klo_tep';
function kloRaw(duong){ return KLO_RAW+duong; }
function kloTt(hop, html){
  const tt=hop.querySelector('.klo-up-tt');
  if(tt){tt.hidden=false;tt.innerHTML=html;}
}
function kloThanh(hop, phanTram){
  const thanh=hop.querySelector('.klo-thanh');
  const ruot=hop.querySelector('.klo-thanh-ruot');
  if(!thanh||!ruot) return;
  if(phanTram<=0){ thanh.hidden=true; ruot.style.width='0'; return; }
  thanh.hidden=false;
  ruot.style.width=Math.max(0,Math.min(100,phanTram))+'%';
}
function kloCapNhat(slot, loai, co){
  const box=document.querySelector('[data-klo-slot="'+slot+'"]');
  if(!box) return;
  const b=box.querySelector('[data-klo-badge="'+loai+'"]');
  if(!b) return;
  if(loai==='anh') b.textContent=co?'✅ Đã có ảnh':'⬜ Chưa có ảnh';
  else b.textContent=co?'✅ Đã có video':'⬜ Chưa có video (sẵn sàng úp)';
  b.className='badge '+(co?'chac':'thieu');
}
function kloUrlMoi(url){
  if(!url) return '';
  if(url.indexOf('blob:')===0) return url;
  return url+(url.indexOf('?')>=0?'&':'?')+'t='+Date.now();
}
function kloHienAnh(hop, url){
  const khung=hop.parentElement && hop.parentElement.querySelector('[data-klo-anh-khung]');
  if(!khung) return;
  let img=khung.querySelector('[data-klo-anh-img]');
  if(!img){
    img=document.createElement('img');
    img.alt=''; img.loading='lazy'; img.dataset.kloAnhImg='1';
    khung.prepend(img);
  }
  img.onerror=function(){
    this.hidden=true; this.style.display='none';
    const cho=khung.querySelector('[data-klo-anh-cho]');
    if(cho){ cho.hidden=false; cho.style.display=''; }
  };
  const cho=khung.querySelector('[data-klo-anh-cho]');
  if(cho){ cho.hidden=true; cho.style.display='none'; }
  img.hidden=false; img.style.display='block';
  img.src=kloUrlMoi(url);
}
function kloHienVideo(hop, url){
  const khung=hop.parentElement && hop.parentElement.querySelector('[data-klo-video-khung]');
  if(!khung) return;
  khung.innerHTML='';
  const v=document.createElement('video');
  v.className='klo-video-xem'; v.dataset.kloVideoXem='1';
  v.controls=true; v.playsInline=true; v.preload='metadata';
  v.style.display='block';
  v.src=kloUrlMoi(url);
  khung.appendChild(v);
}
function kloDocTep(){
  try{
    const d=JSON.parse(localStorage.getItem(KLO_TEP_KHOA)||'[]');
    return Array.isArray(d)?d.filter(x=>typeof x==='string'):[];
  }catch(e){ return []; }
}
function kloLuuTep(ds){
  try{ localStorage.setItem(KLO_TEP_KHOA,JSON.stringify(ds)); }catch(e){}
}
function kloApTep(ds){
  const co=new Set(ds||[]);
  document.querySelectorAll('[data-klo-up]').forEach(hop=>{
    if(hop.dataset.kloLocal) return;
    const loai=hop.dataset.kloUp, ten=hop.dataset.kloFile||'';
    if(!ten) return;
    if(loai==='anh'){
      if(co.has(ten)){
        kloHienAnh(hop,kloRaw('docs/assets/klo/'+ten));
        kloCapNhat(hop.dataset.kloSlot,'anh',true);
      }
    }else{
      const mp4=ten+'.mp4', webm=ten+'.webm';
      if(co.has(mp4)||co.has(webm)){
        kloHienVideo(hop,kloRaw('docs/assets/klo/'+(co.has(mp4)?mp4:webm)));
        kloCapNhat(hop.dataset.kloSlot,'video',true);
      }
    }
  });
}
async function kloQuetGitHub(){
  const cache=kloDocTep();
  if(cache.length) kloApTep(cache);
  try{
    const h={Accept:'application/vnd.github+json'};
    if(window.XG && XG.token()) h.Authorization='Bearer '+XG.token();
    const r=await fetch('https://api.github.com/repos/huuducbkb/game-hong-duc-lam/contents/docs/assets/klo?ref=main',
      {headers:h,cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    const ds=await r.json();
    if(!Array.isArray(ds)) throw new Error('danh sách không hợp lệ');
    const ten=ds.filter(x=>x && x.type==='file' && x.name).map(x=>x.name);
    kloLuuTep(ten);
    kloApTep(ten);
  }catch(e){
    kloDoFile();
  }
}
function kloNenAnh(file, maxCanh=1920, q=0.9){
  return new Promise((ok,loi)=>{
    const u=URL.createObjectURL(file);
    const im=new Image();
    im.onload=()=>{
      URL.revokeObjectURL(u);
      let w=im.naturalWidth, h=im.naturalHeight;
      const tiLe=Math.min(1, maxCanh/Math.max(w,h));
      w=Math.round(w*tiLe); h=Math.round(h*tiLe);
      const cv=document.createElement('canvas'); cv.width=w; cv.height=h;
      const cx=cv.getContext('2d');
      cx.fillStyle='#fff'; cx.fillRect(0,0,w,h); cx.drawImage(im,0,0,w,h);
      cv.toBlob(b=>b?ok(b):loi(new Error('nén ảnh lỗi')),'image/jpeg',q);
    };
    im.onerror=()=>{ URL.revokeObjectURL(u); loi(new Error('không đọc được ảnh (định dạng máy này không hỗ trợ)')); };
    im.src=u;
  });
}
async function kloPutGitHub(duong, blob, msg, onProgress){
  if(!XG.token()) throw new Error('Chưa kết nối GitHub. Dán token ở mục 🔑 Kết nối GitHub phía trên.');
  if(window.XG && XG.datMain) return XG.datMain(duong, blob, msg, onProgress);
  let sha=null;
  try{ const cu=await XG.api('/repos/'+XG.REPO+'/contents/'+duong+'?ref=main'); sha=cu.sha||null; }
  catch(e){ if(e.status!==404) throw e; }
  const body={message:msg, content:await XG.b64(blob), branch:'main'};
  if(sha) body.sha=sha;
  try{
    await XG.api('/repos/'+XG.REPO+'/contents/'+duong,{method:'PUT',body:body});
  }catch(e){
    if(e.status!==409) throw e;
    const cu=await XG.api('/repos/'+XG.REPO+'/contents/'+duong+'?ref=main');
    if(cu && cu.sha) body.sha=cu.sha;
    await XG.api('/repos/'+XG.REPO+'/contents/'+duong,{method:'PUT',body:body});
  }
}
function kloDuoiVideo(file){
  const ten=(file.name||'').toLowerCase();
  if(ten.endsWith('.webm') || file.type==='video/webm') return 'webm';
  if(ten.endsWith('.mp4') || file.type==='video/mp4') return 'mp4';
  return '';
}
function kloDuoiAnh(file){
  const ten=(file.name||'').toLowerCase();
  if(ten.endsWith('.jpeg')) return 'jpeg';
  if(ten.endsWith('.jpg') || file.type==='image/jpeg') return 'jpg';
  if(ten.endsWith('.png') || file.type==='image/png') return 'png';
  if(ten.endsWith('.webp') || file.type==='image/webp') return 'webp';
  return '';
}
async function kloUpMot(hop, file){
  const loai=hop.dataset.kloUp;
  const goc=hop.dataset.kloFile||'';
  const inp=hop.querySelector('input[data-klo-input]');
  if(hop.dataset.dangGui==='1') return;
  if(!XG.token()){
    kloTt(hop,'<span class="warn">⚠️ Chưa kết nối GitHub. Dán token ở mục <b>🔑 Kết nối GitHub</b> phía trên.</span>');
    if(inp) inp.value='';
    return;
  }
  hop.dataset.dangGui='1';
  let pid='';
  if(window.XGProg){
    XGProg.batDau(loai==='anh'?'Đang úp ảnh…':'Đang úp video…',1);
    pid=XGProg.them(file.name||goc||'tệp');
  }
  try{
    let blob=file, dich=goc, ext='', guiInbox=false, metaSlot=null;
    if(loai==='anh'){
      const directPng=!!(hop.querySelector('[data-klo-alpha]')||{}).checked;
      if(hop.dataset.kloInbox==='1' && !directPng){
        ext=kloDuoiAnh(file);
        if(!ext) throw new Error('Chỉ nhận ảnh .png, .jpg, .jpeg hoặc .webp.');
        if(file.size > 20*1024*1024)
          throw new Error('Ảnh quá lớn (>20 MB). Giảm kích thước rồi thử lại.');
        dich='xuong-inbox/taq-mon/'+goc.replace(/\\.[^.]+$/,'')+'.'+ext;
        blob=file;
        kloThanh(hop,55);
        kloTt(hop,`<span class="muted">Đang đưa ảnh gốc lên GitHub (${(blob.size/1024).toFixed(0)} KB)…</span>`);
        guiInbox=true;
      }else if(directPng){
        if(!/\\.png$/i.test(file.name) && file.type!=='image/png')
          throw new Error('Ô "PNG đã tách nền" chỉ nhận file .png.');
        if(file.size > 20*1024*1024)
          throw new Error('PNG quá lớn (>20 MB). Giảm kích thước nhưng giữ alpha rồi thử lại.');
        const sig=new Uint8Array(await file.slice(0,8).arrayBuffer());
        const png=[137,80,78,71,13,10,26,10];
        if(!png.every((v,i)=>sig[i]===v))
          throw new Error('Tệp không phải PNG thật. Không nén JPEG cho slot tách nền.');
        const chuan=await taqChuanHoaPng(file);
        blob=chuan.blob;
        metaSlot=taqMetaTuWR(chuan.wRatio);
        kloThanh(hop,55);
        kloTt(hop,`<span class="muted">Đang đưa PNG lên GitHub, giữ nguyên alpha (${(blob.size/1024).toFixed(0)} KB)…</span>`);
      }else{
        kloTt(hop,'<span class="muted">Đang nén ảnh trên máy…</span>');
        kloThanh(hop,15);
        blob=await kloNenAnh(file);
        kloThanh(hop,55);
        kloTt(hop,`<span class="muted">Đang đưa ảnh lên GitHub (${(blob.size/1024).toFixed(0)} KB)…</span>`);
      }
    }else{
      ext=kloDuoiVideo(file);
      if(!ext) throw new Error('Chỉ nhận video .mp4 hoặc .webm.');
      if(file.size > 80*1024*1024) throw new Error('Video quá lớn (>80 MB). Nén nhỏ hơn rồi thử lại.');
      dich=goc+'.'+ext;
      kloThanh(hop,35);
      kloTt(hop,`<span class="muted">Đang đưa video lên GitHub (${(file.size/1024/1024).toFixed(1)} MB)…</span>`);
    }
    await kloPutGitHub((guiInbox?'':'docs/assets/klo/')+dich, blob, 'Xưởng video: '+dich, p=>{
      if(pid) XGProg.capNhat(pid,'dang',p);
    });
    kloThanh(hop,100);
    if(pid) XGProg.capNhat(pid,'xong');
    if(metaSlot){
      TAQ_ANH.meta=TAQ_ANH.meta||{};
      TAQ_ANH.meta[dich]=metaSlot;
      try{ await taqAlbumLuu(); }catch(e){}
    }
    const url=URL.createObjectURL(blob);
    if(loai==='anh' && guiInbox){
      kloHienAnh(hop,url);
      hop.dataset.kloLocal=url;
      kloTt(hop,'<span class="ok">✅ Đã đưa ảnh gốc lên xuong-inbox/taq-mon.</span>'
        +'<span class="muted">GitHub Actions đang tách nền AI &amp; căn 3:4; PNG đích cập nhật sau ~1–2 phút. Ảnh xem là bản gốc.</span>');
      if(window.XGProg){
        XGProg.ketThuc();
        XGProg.theoDoiWorkflow({workflow:'tach-nen-taq.yml', label:'Bot tách nền',
          onDone:()=>{ if(typeof taqAlbumTai==='function') taqAlbumTai(); }});
      }
      return;
    }
    if(loai==='anh'){
      kloHienAnh(hop,url);
      hop.dataset.kloLocal=url;
      hop.dataset.kloSrc=kloRaw('docs/assets/klo/'+dich)+'?v='+Date.now();
    }else{
      kloHienVideo(hop,url);
      hop.dataset.kloLocal=url;
      hop.dataset.kloLocalExt=ext;
      if(ext==='mp4') hop.dataset.kloSrcMp4=kloRaw('docs/assets/klo/'+dich)+'?v='+Date.now();
      else hop.dataset.kloSrcWebm=kloRaw('docs/assets/klo/'+dich)+'?v='+Date.now();
    }
    kloCapNhat(hop.dataset.kloSlot,loai,true);
    kloTt(hop,'<span class="muted">✅ Đã đưa lên GitHub. Đang kiểm tra lại…</span>');
    const ok=await kloKiemTra(hop);
    if(ok) kloTt(hop,'<span class="ok">✅ Đã đưa lên GitHub và kiểm tra Đạt. Chờ ~1–2 phút để trang cập nhật.</span>');
    else kloTt(hop,'<span class="warn">⚠️ Đã đưa lên nhưng kiểm tra chưa đạt — xem dòng kiểm tra bên dưới.</span>');
  }catch(e){
    kloThanh(hop,0);
    if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,(window.XG?XG.loi(e):(e.message||e)));
    if(window.XGProg) XGProg.ketThuc();
    kloTt(hop,'<span class="warn">⚠️ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    hop.dataset.dangGui='';
    if(inp) inp.value='';
    if(pid && window.XGProg) XGProg.ketThuc();
  }
}
async function kloDoFile(){
  const hops=Array.prototype.slice.call(document.querySelectorAll('[data-klo-up]'));
  for(const hop of hops){
    const loai=hop.dataset.kloUp, ten=hop.dataset.kloFile||'';
    const badge=hop.parentElement && hop.parentElement.querySelector('[data-klo-badge="'+loai+'"]');
    if(badge && badge.textContent.indexOf('Đã có')>=0) continue;
    if(loai==='anh'){
      const ds=[hop.dataset.kloSrc||'', kloRaw('docs/assets/klo/'+ten)].filter(Boolean);
      for(const u of Array.from(new Set(ds))){
        const r=await kloTaiAnh(u);
        if(r.ok){ kloHienAnh(hop,u); kloCapNhat(hop.dataset.kloSlot,'anh',true); break; }
      }
    }else{
      const ds=[];
      if(hop.dataset.kloSrcMp4) ds.push(['mp4',hop.dataset.kloSrcMp4]);
      if(hop.dataset.kloSrcWebm) ds.push(['webm',hop.dataset.kloSrcWebm]);
      ds.push(['mp4',kloRaw('docs/assets/klo/'+ten+'.mp4')]);
      ds.push(['webm',kloRaw('docs/assets/klo/'+ten+'.webm')]);
      for(const [ext,u] of ds){
        const r=await kloTaiVideo(u);
        if(r.ok){ kloHienVideo(hop,u); kloCapNhat(hop.dataset.kloSlot,'video',true); break; }
      }
    }
  }
}
function khoiTaoKloUp(){
  document.querySelectorAll('[data-klo-up]').forEach(hop=>{
    const inp=hop.querySelector('input[data-klo-input]');
    if(!inp) return;
    inp.addEventListener('change',()=>{
      const ds=[...(inp.files||[])];
      if(hop.dataset.kloAlbum==='1'){
        if(ds.length) taqAlbumUp(hop,ds);
      }else{
        const f=ds[0];
        if(f) kloUpMot(hop,f);
      }
    });
  });
  if(document.readyState==='loading')
    document.addEventListener('DOMContentLoaded',kloQuetGitHub,{once:true});
  else setTimeout(kloQuetGitHub,0);
}

/* ===== Khoái Lạc Oa: kiểm tra file / tên slot / định dạng / tỷ lệ ===== */
function kloKiemTraTen(ten, loai){
  if(loai==='anh') return /^klo_(bg|npc)_[a-z0-9_]+\\.(jpe?g|png|webp)$/i.test(ten);
  return /^klo_vid_[a-z0-9_]+$/i.test(ten);
}
function kloKtDuong(url, ten, loai, ext){
  try{
    const p=decodeURIComponent(new URL(url, location.href).pathname).toLowerCase();
    const can=(loai==='anh'?ten:ten+'.'+(ext||'')).toLowerCase();
    return p.endsWith('/'+can);
  }catch(e){return false;}
}
function kloKtTiLe(w,h,tiLe){
  if(!w||!h) return false;
  const expect=tiLe==='9/16'?9/16:3/4;
  return Math.abs((w/h)-expect)<=0.03;
}
function kloTaiAnh(url){
  return new Promise(resolve=>{
    let done=false, timer=null;
    const finish=(ok,msg,w,h)=>{if(done)return;done=true;if(timer)clearTimeout(timer);resolve({ok:ok,msg:msg,w:w,h:h});};
    const img=new Image();
    timer=setTimeout(()=>finish(false,'Quá 10 giây chưa tải được file'),10000);
    img.onload=()=>finish(true,'',img.naturalWidth,img.naturalHeight);
    img.onerror=()=>finish(false,'Không tìm thấy file hoặc ảnh hỏng');
    img.src=url.startsWith('blob:')?url:url+(url.includes('?')?'&':'?')+'klo_kt='+Date.now();
  });
}
function kloTaiVideo(url){
  return new Promise(resolve=>{
    const v=document.createElement('video');
    v.preload='metadata'; v.muted=true; v.playsInline=true;
    let done=false, timer=null;
    const finish=(ok,msg,w,h)=>{
      if(done)return; done=true; if(timer)clearTimeout(timer);
      v.onloadedmetadata=null; v.onerror=null; v.removeAttribute('src');
      try{v.load();}catch(e){}
      resolve({ok:ok,msg:msg,w:w,h:h});
    };
    timer=setTimeout(()=>finish(false,'Quá 10 giây chưa tải được video'),10000);
    v.onloadedmetadata=()=>finish(true,'',v.videoWidth,v.videoHeight);
    v.onerror=()=>finish(false,'Không tìm thấy file hoặc video hỏng');
    v.src=url.startsWith('blob:')?url:url+(url.includes('?')?'&':'?')+'klo_kt='+Date.now();
    v.load();
  });
}
async function kloKiemTraAnh(hop){
  const ten=hop.dataset.kloFile||'';
  const tiLe=hop.dataset.kloTiLe||'3/4';
  if(!kloKiemTraTen(ten,'anh')) return {ok:false,msg:'Sai tên/định dạng slot: '+ten};
  const ds=[];
  if(hop.dataset.kloLocal) ds.push({url:hop.dataset.kloLocal, local:true});
  if(hop.dataset.kloSrc) ds.push({url:hop.dataset.kloSrc, local:false});
  const raw=kloRaw('docs/assets/klo/'+ten);
  if(!ds.some(x=>x.url===raw)) ds.push({url:raw, local:false});
  if(!ds.length) return {ok:false,msg:'Thiếu đường dẫn file'};
  let cuoi='';
  for(const c of ds){
    if(!c.local && !kloKtDuong(c.url,ten,'anh')){ cuoi='Sai đường dẫn slot: '+ten; continue; }
    const r=await kloTaiAnh(c.url);
    if(!r.ok){ cuoi=r.msg; continue; }
    if(!kloKtTiLe(r.w,r.h,tiLe)) return {ok:false,msg:'Sai tỷ lệ: '+r.w+'×'+r.h+', cần '+tiLe};
    return {ok:true,url:c.url,msg:'Đúng slot <code>'+ten+'</code> · '+r.w+'×'+r.h+' · '+tiLe};
  }
  return {ok:false,msg:cuoi||'Không tìm thấy file hoặc ảnh hỏng'};
}
async function kloKiemTraVideo(hop){
  const ten=hop.dataset.kloFile||'';
  const tiLe=hop.dataset.kloTiLe||'3/4';
  if(!kloKiemTraTen(ten,'video')) return {ok:false,msg:'Sai tên slot video: '+ten};
  const ds=[];
  if(hop.dataset.kloLocal) ds.push({url:hop.dataset.kloLocal, ext:hop.dataset.kloLocalExt||'mp4', local:true});
  if(hop.dataset.kloSrcMp4) ds.push({url:hop.dataset.kloSrcMp4, ext:'mp4', local:false});
  if(hop.dataset.kloSrcWebm) ds.push({url:hop.dataset.kloSrcWebm, ext:'webm', local:false});
  for(const ext of ['mp4','webm']){
    const raw=kloRaw('docs/assets/klo/'+ten+'.'+ext);
    if(!ds.some(x=>x.url===raw)) ds.push({url:raw, ext:ext, local:false});
  }
  let cuoi='';
  for(const c of ds){
    if(!c.local && !kloKtDuong(c.url,ten,'video',c.ext)){ cuoi='Sai đường dẫn slot: '+ten; continue; }
    const r=await kloTaiVideo(c.url);
    if(!r.ok){ cuoi=r.msg; continue; }
    if(!kloKtTiLe(r.w,r.h,tiLe)) return {ok:false,msg:'Sai tỷ lệ: '+r.w+'×'+r.h+', cần '+tiLe};
    return {ok:true,url:c.url,ext:c.ext,msg:'Đúng slot <code>'+ten+'.'+c.ext+'</code> · '+r.w+'×'+r.h+' · '+tiLe};
  }
  return {ok:false,msg:cuoi||'Không tìm thấy file .mp4/.webm đúng slot'};
}
async function kloKiemTra(hop){
  if(!hop) return false;
  const tt=hop.querySelector('.klo-kt-tt');
  if(tt){tt.hidden=false;tt.className='klo-kt-tt dang';tt.textContent='⏳ Đang kiểm tra…';}
  const r=hop.dataset.kloUp==='anh'?await kloKiemTraAnh(hop):await kloKiemTraVideo(hop);
  if(tt){tt.hidden=false;tt.className='klo-kt-tt '+(r.ok?'dat':'loi');
    tt.innerHTML=(r.ok?'✅ Đạt — ':'⚠️ Lỗi — ')+r.msg;}
  if(r.ok){
    kloCapNhat(hop.dataset.kloSlot,hop.dataset.kloUp,true);
    if(r.url){
      if(hop.dataset.kloUp==='anh') kloHienAnh(hop,r.url);
      else kloHienVideo(hop,r.url);
    }
  }
  return r.ok;
}
async function kloKiemTraTatCa(){
  const nut=document.getElementById('klo-kt-tat-ca');
  const tt=document.getElementById('klo-tong-ket-tt');
  const hops=Array.prototype.slice.call(document.querySelectorAll('[data-klo-up]'));
  if(!hops.length) return;
  if(nut){nut.disabled=true;nut.classList.add('dang');nut.textContent='⏳ Đang kiểm tra…';}
  if(tt) tt.textContent='Đang kiểm tra '+hops.length+' slot…';
  const kq=await Promise.all(hops.map(h=>kloKiemTra(h)));
  let a=0,v=0,na=0,nv=0;
  hops.forEach((h,i)=>{
    if(h.dataset.kloUp==='anh'){na++; if(kq[i])a++;}
    else {nv++; if(kq[i])v++;}
  });
  if(tt) tt.innerHTML='<b class="'+(a===na?'ok':'warn')+'">'+a+'/'+na+' ảnh</b> · '
    +'<b class="'+(v===nv?'ok':'warn')+'">'+v+'/'+nv+' video</b> sẵn sàng';
  if(nut){nut.disabled=false;nut.classList.remove('dang');nut.textContent='🔄 Kiểm tra tất cả';}
}

/* ===== Gọi món: danh sách video từng món ===== */
const TAQ_JSON_PATH='docs/assets/klo/taq-mon-video.json';
const TAQ_JSON_RAW=KLO_RAW+TAQ_JSON_PATH;
const TAQ_JSON_LOCAL='../assets/klo/taq-mon-video.json';
const TAQ_ANH_PATH='docs/assets/klo/taq-mon-anh.json';
const TAQ_ANH_RAW=KLO_RAW+TAQ_ANH_PATH;
const TAQ_ANH_LOCAL='../assets/klo/taq-mon-anh.json';
const TAQ_NL=String.fromCharCode(10);
let TAQ_ANH={};

function taqAlbumEsc(s){
  return String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function taqAlbumChuan(ds){
  const out={};
  (ds&&typeof ds==='object'?Object.keys(ds):[]).forEach(k=>{
    if(k==='meta') return;
    out[k]=Array.isArray(ds[k])?ds[k].map(x=>String(x||'').split('/').pop()).filter(Boolean):[];
  });
  if(ds && ds.meta && typeof ds.meta==='object' && !Array.isArray(ds.meta)) out.meta=ds.meta;
  return out;
}
function taqAlbumTenGoc(ten){
  return String(ten||'').replace(/\.png$/i,'');
}
async function taqXoaInboxCungTen(tenPng, ma, cache){
  const base=taqAlbumTenGoc(tenPng);
  if(!base) return [];
  const duoiChoPhep=['.jpg','.jpeg','.webp','.png'];
  let ds=cache && Array.isArray(cache.ds) ? cache.ds : null;
  if(!ds){
    try{
      const r=await XG.api('/repos/'+XG.REPO+'/contents/xuong-inbox/taq-mon?ref=main');
      ds=Array.isArray(r)?r:[];
      if(cache) cache.ds=ds;
    }catch(e){
      if(e && (e.status===404 || e.status===409)) return [];
      throw e;
    }
  }
  const can=ds.filter(f=>{
    if(!f || f.type!=='file' || !f.name) return false;
    const ten=String(f.name);
    if(ten.slice(0,base.length).toLowerCase()!==base.toLowerCase()) return false;
    return duoiChoPhep.includes(ten.slice(base.length).toLowerCase());
  });
  const daXoa=[];
  for(const f of can){
    try{
      await XG.api('/repos/'+XG.REPO+'/contents/'+f.path,{method:'DELETE',
        body:{message:'Xưởng video: xoá gốc inbox '+ma+' — '+f.name+' [skip tach-nen]',
              sha:f.sha,branch:'main'}});
      daXoa.push(f.name);
      if(cache && Array.isArray(cache.ds)) cache.ds=cache.ds.filter(x=>x.path!==f.path);
    }catch(e){
      if(!e || e.status!==404) throw e;
    }
  }
  return daXoa;
}

const TAQ_CHON={};
let TAQ_DANG_XOA=false;

function taqAlbumSet(ma){
  if(!TAQ_CHON[ma]) TAQ_CHON[ma]=new Set();
  return TAQ_CHON[ma];
}
function taqAlbumToggleChon(ma, ten){
  if(TAQ_DANG_XOA) return;
  const s=taqAlbumSet(ma);
  if(s.has(ten)) s.delete(ten); else s.add(ten);
  taqAlbumHien(ma);
}
function taqAlbumChonTatCa(ma){
  if(TAQ_DANG_XOA) return;
  const ds=TAQ_ANH[ma]||[];
  const s=taqAlbumSet(ma);
  if(s.size>=ds.length && ds.length>0) s.clear();
  else ds.forEach(t=>s.add(t));
  taqAlbumHien(ma);
}
function taqAlbumHien(ma){
  const hop=document.querySelector('[data-taq-album="'+ma+'"]');
  if(!hop) return;
  const ds=TAQ_ANH[ma]||[];
  const count=hop.querySelector('[data-taq-album-count]');
  const thumbs=hop.querySelector('[data-taq-album-thumbs]');
  if(count) count.textContent=ds.length+' ảnh';
  if(!thumbs) return;
  const s=taqAlbumSet(ma);
  [...s].forEach(t=>{ if(!ds.includes(t)) s.delete(t); });
  if(!ds.length){
    thumbs.innerHTML='<span class="taq-album-rong">Chưa có ảnh — up ảnh đầu tiên cho món này.</span>';
    return;
  }
  const tatCa=(s.size===ds.length && ds.length>0);
  const bar='<div class="taq-album-bar" style="width:100%">'
    +'<div class="taq-album-bar-btns">'
    +'<button type="button" class="taq-album-btn" data-taq-ma="'+taqAlbumEsc(ma)+'" onclick="taqAlbumChonTatCa(this.dataset.taqMa)"'+(TAQ_DANG_XOA?' disabled':'')+'>'+(tatCa?'Bỏ chọn hết':'Chọn tất cả')+'</button>'
    +'<button type="button" class="taq-album-btn taq-album-btn-del" data-taq-ma="'+taqAlbumEsc(ma)+'" onclick="taqAlbumXoaHangLoat(this.dataset.taqMa)"'+((!s.size||TAQ_DANG_XOA)?' disabled':'')+'>🗑 Xoá'+(s.size?' '+s.size+' ảnh':' hàng loạt')+'</button>'
    +'</div></div>';
  thumbs.innerHTML=bar+ds.map(ten=>{
    const chon=s.has(ten);
    return '<span class="taq-album-thumb'+(chon?' chon':'')+'" data-taq-album-thumb="'+taqAlbumEsc(ten)+'" data-taq-ma="'+taqAlbumEsc(ma)+'" data-taq-ten="'+taqAlbumEsc(ten)+'" onclick="taqAlbumToggleChon(this.dataset.taqMa,this.dataset.taqTen)">'
      +'<img src="../assets/klo/'+encodeURIComponent(ten)+'?v='+Date.now()+'" alt="" loading="lazy">'
      +'<button type="button" class="taq-album-tick" aria-label="Chọn '+taqAlbumEsc(ten)+'" onclick="event.stopPropagation();taqAlbumToggleChon(this.parentNode.dataset.taqMa,this.parentNode.dataset.taqTen)">'+(chon?'✓':'')+'</button>'
      +'<button type="button" class="taq-album-xoa" data-taq-ma="'+taqAlbumEsc(ma)+'" data-taq-ten="'+taqAlbumEsc(ten)+'" '
      +'onclick="event.stopPropagation();taqAlbumXoa(this)" title="Xoá '+taqAlbumEsc(ten)+'">✕</button>'
      +(hop.dataset.taqXtdCo!==undefined
        ?'<button type="button" class="taq-album-xtd" data-taq-xtd-ma="'+taqAlbumEsc(ma)+'" data-taq-xtd-ten="'+taqAlbumEsc(ten)+'" '
          +'onclick="event.stopPropagation();taqXtdHien(this.dataset.taqXtdMa,this.dataset.taqXtdTen)" '
          +'title="Xuân Thu Đồ của '+taqAlbumEsc(ten)+'">📜 '+(TAQ_XTD[ten] instanceof Array?TAQ_XTD[ten].length:0)+'</button>'
        :'')
      +(hop.dataset.taqLatCo!==undefined
        ?'<button type="button" class="taq-album-lat" data-taq-lat-ma="'+taqAlbumEsc(ma)+'" data-taq-lat-ten="'+taqAlbumEsc(ten)+'" '
          +'onclick="event.stopPropagation();taqLatHien(this.dataset.taqLatMa,this.dataset.taqLatTen)" '
          +'title="Lưu Ảnh Thạch của '+taqAlbumEsc(ten)+'">🎬 '+(TAQ_LAT[ten] instanceof Array?TAQ_LAT[ten].length:0)+'</button>'
        :'')
      +'</span>';
  }).join('');
}
function taqAlbumHienTatCa(){
  document.querySelectorAll('[data-taq-album]').forEach(h=>taqAlbumHien(h.dataset.taqAlbum));
}
function taqAlbumTt(ma, html){
  const hop=document.querySelector('[data-taq-album="'+ma+'"]');
  const tt=hop && hop.querySelector('[data-taq-album-tt]');
  if(!tt) return;
  tt.hidden=false; tt.innerHTML=html;
}
async function taqAlbumTai(){
  const e=document.getElementById('taq-album-nhap');
  try{
    if(e) TAQ_ANH=taqAlbumChuan(JSON.parse(e.textContent||'{}'));
  }catch(err){ TAQ_ANH={}; }
  taqAlbumHienTatCa();
  try{
    let r=await fetch(TAQ_ANH_LOCAL+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) r=await fetch(TAQ_ANH_RAW+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    TAQ_ANH=taqAlbumChuan(await r.json());
    taqAlbumHienTatCa();
  }catch(err){
    taqAlbumHienTatCa();
  }
}
async function taqAlbumLuu(){
  const blob=new Blob([JSON.stringify(TAQ_ANH,null,1)+TAQ_NL],{type:'application/json'});
  await kloPutGitHub(TAQ_ANH_PATH,blob,'Xưởng video: cập nhật taq-mon-anh.json [skip tach-nen]');
}
function taqAlbumSoLonNhat(ds){
  let lon=0;
  (ds||[]).forEach(ten=>{
    const m=String(ten).match(/_mon_0[1-8](?:_(\\d{2,}))?\\.png$/i);
    if(!m) return;
    lon=Math.max(lon,m[1]?parseInt(m[1],10):1);
  });
  return lon;
}
function taqAlbumTenMoi(base, so, ext){
  const stem=String(base||'').replace(/\\.[^.]+$/,'');
  return stem+(so<=1?'':'_'+String(so).padStart(2,'0'))+ext;
}
// --- Căn đều khung 3:4 cho ảnh tiểu nhị úp thẳng PNG (khớp tools/xuong/taq_anh_meta.py) ---
const TAQ_KHUNG={rong:900,cao:1200,leTren:0.05,leDay:0.015,leNgang:0.03,alpha:24};
function taqAnhBBox(dt,w,h){
  let l=w,t=h,r=-1,b=-1;
  for(let y=0;y<h;y++){
    const dong=y*w*4;
    for(let x=0;x<w;x++){
      if(dt[dong+x*4+3]>TAQ_KHUNG.alpha){
        if(x<l)l=x;
        if(x>r)r=x;
        if(y<t)t=y;
        b=y;
      }
    }
  }
  return r<0?null:{l:l,t:t,r:r+1,b:b+1};
}
function taqWChuan(){
  const m=(typeof TAQ_ANH==='object'&&TAQ_ANH&&TAQ_ANH.meta)||{};
  const ds=Object.keys(m).map(k=>Number(m[k]&&m[k].w_ratio)).filter(v=>v>0&&isFinite(v));
  if(!ds.length) return 0.69;
  ds.sort((a,b)=>a-b);
  const n=ds.length,giua=Math.floor(n/2);
  return n%2?ds[giua]:(ds[giua-1]+ds[giua])/2;
}
function taqMetaTuWR(wRatio){
  let z=Math.pow(taqWChuan()/wRatio,0.7);
  if(!isFinite(z)||z<=0) z=1;
  z=Math.round(Math.max(0.86,Math.min(1.35,z))*1000)/1000;
  return {zoom:z,originY:z>=1?0:1,w_ratio:Math.round(wRatio*1000)/1000};
}
async function taqAnhBitmap(file){
  if(window.createImageBitmap){
    try{ return await createImageBitmap(file); }catch(e){}
  }
  return await new Promise((ok,loi)=>{
    const u=URL.createObjectURL(file), im=new Image();
    im.onload=()=>{ URL.revokeObjectURL(u); ok(im); };
    im.onerror=()=>{ URL.revokeObjectURL(u); loi(new Error('Không đọc được ảnh.')); };
    im.src=u;
  });
}
async function taqChuanHoaPng(file){
  const K=TAQ_KHUNG;
  const bmp=await taqAnhBitmap(file);
  const W=bmp.width||bmp.naturalWidth, H=bmp.height||bmp.naturalHeight;
  if(!W||!H) return {blob:file,wRatio:0,lech:false};
  // Đo alpha bbox trên canvas thu nhỏ (an toàn giới hạn canvas của iOS).
  const f=Math.min(1,Math.sqrt(4000000/(W*H)));
  const mw=Math.max(1,Math.round(W*f)), mh=Math.max(1,Math.round(H*f));
  const doCanvas=document.createElement('canvas');
  doCanvas.width=mw; doCanvas.height=mh;
  const gd=doCanvas.getContext('2d');
  gd.drawImage(bmp,0,0,mw,mh);
  const bb=taqAnhBBox(gd.getImageData(0,0,mw,mh).data,mw,mh);
  const srcBb=bb?{l:bb.l/f,t:bb.t/f,r:bb.r/f,b:bb.b/f}:{l:0,t:0,r:W,b:H};
  const sw=srcBb.r-srcBb.l, sh=srcBb.b-srcBb.t;
  const hRatio=sh/H, topRatio=srcBb.t/H, tyLe=W/H;
  const lech=Math.abs(tyLe-0.75)>0.01||Math.abs(hRatio-0.935)>0.02||Math.abs(topRatio-0.05)>0.02;
  if(!lech) return {blob:file,wRatio:sw/W,lech:false};
  const caoNV=Math.round(K.cao*(1-K.leTren-K.leDay));
  const rongNV=Math.round(K.rong*(1-2*K.leNgang));
  const scale=Math.min(caoNV/sh,rongNV/sw);
  const nw=Math.max(1,Math.round(sw*scale)), nh=Math.max(1,Math.round(sh*scale));
  const x=Math.floor((K.rong-nw)/2);
  let y=nh>=caoNV?Math.round(K.cao*K.leTren):(K.cao-nh-Math.round(K.cao*K.leDay));
  y=Math.max(0,Math.min(K.cao-nh,y));
  const cx=document.createElement('canvas');
  cx.width=K.rong; cx.height=K.cao;
  const gx=cx.getContext('2d');
  gx.imageSmoothingEnabled=true;
  gx.imageSmoothingQuality='high';
  gx.drawImage(bmp,srcBb.l,srcBb.t,sw,sh,x,y,nw,nh);
  const blob=await new Promise(r=>cx.toBlob(r,'image/png'));
  if(bmp.close) bmp.close();
  return {blob:blob||file,wRatio:nw/K.rong,lech:true};
}
/* ===== Xuân Thu Đồ: tranh gốc riêng từng tiểu nhị (4 món đặc biệt) ===== */
const TAQ_XTD_PATH='docs/assets/klo/taq-xuan-thu-do.json';
const TAQ_XTD_DIR='docs/assets/klo/xuan-thu-do/';
const TAQ_XTD_JSON='../assets/klo/taq-xuan-thu-do.json';
let TAQ_XTD={};
const TAQ_XTD_CHON={};
let TAQ_XTD_MA='';
let TAQ_XTD_DANG='';
let TAQ_XTD_DANG_XOA=false;

function taqXtdBase(ten){
  const t=String(ten||'').split('/').pop();
  const khongPng=t.toLowerCase().endsWith('.png')?t.slice(0,-4):t;
  return khongPng.indexOf('klo_npc_taq_mon_')===0?khongPng.slice(16):khongPng;
}
function taqXtdChuan(ds){
  const ra={};
  if(!ds || typeof ds!=='object' || Array.isArray(ds)) return ra;
  Object.keys(ds).forEach(k=>{
    ra[k]=Array.isArray(ds[k])?ds[k].map(x=>String(x||'').split('/').pop()).filter(Boolean):[];
  });
  return ra;
}
function taqXtdCua(ten){
  const ds=TAQ_XTD[ten];
  return Array.isArray(ds)?ds.slice():[];
}
function taqXtdSet(ten){
  if(!TAQ_XTD_CHON[ten]) TAQ_XTD_CHON[ten]=new Set();
  return TAQ_XTD_CHON[ten];
}
function taqXtdTt(html){
  const hop=document.querySelector('[data-taq-xtd="'+TAQ_XTD_MA+'"]');
  const tt=hop && hop.querySelector('[data-taq-xtd-tt]');
  if(!tt) return;
  tt.hidden=false; tt.innerHTML=html;
}
async function taqXtdTai(){
  try{
    const r=await fetch(TAQ_XTD_JSON+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    TAQ_XTD=taqXtdChuan(await r.json());
  }catch(e){ TAQ_XTD={}; }
  taqAlbumHienTatCa();
  if(TAQ_XTD_DANG) taqXtdHien(TAQ_XTD_MA,TAQ_XTD_DANG);
}
async function taqXtdLuu(){
  const blob=new Blob([JSON.stringify(TAQ_XTD,null,1)+TAQ_NL],{type:'application/json'});
  await kloPutGitHub(TAQ_XTD_PATH,blob,'Xưởng video: cập nhật taq-xuan-thu-do.json [skip tach-nen]');
}
function taqXtdSoLonNhat(ds,base){
  let lon=0;
  const dau='xtd_'+base+'_';
  (ds||[]).forEach(t=>{
    const ten=String(t);
    if(ten.indexOf(dau)!==0) return;
    const so=parseInt(ten.slice(dau.length).split('.')[0],10);
    if(so>lon) lon=so;
  });
  return lon;
}
function taqXtdAn(ma){
  const hop=document.querySelector('[data-taq-xtd="'+ma+'"]');
  if(hop) hop.hidden=true;
  if(TAQ_XTD_MA===ma) TAQ_XTD_MA='';
}
function taqXtdHien(ma,ten){
  TAQ_XTD_MA=ma||TAQ_XTD_MA;
  TAQ_XTD_DANG=ten||TAQ_XTD_DANG;
  const hop=document.querySelector('[data-taq-xtd="'+TAQ_XTD_MA+'"]');
  if(!hop) return;
  const ds=taqXtdCua(TAQ_XTD_DANG);
  const s=taqXtdSet(TAQ_XTD_DANG);
  [...s].forEach(t=>{ if(ds.indexOf(t)<0) s.delete(t); });
  hop.hidden=false;
  taqXlNoi(hop);
  const elTen=hop.querySelector('[data-taq-xtd-ten]');
  if(elTen) elTen.textContent=TAQ_XTD_DANG||'—';
  const elDem=hop.querySelector('[data-taq-xtd-dem]');
  if(elDem) elDem.textContent=ds.length+' tranh';
  const luoi=hop.querySelector('[data-taq-xtd-thumbs]');
  if(!luoi) return;
  if(!ds.length){
    luoi.innerHTML='<span class="taq-album-rong">Chưa có tranh Xuân Thu Đồ cho tiểu nhị này — up tranh gốc đầu tiên.</span>';
    return;
  }
  const tatCa=(s.size===ds.length);
  const bar='<div class="taq-album-bar" style="width:100%"><div class="taq-album-bar-btns">'
    +'<button type="button" class="taq-album-btn" data-taq-xtd-ten="'+taqAlbumEsc(TAQ_XTD_DANG)+'" onclick="taqXtdChonTatCa(this.dataset.taqXtdTen)"'+(TAQ_XTD_DANG_XOA?' disabled':'')+'>'+(tatCa?'Bỏ chọn hết':'Chọn tất cả')+'</button>'
    +'<button type="button" class="taq-album-btn taq-album-btn-del" data-taq-xtd-ten="'+taqAlbumEsc(TAQ_XTD_DANG)+'" onclick="taqXtdXoaHangLoat(this.dataset.taqXtdTen)"'+((!s.size||TAQ_XTD_DANG_XOA)?' disabled':'')+'>🗑 Xoá'+(s.size?' '+s.size+' tranh':'')+'</button>'
    +'</div><span>'+(s.size?s.size+' chọn':ds.length+' tranh')+'</span></div>';
  luoi.innerHTML=bar+ds.map(anh=>{
    const chon=s.has(anh);
    return '<span class="taq-album-thumb taq-xtd-thumb'+(chon?' chon':'')+'" data-taq-xtd-anh="'+taqAlbumEsc(anh)+'" data-taq-xtd-ten="'+taqAlbumEsc(TAQ_XTD_DANG)+'" '
      +'onclick="taqXtdToggleChon(this.dataset.taqXtdTen,this.dataset.taqXtdAnh)">'
      +'<img src="../assets/klo/xuan-thu-do/'+encodeURIComponent(anh)+'?v='+Date.now()+'" alt="" loading="lazy">'
      +'<button type="button" class="taq-album-tick" aria-label="Chọn '+taqAlbumEsc(anh)+'" onclick="event.stopPropagation();taqXtdToggleChon(this.parentNode.dataset.taqXtdTen,this.parentNode.dataset.taqXtdAnh)">'+(chon?'✓':'')+'</button>'
      +'<button type="button" class="taq-album-xu-ly" data-taq-xtd-anh="'+taqAlbumEsc(anh)+'" data-taq-xtd-ten="'+taqAlbumEsc(TAQ_XTD_DANG)+'" '
      +'onclick="event.stopPropagation();taqXtdXuLyLai(this)" title="Xoá watermark + làm nét lại '+taqAlbumEsc(anh)+'">✨</button>'
      +'<button type="button" class="taq-album-wm" data-taq-xtd-anh="'+taqAlbumEsc(anh)+'" data-taq-xtd-ten="'+taqAlbumEsc(TAQ_XTD_DANG)+'" '
      +'onclick="event.stopPropagation();taqWmMo(this.dataset.taqXtdTen,this.dataset.taqXtdAnh)" title="Khoanh tay vùng watermark của '+taqAlbumEsc(anh)+'">🧽</button>'
      +'<button type="button" class="taq-album-xoa" data-taq-xtd-anh="'+taqAlbumEsc(anh)+'" data-taq-xtd-ten="'+taqAlbumEsc(TAQ_XTD_DANG)+'" '
      +'onclick="event.stopPropagation();taqXtdXoa(this)" title="Xoá '+taqAlbumEsc(anh)+'">✕</button></span>';
  }).join('');
}
function taqXtdToggleChon(ten,anh){
  const s=taqXtdSet(ten);
  if(s.has(anh)) s.delete(anh); else s.add(anh);
  taqXtdHien(TAQ_XTD_MA,ten);
}
function taqXtdChonTatCa(ten){
  const ds=taqXtdCua(ten), s=taqXtdSet(ten);
  if(s.size>=ds.length && ds.length) s.clear();
  else ds.forEach(t=>s.add(t));
  taqXtdHien(TAQ_XTD_MA,ten);
}
const TAQ_XL_KHOA='taq_xu_ly_anh';
let TAQ_XL={wm:true,net:true,dai:0};
function taqXlDoc(){
  try{
    const o=JSON.parse(localStorage.getItem(TAQ_XL_KHOA)||'{}');
    if(typeof o.wm==='boolean') TAQ_XL.wm=o.wm;
    if(typeof o.net==='boolean') TAQ_XL.net=o.net;
    const d=parseInt(o.dai,10);
    if(d>=0 && d<=25) TAQ_XL.dai=d;
  }catch(e){}
}
function taqXlLuu(){
  try{ localStorage.setItem(TAQ_XL_KHOA,JSON.stringify(TAQ_XL)); }catch(e){}
}
function taqXlNoi(hop){
  const o=hop && hop.querySelector('[data-taq-xtd-loc]');
  if(!o) return;
  const wm=o.querySelector('[data-taq-xtd-wm]'), net=o.querySelector('[data-taq-xtd-net]'), dai=o.querySelector('[data-taq-xtd-dai]');
  if(wm){ wm.checked=TAQ_XL.wm; wm.onchange=()=>{ TAQ_XL.wm=wm.checked; taqXlLuu(); }; }
  if(net){ net.checked=TAQ_XL.net; net.onchange=()=>{ TAQ_XL.net=net.checked; taqXlLuu(); }; }
  if(dai){
    dai.value=TAQ_XL.dai;
    dai.onchange=()=>{
      let v=parseInt(dai.value,10);
      if(!(v>=0)) v=0;
      if(v>25) v=25;
      TAQ_XL.dai=v; dai.value=v; taqXlLuu();
    };
  }
}
function taqXlTuyChon(hop){
  const o=hop && hop.querySelector('[data-taq-xtd-loc]');
  if(!o) return {wm:TAQ_XL.wm, net:TAQ_XL.net, dai:TAQ_XL.dai};
  const wm=o.querySelector('[data-taq-xtd-wm]'), net=o.querySelector('[data-taq-xtd-net]'), dai=o.querySelector('[data-taq-xtd-dai]');
  const so=parseInt(dai && dai.value,10);
  return {
    wm:wm?wm.checked:TAQ_XL.wm,
    net:net?net.checked:TAQ_XL.net,
    dai:so>=0 && so<=25 ? so : TAQ_XL.dai
  };
}
function taqXlAnh(file){
  return new Promise((ok,loi)=>{
    const u=URL.createObjectURL(file);
    const im=new Image();
    im.onload=()=>{ URL.revokeObjectURL(u); ok(im); };
    im.onerror=()=>{ URL.revokeObjectURL(u); loi(new Error('không đọc được ảnh (máy này không hỗ trợ định dạng đó)')); };
    im.src=u;
  });
}
function taqXlLamMem(ctx,w,y0,cao,heSo){
  const nho=document.createElement('canvas');
  nho.width=Math.max(1,Math.round(w/heSo));
  nho.height=Math.max(1,Math.round(cao/heSo));
  const c=nho.getContext('2d');
  c.drawImage(ctx.canvas,0,y0,w,cao,0,0,nho.width,nho.height);
  ctx.save();
  ctx.beginPath(); ctx.rect(0,y0,w,cao); ctx.clip();
  ctx.imageSmoothingEnabled=true; ctx.imageSmoothingQuality='high';
  ctx.drawImage(nho,0,0,nho.width,nho.height,0,y0,w,cao);
  ctx.restore();
}
function taqXlXoaWatermark(ctx,w,h,dai){
  const phan=Math.max(0,Math.min(25,Number(dai)||0));
  const cao=Math.round(h*phan/100);
  if(cao<2) return 0;
  const y0=h-cao;
  const nguon=Math.min(cao,Math.max(2,Math.round(h*0.12)));
  if(nguon<2 || y0<nguon) return 0;
  const tmp=document.createElement('canvas');
  tmp.width=w; tmp.height=nguon;
  const tc=tmp.getContext('2d');
  tc.translate(0,nguon); tc.scale(1,-1);
  tc.drawImage(ctx.canvas,0,y0-nguon,w,nguon,0,0,w,nguon);
  ctx.save();
  ctx.beginPath(); ctx.rect(0,y0,w,cao); ctx.clip();
  ctx.imageSmoothingEnabled=true; ctx.imageSmoothingQuality='high';
  ctx.drawImage(tmp,0,0,w,nguon,0,y0,w,cao);
  ctx.restore();
  // làm mờ lan qua mép trên dải để giấu đường nối
  const yMem=Math.max(0,y0-Math.round(cao*0.35));
  taqXlLamMem(ctx,w,yMem,h-yMem,6);
  return cao;
}
function taqXlLamMemHop(ctx,x,y,bw,bh,heSo){
  const W=ctx.canvas.width,H=ctx.canvas.height;
  x=Math.max(0,Math.round(x)); y=Math.max(0,Math.round(y));
  bw=Math.min(Math.round(bw),W-x); bh=Math.min(Math.round(bh),H-y);
  if(bw<2||bh<2) return;
  const nho=document.createElement('canvas');
  nho.width=Math.max(1,Math.round(bw/heSo)); nho.height=Math.max(1,Math.round(bh/heSo));
  const c=nho.getContext('2d');
  c.drawImage(ctx.canvas,x,y,bw,bh,0,0,nho.width,nho.height);
  ctx.save(); ctx.beginPath(); ctx.rect(x,y,bw,bh); ctx.clip();
  ctx.imageSmoothingEnabled=true; ctx.imageSmoothingQuality='high';
  ctx.drawImage(nho,0,0,nho.width,nho.height,x,y,bw,bh);
  ctx.restore();
}
// Vá một hình chữ nhật bất kỳ bằng nội dung lật gương ngay cạnh nó + làm mờ mép.
function taqXlVaHop(ctx,x,y,bw,bh){
  const W=ctx.canvas.width,H=ctx.canvas.height;
  x=Math.max(0,Math.round(x)); y=Math.max(0,Math.round(y));
  bw=Math.min(Math.round(bw),W-x); bh=Math.min(Math.round(bh),H-y);
  if(bw<2||bh<2) return false;
  const sh=Math.min(bh,H);
  let sy;
  if(y-sh>=0) sy=y-sh;
  else if(y+bh+sh<=H) sy=y+bh;
  else return false;
  const tmp=document.createElement('canvas'); tmp.width=bw; tmp.height=sh;
  const tc=tmp.getContext('2d');
  tc.translate(0,sh); tc.scale(1,-1);
  tc.drawImage(ctx.canvas,x,sy,bw,sh,0,0,bw,sh);
  ctx.save(); ctx.beginPath(); ctx.rect(x,y,bw,bh); ctx.clip();
  ctx.imageSmoothingEnabled=true; ctx.imageSmoothingQuality='high';
  ctx.drawImage(tmp,0,0,bw,sh,x,y,bw,bh);
  ctx.restore();
  taqXlLamMemHop(ctx,x-bw*0.06,y-bh*0.4,bw*1.12,bh*1.8,5);
  return true;
}
/* eslint-disable */
// Co mặt nạ nhị phân (hình vuông, tách 2 bước ngang-dọc cho rẻ).
function taqXlCoNhiPhan(a,W,H,r){
  const t=new Uint8Array(W*H), o=new Uint8Array(W*H);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    let v=1;
    for(let k=-r;k<=r;k++){ const nx=x+k; if(nx<0||nx>=W||!a[y*W+nx]){ v=0; break; } }
    t[y*W+x]=v;
  }
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    let v=1;
    for(let k=-r;k<=r;k++){ const ny=y+k; if(ny<0||ny>=H||!t[ny*W+x]){ v=0; break; } }
    o[y*W+x]=v;
  }
  return o;
}
// Nền ước lượng "bền với chữ": trung vị theo từng cột và từng hàng (chữ chỉ chiếm một dải
// nên trung vị vẫn là màu nền), lấy trung bình hai hướng.
function taqXlNenHop(d,W,H){
  const trung=m=>{ m.sort((a,b)=>a-b); return m[m.length>>1]; };
  const cot=new Float32Array(W*3), hang=new Float32Array(H*3);
  for(let x=0;x<W;x++){
    const a=[],b=[],c=[];
    for(let y=0;y<H;y++){ const i=(y*W+x)*4; a.push(d[i]); b.push(d[i+1]); c.push(d[i+2]); }
    cot[x*3]=trung(a); cot[x*3+1]=trung(b); cot[x*3+2]=trung(c);
  }
  for(let y=0;y<H;y++){
    const a=[],b=[],c=[];
    for(let x=0;x<W;x++){ const i=(y*W+x)*4; a.push(d[i]); b.push(d[i+1]); c.push(d[i+2]); }
    hang[y*3]=trung(a); hang[y*3+1]=trung(b); hang[y*3+2]=trung(c);
  }
  const ra=new Float32Array(W*H*3);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const p=(y*W+x)*3;
    ra[p]=(cot[x*3]+hang[y*3])/2;
    ra[p+1]=(cot[x*3+1]+hang[y*3+1])/2;
    ra[p+2]=(cot[x*3+2]+hang[y*3+2])/2;
  }
  return ra;
}
// Nhỏ nhất trong ô 5×5 (tách 2 bước ngang-dọc) — để biết "điểm này có phải đỉnh sáng lồi lên".
function taqXlNhoNhat(d,W,H){
  const n=W*H, lum=new Float32Array(n), t=new Float32Array(n), o=new Float32Array(n);
  for(let p=0;p<n;p++){ const i=p*4; lum[p]=0.299*d[i]+0.587*d[i+1]+0.114*d[i+2]; }
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    let m=lum[y*W+x];
    for(let k=-2;k<=2;k++){ const nx=x+k; if(nx>=0&&nx<W){ const v=lum[y*W+nx]; if(v<m)m=v; } }
    t[y*W+x]=m;
  }
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    let m=t[y*W+x];
    for(let k=-2;k<=2;k++){ const ny=y+k; if(ny>=0&&ny<H){ const v=t[ny*W+x]; if(v<m)m=v; } }
    o[y*W+x]=m;
  }
  return o;
}
// ===== Dò chữ theo MẪU CHỮ người dùng nhập (không cần OCR) =====
// Người dùng gõ đúng chữ watermark (vd "lovecutes.com"); ta vẽ chữ đó bằng vài font, khớp vào
// khung theo ảnh biên, rồi lấy ĐÚNG NÉT CHỮ làm mặt nạ → xoá được cả chữ mờ/bán trong suốt.
const TAQ_WM_FONT=[
  'system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif',
  'Georgia, Times New Roman, serif',
  'ui-monospace, Menlo, Consolas, monospace'
];
const TAQ_WM_BAND={tl:[0.03,0.02,0.44,0.16],tr:[0.53,0.02,0.44,0.16],
                   dl:[0.03,0.80,0.44,0.16],dr:[0.53,0.80,0.44,0.16],day:[0.02,0.85,0.96,0.14]};
const TAQ_WM_DIEM_TOI_THIEU=0.55;  // dò toàn ảnh: phải khớp rõ mới khoanh
const TAQ_WM_DIEM_TRONG_HOP=0.30;  // trong khung người dùng khoanh (0,18 từng khớp nhầm); chỉ là GỢI Ý — lưới an toàn mới quyết định
// Độ lớn đường biên (Sobel) của vùng xám — dùng để so khớp mẫu chữ với ảnh.
function taqXlBienXam(d,W,H){
  const n=W*H, lum=new Float32Array(n), s=new Float32Array(n);
  for(let p=0;p<n;p++){ const i=p*4; lum[p]=0.299*d[i]+0.587*d[i+1]+0.114*d[i+2]; }
  for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
    const p=y*W+x, gx=lum[p+1]-lum[p-1], gy=lum[p+W]-lum[p-W];
    s[p]=Math.sqrt(gx*gx+gy*gy);
  }
  return s;
}
// Vẽ chữ thành mặt nạ nhị phân (1 = nét chữ).
function taqXlMauChu(chu,px,font){
  const c=document.createElement('canvas');
  const m0=c.getContext('2d');
  m0.font='bold '+px+'px '+font;
  const rong=Math.max(2,Math.ceil(m0.measureText(chu).width)+2);
  const cao=Math.max(2,Math.ceil(px*1.4));
  c.width=rong; c.height=cao;
  const k=c.getContext('2d',{willReadFrequently:true});
  k.font='bold '+px+'px '+font;
  k.textBaseline='middle';
  k.fillStyle='#fff';
  k.fillText(chu,1,cao/2);
  const d=k.getImageData(0,0,rong,cao).data;
  const m=new Uint8Array(rong*cao);
  let dem=0;
  for(let p=0;p<rong*cao;p++) if(d[p*4+3]>100){ m[p]=1; dem++; }
  return {w:rong,h:cao,m:m,dem:dem};
}
// Tìm chữ trong một vùng: trả {x,y,w,h,diem,mau,sc} theo toạ độ ẢNH GỐC (diem càng cao càng khớp).
function taqXlTimChuMau(ctx,X,Y,W,H,chu){
  if(!chu || chu.length<2 || W<12 || H<10) return null;
  const sc=Math.min(1,Math.sqrt(120000/Math.max(1,W*H)));
  const w=Math.max(12,Math.round(W*sc)), h=Math.max(10,Math.round(H*sc));
  const c=document.createElement('canvas'); c.width=w; c.height=h;
  const k=c.getContext('2d',{willReadFrequently:true});
  k.drawImage(ctx.canvas,X,Y,W,H,0,0,w,h);
  const d=k.getImageData(0,0,w,h).data;
  const bien=taqXlBienXam(d,w,h);
  let tong=0;
  for(let p=0;p<w*h;p++) tong+=bien[p];
  const tb=tong/(w*h)+1e-6;
  const ung=[];
  for(let fi=0;fi<TAQ_WM_FONT.length;fi++){
    for(let ti=0;ti<5;ti++){
      const px=Math.max(6,Math.round(h*[0.40,0.52,0.66,0.82,1.0][ti]));
      const mau=taqXlMauChu(chu,px,TAQ_WM_FONT[fi]);
      if(mau.w>w || mau.h>h) continue;
      const buocX=Math.max(1,Math.round(w/26)), buocY=Math.max(1,Math.round(h/10));
      for(let ty=0;ty+mau.h<=h;ty+=buocY){
        for(let tx=0;tx+mau.w<=w;tx+=buocX){
          let sT=0,nT=0,sN=0,nN=0;
          for(let y=0;y<mau.h;y+=2)for(let x=0;x<mau.w;x+=2){
            const b=bien[(ty+y)*w+tx+x];
            if(mau.m[y*mau.w+x]){ sT+=b; nT++; } else { sN+=b; nN++; }
          }
          if(!nT||!nN) continue;
          ung.push({diem:(sT/nT-sN/nN)/tb,tx:tx,ty:ty,tw:mau.w,th:mau.h,mau:mau});
        }
      }
    }
  }
  if(!ung.length) return null;
  ung.sort((a,b)=>b.diem-a.diem);
  // Chấm lại top đầu: chữ watermark có MÀU ĐỒNG NHẤT, còn nếp vải/vân tóc thì loang màu →
  // nhân thêm hệ số đồng nhất để loại khoanh nhầm.
  let tot=null;
  for(let i=0;i<Math.min(10,ung.length);i++){
    const u=ung[i];
    // Kiểm "đây có phải CHỮ không": nét chữ lệch nền cục bộ (trung vị theo cột) RÕ RỆT so với
    // phần không phải chữ. Nếp vải/vân tóc thì hai bên lệch như nhau → loại.
    const cotMed=new Float32Array(u.tw);
    for(let x=0;x<u.tw;x++){
      const m=[];
      for(let y=0;y<u.th;y++){
        if(u.mau.m[y*u.tw+x]) continue;
        const q=((u.ty+y)*w+(u.tx+x))*4;
        m.push(0.299*d[q]+0.587*d[q+1]+0.114*d[q+2]);
      }
      m.sort((a,b)=>a-b);
      cotMed[x]=m.length?m[m.length>>1]:0;
    }
    let sT=0,nT=0,sN=0,nN=0;
    for(let y=0;y<u.th;y++)for(let x=0;x<u.tw;x++){
      const q=((u.ty+y)*w+(u.tx+x))*4;
      const dv=Math.abs(0.299*d[q]+0.587*d[q+1]+0.114*d[q+2]-cotMed[x]);
      if(u.mau.m[y*u.tw+x]){ sT+=dv; nT++; } else { sN+=dv; nN++; }
    }
    if(nT<10||nN<10) continue;
    const tiLe=(sT/nT)/((sN/nN)+2);
    const hopLe=Math.max(0,Math.min(1,(tiLe-1)/1.2));
    const diem=u.diem*(0.25+0.75*hopLe);
    if(!tot || diem>tot.diem) tot={diem:diem,tx:u.tx,ty:u.ty,tw:u.tw,th:u.th,mau:u.mau,tiLe:tiLe};
  }
  if(!tot) return null;
  return {x:X+tot.tx/sc, y:Y+tot.ty/sc, w:tot.tw/sc, h:tot.th/sc, diem:tot.diem, mau:tot.mau, sc:sc};
}
// Quét 4 góc + dải đáy để tìm chữ đã biết (gộp các khung chồng nhau).
function taqXlDoChuToanAnh(cv,chu){
  const ctx=cv.getContext('2d',{willReadFrequently:true});
  const W=cv.width, H=cv.height, ra=[];
  for(const ten in TAQ_WM_BAND){
    const b=TAQ_WM_BAND[ten];
    const kq=taqXlTimChuMau(ctx,Math.round(b[0]*W),Math.round(b[1]*H),
                           Math.round(b[2]*W),Math.round(b[3]*H),chu);
    if(kq && kq.diem>=TAQ_WM_DIEM_TOI_THIEU){
      const trung=ra.some(o=>{
        const x1=Math.max(o.x,kq.x), y1=Math.max(o.y,kq.y);
        const x2=Math.min(o.x+o.w,kq.x+kq.w), y2=Math.min(o.y+o.h,kq.y+kq.h);
        if(x2<=x1||y2<=y1) return false;
        const g=(x2-x1)*(y2-y1);
        return g>0.35*Math.min(o.w*o.h,kq.w*kq.h);
      });
      if(!trung) ra.push({x:kq.x,y:kq.y,w:kq.w,h:kq.h,diem:kq.diem});
    }
  }
  return ra;
}
// ===== Vá nền KHÔNG NHOÈ: lan truyền kiểu Telea + chép hạt từ mẩu sạch gần nhất =====
function taqXlVaLap(d,ra,no,W,H){
  const n=W*H;
  const biet=new Uint8Array(n);
  for(let p=0;p<n;p++) if(!no[p]) biet[p]=1;
  const q=[];
  for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
    const p=y*W+x;
    if(biet[p]) continue;
    if(biet[p-1]||biet[p+1]||biet[p-W]||biet[p+W]) q.push(p);
  }
  // Lấy màu bằng NỘI SUY GIỮA HAI PHÍA theo trục ngắn hơn (trục cắt ngang nét chữ):
  // nhờ vậy nét vẽ/nếp vải hai bên nối liền, không thành mảng trung bình bị tối/nhoè.
  const tim=(x,y,dx,dy)=>{
    for(let t=1;t<=8;t++){
      const nx=x+dx*t, ny=y+dy*t;
      if(nx<0||nx>=W||ny<0||ny>=H) return null;
      const q2=ny*W+nx;
      if(biet[q2]) return {q:q2,t:t};
    }
    return null;
  };
  let dau=0;
  while(dau<q.length){
    const p=q[dau++];
    if(biet[p]) continue;
    const y=(p/W)|0, x=p-y*W;
    const L=tim(x,y,-1,0), R=tim(x,y,1,0), U=tim(x,y,0,-1), Dn=tim(x,y,0,1);
    const ngang=(L&&R)?L.t+R.t:1e9;
    const doc=(U&&Dn)?U.t+Dn.t:1e9;
    let sr=0,sg=0,sb=0,sw=0;
    const lay=(o,wgt)=>{
      if(!o||!wgt) return;
      const i=o.q*4;
      sr+=ra[i]*wgt; sg+=ra[i+1]*wgt; sb+=ra[i+2]*wgt; sw+=wgt;
    };
    if(ngang<=doc) lay(L,R?R.t:1), lay(R,L?L.t:1);
    else lay(U,Dn?Dn.t:1), lay(Dn,U?U.t:1);
    if(!sw){
      for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){
        const nx=x+dx, ny=y+dy;
        if(nx<0||nx>=W||ny<0||ny>=H) continue;
        const q2=ny*W+nx;
        if(!biet[q2]) continue;
        const wgt=1/((dx*dx+dy*dy)||1);
        lay({q:q2},wgt);
      }
    }
    if(!sw){ q.push(p); continue; }
    const i=p*4;
    // Chép GƯƠNG từ điểm sạch đối xứng qua mép nét (giữ nguyên hạt/nếp thật của ảnh);
    // không có điểm đối xứng thì dùng nội suy hai phía ở trên.
    let xong=false;
    const gan=(ngang<=doc)?((L&&(!R||L.t<=R.t))?L:R):((U&&(!Dn||U.t<=Dn.t))?U:Dn);
    if(gan){
      const qx=gan.q%W, qy=(gan.q/W)|0;
      const sx=2*qx-x, sy=2*qy-y;
      if(sx>=0&&sx<W&&sy>=0&&sy<H){
        const sp=sy*W+sx;
        if(biet[sp] && !no[sp]){
          const j=sp*4;
          ra[i]=ra[j]; ra[i+1]=ra[j+1]; ra[i+2]=ra[j+2]; xong=true;
        }
      }
    }
    if(!xong){ ra[i]=sr/sw; ra[i+1]=sg/sw; ra[i+2]=sb/sw; }
    biet[p]=1;
    if(x>0&&no[p-1]&&!biet[p-1]) q.push(p-1);
    if(x<W-1&&no[p+1]&&!biet[p+1]) q.push(p+1);
    if(y>0&&no[p-W]&&!biet[p-W]) q.push(p-W);
    if(y<H-1&&no[p+W]&&!biet[p+W]) q.push(p+W);
  }
  return biet;
}
// Vá bằng MẪU THẬT (exemplar): mỗi điểm chưa biết lấy màu từ mẩu 3×3 giống nhất trong cửa sổ
// quanh nó (chỉ lấy nguồn là điểm SẠCH) → vùng vá có vân/nếp thật, không phải màu trung bình.
function taqXlVaMau(ra,no,W,H){
  const n=W*H, biet=new Uint8Array(n);
  for(let p=0;p<n;p++) if(!no[p]) biet[p]=1;
  const q=[], lop=new Int32Array(n).fill(-1);
  for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
    const p=y*W+x;
    if(biet[p]) continue;
    if(biet[p-1]||biet[p+1]||biet[p-W]||biet[p+W]){ lop[p]=0; q.push(p); }
  }
  const R=1, CUA=8;
  let dau=0;
  while(dau<q.length){
    const p=q[dau++];
    if(!no[p]) continue;
    const y=(p/W)|0, x=p-y*W;
    let tot=null;
    for(let oy=-CUA;oy<=CUA;oy+=1)for(let ox=-CUA;ox<=CUA;ox+=1){
      const cx=x+ox, cy=y+oy;
      if(cx-R<0||cy-R<0||cx+R>=W||cy+R>=H) continue;
      const cp=cy*W+cx;
      if(no[cp]) continue;
      let ssd=0, dem=0;
      for(let dy=-R;dy<=R;dy++)for(let dx=-R;dx<=R;dx++){
        const tp=(y+dy)*W+x+dx;
        if(no[tp]) continue;
        const sp=(cy+dy)*W+cx+dx;
        if(no[sp]) continue;
        const i=tp*4, j=sp*4;
        const dr=ra[i]-ra[j], dg=ra[i+1]-ra[j+1], db=ra[i+2]-ra[j+2];
        ssd+=dr*dr+dg*dg+db*db; dem++;
      }
      if(dem<4) continue;
      const diem=ssd/dem;
      if(!tot || diem<tot.diem) tot={diem:diem,q:cp};
    }
    if(tot){
      const i=p*4, j=tot.q*4;
      ra[i]=ra[j]; ra[i+1]=ra[j+1]; ra[i+2]=ra[j+2];
      no[p]=0;             // đã vá xong → cho phép làm nguồn cho lớp sau
      biet[p]=1;
    }
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
      const nx=x+dx, ny=y+dy;
      if(nx<0||nx>=W||ny<0||ny>=H) continue;
      const p2=ny*W+nx;
      if(no[p2] && lop[p2]<0){ lop[p2]=lop[p]+1; q.push(p2); }
    }
  }
}
// Chép "hạt" (chi tiết tần số cao) của điểm sạch gần nhất vào điểm vá → vùng vá không phẳng lì.
function taqXlThemHat(ra,no,W,H,heSo){
  const n=W*H;
  const hpR=new Float32Array(n),hpG=new Float32Array(n),hpB=new Float32Array(n),ok=new Uint8Array(n);
  for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
    const p=y*W+x;
    if(no[p]) continue;
    let ban=0;
    for(let dy=-1;dy<=1&&!ban;dy++)for(let dx=-1;dx<=1;dx++) if(no[(y+dy)*W+x+dx]){ ban=1; break; }
    if(ban) continue;
    let sr=0,sg=0,sb=0;
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
      const i=((y+dy)*W+x+dx)*4;
      sr+=ra[i]; sg+=ra[i+1]; sb+=ra[i+2];
    }
    const i=p*4;
    hpR[p]=ra[i]-sr/9; hpG[p]=ra[i+1]-sg/9; hpB[p]=ra[i+2]-sb/9;
    ok[p]=1;
  }
  // biên độ hạt thật của vùng sạch → dùng làm chuẩn cho vùng vá (không để phẳng lì)
  let s2=0,n2=0;
  for(let p=0;p<n;p++) if(ok[p]){ s2+=hpR[p]*hpR[p]+hpG[p]*hpG[p]+hpB[p]*hpB[p]; n2++; }
  const rms=n2?Math.sqrt(s2/(n2*3)):0;
  let seed=0x9e3779b9;
  const nhieu=()=>{
    seed^=seed<<13; seed^=seed>>>17; seed^=seed<<5;
    return ((seed>>>0)/4294967296-0.5)*2;
  };
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const p=y*W+x;
    if(!no[p]) continue;
    let tim=-1;
    for(let r=1;r<=20 && tim<0;r++){
      for(let k=0;k<8;k++){
        const nx=x+Math.round(Math.cos(k*Math.PI/4)*r), ny=y+Math.round(Math.sin(k*Math.PI/4)*r);
        if(nx<0||nx>=W||ny<0||ny>=H) continue;
        const q=ny*W+nx;
        if(ok[q]){ tim=q; break; }
      }
    }
    const i=p*4;
    const trR=tim<0?0:hpR[tim], trG=tim<0?0:hpG[tim], trB=tim<0?0:hpB[tim];
    // hạt chép từ điểm sạch; nếu hạt đó quá nhỏ thì thêm nhiễu cùng biên độ với vùng quanh
    const nho=Math.abs(trR)+Math.abs(trG)+Math.abs(trB) < rms*0.9;
    ra[i]+=heSo*(trR + (nho?nhieu()*rms:0));
    ra[i+1]+=heSo*(trG + (nho?nhieu()*rms:0));
    ra[i+2]+=heSo*(trB + (nho?nhieu()*rms:0));
  }
}
// Tỉ lệ độ nét (phương sai Laplacian) trong vùng vá so với vùng sạch quanh nó: < 1 = bị nhoè.
function taqXlDoNet(ra,no,W,H){
  const lum=q=>0.299*ra[q*4]+0.587*ra[q*4+1]+0.114*ra[q*4+2];
  let s1=0,n1=0,s2=0,n2=0;
  for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
    const p=y*W+x;
    const l=4*lum(p)-lum(p-1)-lum(p+1)-lum(p-W)-lum(p+W);
    if(no[p]){ s1+=l*l; n1++; } else { s2+=l*l; n2++; }
  }
  if(!n1||!n2) return 1;
  const v1=s1/n1, v2=s2/n2;
  return v2>1e-6 ? v1/v2 : 1;
}
// Vá + thêm hạt cho đủ nét (gọi sau khi đã có mặt nạ `no`).
function taqXlVaLapDay(d,ra,no,W,H){
  taqXlVaLap(d,ra,no,W,H);
  let tiLe=taqXlDoNet(ra,no,W,H);
  if(tiLe<0.85){
    const he=Math.max(0.25,Math.min(1.6,0.85/Math.max(0.05,tiLe)));
    taqXlThemHat(ra,no,W,H,he);
    tiLe=taqXlDoNet(ra,no,W,H);
  }
  return tiLe;
}
// Ngưỡng Otsu trên biểu đồ độ lệch (0..255) — tách "chữ" khỏi "nền" tự động.
function taqXlOtsu(hist,n){
  let tong=0;
  for(let i=0;i<256;i++) tong+=i*hist[i];
  let wB=0,sumB=0,tot=0,best=0,thr=127;
  for(let i=0;i<256;i++){
    wB+=hist[i]; if(!wB) continue;
    const wF=n-wB; if(!wF) break;
    sumB+=i*hist[i];
    const mB=sumB/wB, mF=(tong-sumB)/wF;
    const giu=wB*wF*(mB-mF)*(mB-mF);
    if(giu>best){ best=giu; thr=i; }
  }
  return thr;
}
// Xoá chữ theo MẪU trong khung người dùng khoanh: mặt nạ = đúng nét chữ khớp mẫu, vá nền rồi
// TINH CHỈNH 2–3 vòng cho sạch hẳn vệt chữ.
// 1 = đã xoá theo đúng nét chữ mẫu · 0 = không khớp chữ (chưa đụng ảnh, nơi gọi báo lỗi)
function taqXlXoaChuTheoMau(ctx,x0,y0,bw,bh,chu){
  if(!chu || chu.length<2) return 0;
  const W0=ctx.canvas.width, H0=ctx.canvas.height;
  const vien=Math.max(6,Math.round(Math.min(bw,bh)*0.3));
  const X=Math.max(0,Math.floor(x0-vien)), Y=Math.max(0,Math.floor(y0-vien));
  const W=Math.min(W0-X,Math.ceil(bw+vien*2)), H=Math.min(H0-Y,Math.ceil(bh+vien*2));
  if(W*H>1400000) return 0;
  const kq=taqXlTimChuMau(ctx,X,Y,W,H,chu);
  const coMau=!!(kq && kq.diem>=TAQ_WM_DIEM_TRONG_HOP);
  if(!coMau) return 0;  // không khớp chữ → trả 0: nơi gọi báo lỗi, KHÔNG vá bừa (không loang ô vuông)
  const no=new Uint8Array(W*H);
  let dem=0;
  const mau=kq.mau, sc=kq.sc, ban=1;
  const x1=Math.round((kq.x-X)), y1=Math.round((kq.y-Y));
  const x2=Math.round((kq.x-X)+mau.w/sc), y2=Math.round((kq.y-Y)+mau.h/sc);
  const hopChu={x0:Math.max(0,x1-ban), y0:Math.max(0,y1-ban),
                x1:Math.min(W,x2+ban), y1:Math.min(H,y2+ban)};
  for(let ty=0;ty<mau.h;ty++)for(let tx=0;tx<mau.w;tx++){
    if(!mau.m[ty*mau.w+tx]) continue;
    const gx=x1+Math.round(tx/sc), gy=y1+Math.round(ty/sc);
    for(let dy=-ban;dy<=ban;dy++)for(let dx=-ban;dx<=ban;dx++){
      const nx=gx+dx, ny=gy+dy;
      if(nx<0||nx>=W||ny<0||ny>=H) continue;
      const q=ny*W+nx;
      if(!no[q]){ no[q]=1; dem++; }
    }
  }
  if(dem<20 || dem>W*H*0.6) return 0;
  const d=ctx.getImageData(X,Y,W,H).data;
  const ra=new Uint8ClampedArray(d);
  taqXlVaLap(d,ra,no,W,H);
  // Tinh chỉnh: còn điểm lệch nền trong hộp chữ (do font thật khác font mẫu) thì vá tiếp.
  const ng = Math.max(12, Math.round(kq.diem>1.5?16:20));
  for(let vong=0; vong<3; vong++){
    const cot=new Float32Array(W);
    for(let x=0;x<W;x++){
      const m=[];
      for(let y=0;y<H;y++){ const p=y*W+x; if(no[p]) continue; const i=p*4; m.push(0.299*ra[i]+0.587*ra[i+1]+0.114*ra[i+2]); }
      if(!m.length){ cot[x]=0; continue; }
      m.sort((a,b)=>a-b); cot[x]=m[m.length>>1];
    }
    let them=0;
    for(let y=hopChu.y0;y<hopChu.y1;y++)for(let x=hopChu.x0;x<hopChu.x1;x++){
      const p=y*W+x;
      if(no[p]) continue;
      const i=p*4;
      const l=0.299*ra[i]+0.587*ra[i+1]+0.114*ra[i+2];
      if(Math.abs(l-cot[x])<=ng) continue;
      // chỉ dọn SÁT mép mặt nạ (3 px) — không để mặt nạ loang ra cả khung
      let gan=false;
      for(let dy=-3;dy<=3&&!gan;dy++)for(let dx=-3;dx<=3;dx++){
        const nx=x+dx, ny=y+dy;
        if(nx<0||nx>=W||ny<0||ny>=H) continue;
        if(no[ny*W+nx]){ gan=true; break; }
      }
      if(!gan) continue;
      no[p]=1; them++;
    }
    if(them<8) break;
    if(dem+them > W*H*0.6) break;
    dem+=them;
    taqXlVaLap(ra,ra,no,W,H);
  }
  const noGoc=new Uint8Array(no);
  taqXlVaMau(ra,no,W,H);
  // Quét sạch cả DẢI chữ: nội suy mỗi cột giữa hàng sát trên và sát dưới dải — chỉ thay điểm
  // lệch khỏi đường nội suy (nét chữ + quầng mờ), nền phẳng thì giữ nguyên.
  const yT=Math.max(0,hopChu.y0), yB=Math.min(H-1,hopChu.y1);
  // Chỉ quét những CỘT có nét chữ trong dải (nới 2 px) — cột khác (cành cây, mặt trăng) giữ nguyên.
  let xL=W, xR=-1;
  for(let x=0;x<W;x++)for(let y=yT;y<=yB;y++){
    if(no[y*W+x]){ if(x<xL) xL=x; if(x>xR) xR=x; break; }
  }
  if(yB-yT>=2 && yT>0 && yB<H-1 && xR>=xL){
    // Chỉ quét SÁT nét chữ (≤2 px) — nền có hạt quanh đó giữ nguyên, không bị thành dải phẳng.
    const sat=new Uint8Array(W*H);
    for(let y=0;y<H;y++)for(let x=0;x<W;x++){
      if(!no[y*W+x]) continue;
      for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){
        const ny=y+dy,nx=x+dx;
        if(ny>=0&&ny<H&&nx>=0&&nx<W) sat[ny*W+nx]=1;
      }
    }
    for(let x=Math.max(0,xL-2);x<=Math.min(W-1,xR+2);x++){
      const yt=yT-1, yb=yB+1;
      const it=(yt*W+x)*4, ib=(yb*W+x)*4;
      for(let y=yT;y<=yB;y++){
        const p=y*W+x;
        if(!sat[p]) continue;
        const t=(y-yt)/(yb-yt), q=p*4;
        for(let k=0;k<3;k++){
          const nen=ra[it+k]*(1-t)+ra[ib+k]*t;
          if(Math.abs(ra[q+k]-nen)>4) ra[q+k]=nen;
        }
      }
    }
  }
  const tiLe=taqXlDoNet(ra,noGoc,W,H);
  taqXlThemHat(ra,noGoc,W,H,tiLe<0.85?Math.max(0.3,Math.min(1.0,0.85/Math.max(0.05,tiLe))):0.5);
  ctx.putImageData(new ImageData(ra,W,H),X,Y);
  return 1;
}
// Xoá chữ/logo trong một hộp: chỉ thay điểm "chữ" (nét mảnh sáng/màu khác nền cục bộ),
// lấy màu của điểm sạch gần nhất nên nét vẽ phía sau vẫn còn. Hộp toàn mảng sáng (da, tất,
// đèn, cửa sổ) thì trả false để nơi gọi vá gương.
function taqXlXoaChu(ctx,x0,y0,bw,bh){
  const W0=ctx.canvas.width,H0=ctx.canvas.height;
  x0=Math.max(0,Math.round(x0)); y0=Math.max(0,Math.round(y0));
  bw=Math.min(Math.round(bw),W0-x0); bh=Math.min(Math.round(bh),H0-y0);
  if(bw<3||bh<3) return false;
  const vien=Math.max(4,Math.round(Math.min(bw,bh)*0.35));
  const X=Math.max(0,x0-vien),Y=Math.max(0,y0-vien);
  const W=Math.min(W0-X,bw+vien*2),H=Math.min(H0-Y,bh+vien*2);
  if(W*H>1500000) return false;
  const d=ctx.getImageData(X,Y,W,H).data;
  const nen=taqXlNenHop(d,W,H);
  const nhoNhat=taqXlNhoNhat(d,W,H);
  const nghi=new Uint8Array(W*H);
  let dem=0;
  for(let p=0;p<W*H;p++){
    const i=p*4;
    const r0=d[i],g0=d[i+1],b0=d[i+2];
    const lum=0.299*r0+0.587*g0+0.114*b0;
    const k=p*3;
    const lumN=0.299*nen[k]+0.587*nen[k+1]+0.114*nen[k+2];
    const lech=Math.max(Math.abs(r0-nen[k]),Math.abs(g0-nen[k+1]),Math.abs(b0-nen[k+2]));
    // nét sáng lồi lên khỏi nền cục bộ (chữ trắng) HOẶC khác màu rõ rệt (logo màu)
    if((lum-lumN>6 && lum-nhoNhat[p]>9) || (lech>26 && lum-nhoNhat[p]>6)){ nghi[p]=1; dem++; }
  }
  if(dem<12 || dem>W*H*0.55) return false;
  // bỏ điểm lẻ (nhiễu) rồi nở 2 px cho ăn hết viền mờ của chữ
  const gon=new Uint8Array(W*H);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const p=y*W+x;
    if(!nghi[p]) continue;
    let ke=0;
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
      if(!dx&&!dy) continue;
      const ny=y+dy,nx=x+dx;
      if(ny<0||ny>=H||nx<0||nx>=W) continue;
      if(nghi[ny*W+nx]) ke++;
    }
    if(ke>=2) gon[p]=1;
  }
  // Bỏ lõi của mảng DÀY (khung cửa, mảng da, tất, đèn) — chỉ giữ nét mảnh như chữ.
  const loi=taqXlCoNhiPhan(gon,W,H,3);
  for(let p=0;p<gon.length;p++) if(loi[p]) gon[p]=0;
  // Bỏ cụm QUÁ TO (một mảng liền khối) — chữ luôn tách thành nhiều cụm nhỏ.
  const da=new Uint8Array(W*H);
  for(let py=0;py<H;py++)for(let px=0;px<W;px++){
    const p0=py*W+px;
    if(!gon[p0]||da[p0]) continue;
    const ngan=[p0], cum=[p0];
    da[p0]=1;
    while(ngan.length){
      const q=ngan.pop(), qy=(q/W)|0, qx=q-qy*W;
      for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
        const ny=qy+dy,nx=qx+dx;
        if(ny<0||ny>=H||nx<0||nx>=W) continue;
        const np=ny*W+nx;
        if(gon[np]&&!da[np]){ da[np]=1; ngan.push(np); cum.push(np); }
      }
    }
    if(cum.length>W*H*0.15) for(const q of cum) gon[q]=0;
  }
  let conLai=0;
  for(let p=0;p<gon.length;p++) if(gon[p]) conLai++;
  if(conLai<12) return false;
  // Chỉ xoá TRONG khung người dùng khoanh; phần nới thêm chỉ để ước lượng nền.
  const bx0=Math.max(0,x0-X), by0=Math.max(0,y0-Y);
  const bx1=Math.min(W,bx0+bw), by1=Math.min(H,by0+bh);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    if(y<by0||y>=by1||x<bx0||x>=bx1) gon[y*W+x]=0;
  }
  conLai=0;
  for(let p=0;p<gon.length;p++) if(gon[p]) conLai++;
  if(conLai<12) return false;
  const no=new Uint8Array(gon);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    if(!gon[y*W+x]) continue;
    for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++){
      const ny=y+dy,nx=x+dx;
      if(ny>=0&&ny<H&&nx>=0&&nx<W) no[ny*W+nx]=1;
    }
  }
  // Vá vùng mặt nạ: lan truyền kiểu Telea + chép hạt → chữ mất mà không để lại mảng nhoè.
  const ra=new Uint8ClampedArray(d);
  taqXlVaLapDay(d,ra,no,W,H);
  ctx.putImageData(new ImageData(ra,W,H),X,Y);
  return true;
}
function taqXlLamNet(ctx,w,h,luong){
  const a=Math.max(0,Math.min(1.5,Number(luong)||0));
  if(a<=0 || w<3 || h<3) return;
  const id=ctx.getImageData(0,0,w,h), d=id.data, ra=new Uint8ClampedArray(d);
  const giua=1+4*a, canh=-a, W4=w*4;
  for(let y=1;y<h-1;y++){
    const r=y*W4, tren=r-W4, duoi=r+W4;
    for(let x=4;x<W4-4;x+=4){
      const i=r+x;
      if(d[i+3]<8) continue;
      ra[i]  =giua*d[i]  +canh*(d[i-4]+d[i+4]+d[tren+x]+d[duoi+x]);
      ra[i+1]=giua*d[i+1]+canh*(d[i-3]+d[i+5]+d[tren+x+1]+d[duoi+x+1]);
      ra[i+2]=giua*d[i+2]+canh*(d[i-2]+d[i+6]+d[tren+x+2]+d[duoi+x+2]);
    }
  }
  ctx.putImageData(new ImageData(ra,w,h),0,0);
}
async function taqXlXuLyAnh(file,tuy){
  const im=await taqXlAnh(file);
  const wGoc=im.naturalWidth||im.width, hGoc=im.naturalHeight||im.height;
  if(!wGoc || !hGoc) throw new Error('ảnh rỗng (0 px)');
  const phong=Math.max(wGoc,hGoc)<1200?1.5:1;
  const cv=document.createElement('canvas');
  cv.width=Math.round(wGoc*phong); cv.height=Math.round(hGoc*phong);
  const ctx=cv.getContext('2d');
  ctx.imageSmoothingEnabled=true; ctx.imageSmoothingQuality='high';
  ctx.drawImage(im,0,0,cv.width,cv.height);
  const dai=tuy && tuy.wm ? taqXlXoaWatermark(ctx,cv.width,cv.height,tuy.dai) : 0;
  if(tuy && tuy.net) taqXlLamNet(ctx,cv.width,cv.height,0.62);
  const blob=await new Promise((ok,loi)=>cv.toBlob(b=>b?ok(b):loi(new Error('xuất PNG lỗi')),'image/png'));
  return {blob:blob, rong:cv.width, cao:cv.height, phong:phong, dai:dai};
}
async function taqXlLamNetBlob(blob,luong){
  const im=await taqXlAnh(blob);
  const w=im.naturalWidth||im.width, h=im.naturalHeight||im.height;
  if(!w || !h) return blob;
  const cv=document.createElement('canvas');
  cv.width=w; cv.height=h;
  const ctx=cv.getContext('2d');
  ctx.drawImage(im,0,0);
  taqXlLamNet(ctx,w,h,luong);
  return await new Promise((ok,loi)=>cv.toBlob(b=>b?ok(b):loi(new Error('xuất PNG lỗi')),'image/png'));
}
async function taqXtdXuLyLai(btn){
  const ten=btn.dataset.taqXtdTen, anh=btn.dataset.taqXtdAnh;
  if(!ten || !anh || btn.dataset.dangChay) return;
  if(!XG.token()){
    taqXtdTt('<span class="warn">⚠ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.</span>');
    return;
  }
  const hop=document.querySelector('[data-taq-xtd="'+TAQ_XTD_MA+'"]');
  btn.dataset.dangChay='1'; btn.textContent='…';
  try{
    taqXtdTt('<span class="muted">Đang tải '+taqAlbumEsc(anh)+' về để xoá watermark + làm nét…</span>');
    const r=await fetch('../assets/klo/xuan-thu-do/'+encodeURIComponent(anh)+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    const f=new File([await r.blob()],anh,{type:'image/png'});
    const x=await taqXlXuLyAnh(f,taqXlTuyChon(hop));
    await kloPutGitHub(TAQ_XTD_DIR+anh,x.blob,
      'Xưởng video: xoá watermark + làm nét tranh Xuân Thu Đồ '+taqAlbumEsc(anh)+' [skip tach-nen]');
    taqXtdHien(TAQ_XTD_MA,ten);
    taqXtdTt('<span class="ok">✅ Đã xử lý lại '+taqAlbumEsc(anh)+' — '+x.rong+'×'+x.cao+' px'
      +(x.dai?' · xoá dải đáy '+x.dai+' px':'')+'.</span>');
    if(window.XGProg) XGProg.theoDoiWorkflow({workflow:'pages.yml', label:'Pages'});
  }catch(e){
    taqXtdTt('<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    btn.dataset.dangChay=''; btn.textContent='✨';
  }
}
const TAQ_WM={ten:'',anh:'',hop:[],keo:null,goc:null,cach:[],xemUrl:null};
const TAQ_WM_LUP={mo:false,goc:'tl',muc:6,khung:null};
const TAQ_WM_LUP_MUC=[4,6,10];
function taqWmMo(ten,anh){
  const m=document.getElementById('taqWmModal');
  if(!m) return;
  TAQ_WM.ten=ten||''; TAQ_WM.anh=anh||''; TAQ_WM.hop=[]; TAQ_WM.keo=null;
  TAQ_WM.goc=TAQ_WM_UNDO[TAQ_WM.anh]||null; TAQ_WM.cach=[];
  m.hidden=false;
  const elTen=m.querySelector('[data-taq-wm-ten]');
  if(elTen) elTen.textContent=anh||'';
  const tt=m.querySelector('[data-taq-wm-tt]');
  if(tt){ tt.hidden=true; tt.innerHTML=''; }
  const ss=m.querySelector('[data-taq-wm-sosanh]');
  if(ss) ss.hidden=true;
  const nhan=m.querySelector('[data-taq-wm-badge]');
  if(nhan) nhan.hidden=true;
  taqWmTienDo(-1);
  const oChu=m.querySelector('[data-taq-wm-chu]');
  if(oChu){
    if(!oChu.value){ try{ oChu.value=localStorage.getItem('taq_wm_chu')||''; }catch(e){} }
    oChu.disabled=false;
  }
  taqWmDem();
  taqWmCapNhatNut();
  const img=m.querySelector('[data-taq-wm-anh]');
  if(!img) return;
  img.onload=()=>{ taqWmVe(); taqWmLupVe(); };
  img.src='../assets/klo/xuan-thu-do/'+encodeURIComponent(TAQ_WM.anh)+'?v='+Date.now();
  taqWmNoiKeo();
  taqWmCapNhatNut();
}
function taqWmDong(){
  const m=document.getElementById('taqWmModal');
  if(m) m.hidden=true;
  TAQ_WM.hop=[]; TAQ_WM.keo=null;
}
function taqWmBoCuoi(){
  TAQ_WM.hop.pop(); TAQ_WM.keo=null;
  taqWmVe(); taqWmCapNhatNut();
}
function taqWmBoChon(){
  TAQ_WM.hop=[]; TAQ_WM.keo=null;
  taqWmVe(); taqWmCapNhatNut();
}
const TAQ_WM_UNDO={};
function taqWmChu(){
  const m=document.getElementById('taqWmModal');
  const i=m && m.querySelector('[data-taq-wm-chu]');
  return i ? String(i.value||'').trim() : '';
}
function taqWmNhoChu(){
  try{ localStorage.setItem('taq_wm_chu',taqWmChu()); }catch(e){}
}
// Thanh tiến trình trong hộp 🧽 (pc<0 = ẩn).
function taqWmTienDo(pc,nhan){
  const m=document.getElementById('taqWmModal');
  if(!m) return;
  const hop=m.querySelector('[data-taq-wm-prog]');
  if(!hop) return;
  if(pc<0){ hop.hidden=true; return; }
  hop.hidden=false;
  const v=Math.max(0,Math.min(100,Math.round(pc)));
  const thanh=m.querySelector('[data-taq-wm-prog-thanh]');
  const p=m.querySelector('[data-taq-wm-pc]');
  const n=m.querySelector('[data-taq-wm-prog-nhan]');
  if(thanh) thanh.style.width=v+'%';
  if(p) p.textContent=v+' %';
  if(n && nhan) n.textContent=nhan;
}
function taqWmDem(){
  const m=document.getElementById('taqWmModal');
  const e=m && m.querySelector('[data-taq-wm-dem]');
  if(!e) return;
  const ds=taqXtdCua(TAQ_WM.ten);
  const i=ds.indexOf(TAQ_WM.anh);
  e.textContent=(i<0?'?':(i+1))+' / '+ds.length+' ảnh';
}
// Sang ảnh trước/kế trong cùng tiểu nhị (giữ nguyên chữ đã nhập + bản gốc để hoàn tác).
function taqWmChuyenAnh(buoc){
  const ds=taqXtdCua(TAQ_WM.ten);
  if(ds.length<2){ taqWmTt('Tiểu nhị này chỉ có 1 tranh.'); return; }
  let i=ds.indexOf(TAQ_WM.anh);
  if(i<0) i=0;
  i=(i+buoc+ds.length)%ds.length;
  taqWmMo(TAQ_WM.ten,ds[i]);
  taqWmTt('Đang sửa: <b>'+taqAlbumEsc(ds[i])+'</b> (giữ chữ watermark đã nhập).');
}
// Dò chữ đã biết ở 4 góc + dải đáy rồi khoanh hộp cho người dùng.
async function taqWmDoChu(){
  const m=document.getElementById('taqWmModal');
  if(!m || !TAQ_WM.anh) return;
  const chu=taqWmChu();
  if(chu.length<2){ taqWmTt('Gõ chữ watermark trước (vd <b>lovecutes.com</b>) rồi bấm 🎯 Dò theo chữ.'); return; }
  const img=m.querySelector('[data-taq-wm-anh]');
  if(!img || !img.naturalWidth){ taqWmTt('Tranh chưa tải xong — chờ một chút rồi bấm lại.'); return; }
  taqWmTienDo(6,'Đang dò chữ trong tranh…');
  await new Promise(r=>setTimeout(r,20));
  const cv=document.createElement('canvas');
  cv.width=img.naturalWidth; cv.height=img.naturalHeight;
  cv.getContext('2d').drawImage(img,0,0);
  const kq=taqXlDoChuToanAnh(cv,chu);
  taqWmTienDo(-1);
  if(!kq.length){
    taqWmTt('Không thấy <b>'+taqAlbumEsc(chu)+'</b> ở 4 góc/dải đáy. Khoanh tay quanh chữ rồi bấm <b>Xoá vùng</b> — máy vẫn dùng chữ này để bắt đúng nét chữ.');
    return;
  }
  TAQ_WM.hop=kq.map(k=>({x:k.x/cv.width,y:k.y/cv.height,w:k.w/cv.width,h:k.h/cv.height}));
  taqWmVe(); taqWmCapNhatNut();
  taqWmTt('Thấy <b>'+taqAlbumEsc(chu)+'</b> — đã khoanh '+kq.length+' vùng (khớp '+Math.round(kq[0].diem*100)+' %). Bấm <b>Xoá vùng</b> để vá.');
}
const TAQ_WM_PRESET={
  tl:[0,0,0.34,0.15], tr:[0.66,0,0.34,0.15],
  dl:[0,0.85,0.34,0.15], dr:[0.66,0.85,0.34,0.15],
  day:[0,0.93,1,0.07]
};
function taqWmPreset(kieu){
  const b=TAQ_WM_PRESET[kieu];
  if(!b) return;
  TAQ_WM.hop.push({x:b[0],y:b[1],w:b[2],h:b[3]});
  taqWmVe(); taqWmCapNhatNut();
  taqWmTt('Đã thêm khung — kéo lại cho khít (bấm <b>🔎 Xem gần</b> nếu chữ nhỏ), rồi bấm <b>Xoá vùng</b>.');
}
// "Xem gần": phóng to 1 góc ảnh để khoanh bằng ngón tay cho khít.
function taqWmLupKhung(){
  const m=document.getElementById('taqWmModal');
  if(!m) return null;
  const img=m.querySelector('[data-taq-wm-anh]'), cv=m.querySelector('[data-taq-wm-lup-cv]');
  if(!img||!cv||!img.naturalWidth) return null;
  const natW=img.naturalWidth, natH=img.naturalHeight;
  const rc=cv.getBoundingClientRect();
  const rongCss=rc.width, caoCss=rc.height;
  if(!rongCss||!caoCss) return null;
  const hien=img.getBoundingClientRect().width||rongCss;
  const tiLe=natW/Math.max(1,hien);
  const sw=Math.min(natW,(rongCss/TAQ_WM_LUP.muc)*tiLe);
  const sh=Math.min(natH,sw*caoCss/Math.max(1,rongCss));
  const g=TAQ_WM_LUP.goc;
  const sx=(g==='tr'||g==='dr')?Math.max(0,natW-sw):0;
  const sy=(g==='dl'||g==='dr')?Math.max(0,natH-sh):0;
  return {natW:natW,natH:natH,sw:sw,sh:sh,sx:sx,sy:sy,cv:cv};
}
function taqWmLupVe(){
  const v=taqWmLupKhung();
  TAQ_WM_LUP.khung=v;
  const m=document.getElementById('taqWmModal');
  const lup=m&&m.querySelector('[data-taq-wm-lup]');
  if(!lup||lup.hidden||!v) return;
  const img=m.querySelector('[data-taq-wm-anh]');
  const cv=v.cv, rc=cv.getBoundingClientRect();
  const cw=Math.max(2,Math.round(rc.width*2)), ch=Math.max(2,Math.round(rc.height*2));
  if(cv.width!==cw) cv.width=cw;
  if(cv.height!==ch) cv.height=ch;
  const c=cv.getContext('2d');
  c.clearRect(0,0,cw,ch);
  c.imageSmoothingEnabled=false;
  c.drawImage(img,v.sx,v.sy,v.sw,v.sh,0,0,cw,ch);
  c.lineWidth=2; c.setLineDash([6,4]); c.strokeStyle='#ffd98a'; c.fillStyle='rgba(255,217,138,.16)';
  const ve=b=>{
    const x=(b.x*v.natW-v.sx)/v.sw*cw, y=(b.y*v.natH-v.sy)/v.sh*ch;
    const w=b.w*v.natW/v.sw*cw, h=b.h*v.natH/v.sh*ch;
    c.fillRect(x,y,w,h); c.strokeRect(x,y,w,h);
  };
  TAQ_WM.hop.forEach(ve);
  if(TAQ_WM.keo) ve(TAQ_WM.keo);
}
function taqWmLupBat(){
  const m=document.getElementById('taqWmModal');
  const lup=m&&m.querySelector('[data-taq-wm-lup]');
  if(!lup) return;
  TAQ_WM_LUP.mo=!TAQ_WM_LUP.mo;
  lup.hidden=!TAQ_WM_LUP.mo;
  const b=m.querySelector('[data-taq-wm-lup-nut]');
  if(b) b.classList.toggle('chon',TAQ_WM_LUP.mo);
  if(TAQ_WM_LUP.mo){
    taqWmNoiKeo(); taqWmLupVe();
    if(lup.scrollIntoView) try{ lup.scrollIntoView({block:'nearest'}); }catch(e){}
  }
}
function taqWmLupGoc(g){
  TAQ_WM_LUP.goc=g;
  const m=document.getElementById('taqWmModal');
  if(m) Array.prototype.forEach.call(m.querySelectorAll('[data-taq-wm-lup-goc]'),b=>{
    b.classList.toggle('chon',b.getAttribute('data-taq-wm-lup-goc')===g);
  });
  taqWmLupVe();
}
function taqWmLupMuc(){
  const i=TAQ_WM_LUP_MUC.indexOf(TAQ_WM_LUP.muc);
  TAQ_WM_LUP.muc=TAQ_WM_LUP_MUC[(i+1)%TAQ_WM_LUP_MUC.length];
  const m=document.getElementById('taqWmModal');
  const b=m&&m.querySelector('[data-taq-wm-lup-muc]');
  if(b) b.textContent='🔎 '+TAQ_WM_LUP.muc+'×';
  taqWmLupVe();
}
function taqWmTt(html){
  const m=document.getElementById('taqWmModal');
  const t=m && m.querySelector('[data-taq-wm-tt]');
  if(t){ t.hidden=false; t.innerHTML='<span class="muted">'+html+'</span>'; }
}
function taqWmCapNhatNut(){
  const m=document.getElementById('taqWmModal');
  if(!m) return;
  const b=m.querySelector('[data-taq-wm-xoa]');
  if(b){ b.disabled=!TAQ_WM.hop.length; b.textContent=TAQ_WM.hop.length?'Xoá '+TAQ_WM.hop.length+' vùng':'Xoá vùng'; }
  const u=m.querySelector('[data-taq-wm-hoantac]');
  if(u) u.hidden=!(TAQ_WM.goc || TAQ_WM_UNDO[TAQ_WM.anh]);
}
function taqWmVe(){
  const m=document.getElementById('taqWmModal');
  if(!m) return;
  const img=m.querySelector('[data-taq-wm-anh]'), cv=m.querySelector('[data-taq-wm-vung]');
  if(!img||!cv||!img.clientWidth||!img.clientHeight){ taqWmLupVe(); return; }
  cv.width=img.clientWidth; cv.height=img.clientHeight;
  const c=cv.getContext('2d');
  c.clearRect(0,0,cv.width,cv.height);
  c.lineWidth=2; c.strokeStyle='#ffd98a'; c.setLineDash([6,4]);
  c.fillStyle='rgba(255,217,138,.16)';
  const ve=b=>{
    const x=b.x*cv.width, y=b.y*cv.height, w=b.w*cv.width, h=b.h*cv.height;
    c.fillRect(x,y,w,h); c.strokeRect(x,y,w,h);
  };
  TAQ_WM.hop.forEach(ve);
  if(TAQ_WM.keo) ve(TAQ_WM.keo);
  taqWmLupVe();
}
function taqWmGanKeo(cv,toa){
  if(!cv||cv.dataset.daNoi) return;
  cv.dataset.daNoi='1';
  cv.addEventListener('pointerdown',ev=>{
    ev.preventDefault();
    const a=toa(ev);
    if(!a) return;
    TAQ_WM.keo={x0:a.x,y0:a.y,x:a.x,y:a.y,w:0,h:0};
    if(cv.setPointerCapture) try{ cv.setPointerCapture(ev.pointerId); }catch(e){}
  });
  cv.addEventListener('pointermove',ev=>{
    if(!TAQ_WM.keo) return;
    const a=toa(ev);
    if(!a) return;
    const k=TAQ_WM.keo;
    k.x=Math.min(k.x0,a.x); k.y=Math.min(k.y0,a.y);
    k.w=Math.abs(a.x-k.x0); k.h=Math.abs(a.y-k.y0);
    taqWmVe();
  });
  const xong=()=>{
    const k=TAQ_WM.keo;
    TAQ_WM.keo=null;
    if(k && k.w>0.002 && k.h>0.002) TAQ_WM.hop.push({x:k.x,y:k.y,w:k.w,h:k.h});
    taqWmVe(); taqWmCapNhatNut();
  };
  cv.addEventListener('pointerup',xong);
  cv.addEventListener('pointercancel',xong);
  // nhả tay ra ngoài khung vẫn phải chốt khung (iPhone hay trượt ngón ra ngoài)
  window.addEventListener('pointerup',xong);
}
function taqWmNoiKeo(){
  const m=document.getElementById('taqWmModal');
  if(!m) return;
  const cv=m.querySelector('[data-taq-wm-vung]');
  if(cv) taqWmGanKeo(cv,ev=>{
    const r=cv.getBoundingClientRect();
    return {
      x:Math.min(1,Math.max(0,(ev.clientX-r.left)/Math.max(1,r.width))),
      y:Math.min(1,Math.max(0,(ev.clientY-r.top)/Math.max(1,r.height)))
    };
  });
  const lc=m.querySelector('[data-taq-wm-lup-cv]');
  if(lc) taqWmGanKeo(lc,ev=>{
    const v=TAQ_WM_LUP.khung;
    if(!v) return null;
    const r=lc.getBoundingClientRect();
    const fx=(ev.clientX-r.left)/Math.max(1,r.width), fy=(ev.clientY-r.top)/Math.max(1,r.height);
    return {
      x:Math.min(1,Math.max(0,(v.sx+fx*v.sw)/v.natW)),
      y:Math.min(1,Math.max(0,(v.sy+fy*v.sh)/v.natH))
    };
  });
  if(!TAQ_WM.daNoiResize){
    TAQ_WM.daNoiResize=1;
    window.addEventListener('resize',()=>{
      const mm=document.getElementById('taqWmModal');
      if(mm && !mm.hidden){ taqWmVe(); taqWmLupVe(); }
    });
  }
}
function taqWmBlobB64(blob){
  return new Promise((ok,loi)=>{
    const fr=new FileReader();
    fr.onload=()=>ok(String(fr.result).split(',')[1]||'');
    fr.onerror=()=>loi(new Error('không đọc được ảnh'));
    fr.readAsDataURL(blob);
  });
}
function taqWmB64Blob(b64,mime){
  const s=atob(b64), u=new Uint8Array(s.length);
  for(let i=0;i<s.length;i++) u[i]=s.charCodeAt(i);
  return new Blob([u],{type:mime||'application/octet-stream'});
}
function taqWmHopGop(hop){
  let x1=1e9,y1=1e9,x2=-1,y2=-1;
  hop.forEach(b=>{
    x1=Math.min(x1,b.x); y1=Math.min(y1,b.y);
    x2=Math.max(x2,b.x+b.w); y2=Math.max(y2,b.y+b.h);
  });
  const pad=6;
  const x=Math.max(0,x1-pad), y=Math.max(0,y1-pad);
  return {x:x,y:y,w:Math.max(1,x2-x),h:Math.max(1,y2-y)};
}
function taqWmCatAnh(cv,b){
  const c=document.createElement('canvas');
  c.width=Math.max(1,Math.round(b.w)); c.height=Math.max(1,Math.round(b.h));
  c.getContext('2d').drawImage(cv,b.x,b.y,b.w,b.h,0,0,c.width,c.height);
  return c.toDataURL('image/png');
}
function taqWmSS(truoc,sau,hop){
  const m=document.getElementById('taqWmModal');
  const ss=m&&m.querySelector('[data-taq-wm-sosanh]');
  if(!ss) return;
  const a=ss.querySelector('[data-taq-wm-truoc]'), b=ss.querySelector('[data-taq-wm-sau]');
  if(a) a.src=truoc;
  if(b) b.src=sau;
  const t=ss.querySelector('[data-taq-wm-sosanh-ten]');
  if(t) t.textContent='vùng '+Math.round(hop.w)+'×'+Math.round(hop.h)+' px';
  ss.hidden=false;
}
async function taqWmXoa(){
  const m=document.getElementById('taqWmModal');
  if(!m || !TAQ_WM.anh || !TAQ_WM.hop.length) return;
  const tt=m.querySelector('[data-taq-wm-tt]');
  if(!XG.token()){
    if(tt){ tt.hidden=false; tt.innerHTML='<span class="warn">⚠ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.</span>'; }
    return;
  }
  const nut=m.querySelector('[data-taq-wm-xoa]');
  if(nut) nut.disabled=true;
  const chu=taqWmChu();
  if(tt){ tt.hidden=false; tt.innerHTML='<span class="muted">Đang tải tranh về…</span>'; }
  taqWmTienDo(3,'Đang tải tranh về…');
  try{
    const r=await fetch('../assets/klo/xuan-thu-do/'+encodeURIComponent(TAQ_WM.anh)+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    const blobGoc=await r.blob();
    const gocB64=await taqWmBlobB64(blobGoc);
    const im=await taqXlAnh(blobGoc);
    const w=im.naturalWidth||im.width, h=im.naturalHeight||im.height;
    const cv=document.createElement('canvas'); cv.width=w; cv.height=h;
    const ctx=cv.getContext('2d');
    ctx.drawImage(im,0,0);
    const hopAnh=TAQ_WM.hop.map(b=>({x:b.x*w,y:b.y*h,w:b.w*w,h:b.h*h}));
    const gop=taqWmHopGop(hopAnh);
    const truoc=taqWmCatAnh(cv,gop);
    let nMau=0,nChu=0,nGuong=0,hong=0;
    const soHop=TAQ_WM.hop.length;
    for(let i=0;i<soHop;i++){
      const b=TAQ_WM.hop[i];
      const x=b.x*w, y=b.y*h, bw=b.w*w, bh=b.h*h;
      // 1) có chữ người dùng nhập → khớp mẫu chữ, xoá đúng nét (chữ mờ vẫn ăn)
      // 2) không được thì dò theo ngưỡng sáng/màu  3) cuối cùng mới vá gương
      // Lưới an toàn: chụp lại khung trước khi xoá; nếu sau khi xoá quá nửa số điểm ảnh đổi thì
      // gần như chắc chắn không phải chữ (khung rộng, mặt trăng, khung cửa) → trả lại nguyên trạng.
      let anhTruoc=null;
      try{ anhTruoc=ctx.getImageData(Math.round(x),Math.round(y),Math.max(1,Math.round(bw)),Math.max(1,Math.round(bh))); }catch(e){}
      let xong=false;
      if(chu.length>=2){
        // Khớp đúng mẫu chữ thì ăn cả chữ mờ; không khớp thì vẫn thử tách chữ theo vùng và để
        // lưới an toàn quyết định (không bao giờ vá bừa cả khung).
        if(taqXlXoaChuTheoMau(ctx,x,y,bw,bh,chu)===1){ nMau++; xong=true; }
        else if(taqXlXoaChu(ctx,x,y,bw,bh)){ nChu++; xong=true; }
      }else{
        if(taqXlXoaChu(ctx,x,y,bw,bh)){ nChu++; xong=true; }
        else if(taqXlVaHop(ctx,x,y,bw,bh)){ nGuong++; xong=true; }
      }
      if(xong && anhTruoc){
        const sauHop=ctx.getImageData(Math.round(x),Math.round(y),anhTruoc.width,anhTruoc.height);
        let doi=0;
        const a=anhTruoc.data, c2=sauHop.data;
        for(let q=0;q<a.length;q+=4){
          if(Math.abs(a[q]-c2[q])>12 || Math.abs(a[q+1]-c2[q+1])>12 || Math.abs(a[q+2]-c2[q+2])>12) doi++;
        }
        if(doi > anhTruoc.width*anhTruoc.height*0.45){
          ctx.putImageData(anhTruoc,Math.round(x),Math.round(y));
          xong=false; hong++;
        }
      }
      taqWmTienDo(18+Math.round(42*(i+1)/soHop),'Đang xoá + vá nền… ('+(i+1)+'/'+soHop+')');
      await new Promise(r=>setTimeout(r,0));
    }
    const n=nMau+nChu+nGuong;
    if(!n){
      if(chu.length>=2) throw new Error('Không khớp chữ “'+chu+'” trong khung này — CHƯA xoá gì (ảnh giữ nguyên). '
        +'Bấm 🔎 Xem gần rồi chọn góc để đọc đúng chữ trong ảnh và gõ lại; hoặc để TRỐNG ô chữ để xoá mọi nét chữ trong khung.');
      if(hong) throw new Error('Khung này không giống chữ (đổi quá nhiều điểm ảnh nên đã trả lại nguyên trạng). '
        +'Khoanh sát đúng dòng chữ hơn rồi bấm lại — hoặc gõ chữ watermark để máy bám đúng nét.');
      throw new Error('khung quá nhỏ — kéo lại khung rộng hơn một chút');
    }
    const sau=taqWmCatAnh(cv,gop);
    const duoi=((TAQ_WM.anh.match(/\.([a-z0-9]+)$/i)||[])[1]||'png').toLowerCase();
    const jpeg=(duoi==='jpg'||duoi==='jpeg'||duoi==='webp');
    const blob=await new Promise((ok,loi)=>cv.toBlob(
      b=>b?ok(b):loi(new Error('xuất ảnh lỗi')), jpeg?'image/jpeg':'image/png', 0.95));
    taqWmTienDo(66,'Đang nén ảnh…');
    // Hiện NGAY bản vừa sửa lấy từ bộ nhớ máy. Nếu chờ ảnh từ GitHub Pages (phải dựng lại trang
    // ~1 phút) thì người dùng vẫn thấy ảnh cũ và tưởng "bấm mà không xoá được".
    if(TAQ_WM.xemUrl) URL.revokeObjectURL(TAQ_WM.xemUrl);
    TAQ_WM.xemUrl=URL.createObjectURL(blob);
    const img=m.querySelector('[data-taq-wm-anh]');
    if(img){ img.onload=()=>{ taqWmVe(); taqWmLupVe(); }; img.src=TAQ_WM.xemUrl; }
    const nhan=m.querySelector('[data-taq-wm-badge]');
    if(nhan) nhan.hidden=false;
    taqWmSS(truoc,sau,gop);
    taqWmVe(); taqWmCapNhatNut();
    if(tt) tt.innerHTML='<span class="muted">Ảnh trên là bản VỪA SỬA (xem ngay) — đang ghi lên GitHub…</span>';
    taqWmTienDo(74,'Đang đẩy ảnh lên GitHub…');
    await kloPutGitHub(TAQ_XTD_DIR+TAQ_WM.anh,blob,
      'Xưởng video: xoá '+n+' vùng watermark tranh Xuân Thu Đồ '+taqAlbumEsc(TAQ_WM.anh)+' [skip tach-nen]',
      (pc)=>{
        const p=Math.max(0,Math.min(1,Number(pc)||0));
        taqWmTienDo(74+Math.round(21*p),'Đang đẩy ảnh lên GitHub… '+Math.round(100*p)+' %');
      });
    TAQ_WM.goc={b64:gocB64,mime:blobGoc.type||'image/jpeg'};
    TAQ_WM_UNDO[TAQ_WM.anh]=TAQ_WM.goc;
    TAQ_WM.hop=[]; TAQ_WM.keo=null;
    let shaMoi='';
    try{
      const k=await XG.api('/repos/'+XG.REPO+'/contents/'+TAQ_XTD_DIR+encodeURIComponent(TAQ_WM.anh)
        +'?ref=main&t='+Date.now());
      shaMoi=(k&&k.sha)||'';
    }catch(e){}
    taqWmVe(); taqWmCapNhatNut();
    taqXtdHien(TAQ_XTD_MA,TAQ_XTD_DANG);
    // Thẻ trong album cũng đang lấy ảnh từ Pages (bản cũ) → thay bằng bản vừa sửa.
    try{
      document.querySelectorAll('img[src*="'+TAQ_WM.anh+'"]').forEach(i=>{ i.src=TAQ_WM.xemUrl; });
    }catch(e){}
    if(tt) tt.innerHTML='<span class="ok">✅ Đã xoá '+n+' vùng ('
      +(nMau?nMau+' theo chữ, ':'')+nChu+' xoá chữ, '+nGuong+' vá gương). Ảnh ở trên là bản VỪA SỬA — '
      +(shaMoi?'GitHub đã ghi xong (sha '+shaMoi.slice(0,7)+').':'đã gửi lên GitHub. ')
      +' Pages cần ~1 phút mới phục vụ bản mới, đừng tưởng là chưa xoá. Bấm ↩ Hoàn tác nếu chưa vừa ý.</span>';
    taqWmTienDo(96,'Đang báo game dựng lại trang…');
    if(window.XGProg) XGProg.theoDoiWorkflow({workflow:'pages.yml', label:'Pages'});
    taqWmTienDo(100,'✅ Đã xoá + đã ghi lên GitHub (Pages dựng lại sau ~1 phút)');
  }catch(e){
    taqWmTienDo(-1);
    if(tt) tt.innerHTML='<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>';
    taqWmCapNhatNut();
  }
}
async function taqWmHoanTac(){
  const m=document.getElementById('taqWmModal');
  if(!m || !TAQ_WM.anh || !TAQ_WM.goc) return;
  const tt=m.querySelector('[data-taq-wm-tt]');
  const u=m.querySelector('[data-taq-wm-hoantac]');
  if(u) u.disabled=true;
  try{
    if(tt) tt.innerHTML='<span class="muted">Đang trả ảnh về bản gốc…</span>';
    const goi=TAQ_WM.goc || TAQ_WM_UNDO[TAQ_WM.anh];
    if(!goi){ if(tt) tt.innerHTML='<span class="warn">⚠ Ảnh này chưa có bản gốc để hoàn tác trong phiên này.</span>'; return; }
    const blob=taqWmB64Blob(goi.b64,goi.mime);
    await kloPutGitHub(TAQ_XTD_DIR+TAQ_WM.anh,blob,
      'Xưởng video: hoàn tác xoá watermark tranh Xuân Thu Đồ '+taqAlbumEsc(TAQ_WM.anh)+' [skip tach-nen]');
    TAQ_WM.goc=null;
    delete TAQ_WM_UNDO[TAQ_WM.anh];
    const img=m.querySelector('[data-taq-wm-anh]');
    if(img){
      img.onload=()=>{ taqWmVe(); taqWmLupVe(); };
      img.src='../assets/klo/xuan-thu-do/'+encodeURIComponent(TAQ_WM.anh)+'?v='+Date.now();
    }
    const ss=m.querySelector('[data-taq-wm-sosanh]');
    if(ss) ss.hidden=true;
    if(tt) tt.innerHTML='<span class="ok">✅ Đã trả ảnh về bản gốc (trước khi xoá).</span>';
    taqWmCapNhatNut();
    taqXtdHien(TAQ_XTD_MA,TAQ_XTD_DANG);
  }catch(e){
    if(tt) tt.innerHTML='<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>';
  }finally{
    if(u) u.disabled=false;
    taqWmCapNhatNut();
  }
}
async function taqXtdUp(hop,files){
  files=Array.prototype.slice.call(files||[]);
  const ten=TAQ_XTD_DANG;
  if(!ten){
    taqXtdTt('<span class="warn">⚠ Bấm nút 📜 trên ảnh tiểu nhị trước để chọn cô cần thêm tranh.</span>');
    return;
  }
  if(!files.length) return;
  if(!XG.token()){
    taqXtdTt('<span class="warn">⚠ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.</span>');
    return;
  }
  const base=taqXtdBase(ten);
  let ds=taqXtdCua(ten), max=taqXtdSoLonNhat(ds,base), daUp=0;
  let ids=[];
  if(window.XGProg){
    XGProg.batDau('Đang úp '+files.length+' tranh Xuân Thu Đồ…',files.length);
    ids=files.map(f=>XGProg.them(f.name||'tranh'));
  }
  hop.dataset.dangGui='1';
  const tuy=taqXlTuyChon(hop);
  let soDai=0;
  try{
    for(let i=0;i<files.length;i++){
      const f=files[i];
      let ext='.'+kloDuoiAnh(f);
      if(ext==='.') throw new Error('Chỉ nhận ảnh .png, .jpg, .jpeg hoặc .webp.');
      if(f.size>20*1024*1024) throw new Error('Tranh quá lớn (>20 MB).');
      let blob=f;
      if(tuy.wm || tuy.net){
        taqXtdTt('<span class="muted">Đang xử lý '+taqAlbumEsc(f.name)+' ('+(i+1)+'/'+files.length+')…</span>');
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
        const x=await taqXlXuLyAnh(f,tuy);
        blob=x.blob; ext='.png'; soDai+=(x.dai||0);
      }
      const tenAnh='xtd_'+base+'_'+String(++max).padStart(2,'0')+ext;
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      taqXtdTt('<span class="muted">Đang up '+taqAlbumEsc(f.name)+' ('+(i+1)+'/'+files.length+')…</span>');
      await kloPutGitHub(TAQ_XTD_DIR+tenAnh,blob,'Xưởng video: Xuân Thu Đồ '+taqAlbumEsc(ten)+' — '+taqAlbumEsc(tenAnh)+' [skip tach-nen]',p=>{
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',p);
      });
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong');
      ds.push(tenAnh); TAQ_XTD[ten]=ds.slice(); daUp++;
      taqXtdHien(TAQ_XTD_MA,ten);
    }
    if(window.XGProg) XGProg.ketThuc();
    await taqXtdLuu();
    taqXtdHien(TAQ_XTD_MA,ten);
    taqAlbumHienTatCa();
    taqXtdTt('<span class="ok">✅ Đã úp xong '+daUp+'/'+files.length+' tranh Xuân Thu Đồ!'
      +(soDai?' Đã xoá dải đáy '+soDai+' px.':'')+' Watermark lệch chỗ thì bấm 🧽 trên từng tranh.');
    if(window.XGProg) XGProg.theoDoiWorkflow({workflow:'pages.yml', label:'Pages'});
  }catch(e){
    taqXtdTt('<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    hop.dataset.dangGui='';
    const inp=hop.querySelector('input[data-taq-xtd-input]');
    if(inp) inp.value='';
    if(window.XGProg) XGProg.ketThuc();
  }
}
// Xoá 1 file trên GitHub. Trả true = vừa xoá thật, false = file đã không còn
// (GET/DELETE trả 404) — vẫn phải gỡ khỏi manifest, KHÔNG báo lỗi token.
async function xgXoaFileGitHub(duong, msg){
  let cu=null;
  try{
    cu=await XG.api('/repos/'+XG.REPO+'/contents/'+duong+'?ref=main');
  }catch(e){
    if(e && e.status===404) return false;
    throw e;
  }
  if(!cu || !cu.sha) return false;
  try{
    await XG.api('/repos/'+XG.REPO+'/contents/'+duong,{method:'DELETE',
      body:{message:msg,sha:cu.sha,branch:'main'}});
  }catch(e){
    if(e && e.status===404) return false;
    throw e;
  }
  return true;
}
async function taqXtdXoaFile(anh){
  return xgXoaFileGitHub(TAQ_XTD_DIR+anh,
    'Xưởng video: xoá tranh Xuân Thu Đồ — '+anh+' [skip tach-nen]');
}
// Rà manifest Xuân Thu Đồ theo danh sách file THẬT trên GitHub rồi ghi lại 1 lần.
async function taqXtdDonManifest(ten){
  let ds=null;
  try{
    const r=await XG.api('/repos/'+XG.REPO+'/contents/'+TAQ_XTD_DIR.replace(/\/$/,'')+'?ref=main');
    // Không phải danh sách thư mục thì DỪNG: thà không dọn còn hơn xoá nhầm cả manifest.
    if(!Array.isArray(r)) throw new Error('Danh sách thư mục xuan-thu-do/ không hợp lệ — chưa dọn gì.');
    ds=r;
  }catch(e){
    if(e && e.status===404) ds=[];
    else throw e;
  }
  const co=new Set(ds.filter(f=>f && f.type==='file' && f.name).map(f=>f.name));
  let go=0;
  Object.keys(TAQ_XTD).forEach(k=>{
    if(ten && k!==ten) return;
    const giu=(TAQ_XTD[k]||[]).filter(t=>{ if(co.has(t)) return true; go++; return false; });
    TAQ_XTD[k]=giu;
  });
  if(go) await taqXtdLuu();
  if(TAQ_XTD_DANG) taqXtdHien(TAQ_XTD_MA,TAQ_XTD_DANG);
  taqAlbumHienTatCa();
  return go;
}
// Nút 🧹: gỡ khỏi manifest những tranh đã bị xoá trên GitHub (404) — ghi 1 lần.
async function taqXtdDon(ten){
  if(!XG.token()){
    taqXtdTt('<span class="warn">⚠ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.</span>');
    return;
  }
  TAQ_XTD_MA=ten||TAQ_XTD_MA;
  let pid='';
  if(window.XGProg){ XGProg.batDau('Đang rà manifest Xuân Thu Đồ…',1); pid=XGProg.them('taq-xuan-thu-do.json'); }
  try{
    const go=await taqXtdDonManifest(ten);
    if(pid && window.XGProg) XGProg.capNhat(pid,'xong');
    taqXtdTt(go
      ? '<span class="ok">✅ Đã đồng bộ / gỡ '+go+' mục không còn trên GitHub khỏi taq-xuan-thu-do.json.</span>'
      : '<span class="ok">✅ Manifest đã khớp: không có mục nào trỏ tới file thiếu.</span>');
  }catch(e){
    if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,(window.XG?XG.loi(e):(e.message||e)));
    taqXtdTt('<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    if(window.XGProg) XGProg.ketThuc();
  }
}
async function taqXtdXoa(btn){
  const ten=btn.dataset.taqXtdTen, anh=btn.dataset.taqXtdAnh;
  if(!ten || !anh) return;
  if(!confirm('Xoá tranh '+anh+' khỏi Xuân Thu Đồ của '+ten+'?')) return;
  if(!XG.token()){
    taqXtdTt('<span class="warn">⚠ Chưa kết nối GitHub.</span>');
    return;
  }
  let pid='';
  if(window.XGProg){ XGProg.batDau('Đang xoá tranh…',1); pid=XGProg.them(anh); }
  try{
    const conTrenGitHub=await taqXtdXoaFile(anh);
    TAQ_XTD[ten]=taqXtdCua(ten).filter(x=>x!==anh);
    taqXtdSet(ten).delete(anh);
    taqXtdHien(TAQ_XTD_MA,ten);
    await taqXtdLuu();
    taqAlbumHienTatCa();
    if(pid && window.XGProg) XGProg.capNhat(pid,'xong');
    taqXtdTt(conTrenGitHub
      ? '<span class="ok">✅ Đã xoá 1 tranh Xuân Thu Đồ và cập nhật manifest!</span>'
      : '<span class="ok">✅ Tranh này đã không còn trên GitHub — đã đồng bộ / gỡ khỏi manifest (không có lỗi).</span>');
  }catch(e){
    if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,(window.XG?XG.loi(e):(e.message||e)));
    taqXtdTt('<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    if(window.XGProg) XGProg.ketThuc();
  }
}
async function taqXtdXoaHangLoat(ten){
  if(TAQ_XTD_DANG_XOA) return;
  const s=taqXtdSet(ten);
  const dsXoa=taqXtdCua(ten).filter(t=>s.has(t));
  if(!dsXoa.length) return;
  if(!confirm('Xoá hàng loạt '+dsXoa.length+' tranh Xuân Thu Đồ của '+ten+'?'+TAQ_NL+TAQ_NL+dsXoa.slice(0,12).join(TAQ_NL)+(dsXoa.length>12?TAQ_NL+'… và '+(dsXoa.length-12)+' tranh khác':''))) return;
  if(!XG.token()){
    taqXtdTt('<span class="warn">⚠ Chưa kết nối GitHub.</span>');
    return;
  }
  TAQ_XTD_DANG_XOA=true;
  taqXtdHien(TAQ_XTD_MA,ten);
  let daXoa=0, daDongBo=0, loi=[], ids=[];
  if(window.XGProg){
    XGProg.batDau('Đang xoá '+dsXoa.length+' tranh Xuân Thu Đồ…',dsXoa.length);
    ids=dsXoa.map(t=>XGProg.them(t));
  }
  try{
    for(let i=0;i<dsXoa.length;i++){
      const anh=dsXoa[i];
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      taqXtdTt('<span class="muted">⏳ Đang xoá '+(i+1)+'/'+dsXoa.length+' tranh ('+taqAlbumEsc(anh)+')…</span>');
      try{
        const conTrenGitHub=await taqXtdXoaFile(anh);
        TAQ_XTD[ten]=taqXtdCua(ten).filter(x=>x!==anh);
        s.delete(anh);
        if(conTrenGitHub) daXoa++; else daDongBo++;
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong',100,
          conTrenGitHub?'':'(đã không còn trên GitHub — đã đồng bộ manifest)');
      }catch(err){
        loi.push(anh+': '+(window.XG?XG.loi(err):(err.message||err)));
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'loi',0,(window.XG?XG.loi(err):(err.message||err)));
      }
    }
    if(daXoa+daDongBo>0) await taqXtdLuu();
    taqXtdHien(TAQ_XTD_MA,ten);
    taqAlbumHienTatCa();
    if(!loi.length){
      const msg='✅ Đã xoá xong '+daXoa+'/'+dsXoa.length+' tranh Xuân Thu Đồ!'
        +(daDongBo?' Đã đồng bộ / gỡ '+daDongBo+' mục không còn trên GitHub.':'');
      taqXtdTt('<span class="ok">'+taqAlbumEsc(msg)+'</span>');
      alert(msg);
    }else{
      const msg='Đã xoá '+daXoa+'/'+dsXoa.length+' tranh ('+loi.length+' tranh lỗi)'
        +(daDongBo?', đã đồng bộ '+daDongBo+' mục không còn trên GitHub':'' )+'.';
      taqXtdTt('<span class="warn">⚠ '+taqAlbumEsc(msg)+' '+taqAlbumEsc(loi.slice(0,3).join(' | '))+'</span>');
      alert('⚠ '+msg+TAQ_NL+loi.slice(0,5).join(TAQ_NL));
    }
  }finally{
    TAQ_XTD_DANG_XOA=false;
    if(window.XGProg) XGProg.ketThuc();
  }
}
/* ===== Lưu Ảnh Thạch: album video riêng từng tiểu nhị (4 món đặc biệt, 20 LT) ===== */
const TAQ_LAT_PATH='docs/assets/klo/taq-luu-anh-thach.json';
const TAQ_LAT_DIR='docs/assets/klo/luu-anh-thach/';
const TAQ_LAT_JSON='../assets/klo/taq-luu-anh-thach.json';
const TAQ_LAT_VID='../assets/klo/luu-anh-thach/';
const TAQ_LAT_MB_NHE=25, TAQ_LAT_MB_NANG=100;
let TAQ_LAT={};
const TAQ_LAT_CHON={};
let TAQ_LAT_MA='';
let TAQ_LAT_DANG='';
let TAQ_LAT_DANG_XOA=false;

function taqLatLa(muc){ return /^https?:\/\//i.test(String(muc||'')); }
function taqLatChuan(ds){
  const ra={};
  if(!ds || typeof ds!=='object' || Array.isArray(ds)) return ra;
  Object.keys(ds).forEach(k=>{
    ra[k]=Array.isArray(ds[k])?ds[k].map(x=>{
      const v=String(x||'').trim();
      return taqLatLa(v)?v:v.split('/').pop();
    }).filter(Boolean):[];
  });
  return ra;
}
function taqLatCua(ten){
  const ds=TAQ_LAT[ten];
  return Array.isArray(ds)?ds.slice():[];
}
function taqLatSet(ten){
  if(!TAQ_LAT_CHON[ten]) TAQ_LAT_CHON[ten]=new Set();
  return TAQ_LAT_CHON[ten];
}
function taqLatSrc(muc){
  return taqLatLa(muc)?muc:TAQ_LAT_VID+encodeURIComponent(muc);
}
function taqLatTt(html){
  const hop=document.querySelector('[data-taq-lat="'+TAQ_LAT_MA+'"]');
  const tt=hop && hop.querySelector('[data-taq-lat-tt]');
  if(!tt) return;
  tt.hidden=false; tt.innerHTML=html;
}
async function taqLatTai(){
  try{
    const r=await fetch(TAQ_LAT_JSON+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    TAQ_LAT=taqLatChuan(await r.json());
  }catch(e){ TAQ_LAT={}; }
  taqAlbumHienTatCa();
  if(TAQ_LAT_DANG) taqLatHien(TAQ_LAT_MA,TAQ_LAT_DANG);
}
async function taqLatLuu(){
  const blob=new Blob([JSON.stringify(TAQ_LAT,null,1)+TAQ_NL],{type:'application/json'});
  await kloPutGitHub(TAQ_LAT_PATH,blob,'Xưởng video: cập nhật taq-luu-anh-thach.json [skip tach-nen]');
}
function taqLatSoLonNhat(ds,base){
  let lon=0;
  const dau='lat_'+base+'_';
  (ds||[]).forEach(t=>{
    const ten=String(t).split('/').pop();
    if(ten.indexOf(dau)!==0) return;
    const so=parseInt(ten.slice(dau.length).split('.')[0],10);
    if(so>lon) lon=so;
  });
  return lon;
}
function taqLatDuoi(file){
  const ten=String((file&&file.name)||'').toLowerCase();
  if(ten.endsWith('.webm') || (file&&file.type==='video/webm')) return 'webm';
  if(ten.endsWith('.mp4') || (file&&file.type==='video/mp4')) return 'mp4';
  if(ten.endsWith('.mov') || (file&&file.type==='video/quicktime')) return 'mov';
  return '';
}
function taqLatAn(ma){
  const hop=document.querySelector('[data-taq-lat="'+ma+'"]');
  if(hop) hop.hidden=true;
  if(TAQ_LAT_MA===ma) TAQ_LAT_MA='';
}
function taqLatHien(ma,ten){
  TAQ_LAT_MA=ma||TAQ_LAT_MA;
  TAQ_LAT_DANG=ten||TAQ_LAT_DANG;
  const hop=document.querySelector('[data-taq-lat="'+TAQ_LAT_MA+'"]');
  if(!hop) return;
  const ds=taqLatCua(TAQ_LAT_DANG);
  const s=taqLatSet(TAQ_LAT_DANG);
  [...s].forEach(t=>{ if(ds.indexOf(t)<0) s.delete(t); });
  hop.hidden=false;
  taqXlNoi(hop);
  const elTen=hop.querySelector('[data-taq-lat-ten]');
  if(elTen) elTen.textContent='🎬 '+TAQ_LAT_DANG+'';
  const elDem=hop.querySelector('[data-taq-lat-dem]');
  if(elDem) elDem.textContent=ds.length+' clip';
  const luoi=hop.querySelector('[data-taq-lat-thumbs]');
  if(!luoi) return;
  if(!ds.length){
    luoi.innerHTML='<span class="taq-album-rong">Chưa có clip Lưu Ảnh Thạch cho tiểu nhị này — úp clip đầu tiên.</span>';
    return;
  }
  const tatCa=(s.size===ds.length);
  const bar='<div class="taq-album-bar" style="width:100%"><div class="taq-album-bar-btns">'
    +'<button type="button" class="taq-album-btn" data-taq-lat-ten="'+taqAlbumEsc(TAQ_LAT_DANG)+'" onclick="taqLatChonTatCa(this.dataset.taqLatTen)"'+(TAQ_LAT_DANG_XOA?' disabled':'')+'>'+(tatCa?'Bỏ chọn hết':'Chọn tất cả')+'</button>'
    +'<button type="button" class="taq-album-btn taq-album-btn-del" data-taq-lat-ten="'+taqAlbumEsc(TAQ_LAT_DANG)+'" onclick="taqLatXoaHangLoat(this.dataset.taqLatTen)"'+((!s.size||TAQ_LAT_DANG_XOA)?' disabled':'')+'>🗑 Xoá'+(s.size?' '+s.size+' clip':'')+'</button>'
    +'</div><span>'+(s.size?s.size+' chọn':ds.length+' clip')+'</span></div>';
  luoi.innerHTML=bar+ds.map(clip=>{
    const chon=s.has(clip);
    return '<span class="taq-album-thumb taq-lat-thumb'+(chon?' chon':'')+'" data-taq-lat-clip="'+taqAlbumEsc(clip)+'" data-taq-lat-ten="'+taqAlbumEsc(TAQ_LAT_DANG)+'" '
      +'onclick="taqLatToggleChon(this.dataset.taqLatTen,this.dataset.taqLatClip)">'
      +'<video src="'+taqAlbumEsc(taqLatSrc(clip))+'" preload="metadata" muted playsinline></video>'
      +'<button type="button" class="taq-album-tick" aria-label="Chọn '+taqAlbumEsc(clip)+'" onclick="event.stopPropagation();taqLatToggleChon(this.parentNode.dataset.taqLatTen,this.parentNode.dataset.taqLatClip)">'+(chon?'✓':'')+'</button>'
      +'<button type="button" class="taq-album-xoa" data-taq-lat-clip="'+taqAlbumEsc(clip)+'" data-taq-lat-ten="'+taqAlbumEsc(TAQ_LAT_DANG)+'" '
      +'onclick="event.stopPropagation();taqLatXoa(this)" title="Xoá '+taqAlbumEsc(clip)+'">✕</button></span>';
  }).join('');
}
function taqLatToggleChon(ten,clip){
  const s=taqLatSet(ten);
  if(s.has(clip)) s.delete(clip); else s.add(clip);
  taqLatHien(TAQ_LAT_MA,ten);
}
function taqLatChonTatCa(ten){
  const ds=taqLatCua(ten), s=taqLatSet(ten);
  if(s.size>=ds.length && ds.length) s.clear();
  else ds.forEach(t=>s.add(t));
  taqLatHien(TAQ_LAT_MA,ten);
}
async function taqLatUp(hop,files){
  files=Array.prototype.slice.call(files||[]);
  const ten=TAQ_LAT_DANG;
  if(!ten){
    taqLatTt('<span class="warn">⚠ Bấm nút 🎬 trên ảnh tiểu nhị trước để chọn cô cần thêm clip.</span>');
    return;
  }
  if(!files.length) return;
  if(!XG.token()){
    taqLatTt('<span class="warn">⚠ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.</span>');
    return;
  }
  const base=taqXtdBase(ten);
  let ds=taqLatCua(ten), max=taqLatSoLonNhat(ds,base), daUp=0, nhe=[];
  let ids=[];
  if(window.XGProg){
    XGProg.batDau('Đang úp '+files.length+' clip Lưu Ảnh Thạch…',files.length);
    ids=files.map(f=>XGProg.them(f.name||'clip'));
  }
  hop.dataset.dangGui='1';
  try{
    for(let i=0;i<files.length;i++){
      const f=files[i];
      const ext=taqLatDuoi(f);
      if(!ext) throw new Error('Chỉ nhận video .mp4, .webm hoặc .mov.');
      if(f.size>TAQ_LAT_MB_NANG*1024*1024)
        throw new Error(taqAlbumEsc(f.name)+' nặng hơn '+TAQ_LAT_MB_NANG+' MB — dán URL trực tiếp thay vì úp.');
      if(f.size>TAQ_LAT_MB_NHE*1024*1024) nhe.push(f.name);
      const tenClip='lat_'+base+'_'+String(++max).padStart(2,'0')+'.'+ext;
      taqLatTt('<span class="muted">Đang up '+taqAlbumEsc(f.name)+' ('+(i+1)+'/'+files.length+')…</span>');
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      await kloPutGitHub(TAQ_LAT_DIR+tenClip,f,
        'Xưởng video: Lưu Ảnh Thạch '+taqAlbumEsc(ten)+' — '+taqAlbumEsc(tenClip)+' [skip tach-nen]',p=>{
          if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',p);
        });
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong');
      ds.push(tenClip); TAQ_LAT[ten]=ds.slice(); daUp++;
      taqLatHien(TAQ_LAT_MA,ten);
    }
    if(window.XGProg) XGProg.ketThuc();
    await taqLatLuu();
    taqLatHien(TAQ_LAT_MA,ten);
    taqAlbumHienTatCa();
    taqLatTt('<span class="ok">✅ Đã úp xong '+daUp+'/'+files.length+' clip Lưu Ảnh Thạch (nguyên byte, không nén).</span>'
      +(nhe.length?'<span class="muted">⚠ '+nhe.length+' clip nặng hơn '+TAQ_LAT_MB_NHE+' MB — nên dán URL nếu mạng yếu.</span>':''));
    if(window.XGProg) XGProg.theoDoiWorkflow({workflow:'pages.yml', label:'Pages'});
  }catch(e){
    taqLatTt('<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    hop.dataset.dangGui='';
    const inp=hop.querySelector('input[data-taq-lat-input]');
    if(inp) inp.value='';
    if(window.XGProg) XGProg.ketThuc();
  }
}
async function taqLatThemUrl(ma){
  const hop=document.querySelector('[data-taq-lat="'+ma+'"]');
  const o=hop && hop.querySelector('[data-taq-lat-url]');
  if(!o) return;
  const ten=TAQ_LAT_DANG||ma;
  const ds=taqLatCua(ten);
  const them=[];
  String(o.value||'').split(TAQ_NL).map(x=>x.trim()).filter(Boolean).forEach(u=>{
    if(!/^https?:\/\//i.test(u) || !/\.(mp4|webm)(\?|#|$)/i.test(u)) return;
    if(ds.indexOf(u)<0 && them.indexOf(u)<0) them.push(u);
  });
  if(!them.length){
    taqLatTt('<span class="warn">⚠ Không thấy URL .mp4/.webm hợp lệ trong ô dán.</span>');
    return;
  }
  if(!XG.token()){
    taqLatTt('<span class="warn">⚠ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.</span>');
    return;
  }
  let pid='';
  if(window.XGProg){ XGProg.batDau('Đang lưu URL Lưu Ảnh Thạch…',1); pid=XGProg.them('taq-luu-anh-thach.json'); }
  try{
    TAQ_LAT[ten]=ds.concat(them);
    await taqLatLuu();
    o.value='';
    if(pid && window.XGProg) XGProg.capNhat(pid,'xong');
    taqLatHien(TAQ_LAT_MA,ten);
    taqAlbumHienTatCa();
    taqLatTt('<span class="ok">✅ Đã thêm '+them.length+' URL clip vào Lưu Ảnh Thạch.</span>');
  }catch(e){
    if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,(window.XG?XG.loi(e):(e.message||e)));
    taqLatTt('<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    if(window.XGProg) XGProg.ketThuc();
  }
}
async function taqLatXoaFile(clip){
  if(taqLatLa(clip)) return false;              // URL ngoài: chỉ gỡ khỏi manifest
  return xgXoaFileGitHub(TAQ_LAT_DIR+clip,
    'Xưởng video: xoá clip Lưu Ảnh Thạch — '+clip+' [skip tach-nen]');
}
async function taqLatXoa(btn){
  const ten=btn.dataset.taqLatTen, clip=btn.dataset.taqLatClip;
  if(!ten || !clip) return;
  if(!confirm('Xoá clip '+clip+' khỏi Lưu Ảnh Thạch của '+ten+'?')) return;
  if(!XG.token()){
    taqLatTt('<span class="warn">⚠ Chưa kết nối GitHub.</span>');
    return;
  }
  let pid='';
  if(window.XGProg){ XGProg.batDau('Đang xoá clip…',1); pid=XGProg.them(clip); }
  try{
    const conTrenGitHub=await taqLatXoaFile(clip);
    TAQ_LAT[ten]=taqLatCua(ten).filter(x=>x!==clip);
    taqLatSet(ten).delete(clip);
    taqLatHien(TAQ_LAT_MA,ten);
    await taqLatLuu();
    taqAlbumHienTatCa();
    if(pid && window.XGProg) XGProg.capNhat(pid,'xong');
    taqLatTt(conTrenGitHub
      ? '<span class="ok">✅ Đã xoá 1 clip và cập nhật manifest!</span>'
      : '<span class="ok">✅ Clip này đã không còn trên GitHub — đã đồng bộ / gỡ khỏi manifest (không có lỗi).</span>');
  }catch(e){
    if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,(window.XG?XG.loi(e):(e.message||e)));
    taqLatTt('<span class="warn">⚠ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    if(window.XGProg) XGProg.ketThuc();
  }
}
async function taqLatXoaHangLoat(ten){
  if(TAQ_LAT_DANG_XOA) return;
  const s=taqLatSet(ten);
  const dsXoa=taqLatCua(ten).filter(t=>s.has(t));
  if(!dsXoa.length) return;
  if(!confirm('Xoá hàng loạt '+dsXoa.length+' clip Lưu Ảnh Thạch của '+ten+'?'+TAQ_NL+TAQ_NL+dsXoa.slice(0,10).join(TAQ_NL)+(dsXoa.length>10?TAQ_NL+'… và '+(dsXoa.length-10)+' clip khác':''))) return;
  if(!XG.token()){
    taqLatTt('<span class="warn">⚠ Chưa kết nối GitHub.</span>');
    return;
  }
  TAQ_LAT_DANG_XOA=true;
  taqLatHien(TAQ_LAT_MA,ten);
  let daXoa=0, daDongBo=0, loi=[], ids=[];
  if(window.XGProg){
    XGProg.batDau('Đang xoá '+dsXoa.length+' clip Lưu Ảnh Thạch…',dsXoa.length);
    ids=dsXoa.map(t=>XGProg.them(String(t).split('/').pop()));
  }
  try{
    for(let i=0;i<dsXoa.length;i++){
      const clip=dsXoa[i];
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      taqLatTt('<span class="muted">⏳ Đang xoá '+(i+1)+'/'+dsXoa.length+' clip ('+taqAlbumEsc(String(clip).split('/').pop())+')…</span>');
      try{
        const conTrenGitHub=await taqLatXoaFile(clip);
        TAQ_LAT[ten]=taqLatCua(ten).filter(x=>x!==clip);
        s.delete(clip);
        if(conTrenGitHub) daXoa++; else daDongBo++;
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong',100,
          conTrenGitHub?'':'(đã không còn trên GitHub — đã đồng bộ manifest)');
      }catch(err){
        loi.push(String(clip).split('/').pop()+': '+(window.XG?XG.loi(err):(err.message||err)));
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'loi',0,(window.XG?XG.loi(err):(err.message||err)));
      }
    }
    if(daXoa+daDongBo>0) await taqLatLuu();
    taqLatHien(TAQ_LAT_MA,ten);
    taqAlbumHienTatCa();
    if(!loi.length){
      const msg='✅ Đã xoá xong '+daXoa+'/'+dsXoa.length+' clip Lưu Ảnh Thạch!'
        +(daDongBo?' Đã đồng bộ / gỡ '+daDongBo+' mục không còn trên GitHub.':'');
      taqLatTt('<span class="ok">'+taqAlbumEsc(msg)+'</span>');
      alert(msg);
    }else{
      const msg='Đã xoá '+daXoa+'/'+dsXoa.length+' clip ('+loi.length+' clip lỗi)'
        +(daDongBo?', đã đồng bộ '+daDongBo+' mục không còn trên GitHub':'')+'.';
      taqLatTt('<span class="warn">⚠ '+taqAlbumEsc(msg)+' '+taqAlbumEsc(loi.slice(0,3).join(' | '))+'</span>');
      alert('⚠ '+msg+TAQ_NL+loi.slice(0,5).join(TAQ_NL));
    }
  }finally{
    TAQ_LAT_DANG_XOA=false;
    if(window.XGProg) XGProg.ketThuc();
  }
}
function khoiTaoLatUp(){
  document.querySelectorAll('[data-taq-lat]').forEach(hop=>{
    const inp=hop.querySelector('input[data-taq-lat-input]');
    if(!inp || inp.dataset.ganLat==='1') return;
    inp.dataset.ganLat='1';
    inp.addEventListener('change',()=>{
      const ds=[...(inp.files||[])];
      if(ds.length) taqLatUp(hop,ds);
      else inp.value='';
    });
  });
}

function khoiTaoXtdUp(){
  taqXlDoc();
  document.querySelectorAll('[data-taq-xtd]').forEach(hop=>{
    taqXlNoi(hop);
    const inp=hop.querySelector('input[data-taq-xtd-input]');
    if(!inp || inp.dataset.ganXtd==='1') return;
    inp.dataset.ganXtd='1';
    inp.addEventListener('change',()=>{
      const ds=[...(inp.files||[])];
      if(ds.length) taqXtdUp(hop,ds);
      else inp.value='';
    });
  });
}
function taqAlbumPngThat(file){
  return file.arrayBuffer().then(buf=>{
    const b=new Uint8Array(buf.slice(0,8));
    return [137,80,78,71,13,10,26,10].every((v,i)=>b[i]===v);
  });
}
async function taqAlbumUp(hop, files){
  const ma=hop.dataset.taqMa;
  const ds=(TAQ_ANH[ma]||[]).slice();
  const direct=!!(hop.querySelector('[data-klo-alpha]')||{}).checked;
  const inp=hop.querySelector('input[data-klo-input]');
  files=Array.prototype.slice.call(files||[]);
  if(!ma || !files.length) return;
  if(!XG.token()){
    taqAlbumTt(ma,'<span class="warn">⚠️ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên.</span>');
    if(inp) inp.value='';
    return;
  }
  if(direct && files.some(f=>!/\\.png$/i.test(f.name) && f.type!=='image/png')){
    taqAlbumTt(ma,'<span class="warn">⚠️ Ô PNG đã tách nền chỉ nhận file .png. Bỏ tick để up ảnh gốc qua AI.</span>');
    if(inp) inp.value='';
    return;
  }
  let max=taqAlbumSoLonNhat(ds), daUp=0, soAnhCan=0;
  const themMoi=[];
  let ids=[];
  if(window.XGProg){
    XGProg.batDau('Đang úp '+files.length+' ảnh album…',files.length);
    ids=files.map(f=>XGProg.them(f.name||'ảnh'));
  }
  hop.dataset.dangGui='1';
  try{
    for(let i=0;i<files.length;i++){
      const f=files[i];
      let ext=direct?'.png':'.'+kloDuoiAnh(f);
      if(!direct && ext==='.') throw new Error('Chỉ nhận ảnh .png, .jpg, .jpeg hoặc .webp.');
      if(!direct && f.size>20*1024*1024) throw new Error('Ảnh quá lớn (>20 MB).');
      if(direct && f.size>20*1024*1024) throw new Error('PNG quá lớn (>20 MB).');
      if(direct && !(await taqAlbumPngThat(f))) throw new Error('Tệp không phải PNG thật — không nén JPEG cho album tách nền.');
      const so=++max;
      const ten=taqAlbumTenMoi(hop.dataset.kloFile,so,ext);
      const duong=direct?'docs/assets/klo/'+ten:'xuong-inbox/taq-mon/'+ten;
      let blob=f, metaMoi=null;
      if(direct){
        const chuan=await taqChuanHoaPng(f);
        blob=chuan.blob;
        metaMoi=taqMetaTuWR(chuan.wRatio);
        if(chuan.lech) soAnhCan++;
        if(TAQ_XL.net) blob=await taqXlLamNetBlob(blob,0.55);
      }
      kloThanh(hop,Math.round(i/files.length*90));
      taqAlbumTt(ma,'<span class="muted">Đang up '+taqAlbumEsc(f.name)+' ('+(i+1)+'/'+files.length+')…</span>');
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      await kloPutGitHub(duong,blob,'Xưởng video: album '+taqAlbumEsc(ma)+' — '+taqAlbumEsc(ten),p=>{
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',p);
      });
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong');
      if(direct){
        ds.push(ten); themMoi.push(ten); TAQ_ANH[ma]=ds.slice();
        if(metaMoi){ TAQ_ANH.meta=TAQ_ANH.meta||{}; TAQ_ANH.meta[ten]=metaMoi; }
        taqAlbumHien(ma);
      }
      daUp++;
    }
    kloThanh(hop,100);
    if(window.XGProg) XGProg.ketThuc();
    if(themMoi.length) await taqAlbumLuu();
    if(direct){
      taqAlbumTt(ma,'<span class="ok">✅ Đã up '+daUp+' PNG, giữ alpha. Manifest đã cập nhật.</span>'
        +(soAnhCan?'<span class="muted">Đã tự căn lại khung 3:4 + tính zoom cho '+soAnhCan+' ảnh lệch cỡ.</span>':''));
      if(window.XGProg) XGProg.theoDoiWorkflow({workflow:'pages.yml', label:'Pages'});
    }else{
      taqAlbumTt(ma,'<span class="ok">✅ Đã up xong lên inbox — bot GitHub Actions đang tách nền '
        +'(khoảng 1–3 phút), bấm Kiểm tra lại sau khi bot chạy xong.</span>');
      if(window.XGProg) XGProg.theoDoiWorkflow({workflow:'tach-nen-taq.yml', label:'Bot tách nền',
        onDone:()=>{ if(typeof taqAlbumTai==='function') taqAlbumTai(); }});
    }
  }catch(e){
    kloThanh(hop,0);
    if(window.XGProg){
      const id=ids[daUp];
      if(id) XGProg.capNhat(id,'loi',0,(window.XG?XG.loi(e):(e.message||e)));
      XGProg.ketThuc();
    }
    taqAlbumTt(ma,'<span class="warn">⚠️ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    hop.dataset.dangGui='';
    if(inp) inp.value='';
  }
}
async function taqAlbumXoa(btn){
  const ma=btn.dataset.taqMa, ten=btn.dataset.taqTen;
  if(!ma || !ten) return;
  const xtdCua=taqXtdCua(ten);
  const canhXtd=xtdCua.length?(TAQ_NL+TAQ_NL+'⚠ Tiểu nhị này đang có '+xtdCua.length+' tranh Xuân Thu Đồ (thư mục xuan-thu-do/). '
    +'Xoá PNG tiểu nhị KHÔNG xoá album tranh — tranh vẫn giữ nguyên trên GitHub.'):'';
  const latCua=taqLatCua(ten);
  const canhLat=latCua.length?(TAQ_NL+TAQ_NL+'⚠ Tiểu nhị này đang có '+latCua.length+' clip Lưu Ảnh Thạch (thư mục luu-anh-thach/). '
    +'Xoá PNG tiểu nhị KHÔNG xoá clip — clip vẫn giữ nguyên trên GitHub.'):'';
  if(!confirm('Xoá ảnh '+ten+' khỏi album '+ma+' trên GitHub?'+canhXtd+canhLat)) return;
  if(!XG.token()){
    taqAlbumTt(ma,'<span class="warn">⚠️ Chưa kết nối GitHub.</span>');
    return;
  }
  let pid='';
  if(window.XGProg){ XGProg.batDau('Đang xoá ảnh…',1); pid=XGProg.them(ten); }
  try{
    const conTrenGitHub=await xgXoaFileGitHub('docs/assets/klo/'+ten,
      'Xưởng video: xoá album '+ma+' — '+ten+' [skip tach-nen]');
    await taqXoaInboxCungTen(ten,ma);
    TAQ_ANH[ma]=(TAQ_ANH[ma]||[]).filter(x=>x!==ten);
    if(TAQ_ANH.meta) delete TAQ_ANH.meta[ten];
    taqAlbumHien(ma);
    await taqAlbumLuu();
    if(pid && window.XGProg) XGProg.capNhat(pid,'xong');
    taqAlbumTt(ma,conTrenGitHub
      ? '<span class="ok">✅ Đã xoá vĩnh viễn 1 ảnh (cả file game lẫn file gốc inbox) và cập nhật manifest!</span>'
      : '<span class="ok">✅ Ảnh này đã không còn trên GitHub — đã đồng bộ / gỡ khỏi manifest (không có lỗi).</span>');
  }catch(e){
    if(pid && window.XGProg) XGProg.capNhat(pid,'loi',0,(window.XG?XG.loi(e):(e.message||e)));
    taqAlbumTt(ma,'<span class="warn">⚠️ '+(window.XG?XG.loi(e):(e.message||e))+'</span>');
  }finally{
    if(window.XGProg) XGProg.ketThuc();
  }
}
async function taqAlbumXoaHangLoat(ma){
  if(TAQ_DANG_XOA) return;
  const s=taqAlbumSet(ma);
  const dsXoa=(TAQ_ANH[ma]||[]).filter(t=>s.has(t));
  if(!dsXoa.length) return;
  if(!confirm('Xoá hàng loạt '+dsXoa.length+' ảnh đã chọn khỏi game ('+ma+')?'+TAQ_NL+TAQ_NL+dsXoa.slice(0,12).join(TAQ_NL)+(dsXoa.length>12?TAQ_NL+'… và '+(dsXoa.length-12)+' ảnh khác':''))) return;
  if(!XG.token()){
    taqAlbumTt(ma,'<span class="warn">⚠ Chưa kết nối GitHub.</span>');
    return;
  }
  TAQ_DANG_XOA=true;
  taqAlbumHien(ma);
  let daXoa=0, daDongBo=0, loi=[];
  let ids=[];
  if(window.XGProg){
    XGProg.batDau('Đang xoá '+dsXoa.length+' ảnh album…',dsXoa.length);
    ids=dsXoa.map(t=>XGProg.them(t));
  }
  const cacheInbox={};
  try{
    for(let i=0;i<dsXoa.length;i++){
      const ten=dsXoa[i];
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      taqAlbumTt(ma,'<span class="muted">⏳ Đang xoá vĩnh viễn '+(i+1)+'/'+dsXoa.length+' ảnh ('+taqAlbumEsc(ten)+')…</span>');
      try{
        const conTrenGitHub=await xgXoaFileGitHub('docs/assets/klo/'+ten,
          'Xưởng video: xoá album '+ma+' — '+ten+' [skip tach-nen]');
        await taqXoaInboxCungTen(ten,ma,cacheInbox);
        TAQ_ANH[ma]=(TAQ_ANH[ma]||[]).filter(x=>x!==ten);
        if(TAQ_ANH.meta) delete TAQ_ANH.meta[ten];
        s.delete(ten);
        if(conTrenGitHub) daXoa++; else daDongBo++;
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong',100,
          conTrenGitHub?'':'(đã không còn trên GitHub — đã đồng bộ manifest)');
      }catch(err){
        loi.push(ten+': '+(window.XG?XG.loi(err):(err.message||err)));
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'loi',0,(window.XG?XG.loi(err):(err.message||err)));
      }
    }
    if(daXoa+daDongBo>0) await taqAlbumLuu();
    if(!loi.length){
      const msg='✅ Đã xoá vĩnh viễn '+daXoa+' ảnh (cả file game lẫn file gốc inbox) và cập nhật manifest!'
        +(daDongBo?' Đã đồng bộ / gỡ '+daDongBo+' mục không còn trên GitHub.':'');
      taqAlbumTt(ma,'<span class="ok">'+taqAlbumEsc(msg)+'</span>');
      alert(msg);
    }else{
      const msg='Đã xoá vĩnh viễn '+daXoa+'/'+dsXoa.length+' ảnh ('+loi.length+' ảnh lỗi)'
        +(daDongBo?', đã đồng bộ '+daDongBo+' mục không còn trên GitHub':'')+'.';
      taqAlbumTt(ma,'<span class="warn">⚠ '+taqAlbumEsc(msg)+' '+taqAlbumEsc(loi.slice(0,3).join(' | '))+'</span>');
      alert('⚠ '+msg+TAQ_NL+loi.slice(0,5).join(TAQ_NL));
    }
  }catch(e){
    const msg=(window.XG?XG.loi(e):(e.message||e));
    if(ids[daXoa] && window.XGProg) XGProg.capNhat(ids[daXoa],'loi',0,msg);
    taqAlbumTt(ma,'<span class="warn">⚠️ '+msg+'</span>');
  }finally{
    if(window.XGProg) XGProg.ketThuc();
    TAQ_DANG_XOA=false;
    taqAlbumHien(ma);
  }
}
function taqJsonHien(ds){
  const o=document.getElementById('taq-video-json');
  if(o) o.value=JSON.stringify(ds||{},null,2);
}
function taqDienVideo(ds){
  ds=ds||{};
  document.querySelectorAll('[data-taq-video]').forEach(inp=>{
    const ma=inp.dataset.taqVideo;
    let v=ds[ma];
    if(!Array.isArray(v)) v=(v&&typeof v==='object')?[v.video||v.tiktok]:[];
    inp.value=(v||[]).filter(Boolean).join('\\n');
  });
  document.querySelectorAll('[data-taq-kho]').forEach(ta=>{
    const v=ds[ta.dataset.taqKho];
    ta.value=Array.isArray(v)?v.filter(Boolean).join('\\n'):'';
  });
  taqDemKho();
  taqJsonHien(ds);
}
function taqNenTang(url){
  const u=String(url||'').trim();
  if(/youtube\.com\/playlist\?[^#]*[?&]list=[\w-]+/i.test(u)
     || (/youtube\.com/i.test(u) && /[?&]list=[\w-]+/i.test(u) && !/[?&]v=/i.test(u))) return 'YouTube Playlist';
  if(/(?:youtube\.com\/(?:shorts\/|watch\?v=)|youtu\.be\/)[\w-]{6,}/i.test(u)) return 'YouTube';
  if(/tiktok\.com\/(?:@[^/]+\/)?video\/\d+/i.test(u)) return 'TikTok';
  if(/vimeo\.com\/(?:video\/)?\d+/i.test(u)) return 'Vimeo';
  if(/(?:dailymotion\.com\/video\/|dai\.ly\/)[\w]+/i.test(u)) return 'Dailymotion';
  if(/\.(mp3|m4a)(\?|#|$)/i.test(u)) return 'MP3';
  if(/\.(mp4|webm)(\?|#|$)/i.test(u)) return 'MP4';
  if(/vt\.tiktok\.com/i.test(u)) return 'short';
  return 'invalid';
}
function taqDemKho(){
  document.querySelectorAll('[data-taq-kho]').forEach(ta=>{
    const ds=ta.value.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);
    const dem={YouTube:0,'YouTube Playlist':0,TikTok:0,Vimeo:0,Dailymotion:0,MP4:0,MP3:0,short:0,invalid:0};
    ds.forEach(u=>{dem[taqNenTang(u)]++;});
    const hopLe=ds.length-dem.short-dem.invalid;
    const out=document.querySelector('[data-taq-kho-dem="'+ta.dataset.taqKho+'"]');
    if(!out) return;
    let html='<b class="ok">'+hopLe+' mục nguồn hợp lệ</b> · YouTube '+dem.YouTube+' (Playlist '+dem['YouTube Playlist']+')'
      +' · TikTok '+dem.TikTok+' · Vimeo '+dem.Vimeo+' · Dailymotion '+dem.Dailymotion
      +' · MP4 '+dem.MP4+' · MP3 '+dem.MP3;
    if(dem['YouTube Playlist']) html+='<br><b class="ok">📺 '+dem['YouTube Playlist']+' playlist YouTube — mỗi playlist phát nhiều bài trong 1 khung; còn '+(hopLe-dem['YouTube Playlist'])+' video đơn/liên kết khác.</b>';
    if(dem.short) html+='<br><b class="warn">⚠ '+dem.short+' link vt.tiktok.com rút gọn — cần /video/&lt;ID&gt;.</b>';
    if(dem.invalid) html+='<br><b class="warn">⚠ '+dem.invalid+' link không hợp lệ.</b>';
    out.innerHTML=html;
  });
}

async function taqTaiJson(){
  const tt=document.getElementById('taq-video-tt');
  if(tt) tt.textContent='Đang tải JSON…';
  try{
    let r=await fetch(TAQ_JSON_LOCAL+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) r=await fetch(TAQ_JSON_RAW+'?t='+Date.now(),{cache:'no-store'});
    if(!r.ok) throw new Error('HTTP '+r.status);
    const ds=await r.json();
    taqDienVideo(ds);
    if(tt) tt.innerHTML='<b class="ok">Đã tải '+Object.keys(ds).length+' món.</b>';
  }catch(e){
    if(tt) tt.innerHTML='<b class="warn">Chưa tải được JSON — điền tay rồi Lưu.</b>';
    taqJsonHien({});
  }
}
function taqBaoLuu(html){
  ['taq-video-tt','taq-kho-tt'].forEach(id=>{
    const e=document.getElementById(id);
    if(e) e.innerHTML=html;
  });
}
async function taqLuuVideo(){
  const ds={};
  document.querySelectorAll('[data-taq-video]').forEach(inp=>{
    const ma=inp.dataset.taqVideo;
    const max=parseInt(inp.dataset.taqMax,10)||0;
    const arr=inp.value.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);
    ds[ma]=max===0?arr:arr.slice(0,max);
  });
  document.querySelectorAll('[data-taq-kho]').forEach(ta=>{
    ds[ta.dataset.taqKho]=ta.value.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);
  });
  taqJsonHien(ds);
  if(!XG.token()){
    taqBaoLuu('<b class="warn">⚠️ Chưa có token GitHub (<code>hdttl_gh_token</code>) — bản nháp vẫn giữ trên máy, CHƯA đẩy lên GitHub.</b>');
    return;
  }
  taqBaoLuu('Đang lưu kho clip lên GitHub…');
  try{
    const blob=new Blob([JSON.stringify(ds,null,2)+'\\n'],{type:'application/json'});
    await kloPutGitHub(TAQ_JSON_PATH,blob,'Xưởng video: cập nhật taq-mon-video.json');
    taqJsonHien(ds);
    taqBaoLuu('<b class="ok">✅ Đã lưu kho clip lên GitHub ('+Object.keys(ds).length+' key).</b>');
  }catch(e){
    taqBaoLuu('<b class="warn">⚠️ '+(window.XG?XG.loi(e):(e.message||e))+' — bản nháp vẫn giữ, CHƯA đẩy lên GitHub.</b>');
  }
}

khoiTaoKloUp();
khoiTaoXtdUp();
khoiTaoLatUp();
if(document.readyState==='loading')
  document.addEventListener('DOMContentLoaded',khoiTaoXtdUp,{once:true});
taqTaiJson();
taqAlbumTai();
taqXtdTai();
taqLatTai();
taqDemKho();

document.addEventListener('DOMContentLoaded',khoiTaoKiemTra);
</script>

<div class="taq-wm" id="taqWmModal" hidden>
  <div class="taq-wm-hop">
    <div class="taq-wm-head"><b>🧽 Xoá vùng watermark</b> <span data-taq-wm-ten></span>
      <button type="button" class="taq-xtd-dong" onclick="taqWmDong()">✕ Đóng</button></div>
    <div class="taq-wm-note">Gõ <b>chữ watermark</b> (vd <b>lovecutes.com</b>) rồi bấm <b>🎯 Dò theo chữ</b> —
      máy tự khớp đúng nét chữ và khoanh vùng. Hoặc kéo tay một khung quanh chỗ có watermark. Bấm
      <b>Xoá vùng</b> để vá (vá theo mẫu + chép hạt, không để lại mảng nhoè), có thanh <b>%</b> báo tới lúc
      ảnh lên game. Ảnh ghi đè đúng tên cũ, giữ nguyên kích thước, không ghi manifest.</div>
    <div class="taq-wm-stage" data-taq-wm-stage>
      <img data-taq-wm-anh alt="">
      <canvas data-taq-wm-vung></canvas>
      <span class="taq-wm-badge" data-taq-wm-badge hidden>👁 bản vừa sửa — xem ngay tại đây</span>
    </div>
    <div class="taq-wm-chon">
      <button type="button" onclick="taqWmPreset('tl')">◤ trên-trái</button>
      <button type="button" onclick="taqWmPreset('tr')">◥ trên-phải</button>
      <button type="button" onclick="taqWmPreset('dl')">◣ dưới-trái</button>
      <button type="button" onclick="taqWmPreset('dr')">◢ dưới-phải</button>
      <button type="button" onclick="taqWmPreset('day')">▁ dải đáy</button>
      <button type="button" data-taq-wm-lup-nut onclick="taqWmLupBat()">🔎 Xem gần</button>
    </div>
    <div class="taq-wm-chu">
      <input data-taq-wm-chu placeholder="Chữ watermark (vd: lovecutes.com)" autocomplete="off" spellcheck="false" oninput="taqWmNhoChu()">
      <button type="button" onclick="taqWmDoChu()">🎯 Dò theo chữ</button>
    </div>
    <div class="taq-wm-nav">
      <button type="button" onclick="taqWmChuyenAnh(-1)">‹ ảnh trước</button>
      <span data-taq-wm-dem></span>
      <button type="button" onclick="taqWmChuyenAnh(1)">ảnh sau ›</button>
    </div>
    <div class="taq-wm-prog" data-taq-wm-prog hidden>
      <div class="taq-wm-prog-thanh"><i data-taq-wm-prog-thanh></i></div>
      <div class="taq-wm-prog-nhan"><span data-taq-wm-prog-nhan>Đang chuẩn bị…</span><b data-taq-wm-pc>0 %</b></div>
    </div>
    <div class="taq-wm-lup" data-taq-wm-lup hidden>
      <div class="taq-wm-lup-head">🔎 <b>Xem gần</b> — bấm một góc để nhảy tới đó, rồi kéo trong ô dưới cho khít chữ.</div>
      <div class="taq-wm-lup-chon">
        <button type="button" data-taq-wm-lup-goc="tl" class="chon" onclick="taqWmLupGoc('tl')">↖ trên-trái</button>
        <button type="button" data-taq-wm-lup-goc="tr" onclick="taqWmLupGoc('tr')">↗ trên-phải</button>
        <button type="button" data-taq-wm-lup-goc="dl" onclick="taqWmLupGoc('dl')">↙ dưới-trái</button>
        <button type="button" data-taq-wm-lup-goc="dr" onclick="taqWmLupGoc('dr')">↘ dưới-phải</button>
        <button type="button" data-taq-wm-lup-muc onclick="taqWmLupMuc()">🔎 6×</button>
      </div>
      <div class="taq-wm-lup-khung"><canvas data-taq-wm-lup-cv></canvas></div>
    </div>
    <div class="taq-wm-btns">
      <button type="button" class="taq-album-btn" data-taq-wm-xoa onclick="taqWmXoa()" disabled>Xoá vùng</button>
      <button type="button" class="taq-album-btn" onclick="taqWmBoCuoi()">↶ Bỏ khung cuối</button>
      <button type="button" class="taq-album-btn" onclick="taqWmBoChon()">Bỏ hết khung</button>
      <button type="button" class="taq-album-btn" data-taq-wm-hoantac onclick="taqWmHoanTac()" hidden>↩ Hoàn tác</button>
    </div>
    <div class="taq-wm-sosanh" data-taq-wm-sosanh hidden>
      <figure><figcaption>Trước</figcaption><img data-taq-wm-truoc alt=""></figure>
      <figure><figcaption>Sau <span data-taq-wm-sosanh-ten></span></figcaption><img data-taq-wm-sau alt=""></figure>
    </div>
    <div class="taq-wm-tt" data-taq-wm-tt hidden></div>
  </div>
</div>
</body></html>
"""


def build_va_ghi() -> str:
    """Dựng trang và ghi ra đĩa. Trả đường dẫn file."""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    html = "\n".join(line.rstrip() for line in build().splitlines()) + "\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    return OUT


if __name__ == "__main__":
    duong_dan = build_va_ghi()
    print(f"Đã dựng {duong_dan}")
    print(f"  {len(K.KHU)} khu · {sum(1 + len(k.get('npc', [])) for k in K.KHU)} ảnh · 25 slot video · {len(E.TAQ_MON)} món Gọi món")
