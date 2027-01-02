#!/usr/bin/env python3
"""Kiểm tra thật Lưu Ảnh Thạch (album video 4 món đặc biệt, 20 LT) + vá lỗi xoá 404.

· Game: 4 món thường không có nút 🎬 · 0 clip → nút mờ "chưa có" · lần đầu trừ đúng
  20 LT, mở #taqLatModal 1/N, chuyển clip, đóng giữ nguyên tiểu nhị · mở lại 0 LT ·
  thiếu tiền (< 20 LT) bị chặn.
· Xưởng video: nút 🎬 N theo từng tiểu nhị, úp nhiều video một lượt (nguyên byte),
  dán URL trực tiếp, tick + xoá hàng loạt, manifest lưu 1 lần, 0 pageerror.
· Vá 404: xoá mục mà GitHub trả 404 vẫn gỡ khỏi manifest, không báo lỗi token,
  tên file trong XGProg không bị bóp dọc 1 chữ/dòng.
"""
import base64
import json
import os
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xuong_gia_lap_github import tra_git, tra_manifest, tra_thu_muc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 0

LAT_JSON = {
    "klo_npc_taq_mon_05.png": ["lat_05_01.mp4", "lat_05_02.webm"],
    "klo_npc_taq_mon_06_02.png": ["lat_06_02_01.mp4"],
}
XTD_JSON = {
    "klo_npc_taq_mon_05.png": ["xtd_05_01.jpg", "xtd_05_02.jpg"],
}
PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c6300010000050001"
    "1d0d0b2a0000000049454e44ae426082")
MP4_GIA = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64
MAN_ANH = {"goi_ngo_sen": ["klo_npc_taq_mon_05.png", "klo_npc_taq_mon_05_02.png"],
           "tra_sen": ["klo_npc_taq_mon_01.png"]}
THU_MUC = {
    "docs/assets/klo": ["klo_npc_taq_mon_05.png", "klo_npc_taq_mon_05_02.png",
                        "klo_npc_taq_mon_01.png"],
    "docs/assets/klo/xuan-thu-do": ["xtd_05_01.jpg", "xtd_05_02.jpg"],
    "docs/assets/klo/luu-anh-thach": ["lat_05_01.mp4", "lat_05_02.webm"],
    "xuong-inbox/taq-mon": [],
}


def noi_dung_put(body):
    """Nội dung manifest thật trong body PUT (GitHub nhận base64)."""
    return base64.b64decode(json.loads(body)["content"]).decode("utf-8")


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def mo_trang(page, duong_dan):
    page.goto(f"http://127.0.0.1:{PORT}/{duong_dan}", wait_until="networkidle", timeout=60000)


def vao_quan(page):
    page.evaluate("st=Engine.trang_thai_moi('Test','kẻ vô danh','mon_phai'); st.chuong=2; ptAnMo();")
    page.wait_for_timeout(900)


def mien_lat(page):
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-luu-anh-thach.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps(LAT_JSON, ensure_ascii=False)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/luu-anh-thach/**", lambda r: r.fulfill(
        status=200, content_type="video/mp4", body=MP4_GIA))


def kiem_game(page, rong, cao):
    so_vi = lambda: int(page.locator("#kloLinhThach").text_content())
    assert so_vi() == 10000

    # 1. 4 món thường: KHÔNG có nút Lưu Ảnh Thạch.
    for i in range(4):
        page.evaluate(f"taqMoXacNhan(TAQ_MON[{i}], '../assets/klo/klo_npc_taq_mon_0{i + 1}.png')")
        page.wait_for_timeout(220)
        assert page.locator("#taqLatBtn").evaluate("e=>e.hidden") is True, ("món thường không được hiện nút", i)
        assert not page.locator("#taqLatBtn").is_visible(), ("nút món thường vẫn hiện", i)
        page.locator("#taqCfmCancel").click()
        page.wait_for_timeout(140)

    # 2. Món đặc biệt có 2 clip: nút hiện -20 LT, chưa bấm thì chưa trừ.
    page.evaluate("taqMoXacNhan(TAQ_MON[4], '../assets/klo/klo_npc_taq_mon_05.png')")
    page.wait_for_function(
        "() => document.getElementById('taqLatBtn').textContent.indexOf('-20 LT') >= 0", timeout=5000)
    nut = page.locator("#taqLatBtn")
    assert nut.evaluate("e=>e.hidden") is False and nut.evaluate("e=>e.disabled") is False
    assert so_vi() == 10000, "mở hộp xác nhận không được trừ tiền"
    hop = page.locator("#taqCfmBox").bounding_box()
    nb = nut.bounding_box()
    assert nb["y"] >= hop["y"] - 0.5 and nb["y"] + nb["height"] <= hop["y"] + hop["height"] + 1, (nb, hop)
    assert nb["x"] >= 0 and nb["x"] + nb["width"] <= rong + 1, ("nút tràn ngang", nb)
    # Không che ảnh tiểu nhị: nút nằm trong hộp xác nhận ở đáy, ảnh ở phía trên.
    anh = page.locator("#taqNpcImgCfm").bounding_box()
    if anh:
        assert nb["y"] >= anh["y"] + anh["height"] - 2 or nb["y"] >= hop["y"], ("nút đè ảnh", nb, anh)

    nut.click()
    page.wait_for_timeout(400)
    assert so_vi() == 9980, ("phải trừ đúng 20 LT", so_vi())
    assert not page.locator("#taqLatModal").evaluate("e=>e.classList.contains('hidden')")
    assert page.locator("#taqLatDem").inner_text().strip() == "1 / 2", page.locator("#taqLatDem").inner_text()
    # 2b. CUỘN DỌC: 2 khung clip xếp dọc, không tràn ngang, nút ▲ ▼ cạnh phải.
    do = page.evaluate("""() => {
      const f = document.getElementById('taqLatFeed');
      const cs = getComputedStyle(f);
      const slides = Array.from(f.querySelectorAll('.taq-lat-slide'));
      const vids = slides.map(s => s.querySelector('video'));
      const truoc = document.getElementById('taqLatTruoc');
      const sau = document.getElementById('taqLatSau');
      const r = f.getBoundingClientRect(), rt = truoc.getBoundingClientRect(), rs = sau.getBoundingClientRect();
      return {snapY: cs.scrollSnapType, huong: cs.flexDirection,
              overflowY: cs.overflowY, overflowX: cs.overflowX, so: slides.length,
              top: slides.map(s => s.getBoundingClientRect().top),
              src: vids.map(v => v ? (v.getAttribute('src') || '') : ''),
              co_controls: vids.every(v => !!v && v.hasAttribute('controls') && v.hasAttribute('playsinline')),
              tranNgang: f.scrollWidth - f.clientWidth,
              glyph: [truoc.textContent.trim(), sau.textContent.trim()],
              truocPhai: rt.right > r.right - 60 && rt.left > r.left + r.width / 2,
              sauPhai: rs.right > r.right - 60 && rs.left > r.left + r.width / 2,
              khongDeNhau: rt.bottom <= rs.top + 0.5 || rs.bottom <= rt.top + 0.5};
    }""")
    assert "y mandatory" in do["snapY"] and "x" not in do["snapY"], ("phải cuộn dọc", do)
    assert do["huong"] == "column" and do["overflowY"] == "auto" and do["overflowX"] == "hidden", do
    assert do["so"] == 2 and do["co_controls"], do
    assert do["top"] == sorted(do["top"]), ("khung clip phải xếp dọc", do["top"])
    assert "luu-anh-thach/lat_05_01.mp4" in do["src"][0], do["src"]
    assert do["tranNgang"] <= 1, ("không được tràn ngang", do)
    assert do["glyph"] == ["▲", "▼"], ("nút phải là ▲ ▼", do["glyph"])
    assert do["truocPhai"] and do["sauPhai"] and do["khongDeNhau"], ("nút phải gọn cạnh phải", do)
    src_truoc = page.locator("#taqNpcImgCfm").get_attribute("src")

    # 3. Cuộn xuống clip 2 (clip cũ tự pause) → đóng: về đúng hộp xác nhận, đúng tiểu nhị, 0 LT.
    page.evaluate("""() => { const v = document.querySelectorAll('#taqLatFeed video')[0];
                             v.muted = true; v.play().catch(() => {}); }""")
    page.wait_for_timeout(300)
    page.locator("#taqLatSau").click()
    page.wait_for_timeout(800)
    assert page.locator("#taqLatDem").inner_text().strip() == "2 / 2", page.locator("#taqLatDem").inner_text()
    cuon = page.evaluate("() => { const f = document.getElementById('taqLatFeed');"
                         " return Math.round(f.scrollTop / f.clientHeight); }")
    assert cuon == 1, ("phải cuộn xuống đúng clip 2", cuon)
    tt = page.evaluate("() => Array.from(document.querySelectorAll('#taqLatFeed video')).map(v => v.paused)")
    assert tt[0] is True and tt[1] is True, ("clip cũ phải tự pause, clip mới chưa bật", tt)
    # Lướt tay cũng cập nhật bộ đếm.
    page.evaluate("() => { const f = document.getElementById('taqLatFeed'); f.scrollTo({top: 0}); }")
    page.wait_for_timeout(600)
    assert page.locator("#taqLatDem").inner_text().strip() == "1 / 2", (
        "lướt dọc bằng tay phải cập nhật bộ đếm", page.locator("#taqLatDem").inner_text())
    page.locator("#taqLatDong").click()
    page.wait_for_timeout(300)
    assert page.locator("#taqLatModal").evaluate("e=>e.classList.contains('hidden')")
    assert page.locator("#taqCfmBox").evaluate("e=>e.classList.contains('show')")
    assert page.locator("#taqNpcImgCfm").get_attribute("src") == src_truoc, "đóng phải giữ đúng tiểu nhị"
    assert "Đã mở · 0 LT" in page.locator("#taqLatBtn").inner_text(), page.locator("#taqLatBtn").inner_text()
    assert page.locator("#taqLatFeed video").count() == 0, "đóng phải dừng và gỡ hết video"

    # 4. Mở lại: 0 LT.
    page.locator("#taqLatBtn").click()
    page.wait_for_timeout(320)
    assert so_vi() == 9980, ("xem lại không được trừ tiền", so_vi())
    assert not page.locator("#taqLatModal").evaluate("e=>e.classList.contains('hidden')")
    page.locator("#taqLatDong").click()
    page.wait_for_timeout(200)
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(200)

    # 5. Tiểu nhị chưa có clip: nút mờ "chưa có", bấm không trừ tiền, không mở modal.
    page.evaluate("taqMoXacNhan(TAQ_MON[5], '../assets/klo/klo_npc_taq_mon_06.png')")
    page.wait_for_function(
        "() => document.getElementById('taqLatBtn').textContent.indexOf('chưa có') >= 0", timeout=5000)
    nut = page.locator("#taqLatBtn")
    assert nut.evaluate("e=>e.disabled") is True, "nút phải khoá khi chưa có clip"
    page.evaluate("taqBamLat()")
    page.wait_for_timeout(220)
    assert so_vi() == 9980, "album trống không được trừ tiền"
    assert page.locator("#taqLatModal").evaluate("e=>e.classList.contains('hidden')")
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(160)

    # 6. Thiếu tiền (< 20 LT): báo rõ, không mở modal, không trừ.
    page.evaluate("st.linh_thach = 5; kloCapNhatVi();")
    page.evaluate("taqMoXacNhan(TAQ_MON[5], '../assets/klo/klo_npc_taq_mon_06_02.png')")
    page.wait_for_function(
        "() => document.getElementById('taqLatBtn').textContent.indexOf('-20 LT') >= 0", timeout=5000)
    page.locator("#taqLatBtn").click()
    page.wait_for_timeout(280)
    assert so_vi() == 5, ("thiếu tiền không được trừ", so_vi())
    assert page.locator("#taqLatModal").evaluate("e=>e.classList.contains('hidden')")
    thong_bao = page.locator("#kloThoaiChu").text_content() or ""
    assert "Không đủ linh thạch để mở Lưu Ảnh Thạch" in thong_bao, thong_bao
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(160)


def chay_viewport(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    mien_lat(page)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(XTD_JSON, ensure_ascii=False)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    mo_trang(page, "docs/game/play.html")
    vao_quan(page)
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(200)
    kiem_game(page, rong, cao)
    assert not loi, loi
    print(f"  ✓ game {rong}×{cao}: 4 món thường không nút · 20 LT lần đầu · 0 LT lần 2 · "
          "cuộn dọc 1/2↔2/2 + clip cũ tự pause + nút ▲▼ cạnh phải · "
          "0 clip không trừ · thiếu tiền chặn · 0 pageerror")
    page.close()


def kiem_xuong(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
    gui, gui_body, xoa = [], [], []
    alerts, buoc_git = [], []
    xoa_404 = {"lat_05_02.webm", "xtd_05_02.jpg"}
    man = {
        "docs/assets/klo/taq-mon-anh.json": MAN_ANH,
        "docs/assets/klo/taq-xuan-thu-do.json": XTD_JSON,
        "docs/assets/klo/taq-luu-anh-thach.json": LAT_JSON,
    }

    def api_route(route):
        u = route.request.url
        m = route.request.method
        if tra_manifest(route, man):
            pass
        elif tra_thu_muc(route, THU_MUC):
            pass
        elif tra_git(route, buoc_git):
            pass
        elif m == "DELETE":
            xoa.append(u)
            if any(u.endswith("/" + ten) for ten in xoa_404):
                route.fulfill(status=404, content_type="application/json",
                              body='{"message":"Not Found"}')
            else:
                route.fulfill(status=200, content_type="application/json", body="{}")
        elif m == "PUT":
            gui.append(u)
            gui_body.append(route.request.post_data or "")
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"fake"}}')
        elif "/contents/xuong-inbox/taq-mon?ref=main" in u:
            route.fulfill(status=200, content_type="application/json", body="[]")
        elif u.split("?")[0].endswith("/lat_05_02.webm"):
            route.fulfill(status=404, content_type="application/json", body='{"message":"Not Found"}')
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api_route)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"goi_ngo_sen": ["klo_npc_taq_mon_05.png", "klo_npc_taq_mon_05_02.png"],
                         "tra_sen": ["klo_npc_taq_mon_01.png"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-luu-anh-thach.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"klo_npc_taq_mon_05.png": ["lat_05_01.mp4", "lat_05_02.webm"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/luu-anh-thach/**", lambda r: r.fulfill(
        status=200, content_type="video/mp4", body=MP4_GIA))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"klo_npc_taq_mon_05.png": ["xtd_05_01.jpg", "xtd_05_02.jpg"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.on("dialog", lambda d: (alerts.append(d.message), d.accept()))
    mo_trang(page, "docs/xuong-video/index.html")
    page.wait_for_timeout(1000)

    # 1. Chỉ 4 món đặc biệt có khung Lưu Ảnh Thạch.
    assert page.locator("#phan-goi-mon [data-taq-lat]").count() == 4
    co = set(page.locator("#phan-goi-mon [data-taq-lat]").evaluate_all("ds=>ds.map(d=>d.dataset.taqLat)"))
    assert co == {"goi_ngo_sen", "pho_ga", "ruou_bau_da", "nem_cong"}, co
    assert page.locator("#phan-goi-mon [data-taq-album][data-taq-lat-co]").count() == 4
    assert page.locator('#phan-goi-mon [data-taq-album="tra_sen"] .taq-album-lat').count() == 0
    assert page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] .taq-album-lat').count() == 2
    assert page.locator("#phan-goi-mon .taq-album-lat").count() == 2

    # 2. Nút 🎬 N mở đúng khung của tiểu nhị đó.
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-lat-ten="klo_npc_taq_mon_05.png"].taq-album-lat').click()
    page.wait_for_timeout(300)
    hop = page.locator('#phan-goi-mon [data-taq-lat="goi_ngo_sen"]')
    assert hop.is_visible()
    assert "klo_npc_taq_mon_05.png" in hop.locator("[data-taq-lat-ten]").first.inner_text()
    assert "2 clip" in hop.locator("[data-taq-lat-dem]").inner_text()
    assert hop.locator("[data-taq-lat-thumbs] .taq-lat-thumb").count() == 2

    # 2b. Nút 🎬 Úp video phải mở được Thư viện Ảnh/Video trên iOS Safari:
    #     <label for=…> bọc trực tiếp <input type=file>, input KHÔNG display:none,
    #     KHÔNG disabled, accept có video/* + .mov/quicktime, id không trùng.
    lab = hop.locator("label.taq-xtd-up")
    inp = hop.locator("input[data-taq-lat-input]")
    assert lab.count() == 1 and inp.count() == 1
    for_id = lab.get_attribute("for")
    assert for_id and for_id == inp.get_attribute("id"), ("label chưa trỏ đúng input", for_id,
                                                          inp.get_attribute("id"))
    acc = inp.get_attribute("accept") or ""
    assert "video/*" in acc and ".mov" in acc and "video/quicktime" in acc, acc
    assert not inp.is_disabled(), "input không được disabled"
    assert inp.evaluate("e=>e.checkVisibility ? e.checkVisibility() : true"), "input bị ẩn khỏi cây render"
    kieu = inp.evaluate("e=>{const s=getComputedStyle(e);const r=e.getBoundingClientRect();"
                        "return {d:s.display,v:s.visibility,w:r.width,h:r.height};}")
    assert kieu["d"] != "none" and kieu["v"] != "hidden", ("input bị display:none — iOS Safari chặn",
                                                            kieu)
    assert kieu["w"] <= 3 and kieu["h"] <= 3, ("input phải thu về 1×1", kieu)
    assert page.evaluate("()=>{const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);"
                         "return ids.length===new Set(ids).size;}"), "có id trùng trong trang"
    with page.expect_file_chooser(timeout=5000) as fc:
        lab.click()
    chon = fc.value
    assert chon.is_multiple(), "phải chọn được nhiều clip"
    assert (chon.element.get_attribute("accept") or "").startswith("video/*"), chon.element.get_attribute("accept")

    # 2c. 2 tab to rõ ở đầu khung: 🎬 Lưu Ảnh Thạch (X) | 📜 Xuân Thu Đồ (Y), chuyển qua lại.
    tab_lat, tab_xtd = hop.locator('[data-taq-tab="lat"]'), hop.locator('[data-taq-tab="xtd"]')
    assert tab_lat.is_visible() and tab_xtd.is_visible(), "thiếu tab chuyển nhanh"
    for ten_tab, t in (("Lưu Ảnh Thạch", tab_lat), ("Xuân Thu Đồ", tab_xtd)):
        khung = t.bounding_box()
        assert khung["height"] >= 35.5, (f"tab {ten_tab} phải cao ≥36px", khung)
        assert khung["width"] >= 60, (f"tab {ten_tab} quá hẹp", khung)
    chu = lambda t: " ".join(t.inner_text().split())
    assert "Lưu Ảnh Thạch (2)" in chu(tab_lat), chu(tab_lat)
    assert "Xuân Thu Đồ (2)" in chu(tab_xtd), chu(tab_xtd)
    assert "dang" in (tab_lat.get_attribute("class") or ""), "tab đang mở phải được tô sáng"
    tab_xtd.click()
    page.wait_for_timeout(400)
    hop_xtd = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    assert hop_xtd.is_visible() and not hop.is_visible(), "bấm tab Xuân Thu Đồ phải đổi khung"
    assert "klo_npc_taq_mon_05.png" in hop_xtd.locator(".taq-xtd-head [data-taq-xtd-ten]").inner_text()
    hop_xtd.locator('[data-taq-tab="lat"]').click()
    page.wait_for_timeout(400)
    assert hop.is_visible() and not hop_xtd.is_visible(), "bấm tab Lưu Ảnh Thạch phải quay lại"
    assert "klo_npc_taq_mon_05.png" in hop.locator("[data-taq-lat-ten]").first.inner_text()

    # 3. Úp 2 video một lượt: đúng quy ước lat_<base>_<NN>, nguyên byte, manifest 1 lần.
    tmp = tempfile.mkdtemp()
    f1 = os.path.join(tmp, "clip-a.mp4")
    f2 = os.path.join(tmp, "clip-b.webm")
    for f in (f1, f2):
        with open(f, "wb") as fh:
            fh.write(MP4_GIA)
    hop.locator("input[data-taq-lat-input]").set_input_files([f1, f2])
    page.wait_for_timeout(1800)
    up = [u for u in gui if "/luu-anh-thach/" in u]
    assert len(up) == 2, up
    assert any(u.endswith("/lat_05_03.mp4") for u in up), up
    assert any(u.endswith("/lat_05_04.webm") for u in up), up
    assert all("contents/docs/assets/klo/luu-anh-thach/" in u for u in up), up
    man = [b for u, b in zip(gui, gui_body) if u.endswith("taq-luu-anh-thach.json")]
    assert len(man) == 1, ("manifest phải lưu 1 lần", len(man))
    assert "[skip tach-nen]" in man[0]
    assert "Đã úp xong 2/2 clip Lưu Ảnh Thạch" in hop.locator("[data-taq-lat-tt]").inner_text()
    assert page.locator("#xg-progress").is_visible()
    assert "Đã hoàn tất 2/2 tệp!" in page.locator("#xg-progress").inner_text()
    assert "4 clip" in hop.locator("[data-taq-lat-dem]").inner_text()

    # 4. Dán URL trực tiếp: vào manifest, không gọi GitHub cho file.
    hop.locator("[data-taq-lat-url]").fill("https://cdn.example.com/clip-ngoai.mp4")
    hop.locator('button:has-text("Thêm URL")').click()
    page.wait_for_timeout(900)
    assert "5 clip" in hop.locator("[data-taq-lat-dem]").inner_text(), hop.locator("[data-taq-lat-dem]").inner_text()
    man_url = noi_dung_put(gui_body[-1])
    assert "https://cdn.example.com/clip-ngoai.mp4" in man_url, man_url

    # 5. Xoá hàng loạt: 1 clip trả 404 vẫn gỡ khỏi manifest, không báo lỗi token.
    page.evaluate("XGProg.dong()")
    page.wait_for_timeout(200)
    n_man = len([u for u in gui if u.endswith("taq-luu-anh-thach.json")])
    for clip in ("lat_05_01.mp4", "lat_05_02.webm"):
        hop.locator(f'[data-taq-lat-clip="{clip}"] .taq-album-tick').click()
    page.wait_for_timeout(250)
    assert "2 chọn" in hop.locator("[data-taq-lat-thumbs]").inner_text()
    hop.locator(".taq-album-btn-del").click()
    page.wait_for_timeout(1600)
    # lat_05_01.mp4: GET 200 → DELETE 200 · lat_05_02.webm: GET 404 (đã mất) → không gọi DELETE.
    assert len([u for u in xoa if "luu-anh-thach" in u]) == 1, xoa
    man_sau = noi_dung_put([b for u, b in zip(gui, gui_body)
                            if u.endswith("taq-luu-anh-thach.json")][-1])
    assert "lat_05_01.mp4" not in man_sau and "lat_05_02.webm" not in man_sau, man_sau
    assert len([u for u in gui if u.endswith("taq-luu-anh-thach.json")]) == n_man + 1
    assert any("Đã đồng bộ / gỡ 1 mục không còn trên GitHub" in a for a in alerts), alerts
    assert not any("Không thấy repo" in a for a in alerts), alerts
    assert "3 clip" in hop.locator("[data-taq-lat-dem]").inner_text(), hop.locator("[data-taq-lat-dem]").inner_text()

    # 6. XGProg: không còn dòng lỗi đỏ, tên file không bị bóp dọc 1 chữ/dòng.
    page.evaluate("XGProg.batDau('Thử lỗi dài',1); XGProg.them('xtd_05_03_01.jpeg'); "
                  "XGProg.capNhat(document.querySelectorAll('.xg-progress-file')[0].dataset.xgId,'loi',0,"
                  "'Không thấy repo hoặc token không được cấp quyền vào repo này.');")
    page.wait_for_timeout(250)
    do = page.evaluate("""() => {
      const r = document.querySelector('.xg-progress-file');
      const ten = r.querySelector('.ten').getBoundingClientRect();
      const trang = r.querySelector('.trang').getBoundingClientRect();
      const o = r.querySelector('.trang');
      return {rong: ten.width, caoTen: ten.height, caoDong: r.getBoundingClientRect().height,
              caoTenMoiDong: parseFloat(getComputedStyle(r.querySelector('.ten')).fontSize) * 1.35,
              rongTrang: trang.width, caoTrang: trang.height,
              tranTrang: o.scrollWidth - o.clientWidth};
    }""")
    assert do["rong"] >= 55, ("tên file bị bóp hẹp", do)
    assert do["caoTen"] <= do["caoTenMoiDong"] * 2.2, ("tên file xuống dòng quá nhiều", do)
    assert do["caoDong"] <= do["caoTenMoiDong"] * 4, ("dòng tiến trình quá cao", do)
    assert do["tranTrang"] <= 1, ("chữ trạng thái bị cắt", do)
    page.evaluate("XGProg.dong()")

    # 7. Xoá 1 tiểu nhị đang có Lưu Ảnh Thạch: confirm cảnh báo, không xoá clip.
    alerts.clear()
    n_lat_xoa = len([u for u in xoa if "luu-anh-thach" in u])
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-ten="klo_npc_taq_mon_05.png"] .taq-album-xoa').click()
    page.wait_for_timeout(1000)
    assert alerts and "Lưu Ảnh Thạch" in alerts[0], alerts
    assert len([u for u in xoa if "luu-anh-thach" in u]) == n_lat_xoa, (
        "xoá PNG tiểu nhị không được xoá clip Lưu Ảnh Thạch", xoa)

    assert not loi, loi
    print(f"  ✓ xưởng {rong}×{cao}: 4 khung Lưu Ảnh Thạch · nút úp video mở filechooser "
          "(accept video/*, không display:none) · 2 tab Lưu Ảnh Thạch/Xuân Thu Đồ · úp 2 video → lat_05_03/04 · "
          "dán URL · xoá hàng loạt (404 êm) · XGProg không bóp dọc · 0 pageerror")
    page.close()


def kiem_xoa_404_xtd(browser, rong, cao):
    """Xoá Xuân Thu Đồ khi GitHub trả 404: vẫn gỡ khỏi manifest, không báo lỗi token."""
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
    gui, gui_body, xoa, alerts, buoc_git = [], [], [], [], []
    man = {
        "docs/assets/klo/taq-mon-anh.json": {"goi_ngo_sen": ["klo_npc_taq_mon_05.png"]},
        "docs/assets/klo/taq-xuan-thu-do.json": XTD_JSON,
        "docs/assets/klo/taq-luu-anh-thach.json": {},
    }
    thu_muc = dict(THU_MUC, **{"docs/assets/klo/xuan-thu-do": []})

    def api_route(route):
        u = route.request.url
        m = route.request.method
        if tra_manifest(route, man):
            pass
        elif tra_thu_muc(route, thu_muc):
            pass
        elif tra_git(route, buoc_git):
            pass
        elif m == "DELETE":
            xoa.append(u)
            route.fulfill(status=404, content_type="application/json", body='{"message":"Not Found"}')
        elif m == "PUT":
            gui.append(u)
            gui_body.append(route.request.post_data or "")
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"fake"}}')
        elif "/contents/xuong-inbox/taq-mon?ref=main" in u:
            route.fulfill(status=200, content_type="application/json", body="[]")
        elif u.split("?")[0].endswith("/contents/docs/assets/klo/xuan-thu-do"):
            route.fulfill(status=200, content_type="application/json", body="[]")
        elif u.split("?")[0].endswith("/xtd_05_02.jpg"):
            route.fulfill(status=404, content_type="application/json", body='{"message":"Not Found"}')
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api_route)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"goi_ngo_sen": ["klo_npc_taq_mon_05.png"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(XTD_JSON)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.on("dialog", lambda d: (alerts.append(d.message), d.accept()))
    mo_trang(page, "docs/xuong-video/index.html")
    page.wait_for_timeout(1000)

    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
    page.wait_for_timeout(300)
    hop = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    for anh in ("xtd_05_01.jpg", "xtd_05_02.jpg"):
        hop.locator(f'[data-taq-xtd-anh="{anh}"] .taq-album-tick').click()
    page.wait_for_timeout(250)
    hop.locator(".taq-album-btn-del").click()
    page.wait_for_timeout(1800)

    # Thư mục GitHub rỗng → cả 2 tranh coi như đã mất: 1 commit, không DELETE lẻ, manifest sạch.
    assert len([u for u in xoa if "xuan-thu-do" in u]) == 0, xoa
    commits = [b for b in buoc_git if b[0] == "commit" and b[1] == "POST"]
    assert len(commits) == 1, buoc_git
    blob = json.loads([b for b in buoc_git if b[0] == "blob"][-1][2] or "{}")
    noi_dung = blob.get("content", "")
    assert "xtd_05_01.jpg" not in noi_dung and "xtd_05_02.jpg" not in noi_dung, noi_dung
    assert any("Đã đồng bộ / gỡ 2 mục không còn trên GitHub" in a for a in alerts), alerts
    assert any("Đã xoá xong 0/2 tranh" in a for a in alerts), alerts
    assert not any("Không thấy repo" in a for a in alerts), alerts
    assert page.locator(".xg-progress-file.loi").count() == 0, "404 không được hiện dòng lỗi đỏ"
    assert "0 tranh" in hop.locator("[data-taq-xtd-dem]").inner_text(), hop.locator("[data-taq-xtd-dem]").inner_text()

    # Nút 🧹 dọn manifest: rà theo file thật trên GitHub.
    hop.locator('button:has-text("Dọn mục thiếu")').first.click()
    page.wait_for_timeout(1200)
    assert "Manifest đã khớp" in hop.locator("[data-taq-xtd-tt]").inner_text(), \
        hop.locator("[data-taq-xtd-tt]").inner_text()

    assert not loi, loi
    print(f"  ✓ 404 {rong}×{cao}: xoá 2 tranh (thư mục GitHub rỗng) → 1 commit gỡ manifest, "
          "0 dòng lỗi đỏ, 🧹 dọn manifest khớp · 0 pageerror")
    page.close()


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: ImLang(*a, directory=ROOT, **k))
    PORT = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            executable = os.environ.get("CHROMIUM", "/usr/bin/chromium")
            browser = p.chromium.launch(headless=True, executable_path=executable,
                                        args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
            for rong, cao in ((390, 844), (1280, 800)):
                chay_viewport(browser, rong, cao)
                kiem_xuong(browser, rong, cao)
                kiem_xoa_404_xtd(browser, rong, cao)
            browser.close()
        print("OK: Lưu Ảnh Thạch 20 LT lần đầu · 0 LT xem lại · 0 clip/thiếu tiền chặn · "
              "Xưởng úp video + URL + xoá 404 êm · XGProg không bóp dọc · 0 pageerror")
    finally:
        server.shutdown()
