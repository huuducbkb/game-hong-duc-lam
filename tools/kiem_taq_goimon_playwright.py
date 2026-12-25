#!/usr/bin/env python3
"""Kiểm tra thật Thanh Âm quán: trừ linh thạch, HUD nguồn/playlist, Xưởng video."""
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def mo_trang(page, duong_dan):
    page.goto(f"http://127.0.0.1:{PORT}/{duong_dan}", wait_until="networkidle", timeout=60000)


def vao_quan(page):
    page.evaluate("localStorage.removeItem('hdttl_taq_da_xem')")
    page.evaluate("st=Engine.trang_thai_moi('Test','kẻ vô danh','mon_phai'); st.chuong=2; ptAnMo();")
    page.wait_for_timeout(900)
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(150)


def kiem_tra_kich_thuoc(page, nhan):
    hud = page.locator(".taq-vid-hud").bounding_box()
    feed = page.locator("#taqVidFeed").bounding_box()
    iframe = page.locator("#taqVidFeed iframe").first.bounding_box()
    assert hud["y"] + hud["height"] <= feed["y"] + 0.5, (nhan, hud, feed)
    assert iframe["y"] >= feed["y"] - 0.5, (nhan, iframe, feed)
    assert hud["height"] <= 53, (nhan, hud)
    return hud, feed


def chay_viewport(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    mo_trang(page, "docs/game/play.html")
    vao_quan(page)

    assert page.locator("#kloLinhThach").text_content() == "10000"
    page.locator(".taq-dish").nth(1).click()
    page.wait_for_timeout(400)
    assert page.locator("#kloLinhThach").text_content() == "9997", "món 3 LT phải còn 9997"
    assert json.loads(page.evaluate("localStorage.getItem('hdttl_phien')"))["linh_thach"] == 9997
    assert page.locator("#taqVidDem").text_content().startswith("Nguồn 1/")
    assert "playlist" in page.locator("#taqVidNote").text_content()
    assert "video đơn" in page.locator("#taqVidNote").text_content()
    ms = page.evaluate("""() => ({
      has: 'mediaSession' in navigator,
      title: navigator.mediaSession && navigator.mediaSession.metadata
        ? navigator.mediaSession.metadata.title : '',
      jsapi: (document.querySelector('#taqVidFeed iframe') || {}).src || ''
    })""")
    assert ms["has"], "Chromium phải có Media Session"
    assert "Bánh Đậu Xanh" in ms["title"], ms
    assert "enablejsapi=1" in ms["jsapi"], ms
    assert page.evaluate("taqNguon('https://x.test/a.mp3').kind") == "audio"
    assert page.evaluate("taqNguon('https://x.test/a.m4a').kind") == "audio"
    assert page.evaluate("taqNguon('https://x.test/a.mp4').kind") == "video"
    playlist_src = page.evaluate("taqNguon('https://youtube.com/playlist?list=PL123abc').src")
    assert "videoseries?list=PL123abc" in playlist_src and "enablejsapi=1" in playlist_src
    ms_audio = page.evaluate("""() => {
      const a = document.createElement('audio');
      a.src = '/docs/assets/klo-am/klo_am_taq_nen.mp3';
      a.setAttribute('playsinline', '');
      taqCapNhatMediaSession('Thử audio', 0, 1, a);
      return navigator.mediaSession.metadata.title;
    }""")
    assert ms_audio == "Thử audio (1/1)", ms_audio
    kiem_tra_kich_thuoc(page, f"{rong}x{cao}")

    page.evaluate("taqDongVideo()")
    page.wait_for_timeout(100)
    page.locator(".taq-dish").nth(1).click()
    page.wait_for_timeout(300)
    assert page.locator("#kloLinhThach").text_content() == "9997", "mở lại không được trừ"

    page.evaluate("taqDongVideo(); st.linh_thach=2; kloCapNhatVi();")
    page.wait_for_timeout(100)
    page.locator(".taq-dish").nth(2).click()
    page.wait_for_timeout(250)
    assert page.locator("#kloLinhThach").text_content() == "2"
    assert page.locator("#taqVidModal").evaluate("e=>e.classList.contains('hidden')")
    thong_bao = page.locator("#kloThoaiChu").text_content()
    assert "cần 4 LT" in thong_bao and "đang có 2 LT" in thong_bao, thong_bao

    page.evaluate("st.linh_thach=100; kloCapNhatVi();")
    page.wait_for_timeout(100)
    page.locator(".taq-dish").nth(4).click()
    page.wait_for_timeout(400)
    assert page.locator("#kloLinhThach").text_content() == "80", "món 20 LT phải còn 80"
    assert page.locator("#taqVidDem").text_content().startswith("Nguồn 1/")
    assert "video đơn" in page.locator("#taqVidNote").text_content()
    sub = page.locator(".taq-vid-sub").evaluate("e=>[e.clientWidth,e.scrollWidth]")
    assert sub[1] <= sub[0] + 1, ("HUD bị cắt", sub)
    kiem_tra_kich_thuoc(page, f"{rong}x{cao} đặc biệt")
    assert not loi, loi
    page.close()


def kiem_xuong(browser):
    page = browser.new_context(viewport={"width": 390, "height": 844}).new_page()
    mo_trang(page, "docs/xuong-video/index.html")
    page.wait_for_timeout(600)
    page.fill("#taq-kho-thuong", "\n".join([
        "https://youtube.com/playlist?list=PL123abc&playnext=1",
        "https://youtube.com/playlist?list=PL999xyz&playnext=1",
        "https://youtu.be/abcdefghijk",
    ]))
    page.wait_for_timeout(200)
    chu = page.locator('[data-taq-kho-dem="kho_thuong"]').inner_text()
    assert "3 mục nguồn hợp lệ" in chu, chu
    assert "YouTube 1 (Playlist 2)" in chu, chu
    assert "nhiều bài trong 1 khung" in chu, chu
    assert "1 video đơn/liên kết khác" in chu, chu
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
            kiem_xuong(browser)
            browser.close()
        print("OK: trừ linh thạch, không trừ lặp, HUD nguồn/playlist, Xưởng video")
    finally:
        server.shutdown()
