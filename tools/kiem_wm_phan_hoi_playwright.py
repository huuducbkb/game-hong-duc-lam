#!/usr/bin/env python3
"""Kiểm tra phản hồi hộp 🧽: bấm Xoá vùng là THẤY ngay bản vừa sửa (không chờ GitHub Pages),
có sha xác nhận đã ghi, chỉ đụng trong khung khoanh, và chữ thật sự mất."""
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = [0]
ANH = "xtd_05_03_11.jpeg"
CHU = "https://t.me/vamanimeXXX"
HOP = {"x": 0.022, "y": 0.026, "w": 0.29, "h": 0.032}


class H(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def do_doi_trong_khung(page, a, b):
    """% điểm ảnh đổi trong khung (phải > 0: có xoá thật) — dùng để so bản gốc với bản vừa sửa."""
    return page.evaluate("""async ([sa, sb, hop]) => {
        const lay = async (src) => {
            const im = await new Promise((ok,loi)=>{ const i=new Image(); i.onload=()=>ok(i); i.onerror=loi; i.src=src; });
            const cv=document.createElement('canvas'); cv.width=im.naturalWidth; cv.height=im.naturalHeight;
            const ctx=cv.getContext('2d',{willReadFrequently:true}); ctx.drawImage(im,0,0);
            return {cv:cv, ctx:ctx};
        };
        const A = await lay(sa), B = await lay(sb);
        const x=Math.round(hop.x*A.cv.width), y=Math.round(hop.y*A.cv.height);
        const w=Math.round(hop.w*A.cv.width), h=Math.round(hop.h*A.cv.height);
        const da=A.ctx.getImageData(x,y,w,h).data, db=B.ctx.getImageData(x,y,w,h).data;
        let doi=0;
        for(let i=0;i<da.length;i+=4){
            if(Math.abs(da[i]-db[i])>10 || Math.abs(da[i+1]-db[i+1])>10 || Math.abs(da[i+2]-db[i+2])>10) doi++;
        }
        return 100*doi/(w*h);
    }""", [a, b, HOP])


def do_ngoai_khung(page, a, b):
    """Chênh lệch trung bình NGOÀI khung (JPEG xuất lại nên cho phép sai số nhỏ < 3/255)."""
    return page.evaluate("""async ([sa, sb, hop]) => {
        const lay = async (src) => {
            const im = await new Promise((ok,loi)=>{ const i=new Image(); i.onload=()=>ok(i); i.onerror=loi; i.src=src; });
            const cv=document.createElement('canvas'); cv.width=im.naturalWidth; cv.height=im.naturalHeight;
            const ctx=cv.getContext('2d',{willReadFrequently:true}); ctx.drawImage(im,0,0);
            return {cv:cv, ctx:ctx};
        };
        const A = await lay(sa), B = await lay(sb);
        const x0=Math.round(hop.x*A.cv.width), y0=Math.round(hop.y*A.cv.height);
        const x1=x0+Math.round(hop.w*A.cv.width), y1=y0+Math.round(hop.h*A.cv.height);
        const yt=Math.round(0.35*A.cv.height), yb=Math.round(0.75*A.cv.height);
        const da=A.ctx.getImageData(0,yt,A.cv.width,yb-yt).data;
        const db=B.ctx.getImageData(0,yt,A.cv.width,yb-yt).data;
        let tong=0, n=0;
        for(let yy=yt; yy<yb; yy++){
            for(let xx=0; xx<A.cv.width; xx++){
                if(xx>=x0-4 && xx<=x1+4 && yy>=y0-4 && yy<=y1+4) continue;
                const i=((yy-yt)*A.cv.width+xx)*4;
                tong += Math.abs(da[i]-db[i])+Math.abs(da[i+1]-db[i+1])+Math.abs(da[i+2]-db[i+2]);
                n+=3;
            }
        }
        return tong/Math.max(1,n);
    }""", [a, b, HOP])


def mot_co(b, rong, cao):
    page = b.new_context(viewport={"width": rong, "height": cao}).new_page()
    loi, put = [], []

    def gia(r):
        if r.request.method == "PUT":
            put.append(r.request.url)
        r.fulfill(status=200, content_type="application/json",
                  body=json.dumps({"sha": "abc1234def", "content": {"sha": "abc1234def"}}))

    page.on("pageerror", lambda e: loi.append(str(e)))
    page.route("https://api.github.com/**", gia)
    page.goto(f"http://127.0.0.1:{PORT[0]}/docs/xuong-video/index.html",
              wait_until="networkidle", timeout=60000)
    page.evaluate("() => { localStorage.removeItem('taq_wm_chu'); XG.token = () => 'gia'; }")
    page.evaluate("(anh) => taqWmMo('', anh)", ANH)
    page.wait_for_function("() => {const i=document.querySelector('[data-taq-wm-anh]');"
                           " return i && i.naturalWidth>0;}", timeout=20000)
    goc = page.evaluate("() => document.querySelector('[data-taq-wm-anh]').src")
    page.evaluate("""([hop, chu]) => {
        document.querySelector('[data-taq-wm-chu]').value = chu;
        TAQ_WM.hop = [hop]; taqWmVe(); taqWmCapNhatNut();
    }""", [HOP, CHU])
    page.wait_for_timeout(150)
    page.evaluate("() => taqWmXoa()")
    page.wait_for_function("() => (document.querySelector('[data-taq-wm-anh]')||{}).src"
                           ".startsWith('blob:')", timeout=60000)
    page.wait_for_timeout(1500)
    tt = page.evaluate("() => (document.querySelector('[data-taq-wm-tt]')||{}).innerText || ''")
    src = page.evaluate("() => document.querySelector('[data-taq-wm-anh]').src")
    nhan = page.evaluate("() => {const n=document.querySelector('[data-taq-wm-badge]'); return n ? !n.hidden : false;}")
    doi = do_doi_trong_khung(page, goc, src)
    ngoai = do_ngoai_khung(page, goc, src)
    page.screenshot(path=f"{ROOT}/tai-lieu/kiem-chung-wm/phan-hoi-xoa-vung-{rong}x{cao}.png")
    assert src.startswith("blob:"), "phải hiện NGAY bản vừa sửa (blob), không chờ Pages"
    assert nhan, "phải có nhãn 'bản vừa sửa' trên ảnh"
    assert "VỪA SỬA" in tt, tt
    assert "sha abc1234" in tt, tt
    assert len(put) == 1, f"phải ghi đúng 1 lần, thực tế {len(put)}"
    assert doi > 0.5, ("phải xoá thật trong khung", doi)
    assert ngoai < 3, ("ngoài khung không được đụng", ngoai)
    assert not loi, loi
    return {"doi_trong_khung%": round(doi, 2), "ngoai": round(ngoai, 2), "put": len(put), "thong_bao": tt[:100]}


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: H(*a, directory=ROOT, **k))
    PORT[0] = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, executable_path="/usr/bin/chromium",
                                  args=["--no-sandbox"])
            for rong, cao in ((390, 844), (1280, 800)):
                print(rong, "x", cao, mot_co(b, rong, cao))
            b.close()
            print("OK: Xoá vùng hiện ngay bản vừa sửa (blob) + nhãn + sha, chỉ đụng trong khung, chữ mất, 0 pageerror")
    finally:
        srv.shutdown()


main()
