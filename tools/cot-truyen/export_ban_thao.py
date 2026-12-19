#!/usr/bin/env python3
"""Xuất bản thảo chương ra Markdown + HTML để người dùng đọc và duyệt.

Mỗi XUẤT THÂN là một nhánh truyện riêng, nên bản thảo được TÁCH THEO NHÁNH
(không nối 5 nhánh vào một file gây cảm giác "truyện khởi động lại").

Dùng:
    python3 tools/cot-truyen/export_ban_thao.py                  # xuất mọi chương, mọi nhánh
    python3 tools/cot-truyen/export_ban_thao.py 1                # chỉ Chương 1 (mọi nhánh)
    python3 tools/cot-truyen/export_ban_thao.py 1 --nhanh mon_phai   # chỉ nhánh môn phái

Kết quả (ví dụ Chương 1):
    docs/luu-tru/ban-thao/index.html       — mục lục: chương + từng nhánh
    docs/luu-tru/ban-thao/chuong1-mon-phai.html — đọc trên Safari
    docs/luu-tru/ban-thao/chuong1-mon-phai.md   — xem trên GitHub

Đoạn nào thuộc nhánh nào được xác định bằng CÁCH ĐI THEO LIÊN KẾT từ đoạn mở
đầu của nhánh (không dựa vào tiền tố mã đoạn).
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import so_do_nhanh as SDN  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CH_DIR = os.path.join(ROOT, "game", "chapters")
OUT_DIR = os.path.join(ROOT, "docs", "luu-tru", "ban-thao")
XUAT_THAN = os.path.join(ROOT, "game", "xuat_than.json")

HOI_TEN = {"Mở": "Hồi Mở", "Thân": "Hồi Thân", "Kết": "Hồi Kết"}


# ------------------------------------------------------------------ dữ liệu

def doc_nhom() -> list[dict]:
    """Danh sách nhánh chơi được (bỏ nhóm ẩn chưa mở)."""
    d = json.load(open(XUAT_THAN, encoding="utf-8"))
    return [n for n in d["nhom"] if not n.get("an")]


def slug(ma: str) -> str:
    return ma.replace("_", "-")


def doan_dau_cua(ch: dict, n: dict) -> str | None:
    """Đoạn mở đầu của một nhánh TRONG chương đang xét.

    Mỗi chương tự khai `doan_dau_theo_nhom` (chương 1 bắt đầu ở chợ, chương 2 ở
    Thái Nam Cốc). Trước đây hàm gọi chỉ đọc `doan_dau` của `xuat_than.json` —
    khoá đó chỉ đúng cho chương 1, nên toàn bộ 166 đoạn chương 2 bị báo "mồ côi"
    và không có bản thảo.
    """
    dau = (ch.get("doan_dau_theo_nhom") or {}).get(n["ma"])
    if dau:
        return dau
    # Dự phòng: `doan_dau` chỉ dùng được khi nó thật sự nằm trong chương này.
    cu = n.get("doan_dau")
    if cu and any(d["id"] == cu for d in ch["doan"]):
        return cu
    return None


def doan_theo_nhanh(ch: dict, doan_dau: str) -> list[dict]:
    """Các đoạn thuộc một nhánh: đi theo liên kết từ đoạn mở đầu.

    Giữ đúng thứ tự trong JSON để bản thảo đọc mạch lạc.
    """
    theo_id = {d["id"]: d for d in ch["doan"]}
    if doan_dau not in theo_id:
        return []
    tham = set()
    cho = [doan_dau]
    while cho:
        i = cho.pop()
        if i in tham or i not in theo_id:
            continue
        tham.add(i)
        for lc in theo_id[i].get("lua_chon", []):
            # Lựa chọn thường đi tới `den`; lựa chọn vào trận đánh KHÔNG có `den`
            # mà rẽ theo kết quả trận (`tran_dau.thang` / `tran_dau.thua`). Bỏ sót
            # vế này thì 4 đoạn kết trận của chương 2 bị coi là mồ côi.
            if lc.get("den"):
                cho.append(lc["den"])
            for khoa in ("thang", "thua"):
                if (lc.get("tran_dau") or {}).get(khoa):
                    cho.append(lc["tran_dau"][khoa])
    return [d for d in ch["doan"] if d["id"] in tham]


def doan_mo_coi(ch: dict, nhom: list[dict]) -> list[dict]:
    """Đoạn không thuộc nhánh nào (liên kết đứt / rác) — để cảnh báo."""
    thuoc = set()
    for n in nhom:
        dau = doan_dau_cua(ch, n)
        if dau:
            thuoc |= {d["id"] for d in doan_theo_nhanh(ch, dau)}
    return [d for d in ch["doan"] if d["id"] not in thuoc]


# ------------------------------------------------------------------ kết xuất

# Chỗ trống động do engine điền lúc chơi (`_dien_loi_ke` trong engine.py). Bản
# thảo là để đọc và duyệt, không có lượt chơi nào — hiện thẳng mã thô thì người
# đọc thấy `{canh_gioi}` giữa câu. Thay bằng nhãn nói rõ đây là chỗ động.
CHO_TRONG = {
    "{canh_gioi}": "*[cảnh giới của người chơi]*",
    "{hon_nguoi}": "*[khoảng cách cảnh giới]*",
    "{loi_khuyen}": "*[lời khuyên theo tỉ lệ thắng]*",
}


def _dien_cho_trong(ke: str) -> str:
    for ma, chu in CHO_TRONG.items():
        ke = ke.replace(ma, chu)
    return ke


def _ke_html(ke: str) -> str:
    ke = _dien_cho_trong(ke)

    def _p(p: str) -> str:
        e = html.escape(p)
        # *…* → nội tâm in nghiêng
        e = re.sub(r"\*([^*]+)\*", r"<em class='noi-tam'>\1</em>", e)
        return f"<p>{e}</p>"

    return "".join(_p(p) for p in ke.split("\n\n") if p.strip())


def _hieu_ung_txt(hu: dict) -> str:
    if not hu:
        return ""
    phan = []
    tien = hu.get("bac", hu.get("linh_thach"))
    if tien:
        phan.append(f"bạc {tien:+d}")
    if hu.get("tu_vi"):
        phan.append(f"tu vi {hu['tu_vi']:+d}")
    if hu.get("sinh_luc"):
        phan.append(f"sinh lực {hu['sinh_luc']:+d}")
    if hu.get("than_niem"):
        phan.append(f"thần niệm {hu['than_niem']:+d}")
    if hu.get("co_su_kien"):
        phan.append("mở cờ: " + ", ".join(hu["co_su_kien"]))
    if hu.get("npc"):
        phan.append("NPC: " + ", ".join(f"{k} ({v})" for k, v in hu["npc"].items()))
    if hu.get("them_vat"):
        phan.append("nhận: " + ", ".join(v["ten"] for v in hu["them_vat"]))
    if hu.get("ky_nang"):
        phan.append("học: " + ", ".join(hu["ky_nang"]))
    return "; ".join(phan)


def phan_tich_nhanh(ch: dict, doan: list[dict], doan_dau: str | None):
    """Phát hiện điểm rẽ nhánh đầu tiên + nhãn đường cho từng đoạn.

    Trả về (danh_sách_đoạn, nhãn_đường, dòng_sơ_đồ). Không rẽ nhánh → (doan, {}, None).
    Đoạn đi được từ ≥2 nhánh (hội tụ) coi là dùng chung, không gắn nhãn.
    """
    if not doan_dau:
        return doan, {}, None
    theo = {d["id"]: d for d in ch["doan"]}
    trong = {d["id"] for d in doan}
    if doan_dau not in theo:
        return doan, {}, None

    duong = [doan_dau]
    cur = doan_dau
    while True:
        lcs = [j for j in SDN.dich_cua(theo, cur) if j in trong]
        if len(lcs) != 1:
            break
        cur = lcs[0]
        duong.append(cur)
    lcs_re = [j for j in SDN.dich_cua(theo, cur) if j in trong]
    if len(lcs_re) < 2:
        return doan, {}, None

    def reach(start):
        tham, cho = set(), [start]
        while cho:
            i = cho.pop()
            if i in tham or i not in trong:
                continue
            tham.add(i)
            cho.extend(SDN.dich_cua(theo, i))
        return tham

    tap = [reach(j) for j in lcs_re]
    nhanh: dict[str, int | None] = {}
    for idx, r in enumerate(tap):
        for i in r:
            nhanh[i] = None if i in nhanh else idx

    def lay(ids):
        return [d for d in doan if d["id"] in ids]

    def cha_trong(tap_ids):
        ch = {}
        for d in doan:
            if d["id"] not in tap_ids:
                continue
            for j in SDN.dich_cua(theo, d["id"]):
                if j in tap_ids:
                    ch.setdefault(j, set()).add(d["id"])
        return ch

    def gom_song_song(ids):
        """Nối các đoạn liền nhau có CÙNG tập cha bằng ' / ' (lựa chọn song song)."""
        ch = cha_trong(set(ids))
        ra, i = [], 0
        while i < len(ids):
            nhom = [ids[i]]
            j = i + 1
            while (j < len(ids) and ch.get(ids[j]) and ch.get(ids[j]) == ch.get(ids[i])
                   and ch.get(ids[i])):
                nhom.append(ids[j]); j += 1
            ra.append(" / ".join(nhom))
            i = j
        return " · ".join(ra)

    dau = set(duong)
    sap_xep = lay(dau)
    for idx in range(len(tap)):
        sap_xep += lay({i for i, v in nhanh.items() if v == idx})
    sap_xep += lay({i for i, v in nhanh.items() if v is None} - dau)

    nhan = {i: v for i, v in nhanh.items() if v is not None}

    sd = ["  ".join(duong) + f"   ← rẽ {len(tap)} hướng"]
    for idx, j in enumerate(lcs_re):
        ma = chr(0x2460 + idx)
        nhanh_ids = [d["id"] for d in doan if nhanh.get(d["id"]) == idx]
        goc = "└─" if idx == len(tap) - 1 else "├─"
        sd.append(f"  {goc} {ma} {SDN.nhan_cua_canh(theo[cur], j)}")
        if nhanh_ids:
            sd.append(f"  │     " + gom_song_song(nhanh_ids))
        else:
            sd.append(f"  │     (đi thẳng tới hội tụ)")
    chung = [d["id"] for d in doan
             if nhanh.get(d["id"]) is None and d["id"] not in dau]
    if chung:
        sd.append("  ↓")
        sd.append("  Hội tụ → " + " · ".join(chung[:4] + (["…"] if len(chung) > 4 else []))
                  + "   (mọi đường dùng chung)")
    return sap_xep, nhan, sd


def xuat_md(ch: dict, doan: list[dict], ten_nhanh: str | None = None,
            doan_dau: str | None = None) -> str:
    L = [f"# Chương {ch['chuong']} — {ch['ten']}"]
    if ten_nhanh:
        L.append(f"## Nhánh: {ten_nhanh}")
    L.append("")
    if ch.get("tom_tat"):
        L.append(f"> **Tóm tắt:** {ch['tom_tat']}")
        L.append("")
    L.append(f"*Nhánh này gồm {len(doan)} đoạn.*")
    L.append("")

    doan, nhan, so_do = phan_tich_nhanh(ch, doan, doan_dau)
    so_chu = SDN.so_do_chu(SDN.tai_du_lieu(ch, doan_dau)) if doan_dau else []
    if so_chu:
        L.append("**Sơ đồ nhánh** — toàn cảnh mọi điểm rẽ và mọi chỗ hội tụ.")
        L.append("")
        L.extend(so_chu)
        L.append("> Bản HTML có sơ đồ **bấm được**: chọn từng bước như đang chơi, "
                 "thấy đường tô đỏ và cờ nhận được — `chuong{}-{}.html`."
                 .format(ch["chuong"], slug(ten_nhanh or "")))
        L.append("")

    L.append("---")
    L.append("")

    da_in_hoi = set()
    for d in doan:
        if d.get("hoi") not in da_in_hoi:
            da_in_hoi.add(d.get("hoi"))
            L.append(f"## {HOI_TEN.get(d.get('hoi'), d.get('hoi') or '')}")
            L.append("")
        nhan_d = f" · **[ĐƯỜNG {chr(0x2460 + nhan[d['id']])}]**" if d["id"] in nhan else ""
        L.append(f"### Đoạn `{d['id']}` — {d.get('boi_canh', '')}{nhan_d}")
        L.append("")
        if d.get("hinh_anh"):
            L.append(f"*Ảnh:* `{', '.join(d['hinh_anh'].get('tags', []))}`")
            L.append("")
        if d.get("video"):
            L.append(f"*Video:* `{d['video'].get('mau', '')}`")
            L.append("")
        for p in _dien_cho_trong(d.get("ke") or "").split("\n\n"):
            if p.strip():
                L.append(p.strip())
                L.append("")
        lcs = d.get("lua_chon", [])
        if lcs:
            L.append("**Lựa chọn:**")
            L.append("")
            for lc in lcs:
                dong = f"- {lc['chu']}  \n  → `{lc['den']}`"
                if lc.get("dieu_kien"):
                    dong += f" *(điều kiện: {json.dumps(lc['dieu_kien'], ensure_ascii=False)})*"
                if lc.get("ly_do_khoa"):
                    dong += f" — *khoá: {lc['ly_do_khoa']}*"
                hu = _hieu_ung_txt(lc.get("hieu_ung"))
                if hu:
                    dong += f"  \n  ✦ {hu}"
                L.append(dong)
            L.append("")
        if d.get("ket_thuc"):
            L.append("**— Hết chương —**")
            L.append("")
        L.append("---")
        L.append("")
    return "\n".join(L)


CSS = """
:root{--ink:#1b1915;--ink-soft:#3a342b;--ink-faint:#6d6454;--seal:#a8352a;--edge:rgba(40,34,26,.15)}
*{box-sizing:border-box}
body{margin:0;background:#e7dcc4;color:var(--ink);
  font-family:"Noto Serif","Times New Roman",serif;font-size:17px;line-height:1.75}
.wrap{max-width:720px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:27px;margin:0 0 6px;line-height:1.25}
h2{font-size:19px;margin:38px 0 14px;padding-bottom:7px;border-bottom:2px solid var(--seal);
  color:var(--seal);letter-spacing:.5px}
h3{font-size:16px;margin:26px 0 8px;color:var(--ink-soft)}
.tom{background:rgba(255,253,246,.75);border-left:4px solid var(--seal);padding:12px 16px;
  border-radius:8px;font-size:15px;color:var(--ink-soft);margin:16px 0}
.meta{font-size:13px;color:var(--ink-faint);letter-spacing:.5px;margin-bottom:22px}
.id{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;color:var(--ink-faint);
  background:rgba(255,253,246,.6);padding:2px 7px;border-radius:5px}
.tags{font-size:12.5px;color:var(--ink-faint);margin:4px 0 12px}
p{margin:0 0 15px;text-align:justify}
.choice{margin:18px 0 0;padding:14px 16px;background:rgba(255,253,246,.72);
  border:1px solid var(--edge);border-radius:10px}
.choice h4{margin:0 0 10px;font-size:13px;letter-spacing:1.5px;color:var(--seal);
  text-transform:uppercase}
.choice ol{margin:0;padding-left:22px}
.choice li{margin-bottom:11px;line-height:1.55}
.to{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;color:var(--ink-faint)}
.hu{font-size:13.5px;color:var(--seal);margin-top:3px}
.khoa{font-size:13px;color:#8a7d63;font-style:italic}
.noi-tam{font-style:italic;color:#5b5443}
.het{text-align:center;color:var(--seal);letter-spacing:4px;margin:30px 0;font-size:15px}
hr{border:0;border-top:1px dashed var(--edge);margin:30px 0}
a{color:var(--seal)}
.back{display:inline-block;margin-bottom:20px;font-size:14px}

/* Nút nổi: bản thảo dài 22-34 màn hình iPad, phải có đường về nhanh. */
.nav-noi{position:fixed;right:14px;bottom:calc(14px + env(safe-area-inset-bottom,0px));
  z-index:50;display:flex;flex-direction:column;gap:9px;
  opacity:0;visibility:hidden;transform:translateY(8px);
  transition:opacity .22s ease,transform .22s ease,visibility .22s}
.nav-noi.hien{opacity:1;visibility:visible;transform:none}
.nav-noi a{width:46px;height:46px;border-radius:50%;display:flex;align-items:center;
  justify-content:center;text-decoration:none;font-size:19px;line-height:1;
  color:var(--seal);background:rgba(255,253,246,.94);
  border:1px solid rgba(168,53,42,.34);box-shadow:0 2px 10px rgba(40,34,26,.18);
  -webkit-tap-highlight-color:transparent}
.nav-noi a:active{background:rgba(168,53,42,.14)}
.nav-noi a .chu{font-size:9px;letter-spacing:.3px;font-weight:600}
.nav-noi .len{flex-direction:column;gap:1px;font-size:16px}
@media (prefers-reduced-motion:reduce){.nav-noi{transition:none}}
/* Chừa chỗ cho hai nút nổi ở cuối trang, kể cả trên iPhone hẹp. */
.wrap{padding-bottom:calc(140px + env(safe-area-inset-bottom,0px))}
""" + SDN.CSS_SD


NAV_NOI = """
<div class="nav-noi" id="nav-noi">
  <a class="len" href="#top" id="nav-len" aria-label="Về đầu trang">↑<span class="chu">đầu</span></a>
  <a href="index.html" aria-label="Về mục lục bản thảo">☰<span class="chu">mục lục</span></a>
</div>
<script>
(function(){
  var hop = document.getElementById('nav-noi');
  var nut = document.getElementById('nav-len');
  function cap(){
    hop.classList.toggle('hien', window.scrollY > 600);
  }
  window.addEventListener('scroll', cap, {passive: true});
  nut.addEventListener('click', function(e){
    e.preventDefault();
    var muot = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({top: 0, behavior: muot ? 'smooth' : 'auto'});
  });
  cap();
})();
</script>
"""


def xuat_html(ch: dict, doan: list[dict], ten_nhanh: str | None = None,
              doan_dau: str | None = None) -> str:
    H = ["<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'>",
         "<meta name='viewport' content='width=device-width,initial-scale=1'>",
         f"<title>Bản thảo Chương {ch['chuong']}"
         + (f" — {html.escape(ten_nhanh)}" if ten_nhanh else "") + "</title>",
         "<link href='https://fonts.googleapis.com/css2?family=Noto+Serif:ital,wght@0,400;0,600;1,400&display=swap' rel='stylesheet'>",
         f"<style>{CSS}</style></head><body><div class='wrap'>",
         "<a class='back' href='index.html'>← Mục lục bản thảo</a>",
         f"<h1>Chương {ch['chuong']} — {html.escape(ch['ten'])}</h1>"]
    if ten_nhanh:
        H.append(f"<div class='tom'><b>Nhánh:</b> {html.escape(ten_nhanh)}</div>")
    elif ch.get("tom_tat"):
        H.append(f"<div class='tom'><b>Tóm tắt:</b> {html.escape(ch['tom_tat'])}</div>")
    H.append(f"<div class='meta'>Nhánh này gồm {len(doan)} đoạn · bản thảo để duyệt</div>")

    doan, nhan, so_do = phan_tich_nhanh(ch, doan, doan_dau)
    if so_do:
        H.append(SDN.so_do_html(SDN.tai_du_lieu(ch, doan_dau), ten_nhanh or ""))

    da_in_hoi = set()
    for d in doan:
        if d.get("hoi") not in da_in_hoi:
            da_in_hoi.add(d.get("hoi"))
            H.append(f"<h2>{html.escape(HOI_TEN.get(d.get('hoi'), d.get('hoi') or ''))}</h2>")
        nhan_d = (f" <span style='color:#a8352a;font-size:13px'>· ĐƯỜNG "
                  f"{chr(0x2460 + nhan[d['id']])}</span>") if d["id"] in nhan else ""
        H.append(f"<section class='doan' id='doan-{d['id']}' data-id='{d['id']}'>")
        H.append(f"<h3>{html.escape(d.get('boi_canh', ''))}{nhan_d} "
                 f"<span class='id'>{d['id']}</span></h3>")
        tags = []
        if d.get("hinh_anh"):
            tags.append("Ảnh: " + ", ".join(d["hinh_anh"].get("tags", [])))
        if d.get("video"):
            tags.append("Video: " + d["video"].get("mau", ""))
        if tags:
            H.append(f"<div class='tags'>{html.escape(' · '.join(tags))}</div>")
        H.append(_ke_html(d.get("ke") or ""))

        lcs = d.get("lua_chon", [])
        if lcs:
            H.append("<div class='choice'><h4>Lựa chọn</h4><ol>")
            for lc in lcs:
                H.append(f"<li>{html.escape(lc['chu'])}<div class='to'>→ {lc['den']}</div>")
                if lc.get("dieu_kien"):
                    H.append(f"<div class='khoa'>điều kiện: {html.escape(json.dumps(lc['dieu_kien'], ensure_ascii=False))}"
                             + (f" — {html.escape(lc['ly_do_khoa'])}" if lc.get("ly_do_khoa") else "") + "</div>")
                hu = _hieu_ung_txt(lc.get("hieu_ung"))
                if hu:
                    H.append(f"<div class='hu'>✦ {html.escape(hu)}</div>")
                H.append("</li>")
            H.append("</ol></div>")
        if d.get("ket_thuc"):
            H.append("<div class='het'>— HẾT CHƯƠNG —</div>")
        H.append("</section>")
        H.append("<hr>")
    H.append(NAV_NOI)
    H.append("</div></body></html>")
    return "\n".join(H)


def xuat_index(chuongs: list[dict], nhom: list[dict]) -> str:
    H = ["<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'>",
         "<meta name='viewport' content='width=device-width,initial-scale=1'>",
         "<title>Bản thảo — Hồng Đức Tu Tiên Lộ</title>",
         "<link href='https://fonts.googleapis.com/css2?family=Noto+Serif:wght@400;600&display=swap' rel='stylesheet'>",
         f"<style>{CSS}</style></head><body><div class='wrap'>",
         "<h1>Bản thảo — Hồng Đức Tu Tiên Lộ</h1>",
         "<div class='meta'>Lưu trữ · bản thảo để duyệt, không phải bản phát hành. Mỗi xuất thân là một nhánh truyện riêng.</div>",
         "<p class='khoa' style='margin-bottom:22px'><a href='../../index.html'>← Về trang chủ</a> · <a href='../../game/index.html'>🎮 Chơi game</a></p>"]
    for ch in chuongs:
        H.append(f"<h2>Chương {ch['chuong']} — {html.escape(ch['ten'])}</h2>")
        for n in nhom:
            dau = doan_dau_cua(ch, n)
            if not dau:
                continue
            doan = doan_theo_nhanh(ch, dau)
            if not doan:
                continue
            s = slug(n["ma"])
            H.append(f"<div class='choice'><h4>{html.escape(n['ten'])}</h4>"
                     f"<div class='to'>{len(doan)} đoạn</div>"
                     f"<p style='margin:10px 0 0'>"
                     f"<a href='chuong{ch['chuong']}-{s}.html'>Đọc bản thảo →</a> "
                     f"· <a href='chuong{ch['chuong']}-{s}.md'>Markdown</a></p></div>")
    H.append("</div></body></html>")
    return "\n".join(H)


# ------------------------------------------------------------------ điều khiển

def main():
    ap = argparse.ArgumentParser(description="Xuất bản thảo theo nhánh")
    ap.add_argument("chuong", nargs="*", help="số chương (bỏ trống = mọi chương)")
    ap.add_argument("--nhanh", help="chỉ xuất một nhánh (mã: tan_tu, mon_phai)")
    args = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    nhom = doc_nhom()
    if args.nhanh:
        nhom = [n for n in nhom if n["ma"] == args.nhanh]
        if not nhom:
            raise SystemExit(f"Không có nhánh '{args.nhanh}'. Chọn: "
                             + ", ".join(n["ma"] for n in doc_nhom()))

    files = sorted(f for f in os.listdir(CH_DIR)
                   if f.startswith("chuong") and f.endswith(".json"))
    chuongs = []
    for f in files:
        so = f.replace("chuong", "").replace(".json", "")
        if args.chuong and so not in args.chuong:
            continue
        ch = json.load(open(os.path.join(CH_DIR, f), encoding="utf-8"))
        chuongs.append(ch)
        for n in nhom:
            dau = doan_dau_cua(ch, n)
            if not dau:
                print(f"  ⚠ Chương {ch['chuong']}: nhánh '{n['ten']}' không khai "
                      f"điểm mở đầu — bỏ qua")
                continue
            doan = doan_theo_nhanh(ch, dau)
            if not doan:
                continue
            s = slug(n["ma"])
            md = xuat_md(ch, doan, n["ten"], dau)
            open(os.path.join(OUT_DIR, f"chuong{ch['chuong']}-{s}.md"), "w",
                 encoding="utf-8").write(md)
            open(os.path.join(OUT_DIR, f"chuong{ch['chuong']}-{s}.html"), "w",
                 encoding="utf-8").write(xuat_html(ch, doan, n["ten"], dau))
            print(f"Chương {ch['chuong']} · nhánh {n['ten']}: {len(doan)} đoạn "
                  f"→ chuong{ch['chuong']}-{s}.md / .html")
        mo_coi = doan_mo_coi(ch, doc_nhom())
        if mo_coi:
            print(f"  ⚠ {len(mo_coi)} đoạn không thuộc nhánh nào: "
                  + ", ".join(d["id"] for d in mo_coi))

    if chuongs and not args.nhanh:
        open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(
            xuat_index(chuongs, doc_nhom()))
        print("Mục lục → " + os.path.relpath(os.path.join(OUT_DIR, "index.html"), ROOT))


if __name__ == "__main__":
    main()
