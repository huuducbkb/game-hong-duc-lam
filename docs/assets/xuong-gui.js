/* XG — gửi file lên nhánh tạm để GitHub Actions xử lý.
 *
 * Trang là web tĩnh nên không tự nhận file. Cách làm: đẩy file lên một nhánh
 * tạm "kho-tam-<mã>" bằng Contents API, workflow thấy push vào nhánh đó thì
 * xử lý (nén/cắt/ghép), commit kết quả vào main rồi xoá nhánh. Nhờ vậy file
 * thô không bao giờ nằm trong lịch sử của main.
 *
 * Token: một khoá chung "hdttl_gh_token" cho mọi trang cùng tên miền, quyền
 * Contents: Read and write là đủ.
 */
window.XG = (function () {
  "use strict";

  var REPO = "huuducbkb/game-hong-duc-lam";
  var MAIN = "main";
  var KHOA_TOKEN = "hdttl_gh_token";
  var MANH_BYTES = 8 * 1024 * 1024;      // mỗi mảnh video 8 MB
  var TRAN_MB = 25;                       // trần file tiếng

  function token() {
    try { return localStorage.getItem(KHOA_TOKEN) || ""; } catch (e) { return ""; }
  }

  function luuToken(t) {
    try {
      if (t) localStorage.setItem(KHOA_TOKEN, t);
      else localStorage.removeItem(KHOA_TOKEN);
      return true;
    } catch (e) { return false; }
  }

  function quenToken() { luuToken(""); }

  function hienTT(el, loai, html) {
    if (!el) return;
    el.hidden = false;
    el.innerHTML = '<span class="' + loai + '">' + html + "</span>";
  }

  function b64(blob) {
    return new Promise(function (res, rej) {
      var r = new FileReader();
      r.onload = function () { res(String(r.result).split(",")[1]); };
      r.onerror = function () { rej(new Error("đọc file lỗi")); };
      r.readAsDataURL(blob);
    });
  }

  async function api(duong, opt) {
    opt = opt || {};
    var h = {
      Accept: opt.accept || "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28"
    };
    if (token()) h.Authorization = "Bearer " + token();
    if (opt.body) {
      h["Content-Type"] = "application/json";
      if (typeof opt.body !== "string") opt.body = JSON.stringify(opt.body);
    }
    var lanCuoi;
    for (var lan = 0; lan < 3; lan++) {
      var r;
      try {
        r = await fetch("https://api.github.com" + duong, {
          method: opt.method || "GET",
          headers: h,
          body: opt.body,
          cache: "no-store"
        });
      } catch (e) {
        throw new Error("Không kết nối được GitHub. Kiểm tra mạng rồi thử lại.");
      }
      var txt = await r.text();
      // opt.raw: trả nguyên văn (dùng cho Accept: application/vnd.github.raw+json).
      if (r.ok && opt.raw) return txt;
      var d = null;
      if (txt) { try { d = JSON.parse(txt); } catch (e) { d = { message: txt }; } }
      if (r.ok) return d;
      lanCuoi = new Error((d && d.message) || ("GitHub HTTP " + r.status));
      lanCuoi.status = r.status;
      // GitHub giới hạn số lần ghi liên tiếp; chờ rồi thử lại thay vì bỏ dở
      // giữa lúc đang đẩy một video nhiều mảnh.
      var tam = r.status === 429 ||
                (r.status === 403 && /rate limit|secondary/i.test(lanCuoi.message));
      if (!tam) throw lanCuoi;
      await new Promise(function (ok) { setTimeout(ok, 3000 * (lan + 1)); });
    }
    throw lanCuoi;
  }

  function xhrPut(duong, body, onProgress) {
    return new Promise(function (res, rej) {
      var x = new XMLHttpRequest();
      x.open("PUT", "https://api.github.com" + duong, true);
      x.setRequestHeader("Authorization", "Bearer " + token());
      x.setRequestHeader("Accept", "application/vnd.github+json");
      x.setRequestHeader("X-GitHub-Api-Version", "2022-11-28");
      x.setRequestHeader("Content-Type", "application/json");
      x.upload.onprogress = function (e) {
        if (onProgress && e.lengthComputable && e.total) {
          onProgress(Math.max(0, Math.min(100, Math.round(e.loaded / e.total * 100))));
        }
      };
      x.onload = function () {
        var d = null;
        try { d = x.responseText ? JSON.parse(x.responseText) : null; } catch (e) { d = { message: x.responseText }; }
        if (x.status >= 200 && x.status < 300) { if (onProgress) onProgress(100); res(d); return; }
        var err = new Error((d && d.message) || ("GitHub HTTP " + x.status));
        err.status = x.status;
        rej(err);
      };
      x.onerror = function () { rej(new Error("Không kết nối được GitHub. Kiểm tra mạng rồi thử lại.")); };
      x.ontimeout = function () { rej(new Error("GitHub phản hồi quá lâu. Thử lại giúp ta.")); };
      x.send(body);
    });
  }

  async function datMain(duong, blob, msg, onProgress) {
    var body = {
      message: msg || ("Xưởng: " + duong.split("/").pop()),
      content: await b64(blob),
      branch: MAIN
    };
    try {
      var cu = await api("/repos/" + REPO + "/contents/" + duong + "?ref=" + MAIN);
      if (cu && cu.sha) body.sha = cu.sha;
    } catch (e) {
      if (e.status !== 404) throw e;
    }
    try {
      return await xhrPut("/repos/" + REPO + "/contents/" + duong, JSON.stringify(body), onProgress);
    } catch (e) {
      if (e.status !== 409) throw e;
      var cu2 = await api("/repos/" + REPO + "/contents/" + duong + "?ref=" + MAIN);
      if (cu2 && cu2.sha) body.sha = cu2.sha;
      return await xhrPut("/repos/" + REPO + "/contents/" + duong, JSON.stringify(body), onProgress);
    }
  }

  async function kiemToken(t) {
    var h = { Accept: "application/vnd.github+json" };
    if (t) h.Authorization = "Bearer " + t;
    var r = await fetch("https://api.github.com/repos/" + REPO, { headers: h });
    if (!r.ok) throw new Error("Token không dùng được (HTTP " + r.status + ").");
    var j = await r.json();
    if (j.permissions && j.permissions.push === false) {
      throw new Error("Token thiếu quyền ghi (cần Contents: Read and write).");
    }
    return j;
  }

  /* Tạo nhánh tạm mới từ main. Mỗi lần gửi một nhánh riêng nên hai lần gửi
     không giẫm lên nhau, và workflow xoá nhánh sau khi xử lý xong. */
  async function taoNhanh() {
    var ref = await api("/repos/" + REPO + "/git/ref/heads/" + MAIN);
    var ten = "kho-tam-" + Date.now().toString(36) + "-" +
              Math.random().toString(36).slice(2, 6);
    await api("/repos/" + REPO + "/git/refs", {
      method: "POST",
      body: { ref: "refs/heads/" + ten, sha: ref.object.sha }
    });
    return ten;
  }

  async function dat(nhanh, duong, blob, msg, onProgress) {
    var noiDung = await b64(blob);
    var body = {
      message: msg || ("Xưởng: " + duong.split("/").pop()),
      content: noiDung,
      branch: nhanh
    };
    try {
      var cu = await api("/repos/" + REPO + "/contents/" + duong + "?ref=" + nhanh);
      if (cu && cu.sha) body.sha = cu.sha;
    } catch (e) {
      if (e.status !== 404) throw e;
    }
    try {
      await xhrPut("/repos/" + REPO + "/contents/" + duong, JSON.stringify(body), onProgress);
    } catch (e) {
      if (e.status !== 409) throw e;
      var cu2 = await api("/repos/" + REPO + "/contents/" + duong + "?ref=" + nhanh);
      if (cu2 && cu2.sha) body.sha = cu2.sha;
      await xhrPut("/repos/" + REPO + "/contents/" + duong, JSON.stringify(body), onProgress);
    }
  }

  /* Đánh dấu "đã gửi xong". Workflow chỉ xoá nhánh khi thấy tệp này, nên
     không cắt ngang lúc trang còn đang đẩy các file khác. */
  async function baoXong(nhanh, thuMuc) {
    var blob = new Blob([JSON.stringify({ xong: true, luc: new Date().toISOString() })],
                        { type: "application/json" });
    await dat(nhanh, thuMuc + "/_xong.json", blob, "Xưởng: báo xong");
  }

  /* Nén ảnh ngay trên máy. Giữ PNG (có trong suốt), còn lại JPEG. */
  function nenAnh(file, maxCanh, q) {
    maxCanh = maxCanh || 1920;
    q = q || 0.9;
    return new Promise(function (res, rej) {
      var url = URL.createObjectURL(file);
      var im = new Image();
      im.onload = function () {
        URL.revokeObjectURL(url);
        var w = im.width, h = im.height;
        var tiLe = Math.min(1, maxCanh / Math.max(w, h));
        w = Math.round(w * tiLe); h = Math.round(h * tiLe);
        var cv = document.createElement("canvas");
        cv.width = w; cv.height = h;
        cv.getContext("2d").drawImage(im, 0, 0, w, h);
        var giuPng = file.type === "image/png";
        cv.toBlob(function (b) {
          if (!b) return rej(new Error("nén ảnh lỗi"));
          res({ blob: b, duoi: giuPng ? "png" : "jpg" });
        }, giuPng ? "image/png" : "image/jpeg", q);
      };
      im.onerror = function () {
        URL.revokeObjectURL(url);
        rej(new Error("không đọc được ảnh (định dạng máy này không hỗ trợ)"));
      };
      im.src = url;
    });
  }

  /* Gửi một ảnh cho đúng mã: xuong-inbox/<mã>/<mã>.<đuôi> */
  async function guiAnh(nhanh, file, ma, baoTienTrinh, onProgress) {
    if (baoTienTrinh) baoTienTrinh("Đang nén ảnh trên máy…");
    var nen = await nenAnh(file);
    var duong = "xuong-inbox/" + ma + "/" + ma + "." + nen.duoi;
    if (baoTienTrinh) baoTienTrinh("Đang đưa ảnh lên (" + Math.round(nen.blob.size / 1024) + " KB)…");
    await dat(nhanh, duong, nen.blob, "Xưởng ảnh: " + ma, onProgress);
    return duong;
  }

  /* Gửi file tiếng cho đúng mã cảnh. */
  async function guiAm(nhanh, blob, ma, ten, baoTienTrinh, onProgress) {
    var duong = "xuong-am-inbox/" + ma + "/" + ten;
    if (baoTienTrinh) baoTienTrinh("Đang đưa tiếng lên (" + Math.round(blob.size / 1024) + " KB)…");
    await dat(nhanh, duong, blob, "Xưởng âm: " + ma, onProgress);
    return duong;
  }

  /* Gửi video: cắt mảnh 8 MB rồi đẩy mẩu tin cuối cùng. Mẩu tin là dấu hiệu
     duy nhất để workflow ghép — đẩy nó sau khi đủ mảnh nên không bao giờ ghép
     một file còn thiếu phần. */
  async function guiVideo(nhanh, file, baoTienTrinh, onProgress) {
    var lo = Date.now().toString(36);
    var duoi = (file.name.split(".").pop() || "mp4").toLowerCase();
    var tong = Math.ceil(file.size / MANH_BYTES);
    for (var i = 0; i < tong; i++) {
      var manh = file.slice(i * MANH_BYTES, Math.min((i + 1) * MANH_BYTES, file.size));
      if (baoTienTrinh) {
        baoTienTrinh("Đang gửi mảnh " + (i + 1) + "/" + tong + " (" +
          Math.round(manh.size / 1024 / 1024 * 10) / 10 + " MB)…");
      }
      await dat(nhanh, "xuong-video-inbox/" + lo + "-" + i + ".part", manh,
                 "Video: mảnh " + (i + 1) + "/" + tong, onProgress);
    }
    var tin = new Blob([JSON.stringify({ lo: lo, co: tong, bytes: file.size, duoi: duoi })],
                       { type: "application/json" });
    await dat(nhanh, "xuong-video-inbox/" + lo + ".json", tin, "Video: mẩu tin");
    return lo;
  }

  function loi(e) {
    if (!e) return "Lỗi không rõ.";
    if (e.status === 401) return "Token sai hoặc đã hết hạn. Tạo token mới rồi dán lại.";
    if (e.status === 403) return "Token không có quyền ghi (cần Contents: Read and write).";
    if (e.status === 404) return "GitHub trả 404 — không thấy tệp/đường dẫn này (tệp có thể đã bị xoá trước đó). Nếu chắc chắn tệp còn, kiểm tra token và quyền vào repo.";
    if (e.status === 422) return "File quá lớn hoặc dữ liệu không hợp lệ.";
    return e.message || String(e);
  }

  return {
    REPO: REPO, MAIN: MAIN, KHOA_TOKEN: KHOA_TOKEN, TRAN_MB: TRAN_MB,
    token: token, luuToken: luuToken, quenToken: quenToken,
    hienTT: hienTT, api: api, kiemToken: kiemToken, b64: b64,
    taoNhanh: taoNhanh, dat: dat, datMain: datMain, baoXong: baoXong,
    xhrPut: xhrPut,
    nenAnh: nenAnh, guiAnh: guiAnh, guiAm: guiAm, guiVideo: guiVideo,
    loi: loi
  };
})();

/* ===== XGProg — thanh tiến trình úp file + theo dõi bot GitHub Actions =====
 * Dùng chung cho cả 3 xưởng. Không phụ thuộc framework; trạng thái nằm trong DOM
 * để trang nào cũng gọi được sau khi tải lại hoặc khi chạy test Playwright.
 */
window.XGProg = (function () {
  "use strict";
  var root = null, files = [], total = 0, active = false, finished = false;
  var startAt = 0, timer = null, monitor = null;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function fmt(ms) {
    var s = Math.max(0, Math.floor(ms / 1000));
    return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
  }
  function style() {
    if (document.getElementById("xg-progress-style")) return;
    var st = document.createElement("style");
    st.id = "xg-progress-style";
    st.textContent =
      ".xg-progress{position:fixed;left:8px;right:8px;bottom:8px;z-index:9999;max-width:440px;margin:0 auto;" +
      "font:12px/1.35 system-ui,-apple-system,Segoe UI,sans-serif;color:#f8f1e5;display:none;box-sizing:border-box}" +
      ".xg-progress.show{display:block}.xg-progress-card{background:linear-gradient(180deg,rgba(35,24,22,.98),rgba(15,12,13,.99));" +
      "border:1px solid rgba(235,189,112,.5);border-radius:14px;box-shadow:0 12px 35px rgba(0,0,0,.6);overflow:hidden;" +
      "backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}" +
      ".xg-progress-head{display:flex;align-items:center;gap:8px;padding:9px 10px 7px;border-bottom:1px solid rgba(255,255,255,.09)}" +
      ".xg-progress-title{flex:1;min-width:0;font-size:12px;font-weight:700;color:#fde68a;overflow-wrap:anywhere}" +
      ".xg-progress-time{font-variant-numeric:tabular-nums;color:#c9b8a5;font-size:11px;white-space:nowrap}" +
      ".xg-progress button{border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.08);color:#f5e7d5;" +
      "border-radius:7px;padding:3px 7px;font:inherit;cursor:pointer}.xg-progress button:active{transform:scale(.97)}" +
      ".xg-progress-track{height:7px;background:#1a1214;margin:8px 10px 6px;border-radius:99px;overflow:hidden}" +
      ".xg-progress-bar{display:block;height:100%;width:0;background:linear-gradient(90deg,#f59e0b,#fbbf24);" +
      "transition:width .25s ease,background .2s ease}.xg-progress-bar.ok{background:linear-gradient(90deg,#22c55e,#86efac)}" +
      ".xg-progress-bar.err{background:linear-gradient(90deg,#ef4444,#fb7185)}" +
      ".xg-progress-meta{display:flex;justify-content:space-between;gap:8px;padding:0 10px;color:#cdbbaa;font-size:11px}" +
      ".xg-progress-list{max-height:150px;overflow:auto;margin:6px 10px 0;border-top:1px solid rgba(255,255,255,.06)}" +
      ".xg-progress-file{display:flex;flex-wrap:wrap;gap:2px 7px;padding:5px 0;border-bottom:1px solid rgba(255,255,255,.05);align-items:flex-start}" +
      ".xg-progress-file:last-child{border-bottom:0}.xg-progress-file .ten{flex:1 1 9ch;min-width:9ch;overflow-wrap:anywhere;color:#e9ddcf}" +
      ".xg-progress-file .trang{flex:1 1 auto;min-width:0;max-width:100%;text-align:right;white-space:normal;" +
      "overflow-wrap:anywhere;font-size:10.5px;color:#c9b8a5}" +
      ".xg-progress-file.dang .trang{color:#fbbf24}.xg-progress-file.xong .trang{color:#86efac}.xg-progress-file.loi .trang{color:#fca5a5}" +
      ".xg-progress-bot{display:none;margin:7px 10px 0;padding:7px 8px;border-radius:8px;background:rgba(56,38,25,.8);" +
      "border:1px solid rgba(235,189,112,.28);color:#fde68a;font-size:11px;line-height:1.4;overflow-wrap:anywhere}" +
      ".xg-progress-bot.show{display:block}.xg-progress-bot.err{color:#fecaca;border-color:rgba(248,113,113,.45)}.xg-bot-track{height:6px;background:rgba(15,10,12,.75);margin-top:6px;border-radius:99px;overflow:hidden}.xg-bot-bar{display:block;height:100%;width:0;background:linear-gradient(90deg,#f59e0b,#fde68a);transition:width .35s ease,background .2s ease}.xg-bot-bar.ok{background:linear-gradient(90deg,#22c55e,#86efac)}.xg-bot-bar.err{background:linear-gradient(90deg,#ef4444,#fb7185)}.xg-bot-meta{display:flex;justify-content:space-between;gap:8px;margin-top:3px;font-size:10px;color:#d6c6b3;font-variant-numeric:tabular-nums}" +
      ".xg-progress-actions{display:flex;gap:6px;align-items:center;padding:7px 10px 9px;flex-wrap:wrap}" +
      ".xg-progress-actions a{color:#93c5fd;font-size:11px;margin-left:auto}.xg-progress-foot{font-size:10.5px;color:#b9a795;" +
      "padding:0 10px 8px}.xg-progress.collapsed .xg-progress-list,.xg-progress.collapsed .xg-progress-bot," +
      ".xg-progress.collapsed .xg-progress-actions,.xg-progress.collapsed .xg-progress-meta{display:none}" +
      ".xg-progress.collapsed .xg-progress-track{margin-bottom:9px}" +
      "@media(max-width:430px){.xg-progress{left:6px;right:6px;bottom:6px}.xg-progress-head{padding:8px 8px 6px}" +
      ".xg-progress-list{margin-left:8px;margin-right:8px}.xg-progress-actions{padding-left:8px;padding-right:8px}}";
    document.head.appendChild(st);
  }
  function el(sel) { return root ? root.querySelector(sel) : null; }
  function ensure() {
    if (root || !document.body) return root;
    style();
    root = document.createElement("div");
    root.id = "xg-progress";
    root.className = "xg-progress";
    root.setAttribute("role", "status");
    root.setAttribute("aria-live", "polite");
    root.innerHTML =
      '<div class="xg-progress-card">' +
      '<div class="xg-progress-head"><b class="xg-progress-title" data-xg-title>Đang xử lý…</b>' +
      '<span class="xg-progress-time" data-xg-time>0:00</span>' +
      '<button type="button" data-xg-thu aria-label="Thu gọn">–</button>' +
      '<button type="button" data-xg-dong aria-label="Đóng">×</button></div>' +
      '<div class="xg-progress-track"><i class="xg-progress-bar" data-xg-bar></i></div>' +
      '<div class="xg-progress-meta"><span data-xg-count>0/0 tệp</span><span data-xg-state>Đang chờ…</span></div>' +
      '<div class="xg-progress-list" data-xg-files></div>' +
      '<div class="xg-progress-bot" data-xg-bot></div>' +
      '<div class="xg-progress-actions"><button type="button" data-xg-check>Kiểm tra ngay</button>' +
      '<button type="button" data-xg-stop>Dừng theo dõi</button>' +
      '<a data-xg-log target="_blank" rel="noopener" hidden>Mở log ↗</a></div>' +
      '<div class="xg-progress-foot">Cứ để trang mở — % là dung lượng thật đang gửi lên GitHub.</div>' +
      '</div>';
    document.body.appendChild(root);
    var thu = root.querySelector("[data-xg-thu]");
    if (thu) thu.addEventListener("click", function () {
      root.classList.toggle("collapsed");
      thu.textContent = root.classList.contains("collapsed") ? "+" : "–";
    });
    var dong = root.querySelector("[data-xg-dong]");
    if (dong) dong.addEventListener("click", function () { dongCard(); });
    var check = root.querySelector("[data-xg-check]");
    if (check) check.addEventListener("click", function () { if (monitor) monitor.check(); });
    var stop = root.querySelector("[data-xg-stop]");
    if (stop) stop.addEventListener("click", function () {
      if (monitor) monitor.stop();
      setBot("Đã dừng theo dõi. Bạn có thể bấm Kiểm tra lại sau.", "");
    });
    return root;
  }
  function setTitle(t) { ensure(); var x = el("[data-xg-title]"); if (x) x.textContent = t; }
  function setState(t) { ensure(); var x = el("[data-xg-state]"); if (x) x.textContent = t; }
  function setBar(p, cls) {
    ensure();
    var b = el("[data-xg-bar]");
    if (b) {
      b.style.width = Math.max(0, Math.min(100, p)) + "%";
      b.classList.toggle("ok", cls === "ok");
      b.classList.toggle("err", cls === "err");
    }
  }
  function tick() {
    ensure();
    var t = el("[data-xg-time]");
    if (t && startAt) t.textContent = fmt(Date.now() - startAt);
  }
  function capNhatTong() {
    ensure();
    var tong = total || files.length || 0;
    var done = 0, err = 0, diem = 0;
    files.forEach(function (f) {
      if (f.trangThai === "xong") { done++; diem += 100; }
      else if (f.trangThai === "loi") { done++; err++; diem += 100; }
      else diem += f.pct || 0;
    });
    var pct = tong ? Math.round(diem / tong) : 0;
    var c = el("[data-xg-count]"); if (c) c.textContent = done + "/" + tong + " tệp";
    if (!finished) {
      setTitle("⏳ Đang xử lý " + done + "/" + tong + " tệp…");
      setState(err ? (err + " tệp lỗi") : (files.some(function (f) { return f.trangThai === "dang"; }) ? "Đang gửi…" : "Đang chờ…"));
      setBar(pct);
    } else {
      setTitle(err ? "⚠ Xong " + done + "/" + tong + " tệp (" + err + " lỗi)" : "✅ Đã hoàn tất " + done + "/" + tong + " tệp!");
      setState(err ? "Có tệp lỗi — xem danh sách" : "Xong");
      setBar(100, err ? "err" : "ok");
    }
  }
  function batDau(tieuDe, tong) {
    ensure();
    finished = false; active = true; files = []; total = Number(tong) || 0;
    startAt = Date.now();
    if (timer) clearInterval(timer);
    timer = setInterval(tick, 1000);
    root.classList.remove("collapsed");
    root.classList.add("show");
    root.classList.remove("done", "error");
    var f = el("[data-xg-files]"); if (f) f.innerHTML = "";
    var bot = el("[data-xg-bot]"); if (bot) { bot.hidden = true; bot.className = "xg-progress-bot"; bot.textContent = ""; }
    var log = el("[data-xg-log]"); if (log) { log.hidden = true; log.removeAttribute("href"); }
    setTitle(tieuDe || "Đang xử lý…"); setState("Đang chờ…"); setBar(0); tick();
    return root;
  }
  function them(ten) {
    ensure();
    if (!root.classList.contains("show")) batDau("Đang xử lý…", 0);
    var id = "xg-f-" + (files.length + 1) + "-" + Date.now().toString(36);
    var f = { id: id, ten: String(ten || "tệp"), trangThai: "cho", pct: 0, loi: "" };
    files.push(f);
    if (!total) total = files.length;
    var list = el("[data-xg-files]");
    if (list) {
      var row = document.createElement("div");
      row.className = "xg-progress-file";
      row.dataset.xgId = id;
      row.innerHTML = '<span class="ten">' + esc(f.ten) + '</span><span class="trang">⏳ Chờ úp</span>';
      list.appendChild(row);
    }
    capNhatTong();
    return id;
  }
  function capNhat(id, trangThai, pct, loi) {
    var f = files.filter(function (x) { return x.id === id; })[0];
    if (!f) return;
    f.trangThai = trangThai || f.trangThai;
    if (typeof pct === "number") f.pct = Math.max(0, Math.min(100, pct));
    if (loi) f.loi = String(loi);
    if (f.trangThai === "xong") f.pct = 100;
    var row = el('[data-xg-id="' + id + '"]');
    if (row) {
      row.className = "xg-progress-file " + f.trangThai;
      var t = row.querySelector(".trang");
      if (t) {
        if (f.trangThai === "cho") t.textContent = "⏳ Chờ úp";
        else if (f.trangThai === "dang") t.textContent = "⬆️ Đang úp — " + Math.round(f.pct) + "%";
        else if (f.trangThai === "xong") t.textContent = "✓ Đã úp lên GitHub";
        else t.textContent = "✗ Lỗi — " + (f.loi || "không rõ");
      }
    }
    capNhatTong();
  }
  function ketThuc() {
    finished = true; active = false;
    if (timer) { clearInterval(timer); timer = null; }
    capNhatTong();
  }
  function dongCard() {
    if (root) root.classList.remove("show");
    if (timer) { clearInterval(timer); timer = null; }
  }
  function botHtml(text, pct, subLeft, cls) { var p = Math.max(0, Math.min(100, Math.round(pct || 0))); return "<div>" + text + "</div>" + '<div class="xg-bot-track"><i class="xg-bot-bar ' + (cls || "") + '" style="width:' + p + '%"></i></div>' + '<div class="xg-bot-meta"><span>' + esc(subLeft || "") + '</span><b>' + p + '%</b></div>'; } function setBot(html, cls) {
    ensure();
    var b = el("[data-xg-bot]");
    if (!b) return;
    b.hidden = false;
    b.className = "xg-progress-bot show " + (cls || "");
    b.innerHTML = html;
  }
  function logLink(url) {
    var a = el("[data-xg-log]");
    if (a) { a.hidden = !url; if (url) a.href = url; }
  }
  function headers() {
    var h = { Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28" };
    try { if (window.XG && XG.token()) h.Authorization = "Bearer " + XG.token(); } catch (e) {}
    return h;
  }
  async function layRuns(wf) {
    var r = await fetch("https://api.github.com/repos/" + (window.XG ? XG.REPO : "huuducbkb/game-hong-duc-lam") +
      "/actions/workflows/" + encodeURIComponent(wf) + "/runs?per_page=8", { headers: headers(), cache: "no-store" });
    if (!r.ok) throw new Error("GitHub HTTP " + r.status);
    return await r.json();
  }
  async function layStep(runId) {
    try {
      var r = await fetch("https://api.github.com/repos/" + XG.REPO + "/actions/runs/" + runId + "/jobs", { headers: headers(), cache: "no-store" });
      if (!r.ok) return null;
      var d = await r.json();
      var total = 0, done = 0, cur = "", inProg = false; if (d.jobs) {
        d.jobs.forEach(function (job) { (job.steps || []).forEach(function (st) { total++; if (st.status === "completed") done++; else if (st.status === "in_progress") { inProg = true; if (!cur) cur = st.name || ""; } }); });
        var pct = total ? Math.round(((done + (inProg ? 0.5 : 0)) / total) * 100) : 0; if (pct >= 100 && inProg) pct = 95; return { name: cur, done: done, total: total, pct: pct, inProg: inProg };
      }
    } catch (e) {}
    return null;
  }
  function theoDoiWorkflow(opt) {
    opt = opt || {};
    var wf = opt.workflow;
    if (!wf) return null;
    if (monitor && monitor.stop) { try { monitor.stop(); } catch (e) {} }
    ensure();
    var stopped = false, timer = null, mode = "run", runId = null, first = Date.now(), pagesId = null;
    // sha: commit vừa up (Contents API trả về). Có sha thì chỉ bám run của đúng
    // commit đó — tránh bắt run `skipped` của commit khác trong cùng 90 giây.
    var sha = String(opt.sha || "").toLowerCase();
    var choSkip = opt.choSkip || 45000;
    var label = opt.label || "Bot xử lý";
    function bot(html, cls) { setBot(html, cls); }
    function stop() {
      stopped = true;
      if (timer) { clearInterval(timer); timer = null; }
    }
    async function checkPages() {
      if (stopped) return;
      var d = await layRuns("pages.yml");
      var runs = (d.workflow_runs || []).filter(function (r) {
        return r.conclusion !== "cancelled" && r.conclusion !== "skipped" &&
          new Date(r.created_at || 0).getTime() >= first - 90000;
      });
      var run = runs[0];
      if (!run) { bot(botHtml("📦 Đã xử lý xong — đang chờ GitHub Pages…", 90, "Đang deploy Pages", ""), ""); return; }
      if (run.status !== "completed") {
        bot(botHtml("📦 Đang chờ GitHub Pages #" + run.run_number + "… (" + fmt(Date.now() - first) + ")", 94, "Đang triển khai lên web", ""), "");
        return;
      }
      if (run.conclusion === "success") {
        bot(botHtml("✅ Đã tách nền &amp; lên game!", 100, "Hoàn tất", "ok"), "ok");
        stop();
        if (opt.onDone) opt.onDone(run);
      } else {
        bot(botHtml("❌ Pages lỗi — mở log để xem.", 100, "Lỗi — mở log để xem", "err"), "err");
        logLink(run.html_url || "");
        stop();
        if (opt.onFail) opt.onFail(run);
      }
    }
    async function check() {
      if (stopped) return;
      try {
        if (mode === "pages") { await checkPages(); return; }
        var d = await layRuns(wf);
        var runs = (d.workflow_runs || []).filter(function (r) {
          if (new Date(r.created_at || 0).getTime() < first - 90000) return false;
          if (sha && String(r.head_sha || "").toLowerCase() !== sha) return false;
          return true;
        });
        // Run bị concurrency huỷ, hoặc bị `if` của workflow bỏ qua (commit có
        // [skip tach-nen]) KHÔNG phải lỗi — bỏ qua để chờ đúng run của commit vừa up.
        var run = runs.filter(function (r) {
          return r.conclusion !== "cancelled" && r.conclusion !== "skipped";
        })[0];
        if (!run) {
          if (runs.length && Date.now() - first > choSkip) {
            bot(botHtml("⚪ Bot bỏ qua commit này — không có gì để xử lý (không phải lỗi).", 100, "Bot bỏ qua", "ok"), "ok");
            stop();
            if (opt.onSkip) opt.onSkip(runs[0]);
            return;
          }
          bot(botHtml("⏳ Đã gửi xong — đang chờ bot nhận việc… (" + fmt(Date.now() - first) + ")", 5,
            runs.length ? "Run này đã bị bỏ qua — chờ run mới của commit vừa up" : "Chờ xếp hàng", ""), "");
          return;
        }
        runId = run.id;
        if (run.status === "completed") {
          if (run.conclusion === "success") {
            if (wf === "tach-nen-taq.yml") {
              mode = "pages";
              bot(botHtml("✅ Bot tách nền xong — đang chờ GitHub Pages…", 90, "Đang deploy Pages", ""), "");
              await checkPages();
            } else {
              bot(botHtml("✅ Đã xử lý &amp; lên trang!", 100, "Hoàn tất", "ok"), "ok");
              stop();
              if (opt.onDone) opt.onDone(run);
            }
          } else {
            bot(botHtml("❌ Bot lỗi (" + esc(run.conclusion || "failure") + ") — mở log để xem.", 100, "Lỗi — mở log để xem", "err"), "err");
            logLink(run.html_url || "");
            stop();
            if (opt.onFail) opt.onFail(run);
          }
          return;
        }
        var info = await layStep(run.id); var step = info && info.name ? info.name : ""; var pct = info && info.total ? Math.max(5, info.pct) : 8; var stepTxt = info && info.total ? ("Bước " + Math.min(info.done + (info.inProg ? 1 : 0), info.total) + "/" + info.total) : "Đang xử lý…";
        var ten = run.display_title || run.name || label;
        bot(botHtml("🤖 " + esc(label) + " #" + run.run_number + " đang chạy" +
          (step ? ' — bước: "' + esc(step) + '"' : "") +
          " (đã chạy " + fmt(Date.now() - first) + ")", pct, stepTxt, ""), "");
      } catch (e) {
        bot("⚠ Không đọc được trạng thái bot: " + esc(e.message || e), "err");
      }
    }
    bot("⏳ Đang chờ bot GitHub Actions…");
    timer = setInterval(check, opt.interval || 15000);
    check();
    monitor = { stop: stop, check: check };
    return monitor;
  }
  return {
    batDau: batDau, them: them, capNhat: capNhat, ketThuc: ketThuc,
    dong: dongCard, setBot: setBot, theoDoiWorkflow: theoDoiWorkflow,
    element: function () { return ensure(); }
  };
})();
