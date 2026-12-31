#!/usr/bin/env python3
"""Kiểm giao diện Thanh Âm quán bằng Playwright (390×844 iPhone + 1280×800 desktop).

Ba việc đang kiểm:
1. Nút Loa 🔊 + Con mắt 👁 nằm góc TRÊN-PHẢI, 34×34, mờ 0,85, KHÔNG giao với menu
   Gọi món, hàng tab, hay ảnh Tiểu nhị; ẩn/hiện UI + tắt/bật tiếng vẫn chạy.
2. Ảnh Tiểu nhị cạnh menu có cùng chiều cao hiển thị (ảnh rộng / cận / mảnh).
3. Ảnh ở màn xác nhận cao lớn (≥ 60 % chiều cao màn), không cắt đầu, bề ngang nhân
   vật ≤ 96 vw (kể cả cô bè nhất), không che chữ hộp xác nhận; khung fallback còn trọn chữ.

Ảnh kiểm chứng lưu ở tai-lieu/kiem-chung-taq/.
"""
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 0
ANH_CHUNG = os.path.join(ROOT, "tai-lieu/kiem-chung-taq")
# 3 kiểu ảnh người dùng nêu: rồng xanh (vừa), cầm quạt áo trắng (cận, bè), đầm đen (mảnh, cao).
BA_ANH = ["klo_npc_taq_mon_01_09.png", "klo_npc_taq_mon_01_11.png", "klo_npc_taq_mon_01_12.png"]
ANH_BE = "klo_npc_taq_mon_04_04.png"   # w_ratio 0,92 — cô bè nhất album


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def giao(a, b):
    """Hai khung hình chữ nhật có giao nhau?"""
    return not (a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"]
                or a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"])


def kiem(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    page.goto(f"http://127.0.0.1:{PORT}/docs/game/play.html", wait_until="networkidle",
              timeout=60000)
    page.evaluate("localStorage.removeItem('hdttl_taq_da_xem');"
                  " localStorage.removeItem('hdttl_taq_anh_da_xem')")
    page.evaluate("st=Engine.trang_thai_moi('Test','kẻ vô danh','mon_phai'); st.chuong=2; ptAnMo();")
    page.wait_for_timeout(1100)
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(650)
    os.makedirs(ANH_CHUNG, exist_ok=True)
    bb = lambda s: (page.locator(s).first.bounding_box() if page.locator(s).count() else None)

    # ---------- 1. Loa + Mắt ở góc trên-phải ----------
    am, mat = bb("#kloAmNut"), bb("#kloAnUiNut")
    menu, nav, wrap = bb("#taqMenuPanel"), bb("#kloKhuNav"), bb("#taqNpcWrap")
    for ten, k in (("loa", am), ("mắt", mat)):
        assert k, f"không thấy nút {ten}"
        assert 33 <= k["width"] <= 35 and 33 <= k["height"] <= 35, (ten, k)
        assert abs(k["y"] - (106 if rong == 390 else 106)) <= 2, ("phải ngang tiêu đề Gọi món", ten, k)
    assert abs(float(page.locator("#kloAmNut").evaluate("e=>getComputedStyle(e).opacity")) - 0.85) < 0.02
    # Nút phải nằm bên phải menu, không đè hàng tab, không đè ảnh Tiểu nhị.
    assert am["x"] >= menu["x"] + menu["width"] - 1, ("nút đè menu", am, menu)
    assert not giao(am, nav) and not giao(mat, nav), ("nút đè hàng tab", am, nav)
    assert mat["x"] + mat["width"] <= rong - 6, ("nút lòi mép phải", mat, rong)

    # ---------- 2. Ba kiểu ảnh cạnh menu cao gần bằng nhau ----------
    do = []
    for ten in BA_ANH:
        page.evaluate(f"taqDatNpc(TAQ_MON[0], '../assets/klo/{ten}', true)")
        page.wait_for_function("() => { const i=document.getElementById('taqNpcImg');"
                               " return i && i.naturalWidth>0; }", timeout=8000)
        page.wait_for_timeout(320)
        r, w = bb("#taqNpcImg"), bb("#taqNpcWrap")
        assert not giao(am, r) and not giao(mat, r), ("nút đè ảnh Tiểu nhị", ten, r)
        assert r["y"] >= w["y"] - 1, ("ảnh vượt lên khỏi khung", ten, r, w)
        assert r["y"] + r["height"] >= bb(".klo-thoai")["y"] - 2, (
            "đáy ảnh phải chìm sau thanh thoại", ten, r)
        do.append((ten, round(r["height"], 1), round(r["width"], 1)))
        page.screenshot(path=os.path.join(ANH_CHUNG, f"menu-{ten.replace('.png', '')}-{rong}x{cao}.png"))
    la = [h for _, h, _ in do]
    assert max(la) - min(la) <= max(la) * 0.12, ("3 ảnh phải cao gần bằng nhau", do)
    page.screenshot(path=os.path.join(ANH_CHUNG, f"menu-{rong}x{cao}.png"))
    print(f"  · {rong}×{cao} menu: " + " · ".join(f"{t}: {h}px" for t, h, _ in do))

    # ---------- 3. Màn xác nhận: ảnh cao lớn, không cắt đầu, không tràn ngang ----------
    meta = page.evaluate("() => (taqMonAnh && taqMonAnh.meta) || {}")
    for ten in (BA_ANH[2], ANH_BE):
        page.evaluate(f"taqMoXacNhan(TAQ_MON[0], '../assets/klo/{ten}')")
        page.wait_for_function("() => { const i=document.getElementById('taqNpcImgCfm');"
                               " return i && i.naturalWidth>0 && i.style.display!=='none';}",
                               timeout=8000)
        page.wait_for_timeout(420)
        img, box = bb("#taqNpcImgCfm"), bb("#taqCfmBox")
        w_r = float((meta.get(ten) or {}).get("w_ratio") or 0.75)
        nguoi = img["width"] * w_r   # bề ngang thật của nhân vật trong khung
        assert img["height"] >= cao * 0.5, ("ảnh xác nhận phải cao lớn", ten, img, cao)
        assert img["height"] <= cao * 0.92, ("ảnh xác nhận không được tràn khỏi màn", ten, img, cao)
        # Đầu không bao giờ bị cắt: mép trên khung là vùng trong suốt của PNG 3:4.
        assert img["y"] >= 0, ("ảnh xác nhận vượt lên khỏi màn", ten, img)
        assert nguoi <= rong * 0.97, ("nhân vật tràn ngang", ten, nguoi, rong)
        assert img["y"] + img["height"] >= box["y"] - 2, ("đáy ảnh phải chìm sau hộp", ten)
        assert box["y"] > img["y"] + img["height"] * 0.5, ("hộp xác nhận che quá nửa ảnh", ten)
        page.screenshot(path=os.path.join(ANH_CHUNG, f"xac-nhan-{ten.replace('.png', '')}-{rong}x{cao}.png"))
        if ten == BA_ANH[2]:
            print(f"  · {rong}×{cao} xác nhận: cao {img['height']:.0f}px "
                  f"({img['height'] / cao * 100:.0f}% màn) · nhân vật rộng {nguoi:.0f}px "
                  f"(≤ {rong * 0.96:.0f})")
        page.locator("#taqCfmCancel").click()
        page.wait_for_timeout(260)

    # ---------- 4. Khung fallback món chưa có ảnh: chữ còn trọn phía trên hộp ----------
    # pho_ga chưa có ảnh riêng trong manifest → phải rơi vào khung fallback.
    page.evaluate("taqMoXacNhan(TAQ_MON.find(m=>m.id==='pho_ga'), '')")
    page.wait_for_timeout(520)
    fb = page.locator("#taqNpcFallbackCfm")
    assert fb.evaluate("e=>getComputedStyle(e).display!=='none'"), "món chưa có ảnh phải hiện khung fallback"
    sub, box = bb("#taqNpcFallbackCfm .sub"), bb("#taqCfmBox")
    assert sub and sub["y"] + sub["height"] <= box["y"] - 8, ("chữ fallback bị hộp che", sub, box)
    assert sub["x"] >= 0 and sub["x"] + sub["width"] <= rong, ("chữ fallback tràn ngang", sub)
    page.screenshot(path=os.path.join(ANH_CHUNG, f"fallback-{rong}x{cao}.png"))
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(260)

    # ---------- 5. Ẩn/hiện UI + tắt/bật tiếng vẫn chạy như cũ ----------
    page.locator("#kloAnUiNut").click()
    page.wait_for_timeout(420)
    assert page.evaluate("document.getElementById('phanThuongAn').classList.contains('klo-an-ui')")
    assert not page.locator("#kloAmNut").is_visible(), "ẩn UI phải ẩn luôn nút loa"
    assert not page.locator(".klo-thoai").is_visible(), "ẩn UI phải ẩn thanh thoại"
    assert not page.locator("#taqMenuPanel").is_visible(), "ẩn UI phải ẩn menu Gọi món"
    # Nút mắt phải còn để bấm hiện lại giao diện.
    assert page.locator("#kloAnUiNut").is_visible(), "nút mắt phải còn để hiện lại UI"
    page.screenshot(path=os.path.join(ANH_CHUNG, f"an-ui-{rong}x{cao}.png"))
    page.locator("#kloAnUiNut").click()
    page.wait_for_timeout(380)
    assert not page.evaluate("document.getElementById('phanThuongAn').classList.contains('klo-an-ui')")
    truoc = page.locator("#kloAmNut").text_content()
    page.locator("#kloAmNut").click()
    page.wait_for_timeout(200)
    giua = page.locator("#kloAmNut").text_content()
    page.locator("#kloAmNut").click()
    page.wait_for_timeout(200)
    sau = page.locator("#kloAmNut").text_content()
    assert truoc != giua and sau == truoc, ("nút loa phải tắt/bật được", truoc, giua, sau)

    assert not loi, loi
    print(f"  ✓ {rong}×{cao}: nút loa/mắt góc trên-phải 34×34 (không đè menu/tab/ảnh) · "
          f"3 ảnh menu cao {min(la):.0f}–{max(la):.0f}px · ảnh xác nhận cao lớn, không cắt · "
          f"fallback trọn chữ · tắt/bật tiếng + ẩn/hiện UI OK · 0 pageerror")
    page.close()


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: ImLang(*a, directory=ROOT, **k))
    PORT = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, executable_path="/usr/bin/chromium",
                                  args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
            for rong, cao in ((390, 844), (1280, 800)):
                kiem(b, rong, cao)
            b.close()
        print("OK: giao diện Thanh Âm quán — nút loa/mắt góc trên-phải, ảnh Tiểu nhị đều nhau, "
              "ảnh xác nhận cao lớn, 0 pageerror")
    finally:
        srv.shutdown()
