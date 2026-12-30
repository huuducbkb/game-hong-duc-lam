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


def _chu(dong, rong, cao, x, y, so_chu, mau=(250, 250, 250)):
    """Vẽ một dòng 'chữ' gồm các vạch mảnh (giống watermark chữ) vào mảng dòng."""
    o = 9
    for c in range(so_chu):
        cx = x + c * o
        for dx in (0, 4):
            for dy in range(10):
                px, py = cx + dx, y + dy
                if 0 <= px < rong - 1 and 0 <= py < cao:
                    dong[py][px * 3:px * 3 + 6] = bytes(mau) * 2


def tao_png_nhieu(rong, cao, bien=14, seed=12345):
    """PNG RGB: nền chuyển sắc + hạt nhiễu từng điểm (giống vải/da) — để đo 'vá không nhoè'."""
    trang = 0x9E3779B9
    hang = []
    for y in range(cao):
        d = bytearray([0])
        for x in range(rong):
            lech = (x * 40) // max(1, rong)
            r, g, b = 70 + lech, 110 - lech // 3, 130 - lech // 2
            for _ in range(3):
                seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                nhieu = ((seed >> 16) % (bien * 2 + 1)) - bien
                if _ == 0:
                    r += nhieu
                elif _ == 1:
                    g += nhieu
                else:
                    b += nhieu
            d += bytes((max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))
        hang.append(bytes(d))
    raw = b"".join(hang)

    def khuc(loai, du):
        return struct.pack(">I", len(du)) + loai + du + struct.pack(">I", zlib.crc32(loai + du))

    return (b"\x89PNG\r\n\x1a\n"
            + khuc(b"IHDR", struct.pack(">IIBBBBB", rong, cao, 8, 2, 0, 0, 0))
            + khuc(b"IDAT", zlib.compress(raw, 6))
            + khuc(b"IEND", b""))


def tao_png_vet(rong, cao, vet):
    """PNG RGB: nền chuyển sắc + các vết 'watermark chữ' trắng ở vị trí tuỳ ý.

    vet = [(x, y, số_chữ), ...] — mỗi vết cao 10 px, rộng 9 px/chữ.
    """
    dong = []
    for y in range(cao):
        d = bytearray()
        for x in range(rong):
            lech = (x * 40) // max(1, rong)
            d += bytes((min(255, 60 + lech), 120, 90 - lech // 2))
        dong.append(d)
    for x, y, so_chu in vet:
        _chu(dong, rong, cao, x, y, so_chu)
    raw = b"".join(b"\x00" + bytes(d) for d in dong)

    def khuc(loai, du):
        return struct.pack(">I", len(du)) + loai + du + struct.pack(">I", zlib.crc32(loai + du))

    return (b"\x89PNG\r\n\x1a\n"
            + khuc(b"IHDR", struct.pack(">IIBBBBB", rong, cao, 8, 2, 0, 0, 0))
            + khuc(b"IDAT", zlib.compress(raw, 6))
            + khuc(b"IEND", b""))


def tao_png_chu_sang(rong, cao, x, y, so_chu):
    """Nền SÁNG mờ (như tranh sương) + chữ trắng mảnh: ca bản cũ bỏ cuộc vì mặt nạ >45%."""
    dong = []
    for yy in range(cao):
        d = bytearray()
        for xx in range(rong):
            v = 190 + (xx * 30) // max(1, rong)
            d += bytes((v, v, min(255, v + 6)))
        dong.append(d)
    _chu(dong, rong, cao, x, y, so_chu)
    raw = b"".join(b"\x00" + bytes(d) for d in dong)

    def khuc(loai, du):
        return struct.pack(">I", len(du)) + loai + du + struct.pack(">I", zlib.crc32(loai + du))

    return (b"\x89PNG\r\n\x1a\n"
            + khuc(b"IHDR", struct.pack(">IIBBBBB", rong, cao, 8, 2, 0, 0, 0))
            + khuc(b"IDAT", zlib.compress(raw, 6))
            + khuc(b"IEND", b""))


def con_sang(dong, kenh, x0, y0, x1, y1, nguong=185):
    """Còn điểm gần trắng trong vùng? (dùng để biết watermark đã bị xoá chưa)"""
    for y in range(max(0, y0), min(len(dong), y1)):
        d = dong[y]
        for x in range(max(0, x0), min(len(d) // kenh, x1)):
            r, g, b = d[x * kenh:x * kenh + 3]
            if r > nguong and g > nguong and b > nguong:
                return True
    return False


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
    anh_that = tao_png_vet(600, 900, [(40, 780, 13), (400, 30, 12)])

    def xtd_route(r):
        if r.request.url.split("?")[0].endswith("/xtd_05_01.png"):
            r.fulfill(status=200, content_type="image/png", body=anh_that)
        else:
            r.fulfill(status=200, content_type="image/png", body=PNG_1PX)

    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", xtd_route)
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
    assert hop.locator("[data-taq-xtd-dai]").input_value() == "0", "dải đáy mặc định 0 (đã tự dò vết)"
    assert hop.locator(".taq-album-xu-ly").count() == 1, "mỗi tranh phải có nút ✨ xử lý lại"

    # 2. Up ảnh HD có 3 vết watermark lệch chỗ → KHÔNG tự đoán xoá (an toàn), vẫn 1200×1600.
    tmp = tempfile.mkdtemp()
    vet = [(20, 16, 14), (24, 1600 - 70, 18), (1200 - 170, 1600 - 60, 16)]
    f = os.path.join(tmp, "tranh-3-vet.png")
    with open(f, "wb") as fh:
        fh.write(tao_png_vet(1200, 1600, vet))
    hop.locator("input[data-taq-xtd-input]").set_input_files([f])
    page.wait_for_function("() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                           ".innerText.indexOf('Đã úp xong') >= 0", timeout=30000)
    up = [(u, b) for u, b in zip(gui, gui_body) if "/xuan-thu-do/" in u]
    assert len(up) == 1, up
    assert up[0][0].endswith("/xtd_05_02.png"), ("ảnh xử lý phải lưu .png", up[0][0])
    w, h, kenh, dong = doc_png(base64.b64decode(json.loads(up[0][1])["content"]))
    assert (w, h) == (1200, 1600), ("phải giữ nguyên độ phân giải HD", w, h)
    for x, y, so_chu in vet:
        assert con_sang(dong, kenh, x - 2, y - 2, x + so_chu * 9 + 2, y + 12), (
            "không được tự đoán xoá vết khi chưa xem (dễ ăn mất chi tiết)", (x, y))
    assert "🧽" in hop.locator("[data-taq-xtd-tt]").inner_text(), "phải nhắc bấm 🧽 khi watermark lệch chỗ"

    # 2b. Dải watermark chạy ngang hết đáy (không phải chữ) → đặt "dải đáy 7" thì mới xoá.
    hop.locator("[data-taq-xtd-dai]").fill("7")
    hop.locator("[data-taq-xtd-dai]").dispatch_event("change")
    page.wait_for_timeout(150)
    f_dai = os.path.join(tmp, "tranh-dai-do.png")
    with open(f_dai, "wb") as fh:
        fh.write(tao_png(1200, 1600))
    hop.locator("input[data-taq-xtd-input]").set_input_files([f_dai])
    page.wait_for_function("() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                           ".innerText.indexOf('Đã úp xong') >= 0", timeout=30000)
    up_dai = [(u, b) for u, b in zip(gui, gui_body) if "/xuan-thu-do/" in u and u.endswith(".png")]
    w_d, h_d, k_d, dong_d = doc_png(base64.b64decode(json.loads(up_dai[-1][1])["content"]))
    day = dong_d[h_d - 1]
    for x in range(0, w_d, 97):
        r, g, b = day[x * k_d:x * k_d + 3]
        assert not (r > 150 and g < 90 and b < 90), ("dải watermark đỏ còn sót ở đáy", x, (r, g, b))
    hop.locator("[data-taq-xtd-dai]").fill("0")
    hop.locator("[data-taq-xtd-dai]").dispatch_event("change")
    page.wait_for_timeout(150)

    # 3. Tắt 🧽 Xoá watermark → dải đỏ giữ nguyên (công tắc có tác dụng).
    hop.locator("[data-taq-xtd-wm]").uncheck()
    page.wait_for_timeout(150)
    f2 = os.path.join(tmp, "tranh-giu-watermark.png")
    with open(f2, "wb") as fh:
        fh.write(tao_png(1200, 1600))
    hop.locator("input[data-taq-xtd-input]").set_input_files([f2])
    page.wait_for_function("() => document.querySelector('[data-taq-xtd=\"goi_ngo_sen\"] [data-taq-xtd-tt]')"
                           ".innerText.indexOf('Đã úp xong') >= 0", timeout=30000)
    up2 = [(u, b) for u, b in zip(gui, gui_body) if "/xuan-thu-do/" in u and u.endswith(".png")][-1:]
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

    # 6. 🧽 khoanh tay: nút góc + kính lúp + kéo khung, rồi xoá đúng vùng đã khoanh.
    hop.locator('[data-taq-xtd-anh="xtd_05_01.png"] .taq-album-wm').click()
    page.wait_for_selector("#taqWmModal:not([hidden])")
    page.wait_for_function("() => {const i=document.querySelector('[data-taq-wm-anh]');"
                           " return i && i.complete && i.naturalWidth>0;}", timeout=15000)
    page.wait_for_timeout(250)
    # 6a. Bấm nút góc ◣ dưới-trái → có ngay 1 khung, nút Xoá bật lên.
    page.locator('#taqWmModal button:has-text("◣ dưới-trái")').click()
    page.wait_for_timeout(120)
    assert "Xoá 1 vùng" in page.locator("#taqWmModal [data-taq-wm-xoa]").inner_text()
    page.locator('#taqWmModal button:has-text("Bỏ hết khung")').click()
    page.wait_for_timeout(120)
    assert "Xoá vùng" == page.locator("#taqWmModal [data-taq-wm-xoa]").inner_text().strip()
    # 6b. 🔎 Xem gần: bật ô phóng to, chọn góc trên-phải, kéo trong ô → khung rơi vào nửa trên-phải.
    page.locator("#taqWmModal [data-taq-wm-lup-nut]").click()
    page.wait_for_selector("#taqWmModal [data-taq-wm-lup]:not([hidden])")
    page.locator('#taqWmModal [data-taq-wm-lup-goc="tr"]').click()
    page.wait_for_timeout(150)
    lc = page.locator("#taqWmModal [data-taq-wm-lup-cv]")
    lc.scroll_into_view_if_needed()
    page.wait_for_timeout(120)
    lb = lc.bounding_box()
    page.mouse.move(lb["x"] + lb["width"] * 0.10, lb["y"] + lb["height"] * 0.15)
    page.mouse.down()
    page.mouse.move(lb["x"] + lb["width"] * 0.55, lb["y"] + lb["height"] * 0.45, steps=5)
    page.mouse.up()
    page.wait_for_timeout(150)
    hop_lup = page.evaluate("() => TAQ_WM.hop")
    assert len(hop_lup) == 1, ("kéo trong ô Xem gần phải tạo đúng 1 khung", hop_lup)
    assert hop_lup[0]["x"] > 0.5 and hop_lup[0]["y"] < 0.25, (
        "kính lúp chọn góc trên-phải thì khung phải nằm ở nửa trên-phải của ảnh", hop_lup)
    page.locator('#taqWmModal button:has-text("Bỏ hết khung")').click()
    page.wait_for_timeout(120)
    # 6c. Kéo khung tay quanh logo dưới-trái rồi xoá.
    cv = page.locator("#taqWmModal [data-taq-wm-vung]")
    bb = cv.bounding_box()
    toa = lambda ix, iy: (bb["x"] + ix / 600 * bb["width"], bb["y"] + iy / 900 * bb["height"])
    x1, y1 = toa(30, 770)
    x2, y2 = toa(175, 832)
    page.mouse.move(x1, y1)
    page.mouse.down()
    page.mouse.move((x1 + x2) / 2, (y1 + y2) / 2, steps=4)
    page.mouse.move(x2, y2, steps=4)
    page.mouse.up()
    page.wait_for_timeout(150)
    nut = page.locator("#taqWmModal [data-taq-wm-xoa]")
    assert "Xoá 1 vùng" in nut.inner_text(), nut.inner_text()
    truoc = len([u for u in gui if u.endswith("/xtd_05_01.png")])
    src_truoc = page.evaluate("() => document.querySelector('[data-taq-wm-anh]').src")
    nut.click()
    page.wait_for_function("() => {const t=document.querySelector('[data-taq-wm-tt]');"
                           " return t && t.innerText.indexOf('Đã xoá')>=0;}", timeout=30000)
    sau = [(u, b) for u, b in zip(gui, gui_body) if u.endswith("/xtd_05_01.png")]
    assert len(sau) == truoc + 1, ("phải ghi đè đúng tranh đã khoanh", len(sau))
    w6, h6, k6, dong6 = doc_png(base64.b64decode(json.loads(sau[-1][1])["content"]))
    assert (w6, h6) == (600, 900), ("khoanh tay phải giữ nguyên kích thước", w6, h6)
    assert not con_sang(dong6, k6, 30, 770, 175, 832), "vùng khoanh tay vẫn còn watermark trắng"
    _, _, _, goc = doc_png(anh_that)
    assert dong6[300][300 * k6:300 * k6 + 3] == goc[300][900:903], "không được đụng vùng ngoài khung"
    # 6d. Xoá xong ảnh LỚN trong hộp phải tự nạp lại + hiện cặp Trước/Sau + nút Hoàn tác
    #     (nếu không, người dùng nhìn ảnh cũ vẫn thấy watermark và tưởng "không xoá được").
    assert page.evaluate("() => document.querySelector('[data-taq-wm-anh]').src") != src_truoc, (
        "ảnh lớn trong hộp phải tự nạp lại sau khi xoá")
    assert page.locator("#taqWmModal [data-taq-wm-sosanh]").is_visible(), "phải hiện cặp ảnh Trước/Sau"
    assert page.locator("#taqWmModal [data-taq-wm-hoantac]").is_visible(), "phải hiện nút Hoàn tác"
    # 6e. Hoàn tác → ghi lại đúng ảnh gốc (byte y hệt).
    page.locator("#taqWmModal [data-taq-wm-hoantac]").click()
    page.wait_for_function("() => document.querySelector('[data-taq-wm-tt]')"
                           ".innerText.indexOf('Đã trả ảnh') >= 0", timeout=30000)
    hoan = [b for u, b in zip(gui, gui_body) if u.endswith("/xtd_05_01.png")]
    assert len(hoan) == truoc + 2, ("hoàn tác phải ghi lại ảnh gốc", len(hoan), truoc)
    assert base64.b64decode(json.loads(hoan[-1])["content"]) == anh_that, (
        "hoàn tác phải trả lại đúng byte ảnh gốc")
    page.locator('#taqWmModal [onclick="taqWmDong()"]').click()
    page.wait_for_timeout(150)

    # 6f. Chữ trắng mảnh trên nền sáng/nhoè (ca bản cũ bỏ cuộc: mặt nạ 48% > ngưỡng 45%) → vẫn xoá sạch.
    anh_sang = tao_png_chu_sang(400, 120, 20, 40, 22)
    kq_sang = page.evaluate("""async ([b64])=>{
        const im=new Image(); im.src='data:image/png;base64,'+b64;
        await new Promise(ok=>{ im.onload=ok; im.onerror=ok; });
        const cv=document.createElement('canvas'); cv.width=im.width; cv.height=im.height;
        const c=cv.getContext('2d'); c.drawImage(im,0,0);
        const xoa=taqXlXoaChu(c,10,30,380,40);
        const d=c.getImageData(0,0,cv.width,cv.height).data;
        let con=0;
        for(let p=0;p<d.length;p+=4){ if(d[p]>243 && d[p+1]>243 && d[p+2]>243) con++; }
        return {xoa:xoa, con:con};
    }""", [base64.b64encode(anh_sang).decode()])
    assert kq_sang["xoa"] is True, ("phải xoá được chữ trắng trên nền sáng", kq_sang)
    assert kq_sang["con"] == 0, ("chữ trắng trên nền sáng vẫn còn", kq_sang)

    # 6g. CHỮ WATERMARK: dán chữ bán trong suốt lên tranh thật → gõ chữ → dò theo mẫu → xoá.
    #     Đo bằng so với BẢN SẠCH: chữ phải mất quá nửa độ lệch, mà vùng vá vẫn còn độ nét.
    kq_chu = page.evaluate("""async ([b64])=>{
        const im=new Image(); im.src='data:image/png;base64,'+b64;
        await new Promise(ok=>{ im.onload=ok; im.onerror=ok; });
        const W=im.width, H=im.height;
        const sach=document.createElement('canvas'); sach.width=W; sach.height=H;
        const sctx=sach.getContext('2d',{willReadFrequently:true}); sctx.drawImage(im,0,0);
        const cv=document.createElement('canvas'); cv.width=W; cv.height=H;
        const c=cv.getContext('2d',{willReadFrequently:true}); c.drawImage(im,0,0);
        const px=Math.round(H*0.028);
        c.save(); c.globalAlpha=0.55; c.fillStyle='#fff';
        c.font='bold '+px+'px system-ui, Arial, sans-serif'; c.textBaseline='middle';
        const chu='lovecutes.com', rong=c.measureText(chu).width;
        const cx=Math.round(W*0.08), cy=Math.round(H*0.91);
        c.fillText(chu,cx,cy); c.restore();
        const hop={x:Math.round(cx-px*2),y:Math.round(cy-px),w:Math.round(rong+px*3),h:Math.round(px*3)};
        const dSach=sctx.getImageData(hop.x,hop.y,hop.w,hop.h).data;
        const lech=(ctx)=>{
          const d=ctx.getImageData(hop.x,hop.y,hop.w,hop.h).data;
          let s=0;
          for(let i=0;i<d.length;i+=4) s+=Math.abs(d[i]-dSach[i])+Math.abs(d[i+1]-dSach[i+1])+Math.abs(d[i+2]-dSach[i+2]);
          return s/(d.length/4)/3;
        };
        const net=(ctx)=>{
          const d=ctx.getImageData(hop.x,hop.y,hop.w,hop.h).data;
          const lu=(q)=>0.299*d[q]+0.587*d[q+1]+0.114*d[q+2];
          let s=0,n=0;
          for(let y=1;y<hop.h-1;y++)for(let x=1;x<hop.w-1;x++){
            const q=(y*hop.w+x)*4;
            const v=4*lu(q)-lu(q-4)-lu(q+4)-lu(q-hop.w*4)-lu(q+hop.w*4);
            s+=v*v; n++;
          }
          return n?s/n:0;
        };
        const lechTruoc=lech(c), netGoc=net(sctx);
        const t0=performance.now();
        const tim=taqXlDoChuToanAnh(cv,chu);
        const msDo=Math.round(performance.now()-t0);
        const t1=performance.now();
        // Giống app: 🎯 dò ra khung chữ rồi mới xoá đúng khung đó.
        const hx=tim.length?Math.max(0,tim[0].x):hop.x, hy=tim.length?Math.max(0,tim[0].y):hop.y;
        const hw=tim.length?tim[0].w:hop.w, hh=tim.length?tim[0].h:hop.h;
        const xoa=taqXlXoaChuTheoMau(c,hx,hy,hw,hh,chu) || taqXlXoaChu(c,hx,hy,hw,hh);
        const msXoa=Math.round(performance.now()-t1);
        return {hop:hop, tim:tim, xoa:xoa, msDo:msDo, msXoa:msXoa,
                lechTruoc:Math.round(lechTruoc*10)/10, lechSau:Math.round(lech(c)*10)/10,
                netSau:Math.round(net(c)), netGoc:Math.round(netGoc)};
    }""", [base64.b64encode(tao_png_nhieu(640, 960)).decode()])
    assert kq_chu["tim"], ("gõ chữ phải dò ra được vùng chữ", kq_chu)
    h0 = kq_chu["hop"]
    tim0 = kq_chu["tim"][0]
    giua_x = tim0["x"] + tim0["w"] / 2
    giua_y = tim0["y"] + tim0["h"] / 2
    assert h0["x"] <= giua_x <= h0["x"] + h0["w"] and h0["y"] <= giua_y <= h0["y"] + h0["h"], (
        "vùng dò được phải nằm đúng chỗ chữ đã dán", tim0, h0)
    assert kq_chu["xoa"], ("phải xoá được (theo mẫu chữ hoặc theo vùng chữ)", kq_chu)
    assert kq_chu["lechSau"] < 0.5 * kq_chu["lechTruoc"], (
        "xoá theo mẫu chữ phải làm chữ mất quá nửa (còn lệch quá nhiều = chưa xoá)", kq_chu)
    assert kq_chu["netSau"] > 0.5 * kq_chu["netGoc"], (
        "vùng vá không được nhoè: độ nét phải còn trên nửa bản gốc", kq_chu)

    # 6h. Nút chuyển ảnh ‹ › trong hộp 🧽 + nhớ chữ đã gõ.
    hop.locator('[data-taq-xtd-anh="xtd_05_01.png"] .taq-album-wm').click()
    page.wait_for_selector("#taqWmModal:not([hidden])")
    page.wait_for_function("() => {const i=document.querySelector('[data-taq-wm-anh]');"
                           " return i && i.complete && i.naturalWidth>0;}", timeout=15000)
    o_chu = page.locator("#taqWmModal [data-taq-wm-chu]")
    o_chu.fill("lovecutes.com")
    page.wait_for_timeout(120)
    assert page.evaluate("() => localStorage.getItem('taq_wm_chu')") == "lovecutes.com", (
        "chữ watermark phải được nhớ lại cho lần sau")
    dem = page.locator("#taqWmModal [data-taq-wm-dem]").inner_text()
    assert "/" in dem and dem.strip().split("/")[0].strip() == "1", ("phải hiện 1 / N ảnh", dem)
    src_a = page.evaluate("() => document.querySelector('[data-taq-wm-anh]').src.split('?')[0]")
    page.locator('#taqWmModal button:has-text("ảnh sau ›")').click()
    page.wait_for_timeout(400)
    src_b = page.evaluate("() => document.querySelector('[data-taq-wm-anh]').src.split('?')[0]")
    assert src_b != src_a, "nút ảnh sau phải chuyển sang ảnh khác"
    dem_b = page.locator("#taqWmModal [data-taq-wm-dem]").inner_text()
    assert dem_b.strip().split("/")[0].strip() == "2", ("đếm ảnh phải nhảy sang 2", dem_b)
    assert page.locator("#taqWmModal [data-taq-wm-chu]").input_value() == "lovecutes.com", (
        "chuyển ảnh phải giữ chữ watermark đã gõ")
    page.locator('#taqWmModal button:has-text("‹ ảnh trước")').click()
    page.wait_for_timeout(400)
    assert page.evaluate("() => document.querySelector('[data-taq-wm-anh]').src.split('?')[0]") == src_a, (
        "nút ảnh trước phải quay lại ảnh cũ")
    # 6i. Thanh tiến trình %: chạy hết phải tới 100 % và báo đã đẩy lên game.
    page.locator('#taqWmModal button:has-text("◣ dưới-trái")').click()
    page.wait_for_timeout(120)
    page.locator("#taqWmModal [data-taq-wm-xoa]").click()
    page.wait_for_function("() => document.querySelector('[data-taq-wm-prog]') && "
                           "!document.querySelector('[data-taq-wm-prog]').hidden && "
                           "document.querySelector('[data-taq-wm-pc]').innerText.indexOf('100') >= 0",
                           timeout=30000)
    assert "GitHub" in page.locator("#taqWmModal [data-taq-wm-prog-nhan]").inner_text(), (
        "tiến trình phải báo đã ghi lên GitHub",
        page.locator("#taqWmModal [data-taq-wm-prog-nhan]").inner_text())
    if page.locator("#taqWmModal [data-taq-wm-hoantac]").is_visible():
        page.locator("#taqWmModal [data-taq-wm-hoantac]").click()
        page.wait_for_function("() => document.querySelector('[data-taq-wm-tt]')"
                               ".innerText.indexOf('Đã trả ảnh') >= 0", timeout=30000)
    page.locator('#taqWmModal [onclick="taqWmDong()"]').click()
    page.wait_for_timeout(150)

    assert not loi, loi
    print(f"  ✓ xưởng xử lý ảnh {rong}×{cao}: không tự đoán xoá watermark lệch chỗ · dải đáy khi đặt 7 · "
          "giữ HD 1200×1600 · tắt công tắc thì giữ nguyên · phóng 1,5× ảnh nhỏ · "
          "✨ xử lý lại không ghi manifest · 🧽 nút góc + kính lúp 4 góc + khoanh tay đúng vùng · ảnh lớn tự nạp lại + Hoàn tác · "
          "xoá được chữ trắng trên nền sáng · gõ chữ watermark thì dò + xoá theo mẫu (không nhoè) · "
          "nút chuyển ảnh ‹ › (nhớ chữ) · thanh tiến trình tới 100 % + báo đã ghi lên GitHub · 0 pageerror")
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
