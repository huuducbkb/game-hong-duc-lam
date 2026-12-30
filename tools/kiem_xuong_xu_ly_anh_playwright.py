#!/usr/bin/env python3
"""Kiểm tra thật phần xử lý ảnh của Xưởng video (Khoái Lạc Oa / Xuân Thu Đồ):

- ảnh up vào Xuân Thu Đồ được xoá dải watermark ở đáy + làm nét trước khi đẩy lên GitHub;
- giữ nguyên độ phân giải ảnh HD (không thu nhỏ), ảnh nhỏ mới phóng;
- tắt ô 🧽 Xoá watermark thì dải đáy giữ nguyên;
- mỗi tranh đã có trong lưới có nút ✨ xử lý lại (ghi đè đúng đường dẫn, không đổi manifest);
- 0 pageerror ở 390×844 và 1280×800.
"""
import base64
import json
import os
import struct
import tempfile
import threading
import zlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 0

PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c6300010000050001"
    "1d0d0b2a0000000049454e44ae426082")


def tao_png(rong, cao, mau_nen=(60, 120, 90), mau_dai=(220, 30, 30), dai=0.07):
    """PNG RGB thật: nền chuyển sắc + dải 'watermark' đỏ ở đáy."""
    hang = []
    vach = int(cao * (1 - dai))
    for y in range(cao):
        d = bytearray([0])
        for x in range(rong):
            if y >= vach:
                d += bytes(mau_dai)
            else:
                lech = (x * 40) // max(1, rong)
                d += bytes((min(255, mau_nen[0] + lech), mau_nen[1], mau_nen[2] - lech // 2))
        hang.append(bytes(d))
    raw = b"".join(hang)

    def khuc(loai, du):
        return struct.pack(">I", len(du)) + loai + du + struct.pack(">I", zlib.crc32(loai + du))

    return (b"\x89PNG\r\n\x1a\n"
            + khuc(b"IHDR", struct.pack(">IIBBBBB", rong, cao, 8, 2, 0, 0, 0))
            + khuc(b"IDAT", zlib.compress(raw, 6))
            + khuc(b"IEND", b""))


def doc_png(du):
    """Đọc PNG 8-bit không interlace → (rong, cao, so_kenh, các dòng)."""
    assert du[:8] == b"\x89PNG\r\n\x1a\n", "không phải PNG"
    i, rong, cao, idat, kenh = 8, 0, 0, b"", 3
    while i < len(du):
        dai = struct.unpack(">I", du[i:i + 4])[0]
        loai = du[i + 4:i + 8]
        du_lieu = du[i + 8:i + 8 + dai]
        if loai == b"IHDR":
            rong, cao = struct.unpack(">II", du_lieu[:8])
            assert du_lieu[8] == 8, "chỉ đọc PNG 8-bit"
            assert du_lieu[9] in (2, 6), "chỉ đọc PNG RGB/RGBA"
            kenh = 3 if du_lieu[9] == 2 else 4
        elif loai == b"IDAT":
            idat += du_lieu
        i += 12 + dai
    raw = zlib.decompress(idat)
    buoc = rong * kenh
    anh = []

    def paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    truoc = bytearray(buoc)
    for y in range(cao):
        loc = raw[y * (buoc + 1)]
        dong = bytearray(raw[y * (buoc + 1) + 1:(y + 1) * (buoc + 1)])
        for x in range(buoc):
            a = dong[x - kenh] if x >= kenh else 0
            b = truoc[x]
            c = truoc[x - kenh] if x >= kenh else 0
            if loc == 1:
                dong[x] = (dong[x] + a) & 0xFF
            elif loc == 2:
                dong[x] = (dong[x] + b) & 0xFF
            elif loc == 3:
                dong[x] = (dong[x] + (a + b) // 2) & 0xFF
            elif loc == 4:
                dong[x] = (dong[x] + paeth(a, b, c)) & 0xFF
        truoc = dong
        anh.append(bytes(dong))
    return rong, cao, kenh, anh


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def kiem(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
    gui, gui_body = [], []

    def api_route(route):
        u, m = route.request.url, route.request.method
        if m == "PUT":
            gui.append(u)
            gui_body.append(route.request.post_data or "")
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"fake"}}')
        elif m == "DELETE":
            route.fulfill(status=200, content_type="application/json", body="{}")
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api_route)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"goi_ngo_sen": ["klo_npc_taq_mon_05.png"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps({"klo_npc_taq_mon_05.png": ["xtd_05_01.png"]})))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**",
               lambda r: r.fulfill(status=200, content_type="image/png", body=PNG_1PX))
    page.goto(f"http://127.0.0.1:{PORT}/docs/xuong-video/index.html", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(900)

    # 1. Khung Xuân Thu Đồ có hàng tuỳ chọn xử lý ảnh.
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
    page.wait_for_timeout(300)
    hop = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    assert hop.is_visible()
    assert hop.locator("[data-taq-xtd-wm]").is_checked(), "mặc định phải bật xoá watermark"
    assert hop.locator("[data-taq-xtd-net]").is_checked(), "mặc định phải bật làm nét"
    assert hop.locator("[data-taq-xtd-dai]").input_value() == "7"
    assert hop.locator(".taq-album-xu-ly").count() == 1, "mỗi tranh phải có nút ✨ xử lý lại"

    # 2. Up 1 ảnh HD có dải watermark đỏ ở đáy → ảnh lên GitHub đã sạch dải, vẫn 1200×1600.
    tmp = tempfile.mkdtemp()
    f = os.path.join(tmp, "tranh-co-watermark.png")
    with open(f, "wb") as fh:
        fh.write(tao_png(1200, 1600))
    hop.locator("input[data-taq-xtd-input]").set_input_files([f])
    page.wait_for_function("() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                           ".innerText.indexOf('Đã úp xong') >= 0", timeout=30000)
    up = [(u, b) for u, b in zip(gui, gui_body) if "/xuan-thu-do/" in u]
    assert len(up) == 1, up
    assert up[0][0].endswith("/xtd_05_02.png"), ("ảnh xử lý phải lưu .png", up[0][0])
    body = json.loads(up[0][1])
    anh = base64.b64decode(body["content"])
    w, h, kenh, dong = doc_png(anh)
    assert (w, h) == (1200, 1600), ("phải giữ nguyên độ phân giải HD", w, h)
    day = dong[h - 1]
    for x in range(0, w, 97):
        r, g, b = day[x * kenh:x * kenh + 3]
        assert not (r > 150 and g < 90 and b < 90), ("dải watermark đỏ còn sót ở đáy", x, (r, g, b))
    giua = dong[h // 2]
    assert any(giua[x * kenh] > 40 for x in range(0, w, 97)), "ảnh không được thành trắng/xám trơn"

    # 3. Tắt 🧽 Xoá watermark → dải đỏ giữ nguyên (công tắc có tác dụng).
    hop.locator("[data-taq-xtd-wm]").uncheck()
    page.wait_for_timeout(150)
    f2 = os.path.join(tmp, "tranh-giu-watermark.png")
    with open(f2, "wb") as fh:
        fh.write(tao_png(1200, 1600))
    hop.locator("input[data-taq-xtd-input]").set_input_files([f2])
    page.wait_for_function("() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                           ".innerText.indexOf('Đã úp xong') >= 0", timeout=30000)
    up2 = [(u, b) for u, b in zip(gui, gui_body) if u.endswith("/xtd_05_03.png")]
    assert up2, [u for u, _ in zip(gui, gui_body)]
    w2, h2, k2, dong2 = doc_png(base64.b64decode(json.loads(up2[0][1])["content"]))
    r, g, b = dong2[h2 - 1][:3]
    assert r > 150 and g < 90 and b < 90, ("tắt xoá watermark thì phải giữ dải đỏ", (r, g, b))
    hop.locator("[data-taq-xtd-wm]").check()
    page.wait_for_timeout(150)

    # 4. Nút ✨ xử lý lại: ghi đè đúng đường dẫn tranh cũ, không đụng manifest.
    n_man = len([u for u in gui if u.endswith("taq-xuan-thu-do.json")])
    hop.locator('[data-taq-xtd-anh="xtd_05_01.png"] .taq-album-xu-ly').click()
    page.wait_for_function("() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                           ".innerText.indexOf('Đã xử lý lại') >= 0", timeout=30000)
    assert any(u.endswith("/xtd_05_01.png") for u in gui), [u for u in gui if "xuan-thu-do" in u]
    assert len([u for u in gui if u.endswith("taq-xuan-thu-do.json")]) == n_man, (
        "xử lý lại không được ghi manifest")

    # 5. Ảnh nhỏ (<1200 px) được phóng 1,5× để không mờ trên màn hình lớn.
    f3 = os.path.join(tmp, "tranh-nho.png")
    with open(f3, "wb") as fh:
        fh.write(tao_png(400, 520))
    hop.locator("input[data-taq-xtd-input]").set_input_files([f3])
    page.wait_for_function("() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                           ".innerText.indexOf('Đã úp xong') >= 0", timeout=30000)
    up3 = [(u, b) for u, b in zip(gui, gui_body) if "/xuan-thu-do/" in u and u.endswith(".png")]
    w3, h3, _, _ = doc_png(base64.b64decode(json.loads(up3[-1][1])["content"]))
    assert (w3, h3) == (600, 780), ("ảnh nhỏ phải phóng 1,5×", w3, h3)

    assert not loi, loi
    print(f"  ✓ xưởng xử lý ảnh {rong}×{cao}: xoá dải watermark đáy · giữ HD 1200×1600 · "
          "tắt công tắc thì giữ nguyên · phóng 1,5× ảnh nhỏ · ✨ xử lý lại không ghi manifest · 0 pageerror")
    page.close()


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: ImLang(*a, directory=ROOT, **k))
    PORT = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, executable_path="/usr/bin/chromium",
                                  args=["--no-sandbox"])
            for rong, cao in ((390, 844), (1280, 800)):
                kiem(b, rong, cao)
            b.close()
        print("OK: Xưởng xử lý ảnh — xoá watermark dải đáy + làm nét, giữ HD, ✨ xử lý lại, 0 pageerror")
    finally:
        srv.shutdown()
