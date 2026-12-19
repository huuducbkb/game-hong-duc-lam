"""Sinh trang sơ đồ cốt truyện Chương 2 — tai-lieu/nhap/so-do-chuong-2.html

Đọc thẳng từ game/chapters/chuong2.json nên trang không lệch với game.
Mỗi đoạn in nguyên văn; mọi lựa chọn, hiệu ứng, nhánh thua và nhánh ẩn đều
được ghi rõ. Trang sinh sẵn để đọc trên iPad/iPhone, không cần JavaScript.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NGUON = os.path.join(GOC, "game", "chapters", "chuong2.json")
RA = os.path.join(GOC, "tai-lieu", "nhap", "so-do-chuong-2.html")

sys.path.insert(0, GOC)
from game import engine as E  # noqa: E402


NHAN = {
    "c2_p01": "Rời Thất Huyền Môn sau tang lễ",
    "c2_p02": "Miếu cũ — Tuyết Cơ hiện ra, mở giao kèo",
    "c2_p02a": "Nhánh A — nhận giao kèo song tu",
    "c2_p02b": "Nhánh B — từ chối tạm thời",
    "c2_p03": "Cửa hẻm Thái Nam — gặp Hàn Lập",
    "c2_p03a": "Nhánh A — giữ khoảng cách an toàn",
    "c2_p03b": "Nhánh B — trao đổi quy củ chợ phiên",
    "c2_p04": "Quảng trường chợ phiên Thái Nam",
    "c2_p05": "Trà quán rìa tây — nghe ngóng tin tức",
    "c2_p06": "Sạp đồ cũ — Hàn Lập và mảnh ngọc giản",
    "c2_p06a": "Nhánh A — mua đứt trước Hàn Lập",
    "c2_p06b": "Nhánh B — nhường cơ duyên, lấy hộp gỗ",
    "c2_p07": "Hẻm đá — bị phục kích",
    "c2_p08a": "Nhánh A — đối công trực diện",
    "c2_p08b": "Nhánh B — dùng khói, đánh sườn",
    "c2_p09": "Rìa rừng — quan sát khe núi",
    "c2_p10": "Khe núi — vòng vây tà tu",
    "c2_p10a": "Nhánh phụ — hợp tác với Hàn Lập",
    "c2_p10b": "Nhánh ẩn — một mình phá vây (thắng)",
    "c2_p10b_thua": "Nhánh thua — rời khe núi",
    "c2_p11": "Khe núi — kết liễu kẻ cầm đầu",
    "c2_p12": "Động phủ tạm — song tu và tu luyện",
    "c2_p13": "Đỉnh đồi — chọn hướng kết",
    "c2_p14a": "Kết A — gia nhập tông môn",
    "c2_p14b": "Kết B — bám theo Hoàng Phong Cốc",
    "c2_p14c": "Kết C — ẩn thân tự tu",
}

NHANH = {
    "c2_p02a": ("Nhánh A", "re"),
    "c2_p02b": ("Nhánh B", "re"),
    "c2_p03a": ("Nhánh A", "re"),
    "c2_p03b": ("Nhánh B", "re"),
    "c2_p06a": ("Nhánh A", "re"),
    "c2_p06b": ("Nhánh B", "re"),
    "c2_p08a": ("Nhánh A", "re"),
    "c2_p08b": ("Nhánh B", "re"),
    "c2_p10a": ("Nhánh phụ", "phu"),
    "c2_p10b": ("Nhánh ẩn", "an"),
    "c2_p10b_thua": ("Nhánh thua", "thua"),
    "c2_p14a": ("Kết thúc", "ket"),
    "c2_p14b": ("Kết thúc", "ket"),
    "c2_p14c": ("Kết thúc", "ket"),
}

LOAI = {
    "cot_truyen": "Cốt truyện",
    "buon_ban": "Chợ phiên",
    "chien_dau": "Chiến đấu",
    "song_tu": "Song tu",
    "song_tu_va_tu_luyen": "Song tu + tu luyện",
    "ket_chuong": "Kết chương",
}


def doc() -> dict:
    with open(NGUON, encoding="utf-8") as f:
        return json.load(f)


def doan_van(chu: str) -> str:
    o = []
    for p in (chu or "").split("\n\n"):
        p = p.strip()
        if not p:
            continue
        an = html.escape(p)
        an = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", an)
        lop = ' class="he"' if an.startswith("👁") else ""
        o.append(f"<p{lop}>{an}</p>")
    return "\n".join(o)


def _vats(vs) -> str:
    phan = []
    for v in vs or []:
        if isinstance(v, dict):
            phan.append(f"+{v.get('so', 1)} {v.get('ten', '')}".strip())
        else:
            phan.append(str(v))
    return ", ".join(phan)


def hieu_ung(hu: dict | None, vao: bool = False) -> str:
    if not hu:
        return ""
    phan = []
    if hu.get("linh_thach"):
        phan.append(f"+{hu['linh_thach']} linh thạch")
    if hu.get("them_vat"):
        phan.append("nhận " + _vats(hu["them_vat"]))
    for sk in hu.get("co_su_kien") or []:
        phan.append(f"mở cờ <code>{html.escape(sk)}</code>")
    for sk in hu.get("su_kien") or []:
        phan.append(f"mở sự kiện <code>{html.escape(sk)}</code>")
    for ten, muc in (hu.get("gap_npc") or {}).items():
        qh = (muc or {}).get("quan_he")
        phan.append(f"gặp {html.escape(ten)}" + (f" ({html.escape(qh)})" if qh else ""))
    return " · ".join(phan)


def dieu_kien(dk: dict | None) -> str:
    if not dk:
        return ""
    phan = []
    for sk in dk.get("co_su_kien") or []:
        phan.append(f"cần cờ <code>{html.escape(sk)}</code>")
    for sk in dk.get("khong_su_kien") or []:
        phan.append(f"không có cờ <code>{html.escape(sk)}</code>")
    for vt in dk.get("co_vat") or []:
        phan.append(f"cần vật phẩm {html.escape(str(vt))}")
    return " · ".join(phan)


def tran_html(td: dict) -> str:
    ma = td.get("doi_thu") or ""
    b = E.TL_DOI_THU.get(ma, {})
    ten = b.get("ten", ma)
    mau = b.get("sinh_luc", 0) * E.TL_MAU_HE_SO
    thang = td.get("thang") or ""
    thua = td.get("thua") or ""
    o = ['<div class="tran">']
    o.append(f'<div class="tran-ten">⚔ Trận đánh: {html.escape(ten)}</div>')
    o.append(f'<div class="tran-so">Luyện Khí tầng {b.get("bac", "?")} · hệ '
             f'{html.escape(str(b.get("he", "?")))} · máu {mau} · công '
             f'{b.get("tan_cong", "?")} · thủ {b.get("phong_thu", "?")} · tốc '
             f'{b.get("toc_do", "?")} · bạo kích {b.get("bao_kich", "?")} · '
             f'chí mạng {b.get("chi_mang", "?")} · xuyên giáp '
             f'{b.get("xuyen_giap", "?")}</div>')
    o.append('<div class="tran-nhanh">'
             f'Thắng → <a href="#{thang}">{thang}</a> · '
             f'Thua → <a href="#{thua}">{thua}</a></div>')
    o.append("</div>")
    return "".join(o)


def lua_chon_html(chon: dict, so: int) -> str:
    den = chon.get("den") or ""
    if den == "__ket_thuc__":
        di = '<span class="het">Khép lại Chương 2 — hết chương</span>'
    else:
        di = f'<a href="#{den}">→ {den}</a>'
    o = [f'<li><span class="so-chon">{so}</span><div class="chon-than">']
    o.append(f'<div class="chon-chu">{html.escape(chon.get("chu", ""))}</div>')
    o.append(f'<div class="chon-di">{di}</div>')
    dk = dieu_kien(chon.get("dieu_kien"))
    if dk:
        o.append(f'<div class="chon-phu">Điều kiện: {dk}</div>')
    hu = hieu_ung(chon.get("hieu_ung"))
    if hu:
        o.append(f'<div class="chon-phu">Hiệu ứng: {hu}</div>')
    if chon.get("tran_dau"):
        o.append(tran_html(chon["tran_dau"]))
    o.append("</div></li>")
    return "".join(o)


def the_doan(D: dict, ma: str, stt: int) -> str:
    d = D[ma]
    nhan, lop = NHANH.get(ma, ("Mạch chính", "chinh"))
    ten = NHAN.get(ma) or d.get("boi_canh") or ma
    o = [f'<details class="doan {lop}" id="{ma}" open>']
    o.append(f'<summary><span class="so">{stt:02d}</span>'
             f'<span class="ten">{html.escape(ten)}</span>'
             f'<span class="ma">{ma}</span>'
             f'<span class="badge {lop}">{nhan}</span></summary>')
    o.append('<div class="than">')

    meta = []
    if d.get("loai"):
        meta.append(f'Loại: {html.escape(LOAI.get(d["loai"], d["loai"]))}')
    if d.get("hoi"):
        meta.append(f'Hồi: {html.escape(d["hoi"])}')
    if d.get("npc"):
        meta.append("Nhân vật: " + html.escape(", ".join(d["npc"])))
    if d.get("mo_tu_luyen"):
        meta.append("Mở tu luyện")
    if meta:
        o.append('<div class="meta">' + " · ".join(meta) + "</div>")
    if d.get("boi_canh"):
        o.append(f'<div class="canh">Bối cảnh: {html.escape(d["boi_canh"])}</div>')

    o.append(doan_van(d.get("ke") or ""))

    vao = hieu_ung(d.get("hieu_ung_vao"), vao=True)
    if vao:
        o.append(f'<div class="vao"><b>Khi vào cảnh này:</b> {vao}</div>')
    if ma == "c2_p10b":
        o.append('<div class="an-hop"><b>Đây là nhánh ẩn của Chương 2.</b> '
                 'Chỉ khi thắng trận solo với Tà tu cầm đầu, người chơi mới vào '
                 'được cảnh này và mở cờ <code>mo_truyen_an_c2</code>. '
                 'Thua vì hết máu rơi xuống <code>c2_p11b</code>; rút lui giữa '
                 'trận rơi xuống <code>c2_p10b_thua</code>. Cả hai đều không mở '
                 'truyện ẩn.</div>')
    if ma == "c2_p10b_thua":
        o.append('<div class="thua-hop"><b>Nhánh rút lui.</b> Người chơi bỏ trận '
                 'solo giữa chừng; Tuyết Cơ đưa rời khe núi về động phủ tạm. '
                 'Nhánh này không mở truyện ẩn.</div>')
    if d.get("ket_thuc"):
        o.append('<div class="ket-hop"><b>Kết thúc Chương 2.</b></div>')

    lc = d.get("lua_chon") or []
    if lc:
        o.append('<div class="chon-tieu">Lựa chọn</div><ol class="chon">')
        for i, c in enumerate(lc, 1):
            o.append(lua_chon_html(c, i))
        o.append("</ol>")
    else:
        o.append('<p class="het">Đoạn này không có lựa chọn.</p>')
    o.append("</div></details>")
    return "".join(o)


def so_do(so_doan: int, so_lc: int) -> str:
    o = ['<section class="so-do">']
    o.append('<h2>Bản đồ nhánh</h2>')
    o.append(f'<p>Chương 2 có <b>{so_doan} đoạn</b>, <b>{so_lc} lựa chọn</b>, <b>4 điểm rẽ '
             'đôi</b> (c2_p02, c2_p03, c2_p06, c2_p07), <b>1 điểm rẽ ba</b> ở '
             'c2_p10 (hợp tác / solo thắng / solo thua / rút lui) và <b>1 điểm '
             'rẽ ba</b> ở c2_p13 (ba kết thúc). Các nhánh rẽ đều quay về mạch '
             'chung; riêng nhánh thua và nhánh rút lui đi thẳng tới động phủ, '
             'còn cuối chương rẽ thành ba kết.</p>')
    o.append('<div class="so-do-thang"><b>Xương sống:</b> '
             '<a href="#c2_p01">c2_p01</a> → <a href="#c2_p02">c2_p02</a> → '
             '<a href="#c2_p03">c2_p03</a> → <a href="#c2_p04">c2_p04</a> → '
             '<a href="#c2_p05">c2_p05</a> → <a href="#c2_p06">c2_p06</a> → '
             '<a href="#c2_p07">c2_p07</a> → <a href="#c2_p09">c2_p09</a> → '
             '<a href="#c2_p10">c2_p10</a> → <a href="#c2_p11">c2_p11</a> → '
             '<a href="#c2_p12">c2_p12</a> → <a href="#c2_p13">c2_p13</a>'
             '</div>')
    o.append('<table class="bang-nhanh"><thead><tr><th>Điểm rẽ</th>'
             '<th>Lựa chọn</th><th>Đi tới</th></tr></thead><tbody>')
    rows = [
        ("c2_p02", "Chấp nhận giao kèo song tu", "c2_p02a"),
        ("c2_p02", "Từ chối tạm thời", "c2_p02b"),
        ("c2_p03", "Giữ khoảng cách an toàn", "c2_p03a"),
        ("c2_p03", "Trao đổi quy củ chợ phiên", "c2_p03b"),
        ("c2_p06", "Mua đứt món đồ Hàn Lập đang nhắm", "c2_p06a"),
        ("c2_p06", "Nhường cơ duyên, lấy hộp gỗ", "c2_p06b"),
        ("c2_p07", "Đối công trực diện", "c2_p08a"),
        ("c2_p07", "Dùng khói, đánh sườn", "c2_p08b"),
        ("c2_p10", "Hợp tác với Hàn Lập", "c2_p10a"),
        ("c2_p10", "Một mình đối đầu — thắng", "c2_p10b"),
        ("c2_p10", "Một mình đối đầu — thua vì hết máu", "c2_p11b"),
        ("c2_p10", "Một mình đối đầu — rút lui giữa trận", "c2_p10b_thua"),
        ("c2_p13", "Gia nhập tông môn", "c2_p14a"),
        ("c2_p13", "Bám theo Hoàng Phong Cốc", "c2_p14b"),
        ("c2_p13", "Ẩn thân tự tu", "c2_p14c"),
    ]
    for diem, chon, den in rows:
        o.append(f'<tr><td><a href="#{diem}">{diem}</a></td>'
                 f'<td>{html.escape(chon)}</td>'
                 f'<td><a href="#{den}">{den}</a></td></tr>')
    o.append("</tbody></table>")
    o.append('<p class="ghi">Nhánh <b>c2_p10b</b> là nhánh ẩn: thắng trận solo '
             'mới vào được và mở truyện ẩn. Thua vì hết máu rơi xuống '
             '<a href="#c2_p11b">c2_p11b</a> (trọng thương, ngọc cốt cứu mạng); '
             'rút lui giữa trận rơi xuống <b>c2_p10b_thua</b>, đi thẳng về '
             '<a href="#c2_p12">c2_p12</a>. Cả hai nhánh đều không mở truyện ẩn.</p>')
    o.append("</section>")
    return "".join(o)


def muc_luc(D: dict) -> str:
    o = [f'<nav class="muc-luc"><h2>Mục lục {len(D)} đoạn</h2><ul>']
    for i, ma in enumerate(D, 1):
        nhan, lop = NHANH.get(ma, ("Mạch chính", "chinh"))
        o.append(f'<li class="{lop}"><a href="#{ma}"><span class="so">{i:02d}</span> '
                 f'<span>{html.escape(NHAN.get(ma, ma))}</span></a>'
                 f'<span class="ma">{ma}</span></li>')
    o.append("</ul></nav>")
    return "".join(o)


def sinh() -> tuple[str, int, int]:
    d = doc()
    D = {x["id"]: x for x in d["doan"]}
    so_lc = sum(len(x.get("lua_chon") or []) for x in d["doan"])
    so_ket = sum(1 for x in d["doan"] if x.get("ket_thuc"))

    o = ['<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>Sơ đồ cốt truyện Chương 2 — Tiểu hội Thái Nam Sơn Cốc</title>',
         '<style>',
         ':root{--giay:#f6eedc;--muc:#2a2118;--son:#8a3a20;--luc:#3f7d4e;'
         '--xanh:#315d7a;--vang:#9a6a1f;--tim:#6b4a7a}',
         '*{box-sizing:border-box}',
         'body{margin:0;background:#17120d;color:var(--muc);'
         'font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;'
         'line-height:1.75;-webkit-text-size-adjust:100%}',
         '.khung{max-width:860px;margin:0 auto;padding:18px 12px 64px}',
         '.to{background:var(--giay);border-radius:16px;padding:20px 16px;'
         'box-shadow:0 10px 40px rgba(0,0,0,.5)}',
         'h1{font-size:23px;line-height:1.3;margin:0 0 6px;color:var(--son)}',
         '.phu{font-size:13px;color:#6b5b48;margin:0 0 16px}',
         'h2{font-size:18px;margin:30px 0 12px;color:var(--son);'
         'border-bottom:1px solid rgba(138,58,32,.25);padding-bottom:6px}',
         '.tomtat{background:rgba(138,58,32,.07);border-left:3px solid var(--son);'
         'border-radius:0 8px 8px 0;padding:12px 14px;margin:14px 0;font-size:15px}',
         '.luoi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}',
         '.luoi div{background:rgba(36,28,20,.05);border-radius:8px;padding:9px 11px;'
         'font-size:13.5px}',
         '.luoi b{display:block;font-size:19px;color:var(--son);'
         'font-family:ui-monospace,Menlo,monospace}',
         '.nut{display:flex;gap:8px;margin:12px 0}',
         '.nut button{flex:1;background:rgba(138,58,32,.08);color:var(--son);'
         'border:1px solid rgba(138,58,32,.3);border-radius:9px;padding:10px;'
         'font-size:14px;font-weight:600;font-family:inherit}',
         '.so-do{background:rgba(36,28,20,.04);border:1px solid rgba(36,28,20,.12);'
         'border-radius:12px;padding:12px 14px;margin:18px 0}',
         '.so-do h2{margin-top:4px}',
         '.so-do p{font-size:14.5px;margin:8px 0}',
         '.so-do-thang{font-size:13.5px;line-height:2;background:rgba(255,255,255,.35);'
         'border-radius:8px;padding:9px 11px;overflow-wrap:anywhere}',
         '.bang-nhanh{width:100%;border-collapse:collapse;margin:12px 0;font-size:13.5px}',
         '.bang-nhanh th,.bang-nhanh td{border-bottom:1px solid rgba(36,28,20,.12);'
         'padding:7px 6px;text-align:left;vertical-align:top}',
         '.bang-nhanh th{color:#5a3a22;font-size:12.5px;text-transform:uppercase;'
         'letter-spacing:.4px}',
         '.muc-luc ul{list-style:none;margin:0;padding:0;columns:2;column-gap:22px}',
         '.muc-luc li{break-inside:avoid;font-size:13.5px;padding:3px 0;'
         'border-bottom:1px dotted rgba(36,28,20,.15)}',
         '.muc-luc li a{text-decoration:none;color:var(--muc)}',
         '.muc-luc .so{color:var(--son);font-family:ui-monospace,Menlo,monospace;'
         'font-size:12px;margin-right:5px}',
         '.muc-luc .ma{float:right;color:#8b7a63;font-family:ui-monospace,Menlo,monospace;'
         'font-size:11px}',
         '.muc-luc li.an a{color:var(--tim);font-weight:700}',
         '.muc-luc li.thua a{color:#8a3a20}',
         '.doan{background:rgba(255,255,255,.34);border:1px solid rgba(36,28,20,.13);'
         'border-radius:12px;margin:14px 0;padding:0 14px}',
         '.doan[open]{background:rgba(255,255,255,.42)}',
         '.doan summary{list-style:none;cursor:pointer;padding:12px 0;'
         'display:flex;flex-wrap:wrap;align-items:baseline;gap:7px}',
         '.doan summary::-webkit-details-marker{display:none}',
         '.doan summary::before{content:"▸";color:var(--son);font-size:12px}',
         '.doan[open] summary::before{content:"▾"}',
         '.doan .so{font-family:ui-monospace,Menlo,monospace;font-size:12px;'
         'color:var(--son);background:rgba(138,58,32,.1);border-radius:5px;'
         'padding:1px 5px}',
         '.doan .ten{font-weight:700;color:#4a2f1c;font-size:15px}',
         '.doan .ma{font-family:ui-monospace,Menlo,monospace;font-size:11px;color:#8b7a63}',
         '.badge{font-size:10.5px;border-radius:999px;padding:2px 8px;'
         'border:1px solid currentColor;margin-left:auto}',
         '.badge.chinh{color:#5a3a22}.badge.re{color:var(--xanh)}'
         '.badge.phu{color:var(--vang)}.badge.an{color:var(--tim);'
         'background:rgba(107,74,122,.1)}.badge.thua{color:var(--son);'
         'background:rgba(138,58,32,.08)}.badge.ket{color:var(--luc);'
         'background:rgba(63,125,78,.1)}',
         '.than{padding:0 0 14px}',
         '.meta{font-size:12px;color:#6b5b48;text-transform:uppercase;'
         'letter-spacing:.4px;margin:0 0 8px}',
         '.canh{font-size:12px;color:#8b7a63;text-transform:uppercase;'
         'letter-spacing:.7px;margin:10px 0 2px}',
         '.than p{font-size:16px;margin:12px 0}',
         '.than p.he{font-size:14.5px;color:var(--luc);background:rgba(63,125,78,.09);'
         'border-left:3px solid var(--luc);border-radius:0 8px 8px 0;padding:9px 12px}',
         'em{color:#5a3a22}',
         '.vao{background:rgba(49,93,122,.08);border-left:3px solid var(--xanh);'
         'border-radius:0 8px 8px 0;padding:9px 12px;margin:12px 0;font-size:14px}',
         '.an-hop{background:rgba(107,74,122,.1);border:1px solid rgba(107,74,122,.35);'
         'border-radius:10px;padding:11px 13px;margin:14px 0;font-size:14px}',
         '.thua-hop{background:rgba(138,58,32,.08);border:1px solid rgba(138,58,32,.28);'
         'border-radius:10px;padding:11px 13px;margin:14px 0;font-size:14px}',
         '.ket-hop{background:rgba(63,125,78,.1);border:1px solid rgba(63,125,78,.3);'
         'border-radius:10px;padding:11px 13px;margin:14px 0;font-size:14px;color:#2d5c39}',
         '.chon-tieu{font-size:12px;text-transform:uppercase;letter-spacing:.6px;'
         'color:#6b5b48;margin:16px 0 6px}',
         '.chon{list-style:none;margin:0;padding:0}',
         '.chon li{display:flex;gap:9px;border-top:1px solid rgba(36,28,20,.1);'
         'padding:10px 0}',
         '.so-chon{flex:0 0 22px;height:22px;border-radius:50%;background:var(--son);'
         'color:#fff;font-size:12px;display:flex;align-items:center;'
         'justify-content:center;margin-top:2px}',
         '.chon-than{flex:1;min-width:0}',
         '.chon-chu{font-size:14.5px;font-weight:600;color:#4a2f1c}',
         '.chon-di{font-size:13px;margin-top:2px}',
         '.chon-di a{color:var(--xanh);font-family:ui-monospace,Menlo,monospace}',
         '.chon-phu{font-size:12.5px;color:#6b5b48;margin-top:3px}',
         '.tran{margin:9px 0 2px;background:rgba(138,58,32,.07);'
         'border:1px solid rgba(138,58,32,.22);border-radius:9px;padding:9px 11px}',
         '.tran-ten{font-weight:700;color:var(--son);font-size:14px}',
         '.tran-so{font-size:12.5px;color:#5a4a3a;margin:3px 0}',
         '.tran-nhanh{font-size:13px}',
         '.tran-nhanh a{font-family:ui-monospace,Menlo,monospace}',
         '.ghi{font-size:13px;color:#6b5b48;font-style:italic}',
         '.het{font-size:13px;color:var(--luc);font-weight:600}',
         '.dai{font-size:12.5px;color:#6b5b48;margin-top:26px;padding-top:12px;'
         'border-top:1px solid rgba(36,28,20,.15)}',
         'a{color:var(--son)}',
         '@media(max-width:640px){.muc-luc ul{columns:1}.doan summary{gap:5px}'
         '.badge{margin-left:0}.than p{font-size:15.5px}}',
         '</style></head><body><div class="khung"><div class="to">']

    o.append(f'<h1>Sơ đồ cốt truyện — Chương 2: {html.escape(d["ten"])}</h1>')
    o.append(f'<p class="phu">Toàn văn {len(d["doan"])} đoạn · đầy đủ mọi nhánh phụ '
             'và nhánh ẩn · sinh thẳng từ dữ liệu game · đọc trên iPad/iPhone</p>')
    o.append(f'<div class="tomtat">{html.escape(d["tom_tat"])}</div>')
    o.append('<div class="luoi">'
             f'<div><b>{len(d["doan"])}</b>đoạn</div>'
             f'<div><b>{so_lc}</b>lựa chọn</div>'
             f'<div><b>{so_ket}</b>kết thúc</div>'
             '<div><b>1</b>nhánh ẩn</div>'
             '</div>')
    o.append('<div class="nut"><button type="button" onclick="datMo(true)">'
             'Mở tất cả</button><button type="button" onclick="datMo(false)">'
             'Thu gọn tất cả</button></div>')

    o.append(so_do(len(d["doan"]), so_lc))
    o.append(muc_luc(D))

    o.append('<h2 id="toan-van">Toàn văn theo thứ tự dữ liệu</h2>')
    o.append('<p class="ghi">Mỗi đoạn là một thẻ. Bấm vào tiêu đề để thu gọn/mở. '
             'Các liên kết “→ c2_…” dẫn tới đúng đoạn kế tiếp.</p>')
    for i, ma in enumerate(D, 1):
        o.append(the_doan(D, ma, i))

    if d.get("ket"):
        o.append('<h2 id="loi-ket">Lời kết chương</h2>')
        o.append('<article class="doan ket" id="ket"><div class="than">')
        if d["ket"].get("boi_canh"):
            o.append(f'<div class="canh">{html.escape(d["ket"]["boi_canh"])}</div>')
        o.append(doan_van(d["ket"].get("ke") or ""))
        o.append("</div></article>")

    o.append('<p class="dai">Trang sinh từ <code>game/chapters/chuong2.json</code> '
             'bằng <code>tools/cot-truyen/tao_so_do_chuong2.py</code>. '
             'Sửa truyện thì chạy lại script, đừng sửa tay trang này.<br>'
             '<a href="#toan-van">↑ Về đầu mục lục</a> · '
             '<a href="/game/">Vào chơi →</a></p>')
    o.append('</div></div><script>')
    o.append('function datMo(x){document.querySelectorAll("details.doan")'
             '.forEach(function(d){d.open=x;});}')
    o.append('function moNeo(){if(!location.hash)return;var el=document.querySelector'
             '(location.hash);if(el&&el.tagName==="DETAILS")el.open=true;}')
    o.append('window.addEventListener("hashchange",moNeo);moNeo();')
    o.append('</script></body></html>')

    os.makedirs(os.path.dirname(RA), exist_ok=True)
    with open(RA, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    return RA, len(d["doan"]), so_lc


if __name__ == "__main__":
    ra, so_doan, so_lc = sinh()
    print(f"Đã ghi {ra} — {so_doan} đoạn, {so_lc} lựa chọn")
