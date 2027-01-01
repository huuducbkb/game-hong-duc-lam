#!/usr/bin/env python3
"""Kiểm tra thật 2 việc mới của Xưởng video (390×844 + 1280×800, 0 pageerror):

1. Manifest đọc THẲNG từ GitHub Contents API (`Accept: application/vnd.github.raw+json`,
   `?ref=main`) — đường tệp tĩnh trả nội dung CŨ mà trang vẫn hiện số lượng THẬT trên `main`.
2. Xoá hàng loạt (6 tranh) GỘP 1 COMMIT qua Git Data API: không DELETE lẻ, không PUT manifest,
   cây commit có 6 mục `sha: null` + blob manifest mới; nhánh bị đổi (422) thì thử lại 1 lần.
3. Fallback an toàn: Git Data API bị 403 → xoá tuần tự như cũ, vẫn xong, 0 pageerror.
"""
import json
import os
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xuong_gia_lap_github import tra_manifest, tra_thu_muc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 0
PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c6300010000050001"
    "1d0d0b2a0000000049454e44ae426082")

TRANH = ["xtd_05_%02d.jpg" % i for i in range(1, 9)]
MAN_XTD = {"klo_npc_taq_mon_05.png": TRANH}
MAN_XTD_CU = {"klo_npc_taq_mon_05.png": TRANH + ["xtd_05_99.jpg"]}   # bản Pages cũ hơn
MAN_ANH = {"goi_ngo_sen": ["klo_npc_taq_mon_05.png"]}


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def mo(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
    return page, loi


def chay(browser, rong, cao):
    # ---------- A. Đọc manifest từ Contents API + gộp 6 tranh vào 1 commit ----------
    page, loi = mo(browser, rong, cao)
    xoa, put, git, alerts = [], [], [], []

    def api(route):
        p = route.request.url.split("api.github.com")[-1].split("?")[0]
        m = route.request.method
        if tra_manifest(route, {"docs/assets/klo/taq-xuan-thu-do.json": MAN_XTD,
                                "docs/assets/klo/taq-mon-anh.json": MAN_ANH,
                                "docs/assets/klo/taq-luu-anh-thach.json": {}}):
            return
        if tra_thu_muc(route, {"docs/assets/klo/xuan-thu-do": TRANH,
                               "docs/assets/klo": ["klo_npc_taq_mon_05.png"],
                               "xuong-inbox/taq-mon": []}):
            return
        if p.endswith("/git/ref/heads/main"):
            git.append(("ref", m, None))
            route.fulfill(status=200, content_type="application/json",
                          body='{"object":{"sha":"base-sha"}}')
        elif p.endswith("/git/commits/base-sha"):
            git.append(("commit-goc", m, None))
            route.fulfill(status=200, content_type="application/json",
                          body='{"sha":"base-sha","tree":{"sha":"base-tree"}}')
        elif p.endswith("/git/blobs"):
            git.append(("blob", m, route.request.post_data))
            route.fulfill(status=201, content_type="application/json", body='{"sha":"blob-moi"}')
        elif p.endswith("/git/trees"):
            git.append(("tree", m, route.request.post_data))
            route.fulfill(status=201, content_type="application/json", body='{"sha":"tree-moi"}')
        elif p.endswith("/git/commits"):
            git.append(("commit", m, route.request.post_data))
            route.fulfill(status=201, content_type="application/json", body='{"sha":"commit-moi"}')
        elif p.endswith("/git/refs/heads/main"):
            git.append(("ref-patch", m, route.request.post_data))
            route.fulfill(status=200, content_type="application/json",
                          body='{"object":{"sha":"commit-moi"}}')
        elif m == "DELETE":
            xoa.append(route.request.url)
            route.fulfill(status=200, content_type="application/json", body="{}")
        elif m == "PUT":
            put.append(route.request.url)
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"x"}}')
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api)
    # Đường tĩnh (Pages) trả manifest CŨ hơn — nếu trang đọc tệp này thì sẽ thấy 9 tranh.
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-xuan-thu-do.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(MAN_XTD_CU)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(MAN_ANH)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.on("dialog", lambda d: (alerts.append(d.message), d.accept()))
    page.goto(f"http://127.0.0.1:{PORT}/docs/xuong-video/index.html",
              wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(1200)

    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
    page.wait_for_timeout(300)
    hop = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    dem = hop.locator("[data-taq-xtd-dem]").inner_text()
    assert "8 tranh" in dem, ("phải thấy 8 tranh thật trên main, không phải 9 của Pages", dem)

    for anh in TRANH[:6]:
        hop.locator(f'[data-taq-xtd-anh="{anh}"] .taq-album-tick').click()
    page.wait_for_timeout(250)
    assert "6 chọn" in hop.locator("[data-taq-xtd-thumbs]").inner_text()
    hop.locator(".taq-album-btn-del").click()
    page.wait_for_timeout(1800)

    assert not xoa, ("không được xoá lẻ từng tệp", xoa)
    assert not put, ("không được ghi manifest bằng PUT", put)
    assert len([g for g in git if g[0] == "commit"]) == 1, git
    assert len([g for g in git if g[0] == "tree"]) == 1, git
    assert git[-1][0] == "ref-patch", git
    assert json.loads(git[-1][2])["sha"] == "commit-moi", git[-1][2]
    assert "[skip tach-nen]" in json.loads([g for g in git if g[0] == "commit"][0][2])["message"], git
    cay = json.loads([g for g in git if g[0] == "tree"][0][2])
    assert cay["base_tree"] == "base-tree", cay
    xoa_trong_cay = {n["path"]: n.get("sha", "giu") for n in cay["tree"] if "sha" in n}
    for anh in TRANH[:6]:
        assert xoa_trong_cay.get("docs/assets/klo/xuan-thu-do/" + anh) is None, (anh, xoa_trong_cay)
    assert xoa_trong_cay.get("docs/assets/klo/taq-xuan-thu-do.json") == "blob-moi", xoa_trong_cay
    blob = json.loads([g for g in git if g[0] == "blob"][0][2])
    man_moi = json.loads(blob["content"])
    assert man_moi["klo_npc_taq_mon_05.png"] == TRANH[6:], man_moi
    assert any("(gộp vào 1 commit duy nhất)" in a for a in alerts), alerts
    assert any("Pages cập nhật ~30–90 giây" in a for a in alerts), alerts
    assert "2 tranh" in hop.locator("[data-taq-xtd-dem]").inner_text()
    assert not loi, loi
    print(f"  ✓ {rong}×{cao}: manifest đọc từ Contents API (8 tranh, Pages cũ 9) · "
          "xoá 6 tranh = 1 commit Git Data API · 0 pageerror")
    page.close()

    # ---------- B. Nhánh vừa đổi (422) → thử lại 1 lần rồi vẫn gộp 1 commit ----------
    page, loi = mo(browser, rong, cao)
    git, alerts = [], []
    lan_ref = {"n": 0}

    def api_422(route):
        p = route.request.url.split("api.github.com")[-1].split("?")[0]
        m = route.request.method
        if tra_manifest(route, {"docs/assets/klo/taq-xuan-thu-do.json": MAN_XTD,
                                "docs/assets/klo/taq-mon-anh.json": MAN_ANH}):
            return
        if tra_thu_muc(route, {"docs/assets/klo/xuan-thu-do": TRANH,
                               "docs/assets/klo": ["klo_npc_taq_mon_05.png"],
                               "xuong-inbox/taq-mon": []}):
            return
        if p.endswith("/git/refs/heads/main") and m == "PATCH":
            lan_ref["n"] += 1
            git.append(("ref-patch", m, route.request.post_data))
            if lan_ref["n"] == 1:
                route.fulfill(status=422, content_type="application/json",
                              body='{"message":"Update is not a fast forward"}')
            else:
                route.fulfill(status=200, content_type="application/json",
                              body='{"object":{"sha":"commit-moi"}}')
        elif p.endswith("/git/ref/heads/main"):
            route.fulfill(status=200, content_type="application/json", body='{"object":{"sha":"base-sha"}}')
        elif p.endswith("/git/commits/base-sha"):
            route.fulfill(status=200, content_type="application/json",
                          body='{"sha":"base-sha","tree":{"sha":"base-tree"}}')
        elif p.endswith("/git/blobs"):
            route.fulfill(status=201, content_type="application/json", body='{"sha":"blob-moi"}')
        elif p.endswith("/git/trees"):
            route.fulfill(status=201, content_type="application/json", body='{"sha":"tree-moi"}')
        elif p.endswith("/git/commits"):
            git.append(("commit", m, route.request.post_data))
            route.fulfill(status=201, content_type="application/json", body='{"sha":"commit-moi"}')
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api_422)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(MAN_ANH)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.on("dialog", lambda d: (alerts.append(d.message), d.accept()))
    page.goto(f"http://127.0.0.1:{PORT}/docs/xuong-video/index.html",
              wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(1200)
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
    page.wait_for_timeout(300)
    hop = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    for anh in TRANH[:2]:
        hop.locator(f'[data-taq-xtd-anh="{anh}"] .taq-album-tick').click()
    page.wait_for_timeout(250)
    hop.locator(".taq-album-btn-del").click()
    page.wait_for_timeout(2000)
    assert lan_ref["n"] == 2, ("phải thử lại đúng 1 lần sau 422", lan_ref)
    assert len([g for g in git if g[0] == "commit"]) == 2, git
    assert any("(gộp vào 1 commit duy nhất)" in a for a in alerts), alerts
    assert not loi, loi
    print(f"  ✓ {rong}×{cao}: nhánh vừa đổi (422) → thử lại 1 lần, vẫn gộp 1 commit · 0 pageerror")
    page.close()

    # ---------- C. Không có quyền Git Data API (403) → xoá tuần tự như cũ ----------
    page, loi = mo(browser, rong, cao)
    xoa, put, alerts = [], [], []

    def api_403(route):
        p = route.request.url.split("api.github.com")[-1].split("?")[0]
        m = route.request.method
        if tra_manifest(route, {"docs/assets/klo/taq-xuan-thu-do.json": MAN_XTD,
                                "docs/assets/klo/taq-mon-anh.json": MAN_ANH}):
            return
        if tra_thu_muc(route, {"docs/assets/klo/xuan-thu-do": TRANH,
                               "docs/assets/klo": ["klo_npc_taq_mon_05.png"],
                               "xuong-inbox/taq-mon": []}):
            return
        if "/git/" in p:
            route.fulfill(status=403, content_type="application/json",
                          body='{"message":"Resource not accessible by integration"}')
        elif m == "DELETE":
            xoa.append(route.request.url)
            route.fulfill(status=200, content_type="application/json", body="{}")
        elif m == "PUT":
            put.append(route.request.url)
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"x"}}')
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')

    page.route("https://api.github.com/**", api_403)
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/taq-mon-anh.json*", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(MAN_ANH)))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/klo_npc_taq_mon_*", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.route(f"http://127.0.0.1:{PORT}/docs/assets/klo/xuan-thu-do/**", lambda r: r.fulfill(
        status=200, content_type="image/png", body=PNG_1PX))
    page.on("dialog", lambda d: (alerts.append(d.message), d.accept()))
    page.goto(f"http://127.0.0.1:{PORT}/docs/xuong-video/index.html",
              wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(1200)
    page.locator('#phan-goi-mon [data-taq-album="goi_ngo_sen"] '
                 '[data-taq-xtd-ten="klo_npc_taq_mon_05.png"].taq-album-xtd').click()
    page.wait_for_timeout(300)
    hop = page.locator('#phan-goi-mon [data-taq-xtd="goi_ngo_sen"]')
    for anh in TRANH[:3]:
        hop.locator(f'[data-taq-xtd-anh="{anh}"] .taq-album-tick').click()
    page.wait_for_timeout(250)
    hop.locator(".taq-album-btn-del").click()
    page.wait_for_timeout(2200)
    assert len([u for u in xoa if "xuan-thu-do" in u]) == 3, ("phải xoá tuần tự", xoa)
    assert len([u for u in put if u.endswith("taq-xuan-thu-do.json")]) == 1, put
    assert any("✅ Đã xoá xong 3/3 tranh Xuân Thu Đồ!" in a for a in alerts), alerts
    assert "5 tranh" in hop.locator("[data-taq-xtd-dem]").inner_text()
    assert not loi, loi
    print(f"  ✓ {rong}×{cao}: Git Data API 403 → xoá tuần tự an toàn (3 DELETE + 1 manifest) · 0 pageerror")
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
                chay(browser, rong, cao)
            browser.close()
        print("OK: manifest đọc từ GitHub Contents API (không dính cache Pages) · "
              "xoá hàng loạt = 1 commit Git Data API (+ thử lại 422) · fallback tuần tự an toàn · "
              "0 pageerror")
    finally:
        server.shutdown()
