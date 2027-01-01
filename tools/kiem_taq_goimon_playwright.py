#!/usr/bin/env python3
"""Kiểm tra thật Thanh Âm quán: trừ linh thạch, HUD nguồn/playlist, Xưởng video."""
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


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def mo_trang(page, duong_dan):
    page.goto(f"http://127.0.0.1:{PORT}/{duong_dan}", wait_until="networkidle", timeout=60000)


def vao_quan(page):
    page.evaluate("localStorage.removeItem('hdttl_taq_da_xem'); localStorage.removeItem('hdttl_taq_anh_da_xem')")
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


def kiem_album_ba_anh(page):
    page.evaluate("localStorage.removeItem('hdttl_taq_anh_da_xem')")
    # Chọn ảnh là random; cố định chuỗi để bài thử không chập chờn bỏ sót 1 tấm.
    page.evaluate("""(() => {
      const seq = [0.05, 0.52, 0.93]; let i = 0;
      Math.random = () => seq[i++ % seq.length];
    })()""")
    srcs = []
    for lan in range(6):
        page.wait_for_function(
            "() => { const p=document.getElementById('taqMenuPanel'); return p && !p.classList.contains('hidden'); }",
            timeout=5000)
        side_truoc = page.locator("#taqNpcImg").get_attribute("src") or ""
        a = side_truoc.split("/")[-1].split("?")[0]
        assert a in ("klo_npc_taq_mon_01.png", "klo_npc_taq_mon_01_02.png",
                     "klo_npc_taq_mon_01_03.png"), a
        page.locator(".taq-dish").nth(0).click()
        page.wait_for_function(
            "() => { const i=document.getElementById('taqNpcImgCfm'); return i && i.naturalWidth > 0; }",
            timeout=5000)
        cfm = page.locator("#taqNpcImgCfm").get_attribute("src") or ""
        ten = cfm.split("/")[-1].split("?")[0]
        assert ten == a, ("cùng món phải giữ đúng cô A", a, ten)
        srcs.append(ten)
        page.locator("#taqCfmCancel").click()
        page.wait_for_timeout(160)
        side_sau = page.locator("#taqNpcImg").get_attribute("src") or ""
        b = side_sau.split("/")[-1].split("?")[0]
        assert b != a, ("Chọn lại phải bốc tấm khác", a, b)
        if lan < 5:
            page.locator("#taqMenuClose").click()
            page.wait_for_timeout(180)
            page.locator('button:has-text("Gọi món")').first.click()
            page.wait_for_timeout(180)
    assert len(set(srcs)) >= 2, ("album phải có ít nhất 2 cô khác nhau", srcs)

def kiem_highlight_va_fallback(page):
    # Nền đỏ phải bám món vừa bấm, không quay về #1 sau khi Chọn lại.
    for idx in (2, 3, 1):
        page.locator(".taq-dish").nth(idx).click()
        page.wait_for_timeout(180)
        active = page.locator(".taq-dish.active").evaluate("e=>e.textContent")
        assert active == page.locator(".taq-dish").nth(idx).evaluate("e=>e.textContent"), (idx, active)
        assert page.locator(".taq-dish").nth(idx).get_attribute("aria-selected") == "true"
        page.locator("#taqCfmCancel").click()
        page.wait_for_timeout(180)
        active = page.locator(".taq-dish.active").evaluate("e=>e.textContent")
        assert active == page.locator(".taq-dish").nth(idx).evaluate("e=>e.textContent"), ("Chọn lại làm mất nền đỏ", idx, active)
    # Mở lại menu: giữ món đang chọn (#2), không ép về #1.
    page.locator("#taqMenuClose").click()
    page.wait_for_timeout(180)
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(180)
    assert page.locator(".taq-dish.active").evaluate("e=>e.textContent") == page.locator(".taq-dish").nth(1).evaluate("e=>e.textContent")
    # Món #2 không có ảnh -> fallback phải cao hơn hộp xác nhận, không che chữ dưới.
    page.locator(".taq-dish").nth(1).click()
    page.wait_for_timeout(250)
    assert page.locator("#taqNpcFallbackCfm").evaluate("e=>getComputedStyle(e).display !== 'none'")
    sub = page.locator("#taqNpcFallbackCfm .sub").bounding_box()
    box = page.locator("#taqCfmBox").bounding_box()
    assert sub and box and sub["y"] + sub["height"] <= box["y"] - 8, ("chữ fallback bị hộp che", sub, box)
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(180)

def kiem_zoom_va_mask(page):
    # Ảnh toàn thân 01_03 phải được zoom 1.35, neo đỉnh, không cắt đầu.
    page.evaluate("taqMoXacNhan(TAQ_MON[0], '../assets/klo/klo_npc_taq_mon_01_03.png')")
    page.wait_for_function(
        "() => { const i=document.getElementById('taqNpcImgCfm'); return i && i.naturalWidth > 0 && i.style.display !== 'none'; }",
        timeout=8000)
    page.wait_for_timeout(350)
    cfm = page.locator("#taqNpcImgCfm")
    cfm_style = cfm.evaluate("i=>{const s=getComputedStyle(i);return {t:i.style.transform,o:i.style.transformOrigin,mi:s.maskImage||'',wm:s.webkitMaskImage||'',f:s.filter||''}}")
    assert "1.35" in cfm_style["t"], cfm_style
    assert cfm_style["o"].startswith("50% 0%"), cfm_style
    assert cfm_style["mi"] == "none" and cfm_style["wm"] == "none", ("mask phải nằm ở 2 lớp bọc, không ở img", cfm_style)
    assert "brightness(0.84)" in cfm_style["f"] and "sepia(0.11)" in cfm_style["f"], cfm_style
    cfm_wrap = page.locator("#taqNpcStageCfm .taq-npc-feather-x").evaluate("""e=>{const x=getComputedStyle(e);const y=getComputedStyle(e.firstElementChild);return {x:x.maskImage||x.webkitMaskImage||'',y:y.maskImage||y.webkitMaskImage||''}}""")
    assert "linear-gradient" in cfm_wrap["x"] and "linear-gradient" in cfm_wrap["y"], cfm_wrap
    cfm_box = cfm.bounding_box()
    hop = page.locator("#taqCfmBox").bounding_box()
    assert cfm_box["y"] >= 0 and cfm_box["y"] < hop["y"], ("đầu ảnh xác nhận không bị cắt", cfm_box, hop)
    assert cfm_box["y"] + cfm_box["height"] >= hop["y"] - 2, ("đáy ảnh xác nhận phải chìm sau hộp", cfm_box, hop)
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(350)
    # Menu Gọi món: cùng mask, ảnh toàn thân zoom và đáy chìm sau thanh thoại quán.
    page.evaluate("taqDatNpc(TAQ_MON[0], '../assets/klo/klo_npc_taq_mon_01_03.png', true)")
    side = page.locator("#taqNpcImg")
    page.wait_for_function(
        "() => { const i=document.getElementById('taqNpcImg'); return i && i.naturalWidth > 0; }",
        timeout=5000)
    page.wait_for_timeout(300)
    side_style = side.evaluate("i=>{const s=getComputedStyle(i);return {t:i.style.transform,o:i.style.transformOrigin,mi:s.maskImage||'',wm:s.webkitMaskImage||'',f:s.filter||''}}")
    assert "1.35" in side_style["t"], side_style
    assert side_style["o"].startswith("50% 0%"), side_style
    assert side_style["mi"] == "none" and side_style["wm"] == "none", ("mask menu phải ở wrapper", side_style)
    assert "brightness(0.84)" in side_style["f"] and "sepia(0.11)" in side_style["f"], side_style
    side_wrap = page.locator("#taqNpcWrap .taq-npc-feather-x").evaluate("""e=>{const x=getComputedStyle(e);const y=getComputedStyle(e.firstElementChild);return {x:x.maskImage||x.webkitMaskImage||'',y:y.maskImage||y.webkitMaskImage||''}}""")
    assert "linear-gradient" in side_wrap["x"] and "linear-gradient" in side_wrap["y"], side_wrap
    side_box = side.bounding_box()
    thoa_i = page.locator(".klo-thoai").bounding_box()
    assert side_box["y"] >= 0 and side_box["y"] + side_box["height"] >= thoa_i["y"] - 2, (
        "đáy cô tiểu nhị phải chìm sau thanh thoại", side_box, thoa_i)

def kiem_mot_tieu_nhi(page):
    # A đang đứng cạnh menu phải đi nguyên sang màn xác nhận, không bốc lại B.
    page.wait_for_function(
        "() => { const p=document.getElementById('taqMenuPanel'); return p && !p.classList.contains('hidden'); }",
        timeout=5000)
    page.wait_for_timeout(250)
    a = page.locator("#taqNpcImg").get_attribute("src") or ""
    assert a, "menu phải có ảnh tiểu nhị A"
    page.locator(".taq-dish").nth(0).click()
    page.wait_for_function(
        "() => { const i=document.getElementById('taqNpcImgCfm'); return i && i.naturalWidth > 0 && i.style.display !== 'none'; }",
        timeout=8000)
    b = page.locator("#taqNpcImgCfm").get_attribute("src") or ""
    assert b.split("?")[0] == a.split("?")[0], ("xác nhận phải giữ đúng cô A", a, b)
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(350)
    c = page.locator("#taqNpcImgCfm").get_attribute("src") or ""
    side = page.locator("#taqNpcImg").get_attribute("src") or ""
    assert c.split("?")[0] == side.split("?")[0], ("Chọn lại phải đổi cả 2 nơi cùng 1 cô", c, side)
    assert c.split("?")[0] != a.split("?")[0], ("Chọn lại phải bốc cô khác", a, c)

def doc_am_nen(page):
    return page.evaluate("""() => {
      try {
        const el = kloAmNenEl;
        const g = el && el._kloGainA ? el._kloGainA : null;
        return { co: !!el, vol: el ? el.volume : -1,
                 gain: g ? g.gain.value : null,
                 ctx: typeof ctxTieng !== 'undefined' && ctxTieng ? ctxTieng.state : '',
                 paused: el ? el.paused : true,
                 tam: el ? !!el._kloTamDung : false, khu: kloAmNenKhu || '' };
      } catch (e) { return { err: String(e) }; }
    }""")

def am_luong(d):
    return d["gain"] if d.get("gain") is not None else d.get("vol", -1)

def kiem_fade_nhac(page):
    # Đang mở menu sau kiem_album; đóng menu để nhạc fade-in lại.
    page.locator("#taqMenuClose").click()
    page.wait_for_timeout(1200)
    page.wait_for_function(
        "() => { try { return kloAmNenEl && !kloAmNenEl.paused && kloAmNenEl.volume > 0.20; } catch (e) { return false; } }",
        timeout=5000)
    d0 = doc_am_nen(page)
    a0 = am_luong(d0)
    assert d0["co"] and not d0["paused"] and a0 > 0.05, d0
    assert d0["gain"] is not None, ("phải có GainNode cho iOS Safari", d0)
    # Mở Gọi món: fade-out 1.5s, gain phải giảm trước khi pause.
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(450)
    d1 = doc_am_nen(page)
    a1 = am_luong(d1)
    assert not d1["paused"], ("nhạc phải còn phát trong lúc fade", d1)
    assert a1 < a0 - 0.03, ("gain phải giảm dần", d0, d1)
    page.wait_for_timeout(1250)
    d2 = doc_am_nen(page)
    assert am_luong(d2) <= 0.01, ("phải fade gain về 0", d2)
    assert d2["paused"], ("phải pause sau fade-out, không cắt ngang", d2)
    # Đóng menu: fade-in kéo gain lên lại ~1s.
    page.locator("#taqMenuClose").click()
    page.wait_for_timeout(1200)
    d3 = doc_am_nen(page)
    assert d3["co"] and not d3["paused"] and am_luong(d3) > 0.20, ("phải fade-in gain lại", d3)
    # Bấm nhanh mở rồi đóng trước 1.5s: timer pause cũ phải bị hủy.
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(300)
    page.locator("#taqMenuClose").click()
    page.wait_for_timeout(1700)
    d4 = doc_am_nen(page)
    assert not d4["paused"] and am_luong(d4) > 0.20, ("fade-in phải hủy timer pause", d4)
    # Mở lại menu cho kịch bản xác nhận bên dưới.
    page.locator('button:has-text("Gọi món")').first.click()
    page.wait_for_timeout(150)


def chay_viewport(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    anh_goc = os.path.join(ROOT, "docs/assets/klo/klo_npc_taq_mon_01.png")
    anh_bytes = open(anh_goc, "rb").read() if os.path.exists(anh_goc) else b""
    manifest_ba = {
        "tra_sen": ["klo_npc_taq_mon_01.png", "klo_npc_taq_mon_01_02.png", "klo_npc_taq_mon_01_03.png"],
        "banh_dau": [], "che_hat_sen": [], "ruou_nep_cam": [],
        "goi_ngo_sen": [], "pho_ga": [], "ruou_bau_da": [], "nem_cong": [],
        "meta": {"klo_npc_taq_mon_01_03.png": {"zoom": 1.35, "originY": 0}},
    }

    def route_anh(route):
        u = route.request.url
        if "taq-mon-anh.json" in u:
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps(manifest_ba, ensure_ascii=False))
        elif "klo_npc_taq_mon_02" in u:
            # Cố định #2 không có ảnh để kiểm fallback, dù kho thật đã có ảnh banh_dau.
            route.fulfill(status=404, body="")
        elif "klo_npc_taq_mon_01" in u and anh_bytes:
            route.fulfill(status=200, content_type="image/png", body=anh_bytes)
        else:
            route.continue_()

    page.route("**/assets/klo/*", route_anh)
    mo_trang(page, "docs/game/play.html")
    vao_quan(page)
    kiem_album_ba_anh(page)
    kiem_fade_nhac(page)
    kiem_zoom_va_mask(page)
    kiem_mot_tieu_nhi(page)
    kiem_highlight_va_fallback(page)

    assert page.locator("#kloLinhThach").text_content() == "10000"

    # 1. Bấm #1: hộp xác nhận + tiểu nhị hiện, CHƯA trừ ví, CHƯA mở video.
    page.locator(".taq-dish").nth(0).click()
    page.wait_for_timeout(500)
    assert page.locator("#taqCfmBox").evaluate("e=>e.classList.contains('show')")
    assert page.locator("#taqNpcStageCfm").evaluate("e=>e.classList.contains('show')")
    page.wait_for_function(
        "() => { const i=document.getElementById('taqNpcImgCfm'); return i && i.naturalWidth > 0 && i.style.display !== 'none'; }",
        timeout=8000)
    assert page.locator("#taqNpcImgCfm").evaluate("i=>i.naturalWidth") > 0
    assert page.locator("#kloLinhThach").text_content() == "10000", "xác nhận chưa được trừ ví"
    assert page.locator("#taqVidModal").evaluate("e=>e.classList.contains('hidden')")
    assert "Xác nhận (-2 LT)" in page.locator("#taqCfmOk").inner_text()

    # 2. Chọn lại: ví nguyên, menu mở lại, không mở video.
    page.locator("#taqCfmCancel").click()
    page.wait_for_timeout(300)
    assert page.locator("#kloLinhThach").text_content() == "10000"
    assert not page.locator("#taqCfmBox").evaluate("e=>e.classList.contains('show')")
    assert not page.locator("#taqMenuPanel").evaluate("e=>e.classList.contains('hidden')")
    assert page.locator("#taqVidModal").evaluate("e=>e.classList.contains('hidden')")

    # 3. #2 không có ảnh riêng (route 404) → fallback sạch; xác nhận mới trừ 3 LT và mở video.
    page.locator(".taq-dish").nth(1).click()
    page.wait_for_timeout(600)
    assert page.locator("#taqNpcFallbackCfm").evaluate("e=>getComputedStyle(e).display !== 'none'")
    assert page.locator("#taqNpcImgCfm").evaluate("e=>getComputedStyle(e).display === 'none'")
    assert "Xác nhận (-3 LT)" in page.locator("#taqCfmOk").inner_text()
    page.locator("#taqCfmOk").click()
    page.wait_for_timeout(700)
    assert page.locator("#kloLinhThach").text_content() == "9997", "món 3 LT phải còn 9997"
    assert json.loads(page.evaluate("localStorage.getItem('hdttl_phien')"))["linh_thach"] == 9997
    assert not page.locator("#taqVidModal").evaluate("e=>e.classList.contains('hidden')")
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

    # 4. Đóng video, bấm lại #2: Xem lại 0 LT, không trừ lần 2.
    page.evaluate("taqDongVideo()")
    page.wait_for_timeout(100)
    page.locator(".taq-dish").nth(1).click()
    page.wait_for_timeout(400)
    assert "Xem lại (0 LT)" in page.locator("#taqCfmOk").inner_text()
    assert page.locator("#kloLinhThach").text_content() == "9997"
    page.locator("#taqCfmOk").click()
    page.wait_for_timeout(700)
    assert page.locator("#kloLinhThach").text_content() == "9997", "mở lại không được trừ"
    assert not page.locator("#taqVidModal").evaluate("e=>e.classList.contains('hidden')")

    # 5. Ví 2 LT, chọn #3 (4 LT): chặn xác nhận, không mở video, báo đúng.
    page.evaluate("taqDongVideo(); st.linh_thach=2; kloCapNhatVi();")
    page.wait_for_timeout(100)
    page.locator(".taq-dish").nth(2).click()
    page.wait_for_timeout(250)
    page.locator("#taqCfmOk").click()
    page.wait_for_timeout(250)
    assert page.locator("#kloLinhThach").text_content() == "2"
    assert page.locator("#taqVidModal").evaluate("e=>e.classList.contains('hidden')")
    assert not page.locator("#taqCfmBox").evaluate("e=>e.classList.contains('show')")
    thong_bao = page.locator("#kloThoaiChu").text_content()
    assert "cần 4 LT" in thong_bao and "đang có 2 LT" in thong_bao, thong_bao

    # 6. Món đặc biệt 20 LT: xác nhận trừ đúng 20, HUD/iframe vẫn tách đúng.
    page.evaluate("st.linh_thach=100; kloCapNhatVi();")
    page.wait_for_timeout(100)
    page.locator(".taq-dish").nth(4).click()
    page.wait_for_timeout(400)
    page.locator("#taqCfmOk").click()
    page.wait_for_timeout(700)
    assert page.locator("#kloLinhThach").text_content() == "80", "món 20 LT phải còn 80"
    assert page.locator("#taqVidDem").text_content().startswith("Nguồn 1/")
    assert "video đơn" in page.locator("#taqVidNote").text_content()
    sub = page.locator(".taq-vid-sub").evaluate("e=>[e.clientWidth,e.scrollWidth]")
    assert sub[1] <= sub[0] + 1, ("HUD bị cắt", sub)
    kiem_tra_kich_thuoc(page, f"{rong}x{cao} đặc biệt")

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
    assert not loi, loi
    page.close()

def kiem_xuong(browser, rong, cao):
    page = browser.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    gui = []
    gui_body = []
    xoa = []
    xoa_body = []
    buoc_git = []
    man = {"docs/assets/klo/taq-mon-anh.json":
           json.load(open(os.path.join(ROOT, "docs/assets/klo/taq-mon-anh.json"), encoding="utf-8"))}
    thu_muc = {
        "docs/assets/klo": ["klo_npc_taq_mon_01.png", "klo_npc_taq_mon_01_18.png",
                            "klo_npc_taq_mon_01_19.png"],
        "xuong-inbox/taq-mon": ["klo_npc_taq_mon_01.webp", "klo_npc_taq_mon_01_18.webp",
                                "klo_npc_taq_mon_01_18.jpeg", "klo_npc_taq_mon_01_19.png"],
    }
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-gia-de-test')")
    def api_route(route):
        u = route.request.url
        if tra_manifest(route, man):
            pass
        elif tra_thu_muc(route, thu_muc):
            pass
        elif tra_git(route, buoc_git):
            pass
        elif route.request.method == "DELETE":
            xoa.append(u)
            try:
                xoa_body.append(route.request.post_data or "")
            except Exception:
                xoa_body.append("")
            route.fulfill(status=200, content_type="application/json", body='{}')
        elif route.request.method == "PUT":
            gui.append(u)
            try:
                gui_body.append(route.request.post_data or "")
            except Exception:
                gui_body.append("")
            route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"fake"}}')
        else:
            route.fulfill(status=200, content_type="application/json", body='{"sha":"fake"}')
    page.route("https://api.github.com/**", api_route)
    mo_trang(page, "docs/xuong-video/index.html")
    page.wait_for_timeout(600)
    slots = page.locator("#phan-goi-mon .klo-npc")
    assert slots.count() == 8, slots.count()
    inputs = page.locator('#phan-goi-mon [data-klo-up="anh"] input[type=file]')
    assert inputs.count() == 8, inputs.count()
    for i in range(inputs.count()):
        accept = inputs.nth(i).get_attribute("accept") or ""
        assert "image/*" in accept and ".webp" in accept and ".jpg" in accept and ".png" in accept, accept
    assert page.locator('#phan-goi-mon [data-klo-inbox="1"]').count() == 8
    assert page.locator('#phan-goi-mon [data-klo-alpha]').count() == 8
    assert page.locator('#phan-goi-mon input[data-klo-input="anh"][multiple]').count() == 8
    assert page.locator('#phan-goi-mon [data-taq-album]').count() == 8
    # Đếm theo manifest thật: người dùng thêm/xoá ảnh thì bài thử vẫn đúng.
    album = json.load(open(os.path.join(ROOT, "docs/assets/klo/taq-mon-anh.json"),
                           encoding="utf-8"))
    album = {k: v for k, v in album.items() if k != "meta" and isinstance(v, list)}
    for ma, ds in album.items():
        dem = page.locator(f'#phan-goi-mon [data-taq-album="{ma}"] [data-taq-album-thumb]').count()
        assert dem == len(ds), (ma, dem, len(ds))
    assert (page.locator('#phan-goi-mon [data-taq-album-thumb]').count()
            == sum(len(v) for v in album.values()))
    assert "Úp nhiều ảnh (album)" in page.locator("#phan-goi-mon .klo-up-nut").first.inner_text()
    assert "Chọn nhiều tấm cùng lúc" in page.locator("#phan-goi-mon .klo-up .klo-note").first.inner_text()
    cot = page.locator("#phan-goi-mon .klo-npc-grid").evaluate(
        "e=>getComputedStyle(e).gridTemplateColumns.split(' ').filter(Boolean).length")
    if rong <= 520:
        assert cot == 1, ("iPhone phải 1 cột", cot)
    else:
        assert cot >= 2, ("Desktop phải nhiều cột", cot)
    for i in range(8):
        do = page.locator("#phan-goi-mon .klo-up-dich").nth(i).evaluate(
            "e=>[e.clientWidth,e.scrollWidth]")
        assert do[1] <= do[0] + 1, ("đường dẫn tràn", rong, i, do)
    than = page.evaluate("()=>[document.documentElement.clientWidth,document.documentElement.scrollWidth]")
    assert than[1] <= than[0] + 1, ("trang tràn ngang", rong, than)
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
    if rong == 390:
        anh_goc = os.path.join(ROOT, "docs/assets/klo/klo_npc_taq_mon_01.png")
        tmp_files = []
        try:
            for _ in range(2):
                fd, tmp = tempfile.mkstemp(suffix=".png")
                os.close(fd)
                with open(tmp, "wb") as f:
                    f.write(open(anh_goc, "rb").read())
                tmp_files.append(tmp)
            page.locator('#phan-goi-mon [data-klo-up="anh"] [data-klo-alpha]').first.check()
            page.locator('#phan-goi-mon [data-klo-up="anh"] input[type=file]').first.set_input_files(tmp_files)
            page.wait_for_timeout(1200)
        finally:
            for tmp in tmp_files:
                os.unlink(tmp)
        assert len(gui) >= 3, gui
        assert any("/contents/docs/assets/klo/klo_npc_taq_mon_01_18.png" in u for u in gui), gui
        assert any("/contents/docs/assets/klo/klo_npc_taq_mon_01_19.png" in u for u in gui), gui
        assert any("/contents/docs/assets/klo/taq-mon-anh.json" in u for u in gui), gui
        n_ts = len(album["tra_sen"])
        assert f"{n_ts + 2} ảnh" in page.locator('#phan-goi-mon [data-taq-album="tra_sen"] [data-taq-album-count]').inner_text()
        assert "giữ alpha" in page.locator('#phan-goi-mon [data-taq-album="tra_sen"] [data-taq-album-tt]').inner_text()

        # Ảnh gốc không tick alpha: vào inbox, tên nối tiếp _20.webp.
        fd, tmp = tempfile.mkstemp(suffix=".webp")
        os.close(fd)
        with open(tmp, "wb") as f:
            f.write(open(anh_goc, "rb").read())
        try:
            page.locator('#phan-goi-mon [data-klo-up="anh"] [data-klo-alpha]').first.uncheck()
            page.locator('#phan-goi-mon [data-klo-up="anh"] input[type=file]').first.set_input_files(tmp)
            page.wait_for_timeout(700)
        finally:
            os.unlink(tmp)
        assert any("/contents/xuong-inbox/taq-mon/klo_npc_taq_mon_01_20.webp" in u for u in gui), gui
        assert "Đã up xong lên inbox — bot GitHub Actions đang tách nền (khoảng 1–3 phút), bấm Kiểm tra lại sau khi bot chạy xong." in page.locator('#phan-goi-mon [data-taq-album="tra_sen"] [data-taq-album-tt]').inner_text()

        page.once("dialog", lambda d: d.accept())
        page.locator('#phan-goi-mon [data-taq-album="tra_sen"] .taq-album-xoa').first.click()
        page.wait_for_timeout(700)
        assert any("klo_npc_taq_mon_01.png" in u for u in xoa), xoa
        assert any("xuong-inbox/taq-mon/klo_npc_taq_mon_01.webp" in u for u in xoa), xoa
        assert any("klo_npc_taq_mon_01.png" in b and "[skip tach-nen]" in b for b in xoa_body), xoa_body
        assert f"{n_ts + 1} ảnh" in page.locator('#phan-goi-mon [data-taq-album="tra_sen"] [data-taq-album-count]').inner_text()
        assert any("/contents/docs/assets/klo/taq-mon-anh.json" in u for u in gui[-3:]), gui
        assert any("/contents/docs/assets/klo/taq-mon-anh.json" in u and "[skip tach-nen]" in b
                   for u, b in zip(gui, gui_body)), list(zip(gui, gui_body))

        # Xoá hàng loạt: chọn 2 ảnh vừa up (_18/_19), phải xoá cả PNG game lẫn gốc inbox.
        page.on("dialog", lambda d: d.accept())
        for ten in ("klo_npc_taq_mon_01_18.png", "klo_npc_taq_mon_01_19.png"):
            page.locator(f'#phan-goi-mon [data-taq-album="tra_sen"] [data-taq-ten="{ten}"] .taq-album-tick').click()
        page.locator('#phan-goi-mon [data-taq-album="tra_sen"] .taq-album-btn-del').click()
        page.wait_for_timeout(1200)
        # Gộp 1 commit: không DELETE lẻ, không PUT manifest — 1 cây chứa cả PNG + inbox.
        assert not any("01_18" in u or "01_19" in u for u in xoa), xoa
        commits = [b for b in buoc_git if b[0] == "commit" and b[1] == "POST"]
        assert len(commits) == 1, buoc_git
        assert "xoá 2 ảnh album tra_sen" in (commits[0][2] or ""), commits[0][2]
        assert "[skip tach-nen]" in (commits[0][2] or ""), commits[0][2]
        cay = json.loads([b for b in buoc_git if b[0] == "tree"][-1][2] or "{}")
        da_xoa = {n["path"]: n.get("sha", "x") for n in cay.get("tree", []) if "sha" in n}
        for ten in ("docs/assets/klo/klo_npc_taq_mon_01_18.png",
                    "docs/assets/klo/klo_npc_taq_mon_01_19.png",
                    "xuong-inbox/taq-mon/klo_npc_taq_mon_01_18.webp",
                    "xuong-inbox/taq-mon/klo_npc_taq_mon_01_18.jpeg",
                    "xuong-inbox/taq-mon/klo_npc_taq_mon_01_19.png"):
            assert ten in da_xoa and da_xoa[ten] is None, (ten, da_xoa)
        assert "docs/assets/klo/taq-mon-anh.json" in da_xoa, da_xoa
        _dem_cuoi = page.locator('#phan-goi-mon [data-taq-album="tra_sen"] [data-taq-album-count]').inner_text()
        assert f"{n_ts - 1} ảnh" in _dem_cuoi, (n_ts, _dem_cuoi)
        _tt = page.locator('#phan-goi-mon [data-taq-album="tra_sen"] [data-taq-album-tt]').inner_text()
        assert "✅ Đã xoá vĩnh viễn 2 ảnh (cả file game lẫn file gốc inbox) và cập nhật manifest!" in _tt, _tt
        assert "(gộp vào 1 commit duy nhất)" in _tt, _tt
        assert "Pages cập nhật ~30–90 giây" in _tt, _tt
        assert page.locator('#xg-progress').is_visible()
        assert "2/2 tệp" in page.locator('#xg-progress').inner_text(), page.locator('#xg-progress').inner_text()
        assert "Đã hoàn tất 2/2 tệp!" in page.locator('#xg-progress').inner_text()
    assert not loi, loi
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
        print("OK: album 3 ảnh không lặp/không lẫn, xác nhận tiểu nhị, trừ LT, chặn thiếu tiền, multi-upload + manifest, 0 pageerror")
    finally:
        server.shutdown()
