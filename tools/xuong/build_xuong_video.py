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
      <div class="taq-xtd-tabs">
        <button type="button" class="taq-xtd-tab dang" data-taq-tab="xtd" data-taq-ma="{H.escape(key)}"
                onclick="taqTabChuyen(this)">📜 Xuân Thu Đồ <span data-taq-tab-dem-xtd>(0)</span></button>
        <button type="button" class="taq-xtd-tab" data-taq-tab="lat" data-taq-ma="{H.escape(key)}"
                onclick="taqTabChuyen(this)">🎬 Lưu Ảnh Thạch <span data-taq-tab-dem-lat>(0)</span></button>
      </div>
      <div class="taq-xtd-note">Tranh gốc <b>Xuân Thu Đồ</b> riêng của tiểu nhị này — <b>không</b> tách nền,
        giữ nguyên bối cảnh &amp; tỉ lệ gốc. Lưu ở <code>docs/assets/klo/xuan-thu-do/</code>.
        Ảnh giữ nguyên byte gốc — không nén, không đổi kích thước, không sửa điểm ảnh.</div>
      <div class="taq-ty-le" data-taq-xtd-tyle>📐 Tỷ lệ đẹp: <b>2:3</b> (1024×1536) hoặc <b>3:4</b> (1080×1440 / 1350×1800) · giữ nguyên ảnh gốc</div>
      <label class="taq-xtd-up" for="taqXtdUp_{_id_taq(key)}">📜 Úp tranh (.png / .jpg / .webp)
        <input type="file" id="taqXtdUp_{_id_taq(key)}" multiple
               accept="image/*,.png,.jpg,.jpeg,.webp" data-taq-xtd-input></label>
      <div class="taq-xtd-thumbs" data-taq-xtd-thumbs></div>
      <div class="taq-xtd-tt" data-taq-xtd-tt hidden></div>
    </div>"""


def _id_taq(key: str) -> str:
    """id HTML an toàn từ khoá tiểu nhị (chỉ chữ/số/gạch dưới)."""
    return "".join(c if c.isalnum() else "_" for c in key)


def _taq_lat_html(key: str) -> str:
    return f"""
    <div class="taq-xtd taq-lat" data-taq-lat="{H.escape(key)}" hidden>
      <div class="taq-xtd-head"><b data-taq-lat-ten>—</b> <span data-taq-lat-dem>0 clip</span>
        <button type="button" class="taq-xtd-dong" data-taq-lat-ma="{H.escape(key)}"
                onclick="taqLatAn(this.dataset.taqLatMa)">✕ Đóng</button></div>
      <div class="taq-xtd-tabs">
        <button type="button" class="taq-xtd-tab dang" data-taq-tab="lat" data-taq-ma="{H.escape(key)}"
                onclick="taqTabChuyen(this)">🎬 Lưu Ảnh Thạch <span data-taq-tab-dem-lat>(0)</span></button>
        <button type="button" class="taq-xtd-tab" data-taq-tab="xtd" data-taq-ma="{H.escape(key)}"
                onclick="taqTabChuyen(this)">📜 Xuân Thu Đồ <span data-taq-tab-dem-xtd>(0)</span></button>
      </div>
      <div class="taq-xtd-note"><b>Lưu Ảnh Thạch</b> — album video riêng của tiểu nhị này, bán trong game
        với giá <b>20 LT</b> (mở 1 lần, xem lại 0 LT). Video đưa lên <b>nguyên byte</b>, không nén lại:
        <code>docs/assets/klo/luu-anh-thach/</code>. Clip nặng quá 100 MB thì dán URL trực tiếp.</div>
      <div class="taq-ty-le" data-taq-lat-tyle>📐 Tỷ lệ đẹp: <b>9:16</b> (720×1280 / 1080×1920) hoặc <b>2:3</b> · .mp4 H.264 &lt; 25 MB/clip (nặng hơn dán URL)</div>
      <label class="taq-xtd-up" for="taqLatUp_{_id_taq(key)}">🎬 Úp video (.mp4 / .mov / .webm)
        <input type="file" id="taqLatUp_{_id_taq(key)}" multiple
               accept="video/*,video/mp4,video/quicktime,video/webm,.mp4,.mov,.webm"
               data-taq-lat-input></label>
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
  tự tách nền AI và căn <b>3:4 giữ độ phân giải gốc</b> (tối đa 1600×2133), ghi đè PNG đích.
  Danh sách video từng món lưu ở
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
.taq-xtd-up{position:relative;display:inline-flex;align-items:center;gap:5px;border:1px dashed #7c4a1a;background:rgba(60,26,8,.5);color:#ffd98a;border-radius:8px;padding:6px 10px;min-height:36px;font-size:11px;font-weight:600;cursor:pointer;margin-bottom:6px}
/* KHÔNG dùng display:none: iOS Safari coi input không được hiển thị là không bấm được
   nên chạm vào <label> sẽ KHÔNG mở Thư viện Ảnh/Video. Ẩn bằng kỹ thuật visually-hidden. */
.taq-xtd-up input{position:absolute;left:0;top:0;width:1px;height:1px;opacity:0;overflow:hidden;border:0;padding:0;margin:0}
.taq-xtd-tabs{display:flex;gap:6px;margin:-1px 0 7px}
.taq-xtd-tab{flex:1;min-height:36px;display:inline-flex;align-items:center;justify-content:center;gap:4px;
  font-size:11px;font-weight:700;line-height:1.2;color:#f0dcc0;background:rgba(40,22,34,.9);
  border:1px solid #4a2f43;border-radius:9px;padding:6px 7px;cursor:pointer;text-align:center}
.taq-xtd-tab:active{background:#2a1826}
.taq-xtd-tab.dang{color:#1a0d14;background:linear-gradient(180deg,#ffd98a,#e0a94a);border-color:#ffe3a6}
.taq-ty-le{display:block;font-size:10px;line-height:1.5;
  color:#ffe6a8;background:rgba(70,52,10,.42);border:1px solid #6b5320;border-left:3px solid #d8a63c;
  border-radius:7px;padding:5px 7px;margin:0 0 6px}
.taq-ty-le b{color:#fff2c4}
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
    return await XG.api('/repos/'+XG.REPO+'/contents/'+duong,{method:'PUT',body:body});
  }catch(e){
    if(e.status!==409) throw e;
    const cu=await XG.api('/repos/'+XG.REPO+'/contents/'+duong+'?ref=main');
    if(cu && cu.sha) body.sha=cu.sha;
    return await XG.api('/repos/'+XG.REPO+'/contents/'+duong,{method:'PUT',body:body});
  }
}
// SHA commit vừa tạo (Contents API trả về) — dùng để bám đúng run Actions của commit đó.
function taqShaCommit(r){
  return (r && r.commit && r.commit.sha) || '';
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
    const put=await kloPutGitHub((guiInbox?'':'docs/assets/klo/')+dich, blob, 'Xưởng video: '+dich, p=>{
      if(pid) XGProg.capNhat(pid,'dang',p);
    });
    const shaMoi=taqShaCommit(put);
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
        XGProg.theoDoiWorkflow({workflow:'tach-nen-taq.yml', label:'Bot tách nền', sha:shaMoi,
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
    TAQ_ANH=taqAlbumChuan(await taqDocManifest(TAQ_ANH_PATH,[TAQ_ANH_LOCAL,TAQ_ANH_RAW]));
  }catch(err){ /* giữ bản nhúng trong trang */ }
  taqAlbumHienTatCa();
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
    TAQ_XTD=taqXtdChuan(await taqDocManifest(TAQ_XTD_PATH,[TAQ_XTD_JSON,KLO_RAW+TAQ_XTD_PATH]));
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
  taqTabCapNhat(hop, TAQ_XTD_DANG, 'xtd');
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
  try{
    for(let i=0;i<files.length;i++){
      const f=files[i];
      const ext='.'+kloDuoiAnh(f);
      if(ext==='.') throw new Error('Chỉ nhận ảnh .png, .jpg, .jpeg hoặc .webp.');
      if(f.size>20*1024*1024) throw new Error('Tranh quá lớn (>20 MB).');
      const blob=f;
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
    taqXtdTt('<span class="ok">✅ Đã úp xong '+daUp+'/'+files.length+' tranh Xuân Thu Đồ (nguyên byte gốc).');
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
// Đọc tệp JSON thẳng từ GitHub Contents API (Accept raw) — đúng `main`, KHÔNG dính
// cache GitHub Pages (xoá/úp xong tải lại trang là thấy số lượng thật ngay).
async function taqDocJsonGithub(duong){
  if(!(window.XG && XG.token())) return null;
  const txt=await XG.api('/repos/'+XG.REPO+'/contents/'+duong+'?ref=main',
    {accept:'application/vnd.github.raw+json', raw:true});
  return JSON.parse(txt);
}
async function taqDocManifest(duong, dsDuong){
  if(window.XG && XG.token()){
    try{
      const d=await taqDocJsonGithub(duong);
      if(d && typeof d==='object') return d;
    }catch(e){ /* API lỗi/không quyền -> rơi xuống đọc qua Pages */ }
  }
  let r=null;
  for(const u of (dsDuong||[])){
    r=await fetch(u+(u.indexOf('?')>=0?'':'?t='+Date.now()),{cache:'no-store'});
    if(r.ok) break;
  }
  if(!r || !r.ok) throw new Error('HTTP '+(r?r.status:'?'));
  return await r.json();
}
const TAQ_GHI_CHU_PAGES='Đã xoá trên GitHub — nếu mở game hãy chờ Pages cập nhật ~30–90 giây.';
// Gộp cả loạt xoá + ghi lại manifest vào ĐÚNG 1 commit (Git Data API): xoá 50–100 tranh
// mất vài giây và chỉ tạo 1 lượt build Pages, thay vì mỗi tệp 1 commit.
async function xgGitXoaNhieu(dsXoa, tapTin, msg){
  let cuoi=null;
  for(let lan=0;lan<2;lan++){
    try{
      const ref=await XG.api('/repos/'+XG.REPO+'/git/ref/heads/main');
      const baseSha=(ref && ref.object && ref.object.sha) || '';
      if(!baseSha) throw new Error('Không đọc được ref heads/main.');
      const base=await XG.api('/repos/'+XG.REPO+'/git/commits/'+baseSha);
      const cayDs=(dsXoa||[]).map(p=>({path:p,mode:'100644',type:'blob',sha:null}));
      for(const t of (tapTin||[])){
        const blob=await XG.api('/repos/'+XG.REPO+'/git/blobs',
          {method:'POST',body:{content:t.content,encoding:'utf-8'}});
        if(!blob || !blob.sha) throw new Error('Không tạo được blob cho '+t.path);
        cayDs.push({path:t.path,mode:'100644',type:'blob',sha:blob.sha});
      }
      const cay=await XG.api('/repos/'+XG.REPO+'/git/trees',
        {method:'POST',body:{base_tree:base.tree.sha,tree:cayDs}});
      const cm=await XG.api('/repos/'+XG.REPO+'/git/commits',
        {method:'POST',body:{message:msg,tree:cay.sha,parents:[baseSha]}});
      await XG.api('/repos/'+XG.REPO+'/git/refs/heads/main',
        {method:'PATCH',body:{sha:cm.sha,force:false}});
      return cm.sha;
    }catch(e){
      cuoi=e;
      const st=e && e.status;
      if((st===409 || st===422) && lan===0) continue; // nhánh vừa đổi -> thử lại 1 lần
      throw e;
    }
  }
  throw cuoi || new Error('Không xoá được.');
}
// Danh sách tệp THẬT trong 1 thư mục GitHub (null nếu không đọc được).
async function taqThuMucGithub(duong){
  try{
    const r=await XG.api('/repos/'+XG.REPO+'/contents/'+String(duong).replace(/\/$/,'')+'?ref=main');
    if(!Array.isArray(r)) return null;
    return r.filter(f=>f && f.type==='file' && f.name);
  }catch(e){
    if(e && e.status===404) return [];
    return null;
  }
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
  let daXoa=0, daDongBo=0, loi=[], ids=[], gopMotCommit=false;
  if(window.XGProg){
    XGProg.batDau('Đang xoá '+dsXoa.length+' tranh Xuân Thu Đồ…',dsXoa.length);
    ids=dsXoa.map(t=>XGProg.them(t));
  }
  try{
    // Đường nhanh: gộp cả loạt vào 1 commit (xoá tranh + ghi manifest) qua Git Data API.
    try{
      taqXtdTt('<span class="muted">⏳ Đang gộp '+dsXoa.length+' tranh vào 1 commit…</span>');
      const thuMuc=await taqThuMucGithub(TAQ_XTD_DIR);
      if(thuMuc===null) throw new Error('Không đọc được thư mục xuan-thu-do/.');
      const co=new Set(thuMuc.map(f=>f.name));
      const con=taqXtdCua(ten).filter(t=>!s.has(t));
      const ban=Object.assign({},TAQ_XTD); ban[ten]=con;
      await xgGitXoaNhieu(dsXoa.map(a=>TAQ_XTD_DIR+a),
        [{path:TAQ_XTD_PATH,content:JSON.stringify(ban,null,1)+TAQ_NL}],
        'Xưởng video: xoá '+dsXoa.length+' tranh Xuân Thu Đồ — '+ten+' [skip tach-nen]');
      dsXoa.forEach((anh,i)=>{
        const conTren=co.has(anh);
        if(conTren) daXoa++; else daDongBo++;
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong',100,
          conTren?'':'(đã không còn trên GitHub — đã đồng bộ manifest)');
      });
      TAQ_XTD[ten]=con; s.clear(); gopMotCommit=true;
    }catch(eGop){
      // Không gộp được (quyền/lỗi lạ) -> xoá tuần tự như cũ, không mất việc của sếp.
      daXoa=0; daDongBo=0; loi=[];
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
    }
    taqXtdHien(TAQ_XTD_MA,ten);
    taqAlbumHienTatCa();
    if(!loi.length){
      const msg='✅ Đã xoá xong '+daXoa+'/'+dsXoa.length+' tranh Xuân Thu Đồ!'
        +(daDongBo?' Đã đồng bộ / gỡ '+daDongBo+' mục không còn trên GitHub.':'')
        +(gopMotCommit?' (gộp vào 1 commit duy nhất)':'');
      taqXtdTt('<span class="ok">'+taqAlbumEsc(msg)+'</span>'
        +'<br><span class="muted">'+taqAlbumEsc(TAQ_GHI_CHU_PAGES)+'</span>');
      alert(msg+TAQ_NL+TAQ_NL+TAQ_GHI_CHU_PAGES);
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
    TAQ_LAT=taqLatChuan(await taqDocManifest(TAQ_LAT_PATH,[TAQ_LAT_JSON,KLO_RAW+TAQ_LAT_PATH]));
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
function taqTabCapNhat(hop, ten, dang){
  if(!hop) return;
  const lat=(TAQ_LAT[ten] instanceof Array?TAQ_LAT[ten].length:0);
  const xtd=(TAQ_XTD[ten] instanceof Array?TAQ_XTD[ten].length:0);
  hop.querySelectorAll('[data-taq-tab]').forEach(b=>{
    b.dataset.taqTen=ten||'';
    b.classList.toggle('dang', b.dataset.taqTab===dang);
  });
  const elX=hop.querySelector('[data-taq-tab-dem-lat]');
  if(elX) elX.textContent='('+lat+')';
  const elY=hop.querySelector('[data-taq-tab-dem-xtd]');
  if(elY) elY.textContent='('+xtd+')';
}
function taqTabChuyen(btn){
  const ma=(btn&&btn.dataset.taqMa)||'';
  const loai=(btn&&btn.dataset.taqTab)||'';
  const ten=(btn&&btn.dataset.taqTen)||'';
  if(!ma || !ten) return;
  if(loai==='xtd'){
    if(TAQ_LAT_MA) taqLatAn(TAQ_LAT_MA);
    taqXtdHien(ma,ten);
  }else{
    if(TAQ_XTD_MA) taqXtdAn(TAQ_XTD_MA);
    taqLatHien(ma,ten);
  }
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
  taqTabCapNhat(hop, TAQ_LAT_DANG, 'lat');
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
  document.querySelectorAll('[data-taq-xtd]').forEach(hop=>{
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
  let max=taqAlbumSoLonNhat(ds), daUp=0, soAnhCan=0, shaCuoi='';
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
      }
      kloThanh(hop,Math.round(i/files.length*90));
      taqAlbumTt(ma,'<span class="muted">Đang up '+taqAlbumEsc(f.name)+' ('+(i+1)+'/'+files.length+')…</span>');
      if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',0);
      const put=await kloPutGitHub(duong,blob,'Xưởng video: album '+taqAlbumEsc(ma)+' — '+taqAlbumEsc(ten),p=>{
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'dang',p);
      });
      shaCuoi=taqShaCommit(put)||shaCuoi;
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
      if(window.XGProg) XGProg.theoDoiWorkflow({workflow:'tach-nen-taq.yml', label:'Bot tách nền', sha:shaCuoi,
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
  let gopMotCommit=false;
  try{
    // Đường nhanh: 1 commit duy nhất (xoá PNG game + gốc inbox + ghi manifest) qua Git Data API.
    try{
      taqAlbumTt(ma,'<span class="muted">⏳ Đang gộp '+dsXoa.length+' ảnh vào 1 commit…</span>');
      const thuMucAnh=await taqThuMucGithub('docs/assets/klo');
      const thuMucInbox=await taqThuMucGithub('xuong-inbox/taq-mon');
      if(thuMucAnh===null || thuMucInbox===null) throw new Error('Không đọc được thư mục trên GitHub.');
      const coAnh=new Set(thuMucAnh.map(f=>f.name));
      const duoiInbox=['.jpg','.jpeg','.webp','.png'];
      const xoaInbox=[];
      dsXoa.forEach(ten=>{
        const base=taqAlbumTenGoc(ten).toLowerCase();
        thuMucInbox.forEach(f=>{
          const n=String(f.name||'');
          if(n.slice(0,base.length).toLowerCase()!==base) return;
          if(duoiInbox.indexOf(n.slice(base.length).toLowerCase())<0) return;
          xoaInbox.push('xuong-inbox/taq-mon/'+n);
        });
      });
      const ban=JSON.parse(JSON.stringify(TAQ_ANH));
      dsXoa.forEach(ten=>{
        ban[ma]=(ban[ma]||[]).filter(x=>x!==ten);
        if(ban.meta) delete ban.meta[ten];
      });
      await xgGitXoaNhieu(dsXoa.map(t=>'docs/assets/klo/'+t).concat(xoaInbox),
        [{path:TAQ_ANH_PATH,content:JSON.stringify(ban,null,1)+TAQ_NL}],
        'Xưởng video: xoá '+dsXoa.length+' ảnh album '+ma+' [skip tach-nen]');
      dsXoa.forEach((ten,i)=>{
        const conTren=coAnh.has(ten);
        TAQ_ANH[ma]=(TAQ_ANH[ma]||[]).filter(x=>x!==ten);
        if(TAQ_ANH.meta) delete TAQ_ANH.meta[ten];
        s.delete(ten);
        if(conTren) daXoa++; else daDongBo++;
        if(ids[i] && window.XGProg) XGProg.capNhat(ids[i],'xong',100,
          conTren?'':'(đã không còn trên GitHub — đã đồng bộ manifest)');
      });
      gopMotCommit=true;
    }catch(eGop){
      // Không gộp được -> xoá tuần tự như cũ.
      daXoa=0; daDongBo=0; loi=[];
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
    }
    if(!loi.length){
      const msg='✅ Đã xoá vĩnh viễn '+daXoa+' ảnh (cả file game lẫn file gốc inbox) và cập nhật manifest!'
        +(daDongBo?' Đã đồng bộ / gỡ '+daDongBo+' mục không còn trên GitHub.':'')
        +(gopMotCommit?' (gộp vào 1 commit duy nhất)':'');
      taqAlbumTt(ma,'<span class="ok">'+taqAlbumEsc(msg)+'</span>'
        +'<br><span class="muted">'+taqAlbumEsc(TAQ_GHI_CHU_PAGES)+'</span>');
      alert(msg+TAQ_NL+TAQ_NL+TAQ_GHI_CHU_PAGES);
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
