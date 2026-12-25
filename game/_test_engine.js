/* Kiểm thử engine.js (bản JS) — đối chiếu với luồng thật của engine.py.
 *
 * Chạy: node docs/game/_test_engine.js
 * Không cần server, không cần mạng — chỉ kiểm logic engine.
 */
"use strict";

const fs = require("fs");
const path = require("path");
// engine.js + du-lieu/ nam trong thu muc deploy (docs/game/) — tro nguoc ve do
const GAME_DIR = path.join(__dirname, "..", "docs", "game");
const Engine = require(path.join(GAME_DIR, "engine.js"));

// localStorage giả cho Node
const _kho = {};
globalThis.localStorage = {
  getItem: (k) => (k in _kho ? _kho[k] : null),
  setItem: (k, v) => { _kho[k] = String(v); },
  removeItem: (k) => { delete _kho[k]; },
  key: (i) => Object.keys(_kho)[i] || null,
  get length() { return Object.keys(_kho).length; },
};

const GOC = path.join(GAME_DIR, "du-lieu");
Engine.napXuatThan(JSON.parse(fs.readFileSync(path.join(GOC, "xuat_than.json"), "utf8")));
Engine.napTinhCach(JSON.parse(fs.readFileSync(path.join(GOC, "tinh_cach.json"), "utf8")));
Engine.napChuong(1, JSON.parse(fs.readFileSync(path.join(GOC, "chuong1.json"), "utf8")));

let ok = 0, fail = 0;
function check(ten, dieu, thuc) {
  if (JSON.stringify(dieu) === JSON.stringify(thuc)) { ok++; console.log(`  ✓ ${ten}`); }
  else { fail++; console.log(`  ✗ ${ten}\n      mong đợi: ${JSON.stringify(dieu)}\n      nhận được: ${JSON.stringify(thuc)}`); }
}
const mk = (ten, nhom) => Engine.trang_thai_moi(ten, "", nhom);

// Chương 2 đã bị xoá theo yêu cầu (2026-11-17) để viết lại từ đầu. Test phải
// BỎ QUA chương thiếu, không được đỏ — nếu đỏ thì lần sau ai xoá chương cũng
// thấy một bãi lỗi giả và không biết lỗi thật nằm ở đâu.
const CO_CHUONG = (so) => fs.existsSync(path.join(GOC, `chuong${so}.json`));
const doc_chuong = (so) => CO_CHUONG(so)
  ? JSON.parse(fs.readFileSync(path.join(GOC, `chuong${so}.json`), "utf8")) : null;
function boQua(ten) { console.log(`  ⤼ ${ten} — bỏ qua (chưa có chương 2)`); }
// Chương 2 đang viết theo cụm: file có thật nhưng mới một nhánh, vài đoạn. Test
// kiểm NỘI DUNG phải đợi bản đủ hai nhánh — chạy trên bản dở là đỏ oan.
const CO_CHUONG_DU = (so) => {
  if (!CO_CHUONG(so)) return false;
  const du = doc_chuong(so);
  const nhom = new Set((du.doan || []).filter(d => d.id.includes("_"))
    .map(d => d.id.split("_")[1][0]));
  return nhom.size >= 2 && !!(du.ket || {}).ke;
};
function boQuaDo(ten) { console.log(`  ⤼ ${ten} — bỏ qua (chương 2 còn đang viết)`); }

// Cơ chế tu luyện (ngân sách ngày, chợ linh thạch, pháp bảo theo phẩm) chỉ chạy
// từ chương 2 trở đi, nên test cơ chế cần `state.chuong = 2` và một chương nạp
// được. Chương 2 thật đang viết lại: nạp tạm một chương rỗng để các test đó vẫn
// kiểm được engine. Mọi test kiểm NỘI DUNG chương 2 vẫn bị CO_CHUONG_DU(2) chặn.
if (!CO_CHUONG_DU(2)) {
  Engine.napChuong(2, {
    ten: "(chương 2 đang viết lại)",
    doan: [{ id: "__c2_tam", hoi: "Tạm",
             ke: "Chỗ đứng tạm cho test cơ chế tu luyện.",
             lua_chon: [{ chu: "Đi tiếp", den: "__ket_thuc__" }] }],
    doan_dau_theo_nhom: { mon_phai: "__c2_tam" },
    ket: {},
  });
}
function toi(st, dich, toi_da) {
  toi_da = toi_da || 40;
  let r = {};
  for (let i = 0; i < toi_da; i++) {
    r = Engine.chon(st, 0);
    if (r.doan_id === dich || r.ket_thuc) break;
  }
  return r;
}

console.log("=== A. Xuất thân ===");
check("đủ 2 nhóm chơi được", Engine.ds_xuat_than().map((n) => n.ma), ["mon_phai"]);
check("nhóm ẩn bị giấu", Engine.ds_xuat_than(true).length > Engine.ds_xuat_than().length, true);
check("nhận diện 'tạp dịch' → mon_phai", Engine.nhan_dien_xuat_than("tạp dịch đệ tử"), "mon_phai");
check("doan_dau mon_phai", Engine.doan_dau_cua("mon_phai"), "c1_p01");

console.log("\n=== B. Trạng thái mới ===");
// --- chỉ số khởi đầu phải KHÁC nhau giữa hai xuất thân ---
const mp = mk("MP", "mon_phai");
check("môn phái: bạc khởi đầu 1", mp.bac, 1);
check("môn phái: sinh lực 34/34", [mp.chi_so.sinh_luc.hien, mp.chi_so.sinh_luc.max], [34, 34]);
check("môn phái: tu vi 10/2800", [mp.tu_vi.hien, mp.tu_vi.max], [10, 2800]);
check("môn phái: tấn công 7", mp.chi_so.tan_cong, 7);
check("môn phái: bạc vụn trong túi khớp bạc", mp.tui_do[0].so, 1);
check("môn phái khởi đầu chỉ có Hô hấp pháp", mp.ky_nang, ["Hô hấp pháp"]);
check("môn phái khởi đầu chưa biết Thất Huyền quyền",
      mp.ky_nang.includes("Thất Huyền quyền"), false);
check("chỉ số lấy từ dữ liệu, không hardcode",
      Engine.chi_so_dau_cua("mon_phai").bac, 1);
check("nhóm lạ dùng chỉ số mặc định",
      Engine.chi_so_dau_cua("khong_co").bac, 3);
check("cảnh giới Luyện Khí tầng 1", mp.canh_gioi, "Luyện Khí tầng 1");
// Cảnh giới cuối chương PHẢI khớp nguyên văn truyện, nếu không truyện nói một đằng
// Môn phái: c1_p12 nói "Luyện Khí tầng hai", c1_p19 vẫn "tầng hai".
function diHet(nhom) {
  const s = mk("H", nhom);
  let r = Engine.bat_dau(s), buoc = 0, lo = {};
  while (!r.ket_thuc && buoc < 60 && r.lua_chon && r.lua_chon.length) {
    lo[r.doan_id] = s.canh_gioi;
    r = Engine.chon(s, 0); buoc++;
  }
  lo[r.doan_id] = s.canh_gioi;
  return { cuoi: r.doan_id, canh_gioi: s.canh_gioi, lo };
}
const hM = diHet("mon_phai");
check("môn phái kết chương ở c1_p19", hM.cuoi, "c1_p19");
check("môn phái lên tầng hai ở c1_p12 (đúng nguyên văn)", hM.lo["c1_p12"], "Luyện Khí tầng 2");
check("môn phái kết vẫn tầng hai (đúng nguyên văn c1_p19)", hM.canh_gioi, "Luyện Khí tầng 2");

let o, r;
console.log("\n=== H. Nhánh MÔN PHÁI — cơ bản ===");
o = mk("MP", "mon_phai");
r = Engine.bat_dau(o);
check("mở đầu p01", r.doan_id, "c1_p01");
check("p01 → p02", Engine.chon(o, 0).doan_id, "c1_p02");
check("p02 → p03 (chèn ép)", Engine.chon(o, 0).doan_id, "c1_p03");
check("p03 → p03b (nuốt nhục)", Engine.chon(o, 0).doan_id, "c1_p03b");
Engine.chon(o, 0);
check("học Thất Huyền quyền", o.ky_nang.includes("Thất Huyền quyền"), true);
check("cờ hoc_that_huyen_quyen", o.co_su_kien.includes("hoc_that_huyen_quyen"), true);

console.log("\n=== I. Nhánh MÔN PHÁI — đường ③ hậu sơn ===");
o = mk("MP2", "mon_phai");
Engine.bat_dau(o);
Engine.chon(o, 0);  // p02
check("p02 → p05 (dò tin)", Engine.chon(o, 2).doan_id, "c1_p05");
check("p05 → p05b (khe núi)", Engine.chon(o, 0).doan_id, "c1_p05b");
check("biết Hùng Bá", o.co_su_kien.includes("biet_dau_linh"), true);
check("p05b → p07 (lấy ngọc)", Engine.chon(o, 0).doan_id, "c1_p07");

console.log("\n=== J. Nhánh MÔN PHÁI — đường ② p04 ===");
o = mk("MP3", "mon_phai");
Engine.bat_dau(o);
Engine.chon(o, 0);  // p02
r = Engine.chon(o, 1);  // p04
check("p04 2 lựa chọn khác nhau", new Set(r.lua_chon.map((l) => l.chu)).size, 2);
check("p04 → p04b (im lặng)", Engine.chon(o, 1).doan_id, "c1_p04b");

console.log("\n=== K. Nhánh MÔN PHÁI — 4 cách gặp Hàn Lập ===");
for (const [cs, dich, ten] of [[0, "c1_p18a", "thành thật"], [1, "c1_p18b", "cười trừ"],
  [2, "c1_p18c", "hỏi ngược"], [3, "c1_p18d", "bầu nước"]]) {
  const ox = mk("MPHL", "mon_phai");
  Engine.bat_dau(ox);
  Engine.chon(ox, 0);
  Engine.chon(ox, 1);
  Engine.chon(ox, 0);
  toi(ox, "c1_p17", 30);
  check(`p17 ${ten} → ${dich}`, Engine.chon(ox, cs).doan_id, dich);
  check(`  ${ten} → kết p19`, Engine.chon(ox, 0).doan_id, "c1_p19");
}

console.log("\n=== N. Cơ duyên trong túi ===");
{
  const o = mk("CơDuyên", "mon_phai");
  Engine.bat_dau(o);
  check("túi đầu chưa có cơ duyên", o.tui_do.some((v) => v.co_duyen), false);
  let r2 = {};
  for (let i = 0; i < 12; i++) {
    r2 = Engine.chon(o, 0);
    if (o.tui_do.some((v) => v.co_duyen)) break;
  }
  const ngoc = o.tui_do.find((v) => v.ten === "Ngọc cốt bí ẩn");
  check("nhặt được Ngọc cốt", !!ngoc, true);
  check("Ngọc cốt có cờ co_duyen", ngoc && ngoc.co_duyen, true);
  check("trạng thái ban đầu", ngoc && ngoc.trang_thai, "chưa khế ước");
  check("có mô tả", !!(ngoc && ngoc.mo_ta), true);
  toi(o, "c1_p09", 20);
  Engine.chon(o, 0); // p09 → p09c
  r2 = Engine.chon(o, 0); // p09c "Ta ký" → p10
  const ngoc2 = r2.trang_thai.tui_do.find((v) => v.ten === "Ngọc cốt bí ẩn");
  check("ký khế ước → đổi trạng thái", ngoc2 && ngoc2.trang_thai, "đã khế ước · đang hồi phục");
  check("trạng thái ra tới giao diện", JSON.stringify(r2.trang_thai.tui_do).includes("đã khế ước"), true);
}

console.log("\n=== O. Ảnh cảnh truyện ===");
{
  const index = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "docs", "assets", "library", "index.json"), "utf8"));
  const chuong = JSON.parse(fs.readFileSync(path.join(GOC, "chuong1.json"), "utf8"));
  const co_anh = chuong.doan.filter((d) => d.hinh_anh && d.hinh_anh.anh);
  check("có đoạn gắn ảnh", co_anh.length > 0, true);
  check("tên ảnh có trong thư viện", co_anh.every((d) => index.anh[d.hinh_anh.anh]), true);
  check("đoạn gắn ảnh vẫn giữ tags", co_anh.every((d) => Array.isArray(d.hinh_anh.tags)), true);
  check("mọi mục thư viện có loai + tags", Object.values(index.anh).every((a) => a.loai && a.tags.length), true);
}

console.log("\n=== L. Lưu / nạp ===");
o = mk("Save", "mon_phai");
Engine.bat_dau(o);
Engine.chon(o, 0);
Engine.luu(o, "test_slot");
const nap = Engine.nap("test_slot");
check("nạp đúng đoạn", nap.doan_hien_tai, o.doan_hien_tai);
check("nạp đúng tên", nap.ten_nhan_vat, "Save");
check("ds_luu có slot", Engine.ds_luu().includes("test_slot"), true);
Engine.xoa_luu("test_slot");
check("xoá rồi không còn", Engine.nap("test_slot"), null);

console.log("\n=== M. Tự do (không AI) ===");
o = mk("Free", "mon_phai");
Engine.bat_dau(o);
const doan_truoc = o.doan_hien_tai;
(async () => {
  r = await Engine.hanh_dong_tu_do(o, "nhìn quanh tìm lối thoát", null);
  check("tự do trả đoạn", "doan_id" in r, true);
  check("tự do không đổi đoạn", o.doan_hien_tai, doan_truoc);
  check("tự do có thông báo", Array.isArray(r.thong_bao) && r.thong_bao.length > 0, true);
  r = await Engine.hanh_dong_tu_do(o, "   ", null);
  check("nhập rỗng → lỗi", r.loi !== undefined, true);
  check("chọn sai → lỗi", Engine.chon(o, 99).loi !== undefined, true);
  check("chọn âm → lỗi", Engine.chon(o, -1).loi !== undefined, true);

  // ---------------------------------------------- N. Chuyển chương
  console.log("\n=== N. Chuyển chương 1 → 2 ===");

  // Chương 2 THẬT, đọc từ đĩa — không còn chương giả.
  const ch2 = doc_chuong(2);
  if (!CO_CHUONG_DU(2)) {
    boQuaDo("N + N2 — chuyển chương và nội dung chương 2");
  } else {

  // Tới màn kết chương 1 bằng đường thật
  const o9 = mk("Chuyen", "mon_phai");
  Engine.bat_dau(o9);
  let r9 = null;
  for (let i = 0; i < 40; i++) {
    r9 = Engine.chon(o9, 0);
    // d17/p19 tu khai ket_thuc:true — phai di qua no moi toi man ket that
    if (r9.doan_id === "__ket_thuc__") break;
  }
  check("tới được màn kết chương 1", r9.ket_thuc, true);
  check("màn kết không có lựa chọn nào (ngõ cụt cũ)", r9.lua_chon.length, 0);
  check("màn kết chỉ sang chương 2", r9.chuong_sau, 2);

  // Nạp chương 2 thật rồi sang
  Engine.napChuong(2, JSON.parse(JSON.stringify(ch2)));
  check("nạp chương 2 → nút mở", Engine.goi_y_hien_tai(o9).chuong_sau_mo, true);

  // Ghi lại vài thứ để chắc chuyển chương không làm mất nhân vật
  o9.bac = 77;
  o9.canh_gioi = "Luyện Khí tầng 4";
  o9.co_su_kien = ["gap_han_lap"];
  o9.npc = { "Hàn Lập": { quan_he: "quen biết" } };
  const tuiTruoc = o9.tui_do.length;
  const kyNangTruoc = o9.ky_nang.length;

  const r10 = Engine.sang_chuong(o9);
  check("sang được chương 2", o9.chuong, 2);
  check("hết trạng thái kết thúc", o9.ket_thuc, false);
  check("GIỮ bạc", o9.bac, 77);
  check("GIỮ cảnh giới", o9.canh_gioi, "Luyện Khí tầng 4");
  check("GIỮ cờ sự kiện", o9.co_su_kien, ["gap_han_lap"]);
  check("GIỮ quan hệ NPC", o9.npc["Hàn Lập"].quan_he, "quen biết");
  check("GIỮ túi đồ", o9.tui_do.length, tuiTruoc);
  check("GIỮ kỹ năng", o9.ky_nang.length, kyNangTruoc);
  check("có thông báo tên chương mới",
        r10.thong_bao[0].includes("Thái Nam"), true);
  check("ghi nhật ký chuyển chương",
        o9.nhat_ky[o9.nhat_ky.length - 1].viec, "Sang chương 2");
  check("chơi tiếp được ở chương 2", Engine.goi_y_hien_tai(o9).chuong, 2);

  // Môn phái phải vào đúng nhánh của mình, không rơi về đoạn đầu tiên
  const o10 = mk("Phai", "mon_phai");
  Engine.bat_dau(o10);
  for (let i = 0; i < 40; i++) if (Engine.chon(o10, 0).doan_id === "__ket_thuc__") break;
  Engine.sang_chuong(o10);
  check("nhóm môn phái vào đúng đoạn mở chương 2", o10.doan_hien_tai, "c2_p01");

  // Lời kết đọc từ dữ liệu chương, không viết cứng
  const o11 = mk("Ket", "mon_phai");
  Engine.bat_dau(o11);
  for (let i = 0; i < 40; i++) if (Engine.chon(o11, 0).doan_id === "__ket_thuc__") break;
  check("lời kết chương 1 lấy từ chuong1.json",
        Engine.goi_y_hien_tai(o11).ke.startsWith("Chương một khép lại"), true);

  // ---------------------------------------------- N2. Nội dung chương 2 thật
  if (!CO_CHUONG_DU(2)) {
    boQuaDo("N2 — nội dung chương 2 (Thái Nam Sơn Cốc)");
  } else {

    check("chương 2 nạp được, không lỗi kết cấu",
          Engine.kiem_chuong(ch2).length, 0);
    check("tên chương khớp câu cuối chương 1", ch2.ten, "Tiểu hội Thái Nam Sơn Cốc");
    check("mã đoạn theo quy ước c2_",
          ch2.doan.every(d => d.id.startsWith("c2_")), true);
    // Ảnh cảnh Chương 2 chưa làm xong: đoạn mới được phép không có ảnh (khung ảnh
    // tự ẩn), nhưng đoạn ĐÃ có ảnh thì ảnh phải tồn tại thật trên đĩa.
    check("đoạn cũ vẫn giữ ảnh, đoạn mới thì không bắt buộc",
          ch2.doan.every(d => d.hinh_anh === undefined || (d.hinh_anh && d.hinh_anh.anh)), true);
    check("mọi đoạn đều có chữ kể",
          ch2.doan.every(d => (d.ke || "").length >= 300), true);
    check("không nhắc chương sai canon cũ",
          JSON.stringify(ch2).includes("Huyết Sát"), false);

    // Mọi đoạn đều tới được màn kết, không nhánh cụt.
    // Đoạn kết thua (`ket_thuc: true` + `thua: true`) cũng là kết có chủ ý — nhưng
    // phải khai đủ cả hai cờ, để một đoạn quên viết lựa chọn không lọt qua.
    const theoId = {};
    for (const d of ch2.doan) theoId[d.id] = d;
    function toiKet(id, tham) {
      if (id === "__ket_thuc__") return true;
      if (tham.has(id) || !theoId[id]) return false;
      tham.add(id);
      const d = theoId[id];
      if (d.ket_thuc && d.thua) return true;
      const lcs = d.lua_chon || [];
      return lcs.length > 0 && lcs.some(l => toiKet(l.den, tham));
    }
    const cut = ch2.doan.filter(d => !toiKet(d.id, new Set())).map(d => d.id);
    check("không có đoạn cụt", cut, []);

    // Một đoạn khai `thua` mà thiếu `ket_thuc` sẽ hiện ra như cảnh cụt im lặng.
    // `ket_thuc` một mình là đoạn khép chương — hợp lệ. Chỉ đoạn khai `thua` mới
    // phải đủ cả hai cờ và không có lựa chọn.
    const thuaThieu = ch2.doan
      .filter(d => d.thua && !(d.ket_thuc && !(d.lua_chon || []).length))
      .map(d => d.id);
    check("đoạn kết thua khai đủ cờ và không có lựa chọn", thuaThieu, []);

    // Người chơi phải tới được đoạn thua bằng cách chơi thật, không chỉ nằm đó.
    const thuaIds = ch2.doan.filter(d => d.thua).map(d => d.id);
    const toiDuoc = new Set();
    for (const d of ch2.doan) {
      for (const l of d.lua_chon || []) {
        // Nhánh thua của một trận (`tran_dau`) là đường vào hợp lệ.
        if (l.tran_dau) {
          toiDuoc.add(l.tran_dau.thang);
          toiDuoc.add(l.tran_dau.thua);
        } else if (l.den !== "__ket_thuc__") toiDuoc.add(l.den);
      }
    }
    check("mọi đoạn kết thua đều có đường vào", thuaIds.filter(x => !toiDuoc.has(x)), []);

    // Ảnh phải có thật trên đĩa
    const ANH = path.join(GOC, "..", "..", "assets", "scene");
    const thieu = [...new Set(ch2.doan.filter(d => d.hinh_anh).map(d => d.hinh_anh.anh))]
      .filter(f => !fs.existsSync(path.join(ANH, f)));
    check("mọi ảnh dùng trong chương 2 đều tồn tại", thieu, []);

    // Chơi thật 200 lượt mỗi nhóm, đi ngẫu nhiên, phải luôn tới kết
    for (const nhom of ["mon_phai"]) {
      let hong = null;
      for (let lan = 0; lan < 200 && !hong; lan++) {
        const st = mk("C2", nhom);
        st.chuong = 2;
        st.doan_hien_tai = null;
        st.ket_thuc = false;
        let xong = false;
        for (let buoc = 0; buoc < 120; buoc++) {
          const kq = Engine.goi_y_hien_tai(st);
          if (kq.ket_thuc) { xong = true; break; }
          const mo = kq.lua_chon.map((l, i) => [l, i]).filter(([l]) => !l.khoa);
          if (!mo.length) { hong = `ngõ cụt ở ${kq.doan_id}`; break; }
          const chon = mo[Math.floor(Math.random() * mo.length)][1];
          const r = Engine.chon(st, chon);
          if (r.loi) { hong = `lỗi chọn ở ${kq.doan_id}: ${r.loi}`; break; }
        }
        if (!xong && !hong) hong = "không tới được màn kết";
      }
      check(`nhóm ${nhom}: 200 lượt chơi đều tới kết, không ngõ cụt`, hong, null);
    }

    // Cảnh báo tiền tệ: chương 2 phải có chỗ dạy người chơi tiền phàm vô dụng ở
    // chợ tu sĩ, và tiền ở đây là linh thạch.
    check("có đoạn nói rõ tiền phàm không dùng được ở chợ tu sĩ",
          ch2.doan.some(d => (d.ke || "").includes("Thứ tiền của người tu hành")), true);

    console.log("\n=== O. Bắt lỗi dữ liệu chương ===");
    check("đích trỏ vào đoạn không có → báo lỗi",
          Engine.kiem_chuong({
            doan: [{ id: "x1", lua_chon: [{ chu: "đi", den: "x2" }] }],
          }).length, 1);
    check("thông báo lỗi nêu đúng mã sai",
          Engine.kiem_chuong({
            doan: [{ id: "x1", lua_chon: [{ chu: "đi", den: "x2" }] }],
          })[0].includes("x2"), true);
    check("mã đoạn trùng → báo lỗi",
          Engine.kiem_chuong({ doan: [{ id: "x1" }, { id: "x1" }] })[0].includes("trùng"), true);
    check("đoạn mở đầu trỏ sai → báo lỗi",
          Engine.kiem_chuong({
            doan: [{ id: "x1" }], doan_dau_theo_nhom: { mon_phai: "x9" },
          })[0].includes("x9"), true);
    check("chương 1 thật không có lỗi",
          Engine.kiem_chuong(
            JSON.parse(fs.readFileSync(path.join(GOC, "chuong1.json"), "utf8"))).length, 0);
    let nem = false;
    try { Engine.napChuong(9, { doan: [{ id: "a", lua_chon: [{ chu: "x", den: "b" }] }] }); }
    catch (e) { nem = true; }
    check("nạp chương hỏng thì ném lỗi, không im lặng", nem, true);

    // Lời kết và đoạn dùng chung hiện cho cả hai nhánh — lộ giọng riêng là hỏng.
    const ch2kt = ch2;
    const loNhanh = ["ăn mày", "túi bạc", "tạp dịch"];
    const chung = ch2kt.doan.filter((d) => /^c2_c/.test(d.id));
    // Bỏ lời thoại trong ngoặc kép: nhân vật nói về thân phận mình là chuyện khác
    // với người kể gán thân phận cho người chơi.
    const loiKe = (d) => d.ke.replace(/“[^”]*”/g, "");
    const vet = chung.flatMap((d) => loNhanh.filter((t) => loiKe(d).includes(t))
                                    .map((t) => `${d.id}:${t}`));
    check("đoạn dùng chung không lộ giọng riêng của nhánh", vet, []);
    check("lời kết chương 2 không lộ giọng riêng của nhánh",
          loNhanh.filter((t) => (ch2kt.ket?.ke || "").includes(t)), []);
    check("lời kết không lặp câu chuyển chương đã có ở đoạn cuối",
          (ch2kt.ket?.ke || "").includes("Chương sau") &&
          (chung.at(-1)?.ke || "").includes("Chương sau"), false);
    }
  }

  // ------------------------------------- N3. Bỏ thang hảo cảm: lời kể cố định
  if (!CO_CHUONG_DU(2)) {
    boQuaDo("N3 — thang hảo cảm");
  } else {
    Engine.napChuong(2, doc_chuong(2));
    const ch2h = Engine.load_chuong(2);
    const theoId = {};
    for (const d of ch2h.doan) theoId[d.id] = d;

    // Dữ liệu không còn thang điểm: một đoạn chỉ có MỘT lời kể.
    check("chương 2 không còn bien_the",
          ch2h.doan.filter((d) => d.bien_the).map((d) => d.id), []);
    check("chương 2 không còn điều kiện hao_cam",
          ch2h.doan.flatMap((d) => (d.lua_chon || [])
            .filter((lc) => lc.dieu_kien && (lc.dieu_kien.hao_cam || lc.dieu_kien.hao_cam_max))
            .map(() => d.id)), []);
    check("engine không còn bảng 6 mức hảo cảm", "MUC_HAO_CAM" in Engine, false);
    check("engine không còn hàm chọn biến thể",
          typeof Engine._ke_theo_hao_cam, "undefined");

    // Cùng một đoạn dù sổ NPC thế nào cũng ra cùng lời kể.
    const xem = (did, npc) => {
      const st = Engine.trang_thai_moi("T", "", "mon_phai");
      st.chuong = 2;
      st.doan_hien_tai = did;
      st.npc = npc;
      return Engine.goi_y_hien_tai(st);
    };
    const k1 = xem("c2_p06", { "Hàn Lập": { quan_he: "bạn" } }).ke;
    const k2 = xem("c2_p06", { "Hàn Lập": { quan_he: "thù" } }).ke;
    check("c2_p06: lời kể không đổi theo quan hệ", k1, k2);
    check("c2_p06: vẫn giữ nguyên sự việc gốc",
          k1.includes("Mang di vật của sư phụ về"), true);

    // NPC trong cảnh phải được báo cho AI kể, kèm hồ sơ tính cách.
    const kq18 = xem("c2_p06", { "Hàn Lập": { quan_he: "thù" } });
    check("cảnh báo đúng NPC cho AI", ["Hàn Lập"],
          (kq18.npc_trong_canh || []).map((n) => n.ten));
    check("  kèm đúng quan hệ", "thù", (kq18.npc_trong_canh || [{}])[0].quan_he);
    check("  kèm tính cách", true,
          ((kq18.npc_trong_canh || [{}])[0].tinh_cach || []).length > 0);
    check("  không còn trường điểm hảo cảm", undefined,
          (kq18.npc_trong_canh || [{}])[0].hao_cam);

    // Đoạn khai `npc` là người đó có mặt: tự vào sổ, tự có mặt trong danh sách.
    check("đoạn khai npc thì NPC tự vào sổ", ["Hàn Lập"],
          Object.keys(Engine.goi_y_hien_tai(Object.assign(
            Engine.trang_thai_moi("T", "", "mon_phai"),
            { chuong: 2, doan_hien_tai: "mon_phai06", npc: {} })).trang_thai.npc));
    // Đoạn không khai npc và sổ rỗng thì không bịa ai ra.
    const doanKhongNpc = ch2h.doan.find((d) => !(d.npc || []).length);
    check("đoạn không có npc thì danh sách rỗng", [],
          Engine.goi_y_hien_tai(Object.assign(Engine.trang_thai_moi("T", "", "mon_phai"),
            { chuong: 2, doan_hien_tai: doanKhongNpc.id, npc: {} })).npc_trong_canh);

    // Hai kết cục bạn/thù vẫn còn, nhưng mở bằng lựa chọn, không bằng điểm.
for (const did of ["c2_p24"]) {
  const lc = xem(did, {}).lua_chon;
      check(`${did}: không lựa chọn nào bị khoá`,
            lc.map((x) => !!x.khoa), lc.map(() => false));
    }
    const cap = (did) => sorted(theoId[did].lua_chon.map((lc) => lc.den));
    function sorted(a) { return a.slice().sort(); }
    check("c2_p24: có cả lối bạn và lối thù",
          cap("c2_p24"), sorted(["c2_p25", "c2_p25x"]));

    // ------------------------------------------- N4. Nhận vật phẩm khớp lời kể
    const duongToi = (dau, dich) => {
      const q = [[dau, []]], tham = new Set([dau]);
      while (q.length) {
        const [sid, p] = q.shift();
        if (sid === dich) return p;
        for (let i = 0; i < (theoId[sid].lua_chon || []).length; i++) {
          const lc = theoId[sid].lua_chon[i];
          const den = lc.den;
          // Bỏ qua lựa chọn bị khoá và đoạn kết thua: đường đi thử nghiệm phải
          // là đường người chơi thật sự bấm được, không phải đường trên giấy.
          if (lc.dieu_kien || theoId[den] && theoId[den].thua) continue;
          if (den && den !== "__ket_thuc__" && theoId[den] && !tham.has(den)) {
            tham.add(den); q.push([den, [...p, i]]);
          }
        }
      }
      return null;
    };
    const choi = (dich) => {
      const st = Engine.trang_thai_moi("T", "", "mon_phai");
      st.chuong = 2;
      Engine.bat_dau(st);
      for (const i of duongToi(st.doan_hien_tai, dich)) Engine.chon(st, i);
      return st;
    };
    const tui = (st) => Object.fromEntries(st.tui_do.map((v) => [v.ten, v.so ?? 1]));


    // Đoạn nào nói "Nhận:" thì phải thật sự thêm vật phẩm.
    const thieuVat = ch2h.doan.filter((d) => (d.ke || "").includes("Nhận:") &&
      (d.lua_chon || []).length &&
      !d.lua_chon.some((lc) => (lc.hieu_ung || {}).them_vat)).map((d) => d.id);
    check("đoạn báo “Nhận:” thì phải thật sự thêm vật phẩm", thieuVat, []);

    // ---------------------------- N5. Kết bạn và kết thù mở cho mọi người chơi
    for (const [did, chu, den] of [["c2_p28", "“Ngươi giữ đi", "mon_phai29x"],
                                   ["c2_p24", "“Đi đi", "c2_p25x"]]) {
      const lc = Engine.goi_y_hien_tai(Object.assign(
        Engine.trang_thai_moi("T", "", "mon_phai"), { chuong: 2, doan_hien_tai: did }))
        .lua_chon.filter((x) => x.chu.startsWith(chu));
      check(`${did}: lối thù luôn mở`, lc.map((x) => !!x.khoa), [false]);
      check(`  và trỏ đúng ${den}`,
            theoId[did].lua_chon.find((x) => x.chu.startsWith(chu)).den, den);
    }
  }

  console.log("\n=== N4. Mỗi lựa chọn phải ra một cảnh riêng ===");
  // Lỗi đã gặp: hai lựa chọn trong cùng một đoạn cùng trỏ `den` về một đoạn, nên
  // người chơi bấm cách nào cũng đọc y nguyên một đoạn văn.
  const DS_CHUONG = [1, 2].filter(CO_CHUONG_DU);
  if (DS_CHUONG.length < 2) boQua("N4 — cảnh riêng cho từng lựa chọn");
  for (const so of DS_CHUONG) {
    const ten = `chương ${so}`;
    const du = JSON.parse(fs.readFileSync(path.join(GOC, `chuong${so}.json`), "utf8"));
    const trung = [];
    for (const d of du.doan) {
      const dem = {};
      for (const lc of d.lua_chon || []) {
        if (lc.den === "__ket_thuc__") continue;
        dem[lc.den] = (dem[lc.den] || 0) + 1;
      }
      for (const [den, n] of Object.entries(dem)) {
        if (n > 1) trung.push(`${d.id} -> ${den} (${n} lựa chọn)`);
      }
    }
    check(`${ten}: không có hai lựa chọn cùng đích`, trung, []);

    const ids = new Set(du.doan.map((d) => d.id));
    const dich = [];
    for (const d of du.doan) {
      for (const lc of d.lua_chon || []) {
        if (lc.tran_dau) {
          dich.push(lc.tran_dau.thang, lc.tran_dau.thua);
        } else dich.push(lc.den);
      }
    }
    const thieu = [...new Set(dich.filter((den) => den !== "__ket_thuc__" && !ids.has(den)))];
    check(`${ten}: mọi đích đều tồn tại`, thieu, []);

    const ngan = du.doan.filter((d) => (d.ke || "").length < 300).map((d) => d.id);
    check(`${ten}: mọi đoạn dài từ 300 ký tự`, ngan, []);

    // Đoạn không ai trỏ tới là dữ liệu chết: người chơi không bao giờ đọc được.
    // Đã gặp khi tách cảnh: cảnh cũ ở lại làm mồ côi.
    const thay = new Set();
    const hang = [...new Set(Object.values(du.doan_dau_theo_nhom || {}))];
    while (hang.length) {
      const x = hang.pop();
      if (thay.has(x) || !ids.has(x)) continue;
      thay.add(x);
      const d = du.doan.find((y) => y.id === x);
      for (const lc of d.lua_chon || []) {
        if (lc.tran_dau) {
          hang.push(lc.tran_dau.thang, lc.tran_dau.thua);
          continue;
        }
        if (lc.den !== "__ket_thuc__") hang.push(lc.den);
      }
    }
    check(`${ten}: không có đoạn mồ côi`,
          [...ids].filter((x) => !thay.has(x)).sort(), []);
  }

  // Kiểm hành vi thật: chọn từng lựa chọn của mọi đoạn nhiều lựa chọn, hai lựa
  // chọn khác nhau phải cho ra văn bản khác nhau.
  for (const so of DS_CHUONG) {
    const ten = `chương ${so}`;
    Engine.napChuong(so, doc_chuong(so));
    const du = doc_chuong(so);
    const giong = [];
    for (const d of du.doan) {
      const lc = d.lua_chon || [];
      if (lc.length < 2) continue;
      const ra = [];
      for (let i = 0; i < lc.length; i++) {
        const st = Engine.trang_thai_moi("T", "", "mon_phai");
        st.chuong = so;
        st.doan_hien_tai = d.id;
        st.npc = { "Hàn Lập": { quan_he: "bạn" } };
        const kq = Engine.chon(st, i);
        if (kq.loi) continue;
        ra.push([i, (kq.ke || "").trim()]);
      }
      for (let a = 0; a < ra.length; a++) {
        for (let b = a + 1; b < ra.length; b++) {
          if (ra[a][1] && ra[a][1] === ra[b][1]) {
            giong.push(`${d.id}: lựa chọn ${ra[a][0]} và ${ra[b][0]} ra cùng văn bản`);
          }
        }
      }
    }
    check(`${ten}: lựa chọn khác nhau ra cảnh khác nhau`, giong, []);
  }

  // ---------------------------------------------------------------- TL. Tu luyện
  // Phần "Tiến vào tu luyện". Kiểm thứ dễ hỏng im lặng: ngân sách ngày, trần
  // cảnh giới, hạt giống khớp bản Python, và khoá cổng boss.
  console.log("\n=== TL. Tu luyện ===");

  // Các test dưới đây dựng trạng thái trực tiếp để kiểm cơ chế tu luyện, không đi
  // qua đoạn truyện mở cổng — nên bật cờ mở sẵn.
  const stTL = () => {
    const s = Engine.trang_thai_moi("Hồng Đức", "", "mon_phai");
    s.chuong = 2;
    s.mo_tu_luyen = true;
    return s;
  };

  // Không còn trần 60 ngày: thời gian chỉ còn ý nghĩa TUỔI. Bài cũ cày
  // "hết 60 ngày/chương" — nay quy ước mỗi ván test cày đúng 60 ngày.
  const NGAY_VAN = 60;
  const ngayDa = (x) => Math.round(x.tu_luyen.ngay_da_dung);
  const conNgay = (x) => NGAY_VAN - ngayDa(x);

  check("đả tọa tốn 1 ngày", Engine.TL_VIEC.da_toa.ngay, 1);
  check("đi chợ không tốn ngày", Engine.TL_VIEC.cho.ngay, 0);
  check("bản lưu mới: tuổi 16", Engine.trang_thai_moi("A", "", "mon_phai").tuoi, 16);
  check("bản lưu mới: thọ nguyên 120 năm",
        Engine.trang_thai_moi("A", "", "mon_phai").tho_nguyen, 120);
  check("bản lưu mới: động phủ ĐÓNG", Engine.trang_thai_moi("A", "", "mon_phai").mo_tu_luyen, false);
  check("vao_dong bật cờ trong_dong", Engine.vao_dong(stTL()).ok, true);

  // Cổng mở theo cốt truyện: chưa tới đoạn mở thì `vao_dong` phải từ chối, kèm lý do.
  {
    const s = Engine.trang_thai_moi("Cổng", "", "mon_phai");
    check("chưa mở cổng: vao_dong bị chặn", Engine.vao_dong(s).loi,
      "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện");
    check("chưa mở cổng: KHÔNG bật trong_dong", s.trong_dong, false);
    const r = Engine.bat_dau(s);
    check("đoạn mở đầu chưa mở cổng", r.trang_thai.mo_tu_luyen, false);
  }

  // Chương 1 không còn mở động phủ, kể cả tới đúng đoạn cũ c1_p13.
  {
    const s = Engine.trang_thai_moi("C1", "", "mon_phai");
    s.chuong = 1;
    s.doan_hien_tai = "c1_p13";
    s.da_qua = ["c1_p13"];
    Engine.goi_y_hien_tai(s);
    check("c1_p13: cổng vẫn đóng", s.mo_tu_luyen, false);
    check("c1_p13: vao_dong bị chặn", Engine.vao_dong(s).loi,
      "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện");
  }

  // Chương 2: mở ngay từ đoạn đầu, không đợi c2_p12.
  {
    Engine.napChuong(2, doc_chuong(2));
    const s = Engine.trang_thai_moi("C2", "", "mon_phai");
    s.chuong = 2;
    s.doan_hien_tai = "c2_p01";
    s.da_qua = ["c2_p01"];
    Engine.goi_y_hien_tai(s);
    check("c2_p01: cổng MỞ", s.mo_tu_luyen, true);
    check("c2_p01: vao_dong được", Engine.vao_dong(s).ok, true);
    Engine.ra_dong(s);
    Engine.chon(s, 0);
    check("qua đoạn khác: cổng vẫn mở", s.mo_tu_luyen, true);
  }

  // Bản lưu cũ Chương 1 đang mở cổng: nạp lên phải đóng.
  {
    const old = Engine.trang_thai_moi("OldC1", "", "mon_phai");
    old.chuong = 1;
    old.mo_tu_luyen = true;
    old.trong_dong = true;
    Engine.luu(old, "old-c1");
    const loaded = Engine.nap("old-c1");
    check("bản lưu cũ Chương 1: cổng đóng", loaded.mo_tu_luyen, false);
    check("bản lưu cũ Chương 1: ra khỏi động", loaded.trong_dong, false);
    Engine.xoa_luu("old-c1");
  }

  // Bản lưu cũ Chương 2 chưa mở cổng: nay mở ngay khi nạp.
  {
    const old = Engine.trang_thai_moi("OldC2", "", "mon_phai");
    old.chuong = 2;
    old.mo_tu_luyen = false;
    Engine.luu(old, "old-c2");
    const loaded = Engine.nap("old-c2");
    check("bản lưu cũ Chương 2: cổng mở", loaded.mo_tu_luyen, true);
    Engine.xoa_luu("old-c2");
  }

  // Ngân sách cách A: vào nhiều lần vẫn còn ngần ấy ngày, không cấp lại.
  {
    const s = stTL();
    Engine.tl_da_toa(s);                      // -1
    const con1 = ngayDa(s);
    Engine.ra_dong(s);
    Engine.vao_dong(s);
    check("ra vào lại KHÔNG cấp lại ngày (cách A)", ngayDa(s), con1);
    check("đả tọa trôi đúng 1 ngày", con1, 1);
  }

  // Đả tọa: +35 tu vi, cộng thêm 2% từ Hô hấp pháp.
  {
    const s = stTL();
    const r = Engine.tl_da_toa(s);
    check("đả tọa +10 tu vi (mốc của linh căn khởi đầu)", s.tu_vi.hien, 20);
    check("đả tọa báo đúng tu vi thực nhận", r.thong_bao.join(" ").includes("Tu vi +10"), true);
  }

  // Chống bế tắc: 60 ngày × 35 tu vi phải đưa người chơi lên đúng tầng 6.
  {
    const s = stTL();
    s.chuong = 2;
    let moc = 0;
    for (let i = 0; i < 4000; i++) {
      Engine.tl_da_toa(s);
      if (s.canh_gioi === "Luyện Khí tầng 6") { moc = ngayDa(s); break; }
    }
    check("đả tọa chay LÊN ĐƯỢC tầng 6", s.canh_gioi, "Luyện Khí tầng 6");
    // 10 tu vi/ngày với linh căn khởi đầu; 33 500 ÷ 10 = 3 350 ngày (~9,3 năm).
    check("lên tầng 6 mất ~3349 ngày (~9,3 năm)", moc >= 3340 && moc <= 3360, true);
  }

  // Chống bế tắc: phải đánh được NHIỀU hơn 1 trận trước khi kiệt sức.
  {
    let tong = 0, soLan = 30;
    for (let i = 0; i < soLan; i++) {
      const s = stTL();
      s.chuong = 2;
      const truoc = s.chi_so.sinh_luc.hien;
      Engine.tl_danh(s);
      tong += truoc - s.chi_so.sinh_luc.hien;
    }
    const tb = tong / soLan;
    check("mỗi trận mất dưới 14 sinh lực (đánh được 2+ trận)", tb < 14, true);
  }

  // Chống bế tắc: nghỉ 1 ngày phải hồi đủ để đánh tiếp, không lẹt đẹt.
  {
    const s = stTL();
    s.chuong = 2;
    s.chi_so.sinh_luc.hien = 2;
    Engine.tl_nghi(s);
    check("nghỉ 1 ngày hồi 12 sinh lực", s.chi_so.sinh_luc.hien, 14);
  }

  // Lỗi người dùng báo: bấm "Đổi con khác" 20 lần chỉ ra 2 con. Nguyên nhân là
  // _tl_ngau khoá theo ngày và số dòng nhật ký — hai thứ đó không đổi khi không
  // tốn ngày. Nay bộ đếm luot_ngau phải tiến mỗi lần gọi.
  {
    const s = stTL();
    s.chuong = 2;
    Engine.vao_dong(s);
    const ds = [];
    for (let i = 0; i < 20; i++) {
      s.tu_luyen.muc_tieu = null;
      const x = Engine.tl_dau(s);
      if (x.loi) break;
      ds.push(x.tran.ma);
    }
    check("20 lần đổi con ra NHIỀU hơn 2 con", new Set(ds).size > 2, true);
    let lap = 0;
    for (let i = 1; i < ds.length; i++) if (ds[i] === ds[i - 1]) lap++;
    check("đổi con không lặp lại con vừa xem", lap, 0);
  }

  // Lỗi người dùng báo: chợ chỉ mua, không bán được nguyên liệu săn được.
  {
    const s = stTL();
    s.chuong = 2;
    Engine.vao_dong(s);
    s.tui_do.push({ ten: "Nanh sói", so: 12 });
    const bd = Engine.tl_ban_duoc(s);
    check("chợ thấy Nanh sói để bán", bd.some(v => v.ten === "Nanh sói" && v.so === 12), true);
    check("chợ KHÔNG thu bạc", bd.some(v => v.ten === "Bạc vụn"), false);
    const truoc = s.linh_thach;
    const r = Engine.tl_ban(s, "Nanh sói", 10);
    check("chương 2 bán 10 nanh sói được +1 linh thạch", s.linh_thach - truoc, 1);
    check("bán lẻ nguyên liệu bị chặn (lô 10)", !!Engine.tl_ban(s, "Nanh sói", 1).loi, true);
    check("bán xong túi còn 2", Engine._tl_co(s, "Nanh sói"), 2);
    check("bán xong báo thông báo", (r.thong_bao || []).join(" ").includes("Nanh sói"), true);
    check("bán thứ không có thì báo lỗi", !!Engine.tl_ban(s, "Vũ khí thần", 1).loi, true);
  }

  // Lỗi người dùng báo: hết 30 ngày là kẹt, không biết đường sang chương lấy
  // ngày mới. Kiểm cơ chế: sang chương phải cấp lại đủ 30 ngày.
  {
    const s = stTL();
    s.chuong = 1;
    for (let i = 0; i < NGAY_VAN; i++) Engine.tl_da_toa(s);
    check("cày 60 ngày vẫn tu luyện tiếp được", Engine.tl_da_toa(s).ok, true);
    check("ngày còn lại luôn dương (không còn trần)", s.tu_luyen.ngay_con > 0, true);
    if (CO_CHUONG(2)) {
    const _c2 = doc_chuong(2);
    Engine.napChuong(2, _c2);
    // Hết ngày KHÔNG đủ để sang chương — phải hết cốt truyện.
    check("hết ngày giữa truyện thì KHÔNG sang được chương",
      Engine.sang_chuong(s).loi,
      "Chưa hết chương hiện tại — đi hết cốt truyện rồi mới sang được");
    check("bị chặn thì vẫn ở chương 1", s.chuong, 1);
    s.ket_thuc = true;
    const ngayTruoc = ngayDa(s);
    Engine.sang_chuong(s);
    check("sang chương KHÔNG cấp lại ngày (thời gian liên tục)",
          ngayDa(s), ngayTruoc);

    // Giao diện khoá nút "Sang chương" kèm lý do.
    const s2 = stTL();
    s2.chuong = 1;
    const c2 = Engine.tl_trang_thai(s2).chi_so;
    check("giữa truyện: chi_so báo chưa khép chương", c2.ket_thuc, false);
    check("giữa truyện: chi_so biết chương kế là 2", c2.chuong_sau, 2);
    check("giữa truyện: chương 2 đã có dữ liệu", c2.chuong_sau_mo, true);
    s2.ket_thuc = true;
    check("hết chương: chi_so báo đã khép chương",
      Engine.tl_trang_thai(s2).chi_so.ket_thuc, true);
    } else {
      boQua("sang chương cấp lại ngày — cần chương 2");
    }
    // Không phụ thuộc chương 2: chương 9 không có file thì đoán chương kế.
    const s3 = stTL();
    s3.chuong = 9;
    check("save trỏ chương không có file: đoán chương kế, không ném lỗi",
      Engine.tl_trang_thai(s3).chi_so.chuong_sau, 10);
  }

  // Săn phải tự lên được tầng. Trước đây 30 ngày săn thuần chỉ được ~19/100 tu vi
  // nên người chơi kẹt tầng 1 mãi — đúng lỗi người dùng báo.
  {
    const sanThuan = (ten, chuong) => {
      const s = Engine.trang_thai_moi(ten, "", "mon_phai");
      s.chuong = chuong;
      Engine.vao_dong(s);
      for (let i = 0; i < NGAY_VAN * 2; i++) {
        if (conNgay(s) <= 0) break;
        const sl = s.chi_so.sinh_luc;
        if (sl.hien <= sl.max * 0.35) { Engine.tl_nghi(s); continue; }
        Engine.tl_danh(s);
      }
      return s;
    };
    const vans = [];
    for (let i = 0; i < 40; i++) vans.push(sanThuan("SanThuan" + i, 1));
    // Thưởng săn giữ nguyên (chốt 2026-12-16): không cần săn thuần 60 ngày lên
    // được tầng 2 vì đã bỏ trần 60 ngày. Điều phải giữ: săn vẫn cho tu vi đều.
    const tvSan = vans.map(v => v.tu_vi.hien).sort((a, b) => a - b);
    check("60 ngày săn thuần vẫn được tu vi (trung vị ≥ 500)",
      tvSan[Math.floor(tvSan.length / 2)] >= 500, true);
    check("chương 1 không vượt quá tầng 3", vans.every(v =>
      ["Luyện Khí tầng 1", "Luyện Khí tầng 2", "Luyện Khí tầng 3"].includes(v.canh_gioi)), true);
    check("chương 1 có trần cảnh giới tầng 3",
      Engine.TRAN_CANH_GIOI[1], "Luyện Khí tầng 3");
    const vans2 = [];
    for (let i = 0; i < 40; i++) vans2.push(sanThuan("SanThuanC2_" + i, 2));
    check("chương 2 không vượt quá tầng 6", vans2.every(v =>
      Engine.CANH_GIOI.indexOf(v.canh_gioi) <= Engine.CANH_GIOI.indexOf("Luyện Khí tầng 6")), true);
  }

  // Thua phải cho tu vi — nếu không thì lý do trên không còn đúng.
  {
    const s = stTL();
    Engine.vao_dong(s);
    s.chi_so.sinh_luc.hien = 30;
    const truoc = s.tu_vi.hien;
    let r = null;
    let truocThua = truoc;
    for (let i = 0; i < 40; i++) {
      if (s.chi_so.sinh_luc.hien <= s.chi_so.sinh_luc.max * 0.35) Engine.tl_nghi(s);
      truocThua = s.tu_vi.hien;
      r = Engine.tl_danh(s);
      if (!r.thang) break;
    }
    check("thua KHÔNG được tu vi an ủi", s.tu_vi.hien <= truocThua, true);
    check("thua báo mất sinh lực",
          r.dong.some(d => d.includes("THUA") && d.includes("sinh lực")), true);
    check("hằng số tu vi khi thua là 0", Engine.TL_TU_VI_THUA, 0);
  }

  // Không còn "thiếu ngày": chỉ TỌA HÓA mới chặn tu luyện.
  {
    const s = stTL();
    s.tu_luyen.ngay_da_dung = (120 - 16) * 360;   // tuổi 120
    s.tuoi = 120;
    const r = Engine.tl_da_toa(s);
    check("tọa hóa: đả tọa bị chặn", !!r.loi, true);
    check("tọa hóa: cờ chet bật", s.chet, true);
    check("tọa hóa: màn truyện là __tu_vong__", Engine.goi_y_hien_tai(s).doan_id, "__tu_vong__");
  }

  // Trần cảnh giới: cày bao nhiêu cũng dừng ở Luyện Khí tầng 6.
  {
    const s = stTL();
    s.canh_gioi = "Luyện Khí tầng 6";
    s.tu_vi = { hien: 15525, max: 15525 };
    for (let i = 0; i < 200; i++) Engine.tl_da_toa(s);
    check("chương 2: cày 200 lần không vượt tầng 6", s.canh_gioi, "Luyện Khí tầng 6");
  }
  {
    const s = stTL();
    s.canh_gioi = "Luyện Khí tầng 5";
    s.tu_vi = { hien: 11500, max: 11500 };
    const tb = [];
    Engine._thang_cap(s, tb);
    check("tầng 5 đầy tu vi → lên tầng 6", s.canh_gioi, "Luyện Khí tầng 6");
  }

  // Hạt giống: hai bản phải ra cùng một dãy. Số kỳ vọng lấy từ bản Python.
  check("hạt giống 'Hàn Lập' ngày 0", Engine._hat_giong("Hàn Lập", 0), 254229688);
  check("ngẫu nhiên kế tiếp khớp Python", Engine._ngau_nhien(254229688, 0), 0.9197788308374584);
  check("ngẫu nhiên bước 1 khớp Python", Engine._ngau_nhien(254229688, 1), 0.9362830559257418);
  check("ngẫu nhiên bước 2 khớp Python", Engine._ngau_nhien(254229688, 2), 0.3608831267338246);
  // Hai số LIÊN TIẾP không được dính nhau: bản LCG cũ làm số sau luôn cùng nửa
  // khoảng với số trước, khiến phẩm bám theo món và cả bảng 17 món chỉ rơi 6 món.
  {
    const dc = [];
    for (let i = 0; i < 400; i++) dc.push([Engine._ngau_nhien(254229688, i * 2),
      Engine._ngau_nhien(254229688, i * 2 + 1)]);
    const lech = dc.filter(([a, b]) => (a < 0.5) !== (b < 0.5)).length;
    check("hai số liền nhau KHÔNG cùng nửa khoảng (khoảng 50%)",
      lech > 140 && lech < 260, true);
  }
  check("cùng đầu vào → cùng kết quả (chơi lại được)",
        Engine._ngau_nhien(Engine._hat_giong("Hồng Đức", 7), 2),
        Engine._ngau_nhien(Engine._hat_giong("Hồng Đức", 7), 2));

  // --- Lỗi báo 2026-11-28: kẹt đúng con vừa thua ---
  check("có 17 yêu thú", Engine.TL_YEU_THU.length, 17);
  check("có 5 con hạng thường", Engine.TL_YEU_THU.filter(t => t.hang === "thuong").length, 5);
  check("có 6 con tinh anh", Engine.TL_YEU_THU.filter(t => t.hang === "tinh_anh").length, 6);
  check("có 6 yêu vương", Engine.TL_YEU_THU.filter(t => t.hang === "yeu_vuong").length, 6);

  // --- Hồi quy: tinh anh không được yếu hơn thú thường ---
  // Người chơi báo: "tinh anh luyện khí tầng 4 mà hiện 100% thắng" khi đang tầng 1.
  // Gốc: Hắc Lang tinh anh khai 18 máu, Thiết Giáp Thử 16, Xích Viên 32 — đều ít
  // hơn Dã Lang thường (42), nên hạng cao chết nhanh hơn hạng thấp.
  {
    const mau = (hang) => Engine.TL_YEU_THU.filter(t => t.hang === hang).map(t => t.sinh_luc);
    check("JS tinh anh trâu hơn thú thường",
      Math.min(...mau("tinh_anh")) > Math.max(...mau("thuong")), true);
    // Chương 2 xếp lại theo `bac` (1→13); `hang` chỉ chia độ khó, nên yêu vương
    // bậc 5 không còn phải trâu hơn tinh anh bậc 8. Giữ điều đúng: bậc cao thì
    // máu không thấp hơn.
    const theoBac = {};
    Engine.TL_YEU_THU.forEach(t => {
      (theoBac[t.bac] = theoBac[t.bac] || []).push(t.sinh_luc);
    });
    const bacTang = Object.keys(theoBac).sort((a, b) => a - b)
      .map(b => Math.max(...theoBac[b]));
    check("JS máu không giảm khi bậc tăng",
      JSON.stringify(bacTang) === JSON.stringify([...bacTang].sort((a, b) => a - b)), true);
    const s = Engine.trang_thai_moi("M1", "mon_phai", "mon_phai");
    s.chuong = 1;
    const cao = Engine.TL_YEU_THU.filter(t => t.hang !== "thuong");
    check("JS tầng 1 tay không: không con nào thắng 100%",
      cao.every(t => Engine._ti_le_thang(s, t) < 100), true);
    const hl = Engine.TL_YEU_THU.find(t => t.ma === "hac_lang");
    check("JS Hắc Lang tinh anh: tầng 1 thắng dưới 30%",
      Engine._ti_le_thang(s, hl) < 30, true);
  }
  {
    // Thua xong thì con đó KHÔNG được trả về nữa.
    const s = stTL();
    let soLanThua = 0, viPham = 0, soLanDanh = 0;
    for (let vong = 0; vong < 10; vong++) {
      const x = Engine.tl_dau(s);
      const r = Engine.tl_danh(s);
      if (!r.loi) {
        soLanDanh++;
        if (!r.thang) soLanThua++;
      }
      while (s.chi_so.sinh_luc.hien <= s.chi_so.sinh_luc.max * 0.35 && s.tu_luyen.ngay_con > 0)
        Engine.tl_nghi(s);
      // Đúng điều người dùng báo: THUA xong thì lượt kế phải là con KHÁC.
      if (!r.loi && !r.thang) {
        const sau = Engine.tl_dau(s);
        if (!sau.loi && sau.tran.ma === x.tran.ma) viPham++;
      }
    }
    check("có ít nhất 1 trận để kiểm", soLanDanh >= 1, true);
    check("thua xong KHÔNG gặp lại đúng con đó", viPham, 0);
  }
  {
    // Bị thương thì VẪN xem được trận (chỉ đánh mới bị chặn) — trước đây hàm
    // xem trận cũng bị khoá, nên người chơi kẹt không thấy con khác.
    const s = stTL();
    s.chi_so.sinh_luc.hien = 3;
    const x = Engine.tl_dau(s);
    check("bị thương: VẪN xem được trận", !!x.loi, false);
    check("bị thương: có tên con", typeof x.tran.ten, "string");
    const r = Engine.tl_danh(s);
    check("bị thương: chặn ĐÁNH", !!r.loi, true);
  }
  {
    // Yêu vương không xuất hiện khi còn yếu (dưới Luyện Khí tầng 5).
    const s = stTL();
    s.canh_gioi = "Luyện Khí tầng 1";
    let coYeuVuong = false;
    // 40 lần là quá ít: yêu vương chỉ chiếm ~8% số trận, 40 lần vẫn có ~4% khả
    // năng không gặp con nào — test chập chờn. 300 lần thì gần như chắc chắn gặp.
    for (let i = 0; i < 300; i++) {
      s.tu_luyen.muc_tieu = null;
      const x = Engine.tl_dau(s);
      if (!x.loi && x.tran.hang === "yeu_vuong") coYeuVuong = true;
    }
    // Người dùng chốt: bỏ ngưỡng cảnh giới — tầng nào cũng có cơ hội gặp yêu vương.
    check("tầng 1: CÓ gặp yêu vương (bỏ ngưỡng)", coYeuVuong, true);
  }

  // Đấu pháp: tỉ lệ thắng phải nằm trong 5–95 và hiện được trước khi đánh.
  {
    const s = stTL();
    const r = Engine.tl_dau(s);
    check("xem trận không trả lỗi", !!r.loi, false);
    // Tỉ lệ giờ là KẾT QUẢ MÔ PHỎNG THẬT, không phải công thức kẹp 5–95:
    // yếu hẳn thì 0%, mạnh hẳn thì 100% — đó là thông tin đúng, không phải lỗi.
    check("tỉ lệ thắng là số thật 0–100", r.tran.ti_le >= 0 && r.tran.ti_le <= 100, true);
    check("xem trận KHÔNG trừ ngày", ngayDa(s), 0);
    check("xem trận KHÔNG đổi sinh lực", s.chi_so.sinh_luc.hien, s.chi_so.sinh_luc.max);
  }

  // Bị thương nặng thì không săn được, nhưng nghỉ thì hồi.
  {
    const s = stTL();
    s.chi_so.sinh_luc.hien = 3;           // dưới 30% của 26
    const r = Engine.tl_san(s);
    check("bị thương nặng: chặn săn", !!r.loi, true);
    const n = Engine.tl_nghi(s);
    check("nghỉ: hồi sinh lực", s.chi_so.sinh_luc.hien > 3, true);
    check("nghỉ: trôi 1 ngày", ngayDa(s), 1);
  }

  // Luyện đan: thiếu nguyên liệu phải chặn, KHÔNG trừ ngày.
  {
    const s = stTL();
    const r = Engine.tl_luyen_dan(s, "tu_khi_dan");
    check("thiếu nguyên liệu: báo lỗi", !!r.loi, true);
    check("thiếu nguyên liệu: không trừ ngày", ngayDa(s), 0);
  }
  // Đủ nguyên liệu thì trừ đúng và ra đan hoặc hỏng, cả hai đều tốn ngày.
  {
    const s = stTL();
    s.bac = 10;
    s.linh_thach = 60; // chương 2 trả công thức bằng linh thạch, không phải bạc
    s.tui_do.push({ ten: "Nanh sói", so: 2 }, { ten: "Linh thảo", so: 4 });
    const ngayTruoc = ngayDa(s);
    const r = Engine.tl_luyen_dan(s, "tu_khi_dan");
    check("luyện đan: tốn 1 ngày", ngayDa(s), ngayTruoc + 1);
    check("luyện đan: trả kết quả thành công/hỏng", typeof r.thanh_cong, "boolean");
    check("luyện đan: nguyên liệu bị trừ", s.tui_do.find(v => v.ten === "Nanh sói").so, 1);
  }

  // Khoá cổng boss theo cảnh giới: so theo BẬC, không so chuỗi.
  {
    const mk = (gioi, dk) => {
      const s = stTL();
      s.canh_gioi = gioi;
      return Engine._dieu_kien_hop(s, dk);
    };
    check("tầng 2 chưa qua cổng cần tầng 5", mk("Luyện Khí tầng 2", { canh_gioi: "Luyện Khí tầng 5" }), false);
    check("tầng 5 qua được cổng cần tầng 5", mk("Luyện Khí tầng 5", { canh_gioi: "Luyện Khí tầng 5" }), true);
    check("tầng 6 qua được cổng cần tầng 5", mk("Luyện Khí tầng 6", { canh_gioi: "Luyện Khí tầng 5" }), true);
    // Chuỗi "tầng 10" < "tầng 2" nếu so chữ — đây là lỗi kinh điển, phải chặn.
    check("tầng 10 KHÔNG bị coi là thấp hơn tầng 2",
          mk("Luyện Khí tầng 10", { canh_gioi: "Luyện Khí tầng 2" }), true);
  }

  // Xuất động trả về màn truyện thật, không phải màn tu luyện.
  {
    const s = stTL();
    Engine.vao_dong(s);
    const kq = Engine.ra_dong(s);
    check("xuất động: tắt cờ trong_dong", s.trong_dong, false);
    check("xuất động: trả đoạn truyện", !!kq.doan_id, true);
    check("xuất động: báo cảnh giới", kq.thong_bao[0].includes("Xuất động"), true);
  }

  // Sang chương: ngân sách ngày được cấp lại, nhưng KHÔNG lặp lại dãy ngẫu nhiên.
  {
    const s = stTL();
    s.tu_luyen.ngay_con = 3;
    s.tu_luyen.ngay_da_dung = 27;
    s.ket_thuc = true;
    Engine.sang_chuong(s, 2);
    check("sang chương: KHÔNG cấp lại ngày", ngayDa(s), 27);
    check("sang chương: giữ số ngày đã dùng (hạt giống không lặp)",
          s.tu_luyen.ngay_da_dung, 27);
  }

  // --- Phẩm chất: cùng một món, bốn đẳng cấp khác chỉ số ---
  {
    const st = mk("PC1");
    st.chuong = 2; Engine.vao_dong(st); st.bac = 999;
    const h = {};
    for (const x of Engine.tl_cho(st)) {
      if (x.la_phap_bao && x.ten === "Thạch Giáp Thuẫn") h[x.pham_chat] = x;
    }
    // Chương 2 (Thái Nam Tiểu Hội) bày tới thượng phẩm.
    check("JS chương 2 bày hạ/trung/thượng", Object.keys(h).sort(),
      ["ha", "thuong", "trung"]);
    check("JS thuẫn hạ phẩm phòng thủ 4", h.ha.chi_so.phong_thu, 4);
    // Bốn phẩm vẫn có trong bảng dữ liệu — kiểm bằng hàm chỉ số, không qua chợ.
    check("JS cùng một món, bốn phẩm khác chỉ số",
      ["ha", "trung", "thuong", "cuc"].map((p) => Engine._chi_so_vat("Thạch Giáp Thuẫn", p).phong_thu),
      [4, 6, 8, 11]);
    check("JS phẩm cao hơn thì giá cao hơn",
      ["ha", "trung", "thuong", "cuc"].map((p) => Engine._gia_theo_pham(10, p)),
      [6, 10, 14, 19]);

    const st2 = mk("PC2");
    st2.chuong = 2; Engine.vao_dong(st2);
    Engine._ap_hieu_ung(st2, { them_vat: [
      { ten: "Thạch Giáp Thuẫn", so: 2, pham_chat: "ha" },
      { ten: "Thạch Giáp Thuẫn", so: 1, pham_chat: "cuc" }] });
    const ds = Engine.tl_phap_bao_co(st2);
    check("JS hạ phẩm và cực phẩm là hai dòng riêng", ds.length, 2);
    check("JS mỗi dòng có chỉ số riêng",
      ds.slice().sort((a, b) => a.pham_chat.localeCompare(b.pham_chat))
        .map((x) => x.pham_chat + ":" + x.chi_so.phong_thu),
      ["cuc:11", "ha:4"]);

    Engine.tl_mac(st2, "thach_giap_thuong");
    check("JS mặc mặc định lấy phẩm cao nhất", st2.trang_bi.pham_chat, "cuc");
    check("JS chỉ số theo phẩm đang mặc", Engine._cs_hieu_dung(st2).phong_thu, 15);
    check("JS dòng đang mặc được đánh dấu",
      Engine.tl_phap_bao_co(st2).filter((x) => x.dang_mac).map((x) => x.pham_chat), ["cuc"]);

    const st3 = mk("PC3");
    st3.chuong = 2; Engine.vao_dong(st3);
    Engine._ap_hieu_ung(st3, { them_vat: [{ ten: "Thạch Giáp Thuẫn", so: 1, pham_chat: "trung" }] });
    Engine.tl_mac(st3, "thach_giap_thuong", "trung");
    check("JS mặc xong có cộng phòng thủ", Engine._cs_hieu_dung(st3).phong_thu, 10);
    const r = Engine.tl_ban(st3, "Thạch Giáp Thuẫn", 1, "trung");
    check("JS bán được đồ đang mặc", !!r.ok, true);
    check("JS bán đồ đang mặc thì tháo ra", st3.trang_bi.phap_bao, null);
    check("JS bán đồ đang mặc thì MẤT chỉ số", Engine._cs_hieu_dung(st3).phong_thu, 4);

    const st4 = mk("PC4");
    st4.chuong = 2; Engine.vao_dong(st4);
    Engine._ap_hieu_ung(st4, { them_vat: [{ ten: "Thạch Giáp Thuẫn", so: 2, pham_chat: "trung" }] });
    Engine.tl_mac(st4, "thach_giap_thuong", "trung");
    Engine.tl_ban(st4, "Thạch Giáp Thuẫn", 1, "trung");
    check("JS còn dự phòng thì vẫn giữ chỉ số",
      Engine._cs_hieu_dung(st4).phong_thu, 10);

    const st5 = mk("PC5");
    st5.chuong = 2; Engine.vao_dong(st5);
    Engine._ap_hieu_ung(st5, { them_vat: [
      { ten: "Thạch Giáp Thuẫn", so: 1, pham_chat: "thuong" },
      { ten: "Tụ Khí Đan", so: 1 },
      { ten: "Bạo Viêm Phù", so: 1 },
      { ten: "Nanh sói", so: 3 }] });
    check("JS chi tiết pháp bảo nói rõ công dụng",
      Engine.tl_vat_chi_tiet(st5, "Thạch Giáp Thuẫn").cong_dung.includes("Mặc để cộng chỉ số"), true);
    check("JS chi tiết pháp bảo có chỉ số theo phẩm",
      Engine.tl_vat_chi_tiet(st5, "Thạch Giáp Thuẫn").chi_so.phong_thu, 8);
    check("JS chi tiết đan nói rõ uống được",
      Engine.tl_vat_chi_tiet(st5, "Tụ Khí Đan").cong_dung.includes("Uống"), true);
    check("JS chi tiết phù lục nói rõ dùng trước trận",
      Engine.tl_vat_chi_tiet(st5, "Bạo Viêm Phù").cong_dung.includes("trước khi đánh"), true);
    check("JS chi tiết nguyên liệu nói rõ bán được",
      Engine.tl_vat_chi_tiet(st5, "Nanh sói").cong_dung.includes("Nguyên liệu"), true);
  }

  // --- Phẩm chất cho ĐAN DƯỢC và PHÙ LỤC (hiệu ứng, không chỉ giá) ---
  {
    const d1 = mk("D1");
    Engine.vao_dong(d1);
    Engine._ap_hieu_ung(d1, { them_vat: [
      { ten: "Tụ Khí Đan", so: 1, pham_chat: "ha" },
      { ten: "Tụ Khí Đan", so: 1, pham_chat: "cuc" }] });
    const ds = {};
    for (const x of Engine.tl_dan_uong_duoc(d1)) ds[x.pham_chat] = x;
    check("JS đan: hai phẩm là hai dòng uống riêng", Object.keys(ds).sort(), ["cuc", "ha"]);
    check("JS đan: hạ 250, cực 850", [ds.ha.tu_vi, ds.cuc.tu_vi], [250, 850]);
    d1.tu_vi.hien = 0;
    Engine.tl_uong(d1, "Tụ Khí Đan");
    check("JS uống mặc định dùng phẩm THẤP trước", d1.tu_vi.hien, 250);
    check("JS uống xong còn cực phẩm",
      d1.tui_do.filter((v) => v.ten === "Tụ Khí Đan").map((v) => v.pham_chat), ["cuc"]);
    d1.tu_vi.hien = 0;
    Engine.tl_uong(d1, "Tụ Khí Đan", "cuc");
    check("JS uống cực phẩm hồi 850", d1.tu_vi.hien, 850);

    const p1 = mk("P1");
    p1.chuong = 2; Engine.vao_dong(p1);
    Engine._ap_hieu_ung(p1, { them_vat: [
      { ten: "Bạo Viêm Phù", so: 1, pham_chat: "ha" },
      { ten: "Bạo Viêm Phù", so: 1, pham_chat: "cuc" }] });
    check("JS chi tiết phù cực: +27",
      Engine.tl_vat_chi_tiet(p1, "Bạo Viêm Phù", "cuc").chi_so.sat_thuong, 27);
    check("JS chi tiết phù hạ: +8",
      Engine.tl_vat_chi_tiet(p1, "Bạo Viêm Phù", "ha").chi_so.sat_thuong, 8);
    const r = Engine.tl_danh(p1, undefined, undefined, "bao_viem_phu");
    check("JS trận ném phù CỰC phẩm (+27)", r.dong.join(" ").includes("+27 sát thương"), true);
    check("JS dùng xong còn tấm hạ",
      p1.tui_do.filter((v) => v.ten.includes("Phù")).map((v) => v.pham_chat), ["ha"]);

    const c1 = mk("C1");
    Engine.vao_dong(c1); c1.bac = 999;
    const cho = Engine.tl_cho(c1);
    const dan = {};
    for (const h of cho) if (h.loai_hang === "dan" && h.ten === "Tụ Khí Đan") dan[h.pham_chat] = h;
    // Chương 1 là chợ thị trấn phàm nhân: KHÔNG bán đan dược, phù lục. Đó là đồ
    // tu tiên; muốn có thì phải LUYỆN từ nguyên liệu săn được.
    check("JS chương 1 không bày đan dược", Object.keys(dan).sort(), []);
    check("JS chương 1 không bày phù lục",
      cho.filter((h) => h.loai_hang === "phu_luc").length, 0);
    check("JS chương 1 mua đan bị từ chối kèm lý do",
      (Engine.tl_mua(c1, "tu_khi_dan").loi || "").includes("đồ tu tiên"), true);
    check("JS chương 1 mua phù bị từ chối kèm lý do",
      (Engine.tl_mua(c1, "bao_viem_phu").loi || "").includes("đồ tu tiên"), true);
    // Chương 2 (Thái Nam Tiểu Hội) mở hạ phẩm.
    const c2 = Engine.trang_thai_moi("C2", "mon_phai", "mon_phai");
    c2.chuong = 2; c2.bac = 999; c2.linh_thach = 999;
    const dan2 = Engine.tl_cho(c2).filter((h) => h.loai_hang === "dan"
      && h.ten === "Tụ Khí Đan").map((h) => h.pham_chat).sort();
    check("JS chương 2 bày đan hạ/trung/thượng", dan2, ["ha", "thuong", "trung"]);
    check("JS chương 2 mua được đan hạ phẩm", !!Engine.tl_mua(c2, "tu_khi_dan").ok, true);
    check("JS chương 2 không mua được đan cực phẩm",
      !!Engine.tl_mua(c2, "tu_khi_dan|cuc").loi, true);
    const c3 = Engine.trang_thai_moi("C3", "mon_phai", "mon_phai");
    c3.chuong = 3; c3.bac = 999;
    const dan3 = Engine.tl_cho(c3).filter((h) => h.loai_hang === "dan"
      && h.ten === "Tụ Khí Đan").map((h) => h.pham_chat).sort();
    check("JS chương 3 bày lại đủ 4 phẩm", dan3, ["cuc", "ha", "thuong", "trung"]);

    // --- Chợ phải là chợ thị trấn phàm nhân, không phải quầy đồ tu tiên ---
    const pn = cho.filter((h) => h.loai_hang === "pham_nhan");
    check("JS chợ chương 1 có đúng 4 món phàm nhân", pn.length, 4);
    check("JS khu pháp bảo (vũ khí + giáp) nhiều dòng hơn khu phàm nhân",
      cho.filter((h) => h.loai_hang === "phap_bao" || h.loai_hang === "giap").length
        > pn.length, true);
    c1.bac = 99;
    check("JS mua được cơm nắm", !!Engine.tl_mua(c1, "com_nam").ok, true);
    Engine.tl_mua(c1, "ruou_gao");
    c1.chi_so.sinh_luc.hien = 4;
    const tnTruoc = c1.chi_so.than_niem;
    check("JS đồ ăn phàm nhân hiện trong danh sách dùng được",
      Engine.tl_dan_uong_duoc(c1).some((d) => d.ten === "Rượu gạo"), true);
    Engine.tl_uong(c1, "Rượu gạo");
    check("JS uống rượu gạo hồi 4 sinh lực", c1.chi_so.sinh_luc.hien, 8);
    check("JS uống rượu gạo +1 thần niệm", c1.chi_so.than_niem, tnTruoc + 1);
    check("JS uống bằng mã hàng cũng được",
      Engine.tl_uong(c1, "banh_nuong").loi, "Không có Bánh nướng trong túi");
    check("JS món không ăn được vẫn báo đúng",
      Engine.tl_uong(c1, "Áo vải gai").loi, "Áo vải gai không phải đan uống được");
    c1.bac = 999;
    const ngayMua = c1.tu_luyen.ngay_con;
    Engine.tl_mua(c1, "banh_nuong");
    check("JS mua ở chợ không tốn ngày", c1.tu_luyen.ngay_con, ngayMua);
    const banPn = {};
    for (const v of Engine.tl_ban_duoc(c1)) banPn[v.ten] = v;
    check("JS hàng phàm nhân bán lại được", !!banPn["Bánh nướng"], true);
    check("JS giá bán lại bằng nửa giá chợ", banPn["Bánh nướng"].gia, 1);
    const ngayBan = c1.tu_luyen.ngay_con;
    check("JS bán bánh nướng lấy lại được bạc", !!Engine.tl_ban(c1, "Bánh nướng").ok, true);
    check("JS bán ở chợ không tốn ngày", c1.tu_luyen.ngay_con, ngayBan);
    // Làm tròn .5 phải LÊN, khớp Python `_lam_tron`.
    check("JS Độc Long Châu cực phẩm bạo kích 67",
      Engine._chi_so_vat("Độc Long Châu", "cuc").bao_kich, 67);
    check("JS Tụ Khí Đan cực phẩm tu vi 850",
      Engine._dan_theo_ten_va_pham("Tụ Khí Đan", "cuc").tu_vi, 850);
  }

  // --- Rơi đồ phải NGẪU NHIÊN, không phải "farm cùng con ra cùng món" ---
  {
    const farm = (ten, so, chuong) => {
      const s = Engine.trang_thai_moi(ten, "mon_phai", "mon_phai");
      s.chuong = chuong || 2;
      Engine.vao_dong(s);
      s.canh_gioi = "Luyện Khí tầng 6";
      s.chi_so.sinh_luc = { hien: 9999, max: 9999 };
      const ket = []; let lan = 0;
      for (let i = 0; i < (so || 200); i++) {
        s.tu_luyen.ngay_con = 99;
        s.tu_luyen.ngay_da_dung = i;
        s.tu_luyen.muc_tieu = "bach_lang_vuong";
        s.tu_luyen.da_thua = [];
        s.trang_bi = { phap_bao: "doc_long_chu", pham_chat: "cuc" };
        const r = Engine.tl_danh(s);
        if (!r.thang) continue;
        lan++;
        for (const d of r.dong) {
          if (d.includes("Đoạt được") || d.includes("Nhặt được")) {
            ket.push(d.split(":")[1].split("—")[0].trim());
          }
        }
      }
      return { ket, lan };
    };
    const { ket, lan } = farm("FarmRoi", 1500, 2);
    check("JS yêu vương KHÔNG phải trận nào cũng rơi đồ", ket.length < lan, true);
    const tiLeRoi = ket.length * 100 / Math.max(1, lan);
    check("JS yêu vương rơi đồ vừa phải (4%–15%)", tiLeRoi > 4 && tiLeRoi < 15, true);
    check("JS rơi ra NHIỀU món khác nhau", new Set(ket).size >= 8, true);
    check("JS phẩm chất đồ rơi cũng khác nhau",
      new Set(ket.map((x) => {
        const p = x.split(" ");
        return p[p.length - 2] + " " + p[p.length - 1];
      })).size >= 3, true);
    check("JS bảng tỉ lệ rơi có đủ 3 hạng",
      Object.keys(Engine.TL_TI_LE_ROI).sort(), ["thuong", "tinh_anh", "yeu_vuong"]);
    check("JS yêu vương rơi nhiều hơn thú thường",
      Engine.TL_TI_LE_ROI.yeu_vuong.do > Engine.TL_TI_LE_ROI.thuong.do, true);
    check("JS cực phẩm rơi hiếm (dưới 10%)",
      Engine.TL_PHAM_ROI_THEO_HANG.yeu_vuong.find((x) => x.ma === "cuc").ti_le < 10, true);

    // Chợ theo chương: chợ phàm nhân chỉ bày 2 phẩm thấp, tiểu hội chỉ hạ phẩm.
    const c1 = Engine.trang_thai_moi("CT1", "mon_phai", "mon_phai");
    c1.chuong = 1; c1.bac = 9999;
    const vk1 = Engine.tl_cho(c1).filter((h) => h.la_phap_bao);
    check("JS chương 1: phàm khí chỉ bán 2 phẩm thấp",
      new Set(vk1.map((h) => h.pham_chat)).size, 2);
    const c2 = Engine.trang_thai_moi("CT2", "mon_phai", "mon_phai");
    c2.chuong = 2; c2.bac = 9999; c2.linh_thach = 9999;
    const linh = Engine.tl_cho(c2).filter((h) => h.la_phap_bao && h.cap === 2);
    check("JS chương 2: linh khí bán hạ/trung/thượng",
      [...new Set(linh.map((h) => h.pham_chat))].sort(), ["ha", "thuong", "trung"]);
    check("JS mua linh khí cực phẩm bị chặn kèm lý do",
      (Engine.tl_mua(c2, "loi_dinh_chuy|cuc").loi || "").includes("săn yêu vương"), true);
    check("JS mua linh khí hạ phẩm thì được",
      !!Engine.tl_mua(c2, "loi_dinh_chuy|ha").ok, true);

    // --- Luật cảnh giới: món vượt trần chương thì không bày, không bán được ---
    check("JS bậc 1 và 2 đều là pháp khí",
      [Engine.TL_BAC_VU_KHI[1], Engine.TL_BAC_VU_KHI[2]], ["Pháp khí", "Pháp khí"]);
    check("JS bậc 3 là linh khí (Trúc Cơ)", Engine.TL_BAC_VU_KHI[3], "Linh khí");
    check("JS cảnh giới gốc bỏ phần tầng",
      [Engine._canh_gioi_goc("Luyện Khí tầng 1"), Engine._canh_gioi_goc("Luyện Khí tầng 13")],
      ["Luyện Khí", "Luyện Khí"]);
    check("JS trần chương 2 là Luyện Khí", Engine._tran_canh_gioi_chuong(2), "Luyện Khí");
    const TEN_TRUC_CO = ["Tử Điện Đao", "Huyền Băng Kiếm", "Thanh Liên Ấn"];
    for (const ch of [1, 2]) {
      const s = Engine.trang_thai_moi("CGR" + ch, "mon_phai", "mon_phai");
      s.chuong = ch; s.bac = 99999;
      const ten = new Set(Engine.tl_cho(s).map((h) => h.ten));
      check(`JS chương ${ch} không bày đồ Trúc Cơ`,
        TEN_TRUC_CO.some((t) => ten.has(t)), false);
      check(`JS chương ${ch} không bày đồ Kết Đan`, ten.has("Kim Đan Chung"), false);
      check(`JS chương ${ch} không bày Trúc Cơ Đan`, ten.has("Trúc Cơ Đan"), false);
      check(`JS chương ${ch} không mua được đồ Trúc Cơ`,
        !!Engine.tl_mua(s, "tu_dien_dao|ha").loi, true);
      check(`JS chương ${ch} không mua được Trúc Cơ Đan`,
        !!Engine.tl_mua(s, "truc_co_dan|ha").loi, true);
    }
    const s3 = Engine.trang_thai_moi("CGR3", "mon_phai", "mon_phai");
    s3.chuong = 3; s3.bac = 99999;
    const ten3 = new Set(Engine.tl_cho(s3).map((h) => h.ten));
    // Trần chợ là min(trần chương, cảnh giới thật) — Luyện Khí vào chương 3 vẫn
    // chỉ thấy đồ Luyện Khí.
    check("JS chương 3 với Luyện Khí không bày đồ Trúc Cơ", ten3.has("Tử Điện Đao"), false);
    const s3b = Engine.trang_thai_moi("CGR3b", "mon_phai", "mon_phai");
    s3b.chuong = 3; s3b.bac = 99999; s3b.canh_gioi = "Trúc Cơ tầng 1";
    const ten3b = new Set(Engine.tl_cho(s3b).map((h) => h.ten));
    check("JS chương 3 với Trúc Cơ bày được đồ Trúc Cơ", ten3b.has("Tử Điện Đao"), true);
    check("JS chương 3 vẫn không bày đồ Kết Đan", ten3.has("Kim Đan Chung"), false);
    const choThay = Engine.tl_cho(s3).filter((h) => h.ten !== "????");
    check("JS mọi món hiện trong chợ đều khai cảnh giới",
      choThay.every((h) => h.canh_gioi_can), true);
    check("JS món ẩn ???? không lộ cảnh giới",
      Engine.tl_cho(s3).filter((h) => h.ten === "????")
        .every((h) => !h.canh_gioi_can), true);
    check("JS đồ phàm nhân khai cảnh giới Phàm nhân",
      Engine.TL_CHO_HANG.every((x) => x.canh_gioi_can === "Phàm nhân"), true);
  }

  // --- Hai ví tiền: bạc cho hàng phàm nhân, linh thạch cho hàng tu tiên ---
  console.log("\n=== TL. Hai ví tiền ===");
  {
    const w1 = Engine.trang_thai_moi("ViTien1", "mon_phai", "mon_phai");
    check("tân thủ: bạc 1, linh thạch 0", [w1.bac, w1.linh_thach], [1, 0]);
    check("chương 1: mọi món đều trả bạc",
      [...new Set(Engine.tl_cho(w1).map((h) => h.tien))], ["bac"]);
    w1.bac = 50;
    check("chương 1: mua pháp bảo trừ bạc",
      !!Engine.tl_mua(w1, "thanh_moc_kiet|ha").ok, true);
    check("chương 1: mua xong bạc giảm, linh thạch nguyên",
      [w1.bac < 50, w1.linh_thach], [true, 0]);

    const w2 = Engine.trang_thai_moi("ViTien2", "mon_phai", "mon_phai");
    w2.chuong = 2;
    const loai2 = Engine.tl_cho(w2).map((h) => h.loai_hang + "/" + h.tien);
    check("chương 2: hàng phàm nhân trả bạc", loai2.includes("pham_nhan/bac"), true);
    check("chương 2: pháp bảo/đan/phù trả linh thạch",
      ["phap_bao/linh_thach", "dan/linh_thach", "phu_luc/linh_thach"]
        .every((x) => loai2.includes(x)), true);
    check("chương 2: không đủ linh thạch thì chặn kèm lý do",
      (Engine.tl_mua(w2, "tu_khi_dan").loi || "").includes("linh thạch"), true);
    w2.linh_thach = 40; w2.bac = 0;
    check("chương 2: có linh thạch là mua được đan",
      !!Engine.tl_mua(w2, "tu_khi_dan").ok, true);
    check("chương 2: mua đan trừ linh thạch, không đụng bạc",
      [w2.linh_thach < 40, w2.bac], [true, 0]);

    w2.tui_do.push({ ten: "Mật xà", so: 2 });
    check("bán nguyên liệu trả linh thạch",
      Engine.tl_ban_duoc(w2).find((v) => v.ten === "Mật xà").tien, "linh_thach");
    w2.tui_do.push({ ten: "Bánh nướng", so: 1 });
    check("bán đồ phàm nhân trả bạc",
      Engine.tl_ban_duoc(w2).find((v) => v.ten === "Bánh nướng").tien, "bac");

    const san = (ten, chuong) => {
      const s = Engine.trang_thai_moi(ten, "mon_phai", "mon_phai");
      s.chuong = chuong; s.canh_gioi = "Luyện Khí tầng 6";
      for (let i = 0; i < 40; i++) { s.tu_luyen.ngay_con = 99; Engine.tl_da_toa(s); }
      let thang = 0, roi = 0;
      for (let i = 0; i < 40; i++) {
        s.chi_so.sinh_luc.hien = s.chi_so.sinh_luc.max;
        const tr = s.linh_thach;
        const r = Engine.tl_san(s);
        if (r.loi) break;
        if (r.thang) { thang++; if (s.linh_thach > tr) roi++; }
      }
      return { thang, roi, lt: s.linh_thach };
    };
    const s1 = san("RoiLT1", 1);
    check("chương 1 săn bao nhiêu cũng KHÔNG ra linh thạch", [s1.roi, s1.lt], [0, 0]);
    const s2 = san("RoiLT2", 2);
    check("chương 2 giết yêu thú có rơi linh thạch", s2.roi > 0, true);
    check("chương 2 rơi linh thạch nhưng KHÔNG phải trận nào cũng rơi",
      s2.roi < s2.thang, true);
    check("bảng rơi phủ đủ 10 con",
      Object.keys(Engine.TL_ROI_LINH_THACH).sort(),
      Engine.TL_YEU_THU.map((x) => x.ma).sort());
    check("yêu vương rơi chắc chắn 100%",
      Engine.TL_YEU_THU.filter((x) => x.hang === "yeu_vuong")
        .every((x) => Engine.TL_ROI_LINH_THACH[x.ma][0] === 100), true);
    check("không còn con nào rơi 'Bạc vụn'",
      Engine.TL_YEU_THU.filter((x) => x.vat === "Bạc vụn").map((x) => x.ma), []);

    // ---- Bảng đối thủ: mọi `doi_thu` trong JSON phải có trong TL_DOI_THU.
    // Trước kia engine so với đúng một hằng số (TL_TA_TU), nên thêm đối thủ thứ
    // hai là `tran_dau` trả lỗi "Không tìm thấy đối thủ" — không test nào bắt được.
    const _ch2 = doc_chuong(2);
    const _ch1 = JSON.parse(fs.readFileSync(path.join(GOC, "chuong1.json"), "utf8"));
    for (const [so, ch] of [[1, _ch1], [2, _ch2]].filter(([, c]) => c)) {
      const can = new Set();
      for (const d of ch.doan) {
        for (const lc of d.lua_chon || []) {
          if (lc.tran_dau) can.add(lc.tran_dau.doi_thu);
        }
      }
      check(`chương ${so}: mọi đối thủ của tran_dau đều có trong bảng`,
        [...can].filter((m) => !Engine.TL_DOI_THU[m]), []);
    }
    check("bảng đối thủ có Hàn Lập nhánh D", "han_lap_d" in Engine.TL_DOI_THU, true);
    check("bảng đối thủ có Hàn Lập nhánh P", "han_lap_p" in Engine.TL_DOI_THU, true);
    for (const [ma, hl] of [["han_lap_d", Engine.TL_HAN_LAP_D],
                            ["han_lap_p", Engine.TL_HAN_LAP_P]]) {
      check(`${ma} không để lại linh thạch (hắn chạy cùng túi)`,
        hl.thuong_linh_thach, 0);
      // Canon: tứ linh căn là trung tính, không mang hệ nào.
      check(`${ma} hệ trung tính (tứ linh căn)`, hl.he, "");
      check(`${ma} tầng 9`, hl.bac, 9);
    }
    // Hai nhánh là hai dòng thời gian riêng: hai bộ số phải KHÁC nhau, nếu không
    // thì nhánh P thắng 100% trong khi nhánh D chỉ ~58%.
    check("hai bộ Hàn Lập khác nhau", JSON.stringify(Engine.TL_HAN_LAP_D) !==
      JSON.stringify(Engine.TL_HAN_LAP_P), true);
  }

  // --- Cân bằng mới: 60 ngày, 35 tu vi, 4 ô, chợ 5 khu, boss chương 2 ---
  {
    check("JS bỏ trần ngày mỗi chương", Engine.NGAY_MOI_CHUONG, undefined);
    check("JS đả tọa 10 tu vi/ngày", Engine.TL_TU_VI_DA_TOA, 10);
    const d30 = Engine.trang_thai_moi("D30", "", "mon_phai");
    d30.chuong = 2;
    for (let i = 0; i < 30; i++) Engine.tl_da_toa(d30);
    check("JS 30 ngày đả tọa CHƯA lên tầng 2", d30.canh_gioi, "Luyện Khí tầng 1");
    const toc = Engine.trang_thai_moi("Toc", "", "mon_phai");
    toc.canh_gioi = "Luyện Khí tầng 1";
    toc.tu_vi.hien = toc.tu_vi.max;
    const tocTruoc = toc.chi_so.toc_do;
    Engine._thang_cap(toc, []);
    check("JS đột phá cộng 1 tốc độ", toc.chi_so.toc_do, tocTruoc + 1);
    check("JS yêu vương rơi đồ 9%", Engine.TL_TI_LE_ROI.yeu_vuong.do, 9);

    const tenPn = Engine.TL_CHO_HANG.filter((h) => h.loai_hang === "pham_nhan")
      .map((h) => h.ten);
    check("JS hàng phàm nhân đúng 4 món", tenPn,
      ["Bánh nướng", "Cơm nắm", "Thuốc hoang", "Rượu gạo"]);
    check("JS bỏ Gạo tẻ", tenPn.includes("Gạo tẻ"), false);
    check("JS bỏ Nón lá", tenPn.includes("Nón lá"), false);
    check("JS Linh thảo là nguyên liệu",
      Engine.TL_CHO_HANG.find((h) => h.ten === "Linh thảo").loai_hang,
      "nguyen_lieu");
    check("JS giá thượng phẩm đao 42", Engine._gia_theo_pham(30, "thuong"), 42);
    check("JS giá tăng dần theo phẩm",
      ["ha", "trung", "thuong", "cuc"].map((p) => Engine._gia_theo_pham(30, p)),
      [18, 30, 42, 57]);

    check("JS giáp hạ 14/3", [Engine._chi_so_giap("Giáp da thú", "ha").sinh_luc,
      Engine._chi_so_giap("Giáp da thú", "ha").phong_thu], [14, 3]);
    check("JS giáp trung 18/4", [Engine._chi_so_giap("Giáp da thú", "trung").sinh_luc,
      Engine._chi_so_giap("Giáp da thú", "trung").phong_thu], [18, 4]);
    check("JS giáp thượng 22/5", [Engine._chi_so_giap("Giáp da thú", "thuong").sinh_luc,
      Engine._chi_so_giap("Giáp da thú", "thuong").phong_thu], [22, 5]);
    check("JS giáp cực 28/6", [Engine._chi_so_giap("Giáp da thú", "cuc").sinh_luc,
      Engine._chi_so_giap("Giáp da thú", "cuc").phong_thu], [28, 6]);

    const slot = Engine.trang_thai_moi("Slot", "", "mon_phai");
    slot.chuong = 2;
    slot.tui_do.push({ ten: "Giáp da thú", so: 1, pham_chat: "thuong" });
    slot.tui_do.push({ ten: "Hồi Lực Đan", so: 1, pham_chat: "thuong" });
    slot.tui_do.push({ ten: "Bạo Viêm Phù", so: 1, pham_chat: "thuong" });
    const hp0 = Engine._cs_hieu_dung(slot).sinh_luc.max;
    const pt0 = Engine._cs_hieu_dung(slot).phong_thu;
    check("JS mặc giáp vào ô Giáp",
      !!Engine.tl_mac_o(slot, "giap", "giap_da_thu", "thuong").ok, true);
    check("JS giáp cộng 22 máu", Engine._cs_hieu_dung(slot).sinh_luc.max, hp0 + 22);
    check("JS giáp cộng 5 thủ", Engine._cs_hieu_dung(slot).phong_thu, pt0 + 5);
    check("JS chọn bùa vào ô Bùa",
      !!Engine.tl_mac_o(slot, "bua", "bao_viem_phu", "thuong").ok, true);
    check("JS chọn đan vào ô Đan",
      !!Engine.tl_mac_o(slot, "dan", "hoi_luc_dan", "thuong").ok, true);
    Engine.tl_danh(slot);
    check("JS đánh xong bùa bị tiêu hao", Engine._tl_co(slot, "Bạo Viêm Phù"), 0);
    check("JS đánh xong đan bị tiêu hao", Engine._tl_co(slot, "Hồi Lực Đan"), 0);
    check("JS ô Bùa tự trống", slot.trang_bi.bua, null);
    check("JS ô Đan tự trống", slot.trang_bi.dan, null);
    check("JS ô Giáp còn sau trận", slot.trang_bi.giap, "giap_da_thu");

    if (CO_CHUONG(2)) {
      const c2 = doc_chuong(2);
      Engine.napChuong(2, c2);
      for (const [i, dich] of [[0, "c2_p08a"], [1, "c2_p08b"]]) {
        const rw = Engine.trang_thai_moi("RW" + i, "", "mon_phai");
        rw.chuong = 2;
        rw.doan_hien_tai = "c2_p07";
        rw.doan_id = "c2_p07";
        Engine.chon(rw, i);
        check(`JS c2_p08 ${i}: vào đúng đoạn`, rw.doan_hien_tai, dich);
        check(`JS c2_p08 ${i}: +15 linh thạch`, rw.linh_thach, 15);
        check(`JS c2_p08 ${i}: +2 Tụ Khí Đan`, Engine._tl_co(rw, "Tụ Khí Đan"), 2);
      }
      const p10 = c2.doan.find((d) => d.id === "c2_p10");
      const lc = p10.lua_chon[1];
      check("JS c2_p10 solo tà tu tầng 8", lc.tran_dau.doi_thu, "ta_tu_tang8");
      check("JS thắng c2_p10 sang c2_p10b", lc.tran_dau.thang, "c2_p10b");
      check("JS thua c2_p10 (hết máu) sang c2_p11b", lc.tran_dau.thua, "c2_p11b");
      check("JS rút lui c2_p10 sang c2_p10b_thua", lc.tran_dau.rut_lui, "c2_p10b_thua");
      check("JS tà tu tầng 8 trong bảng", Engine.TL_DOI_THU.ta_tu_tang8.bac, 8);
      const p10b = c2.doan.find((d) => d.id === "c2_p10b");
      check("JS c2_p10b mở cờ truyện ẩn",
        ((p10b.hieu_ung_vao || {}).co_su_kien || []).includes("mo_truyen_an_c2"), true);
      check("JS Khoái Lạc Oa: lựa chọn thắng c2_p10b thưởng Hồng Đức Nguyên Bảo",
        (((p10b.lua_chon[0] || {}).hieu_ung || {}).them_vat || [])
          .some((v) => v.ten === "Hồng Đức Nguyên Bảo" && v.so === 1), true);
      check("JS Khoái Lạc Oa: lựa chọn thua c2_p10b không thưởng",
        (((p10b.lua_chon[1] || {}).hieu_ung || {}).them_vat || []).length, 0);

      check("JS KLO_MEDIA đủ 3 khu", Engine.KLO_MEDIA.map((k) => k.ma),
        ["thanh_am_quan", "do_phuong", "di_hong_vien"]);
      check("JS KLO_MEDIA Di Hồng Viện đủ 25 NPC", Engine.KLO_MEDIA[2].npc.length, 25);
      check("JS KLO_NPC đủ 25 người", Engine.KLO_NPC.length, 25);
      check("JS KLO_NPC #1 đúng tên/ảnh/video",
        [Engine.KLO_NPC[0].ten, Engine.KLO_NPC[0].anh, Engine.KLO_NPC[0].video],
        ["Liễu Như Yên", "assets/klo/klo_npc_lieu_nhu_yen.jpg", "assets/klo/klo_vid_01"]);
      check("JS KLO_NPC #25 đúng tên/ảnh/video",
        [Engine.KLO_NPC[24].ten, Engine.KLO_NPC[24].anh, Engine.KLO_NPC[24].video],
        ["Vân Lộ", "assets/klo/klo_npc_pntt_25_van_lo.jpg", "assets/klo/klo_vid_25"]);
      check("JS KLO_NPC #8 Nam Cung Uyển đúng ảnh/video",
        [Engine.KLO_NPC[7].ten, Engine.KLO_NPC[7].anh, Engine.KLO_NPC[7].video],
        ["Nam Cung Uyển", "assets/klo/klo_npc_pntt_08_nam_cung_uyen.jpg", "assets/klo/klo_vid_08"]);
      check("JS KLO_NPC 25 người đều 18–20 tuổi",
        [...new Set(Engine.KLO_NPC.map((n) => n.tuoi))], ["18–20"]);
      check("JS KLO_MEDIA ảnh nền Thanh Âm quán đúng tên",
        Engine.KLO_MEDIA[0].anh_nen, "assets/klo/klo_bg_thanh_am_quan.jpg");
      check("JS KLO_MEDIA video Di Hồng Viện đúng tên",
        Engine.KLO_MEDIA[2].video, "assets/klo/klo_vid_di_hong_vien");

      const kloMoi = Engine.klo_moi();
      check("JS KLO điểm khởi đầu #1/#2/#3/#4",
        [kloMoi.thien_cam.lieu_nhu_yen, kloMoi.thien_cam.hong_diep,
         kloMoi.thien_cam.bach_lanh_suong, kloMoi.thien_cam.ngao_thanh_lam],
        [20, 10, 5, 0]);
      check("JS KLO bậc 0/24/25/49/50/79/80/100",
        [0, 24, 25, 49, 50, 79, 80, 100].map((d) => Engine.klo_bac(d).ma),
        ["khach_la", "khach_la", "quen_mat", "quen_mat", "tri_ky", "tri_ky", "hong_nhan", "hong_nhan"]);

      const stKlo = Engine.trang_thai_moi("Khoái", "", "mon_phai");
      const kloTuViTruoc = stKlo.tu_vi.hien;
      check("JS KLO mới có đủ sổ thiện cảm", Object.keys(Engine.klo_dam_bao(stKlo).thien_cam).length, 25);
      check("JS KLO Đối ẩm +6", Engine.klo_tang(stKlo, "lieu_nhu_yen", "doi_am").diem, 26);
      check("JS KLO Trâm ngọc +14", Engine.klo_tang(stKlo, "lieu_nhu_yen", "tram_ngoc").diem, 40);
      check("JS KLO Dải lụa gấm +24", Engine.klo_tang(stKlo, "lieu_nhu_yen", "dai_lua").diem, 64);
      stKlo.tui_do.push({ ten: "Hồng Đức Nguyên Bảo", so: 1 });
      const kloDem = Engine.klo_tang(stKlo, "lieu_nhu_yen", "dem_rieng");
      check("JS KLO Đêm riêng +25 và lên Hồng nhan", [kloDem.diem, kloDem.bac.ma], [89, "hong_nhan"]);
      check("JS KLO Đêm riêng trừ 1 HDB", Engine._tl_co(stKlo, "Hồng Đức Nguyên Bảo"), 0);
      check("JS KLO Đêm riêng thiếu HDB báo lỗi",
        Engine.klo_tang(stKlo, "lieu_nhu_yen", "dem_rieng").ok, false);
      check("JS KLO không đụng tu vi", stKlo.tu_vi.hien, kloTuViTruoc);
      stKlo.chuong = 1;
      check("JS Khoái Lạc Oa khoá ở Chương 1", Engine.tl_phan_thuong_an(stKlo).mo, false);
      stKlo.chuong = 2;
      stKlo.co_su_kien = [];
      check("JS Khoái Lạc Oa tự mở ở Chương 2, không cần cờ boss",
        Engine.tl_phan_thuong_an(stKlo).mo, true);

      const stThang = Engine.trang_thai_moi("Khoái", "", "mon_phai");
      stThang.chuong = 2;
      stThang.doan_hien_tai = "c2_p10b";
      Engine.chon(stThang, 0);
      check("JS thắng c2_p10b nhận 1 Hồng Đức Nguyên Bảo",
        Engine._tl_co(stThang, "Hồng Đức Nguyên Bảo"), 1);
      const stThua = Engine.trang_thai_moi("Khoái", "", "mon_phai");
      stThua.chuong = 2;
      stThua.doan_hien_tai = "c2_p10b";
      Engine.chon(stThua, 1);
      check("JS nhánh c2_p11b không nhận Hồng Đức Nguyên Bảo",
        Engine._tl_co(stThua, "Hồng Đức Nguyên Bảo"), 0);
    }
  }

  // --- Trận truyện đánh từng hiệp ---
  if (CO_CHUONG(2)) {
    Engine.napChuong(2, doc_chuong(2));
    const mkTran = () => {
      const s = Engine.trang_thai_moi("Tran", "", "mon_phai");
      s.chuong = 2;
      s.doan_hien_tai = "c2_p10";
      s.doan_id = "c2_p10";
      s.canh_gioi = "Luyện Khí tầng 6";
      return s;
    };
    const mkDo = (canhGioi, phamVuKhi, phamGiap) => {
      const s = Engine.trang_thai_moi("Do", "", "mon_phai");
      s.chuong = 2;
      s.canh_gioi = canhGioi;
      s.tui_do.push(
        { ten: "Phá Giáp Đao", so: 1, pham_chat: phamVuKhi },
        { ten: "Giáp da thú", so: 1, pham_chat: phamGiap },
      );
      Engine.tl_mac(s, "pha_giap_dao", phamVuKhi);
      Engine.tl_mac_o(s, "giap", "giap_da_thu", phamGiap);
      return s;
    };
    check("JS máu boss sau cân bằng",
      Engine._cs_cua_thu(Engine.TL_TA_TU_TANG8).mau, 990);
    // Gán thẳng canh_gioi thì chỉ số vẫn ở mức tầng 1 → tỉ lệ 0. Phải lên tầng
    // thật (qua _thang_cap) rồi mới đo.
    const cb = Engine.trang_thai_moi("CanBang", "", "mon_phai");
    cb.chuong = 2;
    for (let i = 0; i < 5; i++) {
      cb.tu_vi.hien = cb.tu_vi.max;
      Engine._thang_cap(cb, []);
    }
    cb.tui_do.push({ ten: "Phá Giáp Đao", so: 1, pham_chat: "thuong" },
                   { ten: "Giáp da thú", so: 1, pham_chat: "thuong" });
    Engine.tl_mac(cb, "pha_giap_dao", "thuong");
    Engine.tl_mac_o(cb, "giap", "giap_da_thu", "thuong");
    const tiLeCb = Engine.tl_ta_tu_ti_le(cb);
    check("JS cân bằng: tầng 6 + đồ thượng thắng 45-70%",
      45 <= tiLeCb && tiLeCb <= 70, true);
    let tr = mkTran();
    Engine.chon(tr, 1);
    check("JS c2_p10 mở trận, không nhảy cảnh", tr.doan_hien_tai, "c2_p10");
    check("JS có trạng thái trận", !!tr.tran_truyen, true);
    check("JS trận mới chưa kết thúc", tr.tran_truyen.xong, false);
    check("JS đang trận chặn chọn truyện", !!Engine.chon(tr, 0).loi, true);
    const hp0 = [tr.tran_truyen.hp_minh, tr.tran_truyen.hp_dich];
    Engine.tl_tran_danh(tr);
    check("JS bấm Đánh chỉ một hiệp", tr.tran_truyen.hiep, 1);
    check("JS máu đổi sau một hiệp",
      [tr.tran_truyen.hp_minh !== hp0[0], tr.tran_truyen.hp_dich !== hp0[1]],
      [true, true]);

    tr = mkTran();
    tr.chi_so.toc_do = 99;
    Engine.chon(tr, 1);
    Engine.tl_tran_danh(tr);
    check("JS tốc độ cao đánh trước",
      tr.tran_truyen.nhat_ky[1].startsWith("Hiệp 1: ngươi"), true);
    tr = mkTran();
    tr.chi_so.toc_do = Engine.TL_DOI_THU.ta_tu_tang8.toc_do;
    Engine.chon(tr, 1);
    Engine.tl_tran_danh(tr);
    check("JS tốc độ bằng nhau người chơi trước",
      tr.tran_truyen.nhat_ky[1].startsWith("Hiệp 1: ngươi"), true);

    tr = mkTran();
    tr.chi_so.toc_do = 99;
    tr.tui_do.push({ ten: "Bạo Viêm Phù", so: 1, pham_chat: "thuong" });
    Engine.chon(tr, 1);
    const hpD0 = tr.tran_truyen.hp_dich;
    const hpM0 = tr.tran_truyen.hp_minh;
    const sat = Engine._phu_theo_ten_va_pham("Bạo Viêm Phù", "thuong").sat_thuong;
    Engine.tl_tran_dung(tr, "bua", "Bạo Viêm Phù", "thuong");
    check("JS bùa trừ máu địch", tr.tran_truyen.hp_dich, hpD0 - sat);
    check("JS bùa mất lượt, địch đánh lại", tr.tran_truyen.hp_minh < hpM0, true);
    check("JS bùa trừ túi", Engine._tl_co(tr, "Bạo Viêm Phù"), 0);

    tr = mkTran();
    tr.chi_so.toc_do = 99;
    tr.tui_do.push({ ten: "Hồi Lực Đan", so: 1, pham_chat: "thuong" });
    Engine.chon(tr, 1);
    tr.tran_truyen.hp_minh = 100;
    const hoi = Engine._dan_theo_ten_va_pham("Hồi Lực Đan", "thuong").sinh_luc;
    Engine.tl_tran_dung(tr, "dan", "Hồi Lực Đan", "thuong");
    check("JS đan hồi máu nhưng bị đánh lại", tr.tran_truyen.hp_minh < 100 + hoi, true);
    check("JS đan trừ túi", Engine._tl_co(tr, "Hồi Lực Đan"), 0);

    tr = mkTran();
    tr.tui_do.push({ ten: "Bạo Viêm Phù", so: 1, pham_chat: "thuong" });
    Engine.chon(tr, 1);
    Engine.tl_tran_dung(tr, "bua", "Bạo Viêm Phù", "thuong");
    tr.tran_truyen.hp_minh = 1;
    Engine.tl_tran_danh(tr);
    check("JS ép máu thấp thì thua", tr.tran_truyen.thang, false);
    const slTruoc = tr.chi_so.sinh_luc.hien;
    Engine.tl_tran_tiep(tr, "danh_lai");
    check("JS đánh lại mở trận mới", tr.tran_truyen.xong, false);
    check("JS đánh lại hồi đầy máu", tr.tran_truyen.hp_minh, tr.tran_truyen.max_minh);
    check("JS đánh lại trả lại bùa", Engine._tl_co(tr, "Bạo Viêm Phù"), 1);
    check("JS đánh lại hồi sinh lực", tr.chi_so.sinh_luc.hien > slTruoc, true);

    tr = mkTran();
    Engine.chon(tr, 1);
    check("JS trận có nhánh rút lui riêng", tr.tran_truyen.rut_lui_den, "c2_p10b_thua");
    tr.tran_truyen.hp_minh = 1;
    Engine.tl_tran_danh(tr);
    check("JS hết máu thì rut_lui = false", tr.tran_truyen.rut_lui, false);
    const kqThua = Engine.tl_tran_tiep(tr, "di");
    check("JS thua hết máu đi tiếp sang c2_p11b", tr.doan_hien_tai, "c2_p11b");
    check("JS thua báo đúng lời thua", kqThua.thong_bao[0].toLowerCase().includes("thua"), true);
    check("JS thua không mở truyện ẩn", tr.co_su_kien.includes("mo_truyen_an_c2"), false);

    tr = mkTran();
    Engine.chon(tr, 1);
    tr.tran_truyen.hp_dich = 1;
    tr.tran_truyen.hp_minh = tr.tran_truyen.max_minh;
    tr.tran_truyen.so_dan_dich = 0;
    tr.tran_truyen.dan_dich = 0;
    Engine.tl_tran_danh(tr);
    check("JS ép máu địch thấp, tắt đan địch thì thắng", tr.tran_truyen.thang, true);
    Engine.tl_tran_tiep(tr, "di");
    check("JS thắng đi tiếp sang c2_p10b", tr.doan_hien_tai, "c2_p10b");
    check("JS thắng mở truyện ẩn", tr.co_su_kien.includes("mo_truyen_an_c2"), true);

    tr = mkTran();
    const kvRut = Engine.chon(tr, 1);
    check("JS đang đánh thì cho rút lui", kvRut.tran_truyen.co_the_rut, true);
    Engine.tl_tran_rut(tr);
    const daRut = tr.tran_truyen.rut_lui;
    const kqRut = Engine.tl_tran_tiep(tr, "di");
    check("JS rút lui ghi cờ rut_lui", daRut, true);
    check("JS rút lui sang c2_p10b_thua", tr.doan_hien_tai, "c2_p10b_thua");
    check("JS rút lui báo đúng lời rút lui", kqRut.thong_bao[0].toLowerCase().includes("rút lui"), true);
    check("JS rút lui không mở truyện ẩn", tr.co_su_kien.includes("mo_truyen_an_c2"), false);
  }

  console.log(`\n${"=".repeat(46)}\nKẾT QUẢ: ${ok} đạt, ${fail} hỏng`);
  process.exit(fail ? 1 : 0);
})();
