#!/usr/bin/env python3
"""Kiểm tra thật Xuân Thu Đồ: nút trong hộp xác nhận, trừ 10 LT 1 lần, gallery,
và khu úp/xoá tranh theo từng tiểu nhị trong Xưởng video.
"""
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

# Manifest giả: 05 có 3 tranh, 05_02 có 2 tranh, 06_02 có 1 tranh (thử thiếu tiền).
XTD_JSON = {
    "klo_npc_taq_mon_05.png": ["xtd_05_01.jpg", "xtd_05_02.webp", "xtd_05_03.jpg"],
    "klo_npc_taq_mon_05_02.png": ["xtd_05_02_01.jpg", "xtd_05_02_02.webp"],
    "klo_npc_taq_mon_06_02.png": ["xtd_06_02_01.jpg"],
}
# Manifest giả cho Xưởng video: đường Pages trả nội dung CŨ (3 tranh) để chắc chắn
# trang đọc từ Contents API (2 tranh) chứ không dính cache Pages.
MAN_ANH = {"goi_ngo_sen": ["klo_npc_taq_mon_05.png", "klo_npc_taq_mon_05_02.png"],
           "tra_sen": ["klo_npc_taq_mon_01.png"]}
MAN_XTD = {"klo_npc_taq_mon_05.png": ["xtd_05_01.jpg", "xtd_05_02.jpg"]}

PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c6300010000050001"
    "1d0d0b2a0000000049454e44ae426082")


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def mo_trang(page, duong_dan):
    page.goto(f"http://127.0.0.1:{PORT}/{duong_dan}", wait_until="networkidle", timeout=60000)


def vao_quan(page):
    page.evaluate("st=Engine.trang_thai_moi('Test','kẻ vô danh','mon_phai'); st.chuong=2; ptAnMo();")
    page.wait_for_timeout(900)


def mien_tranh(page):
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json",
        body=json.dumps(XTD_JSON, ensure_ascii=False)))


def kiem_nut_va_gallery(page, rong, cao):
    so_vi = lambda: int(page.locator("#kloLinhThach").text_content())
    assert so_vi() == 10000

    # 1. 4 món thường: KHÔNG có nút Xuân Thu Đồ.
    for i in range(4):
        page.evaluate(f"taqMoXacNhan(TAQ_MON[{i}], '../assets/klo/klo_npc_taq_mon_0{i + 1}.png')")
        page.wait_for_timeout(220)
        assert page.locator("#taqXtdBtn").evaluate("e=>e.hidden") is True, ("món thường không được hiện nút", i)
        assert not page.locator("#taqXtdBtn").is_visible(), ("nút món thường vẫn hiện trên màn hình", i)
        page.locator("#taqCfmCancel").click()
        page.wait_for_timeout(140)

    # 2. Món đặc biệt, tiểu nhị có 3 tranh: nút hiện giá 10 LT, bấm mới trừ.
    page.evaluate("taqMoXacNhan(TAQ_MON[4], '../assets/klo/klo_npc_taq_mon_05.png')")
    page.wait_for_function(
        "() => document.getElementById('taqXtdBtn').textContent.indexOf('-10 LT') >= 0", timeout=5000)
    nut = page.locator("#taqXtdBtn")
    assert nut.evaluate("e=>e.hidden") is False and nut.evaluate("e=>e.disabled") is False
    assert so_vi() == 10000, "mở hộp xác nhận không được trừ tiền"
    hop = page.locator("#taqCfmBox").bounding_box()
    nut_box = nut.bounding_box()
    assert nut_box["y"] >= hop["y"] - 0.5, (nut_box, hop)
    assert nut_box["y"] + nut_box["height"] <= hop["y"] + hop["height"] + 1, (nut_box, hop)
    assert nut_box["x"] >= 0 and nut_box["x"] + nut_box["width"] <= rong + 1, ("nút tràn ngang", nut_box)
    for sel in ("#taqCfmCancel", "#taqCfmOk"):
        b = page.locator(sel).bounding_box()
        assert b["height"] >= 30 and b["width"] >= 60, (sel, b)
    nut.click()
    page.wait_for_timeout(320)
    assert so_vi() == 9990, ("phải trừ đúng 10 LT", so_vi())
    assert not page.locator("#taqXtdModal").evaluate("e=>e.classList.contains('hidden')")
    assert page.locator("#taqXtdDem").inner_text().strip() == "1 / 3", page.locator("#taqXtdDem").inner_text()
    src_truoc = page.locator("#taqNpcImgCfm").get_attribute("src")

    # 2b. CUỘN DỌC: 3 khung tranh xếp dọc, không tràn ngang, nút ▲ ▼ nằm cạnh phải.
    do = page.evaluate("""() => {
      const f = document.getElementById('taqXtdFeed');
      const cs = getComputedStyle(f);
      const slides = Array.from(f.querySelectorAll('.taq-xtd-slide'));
      const truoc = document.getElementById('taqXtdTruoc');
      const sau = document.getElementById('taqXtdSau');
      const r = f.getBoundingClientRect(), rt = truoc.getBoundingClientRect(), rs = sau.getBoundingClientRect();
      return {snapY: cs.scrollSnapType, snapX: cs.scrollSnapAxis || '',
              huong: cs.flexDirection, overflowY: cs.overflowY, overflowX: cs.overflowX,
              so: slides.length,
              chongNhau: slides.map(s => s.getBoundingClientRect().top),
              tranNgang: f.scrollWidth - f.clientWidth,
              glyph: [truoc.textContent.trim(), sau.textContent.trim()],
              truocPhai: rt.right > r.right - 60 && rt.left > r.left + r.width / 2,
              sauPhai: rs.right > r.right - 60 && rs.left > r.left + r.width / 2,
              khongDeNhau: rt.bottom <= rs.top + 0.5 || rs.bottom <= rt.top + 0.5};
    }""")
    assert "y mandatory" in do["snapY"] and "x" not in do["snapY"], ("phải cuộn dọc", do)
    assert do["huong"] == "column" and do["overflowY"] == "auto" and do["overflowX"] == "hidden", do
    assert do["so"] == 3, do
    assert do["chongNhau"] == sorted(do["chongNhau"]), ("khung tranh phải xếp dọc", do["chongNhau"])
    assert do["tranNgang"] <= 1, ("không được tràn ngang", do)
    assert do["glyph"] == ["▲", "▼"], ("nút phải là ▲ ▼", do["glyph"])
    assert do["truocPhai"] and do["sauPhai"] and do["khongDeNhau"], ("nút phải gọn cạnh phải, không đè nhau", do)

    # 3. Lướt xuống tranh 2 rồi đóng: về đúng hộp xác nhận, đúng tiểu nhị, giá 0 LT.
    page.locator("#taqXtdSau").click()
    page.wait_for_timeout(700)
    assert page.locator("#taqXtdDem").inner_text().strip() == "2 / 3", page.locator("#taqXtdDem").inner_text()
    cuon = page.evaluate("() => { const f = document.getElementById('taqXtdFeed');"
                         " return Math.round(f.scrollTop / f.clientHeight); }")
    assert cuon == 1, ("phải cuộn xuống đúng khung 2", cuon)
    # Lướt tay (không bấm nút) cũng phải cập nhật bộ đếm.
    page.evaluate("() => { const f = document.getElementById('taqXtdFeed');"
                  " f.scrollTo({top: f.clientHeight * 2}); }")
    page.wait_for_timeout(600)
    assert page.locator("#taqXtdDem").inner_text().strip() == "3 / 3", (
        "lướt dọc bằng tay phải cập nhật bộ đếm", page.locator("#taqXtdDem").inner_text())
    page.locator("#taqXtdTruoc").click()
    page.wait_for_timeout(700)
    assert page.locator("#taqXtdDem").inner_text().strip() == "2 / 3"
    page.evaluate("() => { document.getElementById('taqXtdFeed').scrollTo({top: 0}); }")
    page.wait_for_timeout(500)
    assert page.locator("#taqXtdDem").inner_text().strip() == "1 / 3"
    page.locator("#taqXtdDong").click()
    page.wait_for_timeout(260)
    assert page.locator("#taqXtdModal").evaluate("e=>e.classList.contains('hidden')")
    assert page.locator("#taqCfmBox").evaluate("e=>e.classList.contains('show')")
    assert page.locator("#taqNpcImgCfm").get_attribute("src") == src_truoc, "đóng gallery phải giữ đúng tiểu nhị"
    assert "Đã mở · 0 LT" in page.locator("#taqXtdBtn").inner_text(), page.locator("#taqXtdBtn").inner_text()

    # 4. Mở lại lần 2: 0 LT, không trừ thêm.
    page.locator("#taqXtdBtn").click()
    page.wait_for_timeout(320)
    assert so_vi() == 9990, ("xem lại không được trừ tiền", so_vi())
    assert not page.locator("#taqXtdModal").evaluate("e=>e.classList.contains('hidden')")
    page.locator("#taqXtdDong").click()
    page.wait_for_timeout(200)
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(200)

    # 5. Tiểu nhị chưa có tranh: nút mờ "chưa có", bấm không trừ tiền.
    page.evaluate("taqMoXacNhan(TAQ_MON[5], '../assets/klo/klo_npc_taq_mon_06.png')")
    page.wait_for_function(
        "() => document.getElementById('taqXtdBtn').textContent.indexOf('chưa có') >= 0", timeout=5000)
    nut = page.locator("#taqXtdBtn")
    assert nut.evaluate("e=>e.disabled") is True, "nút phải bị khoá khi chưa có tranh"
    page.evaluate("taqBamXtd()")
    page.wait_for_timeout(200)
    assert so_vi() == 9990, "album trống không được trừ tiền"
    assert page.locator("#taqXtdModal").evaluate("e=>e.classList.contains('hidden')")
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(160)

    # 6. Thiếu tiền: báo lỗi, không mở gallery, không trừ.
    page.evaluate("st.linh_thach = 5; kloCapNhatVi();")
    page.evaluate("taqMoXacNhan(TAQ_MON[5], '../assets/klo/klo_npc_taq_mon_06_02.png')")
    page.wait_for_function(
        "() => document.getElementById('taqXtdBtn').textContent.indexOf('-10 LT') >= 0", timeout=5000)
    page.locator("#taqXtdBtn").click()
    page.wait_for_timeout(260)
    assert so_vi() == 5, ("thiếu tiền không được trừ", so_vi())
    assert page.locator("#taqXtdModal").evaluate("e=>e.classList.contains('hidden')")
    thong_bao = page.locator("#kloThoaiChu").text_content() or ""
    assert "Không đủ linh thạch để mở Xuân Thu Đồ" in thong_bao, thong_bao
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(160)


def chay_viewport(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    mien_tranh(page)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    mo_trang(page, "docs/game/play.html")
    vao_quan(page)
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(200)
    kiem_nut_va_gallery(page, rong, cao)
    assert not loi, loi
    print(f"  ✓ game {rong}×{cao}: 4 món thường không có nút · 10 LT lần đầu · 0 LT lần 2 · "
          "cuộn dọc 1/3→2/3→3/3 + lướt tay · nút ▲▼ cạnh phải, không tràn ngang · "
          "album trống không trừ · thiếu tiền báo lỗi · 0 pageerror")
    page.close()


def kiem_xuong(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
    gui, gui_body, xoa = [], [], []
    alerts, doc_api, buoc_git = [], [], []
    man = {
        "docs/assets/klo/taq-mon-anh.json": MAN_ANH,
        "docs/assets/klo/taq-xuan-thu-do.json": MAN_XTD,
        "docs/assets/klo/taq-luu-anh-thach.json": {},
    }
    thu_muc = {
        "docs/assets/klo/xuan-thu-do": ["xtd_05_01.jpg", "xtd_05_02.jpg"],
        "docs/assets/klo": ["klo_npc_taq_mon_05.png", "klo_npc_taq_mon_05_02.png"],
        "xuong-inbox/taq-mon": [],
    }

    def api_route(route):
        u = route.request.url
        m = route.request.method
        if tra_manifest(route, man):
            doc_api.append((u, route.request.headers.get("accept", "")))
        elif tra_thu_muc(route, thu_muc):
            pass
        elif tra_git(route, buoc_git):
            pass
        elif m == "DELETE":
            xoa.append(u)
            route.fulfill(status=200, content_type="application/json", body="{}")
        elif m == "PUT":
            gui.append(u)
            gui_body.append(route.request.post_data or "")
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"fake"}}')
        elif "/contents/xuong-inbox/taq-mon?ref=main" in u:
            route.fulfill(status=200, content_type="application/json", body="[]")
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api_route)
    # Album tiểu nhị giả: kho thật đang trống ở 4 món đặc biệt, bài thử cần tiểu nhị để bấm 📜.
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(MAN_ANH)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(MAN_XTD)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.on("dialog", lambda d: (alerts.append(d.message), d.accept()))
    mo_trang(page, "docs/xuong-video/index.html")
    page.wait_for_timeout(900)

    # 0. Manifest đọc THẲNG từ GitHub Contents API (Accept raw), không qua Pages.
    for ten in ("taq-mon-anh.json", "taq-xuan-thu-do.json"):
        goi = [(u, a) for u, a in doc_api if u.split("?")[0].endswith("/contents/docs/assets/klo/" + ten)]
        assert goi, ("chưa gọi Contents API cho " + ten, doc_api)
        assert any("application/vnd.github.raw+json" in a for _, a in goi), goi
        assert all("ref=main" in u for u, _ in goi), goi

    # 1. Chỉ 4 món đặc biệt có khung Xuân Thu Đồ.
    assert page.locator("#phan-goi-mon [data-taq-xtd]").count() == 4
    co = set(page.locator("#phan-goi-mon [data-taq-xtd]").evaluate_all("ds=>ds.map(d=>d.dataset.taqXtd)"))
    assert co == {"goi_ngo_sen", "pho_ga", "ruou_bau_da", "nem_cong"}, co
    assert page.locator("#phan-goi-mon [data-taq-album][data-taq-xtd-co]").count() == 4
    assert page.locator('#phan-goi-mon [data-taq-album="tra_sen"] .taq-album-xtd').count() == 0
    # Mỗi ảnh tiểu nhị của món đặc biệt có 1 nút 📜 N (kho giả có 2 cô ở goi_ngo_sen).
    assert page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] .taq-album-xtd').count() == 2
    assert page.locator("#phan-goi-mon .taq-album-xtd").count() == 2

    # 2. Mở khung quản lý theo đúng 1 tiểu nhị.
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
    page.wait_for_timeout(250)
    hop = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    assert hop.is_visible()
    assert "klo_npc_taq_mon_05.png" in hop.locator("[data-taq-xtd-ten]").first.inner_text()
    assert "2 tranh" in hop.locator("[data-taq-xtd-dem]").inner_text()
    assert hop.locator("[data-taq-xtd-thumbs] .taq-xtd-thumb").count() == 2
    # Xoá watermark + làm nét đã bị gỡ hẳn: không còn ô tick, nút ✨/🧽, hộp 🧽.
    assert hop.locator("[data-taq-xtd-loc]").count() == 0
    assert hop.locator(".taq-album-wm").count() == 0
    assert hop.locator(".taq-album-xu-ly").count() == 0
    assert page.locator("#taqWmModal").count() == 0
    assert page.get_by_text("Xoá watermark").count() == 0
    assert page.get_by_text("Làm nét").count() == 0
    assert page.get_by_text("dải đáy").count() == 0

    # 3. Úp 2 tranh: đúng quy ước xtd_<base>_<NN>, thẳng vào xuan-thu-do/, manifest 1 lần.
    tmp = tempfile.mkdtemp()
    f1 = os.path.join(tmp, "tranh-a.jpg")
    f2 = os.path.join(tmp, "tranh-b.jpg")
    for f in (f1, f2):
        # Úp NGUYÊN BYTE: tên tệp giữ đúng đuôi gốc, không qua canvas.
        with open(f, "wb") as fh:
            fh.write(PNG_1PX)
    hop.locator("input[data-taq-xtd-input]").set_input_files([f1, f2])
    page.wait_for_timeout(1600)
    up = [u for u in gui if "/xuan-thu-do/" in u]
    assert len(up) == 2, up
    assert any(u.endswith("/xtd_05_03.jpg") for u in up), up
    assert any(u.endswith("/xtd_05_04.jpg") for u in up), up
    assert all("contents/docs/assets/klo/xuan-thu-do/" in u for u in up), up
    man = [b for u, b in zip(gui, gui_body) if u.endswith("taq-xuan-thu-do.json")]
    assert len(man) == 1, ("manifest phải lưu 1 lần", len(man))
    assert "[skip tach-nen]" in man[0]
    assert "Đã úp xong 2/2 tranh Xuân Thu Đồ (nguyên byte gốc)." in hop.locator("[data-taq-xtd-tt]").inner_text()
    assert page.locator("#xg-progress").is_visible()
    assert "Đã hoàn tất 2/2 tệp!" in page.locator("#xg-progress").inner_text()
    assert "4 tranh" in hop.locator("[data-taq-xtd-dem]").inner_text()

    # 4. Tick 2 tranh + xoá hàng loạt: DELETE cả 2, manifest lưu 1 lần.
    page.evaluate("XGProg.dong()")  # đóng thẻ tiến trình cho khỏi che lưới tranh
    page.wait_for_timeout(200)
    n_man = len([u for u in gui if u.endswith("taq-xuan-thu-do.json")])
    for anh in ("xtd_05_01.jpg", "xtd_05_02.jpg"):
        hop.locator(f'[data-taq-xtd-anh="{anh}"] .taq-album-tick').click()
    page.wait_for_timeout(200)
    assert "2 chọn" in hop.locator("[data-taq-xtd-thumbs]").inner_text()
    hop.locator(".taq-album-btn-del").click()
    page.wait_for_timeout(1600)
    # Gộp 1 commit: KHÔNG xoá lẻ từng tệp, KHÔNG ghi manifest bằng PUT nữa.
    assert len([u for u in xoa if "xuan-thu-do" in u]) == 0, xoa
    assert len([u for u in gui if u.endswith("taq-xuan-thu-do.json")]) == n_man, gui
    commits = [b for b in buoc_git if b[0] == "commit" and b[1] == "POST"]
    assert len(commits) == 1, buoc_git
    assert "[skip tach-nen]" in (commits[0][2] or ""), commits[0][2]
    assert any(b[0] == "cap-nhat-ref" for b in buoc_git), buoc_git
    assert any("✅ Đã xoá xong 2/2 tranh Xuân Thu Đồ!" in a for a in alerts), alerts
    assert any("(gộp vào 1 commit duy nhất)" in a for a in alerts), alerts
    assert any("Pages cập nhật ~30–90 giây" in a for a in alerts), alerts
    assert "2 tranh" in hop.locator("[data-taq-xtd-dem]").inner_text()

    # 5. Xoá 1 tiểu nhị đang có album tranh: confirm cảnh báo, không xoá tranh.
    alerts.clear()
    n_xtd_xoa = len([u for u in xoa if "xuan-thu-do" in u])
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-ten="klo_npc_taq_mon_05.png"] .taq-album-xoa').click()
    page.wait_for_timeout(900)
    assert alerts and "Xuân Thu Đồ" in alerts[0], alerts
    assert any(u.endswith("/klo_npc_taq_mon_05.png") for u in xoa), xoa
    assert len([u for u in xoa if "xuan-thu-do" in u]) == n_xtd_xoa, (
        "xoá PNG tiểu nhị không được xoá tranh Xuân Thu Đồ", xoa)

    assert not loi, loi
    print(f"  ✓ xưởng {rong}×{cao}: 4 khung Xuân Thu Đồ · úp 2 tranh → xtd_05_03/04 · "
          "manifest 1 lần · tick + xoá hàng loạt · cảnh báo khi xoá tiểu nhị · 0 pageerror")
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
            browser.close()
        print("OK: Xuân Thu Đồ 10 LT lần đầu · 0 LT xem lại · album trống không trừ · "
              "gallery 1/N · Xưởng úp/xoá theo tiểu nhị · 0 pageerror")
    finally:
        server.shutdown()
