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
      Accept: "application/vnd.github+json",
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

  async function dat(nhanh, duong, blob, msg) {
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
    await api("/repos/" + REPO + "/contents/" + duong, { method: "PUT", body: body });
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
  async function guiAnh(nhanh, file, ma, baoTienTrinh) {
    if (baoTienTrinh) baoTienTrinh("Đang nén ảnh trên máy…");
    var nen = await nenAnh(file);
    var duong = "xuong-inbox/" + ma + "/" + ma + "." + nen.duoi;
    if (baoTienTrinh) baoTienTrinh("Đang đưa ảnh lên (" + Math.round(nen.blob.size / 1024) + " KB)…");
    await dat(nhanh, duong, nen.blob, "Xưởng ảnh: " + ma);
    return duong;
  }

  /* Gửi file tiếng cho đúng mã cảnh. */
  async function guiAm(nhanh, blob, ma, ten, baoTienTrinh) {
    var duong = "xuong-am-inbox/" + ma + "/" + ten;
    if (baoTienTrinh) baoTienTrinh("Đang đưa tiếng lên (" + Math.round(blob.size / 1024) + " KB)…");
    await dat(nhanh, duong, blob, "Xưởng âm: " + ma);
    return duong;
  }

  /* Gửi video: cắt mảnh 8 MB rồi đẩy mẩu tin cuối cùng. Mẩu tin là dấu hiệu
     duy nhất để workflow ghép — đẩy nó sau khi đủ mảnh nên không bao giờ ghép
     một file còn thiếu phần. */
  async function guiVideo(nhanh, file, baoTienTrinh) {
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
                 "Video: mảnh " + (i + 1) + "/" + tong);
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
    if (e.status === 404) return "Không thấy repo hoặc token không được cấp quyền vào repo này.";
    if (e.status === 422) return "File quá lớn hoặc dữ liệu không hợp lệ.";
    return e.message || String(e);
  }

  return {
    REPO: REPO, MAIN: MAIN, KHOA_TOKEN: KHOA_TOKEN, TRAN_MB: TRAN_MB,
    token: token, luuToken: luuToken, quenToken: quenToken,
    hienTT: hienTT, api: api, kiemToken: kiemToken, b64: b64,
    taoNhanh: taoNhanh, dat: dat, baoXong: baoXong,
    nenAnh: nenAnh, guiAnh: guiAnh, guiAm: guiAm, guiVideo: guiVideo,
    loi: loi
  };
})();
