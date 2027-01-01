#!/usr/bin/env python3
"""Chụp ảnh kiểm chứng Lưu Ảnh Thạch + vá lỗi xoá 404.

Ảnh lưu ở `tai-lieu/kiem-chung-lat/` cho cả 390×844 và 1280×800:
  · game-lat-*: hộp xác nhận có nút 🎬 (20 LT) + trình phát video 1/2
  · xuong-lat-*: khung quản lý clip theo tiểu nhị (lưới video + ô dán URL)
  · xgprog-*: dòng tiến trình khi GitHub trả 404 — tên file không bị bóp dọc
  · game-xtd-cuon-doc-*: Xuân Thu Đồ cuộn DỌC (khung 1 và khung 3) + nút ▲ ▼ cạnh phải
  · xuong-ty-le-*: 2 dòng ghi chú tỷ lệ trong khung úp ảnh / úp video
"""
import base64
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(ROOT, "tai-lieu", "kiem-chung-lat")
PORT = 0
PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c6300010000050001"
    "1d0d0b2a0000000049454e44ae426082")
MP4_GIA = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64
LAT_JSON = {"klo_npc_taq_mon_05.png": ["lat_05_01.mp4", "lat_05_02.webm",
                                       "https://cdn.example.com/clip-ngoai.mp4"]}


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def mo_trang(page, duong_dan):
    page.goto(f"http://127.0.0.1:{PORT}/{duong_dan}", wait_until="networkidle", timeout=60000)


def chup(page, ten):
    os.makedirs(RA, exist_ok=True)
    duong = os.path.join(RA, ten + ".png")
    page.screenshot(path=duong)
    print("  ·", os.path.relpath(duong, ROOT), f"{os.path.getsize(duong) // 1024} KB")


def chup_game(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-luu-anh-thach.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(LAT_JSON)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body="{}"))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/luu-anh-thach/**", lambda r: r.fulfill(
        status=200, content_type="video/mp4", body=MP4_GIA))
    mo_trang(page, "docs/game/play.html")
    page.evaluate("st=Engine.trang_thai_moi('Test','kẻ vô danh','mon_phai'); st.chuong=2; ptAnMo();")
    page.wait_for_timeout(900)
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(250)
    page.evaluate("taqMoXacNhan(TAQ_MON[4], '../assets/klo/klo_npc_taq_mon_05.png')")
    page.wait_for_function("() => document.getElementById('taqLatBtn').textContent.indexOf('20 LT') >= 0",
                           timeout=5000)
    page.wait_for_timeout(400)
    chup(page, f"game-hop-xac-nhan-{rong}x{cao}")
    page.locator("#taqLatBtn").click()
    page.wait_for_timeout(600)
    chup(page, f"game-lat-modal-{rong}x{cao}")
    page.locator("#taqLatSau").click()
    page.wait_for_timeout(500)
    chup(page, f"game-lat-clip2-{rong}x{cao}")
    page.close()


XTD_JSON = {"klo_npc_taq_mon_05.png": ["xtd_05_01.webp", "xtd_05_02.webp", "xtd_05_03.webp"]}


def chup_xtd(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(XTD_JSON)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-luu-anh-thach.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body="{}"))
    mo_trang(page, "docs/game/play.html")
    page.evaluate("st=Engine.trang_thai_moi('Test','kẻ vô danh','mon_phai'); st.chuong=2; st.linh_thach=99999; ptAnMo();")
    page.wait_for_timeout(900)
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(250)
    page.evaluate("taqMoXacNhan(TAQ_MON[4], '../assets/klo/klo_npc_taq_mon_05.png')")
    page.wait_for_function("() => document.getElementById('taqXtdBtn').textContent.indexOf('10 LT') >= 0",
                           timeout=5000)
    page.wait_for_timeout(300)
    page.locator("#taqXtdBtn").click()
    page.wait_for_timeout(700)
    chup(page, f"game-xtd-cuon-doc-1-{rong}x{cao}")
    page.locator("#taqXtdSau").click()
    page.wait_for_timeout(700)
    page.locator("#taqXtdSau").click()
    page.wait_for_timeout(800)
    chup(page, f"game-xtd-cuon-doc-3-{rong}x{cao}")
    page.close()


def chup_ty_le(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
    page.route("https://api.github.com/**", lambda r: r.fulfill(
        status=200, content_type="application/json", body='{"sha":"fake"}'))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"goi_ngo_sen": ["klo_npc_taq_mon_05.png"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-luu-anh-thach.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(LAT_JSON)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body="{}"))
    mo_trang(page, "docs/xuong-video/index.html")
    page.wait_for_timeout(1100)
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-lat-ten="klo_npc_taq_mon_05.png"].taq-album-lat').click()
    page.wait_for_timeout(500)
    hop = page.locator('#phan-goi-mon [data-taq-lat="goi_ngo_sen"]')
    hop.locator("[data-taq-lat-tyle]").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    chup(page, f"xuong-ty-le-video-{rong}x{cao}")
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
    page.wait_for_timeout(500)
    hopx = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    hopx.locator("[data-taq-xtd-tyle]").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    chup(page, f"xuong-ty-le-anh-{rong}x{cao}")
    page.close()


def chup_xuong(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")

    def api_route(route):
        u, m = route.request.url, route.request.method
        if m == "DELETE":
            route.fulfill(status=404, content_type="application/json", body='{"message":"Not Found"}')
        elif m == "PUT":
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"fake"}}')
        elif "/contents/xuong-inbox/taq-mon?ref=main" in u:
            route.fulfill(status=200, content_type="application/json", body="[]")
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api_route)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"goi_ngo_sen": ["klo_npc_taq_mon_05.png"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-luu-anh-thach.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(LAT_JSON)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/luu-anh-thach/**", lambda r: r.fulfill(
        status=200, content_type="video/mp4", body=MP4_GIA))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body="{}"))
    page.on("dialog", lambda d: d.accept())
    mo_trang(page, "docs/xuong-video/index.html")
    page.wait_for_timeout(1100)
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-lat-ten="klo_npc_taq_mon_05.png"].taq-album-lat').click()
    page.wait_for_timeout(500)
    hop = page.locator('#phan-goi-mon [data-taq-lat="goi_ngo_sen"]')
    hop.scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    chup(page, f"xuong-lat-khung-{rong}x{cao}")

    # Xoá hàng loạt khi GitHub trả 404 → thẻ tiến trình báo "đồng bộ", không bóp dọc tên file.
    page.evaluate("XGProg.dong()")
    for clip in ("lat_05_01.mp4", "lat_05_02.webm"):
        hop.locator(f'[data-taq-lat-clip="{clip}"] .taq-album-tick').click()
    page.wait_for_timeout(200)
    hop.locator(".taq-album-btn-del").click()
    page.wait_for_timeout(1500)
    chup(page, f"xuong-lat-xoa-404-{rong}x{cao}")
    page.close()


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: ImLang(*a, directory=ROOT, **k))
    PORT = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True,
                                        executable_path=os.environ.get("CHROMIUM", "/usr/bin/chromium"),
                                        args=["--no-sandbox"])
            for rong, cao in ((390, 844), (1280, 800)):
                chup_game(browser, rong, cao)
                chup_xtd(browser, rong, cao)
                chup_ty_le(browser, rong, cao)
                chup_xuong(browser, rong, cao)
            browser.close()
        print("OK: ảnh kiểm chứng Lưu Ảnh Thạch + 404 ở", os.path.relpath(RA, ROOT))
    finally:
        server.shutdown()
