#!/usr/bin/env python3
"""Kiểm tra thanh tiến trình úp file và theo dõi bot cho cả 3 Xưởng."""
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = (
    ("docs/xuong-video/index.html", "tach-nen-taq.yml"),
    ("docs/xuong/index.html", "xuong-anh.yml"),
    ("docs/xuong-am/index.html", "xuong-am.yml"),
)


class ImLang(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def kiem_trang(page, duong, workflow, rong, cao):
    loi = []
    page.on("pageerror", lambda e: loi.append(str(e)))
    page.add_init_script("localStorage.setItem('hdttl_gh_token','token-thu');")
    # Không có quyền API thật -> trang phải rơi về đọc manifest qua tệp tĩnh, không lỗi.
    page.route("https://api.github.com/**", lambda r: r.fulfill(
        status=401, content_type="application/json", body='{"message":"Bad credentials"}'))
    page.goto(f"http://127.0.0.1:{PORT}/{duong}", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(450)
    assert page.evaluate("typeof XGProg === 'object'"), (duong, "thiếu XGProg")

    # 4 tệp: 0% -> 50%, 1 xong, 1 lỗi, 1 chờ; đủ bộ đếm / danh sách / thời gian.
    page.evaluate("""() => {
      XGProg.batDau('Đang úp 2/4 tệp…', 4);
      const a=XGProg.them('a.jpg'), b=XGProg.them('b.jpg'), c=XGProg.them('c.jpg'), d=XGProg.them('d.jpg');
      XGProg.capNhat(a,'dang',0); XGProg.capNhat(a,'dang',50);
      XGProg.capNhat(b,'dang',50); XGProg.capNhat(b,'xong');
      XGProg.capNhat(c,'loi',0,'mạng lỗi');
    }""")
    assert page.locator("#xg-progress").is_visible()
    assert page.locator("#xg-progress .xg-progress-file").count() == 4
    text = page.locator("#xg-progress").inner_text()
    assert "0/4 tệp" in text or "2/4 tệp" in text, text
    assert "Đang úp — 50%" in text and "Đã úp lên GitHub" in text and "Lỗi — mạng lỗi" in text, text
    assert page.locator("[data-xg-time]").inner_text(), "thiếu thời gian đã chạy"
    bar = page.locator("[data-xg-bar]").evaluate("e=>e.style.width")
    assert bar and bar != "0%", bar
    page.evaluate("XGProg.ketThuc()")
    assert "Xong 2/4 tệp (1 lỗi)" in page.locator("#xg-progress").inner_text()

    # XHR thật: mô phỏng 0/50/100, đảm bảo module lấy đúng e.loaded/e.total.
    xhr = page.evaluate("""async () => {
      window.__prog = [];
      window.fetch = async () => ({ok:false,status:404,text:async()=>'',json:async()=>({})});
      function Fake(){ this.upload={}; this.status=0; this.responseText=''; }
      Fake.prototype.open=function(){}; Fake.prototype.setRequestHeader=function(){};
      Fake.prototype.send=function(){
        const self=this;
        setTimeout(()=>self.upload.onprogress&&self.upload.onprogress(
          {lengthComputable:true,loaded:50,total:100}), 10);
        setTimeout(()=>{ self.status=201; self.responseText='{"content":{"sha":"x"}}';
          self.onload&&self.onload(); }, 30);
      };
      window.XMLHttpRequest=Fake;
      await XG.datMain('docs/assets/klo/test.png', new Blob(['abc']), 'test', p=>window.__prog.push(p));
      return window.__prog;
    }""")
    assert 50 in xhr and xhr[-1] == 100, xhr

    # Bot: queued/in_progress -> success; riêng TAQ phải chờ thêm Pages success.
    bot = page.evaluate("""async (wf) => {
      let n=0; const now=new Date().toISOString(); window.__done=0;
      window.fetch=async (url)=>{
        const s=String(url);
        if(s.includes('/actions/workflows/'+wf+'/runs')){
          n++;
          return {ok:true,json:async()=>({workflow_runs:[{
            id:9,run_number:45,status:n<2?'in_progress':'completed',
            conclusion:n<2?null:'success',created_at:now,html_url:'https://github.com/x',
            display_title:'Tách nền'}]})};
        }
        if(s.includes('/actions/runs/9/jobs')){
          return {ok:true,json:async()=>({jobs:[{steps:[{name:'Tách nền AI + căn 3:4',status:'in_progress'}]}]})};
        }
        if(s.includes('/actions/workflows/pages.yml/runs')){
          return {ok:true,json:async()=>({workflow_runs:[{
            id:10,run_number:99,status:'completed',conclusion:'success',
            created_at:now,html_url:'https://github.com/x'}]})};
        }
        return {ok:false,status:500,text:async()=>'',json:async()=>({})};
      };
      XGProg.batDau('test',1); XGProg.ketThuc();
      XGProg.theoDoiWorkflow({workflow:wf, interval:40, onDone:()=>{window.__done=1;}});
      await new Promise(r=>setTimeout(r,450));
      return {done:window.__done, bot:document.querySelector('[data-xg-bot]').innerText};
    }""", workflow)
    assert bot["done"] == 1, bot
    assert "lên game" in bot["bot"] or "lên trang" in bot["bot"], bot

    # Run `skipped` KHÔNG được báo đỏ oan: bám đúng head_sha của commit vừa up.
    loc = page.evaluate("""async (wf) => {
      const now=new Date().toISOString(), SHA='a'.repeat(40), CU='b'.repeat(40);
      const mk=(o)=>Object.assign({id:1,run_number:1,status:'completed',conclusion:'success',
        created_at:now,html_url:'https://github.com/x',display_title:'x',head_sha:SHA},o);
      let ds=[];
      window.fetch=async (url)=>{
        const s=String(url);
        if(s.includes('/actions/workflows/')){
          if(s.includes('pages.yml')) return {ok:true,json:async()=>({workflow_runs:[mk({id:9,run_number:99})]})};
          return {ok:true,json:async()=>({workflow_runs:ds})};
        }
        return {ok:true,json:async()=>({jobs:[{steps:[{name:'Tách nền AI + căn 3:4',status:'in_progress'}]}]})};
      };
      const chay=async(dsMoi)=>{
        ds=dsMoi; window.__done=0;
        XGProg.batDau('t',1); XGProg.ketThuc();
        XGProg.theoDoiWorkflow({workflow:wf, interval:40, sha:SHA, choSkip:80,
          onDone:()=>{window.__done=1;}});
        await new Promise(r=>setTimeout(r,220));
        return document.querySelector('[data-xg-bot]').innerText;
      };
      const cũSkip=mk({id:1,run_number:7,conclusion:'skipped',head_sha:CU});
      const taSkip=mk({id:2,run_number:8,conclusion:'skipped'});
      return {
        // 1. chỉ có run skipped của commit CŨ -> chờ tiếp, không báo lỗi, không báo bỏ qua
        cuSkip: await chay([cũSkip]),
        // 2. run skipped của CHÍNH commit này -> "Bot bỏ qua", không phải lỗi
        taSkip: await chay([taSkip]),
        // 3. run skipped của commit khác đứng trước run success của mình -> vẫn xong
        chenNhau: await chay([cũSkip, mk({id:3,run_number:9})]),
        xong: window.__done
      };
    }""", workflow)
    assert "Bot lỗi" not in loc["cuSkip"] and "bỏ qua" not in loc["cuSkip"], loc
    assert "Bot bỏ qua" in loc["taSkip"] and "lỗi" not in loc["taSkip"].lower().replace("không phải lỗi", ""), loc
    assert loc["xong"] == 1 and ("lên game" in loc["chenNhau"] or "lên trang" in loc["chenNhau"]), loc

    # Không tràn ngang và thẻ luôn nằm trong màn hình.
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    box = page.locator("#xg-progress .xg-progress-card").bounding_box()
    assert box and box["x"] >= 0 and box["x"] + box["width"] <= rong + 1, (duong, rong, box)
    assert page.locator("[data-xg-check]").inner_text() == "Kiểm tra ngay"
    assert page.locator("[data-xg-stop]").inner_text() == "Dừng theo dõi"
    assert not loi, (duong, rong, loi)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: ImLang(*a, directory=ROOT, **k))
    PORT = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True,
                                        executable_path=os.environ.get("CHROMIUM", "/usr/bin/chromium"),
                                        args=["--no-sandbox"])
            for duong, workflow in PAGES:
                for rong, cao in ((390, 844), (1280, 800)):
                    page = browser.new_page(viewport={"width": rong, "height": cao})
                    try:
                        kiem_trang(page, duong, workflow, rong, cao)
                    finally:
                        page.close()
            browser.close()
        print("OK: tiến trình 0/50/100 + lỗi + bộ đếm thời gian + bot/Pages cho cả 3 Xưởng, 0 pageerror")
    finally:
        server.shutdown()
