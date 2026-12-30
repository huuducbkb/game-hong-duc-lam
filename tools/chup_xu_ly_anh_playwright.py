#!/usr/bin/env python3
"""Chụp ảnh kiểm chứng phần xử lý ảnh mới của Xưởng video:
- khung Xuân Thu Đồ có ô 🧽 Xoá watermark / ✨ Làm nét + nút ✨ trên từng tranh;
- ảnh mẫu có dải watermark đỏ ở đáy: trước và sau khi qua Xưởng (lấy đúng bytes PUT lên GitHub).
"""
import base64
import json
import os
import sys
import threading
import zlib
import struct
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(ROOT, "tai-lieu", "kiem-chung-klo")
PORT = 0
PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c6300010000050001"
    "1d0d0b2a0000000049454e44ae426082")


def tao_anh_mau(rong=1200, cao=1600):
    """Ảnh 'tranh' có dải chữ watermark đỏ ở 7% đáy (giả lập watermark thật)."""
    im = Image.new("RGB", (rong, cao))
    px = im.load()
    for y in range(cao):
        for x in range(rong):
            if y > cao * 0.93:
                px[x, y] = (220, 30, 30) if (x // 9 + y // 9) % 2 else (180, 20, 20)
            else:
                px[x, y] = (60 + x * 40 // rong, 120 - y * 30 // cao, 90)
    return im


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def chay():
    os.makedirs(RA, exist_ok=True)
    mau = tao_anh_mau()
    goc = os.path.join("/tmp", "tranh-watermark-goc.png")
    mau.save(goc)
    gui_body = []

    def api_route(route):
        if route.request.method == "PUT":
            gui_body.append((route.request.url, route.request.post_data or ""))
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"fake"}}')
        elif route.request.method == "DELETE":
            route.fulfill(status=200, content_type="application/json", body="{}")
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for rong, cao, ten in ((390, 844, "390"), (1280, 800, "1280")):
            page = b.new_context(viewport={"width": rong, "height": cao}).new_page()
            page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
            page.route("https://api.github.com/**", api_route)
            page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
                status=200, content_type="application/json",
                body=json.dumps({"goi_ngo_sen": ["klo_npc_taq_mon_05.png"]})))
            page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
                status=200, content_type="image/png", body=PNG_1PX))
            page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
                status=200, content_type="application/json",
                body=json.dumps({"klo_npc_taq_mon_05.png": ["xtd_05_01.png"]})))
            page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
                status=200, content_type="image/png", body=PNG_1PX))
            page.goto(f"http://127.0.0.1:{PORT}/docs/xuong-video/index.html",
                      wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(900)
            page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                         '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
            page.wait_for_timeout(400)
            hop = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
            hop.scroll_into_view_if_needed()
            page.wait_for_timeout(200)
            hop.screenshot(path=os.path.join(RA, f"xuong-xu-ly-anh-{ten}.jpg"), type="jpeg", quality=88)

            if ten == "390":
                hop.locator("input[data-taq-xtd-input]").set_input_files([goc])
                page.wait_for_function(
                    "() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                    ".innerText.indexOf('Đã úp xong') >= 0", timeout=40000)
                page.wait_for_timeout(300)
                page.evaluate("XGProg.dong()")
                page.wait_for_timeout(200)
                hop.screenshot(path=os.path.join(RA, "xuong-xu-ly-anh-xong-390.jpg"),
                               type="jpeg", quality=88)
            page.close()
        b.close()

    # Ảnh sau khi qua Xưởng: đúng bytes đã PUT lên GitHub.
    body = json.loads([b for u, b in gui_body
                       if "/xuan-thu-do/" in u and u.endswith(".png")][0])
    anh = base64.b64decode(body["content"])
    sau = os.path.join(RA, "xuong-xoa-watermark-sau.jpg")
    open("/tmp/tranh-sau-xu-ly.png", "wb").write(anh)
    Image.open("/tmp/tranh-sau-xu-ly.png").convert("RGB").save(sau, quality=90)

    # Ảnh trước: cắt cùng khung nhìn (nửa dưới) cho dễ so.
    truoc = mau.copy()
    truoc.crop((0, int(mau.height * 0.80), mau.width, mau.height)).resize(
        (600, int(600 * mau.height * 0.20 / mau.width))).save(
        os.path.join(RA, "xuong-xoa-watermark-truoc.jpg"), quality=90)
    Image.open("/tmp/tranh-sau-xu-ly.png").convert("RGB").crop(
        (0, int(mau.height * 0.80), mau.width, mau.height)).resize(
        (600, int(600 * mau.height * 0.20 / mau.width))).save(
        os.path.join(RA, "xuong-xoa-watermark-sau-dai-day.jpg"), quality=90)
    print("Đã chụp:", os.listdir(RA))


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: ImLang(*a, directory=ROOT, **k))
    PORT = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        chay()
    finally:
        srv.shutdown()
