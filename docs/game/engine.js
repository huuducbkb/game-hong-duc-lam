/* Engine game Hồng Đức Tu Tiên Lộ — bản JavaScript (chạy trong trình duyệt).
 *
 * Dịch từ game/engine.py. Cơ chế "chương + đoạn": đoạn đi một chiều, đánh dấu
 * `da_qua` để chống lặp. Trạng thái lưu vào localStorage (thay cho file trên máy chủ).
 *
 * Chạy được ở 2 nơi: trình duyệt (window.Engine) và Node (require).
 */
(function (goc) {
  "use strict";

  const HE_PHAP = ["kim", "moc", "thuy", "hoa", "tho", "loi", "phong", "bang", "doc"];

  const CANH_GIOI = [
    "Luyện Khí tầng 1", "Luyện Khí tầng 2", "Luyện Khí tầng 3", "Luyện Khí tầng 4",
    "Luyện Khí tầng 5", "Luyện Khí tầng 6", "Luyện Khí tầng 7", "Luyện Khí tầng 8",
    "Luyện Khí tầng 9", "Luyện Khí tầng 10", "Luyện Khí tầng 11", "Luyện Khí tầng 12",
    "Luyện Khí tầng 13", "Trúc Cơ sơ kỳ", "Trúc Cơ trung kỳ", "Trúc Cơ hậu kỳ",
    "Kết Đan sơ kỳ", "Kết Đan trung kỳ", "Kết Đan hậu kỳ",
    "Nguyên Anh sơ kỳ", "Nguyên Anh trung kỳ", "Nguyên Anh hậu kỳ",
    "Hóa Thần sơ kỳ", "Hóa Thần trung kỳ", "Hóa Thần hậu kỳ",
  ];

  const KHOA_LUU = "hdttl_save_";

  const CANH_GIOI_CU = {
    "Trúc Cơ": "Trúc Cơ sơ kỳ",
    "Kết Đan": "Kết Đan sơ kỳ",
    "Nguyên Anh": "Nguyên Anh sơ kỳ",
    "Hóa Thần": "Hóa Thần sơ kỳ",
  };

  const HE_NGU_HANH = ["kim", "moc", "thuy", "hoa", "tho"];

  const TL_LINH_CAN = {
    thien: { ten: "Thiên Linh Căn", he_so: 2.0, sat_thuong_pct: 20, mo_ta: "Đơn hệ thuần khiết, tu luyện ×2.0, sát thương hệ tương ứng +20%." },
    dia: { ten: "Địa Linh Căn", he_so: 1.5, sat_thuong_pct: 20, mo_ta: "Song hệ thượng phẩm, tu luyện ×1.5, sát thương hệ tương ứng +20%." },
    chan: { ten: "Chân Linh Căn", he_so: 1.1, sat_thuong_pct: 10, mo_ta: "Tam hệ trung phẩm, tu luyện ×1.1, sát thương hệ tương ứng +10%." },
    ngu_hanh: { ten: "Ngũ Hành Tạp Linh Căn", he_so: 0.6, sat_thuong_pct: 10, mo_ta: "Ngũ hành tạp căn, tu luyện ×0.6, sát thương ngũ hành +10%." },
  };

  function _dam_bao_linh_can(state) {
    if (!state.linh_can || typeof state.linh_can !== "object") {
      state.linh_can = { loai: "ngu_hanh", he: "kim", cac_he: HE_NGU_HANH.slice() };
    }
    const lc = state.linh_can;
    const loai = TL_LINH_CAN[lc.loai] ? lc.loai : "ngu_hanh";
    lc.loai = loai;
    const he = HE_NGU_HANH.indexOf(lc.he) >= 0 ? lc.he : "kim";
    lc.he = he;
    if (!Array.isArray(lc.cac_he) || !lc.cac_he.length) {
      lc.cac_he = loai === "ngu_hanh" ? HE_NGU_HANH.slice() : [he];
    }
    const tt = TL_LINH_CAN[loai];
    return {
      loai,
      ten: tt.ten,
      he_so: tt.he_so,
      he,
      cac_he: lc.cac_he.slice(),
      sat_thuong_pct: tt.sat_thuong_pct,
      mo_ta: tt.mo_ta,
    };
  }

  // ---------------------------------------------------------------- tu luyện
  // Bản dịch của khối tu luyện trong game/engine.py. Mọi phép đổ xúc xắc dùng
  // hạt giống sinh từ (tên nhân vật, số ngày đã dùng) — PHẢI cho đúng cùng dãy
  // số với bản Python, không thì test đối chiếu ở khối TL sẽ bắt được.

  // Không còn trần ngày: thời gian chỉ còn ý nghĩa TUỔI. Một năm = 360 ngày
  // (12 tháng × 30 ngày) để tuổi tính tròn theo năm tu hành.
  const NGAY_MOI_NAM = 360;
  const THANG_MOI_NAM = 12;
  const NGAY_MOI_THANG = 30;
  const TUOI_DAU = 16;              // khớp chương 1: thiếu niên nhập môn
  const THO_NGUYEN_LUYEN_KHI = 120; // Luyện Khí kỳ sống 120 năm
  const CANH_BAO_THO_NAM = 3;       // còn <= 3 năm thì cảnh báo đỏ
  // Giữ hằng số cũ để bản lưu / UI cũ không vỡ; KHÔNG còn dùng để chặn hành động.

  // Hai ví tiền tách hẳn. Chương 1 là chợ phàm nhân, chỉ biết bạc. Từ chương 2
  // người chơi bước vào Thái Nam Tiểu Hội — chợ của người tu, nơi canon nói rõ
  // "không mua bán bằng bạc": hàng phàm nhân vẫn trả bạc, còn đan dược,
  // phù lục, pháp bảo và nguyên liệu trả linh thạch. Không có tỉ giá giữa hai ví —
  // linh thạch chỉ đến từ giết yêu thú, giết tà tu và bán đồ tu tiên.
  const PHIEN_BAN_TIEN = 2;
  const CHUONG_CO_LINH_THACH = 2;

  // Tỉ lệ rơi linh thạch của từng con, khai riêng chứ không theo hạng: con càng
  // khó đánh càng phải cho nhiều (tỉ lệ thắng đo được chênh nhau 0% tới 100%).
  // Linh thạch rơi trực tiếp: thú thường 2–3%, tinh anh 8–10%, yêu vương chắc chắn.
  // Mỗi trận chỉ 1 viên — muốn giàu thì phải săn nhiều, không farm một con.
  const TL_ROI_LINH_THACH = {
    son_tru: [2, 1], thanh_xa: [3, 1], bach_tho: [2, 1], da_lang: [3, 1],
    hac_thu: [2, 1], hac_lang: [9, 1], thiet_giap: [10, 1], xich_vien: [8, 1],
    bach_lang_vuong: [100, 1], hac_xa_vuong: [100, 1],
    huyet_ho_vuong: [100, 2], liet_diem_su: [40, 1], loi_ung_vuong: [100, 3],
    huyen_bang_giao: [50, 2], kim_cuong_vien_vuong: [100, 4], u_minh_bao: [60, 2], cuu_vi_yeu_ho: [100, 5],
  };
  // Tà tu chết để lại túi — truyện đã ghi "ba viên linh thạch".
  const TL_TA_TU_LINH_THACH = 3;

  const TRAN_CANH_GIOI = { 1: "Luyện Khí tầng 3", 2: "Luyện Khí tầng 6" };

  // Chương 1 có hai nhánh kể chuyện, mỗi nhánh đột phá ở một tầng khác nhau:
  // `mon_phai` đột phá tầng hai ở c1_p12 rồi khép chương ở tầng hai
  // Trần chung tầng ba từng để nhánh `mon_phai` cày vượt mốc
  // truyện, rồi tới c1_p12 câu thoại "Luyện Khí tầng hai" hoá sai.
  const TRAN_CANH_GIOI_THEO_NHOM = {
    1: { mon_phai: "Luyện Khí tầng 2" },
  };

  // Trần của lượt chơi: trần riêng của nhánh trước, rồi trần chương.
  function _tran_canh_gioi(state) {
    const chuong = parseInt((state && state.chuong) || 1, 10);
    const rieng = (TRAN_CANH_GIOI_THEO_NHOM[chuong] || {})[
      (state && state.nhom_xuat_than) || ""
    ];
    return rieng || TRAN_CANH_GIOI[chuong] || null;
  }

  // Cảnh giới GỐC — bỏ phần tầng. Luyện Khí tầng 1 và tầng 13 dùng chung một
  // hạng đồ; Luyện Khí KHÔNG dùng được đồ Trúc Cơ. Mọi món hàng khai
  // `canh_gioi_can` theo thang này, không khai theo tầng.
  const CANH_GIOI_GOC = ["Phàm nhân", "Luyện Khí", "Trúc Cơ", "Kết Đan", "Nguyên Anh", "Hóa Thần"];

  function _canh_gioi_goc(canhGioi) {
    const ten = String(canhGioi || "").trim();
    if (!ten) return CANH_GIOI_GOC[0];
    for (const goc of CANH_GIOI_GOC) {
      if (ten === goc || ten.startsWith(goc + " ")) return goc;
    }
    return CANH_GIOI_GOC[0];
  }

  function _thu_hang_canh_gioi(canhGioi) {
    const i = CANH_GIOI_GOC.indexOf(_canh_gioi_goc(canhGioi));
    return i < 0 ? 0 : i;
  }

  // Trả null khi chương chưa khai. Trước đây đoán "Kết Đan", nên chương 3
  // (chưa viết) mở toang đồ Kết Đan và Luyện Khí mua được Tử Điện Đao của Trúc Cơ.
  function _tran_canh_gioi_chuong(chuong) {
    const tran = TRAN_CANH_GIOI[parseInt(chuong || 1, 10)];
    return tran ? _canh_gioi_goc(tran) : null;
  }

  // Trần hiệu dụng = thấp hơn giữa trần chương (nếu khai) và cảnh giới người chơi.
  // Trần chương chỉ là thứ thay thế cho "vùng này bán tới đâu"; luật thật là cảnh
  // giới người chơi. Lấy cả hai nên chương 2 vẫn không bày đồ Trúc Cơ, và Luyện
  // Khí ở chương 3+ cũng không thấy đồ Trúc Cơ. Chương chưa khai trần thì chỉ còn
  // cảnh giới người chơi — không đoán.
  function _tran_canh_gioi_hieu_dung(state) {
    const ungVien = [_thu_hang_canh_gioi(state && state.canh_gioi)];
    const tranChuong = _tran_canh_gioi_chuong(state && state.chuong);
    if (tranChuong !== null) ungVien.push(_thu_hang_canh_gioi(tranChuong));
    return CANH_GIOI_GOC[Math.min(...ungVien)];
  }

  // Món có cảnh giới tối thiểu vượt trần hiệu dụng thì KHÔNG bày bán.
  function _hop_canh_gioi(mon, state) {
    return _thu_hang_canh_gioi(mon && mon.canh_gioi_can) <=
      CANH_GIOI_GOC.indexOf(_tran_canh_gioi_hieu_dung(state));
  }

  const TL_VIEC = {
    da_toa: { ten: "Đả tọa", ngay: 1 },
    san: { ten: "Săn yêu thú", ngay: 3 },
    luyen_dan: { ten: "Luyện đan", ngay: 1 },
    cho: { ten: "Đi phường thị", ngay: 0 },
    uong_dan: { ten: "Uống đan", ngay: 0 },
  };

  // 10 tu vi/ngày là mức của LINH CĂN KHỞI ĐẦU (Ngũ Hành Tạp Linh Căn, ×0,6).
  // Linh căn tốt hơn nhân lên theo tỉ lệ cũ, nên đây là mốc chuẩn: 33.500 tu vi
  // của Luyện Khí 1→6 ÷ 10 = 3.350 ngày (~9,3 năm) — một phần tư thọ nguyên.
  const TL_TU_VI_DA_TOA = 10;
  // Mốc tu vi của từng tầng (chỉ số = tầng hiện tại - 1). Tầng 6 trở đi giữ
  // nhịp ×1,35 cũ để chương sau không phải sửa lại bảng.
  const TL_TU_VI_CAN = [2800, 4200, 6200, 8800, 11500];

  const TL_YEU_THU = [
    // --- Thường: vào được ngay từ Luyện Khí tầng 1 ---
    { ma: "son_tru", ten: "Sơn Trư", hang: "thuong", bac: 1, vat: "Nanh sói", so_vat: 1,
      tu_vi: 70, nguy_hiem: 25, he: "tho", sinh_luc: 22, tan_cong: 4, phong_thu: 2, toc_do: 8 },
    { ma: "thanh_xa", ten: "Thanh Xà", hang: "thuong", bac: 1, vat: "Mật xà", so_vat: 1,
      tu_vi: 70, nguy_hiem: 30, he: "doc", sinh_luc: 32, tan_cong: 3, phong_thu: 1, toc_do: 12 },
    { ma: "bach_tho", ten: "Bạch Thố Tinh", hang: "thuong", bac: 1, vat: "Linh thảo", so_vat: 2,
      tu_vi: 60, nguy_hiem: 15, he: "moc", sinh_luc: 30, tan_cong: 2, phong_thu: 2, toc_do: 14 },
    { ma: "da_lang", ten: "Dã Lang", hang: "thuong", bac: 2, vat: "Nanh sói", so_vat: 2,
      tu_vi: 80, nguy_hiem: 35, he: "phong", sinh_luc: 42, tan_cong: 4, phong_thu: 3, toc_do: 13 },
    { ma: "hac_thu", ten: "Hắc Thử", hang: "thuong", bac: 1, vat: "Nanh sói", so_vat: 1,
      tu_vi: 60, nguy_hiem: 20, he: "doc", sinh_luc: 22, tan_cong: 4, phong_thu: 1, toc_do: 15 },
    // --- Tinh anh: gặp được từ tầng 1, nhưng chỉ nên đánh khi đã khá. ---
    { ma: "hac_lang", ten: "Hắc Lang Tinh Anh", hang: "tinh_anh", bac: 3, vat: "Nanh sói", so_vat: 3,
      tu_vi: 130, nguy_hiem: 40, he: "phong", sinh_luc: 64, tan_cong: 10, phong_thu: 4, toc_do: 15,
      vo_ky: ["luu_van_chuong"], trong_so: 80 },
    { ma: "thiet_giap", ten: "Thiết Giáp Thử", hang: "tinh_anh", bac: 3, vat: "Mật xà", so_vat: 2,
      tu_vi: 130, nguy_hiem: 40, he: "kim", sinh_luc: 74, tan_cong: 11, phong_thu: 9, toc_do: 10,
      vo_ky: ["pha_son_quyen"], trong_so: 80 },
    { ma: "xich_vien", ten: "Xích Viên Tinh Anh", hang: "tinh_anh", bac: 4, vat: "Linh thảo", so_vat: 4,
      tu_vi: 150, nguy_hiem: 45, he: "hoa", sinh_luc: 88, tan_cong: 11, phong_thu: 5, toc_do: 14,
      phap_thuat: ["hoa_cau_thuat"], trong_so: 68 },
    // --- Yêu vương: thưởng lớn, đánh rất khó. Chỉ thắng được khi đã tầng 5-6
    //     hoặc có pháp bảo tốt / dùng Tuyết Cơ - Kiếm Linh. ---
    { ma: "bach_lang_vuong", ten: "Bạch Lang Yêu Vương", hang: "yeu_vuong", bac: 5,
      vat: "Nanh sói", so_vat: 6, tu_vi: 475, nguy_hiem: 55,
      he: "phong", sinh_luc: 110, tan_cong: 13, phong_thu: 8, toc_do: 17, bao_kich: 90,
      vo_ky: ["luu_van_chuong", "pha_son_quyen"], trong_so: 240 },
    { ma: "hac_xa_vuong", ten: "Hắc Xà Yêu Vương", hang: "yeu_vuong", bac: 6,
      vat: "Mật xà", so_vat: 5, tu_vi: 525, nguy_hiem: 60,
      he: "doc", sinh_luc: 120, tan_cong: 14, phong_thu: 9, toc_do: 16, bao_kich: 100,
      vo_ky: ["that_huyen_quyen"], phap_thuat: ["bang_cham_thuat"], trong_so: 240 },
    // --- Quái bậc 7–13 ---
    { ma: "huyet_ho_vuong", ten: "Huyết Hổ Vương", hang: "yeu_vuong", bac: 7, vat: "Nanh sói", so_vat: 7,
      tu_vi: 680, nguy_hiem: 68, he: "hoa", sinh_luc: 126, tan_cong: 17, phong_thu: 9, toc_do: 17, bao_kich: 100,
      vo_ky: ["pha_son_quyen"], phap_thuat: ["hoa_cau_thuat"], trong_so: 6 },
    { ma: "liet_diem_su", ten: "Liệt Diễm Sư", hang: "tinh_anh", bac: 8, vat: "Nanh sói", so_vat: 5,
      tu_vi: 320, nguy_hiem: 70, he: "hoa", sinh_luc: 142, tan_cong: 18, phong_thu: 10, toc_do: 16, bao_kich: 90,
      phap_thuat: ["hoa_cau_thuat"], trong_so: 5 },
    { ma: "loi_ung_vuong", ten: "Lôi Ưng Vương", hang: "yeu_vuong", bac: 9, vat: "Linh thảo", so_vat: 8,
      tu_vi: 900, nguy_hiem: 75, he: "loi", sinh_luc: 150, tan_cong: 21, phong_thu: 10, toc_do: 22, bao_kich: 110,
      vo_ky: ["luu_van_chuong"], phap_thuat: ["loi_dien_thuat"], trong_so: 4 },
    { ma: "huyen_bang_giao", ten: "Huyền Băng Giao", hang: "tinh_anh", bac: 10, vat: "Mật xà", so_vat: 6,
      tu_vi: 420, nguy_hiem: 78, he: "bang", sinh_luc: 185, tan_cong: 22, phong_thu: 13, toc_do: 18, bao_kich: 100,
      phap_thuat: ["bang_cham_thuat"], trong_so: 4 },
    { ma: "kim_cuong_vien_vuong", ten: "Kim Cương Viên Vương", hang: "yeu_vuong", bac: 11, vat: "Linh thảo", so_vat: 9,
      tu_vi: 1150, nguy_hiem: 82, he: "kim", sinh_luc: 230, tan_cong: 25, phong_thu: 18, toc_do: 16, bao_kich: 110,
      vo_ky: ["pha_son_quyen"], phap_thuat: ["tho_giap_thuat"], trong_so: 3 },
    { ma: "u_minh_bao", ten: "U Minh Báo", hang: "tinh_anh", bac: 12, vat: "Nanh sói", so_vat: 7,
      tu_vi: 540, nguy_hiem: 86, he: "doc", sinh_luc: 250, tan_cong: 27, phong_thu: 16, toc_do: 24, bao_kich: 120,
      vo_ky: ["luu_van_chuong"], trong_so: 3 },
    { ma: "cuu_vi_yeu_ho", ten: "Cửu Vĩ Yêu Hồ", hang: "yeu_vuong", bac: 13, vat: "Linh thảo", so_vat: 12,
      tu_vi: 1500, nguy_hiem: 92, he: "hoa", sinh_luc: 290, tan_cong: 30, phong_thu: 19, toc_do: 23, bao_kich: 130,
      phap_thuat: ["hoa_cau_thuat", "hoi_xuan_thuat"], trong_so: 2 },
  ];

  // Tà tu phong toả Thái Nam Cốc (chương 2, ngày cuối). Không nằm trong vòng săn
  // thường — hắn có chỉ số đầy đủ như người chơi, nên trận được tính bằng cách so
  // từng chỉ số chứ không chỉ so bậc cảnh giới.
  const TL_TA_TU = {
    ma: "ta_tu_tang5", ten: "Tà tu áo xám", hang: "ta_tu", bac: 5,
    he: "kim", sinh_luc: 98, tan_cong: 6, phong_thu: 6, toc_do: 12,
    bao_kich: 70, chi_mang: 3, xuyen_giap: 10,
    vat: "Phù lục chưa dùng", so_vat: 1, tu_vi: 400,
  };

  // Tên cầm đầu toán tà tu ở khe núi (c2_p10), Luyện Khí tầng 8.
  // Số đo 200 trận/ô với Phá Giáp Đao + Giáp da thú, không dùng bùa/đan:
  //   tầng 6 + vũ khí thượng + giáp thượng → 79%
  //   tầng 6 + vũ khí thượng + giáp hạ     → 18%
  //   tầng 5 + vũ khí cực phẩm + giáp hạ   → 85%
  const TL_TA_TU_TANG8 = {
    ma: "ta_tu_tang8", ten: "Tà tu cầm đầu", hang: "ta_tu", bac: 8,
    he: "kim", sinh_luc: 165, tan_cong: 25, phong_thu: 16, toc_do: 18,
    bao_kich: 90, chi_mang: 3, xuyen_giap: 15,
    bua_sat_thuong: 25,
    linh_luc: 18, the_luc: 25, dan_hoi_mau: 50, so_dan: 2,
    vo_ky: ["that_huyen_quyen"], phap_thuat: [],
    vat: "Túi trữ vật", so_vat: 1, tu_vi: 600, thuong_linh_thach: 5,
  };

  // Hàn Lập ở trận cuối chương 2. Canon: lúc này hắn Luyện Khí tầng 9, nhưng vừa
  // đánh nhau với tà tu nên đã kiệt — đó là lý do người chơi tầng 6 hạ được hắn.
  // Hắn KHÔNG BAO GIỜ bị giết: cả bốn lối kết đều là hắn rút lui, chỉ khác cách rút.
  // `thuong_linh_thach: 0` vì hắn chạy cùng túi đồ — không lục túi được.
  //
  // HAI BỘ SỐ, không phải một: hai nhánh là hai dòng thời gian riêng (luật A), nên
  // Hàn Lập gặp ở mỗi nhánh là một lần gặp khác — hắn đã kiệt khác nhau, và người
  // chơi đối đầu hắn với thực lực khác nhau. Dùng chung một bộ thì nhánh P thắng
  // 100% trong khi nhánh D chỉ 58%: P mạnh hơn D ở CẢ BỐN chỉ số, nên không có bộ
  // số chung nào cho ra hai tỉ lệ mong muốn.
  //
  // Số đo 3000 trận/ô, mục tiêu D 60% / P 70%:
  //   han_lap_d: D tầng 6 + Huyền Thiết Đao → 58%
  //   han_lap_p: P tầng 6 + Huyền Thiết Đao → 70%
  // Tay không vẫn thua gần chắc (0% / 2%) — giữ ý "phải chuẩn bị mới thắng".
  const TL_HAN_LAP_D = {
    ma: "han_lap_d", ten: "Hàn Lập", hang: "nguoi", bac: 9,
    he: "", sinh_luc: 44, tan_cong: 16, phong_thu: 16, toc_do: 14,
    bao_kich: 45, chi_mang: 2, xuyen_giap: 8,
    vat: "Túi vải", so_vat: 1, tu_vi: 200, thuong_linh_thach: 0,
  };

  // Nhánh P: hắn đã hồi được nhiều hơn, nhưng bạo kích thấp — P có Thất Huyền quyền
  // nên đỡ đòn tốt hơn, muốn hạ được phải đánh bền chứ không ăn may.
  const TL_HAN_LAP_P = {
    ma: "han_lap_p", ten: "Hàn Lập", hang: "nguoi", bac: 9,
    he: "", sinh_luc: 50, tan_cong: 20, phong_thu: 16, toc_do: 14,
    bao_kich: 10, chi_mang: 2, xuyen_giap: 8,
    vat: "Túi vải", so_vat: 1, tu_vi: 200, thuong_linh_thach: 0,
  };

  // Mọi đối thủ của `tran_dau` phải nằm đây — trước kia chỉ so với một hằng số
  // nên thêm đối thủ thứ hai là lỗi "Không tìm thấy đối thủ".
  const TL_DOI_THU = {
    [TL_TA_TU.ma]: TL_TA_TU,
    [TL_TA_TU_TANG8.ma]: TL_TA_TU_TANG8,
    [TL_HAN_LAP_D.ma]: TL_HAN_LAP_D,
    [TL_HAN_LAP_P.ma]: TL_HAN_LAP_P,
  };

  // Thua là mất: không còn cộng tu vi an ủi, chỉ mất sinh lực (xem tl_danh).
  const TL_TU_VI_THUA = 0;

  const TL_GAP = { thuong: 62, tinh_anh: 30, yeu_vuong: 8 };
  // Người dùng chốt: bỏ ngưỡng — tầng nào cũng có cơ hội gặp tinh anh/yêu vương.
  // Ngưỡng cảnh giới để GẶP mỗi hạng thú — CỐ Ý để 0 (người dùng chốt 2026-11-28):
  // tầng nào cũng có cơ duyên gặp yêu vương, nhưng tỉ lệ thắng phải rất thấp.
  // Đừng dựng lại ngưỡng để "chữa" chuyện thắng dễ — gốc nằm ở bảng máu bên dưới.
  const TL_NGUONG = { thuong: 0, tinh_anh: 0, yeu_vuong: 0 };
  // (trần cảnh giới theo chương nằm ở TRAN_CANH_GIOI phía trên)

  // ---------------------------------------------------------------- chiến đấu
  //
  // 5 hệ chính khắc vòng tròn: kim → mộc → thổ → thủy → hỏa → kim.
  // 4 hệ phụ không khắc ai nhưng xuyên kháng (kháng địch chỉ còn nửa).
  const KHAC_CHE = { kim: "moc", moc: "tho", tho: "thuy", thuy: "hoa", hoa: "kim" };
  const HE_PHU = ["loi", "phong", "bang", "doc"];
  // Mã hệ trong dữ liệu là tiếng Việt không dấu; hiện ra phải có dấu mới đọc được.
  const TL_NHAN_HE = { kim: "kim", moc: "mộc", thuy: "thủy", hoa: "hỏa", tho: "thổ",
    loi: "lôi", phong: "phong", bang: "băng", doc: "độc" };
  function _ten_he(ma) { return TL_NHAN_HE[ma] || ma; }

  const TL_SAT_THUONG_K = 4;
  // Máu chiến đấu TÁCH KHỎI sinh lực. Gộp hai thứ làm một thì trận nào cũng chỉ
  // hai đòn là xong — mọi tỉ lệ thắng nhảy 0% hoặc 100%.
  const TL_MAU_HE_SO = 6;
  const TL_SINH_LUC_SAU_TRAN = 5;
  const TL_SO_HIEP_TOI_DA = 30;

  // Người bạn đồng hành ra tay. Mỗi chương 2 lần, giết chắc một con.
  // môn phái → Tuyết Cơ (chương 2 viết hai nhánh riêng).
  const TL_BUFF_MOI_CHUONG = 2;
  const _TL_BUFF_TEN = { kiem_linh: "Kiếm Linh", tuyet_co: "Tuyết Cơ" };

  // ---------------------------------------------------------------- kỹ năng
  // Ba nhóm tách hẳn: công pháp (tu luyện), võ kỹ (cận chiến), pháp thuật.
  // Mỗi món có phẩm giai cố định + mức thành thục nâng bằng linh thạch.
  const TL_PHAM_GIAI = [
    { ma: "hoang", ten: "Hoàng", he_so_gia: 1,
      linh_luc: 1, the_luc: 1, sinh_luc: 0, tu_vi_pct: 2 },
    { ma: "huyen", ten: "Huyền", he_so_gia: 10,
      linh_luc: 3, the_luc: 3, sinh_luc: 1, tu_vi_pct: 5 },
    { ma: "dia", ten: "Địa", he_so_gia: 5000,
      linh_luc: 7, the_luc: 7, sinh_luc: 3, tu_vi_pct: 10 },
    { ma: "thien", ten: "Thiên", he_so_gia: 5000000,
      linh_luc: 12, the_luc: 12, sinh_luc: 6, tu_vi_pct: 20 },
  ];
  const TL_THANH_THUC = [
    { ma: "so", ten: "Sơ", he_so_nang: 0.5 },
    { ma: "tieu", ten: "Tiểu", he_so_nang: 1.0 },
    { ma: "dai", ten: "Đại", he_so_nang: 2.0 },
    { ma: "vien_man", ten: "Viên mãn", he_so_nang: null },
  ];

  const TL_CONG_PHAP = [
    { ma: "ho_hap_phap", ten: "Hô hấp pháp", pham: "hoang", canh_gioi: "Luyện Khí",
      ban: true, nguon: "phuong_thi",
      hieu_ung: { linh_luc: 1, the_luc: 1, tu_vi_pct: 2 },
      mo_ta: "Pháp môn hít thở cơ bản, dẫn linh khí vào đan điền." },
    { ma: "thanh_tam_quyet", ten: "Thanh Tâm Quyết", pham: "hoang", canh_gioi: "Luyện Khí",
      ban: true, nguon: "phuong_thi",
      hieu_ung: { than_niem: 1, linh_luc: 1, tu_vi_pct: 2 },
      mo_ta: "Giữ tâm trí thanh tịnh, tăng thần niệm và linh lực." },
    { ma: "tu_linh_quyet", ten: "Tụ Linh Quyết", pham: "hoang", canh_gioi: "Luyện Khí",
      ban: true, nguon: "phuong_thi",
      hieu_ung: { linh_luc: 2, tu_vi_pct: 2 },
      mo_ta: "Dồn linh khí vào đan điền, thiên về linh lực." },
    { ma: "huyen_thuy_quyet", ten: "Huyền Thủy Quyết", pham: "huyen", canh_gioi: "Luyện Khí",
      ban: true, nguon: "phuong_thi",
      hieu_ung: { linh_luc: 3, the_luc: 3, sinh_luc: 1, tu_vi_pct: 5 },
      mo_ta: "Mượn hơi nước trời đất nuôi kinh mạch, cân bằng âm dương." },
    { ma: "thai_hu_chan_kinh", ten: "Thái Hư Chân Kinh", pham: "dia", canh_gioi: "Luyện Khí",
      ban: false, nguon: "bi_canh",
      hieu_ung: { linh_luc: 7, the_luc: 7, sinh_luc: 3, tu_vi_pct: 10 },
      mo_ta: "Chân kinh cổ, chỉ lưu truyền trong bí cảnh hoặc trấn tông chi bảo." },
    { ma: "hop_hoan_ho_hap_phap", ten: "Hợp Hoan hô hấp pháp", pham: "thien", canh_gioi: "Luyện Khí",
      ban: false, nguon: "tuyet_co",
      hieu_ung: { linh_luc: 12, the_luc: 12, sinh_luc: 6, tu_vi_pct: 20 },
      mo_ta: "Bí pháp Hợp Hoan Tông do Tuyết Cơ truyền, không bán ở phường thị." },
  ];

  const TL_VO_KY = [
    { ma: "that_huyen_quyen", ten: "Thất Huyền quyền", pham: "hoang", canh_gioi: "Luyện Khí",
      ban: true, nguon: "chuong_1",
      sat_thuong: [1.2, 1.4, 1.6, 1.8], the_luc: [5, 6, 7, 8], linh_luc: 0,
      mo_ta: "Bài quyền nhập môn của Thất Huyền Môn, đòn nặng." },
    { ma: "luu_van_chuong", ten: "Lưu Vân Chưởng", pham: "hoang", canh_gioi: "Luyện Khí",
      ban: true, nguon: "phuong_thi",
      sat_thuong: [1.1, 1.2, 1.3, 1.4], the_luc: [3, 4, 5, 6], linh_luc: 0,
      mo_ta: "Chưởng pháp nhẹ và nhanh, tốn ít thể lực." },
    { ma: "pha_son_quyen", ten: "Phá Sơn Quyền", pham: "hoang", canh_gioi: "Luyện Khí",
      ban: true, nguon: "phuong_thi",
      sat_thuong: [1.3, 1.5, 1.7, 1.9], the_luc: [7, 9, 11, 13], linh_luc: 0,
      mo_ta: "Quyền nặng phá đá, sát thương cao nhưng tốn thể lực." },
  ];

  const TL_PHAP_THUAT = [
    { ma: "hoa_cau_thuat", ten: "Hỏa Cầu Thuật", pham: "hoang", canh_gioi: "Luyện Khí",
      he: "hoa", ban: true, nguon: "phuong_thi", linh_luc: 3,
      sat_thuong: [1.2, 1.3, 1.4, 1.5],
      mo_ta: "Ném cầu lửa vào địch, sát thương hệ hỏa." },
    { ma: "bang_cham_thuat", ten: "Băng Châm Thuật", pham: "hoang", canh_gioi: "Luyện Khí",
      he: "bang", ban: true, nguon: "phuong_thi", linh_luc: 3,
      sat_thuong: [1.0, 1.1, 1.2, 1.3], lam_cham: 1,
      mo_ta: "Băng châm làm chậm địch 1 hiệp." },
    { ma: "loi_dien_thuat", ten: "Lôi Điện Thuật", pham: "huyen", canh_gioi: "Luyện Khí",
      he: "loi", ban: true, nguon: "phuong_thi", linh_luc: 5,
      sat_thuong: [1.6, 1.8, 2.0, 2.2],
      mo_ta: "Sấm sét đánh thẳng, sát thương cao." },
    { ma: "tho_giap_thuat", ten: "Thổ Giáp Thuật", pham: "hoang", canh_gioi: "Luyện Khí",
      he: "tho", ban: true, nguon: "phuong_thi", linh_luc: 2,
      phong_thu_pct: [30, 35, 40, 45], so_hiep: 1,
      mo_ta: "Dựng giáp đá, tăng phòng thủ 1 hiệp." },
    { ma: "hoi_xuan_thuat", ten: "Hồi Xuân Thuật", pham: "hoang", canh_gioi: "Luyện Khí",
      he: "moc", ban: true, nguon: "phuong_thi", linh_luc: 4,
      hoi_mau_pct: [20, 25, 30, 35],
      mo_ta: "Hồi sinh lực bằng linh khí hệ mộc." },
  ];

  function _pham_giai(ma) {
    return TL_PHAM_GIAI.find((x) => x.ma === ma) || TL_PHAM_GIAI[0];
  }
  function _thanh_thuc(ma) {
    return TL_THANH_THUC.find((x) => x.ma === ma) || TL_THANH_THUC[0];
  }
  function _chi_so_cap(ma) {
    return Math.max(0, TL_THANH_THUC.findIndex((x) => x.ma === ma));
  }
  function _gia_hoc(pham) {
    return 10 * _pham_giai(pham).he_so_gia;
  }
  function _gia_nang(pham, cap) {
    const tt = _thanh_thuc(cap);
    if (tt.he_so_nang === null) return null;
    return Math.round(_gia_hoc(pham) * tt.he_so_nang);
  }
  function _ds_ky_nang(loai) {
    if (loai === "cong_phap") return TL_CONG_PHAP;
    if (loai === "vo_ky") return TL_VO_KY;
    if (loai === "phap_thuat") return TL_PHAP_THUAT;
    return [];
  }
  function _ky_nang_theo_ma(loai, ma) {
    return _ds_ky_nang(loai).find((x) => x.ma === ma) || null;
  }
  function _ma_theo_ten(ten) {
    const t = String(ten || "").trim();
    if (t === "Thất Huyền quyền nhập môn") return { loai: "vo_ky", ma: "that_huyen_quyen" };
    for (const [loai, ds] of [["cong_phap", TL_CONG_PHAP], ["vo_ky", TL_VO_KY],
      ["phap_thuat", TL_PHAP_THUAT]]) {
      const mon = ds.find((x) => x.ten === t);
      if (mon) return { loai, ma: mon.ma };
    }
    return null;
  }
  function _hoc_ky_nang(state, loai, ma) {
    const mon = _ky_nang_theo_ma(loai, ma);
    if (!mon) return { loi: "Kỹ năng không có" };
    if (!state[loai] || typeof state[loai] !== "object") state[loai] = {};
    if (state[loai][ma]) return { loi: `Đã học ${mon.ten}` };
    if (_thu_hang_canh_gioi(mon.canh_gioi) > _thu_hang_canh_gioi(state.canh_gioi)) {
      return { loi: `${mon.ten} cần ${mon.canh_gioi} mới học được` };
    }
    state[loai][ma] = "so";
    if (!state.ky_nang.includes(mon.ten)) state.ky_nang.push(mon.ten);
    return { ok: true, thong_bao: [`Học được ${mon.ten} (${_pham_giai(mon.pham).ten} giai, Sơ cấp)`] };
  }
  function _dam_bao_ky_nang(state) {
    for (const loai of ["cong_phap", "vo_ky", "phap_thuat"]) {
      if (!state[loai] || typeof state[loai] !== "object") state[loai] = {};
    }
    for (const ten of state.ky_nang || []) {
      const m = _ma_theo_ten(ten);
      if (m && !state[m.loai][m.ma]) state[m.loai][m.ma] = "so";
    }
  }

  function _dam_bao_chi_so(state) {
  if (state.canh_gioi && CANH_GIOI_CU[state.canh_gioi]) state.canh_gioi = CANH_GIOI_CU[state.canh_gioi];
    if (!state.chi_so || typeof state.chi_so !== "object") state.chi_so = {};
    if (!state.chi_so.the_luc || typeof state.chi_so.the_luc !== "object") {
      const ll = state.chi_so.linh_luc || { hien: 10, max: 10 };
      state.chi_so.the_luc = { hien: ll.hien, max: ll.max };
  }
  if (state.chi_so.linh_luc) {
    state.chi_so.linh_luc.hien = Math.max(0, Math.min(state.chi_so.linh_luc.max, state.chi_so.linh_luc.hien));
  }
  if (state.chi_so.the_luc) {
    state.chi_so.the_luc.hien = Math.max(0, Math.min(state.chi_so.the_luc.max, state.chi_so.the_luc.hien));
  }
  _dam_bao_linh_can(state);
 
  }

  function _mo_ta_cong_phap(mon) {
    const u = mon.hieu_ung || {};
    const phan = [];
    if (u.linh_luc) phan.push(`+${u.linh_luc} linh lực max`);
    if (u.the_luc) phan.push(`+${u.the_luc} thể lực max`);
    if (u.sinh_luc) phan.push(`+${u.sinh_luc} sinh lực max`);
    if (u.than_niem) phan.push(`+${u.than_niem} thần niệm`);
    if (u.tu_vi_pct) phan.push(`+${u.tu_vi_pct}% tu vi khi đả tọa`);
    return phan.join(", ");
  }
  function _mo_ta_vo_ky(mon) {
    return (mon.sat_thuong || []).map((st, i) =>
      `${_thanh_thuc(TL_THANH_THUC[i].ma).ten}: ×${st}, ${mon.the_luc[i]} thể lực`
    ).join("; ");
  }
  function _mo_ta_phap_thuat(mon) {
    const phan = [];
    if (mon.sat_thuong) phan.push("Sát thương: " + mon.sat_thuong.map((x, i) =>
      `${_thanh_thuc(TL_THANH_THUC[i].ma).ten} ×${x}`).join(" / "));
    if (mon.phong_thu_pct) phan.push("Phòng thủ: " + mon.phong_thu_pct.map((x, i) =>
      `${_thanh_thuc(TL_THANH_THUC[i].ma).ten} +${x}%`).join(" / "));
    if (mon.hoi_mau_pct) phan.push("Hồi máu: " + mon.hoi_mau_pct.map((x, i) =>
      `${_thanh_thuc(TL_THANH_THUC[i].ma).ten} ${x}%`).join(" / "));
    if (mon.lam_cham) phan.push(`Làm chậm ${mon.lam_cham} hiệp`);
    return phan.join("; ");
  }
  function _thong_tin_ky_nang(state, loai, mon) {
    const cap = state[loai][mon.ma];
    const idx = _chi_so_cap(cap);
    const next = TL_THANH_THUC[idx + 1] || null;
    const gia = next ? _gia_nang(mon.pham, cap) : null;
    const mo_ta = loai === "cong_phap" ? _mo_ta_cong_phap(mon)
      : loai === "vo_ky" ? _mo_ta_vo_ky(mon) : _mo_ta_phap_thuat(mon);
    return {
      loai, ma: mon.ma, ten: mon.ten, pham: mon.pham,
      pham_ten: _pham_giai(mon.pham).ten,
      cap, cap_ten: _thanh_thuc(cap).ten,
      mo_ta: mon.mo_ta || "", chi_tiet: mo_ta,
      gia_nang: gia, co_the_nang: !!next && _so_tien(state, "linh_thach") >= gia,
      ly_do_khoa: next ? (gia > _so_tien(state, "linh_thach")
        ? `Cần ${gia} linh thạch` : "") : "Đã Viên mãn",
      linh_luc: mon.linh_luc || 0,
      the_luc: loai === "vo_ky" ? mon.the_luc[idx] : 0,
      he: mon.he || "",
      sat_thuong: mon.sat_thuong ? mon.sat_thuong[idx] : 0,
      hoi_mau_pct: mon.hoi_mau_pct ? mon.hoi_mau_pct[idx] : 0,
      phong_thu_pct: mon.phong_thu_pct ? mon.phong_thu_pct[idx] : 0,
      lam_cham: mon.lam_cham || 0,
    };
  }
  function tl_ky_nang_cua(state) {
    _dam_bao_ky_nang(state);
    const ra = { cong_phap: [], vo_ky: [], phap_thuat: [] };
    for (const loai of ["cong_phap", "vo_ky", "phap_thuat"]) {
      for (const ma of Object.keys(state[loai])) {
        const mon = _ky_nang_theo_ma(loai, ma);
        if (mon) ra[loai].push(_thong_tin_ky_nang(state, loai, mon));
      }
    }
    return ra;
  }
  function tl_nang_cap(state, loai, ma) {
    const mon = _ky_nang_theo_ma(loai, ma);
    if (!mon) return { loi: "Kỹ năng không có" };
    if (!state[loai] || !state[loai][ma]) return { loi: `Chưa học ${mon.ten}` };
    const cap = state[loai][ma];
    const idx = _chi_so_cap(cap);
    const next = TL_THANH_THUC[idx + 1];
    if (!next) return { loi: `${mon.ten} đã Viên mãn` };
    const gia = _gia_nang(mon.pham, cap);
    if (_so_tien(state, "linh_thach") < gia) {
      return { loi: `Cần ${gia} linh thạch, đang có ${_so_tien(state, "linh_thach")}` };
    }
    _tru_tien(state, "linh_thach", gia);
    state[loai][ma] = next.ma;
    _ghi_nhat_ky(state, `nâng ${mon.ten} lên ${next.ten} (-${gia} linh thạch)`);
    return { ok: true, thong_bao: [`${mon.ten}: ${next.ten} (-${gia} linh thạch)`],
      chi_so: _tl_chi_so(state) };
  }
  // Khoái Lạc Oa tự mở khi người chơi tới Chương 2 — không phụ thuộc cờ thắng boss.
  function tl_phan_thuong_an(state) {
    const chuong = parseInt(state.chuong, 10) || 1;
    const mo = chuong >= 2;
    return {
      chuong: 2,
      ten: "Khoái Lạc Oa",
      trang_thai: mo ? "mo" : "khoa",
      mo,
      noi_dung: "",
    };
  }

  function _hoi_tai_nguyen(state, phan_tram) {
    _dam_bao_chi_so(state);
    const eff = _cs_hieu_dung(state);
    const tb = [];
    for (const [khoa, ten] of [["linh_luc", "Linh lực"], ["the_luc", "Thể lực"]]) {
      const o = state.chi_so[khoa];
      if (!o) continue;
      const max = Math.max(o.max, (eff[khoa] || {}).max || 0);
      const cu = o.hien;
      o.hien = Math.min(max, o.hien + Math.max(1, Math.round(max * phan_tram / 100)));
      if (o.hien !== cu) tb.push(`${ten} +${o.hien - cu}`);
    }
    return tb;
  }



  const TL_PHAM_CHAT = [
    { ma: "ha", ten: "Hạ phẩm", he_so: 0.6, ti_le: 50 },
    { ma: "trung", ten: "Trung phẩm", he_so: 1.0, ti_le: 30 },
    { ma: "thuong", ten: "Thượng phẩm", he_so: 1.4, ti_le: 15 },
    { ma: "cuc", ten: "Cực phẩm", he_so: 1.9, ti_le: 5 },
  ];
  const TL_PHAM_CHAT_MAC = "trung";

  function _pc(ma) {
    return TL_PHAM_CHAT.find((x) => x.ma === ma) ||
      TL_PHAM_CHAT.find((x) => x.ma === TL_PHAM_CHAT_MAC);
  }
  function _pc_ten(ma) { return _pc(ma).ten; }

  // Phẩm để mua: phẩm người chơi ghi, hoặc phẩm RẺ NHẤT chợ đang bày. Mặc định
  // "trung" thì ở chương 2 (chỉ bán hạ phẩm) bấm mua món đang thấy lại bị từ chối.
  function _pc_mua(ma, cho_phep) {
    if (ma) return _pc(ma).ma;
    return cho_phep.length ? cho_phep[0] : TL_PHAM_CHAT_MAC;
  }

  // Chỉ số nào nhân theo phẩm, tuỳ loại vật phẩm: pháp bảo dùng chỉ số chiến
  // đấu, đan và phù lục dùng hiệu ứng tiêu hao.
  const _CS_PHAP_BAO = ["tan_cong", "phong_thu", "bao_kich", "chi_mang", "xuyen_giap", "toc_do"];
  const _CS_TIEU_HAO = ["tu_vi", "sinh_luc", "sat_thuong"];

  function _nhan_chi_so(goc, pham_chat, ds_khoa) {
    const hs = _pc(pham_chat).he_so;
    const ra = Object.assign({}, goc);
    const idx = TL_PHAM_CHAT.findIndex((x) => x.ma === _pc(pham_chat).ma);
    for (const k of ds_khoa) {
      if (k === "tu_vi" && goc.tu_vi_pham) {
        ra.tu_vi = goc.tu_vi_pham[Math.max(0, Math.min(goc.tu_vi_pham.length - 1, idx))];
        continue;
      }
      if (goc[k]) ra[k] = Math.max(1, Math.round(goc[k] * hs));
    }
    return ra;
  }

  function _dan_theo_ten_va_pham(ten, pham_chat) {
    const ct = TL_CONG_THUC.find((c) => c.ten === ten);
    if (!ct) return null;
    const ra = _nhan_chi_so(ct, pham_chat, _CS_TIEU_HAO);
    ra.pham_chat = _pc(pham_chat).ma;
    ra.pham_chat_ten = _pc_ten(pham_chat);
    return ra;
  }

  function _phu_theo_ten_va_pham(ten, pham_chat) {
    const phu = TL_PHU_LUC.find((x) => x.ten === ten);
    if (!phu) return null;
    const ra = _nhan_chi_so(phu, pham_chat, _CS_TIEU_HAO);
    ra.pham_chat = _pc(pham_chat).ma;
    ra.pham_chat_ten = _pc_ten(pham_chat);
    return ra;
  }

  // Chỉ số THẬT theo phẩm chất: bảng gốc × hệ số.
  function _chi_so_vat(ten, pham_chat) {
    const pb = TL_PHAP_BAO.find((x) => x.ten === ten);
    if (!pb) return null;
    const ra = _nhan_chi_so(pb, pham_chat, _CS_PHAP_BAO);
    ra.pham_chat = _pc(pham_chat).ma;
    ra.pham_chat_ten = _pc_ten(pham_chat);
    return ra;
  }

  const _HS_GIAP = {
    ha: { sinh_luc: 1.0, phong_thu: 1.0 },
    trung: { sinh_luc: 18 / 14, phong_thu: 4 / 3 },
    thuong: { sinh_luc: 22 / 14, phong_thu: 5 / 3 },
    cuc: { sinh_luc: 28 / 14, phong_thu: 6 / 3 },
  };
  function _chi_so_giap(ten, pham_chat) {
    const g = TL_GIAP.find((x) => x.ten === ten);
    if (!g) return null;
    const hs = _HS_GIAP[_pc(pham_chat).ma] || _HS_GIAP.ha;
    const ra = Object.assign({}, g);
    for (const k of ["sinh_luc", "phong_thu", "toc_do"]) {
      if (g[k]) ra[k] = Math.max(1, Math.round(g[k] * (hs[k] || 1.0)));
    }
    ra.pham_chat = _pc(pham_chat).ma;
    ra.pham_chat_ten = _pc_ten(pham_chat);
    return ra;
  }

  // Tỉ lệ RƠI ĐỒ khi thắng, theo hạng thú. Trước đây yêu vương luôn rơi đúng một
  // món, nên farm 2 con ra 2 cái y hệt — người chơi báo đúng.
  // Đồ rơi phải HIẾM: chương 2 cần 600–800 trận mới đủ bộ đồ, không thì chợ và
  // săn đều mất giá trị.
  const TL_TI_LE_ROI = {
    thuong: { do: 0.8, chi_so: 0 },
    tinh_anh: { do: 2.5, chi_so: 0 },
    yeu_vuong: { do: 9, chi_so: 0 },
  };
  // Phẩm chất đồ rơi theo hạng thú (tổng 100 mỗi hạng). Thường chỉ ra hạ phẩm;
  // cực phẩm gần như chỉ có ở yêu vương (9% × 8% ≈ 0,7% mỗi trận).
  const TL_PHAM_ROI_THEO_HANG = {
    thuong: [{ ma: "ha", ti_le: 100 }],
    tinh_anh: [{ ma: "ha", ti_le: 52 }, { ma: "trung", ti_le: 40 }, { ma: "thuong", ti_le: 8 }],
    yeu_vuong: [{ ma: "ha", ti_le: 25 }, { ma: "trung", ti_le: 40 },
      { ma: "thuong", ti_le: 27 }, { ma: "cuc", ti_le: 8 }],
  };
  const TL_TI_LE_PHAM_ROI = TL_PHAM_ROI_THEO_HANG.thuong;

  function _chon_theo_ti_le(ds, r) {
    let cong = 0;
    for (const x of ds) {
      cong += x.ti_le;
      if (r < cong) return x;
    }
    return ds[ds.length - 1];
  }

  function _pc_theo_hat(hat, cong_bac, hang) {
    const ds = TL_PHAM_ROI_THEO_HANG[hang] || TL_PHAM_ROI_THEO_HANG.thuong;
    const r = _ngau_nhien(hat, 4242) * 100 + (cong_bac || 0) * 2;
    let cong = 0;
    for (const x of ds) {
      cong += x.ti_le;
      if (r < cong) return x.ma;
    }
    return ds[ds.length - 1].ma;
  }

  function _gia_theo_pham(gia_goc, pham_chat) {
    return Math.max(1, Math.round(gia_goc * _pc(pham_chat).he_so));
  }

  // Cấp bậc vũ khí theo chương: chương 1 người chơi còn là phàm nhân, chương 2
  // mới chuyển sang tu tiên. Ràng buộc cốt truyện, không phải cân bằng.
  // Tên bậc đi theo cảnh giới NGƯỜI DÙNG: đồ Luyện Khí gọi là pháp khí (tầng nào
  // cũng vậy), đồ Trúc Cơ gọi là linh khí, đồ Kết Đan gọi là pháp bảo.
  const TL_BAC_VU_KHI = { 1: "Pháp khí", 2: "Pháp khí", 3: "Linh khí", 4: "Pháp bảo" };
  const TL_TRAN_VU_KHI = { 1: 1, 2: 2, 3: 3, 4: 4, 5: 4 };

  const TL_PHAP_BAO = [
    // --- Pháp khí (bậc 1): Luyện Khí tầng nào cũng dùng được ---
    { ma: "thanh_moc_kiet", ten: "Thanh Mộc Kiếm", he: "moc", gia: 8, cap: 1,
      canh_gioi_can: "Luyện Khí", tan_cong: 3, bao_kich: 30,
      mo_ta: "Kiếm gỗ tẩm linh khí — món đầu tay của kẻ mới nhập đạo." },
    { ma: "huyen_thiet_dao", ten: "Huyền Thiết Đao", he: "kim", gia: 12, cap: 1,
      canh_gioi_can: "Luyện Khí", tan_cong: 5, xuyen_giap: 15,
      mo_ta: "Đao sắt đen của thợ rèn làng, xuyên giáp 15%." },
    { ma: "thach_giap_thuong", ten: "Thạch Giáp Thuẫn", he: "tho", gia: 10, cap: 1,
      canh_gioi_can: "Luyện Khí", tan_cong: 1, phong_thu: 6, toc_do: -2,
      mo_ta: "Thuẫn đá thô, phòng thủ cao nhưng chậm." },
    // --- Pháp khí (bậc 2): vẫn là đồ Luyện Khí, mạnh hơn bậc 1 ---
    { ma: "hoa_van_phu", ten: "Hỏa Vân Chủy", he: "hoa", gia: 20, cap: 2,
      canh_gioi_can: "Luyện Khí", tan_cong: 4, chi_mang: 4, bao_kich: 40,
      mo_ta: "Chủy lửa, bạo kích mạnh." },
    { ma: "huyen_thuy_cham", ten: "Huyền Thủy Châm", he: "thuy", gia: 22, cap: 2,
      canh_gioi_can: "Luyện Khí", tan_cong: 6, toc_do: 9, mo_ta: "Châm nước, đánh trước." },
    { ma: "loi_dinh_chuy", ten: "Lôi Đình Chùy", he: "loi", gia: 30, cap: 2,
      canh_gioi_can: "Luyện Khí", tan_cong: 7, xuyen_giap: 25,
      mo_ta: "Chùy sấm, xuyên kháng hệ phụ." },
    { ma: "pha_giap_dao", ten: "Phá Giáp Đao", he: "kim", gia: 40, cap: 2,
      canh_gioi_can: "Luyện Khí", tan_cong: 22, xuyen_giap: 25, toc_do: -3,
      mo_ta: "Đao nặng chuyên bổ giáp, lực chém lớn nhưng chậm." },
    { ma: "phong_van_dai", ten: "Phong Vân Đái", he: "phong", gia: 24, cap: 2,
      canh_gioi_can: "Luyện Khí", tan_cong: 3, toc_do: 10, bao_kich: 50,
      mo_ta: "Đai gió, nhanh và hiểm." },
    { ma: "bang_tam_cham", ten: "Băng Tâm Châm", he: "bang", gia: 26, cap: 2,
      canh_gioi_can: "Luyện Khí", tan_cong: 8, chi_mang: 5, bao_kich: 30, mo_ta: "Châm băng, xuyên kháng." },
    { ma: "doc_long_chu", ten: "Độc Long Châu", he: "doc", gia: 28, cap: 2,
      canh_gioi_can: "Luyện Khí", tan_cong: 6, bao_kich: 35, mo_ta: "Châu độc, sát thương cao." },
    // --- Linh khí (bậc 3): đồ của TRÚC CƠ, Luyện Khí không dùng được ---
    { ma: "tu_dien_dao", ten: "Tử Điện Đao", he: "loi", gia: 60, cap: 3,
      canh_gioi_can: "Trúc Cơ", tan_cong: 26, xuyen_giap: 35,
      mo_ta: "Đao tím quấn điện — linh khí của Trúc Cơ kỳ." },
    { ma: "huyen_bang_kiem", ten: "Huyền Băng Kiếm", he: "bang", gia: 64, cap: 3,
      canh_gioi_can: "Trúc Cơ", tan_cong: 18, chi_mang: 6, bao_kich: 60,
      mo_ta: "Kiếm băng ngàn năm, chí mạng cao." },
    { ma: "thanh_lien_an", ten: "Thanh Liên Ấn", he: "moc", gia: 58, cap: 3,
      canh_gioi_can: "Trúc Cơ", tan_cong: 14, phong_thu: 14,
      mo_ta: "Ấn sen xanh, công thủ đều." },
    // --- Pháp bảo (bậc 4): đồ của KẾT ĐAN ---
    { ma: "kim_dan_chung", ten: "Kim Đan Chung", he: "kim", gia: 130, cap: 4,
      canh_gioi_can: "Kết Đan", tan_cong: 20, phong_thu: 14, xuyen_giap: 40,
      mo_ta: "Chuông vàng của Kết Đan lão tổ." },
  ];

  // Giáp — ô trang bị thứ hai. Giáp cộng máu và phòng thủ, không cộng tấn công.
  const TL_GIAP = [
    { ma: "giap_da_thu", ten: "Giáp da thú", gia: 10,
      canh_gioi_can: "Luyện Khí", sinh_luc: 14, phong_thu: 3,
      mo_ta: "Giáp da thú săn được, dày và bền — cộng máu, cộng phòng thủ." },
  ];

  // Phù lục dùng được một trận, tiêu hao.
  const TL_PHU_LUC = [
    { ma: "bao_viem_phu", ten: "Bạo Viêm Phù", canh_gioi_can: "Luyện Khí", he: "hoa", sat_thuong: 14, gia: 12,
      mo_ta: "Ném ra một luồng lửa: +14 sát thương hệ hỏa trong trận." },
    { ma: "loi_hoa_phu", ten: "Lôi Hỏa Phù", canh_gioi_can: "Luyện Khí", he: "loi", sat_thuong: 18, gia: 16,
      mo_ta: "Sấm lửa: +18 sát thương, xuyên kháng." },
    { ma: "kim_quang_phu", ten: "Kim Quang Phù", canh_gioi_can: "Luyện Khí", he: "kim", sat_thuong: 12, gia: 10,
      mo_ta: "Ánh kim: +12 sát thương hệ kim." },
  ];

  // Vật phẩm TRUYỆN tặng: chợ không bán, không nằm trong TL_CONG_THUC / TL_CHO_HANG,
  // nên trước đây rơi vào túi là nằm chết — mô tả ghi "dùng được" mà bấm không được.
  const TL_VAT_DUNG = [
    { ten: "Gói thuốc phòng thân", sinh_luc: 18,
      mo_ta: "Gói thuốc bắc Mạc Đại Phu đưa. Hồi 18 sinh lực." },
    // Phù nhặt trong truyện không ghi hệ — khai hệ hỏa cho khớp chuyện
    // "một luồng nóng quất ngang vai".
    { ten: "Phù lục chưa dùng", he: "hoa", sat_thuong: 14,
      mo_ta: "Tấm phù đoạt được từ kẻ định giết mình. +14 sát thương một trận." },
    { ten: "Tráo phù chưa dùng", he: "hoa", sat_thuong: 14,
      mo_ta: "Tấm phù đoạt được trong lúc hỗn chiến. +14 sát thương một trận." },
  ];

  // Media của Khoái Lạc Oa — khớp `KLO_MEDIA` trong game/engine.py.
  // Đường dẫn tính từ `docs/` (trang game dùng `../` + đường dẫn này).
  const KLO_NPC = [
    {
        "so": 1,
        "ma": "lieu_nhu_yen",
        "ten": "Liễu Như Yên",
        "anh": "assets/klo/klo_npc_lieu_nhu_yen.jpg",
        "video": "assets/klo/klo_vid_01",
        "chung_toc": "Nhân tộc (Châu Á)",
        "tinh_cach": "Dịu dàng, cầm kỳ thi họa",
        "tuoi": "18–20",
        "trang_phuc": "Trắng ngà & hồng phớt · Hán phục tay rộng kín đáo · Mảnh mai thanh thoát",
        "diem_dau": 20
    },
    {
        "so": 2,
        "ma": "hong_diep",
        "ten": "Hồng Điệp",
        "anh": "assets/klo/klo_npc_hong_diep.jpg",
        "video": "assets/klo/klo_vid_02",
        "chung_toc": "Nhân tộc (Châu Á)",
        "tinh_cach": "Sắc sảo, hay trêu ghẹo",
        "tuoi": "18–20",
        "trang_phuc": "Đỏ chu sa & vàng hổ phách · Lụa tà xẻ nhẹ · Cân đối uyển chuyển",
        "diem_dau": 10
    },
    {
        "so": 3,
        "ma": "bach_lanh_suong",
        "ten": "Bạch Lãnh Sương",
        "anh": "assets/klo/klo_npc_bach_lanh_suong.jpg",
        "video": "assets/klo/klo_vid_03",
        "chung_toc": "Nhân tộc (Châu Á)",
        "tinh_cach": "Kiêu kỳ, bí ẩn",
        "tuoi": "18–20",
        "trang_phuc": "Trắng sương & xanh băng · Choàng sa mỏng kín đáo · Cao mảnh thanh lạnh",
        "diem_dau": 5
    },
    {
        "so": 4,
        "ma": "ngao_thanh_lam",
        "ten": "Ngao Thanh Lam",
        "anh": "assets/klo/klo_npc_06_ngao_thanh_lam.jpg",
        "video": "assets/klo/klo_vid_04",
        "chung_toc": "Long tộc",
        "tinh_cach": "Uy nghiêm, điềm tĩnh",
        "tuoi": "18–20",
        "trang_phuc": "Xanh lục bảo & bạc · Lễ phục vảy rồng cổ cao · Cao ráo bệ vệ",
        "diem_dau": 0
    },
    {
        "so": 5,
        "ma": "ho_bach_vu",
        "ten": "Hổ Bạch Vũ",
        "anh": "assets/klo/klo_npc_07_ho_bach_vu.jpg",
        "video": "assets/klo/klo_vid_05",
        "chung_toc": "Hổ tộc",
        "tinh_cach": "Bộc trực, nghĩa khí",
        "tuoi": "18–20",
        "trang_phuc": "Cam đất & vằn đen trắng · Giáp lụa ngắn gọn gàng · Thể thao mạnh mẽ",
        "diem_dau": 0
    },
    {
        "so": 6,
        "ma": "ho_cam_tu",
        "ten": "Hồ Cẩm Tú",
        "anh": "assets/klo/klo_npc_08_ho_cam_tu.jpg",
        "video": "assets/klo/klo_vid_06",
        "chung_toc": "Yêu tộc (Hồ ly)",
        "tinh_cach": "Khéo léo, mê hoặc",
        "tuoi": "18–20",
        "trang_phuc": "Tím mận & hồng phấn · Áo sa khoác ngoài lụa ôm · Thắt đáy lưng ong",
        "diem_dau": 0
    },
    {
        "so": 7,
        "ma": "xa_mac_ngan",
        "ten": "Xà Mặc Ngân",
        "anh": "assets/klo/klo_npc_09_xa_mac_ngan.jpg",
        "video": "assets/klo/klo_vid_07",
        "chung_toc": "Yêu tộc (Xà yêu)",
        "tinh_cach": "Trầm lắng, khó đoán",
        "tuoi": "18–20",
        "trang_phuc": "Đen tuyền & xanh lục đậm · Sườn xám cổ cao xẻ tà · Thon dài mềm mại",
        "diem_dau": 0
    },
    {
        "so": 8,
        "ma": "nam_cung_uyen",
        "ten": "Nam Cung Uyển",
        "anh": "assets/klo/klo_npc_pntt_08_nam_cung_uyen.jpg",
        "video": "assets/klo/klo_vid_08",
        "chung_toc": "Yểm Nguyệt Tông",
        "tinh_cach": "Thanh lãnh ngoài mặt, dịu dàng bên trong",
        "tuoi": "18–20",
        "trang_phuc": "Trắng ngọc & xanh thiên thanh · Ruqun lụa trơn trễ vai, tay sa băng mỏng · Thanh thoát dịu dàng",
        "diem_dau": 0
    },
    {
        "so": 9,
        "ma": "tu_linh_tien_tu",
        "ten": "Tử Linh Tiên Tử",
        "anh": "assets/klo/klo_npc_pntt_09_tu_linh.jpg",
        "video": "assets/klo/klo_vid_09",
        "chung_toc": "Loạn Tinh Hải",
        "tinh_cach": "Thông minh, quyến rũ, đệ nhất mỹ nhân",
        "tuoi": "18–20",
        "trang_phuc": "Tím & bạc · Yếm dudou lụa buông vai viền ren hoa tím, choàng sa amethyst · Quyến rũ sắc sảo",
        "diem_dau": 0
    },
    {
        "so": 10,
        "ma": "mac_thai_hoan",
        "ten": "Mặc Thải Hoàn",
        "anh": "assets/klo/klo_npc_pntt_10_mac_thai_hoan.jpg",
        "video": "assets/klo/klo_vid_10",
        "chung_toc": "Gia Nguyên Thành",
        "tinh_cach": "Ôn nhu, thanh thuần, ánh mắt u sầu",
        "tuoi": "18–20",
        "trang_phuc": "Hồng phấn & kem · Váy chiffon lụa dây mảnh, tay sa cánh hoa · Dịu dàng u sầu",
        "diem_dau": 0
    },
    {
        "so": 11,
        "ma": "tran_xao_thien",
        "ten": "Trần Xảo Thiến",
        "anh": "assets/klo/klo_npc_pntt_11_tran_xao_thien.jpg",
        "video": "assets/klo/klo_vid_11",
        "chung_toc": "Hoàng Phong Cốc",
        "tinh_cach": "Đoan trang, tình cảm, hay e thẹn",
        "tuoi": "18–20",
        "trang_phuc": "Xanh ngọc nhạt & kem · Áo quấn trễ vai có lót, khăn lụa ngà · Đoan trang e thẹn",
        "diem_dau": 0
    },
    {
        "so": 12,
        "ma": "nguyen_dao",
        "ten": "Nguyên Dao",
        "anh": "assets/klo/klo_npc_pntt_12_nguyen_dao.jpg",
        "video": "assets/klo/klo_vid_12",
        "chung_toc": "Khôi Tinh Đảo",
        "tinh_cach": "U sầu, bí ẩn, trọng tình nghĩa",
        "tuoi": "18–20",
        "trang_phuc": "Đen mực & mận · Yếm cổ V thêu, tay sa khói tím, mạng bạc · U sầu bí ẩn",
        "diem_dau": 0
    },
    {
        "so": 13,
        "ma": "nghien_le",
        "ten": "Nghiên Lệ",
        "anh": "assets/klo/klo_npc_pntt_13_nghien_le.jpg",
        "video": "assets/klo/klo_vid_13",
        "chung_toc": "Khôi Tinh Đảo",
        "tinh_cach": "Mềm mỏng, hiền hoà, ít lời",
        "tuoi": "18–20",
        "trang_phuc": "Hồng sen & ngà · Dudou lụa thêu, khăn kem mỏng, đai vàng nhạt · Mềm mỏng hiền hoà",
        "diem_dau": 0
    },
    {
        "so": 14,
        "ma": "ngan_nguyet",
        "ten": "Ngân Nguyệt",
        "anh": "assets/klo/klo_npc_pntt_14_ngan_nguyet.jpg",
        "video": "assets/klo/klo_vid_14",
        "chung_toc": "Ngân Nguyệt Thiên Lang",
        "tinh_cach": "Tinh nghịch, trung thành, sắc sảo",
        "tuoi": "18–20",
        "trang_phuc": "Bạc trắng & xanh băng · Áo crop buộc bên hông, viền lông trắng, khăn sa · Tinh nghịch sắc sảo",
        "diem_dau": 0
    },
    {
        "so": 15,
        "ma": "han_van_chi",
        "ten": "Hàn Vân Chi",
        "anh": "assets/klo/klo_npc_pntt_15_han_van_chi.jpg",
        "video": "assets/klo/klo_vid_15",
        "chung_toc": "Linh Thú Sơn",
        "tinh_cach": "Hiền lành, nhút nhát, khéo léo",
        "tuoi": "18–20",
        "trang_phuc": "Xanh rêu non & vàng nhạt · Áo lụa thêu dây leo, tay sa ngà, đai bện ngọc · Hiền lành nhút nhát",
        "diem_dau": 0
    },
    {
        "so": 16,
        "ma": "dong_huyen_nhi",
        "ten": "Đổng Huyên Nhi",
        "anh": "assets/klo/klo_npc_pntt_16_dong_huyen_nhi.jpg",
        "video": "assets/klo/klo_vid_16",
        "chung_toc": "Hợp Hoan Tông",
        "tinh_cach": "Kiêu kỳ, lả lơi, tinh quái",
        "tuoi": "18–20",
        "trang_phuc": "Đào đỏ & hồng thẫm · Dudou ren hoa cắt ngắn, váy sa đỏ, đai vàng · Kiêu kỳ lả lơi",
        "diem_dau": 0
    },
    {
        "so": 17,
        "ma": "mo_bai_linh",
        "ten": "Mộ Bái Linh",
        "anh": "assets/klo/klo_npc_pntt_17_mo_bai_linh.jpg",
        "video": "assets/klo/klo_vid_17",
        "chung_toc": "Lạc Vân Tông",
        "tinh_cach": "Điềm tĩnh, lạnh nhạt, tự trọng cao",
        "tuoi": "18–20",
        "trang_phuc": "Xanh ngọc bích & trắng · Áo V cổ lụa trơn, dải lụa trắng trễ vai, đai bạc · Điềm tĩnh lạnh nhạt",
        "diem_dau": 0
    },
    {
        "so": 18,
        "ma": "van_tu_nguyet",
        "ten": "Văn Tư Nguyệt",
        "anh": "assets/klo/klo_npc_pntt_18_van_tu_nguyet.jpg",
        "video": "assets/klo/klo_vid_18",
        "chung_toc": "Loạn Tinh Hải",
        "tinh_cach": "Hoạt bát, tươi tắn, ngay thẳng",
        "tuoi": "18–20",
        "trang_phuc": "Xanh cerulean & trắng ngọc trai · Áo quấn một vai bất đối xứng, khăn sa trắng · Hoạt bát tươi tắn",
        "diem_dau": 0
    },
    {
        "so": 19,
        "ma": "yen_nhu_yen",
        "ten": "Yến Như Yên",
        "anh": "assets/klo/klo_npc_pntt_19_yen_nhu_yen.jpg",
        "video": "assets/klo/klo_vid_19",
        "chung_toc": "Yến gia / Quỷ Linh Môn",
        "tinh_cach": "Quý phái, kiêu sa, sâu sắc",
        "tuoi": "18–20",
        "trang_phuc": "Đỏ thẫm & vàng cổ · Corset brocade thêu phượng, choàng sa đỏ, khóa vàng · Quý phái kiêu sa",
        "diem_dau": 0
    },
    {
        "so": 20,
        "ma": "mac_phuong_vu",
        "ten": "Mặc Phượng Vũ",
        "anh": "assets/klo/klo_npc_pntt_20_mac_phuong_vu.jpg",
        "video": "assets/klo/klo_vid_20",
        "chung_toc": "Gia Nguyên Thành",
        "tinh_cach": "Sắc sảo, lanh lợi, thực tế",
        "tuoi": "18–20",
        "trang_phuc": "Vàng nghệ & cam · Halter dudou lụa buộc cổ, váy thắt hông, khăn vàng · Sắc sảo lanh lợi",
        "diem_dau": 0
    },
    {
        "so": 21,
        "ma": "bang_phuong",
        "ten": "Băng Phượng",
        "anh": "assets/klo/klo_npc_pntt_21_bang_phuong.jpg",
        "video": "assets/klo/klo_vid_21",
        "chung_toc": "Cực Âm Băng tộc",
        "tinh_cach": "Ngạo nghễ, lạnh giá, bí ẩn",
        "tuoi": "18–20",
        "trang_phuc": "Xanh băng & trắng tuyết · Váy lụa frost mờ, thân sweetheart lót bạc, khăn băng · Ngạo nghễ lạnh giá",
        "diem_dau": 0
    },
    {
        "so": 22,
        "ma": "lang_ngoc_linh",
        "ten": "Lăng Ngọc Linh",
        "anh": "assets/klo/klo_npc_pntt_22_lang_ngoc_linh.jpg",
        "video": "assets/klo/klo_vid_22",
        "chung_toc": "Tinh Cung",
        "tinh_cach": "Anh khí, thẳng thắn, tự tôn",
        "tuoi": "18–20",
        "trang_phuc": "Xanh sapphire & đồng · Áo lụa ôm vai giáp nhẹ, choàng navy mỏng, đai vàng · Anh khí tự tôn",
        "diem_dau": 0
    },
    {
        "so": 23,
        "ma": "mai_ngung",
        "ten": "Mai Ngưng",
        "anh": "assets/klo/klo_npc_pntt_23_mai_ngung.jpg",
        "video": "assets/klo/klo_vid_23",
        "chung_toc": "Thông Linh thể chất",
        "tinh_cach": "Thanh khiết, dịu dàng, mong manh",
        "tuoi": "18–20",
        "trang_phuc": "Hồng mai & trắng · Váy lụa xếp lớp mỏng, thân kem lót, khăn sa bay · Thanh khiết mong manh",
        "diem_dau": 0
    },
    {
        "so": 24,
        "ma": "tong_ngoc",
        "ten": "Tống Ngọc",
        "anh": "assets/klo/klo_npc_pntt_24_tong_ngoc.jpg",
        "video": "assets/klo/klo_vid_24",
        "chung_toc": "Lạc Vân Tông",
        "tinh_cach": "Chững chạc, điềm đạm, tinh tế",
        "tuoi": "18–20",
        "trang_phuc": "Oải hương & xám bạc · Áo trễ vai lụa nhung mờ, tay sa xám, đai bạc · Chững chạc tinh tế",
        "diem_dau": 0
    },
    {
        "so": 25,
        "ma": "van_lo",
        "ten": "Vân Lộ",
        "anh": "assets/klo/klo_npc_pntt_25_van_lo.jpg",
        "video": "assets/klo/klo_vid_25",
        "chung_toc": "Lạc Vân Tông",
        "tinh_cach": "Uy nghi, sắc bén, từng trải",
        "tuoi": "18–20",
        "trang_phuc": "Chàm thẫm & bạc trăng · Áo lụa ôm thêu bạc, capelet sa chàm, đai tua bạc · Uy nghi sắc bén",
        "diem_dau": 0
    }
]
  const TAQ_MON = [
    {
        "id": "tra_sen",
        "icon": "🍵",
        "name": "Trà Sen Tây Hồ",
        "price": 2,
        "special": false,
        "dacBiet": false,
        "maxClips": 5,
        "img": "../assets/klo/klo_npc_taq_mon_01.png",
        "desc": "Ướp hương sen sớm trong sương, uống một ngụm thanh mát tận tâm can ạ."
    },
    {
        "id": "banh_dau",
        "icon": "🥮",
        "name": "Bánh Đậu Xanh",
        "price": 3,
        "special": false,
        "dacBiet": false,
        "maxClips": 10,
        "img": "../assets/klo/klo_npc_taq_mon_02.png",
        "desc": "Nhuyễn mịn tan ngay đầu lưỡi, dùng cùng trà sen nóng thì đúng bài."
    },
    {
        "id": "che_hat_sen",
        "icon": "🥣",
        "name": "Chè Hạt Sen Long Nhãn",
        "price": 4,
        "special": false,
        "dacBiet": false,
        "maxClips": 15,
        "img": "../assets/klo/klo_npc_taq_mon_03.png",
        "desc": "Hạt sen bùi gói trong cùi nhãn ngọt thanh, mát lòng cả đêm khuya."
    },
    {
        "id": "ruou_nep_cam",
        "icon": "🍶",
        "name": "Rượu Nếp Cẩm",
        "price": 5,
        "special": false,
        "dacBiet": false,
        "maxClips": 20,
        "img": "../assets/klo/klo_npc_taq_mon_04.png",
        "desc": "Men nếp cẩm tím ủ chum đất, vị ngọt dịu mà hậu ấm nồng rất đưa chuyện."
    },
    {
        "id": "goi_ngo_sen",
        "icon": "🥗",
        "name": "Gỏi Ngó Sen Tôm Thịt",
        "price": 20,
        "special": true,
        "dacBiet": true,
        "maxClips": 30,
        "img": "../assets/klo/klo_npc_taq_mon_05.png",
        "desc": "Ngó sen giòn sần sật, tôm thịt ngọt tự nhiên kèm chút rau thơm cay nhẹ."
    },
    {
        "id": "pho_ga",
        "icon": "🍜",
        "name": "Phở Gà Đêm Sương",
        "price": 25,
        "special": true,
        "dacBiet": true,
        "maxClips": 40,
        "img": "../assets/klo/klo_npc_taq_mon_06.png",
        "desc": "Nước dùng trong ngọt mùi quế hồi, nóng hổi sưởi ấm ngay giữa đêm lạnh."
    },
    {
        "id": "ruou_bau_da",
        "icon": "🏺",
        "name": "Rượu Bầu Đá Cửu Chưng",
        "price": 30,
        "special": true,
        "dacBiet": true,
        "maxClips": 50,
        "img": "../assets/klo/klo_npc_taq_mon_07.png",
        "desc": "Rượu đất võ trong vắt như nước suối, nồng đượm lắm — công tử uống từ từ nhé."
    },
    {
        "id": "nem_cong",
        "icon": "🍗",
        "name": "Nem Công Chả Phượng",
        "price": 35,
        "special": true,
        "dacBiet": true,
        "maxClips": 0,
        "img": "../assets/klo/klo_npc_taq_mon_08.png",
        "desc": "Món quý của yến tiệc đêm nay, bày biện cầu kỳ — đặc sản đắt khách nhất quán."
    }
]
  const KLO_BAC_THIEN_CAM = [
    {
        "ma": "khach_la",
        "ten": "Khách lạ",
        "tu": 0,
        "den": 24
    },
    {
        "ma": "quen_mat",
        "ten": "Quen mặt",
        "tu": 25,
        "den": 49
    },
    {
        "ma": "tri_ky",
        "ten": "Tri kỷ",
        "tu": 50,
        "den": 79
    },
    {
        "ma": "hong_nhan",
        "ten": "Hồng nhan",
        "tu": 80,
        "den": 100
    }
];

  const KLO_HANH_DONG = [
    {
        "ma": "doi_am",
        "ten": "Đối ẩm",
        "diem": 6,
        "gia_hdb": 0,
        "mo_ta": "Một chén trà nóng, vài câu chuyện không vội."
    },
    {
        "ma": "tram_ngoc",
        "ten": "Trâm ngọc",
        "diem": 14,
        "gia_hdb": 0,
        "mo_ta": "Cài lên tóc nàng một cành ngọc nhỏ."
    },
    {
        "ma": "dai_lua",
        "ten": "Dải lụa gấm",
        "diem": 24,
        "gia_hdb": 0,
        "mo_ta": "Một dải gấm thêu hoa, màu đã chọn theo ý nàng."
    },
    {
        "ma": "dem_rieng",
        "ten": "Đêm riêng",
        "diem": 25,
        "gia_hdb": 1,
        "mo_ta": "Một đêm chỉ có hai người — màn khép, ánh nến mờ."
    }
];

  function klo_npc(ma) { return KLO_NPC.find((n) => n.ma === ma) || null; }
  function klo_hanh_dong(ma) { return KLO_HANH_DONG.find((h) => h.ma === ma) || null; }

  function klo_moi() {
    const tc = {};
    for (const n of KLO_NPC) tc[n.ma] = parseInt(n.diem_dau, 10) || 0;
    return { thien_cam: tc, da_gap: [] };
  }

  function klo_dam_bao(state) {
    if (!state.khoai_lac || typeof state.khoai_lac !== "object") state.khoai_lac = {};
    const kl = state.khoai_lac;
    if (!kl.thien_cam || typeof kl.thien_cam !== "object") kl.thien_cam = {};
    for (const n of KLO_NPC) {
      let v = parseInt(kl.thien_cam[n.ma], 10);
      if (!Number.isFinite(v)) v = parseInt(n.diem_dau, 10) || 0;
      kl.thien_cam[n.ma] = Math.max(0, Math.min(100, v));
    }
    const hopLe = new Set(KLO_NPC.map((n) => n.ma));
    for (const ma of Object.keys(kl.thien_cam)) if (!hopLe.has(ma)) delete kl.thien_cam[ma];
    if (!Array.isArray(kl.da_gap)) kl.da_gap = [];
    return kl;
  }

  function klo_thien_cam(state, ma) {
    return parseInt(klo_dam_bao(state).thien_cam[ma], 10) || 0;
  }

  function klo_bac(diem) {
    const d = Math.max(0, Math.min(100, parseInt(diem, 10) || 0));
    for (const b of KLO_BAC_THIEN_CAM) if (b.tu <= d && d <= b.den) return Object.assign({}, b);
    return Object.assign({}, KLO_BAC_THIEN_CAM[KLO_BAC_THIEN_CAM.length - 1]);
  }

  function _klo_hdb(state) {
    return (state.tui_do || []).reduce((tong, v) =>
      tong + (v && v.ten === "Hồng Đức Nguyên Bảo" ? (parseInt(v.so, 10) || 0) : 0), 0);
  }

  function _klo_tru_hdb(state, so) {
    let con = so;
    for (const v of state.tui_do || []) {
      if (con <= 0) break;
      if (!v || v.ten !== "Hồng Đức Nguyên Bảo") continue;
      const co = parseInt(v.so, 10) || 0;
      const lay = Math.min(co, con);
      v.so = co - lay;
      con -= lay;
    }
    if (con > 0) return false;
    state.tui_do = (state.tui_do || []).filter((v) => (parseInt(v.so, 10) || 0) > 0);
    return true;
  }

  function klo_tang(state, ma, hanh_dong) {
    const n = klo_npc(ma);
    if (!n) return { ok: false, loi: "Giai nhân không có trong Di Hồng Viện" };
    const h = klo_hanh_dong(hanh_dong);
    if (!h) return { ok: false, loi: "Hành động không có trong Di Hồng Viện" };
    const kl = klo_dam_bao(state);
    const cu = parseInt(kl.thien_cam[ma], 10) || 0;
    if (cu >= 100) return { ok: false, loi: `${n.ten} đã đạt Hồng nhan 100/100` };
    if (h.gia_hdb && !_klo_tru_hdb(state, parseInt(h.gia_hdb, 10) || 0)) {
      return { ok: false, loi: `Cần ${h.gia_hdb} Hồng Đức Nguyên Bảo` };
    }
    const moi = Math.min(100, cu + (parseInt(h.diem, 10) || 0));
    kl.thien_cam[ma] = moi;
    if (kl.da_gap.indexOf(ma) < 0) kl.da_gap.push(ma);
    return { ok: true, npc: Object.assign({}, n), hanh_dong: Object.assign({}, h),
      truoc: cu, diem: moi, them: moi - cu, bac: klo_bac(moi), hdb_con: _klo_hdb(state) };
  }

  const KLO_MEDIA = [
    {
      ma: "thanh_am_quan", ten: "Thanh Âm quán", icon: "🫖",
      mo_ta: "Tiệc trà, tiếng đàn và những câu chuyện chỉ nói khi đêm đã khuya.",
      anh_nen: "assets/klo/klo_bg_thanh_am_quan.jpg",
      video: "assets/klo/klo_vid_thanh_am_quan",
    },
    {
      ma: "do_phuong", ten: "Đổ phường", icon: "🎲",
      mo_ta: "Nơi bạn làm chủ cuộc chơi — đỏ đen, cược và vận may.",
      anh_nen: "assets/klo/klo_bg_do_phuong.jpg",
      video: "assets/klo/klo_vid_do_phuong",
    },
    {
      ma: "di_hong_vien", ten: "Di Hồng Viện", icon: "👩🏻‍❤️‍💋‍👩🏼",
      mo_ta: "Hành lang đèn lồng, 25 giai nhân và những bí mật riêng.",
      anh_nen: "assets/klo/klo_bg_di_hong_vien.jpg",
      video: "assets/klo/klo_vid_di_hong_vien",
      npc: KLO_NPC,
    },
  ];

  // Vật phẩm CỐT TRUYỆN: không bán, không tiêu hao, không phải nguyên liệu. Mô tả
  // trong truyện đã nói rõ công dụng dài hạn; hiện "nguyên liệu — bán lấy bạc" là
  // sai, và giá còn là null nên bán cũng không được. Chỉ khai để hiện đúng nghĩa.
  const TL_VAT_COT_TRUYEN = [
    { ten: "Hồng Trần Kiếm Hạp",
      cong_dung: "Cặp kiếm dài–ngắn trong hộp gỗ đen, chứa kiếm linh ngàn năm. " +
        "Kiếm linh theo ngươi từ chương 1; hộp chỉ để chứa, không dùng một lần." },
    { ten: "Ngọc cốt bí ẩn",
      cong_dung: "Khối ngọc lạnh buốt, phong ấn một phân thân nữ tu Hợp Hoan Tông. " +
        "Là chỗ Tuyết Cơ trú trong những đêm đầu — không bán, không tiêu được." },
    { ten: "Thăng Tiên Lệnh",
      cong_dung: "Lệnh bài cho phép bái nhập thẳng một trong Thất Đại Môn Phái, " +
        "không khảo hạch, không xét linh căn. Cả Thái Nam Cốc chỉ có một tấm, trong túi Kim Quang Thượng Nhân." },
    { ten: "Hồng Đức Nguyên Bảo",
      cong_dung: "Tiền tệ đặc biệt của Khoái Lạc Oa. Công dụng chi tiết sẽ nối sau " +
        "khi thiết kế xong ba khu vực Thanh Âm quán, Đổ phường và Di Hồng Viện." },
  ];

  function _he_he_so(he_tc, he_pt) {
    if (!he_tc || !he_pt) return 1;
    if (KHAC_CHE[he_tc] === he_pt) return 1.5;
    if (KHAC_CHE[he_pt] === he_tc) return 0.8;
    return 1;
  }

  // Sát thương một đòn: công, kháng hệ, phòng thủ (xuyên giáp), khắc hệ.
  function _sat_thuong(cs_tc, cs_pt, he_tc) {
    const he_pt = cs_pt.he || "";
    const cong_phep = cs_tc.tan_cong_phep || {};
    let goc = ((cs_tc.tan_cong || 0) + (cong_phep[he_tc] || 0)) * TL_SAT_THUONG_K;
    let khang = (cs_pt.khang_phep || {})[he_tc] || 0;
    if (HE_PHU.indexOf(he_tc) >= 0) khang = khang / 2;
    goc *= (100 - Math.min(80, khang)) / 100;
    // Phòng thủ giảm theo tỉ lệ; trừ thẳng thì đòn nhỏ luôn về 1.
    const pt = (cs_pt.phong_thu || 0) * (1 - (cs_tc.xuyen_giap || 0) / 100);
    goc *= 100 / (100 + pt * 8);
    goc *= _he_he_so(he_tc, he_pt);
    if (cs_tc.linh_can && he_tc) {
      const lc = cs_tc.linh_can;
      const hop = lc.he === he_tc || (Array.isArray(lc.cac_he) && lc.cac_he.indexOf(he_tc) >= 0);
      if (hop && lc.sat_thuong_pct) goc *= 1 + lc.sat_thuong_pct / 100;
    }
    return Math.max(1, Math.round(goc));
  }

  function _danh_mot_don(cs_tc, cs_pt, ngau) {
    const ne = Math.max(3, Math.min(25, 5 + ((cs_pt.toc_do || 0) - (cs_tc.toc_do || 0))));
    if (ngau() * 100 < ne) return 0;
    const he = cs_tc.he || cs_tc.he_tan_cong || "";
    let st = _sat_thuong(cs_tc, cs_pt, he);
    st = Math.max(1, Math.round(st * (0.85 + ngau() * 0.3)));
    if (ngau() * 1000 < (cs_tc.bao_kich || 0)) {
      st = st * 2 + (cs_tc.chi_mang || 0);
    }
    return st;
  }

  // Mô phỏng trận tới khi một bên gục. Không ai chết: máu 0 là bị thương nặng.
  function _mo_phong_tran(cs_minh, cs_dich, ngau) {
    let hp_minh = cs_minh.mau || cs_minh.sinh_luc.max * TL_MAU_HE_SO;
    let hp_dich = cs_dich.mau || cs_dich.sinh_luc.max;
    const max_minh = Math.max(1, hp_minh);
    const max_dich = Math.max(1, hp_dich);
    const dong = [];
    const minh_truoc = (cs_minh.toc_do || 0) >= (cs_dich.toc_do || 0);
    let them_minh = cs_minh.sat_thuong_mot_lan || 0;
    let them_dich = cs_dich.sat_thuong_mot_lan || 0;
    let linh_minh = (cs_minh.linh_luc && typeof cs_minh.linh_luc === "object")
      ? (cs_minh.linh_luc.hien !== undefined ? cs_minh.linh_luc.hien : (cs_minh.linh_luc.max || 0))
      : (cs_minh.linh_luc || 0);
    let the_minh = (cs_minh.the_luc && typeof cs_minh.the_luc === "object")
      ? (cs_minh.the_luc.hien !== undefined ? cs_minh.the_luc.hien : (cs_minh.the_luc.max || 0))
      : (cs_minh.the_luc || 0);
    const vk_minh = Array.isArray(cs_minh.vo_ky)
      ? cs_minh.vo_ky
      : (cs_minh.vo_ky && typeof cs_minh.vo_ky === "object" ? Object.keys(cs_minh.vo_ky) : []);
    const pt_minh = Array.isArray(cs_minh.phap_thuat)
      ? cs_minh.phap_thuat
      : (cs_minh.phap_thuat && typeof cs_minh.phap_thuat === "object" ? Object.keys(cs_minh.phap_thuat) : []);
    let pt_buff_minh = 0;
    let linh_dich = cs_dich.linh_luc || 0;
    let the_dich = cs_dich.the_luc || 0;
    const vk_dich = Array.isArray(cs_dich.vo_ky) ? cs_dich.vo_ky : [];
    const pt_dich = Array.isArray(cs_dich.phap_thuat) ? cs_dich.phap_thuat : [];
    let pt_buff_dich = 0;
    let hiep = 0;
    while (hp_minh > 0 && hp_dich > 0 && hiep < TL_SO_HIEP_TOI_DA) {
      hiep += 1;
      const thu_tu = minh_truoc ? ["minh", "dich"] : ["dich", "minh"];
      for (const ben of thu_tu) {
        if (hp_minh <= 0 || hp_dich <= 0) break;
        if (ben === "minh") {
          pt_buff_minh = 0;
          const cs_dich_ht = pt_buff_dich
            ? Object.assign({}, cs_dich, { phong_thu: Math.round((cs_dich.phong_thu || 0) * (1 + pt_buff_dich / 100)) })
            : cs_dich;
          const thu_pt_truoc = hiep % 2 === 0;
          const thu_vk_minh = () => {
            if (!vk_minh.length) return false;
            const ma = vk_minh[(hiep - 1) % vk_minh.length];
            const kn = _ky_nang_theo_ma("vo_ky", ma);
            if (!kn) return false;
            const idx = (!Array.isArray(cs_minh.vo_ky) && cs_minh.vo_ky && cs_minh.vo_ky[ma])
              ? _chi_so_cap(cs_minh.vo_ky[ma]) : 0;
            const ton = Array.isArray(kn.the_luc) ? (kn.the_luc[idx] ?? kn.the_luc[0]) : (kn.the_luc || 0);
            if (the_minh < ton) return false;
            the_minh -= ton;
            const he_so = Array.isArray(kn.sat_thuong) ? (kn.sat_thuong[idx] ?? kn.sat_thuong[0]) : (kn.sat_thuong || 1);
            const st_goc = _danh_mot_don(Object.assign({}, cs_minh, { he: kn.he || cs_minh.he }), cs_dich_ht, ngau);
            const st = st_goc === 0 ? 0 : Math.max(1, Math.round(st_goc * he_so)) + them_minh;
            if (st > 0) them_minh = 0;
            hp_dich -= st;
            dong.push(st === 0
              ? `Hiệp ${hiep}: ngươi thi triển ${kn.ten}, địch né được`
              : `Hiệp ${hiep}: ngươi thi triển ${kn.ten}, ${st} sát thương (địch còn ${Math.max(0, hp_dich)})`);
            return true;
          };
          const thu_pt_minh = () => {
            if (!pt_minh.length) return false;
            const ma = pt_minh[(hiep - 1) % pt_minh.length];
            const kn = _ky_nang_theo_ma("phap_thuat", ma);
            if (!kn) return false;
            const idx = (!Array.isArray(cs_minh.phap_thuat) && cs_minh.phap_thuat && cs_minh.phap_thuat[ma])
              ? _chi_so_cap(cs_minh.phap_thuat[ma]) : 0;
            const ton = Array.isArray(kn.linh_luc) ? (kn.linh_luc[idx] ?? kn.linh_luc[0]) : (kn.linh_luc || 0);
            if (linh_minh < ton) return false;
            if (kn.hoi_mau_pct) {
              if (hp_minh >= max_minh) return false;
              linh_minh -= ton;
              const pct = Array.isArray(kn.hoi_mau_pct) ? (kn.hoi_mau_pct[idx] ?? kn.hoi_mau_pct[0]) : kn.hoi_mau_pct;
              const hoi = Math.max(1, Math.round(max_minh * pct / 100));
              hp_minh = Math.min(max_minh, hp_minh + hoi);
              dong.push(`Hiệp ${hiep}: ngươi thi triển ${kn.ten}, hồi ${hoi} sinh lực (ngươi còn ${hp_minh})`);
              return true;
            }
            if (kn.phong_thu_pct) {
              linh_minh -= ton;
              const pct = Array.isArray(kn.phong_thu_pct) ? (kn.phong_thu_pct[idx] ?? kn.phong_thu_pct[0]) : kn.phong_thu_pct;
              pt_buff_minh = pct;
              dong.push(`Hiệp ${hiep}: ngươi thi triển ${kn.ten}, tăng ${pct}% phòng thủ`);
              return true;
            }
            linh_minh -= ton;
            const he_so = Array.isArray(kn.sat_thuong) ? (kn.sat_thuong[idx] ?? kn.sat_thuong[0]) : (kn.sat_thuong || 1);
            const st_goc = _danh_mot_don(Object.assign({}, cs_minh, { he: kn.he || cs_minh.he }), cs_dich_ht, ngau);
            const st = st_goc === 0 ? 0 : Math.max(1, Math.round(st_goc * he_so)) + them_minh;
            if (st > 0) them_minh = 0;
            hp_dich -= st;
            dong.push(st === 0
              ? `Hiệp ${hiep}: ngươi thi triển ${kn.ten}, địch né được`
              : `Hiệp ${hiep}: ngươi thi triển ${kn.ten}, ${st} sát thương (địch còn ${Math.max(0, hp_dich)})`);
            return true;
          };
          const da_dung_kn = thu_pt_truoc ? (thu_pt_minh() || thu_vk_minh()) : (thu_vk_minh() || thu_pt_minh());
          if (!da_dung_kn) {
            const st_goc = _danh_mot_don(cs_minh, cs_dich_ht, ngau);
            const st = st_goc === 0 ? 0 : st_goc + them_minh;
            if (st > 0) them_minh = 0;
            hp_dich -= st;
            dong.push(st === 0
              ? `Hiệp ${hiep}: ngươi đánh trượt (địch né được)`
              : `Hiệp ${hiep}: ngươi đánh trúng, ${st} sát thương (địch còn ${Math.max(0, hp_dich)})`);
          }
        } else {
          pt_buff_dich = 0;
          const cs_minh_ht = pt_buff_minh
            ? Object.assign({}, cs_minh, { phong_thu: Math.round((cs_minh.phong_thu || 0) * (1 + pt_buff_minh / 100)) })
            : cs_minh;
          const thu_pt_truoc = hiep % 2 === 0;
          const thu_vk = () => {
            if (!vk_dich.length) return false;
            const ma = vk_dich[(hiep - 1) % vk_dich.length];
            const kn = _ky_nang_theo_ma("vo_ky", ma);
            if (!kn) return false;
            const ton = Array.isArray(kn.the_luc) ? kn.the_luc[0] : (kn.the_luc || 0);
            if (the_dich < ton) return false;
            the_dich -= ton;
            const he_so = Array.isArray(kn.sat_thuong) ? kn.sat_thuong[0] : (kn.sat_thuong || 1);
            const st_goc = _danh_mot_don(Object.assign({}, cs_dich, { he: kn.he || cs_dich.he }), cs_minh_ht, ngau);
            const st = st_goc === 0 ? 0 : Math.max(1, Math.round(st_goc * he_so)) + them_dich;
            if (st > 0) them_dich = 0;
            hp_minh -= st;
            dong.push(st === 0
              ? `Hiệp ${hiep}: địch thi triển ${kn.ten}, ngươi né được`
              : `Hiệp ${hiep}: địch thi triển ${kn.ten}, ${st} sát thương (ngươi còn ${Math.max(0, hp_minh)})`);
            return true;
          };
          const thu_pt = () => {
            if (!pt_dich.length) return false;
            const ma = pt_dich[(hiep - 1) % pt_dich.length];
            const kn = _ky_nang_theo_ma("phap_thuat", ma);
            if (!kn) return false;
            const ton = Array.isArray(kn.linh_luc) ? kn.linh_luc[0] : (kn.linh_luc || 0);
            if (linh_dich < ton) return false;
            linh_dich -= ton;
            if (kn.hoi_mau_pct) {
              const pct = Array.isArray(kn.hoi_mau_pct) ? kn.hoi_mau_pct[0] : kn.hoi_mau_pct;
              const hoi = Math.max(1, Math.round(max_dich * pct / 100));
              hp_dich = Math.min(max_dich, hp_dich + hoi);
              dong.push(`Hiệp ${hiep}: địch thi triển ${kn.ten}, hồi ${hoi} sinh lực (địch còn ${hp_dich})`);
              return true;
            }
            if (kn.phong_thu_pct) {
              const pct = Array.isArray(kn.phong_thu_pct) ? kn.phong_thu_pct[0] : kn.phong_thu_pct;
              pt_buff_dich = pct;
              dong.push(`Hiệp ${hiep}: địch thi triển ${kn.ten}, tăng ${pct}% phòng thủ`);
              return true;
            }
            const he_so = Array.isArray(kn.sat_thuong) ? kn.sat_thuong[0] : (kn.sat_thuong || 1);
            const st_goc = _danh_mot_don(Object.assign({}, cs_dich, { he: kn.he || cs_dich.he }), cs_minh_ht, ngau);
            const st = st_goc === 0 ? 0 : Math.max(1, Math.round(st_goc * he_so)) + them_dich;
            if (st > 0) them_dich = 0;
            hp_minh -= st;
            dong.push(st === 0
              ? `Hiệp ${hiep}: địch thi triển ${kn.ten}, ngươi né được`
              : `Hiệp ${hiep}: địch thi triển ${kn.ten}, ${st} sát thương (ngươi còn ${Math.max(0, hp_minh)})`);
            return true;
          };
          const da_dung_kn = thu_pt_truoc ? (thu_pt() || thu_vk()) : (thu_vk() || thu_pt());
          if (!da_dung_kn) {
            const st_goc = _danh_mot_don(cs_dich, cs_minh_ht, ngau);
            const st = st_goc === 0 ? 0 : st_goc + them_dich;
            if (st > 0) them_dich = 0;
            hp_minh -= st;
            dong.push(st === 0
              ? `Hiệp ${hiep}: địch đánh trượt (ngươi né được)`
              : `Hiệp ${hiep}: địch đánh trúng, ${st} sát thương (ngươi còn ${Math.max(0, hp_minh)})`);
          }
        }
      }
    }
    let thang;
    if (hp_dich <= 0) thang = true;
    else if (hp_minh <= 0) thang = false;
    else thang = (hp_minh / max_minh) > (hp_dich / max_dich);
    return { thang, dong, hiep, hp_minh: Math.max(0, hp_minh), hp_dich: Math.max(0, hp_dich) };
  }

  // Bộ ngẫu nhiên RIÊNG cho ước lượng tỉ lệ thắng: không đụng bộ đếm của ván thật.
  function _ngau_mo_phong(hat) {
    let buoc = 0;
    return function () {
      buoc += 1;
      return _ngau_nhien(hat >>> 0, buoc);
    };
  }

  function _cong_phap_cong(state) {
    const ra = { linh_luc: 0, the_luc: 0, sinh_luc: 0, than_niem: 0, tu_vi_pct: 0 };
    const ds = state.cong_phap || {};
    for (const ma of Object.keys(ds)) {
      const mon = _ky_nang_theo_ma("cong_phap", ma);
      if (!mon) continue;
      const bac = _chi_so_cap(ds[ma]) + 1;
      const u = mon.hieu_ung || {};
      for (const k of Object.keys(ra)) ra[k] += (u[k] || 0) * bac;
    }
    return ra;
  }

  function _cs_hieu_dung(state) {
    const cs = {};
    cs.linh_can = _dam_bao_linh_can(state);
    for (const k of Object.keys(state.chi_so)) {
      cs[k] = (state.chi_so[k] && typeof state.chi_so[k] === "object")
        ? Object.assign({}, state.chi_so[k]) : state.chi_so[k];
    }
    cs.linh_luc = Object.assign({}, cs.linh_luc);
    cs.the_luc = Object.assign({}, cs.the_luc || cs.linh_luc);
    cs.sinh_luc = Object.assign({}, cs.sinh_luc);
    const cp = _cong_phap_cong(state);
    cs.linh_luc.max += cp.linh_luc;
    cs.the_luc.max += cp.the_luc;
    cs.sinh_luc.max += cp.sinh_luc;
    cs.than_niem = (cs.than_niem || 0) + cp.than_niem;
    const bp = state.trang_bi || {};
    let pb = TL_PHAP_BAO.find((x) => x.ma === bp.phap_bao);
    // Chỉ số phụ thuộc phẩm chất: cùng cây đao, hạ phẩm yếu hơn cực phẩm.
    if (pb) pb = _chi_so_vat(pb.ten, bp.pham_chat);
    if (pb) {
      cs.tan_cong = (cs.tan_cong || 0) + (pb.tan_cong || 0);
      cs.phong_thu = (cs.phong_thu || 0) + (pb.phong_thu || 0);
      cs.bao_kich = (cs.bao_kich || 0) + (pb.bao_kich || 0);
      cs.chi_mang = (cs.chi_mang || 0) + (pb.chi_mang || 0);
      cs.xuyen_giap = (cs.xuyen_giap || 0) + (pb.xuyen_giap || 0);
      cs.toc_do = (cs.toc_do || 0) + (pb.toc_do || 0);
      if (pb.he) cs.he = pb.he;
    }
    let giap = TL_GIAP.find((x) => x.ma === bp.giap);
    if (giap) giap = _chi_so_giap(giap.ten, bp.giap_pham_chat);
    if (giap) {
      cs.phong_thu = (cs.phong_thu || 0) + (giap.phong_thu || 0);
      cs.toc_do = (cs.toc_do || 0) + (giap.toc_do || 0);
      cs.sinh_luc = Object.assign({}, cs.sinh_luc);
      cs.sinh_luc.max += giap.sinh_luc || 0;
      cs.sinh_luc.hien = Math.min(cs.sinh_luc.hien + (giap.sinh_luc || 0),
        cs.sinh_luc.max);
    }
    cs.mau = cs.sinh_luc.max * TL_MAU_HE_SO;
    cs.vo_ky = Array.isArray(state.vo_ky)
      ? state.vo_ky.slice()
      : (state.vo_ky && typeof state.vo_ky === "object" ? Object.assign({}, state.vo_ky) : {});
    cs.phap_thuat = Array.isArray(state.phap_thuat)
      ? state.phap_thuat.slice()
      : (state.phap_thuat && typeof state.phap_thuat === "object" ? Object.assign({}, state.phap_thuat) : {});
    return cs;
  }

  function _cs_cua_thu(thu) {
    const bac = thu.bac || 1;
    const mau = (thu.sinh_luc || 20 + bac * 6) * TL_MAU_HE_SO;
    return {
      sinh_luc: { hien: mau, max: mau },
      mau,
      tan_cong: thu.tan_cong || 2 + bac * 2,
      phong_thu: thu.phong_thu || 1 + bac,
      bao_kich: thu.bao_kich || 50,
      chi_mang: thu.chi_mang || 1,
      xuyen_giap: thu.xuyen_giap || 0,
      toc_do: thu.toc_do || 8 + bac,
      he: thu.he || "",
      bac,
      linh_luc: thu.linh_luc || (8 + bac * 2),
      the_luc: thu.the_luc || (8 + bac * 2),
      vo_ky: (thu.vo_ky || []).slice(),
      phap_thuat: (thu.phap_thuat || []).slice(),
      tan_cong_phep: thu.tan_cong_phep || {},
      khang_phep: thu.khang_phep || {},
    };
  }

  // Ước lượng tỉ lệ thắng bằng cách chạy thử nhiều trận.
  function _ti_le_thang(state, thu, so_lan) {
    so_lan = so_lan || 200;
    const cs_minh = _cs_hieu_dung(state);
    const cs_dich = _cs_cua_thu(thu);
    const hat = _hat_giong("tile|" + (thu.ma || "") + "|" + (state.canh_gioi || ""), 0);
    let thang = 0;
    for (let i = 0; i < so_lan; i++) {
      if (_mo_phong_tran(cs_minh, cs_dich, _ngau_mo_phong(hat + i * 7919)).thang) thang += 1;
    }
    return Math.max(0, Math.min(100, Math.round(thang * 100 / so_lan)));
  }

  function _tl_buff(state) {
    if (!state.buff || typeof state.buff !== "object") state.buff = {};
    if (state.buff.kiem_linh === undefined) state.buff.kiem_linh = TL_BUFF_MOI_CHUONG;
    if (state.buff.tuyet_co === undefined) state.buff.tuyet_co = TL_BUFF_MOI_CHUONG;
    return state.buff;
  }

  function buff_cua_minh(state) {
    const nhom = state.nhom_xuat_than || "";
    if (nhom === "mon_phai") return "tuyet_co";
    
    return null;
  }

  // Không chỉ định phẩm thì uống món phẩm THẤP NHẤT — giữ đồ quý cho lúc cần.
  function tl_uong(state, ten, pham_chat) {
    const ct0 = TL_CONG_THUC.find((c) => c.ten === ten);
    if (!ct0) {
      // Vật phẩm TRUYỆN tặng: không phải đan, không bán ở chợ, nhưng mô tả đã hứa
      // "dùng để hồi phục sinh lực" thì phải dùng được thật.
      const vat = TL_VAT_DUNG.find((x) => ten === x.ten);
      if (vat) {
        if (_tl_co(state, vat.ten) < 1) return { loi: `Không có ${vat.ten} trong túi` };
        if (!vat.sinh_luc) return { loi: `${vat.ten} dùng trong trận, không uống được` };
        _tl_bot(state, vat.ten, 1);
        const tb = [`Dùng ${vat.ten}.`].concat(_ap_hieu_ung(state, { sinh_luc: vat.sinh_luc }));
        _ghi_nhat_ky(state, `dùng ${vat.ten}`);
        return { ok: true, thong_bao: tb, chi_so: _tl_chi_so(state) };
      }
      // Đồ ăn chợ phàm nhân cũng dùng được — mua về rồi không ăn được thì vô nghĩa.
      const doAn = TL_CHO_HANG.find((h) => h.dung && (ten === h.ten || ten === h.ma));
      if (!doAn) return { loi: `${ten} không phải đan uống được` };
      ten = doAn.ten;
      if (_tl_co(state, ten) < 1) return { loi: `Không có ${ten} trong túi` };
      _tl_bot(state, ten, 1);
      const tb = [`Dùng ${ten}.`].concat(_ap_hieu_ung(state, Object.assign({}, doAn.dung)));
      _ghi_nhat_ky(state, `dùng ${ten}`);
      return { ok: true, thong_bao: tb, chi_so: _tl_chi_so(state) };
    }
    const co = state.tui_do.filter((v) => v.ten === ten && (v.so || 0) > 0);
    if (!co.length) return { loi: `Không có ${ten} trong túi` };
    if (pham_chat === undefined || pham_chat === null) {
      pham_chat = co.slice().sort((a, b) =>
        _pc(a.pham_chat).he_so - _pc(b.pham_chat).he_so)[0].pham_chat;
    }
    if (_tl_co(state, ten, pham_chat) < 1) {
      return { loi: `Không có ${ten} ${_pc_ten(pham_chat)} trong túi` };
    }
    const ct = _dan_theo_ten_va_pham(ten, pham_chat);
    _tl_bot(state, ten, 1, pham_chat);
    const hieu = {};
    if (ct.tu_vi) hieu.tu_vi = ct.tu_vi;
    if (ct.sinh_luc) hieu.sinh_luc = ct.sinh_luc;
    const tb = [`Uống ${ten} (${ct.pham_chat_ten}).`].concat(_ap_hieu_ung(state, hieu));
    _ghi_nhat_ky(state, `uống ${ten} ${ct.pham_chat_ten}`);
    return { ok: true, thong_bao: tb, chi_so: _tl_chi_so(state) };
  }

  function tl_dan_uong_duoc(state) {
    const ra = [];
    for (const ct of TL_CONG_THUC) {
      for (const v of state.tui_do) {
        if (v.ten !== ct.ten || (v.so || 0) <= 0) continue;
        const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
        const that = _dan_theo_ten_va_pham(ct.ten, pc);
        ra.push({ ten: ct.ten, so: v.so, ma: ct.ma,
          pham_chat: pc, pham_chat_ten: _pc_ten(pc),
          tu_vi: that.tu_vi || 0, sinh_luc: that.sinh_luc || 0,
          mo_ta: ct.mo_ta || "" });
      }
    }
    // Đồ ăn phàm nhân mua ở chợ cũng ăn được — nếu không thì mua về nằm chết.
    for (const h of TL_CHO_HANG) {
      if (!h.dung) continue;
      const so = _tl_co(state, h.ten);
      if (so < 1) continue;
      ra.push({ ten: h.ten, so, ma: h.ma, pham_chat: null, pham_chat_ten: null,
        tu_vi: h.dung.tu_vi || 0, sinh_luc: h.dung.sinh_luc || 0,
        than_niem: h.dung.than_niem || 0, mo_ta: h.mo_ta || "" });
    }
    // Vật phẩm truyện tặng hồi sinh lực (Gói thuốc phòng thân). Phù nhặt trong
    // truyện thì vào danh sách phù của trận, không phải danh sách uống.
    for (const vat of TL_VAT_DUNG) {
      if (!vat.sinh_luc) continue;
      const so = _tl_co(state, vat.ten);
      if (so < 1) continue;
      ra.push({ ten: vat.ten, so, ma: vat.ten, pham_chat: null, pham_chat_ten: null,
        tu_vi: 0, sinh_luc: vat.sinh_luc, than_niem: 0, mo_ta: vat.mo_ta || "" });
    }
    return ra;
  }

  // Chợ chỉ bán phẩm thấp của đồ tu tiên; thượng/cực phẩm phải săn mới có.
  // Phẩm pháp bảo chợ bày, khoá theo CHƯƠNG (không theo bậc vũ khí — phàm khí
  // bán ở chương 2 vẫn theo luật chương 2). Thượng/cực phẩm phải SĂN hoặc LUYỆN.
  const TL_PHAM_CHO = { 1: ["ha", "trung"], 2: ["ha", "trung", "thuong"] };
  function _pham_cho_duoc(chuong) {
    const ch = parseInt(chuong || 1, 10);
    return TL_PHAM_CHO[ch] || TL_PHAM_CHAT.map((x) => x.ma);
  }
  // Ví nào phải trả cho món hàng này. Hàng phàm nhân luôn trả bạc; hàng tu tiên
  // trả linh thạch nhưng chỉ từ chương 2 — chương 1 người chơi còn là phàm nhân.
  function _tien_cua(state, loai_hang) {
    if (loai_hang === "pham_nhan") return "bac";
    if ((parseInt(state && state.chuong, 10) || 1) >= CHUONG_CO_LINH_THACH) return "linh_thach";
    return "bac";
  }

  function _ten_tien(vi) { return vi === "linh_thach" ? "linh thạch" : "bạc"; }
  function _so_tien(state, vi) { return parseInt((state && state[vi]) || 0, 10) || 0; }
  function _tru_tien(state, vi, so) { state[vi] = Math.max(0, _so_tien(state, vi) - so); }
  function _cong_tien(state, vi, so) { state[vi] = _so_tien(state, vi) + so; }

  // Ví nhận tiền khi BÁN: hàng phàm nhân trả bạc, còn lại trả linh thạch.
  function _vi_ban(state, ten) {
    if (TL_CHO_HANG.some((h) => h.ten === ten && h.loai_hang === "pham_nhan")) return "bac";
    return _tien_cua(state, null);
  }

  function _pham_tieu_hao(state) {
    const ch = parseInt((state && state.chuong) || 1, 10);
    if (ch <= 1) return [];
    return _pham_cho_duoc(ch);
  }

  function _tran_vu_khi(state) {
    return TL_TRAN_VU_KHI[parseInt(state.chuong || 1, 10)] || 4;
  }

  function _vu_khi_hop(state, pb) {
    return (pb.cap || 1) <= _tran_vu_khi(state);
  }

  function _mo_ta_chi_so(pb) {
    const NHAN = { tan_cong: "tấn công", phong_thu: "phòng thủ", xuyen_giap: "xuyên giáp",
      toc_do: "tốc độ", bao_kich: "bạo kích", chi_mang: "chí mạng" };
    const phan = Object.keys(NHAN).filter((k) => pb[k]).map((k) => `+${pb[k]} ${NHAN[k]}`);
    return phan.length ? phan.join(", ") : "không cộng chỉ số";
  }

  // Tỉ lệ thắng tà tu NẾU mặc món này — để người chơi so trước khi đổi đồ. Cùng
  // bậc, cùng phẩm mà tỉ lệ thắng chênh rất xa (bạo kích và tốc độ quyết định),
  // mà bảng chỉ số không cho thấy điều đó. Trả null khi không mặc được.
  function _ti_le_neu_mac(state, pb, pham_chat) {
    if (!_vu_khi_hop(state, pb)) return null;
    const truoc = Object.assign({}, state.trang_bi || {});
    state.trang_bi = { phap_bao: pb.ma, pham_chat: _pc(pham_chat).ma };
    try {
      return tl_ta_tu_ti_le(state);
    } finally {
      state.trang_bi = truoc;
    }
  }

  // MỖI PHẨM CHẤT MỘT DÒNG: hạ phẩm và cực phẩm không được gộp làm một.
  function tl_phap_bao_co(state) {
    const bp = state.trang_bi || {};
    const ra = [];
    for (const pb of TL_PHAP_BAO) {
      for (const v of state.tui_do) {
        if (v.ten !== pb.ten || (v.so || 0) <= 0) continue;
        const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
        const chi = _chi_so_vat(pb.ten, pc);
        const dangMac = bp.phap_bao === pb.ma &&
          (bp.pham_chat || TL_PHAM_CHAT_MAC) === pc;
        ra.push({
          ma: pb.ma, ten: pb.ten, he: pb.he,
          cap: pb.cap, cap_ten: TL_BAC_VU_KHI[pb.cap] || "?",
          pham_chat: pc, pham_chat_ten: _pc_ten(pc),
          so: v.so, dang_mac: dangMac, mo_ta: pb.mo_ta || "",
          chi_so: ["tan_cong", "phong_thu", "bao_kich", "chi_mang", "xuyen_giap", "toc_do"]
            .reduce((o, k) => { if (chi[k]) o[k] = chi[k]; return o; }, {}),
          gia_ban: _gia_theo_pham(pb.gia, pc),
          ti_le_thang: _ti_le_neu_mac(state, pb, pc),
        });
      }
    }
    ra.sort((a, b) => a.cap - b.cap || _pc(b.pham_chat).he_so - _pc(a.pham_chat).he_so);
    return ra;
  }

  // Không truyền phẩm chất thì mặc món phẩm CAO NHẤT đang có — người chơi bấm
  // một lần là được đồ tốt nhất, khỏi phải tự so.
  function tl_mac(state, ma, pham_chat) {
    if (!state.trang_bi) state.trang_bi = {};
    if (!ma) {
      state.trang_bi.phap_bao = null;
      state.trang_bi.pham_chat = null;
      return { ok: true, thong_bao: ["Đã tháo pháp bảo"], chi_so: _tl_chi_so(state) };
    }
    const pb = TL_PHAP_BAO.find((x) => x.ma === ma);
    if (!pb) return { loi: "Pháp bảo không có" };
    if (!_vu_khi_hop(state, pb)) {
      return { loi: `${pb.ten} là ${TL_BAC_VU_KHI[pb.cap] || "đồ cao cấp"} — ` +
        `cảnh giới hiện tại chưa dùng được, phải sang chương sau` };
    }
    const co = state.tui_do.filter((v) => v.ten === pb.ten && (v.so || 0) > 0);
    if (!co.length) return { loi: `Không có ${pb.ten} trong túi` };
    if (pham_chat == null) {
      pham_chat = co.slice().sort((a, b) =>
        _pc(b.pham_chat).he_so - _pc(a.pham_chat).he_so)[0].pham_chat;
    }
    if (_tl_co(state, pb.ten, pham_chat) < 1) {
      return { loi: `Không có ${pb.ten} ${_pc_ten(pham_chat)} trong túi` };
    }
    state.trang_bi.phap_bao = ma;
    state.trang_bi.pham_chat = _pc(pham_chat).ma;
    _ghi_nhat_ky(state, `mặc ${pb.ten} ${_pc_ten(pham_chat)}`);
    return { ok: true, thong_bao: [`Đã mặc ${pb.ten} (${_pc_ten(pham_chat)})`],
      chi_so: _tl_chi_so(state) };
  }

  function tl_phap_bao_dang_mac(state) {
    const ma = (state.trang_bi || {}).phap_bao;
    if (!ma) return null;
    const pb = TL_PHAP_BAO.find((x) => x.ma === ma);
    return pb ? Object.assign({}, pb) : null;
  }

  function _trang_bi(state) {
    if (!state.trang_bi) state.trang_bi = {};
    for (const k of ["phap_bao", "giap", "bua", "dan"]) {
      if (state.trang_bi[k] === undefined) state.trang_bi[k] = null;
    }
    for (const k of ["pham_chat", "giap_pham_chat", "bua_pham_chat", "dan_pham_chat"]) {
      if (state.trang_bi[k] === undefined) state.trang_bi[k] = null;
    }
    return state.trang_bi;
  }

  function tl_giap_co(state) {
    const bp = _trang_bi(state);
    const ra = [];
    for (const g of TL_GIAP) {
      for (const v of state.tui_do) {
        if (v.ten !== g.ten || (v.so || 0) <= 0) continue;
        const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
        const chi = _chi_so_giap(g.ten, pc);
        ra.push({
          ma: g.ma, ten: g.ten, so: v.so, pham_chat: pc, pham_chat_ten: _pc_ten(pc),
          dang_mac: bp.giap === g.ma && (bp.giap_pham_chat || TL_PHAM_CHAT_MAC) === pc,
          mo_ta: g.mo_ta || "",
          chi_so: ["sinh_luc", "phong_thu", "toc_do"].reduce((o, k) => {
            if (chi[k]) o[k] = chi[k]; return o;
          }, {}),
          gia_ban: _gia_theo_pham(g.gia, pc),
        });
      }
    }
    return ra;
  }

  function tl_bua_co(state) {
    const bp = _trang_bi(state);
    const ra = [];
    for (const ph of TL_PHU_LUC) {
      for (const v of state.tui_do) {
        if (v.ten !== ph.ten || (v.so || 0) <= 0) continue;
        const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
        const that = _phu_theo_ten_va_pham(ph.ten, pc);
        ra.push({
          ma: ph.ma, ten: ph.ten, so: v.so, pham_chat: pc, pham_chat_ten: _pc_ten(pc),
          dang_chon: bp.bua === ph.ma && (bp.bua_pham_chat || TL_PHAM_CHAT_MAC) === pc,
          sat_thuong: that.sat_thuong, he: ph.he, mo_ta: ph.mo_ta || "",
          gia_ban: _gia_theo_pham(ph.gia, pc),
        });
      }
    }
    return ra;
  }

  function tl_dan_tran_co(state) {
    const bp = _trang_bi(state);
    const ra = [];
    for (const ct of TL_CONG_THUC) {
      if (!ct.sinh_luc) continue;
      for (const v of state.tui_do) {
        if (v.ten !== ct.ten || (v.so || 0) <= 0) continue;
        const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
        const that = _dan_theo_ten_va_pham(ct.ten, pc);
        ra.push({
          ma: ct.ma, ten: ct.ten, so: v.so, pham_chat: pc, pham_chat_ten: _pc_ten(pc),
          dang_chon: bp.dan === ct.ma && (bp.dan_pham_chat || TL_PHAM_CHAT_MAC) === pc,
          sinh_luc: that.sinh_luc, mo_ta: ct.mo_ta || "",
          gia_ban: _gia_theo_pham(ct.gia, pc),
        });
      }
    }
    return ra;
  }

  function tl_mac_o(state, o, ma, pham_chat) {
    if (o === "phap_bao") return tl_mac(state, ma, pham_chat);
    const bp = _trang_bi(state);
    if (!ma) {
      bp[o] = null;
      bp[o + "_pham_chat"] = null;
      return { ok: true, thong_bao: ["Đã bỏ chọn"], chi_so: _tl_chi_so(state) };
    }
    let g = null;
    if (o === "giap") g = TL_GIAP.find((x) => x.ma === ma);
    else if (o === "bua") g = TL_PHU_LUC.find((x) => x.ma === ma);
    else if (o === "dan") g = TL_CONG_THUC.find((x) => x.ma === ma && x.sinh_luc);
    if (!g) return { loi: "Ô trang bị không có" };
    if (_tl_co(state, g.ten, pham_chat) < 1) return { loi: `Không có ${g.ten} trong túi` };
    if (pham_chat == null) {
      pham_chat = state.tui_do.filter((v) => v.ten === g.ten)
        .sort((a, b) => _pc(b.pham_chat).he_so - _pc(a.pham_chat).he_so)[0].pham_chat;
    }
    bp[o] = ma;
    bp[o + "_pham_chat"] = _pc(pham_chat).ma;
    _ghi_nhat_ky(state, `chọn ${g.ten} ${_pc_ten(pham_chat)}`);
    return { ok: true, thong_bao: [`Đã chọn ${g.ten} (${_pc_ten(pham_chat)})`],
      chi_so: _tl_chi_so(state) };
  }

  function _tieu_hao_o(state, o) {
    const bp = _trang_bi(state);
    const ma = bp[o];
    if (!ma) return null;
    const pc = bp[o + "_pham_chat"];
    let g = null;
    if (o === "bua") g = TL_PHU_LUC.find((x) => x.ma === ma);
    if (o === "dan") g = TL_CONG_THUC.find((x) => x.ma === ma && x.sinh_luc);
    if (!g || _tl_co(state, g.ten, pc) < 1) {
      bp[o] = null;
      bp[o + "_pham_chat"] = null;
      return null;
    }
    const that = o === "bua" ? _phu_theo_ten_va_pham(g.ten, pc)
      : _dan_theo_ten_va_pham(g.ten, pc);
    _tl_bot(state, g.ten, 1, pc);
    bp[o] = null;
    bp[o + "_pham_chat"] = null;
    return that;
  }

  function danh_nhan_vat(state, doi_thu) {
    let cs_minh = _cs_hieu_dung(state);
    let cs_dich = _cs_cua_thu(doi_thu);
    const dong = [];
    const phu_da_dung = _tieu_hao_o(state, "bua");
    if (phu_da_dung) {
      cs_minh = Object.assign({}, cs_minh);
      cs_minh.sat_thuong_mot_lan =
        (cs_minh.sat_thuong_mot_lan || 0) + phu_da_dung.sat_thuong;
      dong.push(`Ngươi ném ${phu_da_dung.ten} — +${phu_da_dung.sat_thuong} sát thương đòn đầu`);
    }
    const dan_da_dung = _tieu_hao_o(state, "dan");
    if (dan_da_dung) {
      cs_minh = Object.assign({}, cs_minh);
      cs_minh.sinh_luc = Object.assign({}, cs_minh.sinh_luc);
      cs_minh.sinh_luc.max += dan_da_dung.sinh_luc;
      cs_minh.sinh_luc.hien += dan_da_dung.sinh_luc;
      cs_minh.mau = cs_minh.sinh_luc.max * TL_MAU_HE_SO;
      dong.push(`Ngươi uống ${dan_da_dung.ten} — +${dan_da_dung.sinh_luc} máu cho trận`);
    }
    if (doi_thu.bua_sat_thuong) {
      cs_dich = Object.assign({}, cs_dich);
      cs_dich.sat_thuong_mot_lan = doi_thu.bua_sat_thuong;
      dong.push(`${doi_thu.ten} ném một tấm phù — đòn đầu mạnh hơn`);
    }
    const hat = _hat_giong("nhv|" + doi_thu.ma + "|" + (state.canh_gioi || ""), 0);
    const tran = _mo_phong_tran(cs_minh, cs_dich, _ngau_mo_phong(hat));
    for (const d of tran.dong) dong.push(d);
    const sl = state.chi_so.sinh_luc;
    const mau_max = Math.max(1, cs_minh.mau || 1);
    const mat = TL_SINH_LUC_SAU_TRAN * (1 - tran.hp_minh / mau_max);
    sl.hien = Math.max(1, sl.hien - Math.max(1, Math.round(mat)));
    if (tran.thang && (parseInt(state.chuong, 10) || 1) >= CHUONG_CO_LINH_THACH) {
      // Đối thủ chạy được thì mang túi đi — `thuong_linh_thach: 0` là không lục được.
      const so_lt = doi_thu.thuong_linh_thach === undefined
        ? TL_TA_TU_LINH_THACH : doi_thu.thuong_linh_thach;
      if (so_lt > 0) {
        _cong_tien(state, "linh_thach", so_lt);
        dong.push(`Lục túi ${doi_thu.ten}: +${so_lt} viên linh thạch`);
      } else {
        dong.push(`${doi_thu.ten} rút lui cùng túi đồ — không lục được gì`);
      }
    }
    return { ok: true, thang: tran.thang, dong, hiep: tran.hiep,
      phu_da_dung: phu_da_dung ? phu_da_dung.ten : null };
  }


    // ---------------------------------------------------------------- trận truyện
  //
  // Trận trong truyện không tính xong ngay khi bấm lựa chọn. Người chơi đánh
  // từng hiệp, thấy máu hai bên, dùng bùa/đan và chọn đánh lại khi thua.

  function _tran_copy(x) {
    return JSON.parse(JSON.stringify(x));
  }

  function _tran_vat_trong_tui(state) {
    const ra = [];
    for (const v of state.tui_do) {
      const ten = v.ten;
      const so = parseInt(v.so || 0, 10) || 0;
      if (so <= 0) continue;
      const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
      const phu = _phu_theo_ten_va_pham(ten, pc);
      if (phu) {
        ra.push({
          loai: "bua", ten, pham_chat: pc, pham_chat_ten: _pc_ten(pc), so,
          sat_thuong: phu.sat_thuong || 0, mo_ta: phu.mo_ta || "",
        });
        continue;
      }
      const dan = _dan_theo_ten_va_pham(ten, pc);
      if (dan && dan.sinh_luc) {
        ra.push({
          loai: "dan", ten, pham_chat: pc, pham_chat_ten: _pc_ten(pc), so,
          sinh_luc: dan.sinh_luc || 0, mo_ta: dan.mo_ta || "",
        });
      }
    }
    ra.sort((a, b) => (a.loai === "bua" ? 0 : 1) - (b.loai === "bua" ? 0 : 1) ||
      _pc(b.pham_chat).he_so - _pc(a.pham_chat).he_so || a.ten.localeCompare(b.ten));
    return ra;
  }

  function _tran_view(state) {
    const b = state.tran_truyen;
    if (!b) return null;
    return {
      ten: b.ten,
      bac: b.bac,
      hp_minh: Math.max(0, parseInt(b.hp_minh || 0, 10) || 0),
      max_minh: Math.max(1, parseInt(b.max_minh || 1, 10) || 1),
      hp_dich: Math.max(0, parseInt(b.hp_dich || 0, 10) || 0),
      max_dich: Math.max(1, parseInt(b.max_dich || 1, 10) || 1),
      linh_minh: Math.max(0, parseInt(b.linh_minh || 0, 10) || 0),
      max_linh_minh: Math.max(1, parseInt(b.max_linh_minh || 1, 10) || 1),
      the_minh: Math.max(0, parseInt(b.the_minh || 0, 10) || 0),
      max_the_minh: Math.max(1, parseInt(b.max_the_minh || 1, 10) || 1),
      linh_dich: Math.max(0, parseInt(b.linh_dich || 0, 10) || 0),
      max_linh_dich: Math.max(1, parseInt(b.max_linh_dich || 1, 10) || 1),
      the_dich: Math.max(0, parseInt(b.the_dich || 0, 10) || 0),
      max_the_dich: Math.max(1, parseInt(b.max_the_dich || 1, 10) || 1),
      hiep: parseInt(b.hiep || 0, 10) || 0,
      nhat_ky: (b.nhat_ky || []).slice(),
      xong: !!b.xong,
      thang: b.thang,
      rut_lui: !!b.rut_lui,
      rut_lui_den: b.rut_lui_den || "",
      vat: _tran_vat_trong_tui(state), don_hiep: b.don_hiep || [], doi_thu: b.doi_thu || "",
      co_the_rut: !!(b.thua_den || b.rut_lui_den),
    };
  }

  function _bat_dau_tran(state, cau_hinh, doi_thu) {
    _dam_bao_chi_so(state);
    _dam_bao_ky_nang(state);
    const cs_minh = _cs_hieu_dung(state);
    const cs_dich = _cs_cua_thu(doi_thu);
    const hp_minh = Math.max(1, parseInt(cs_minh.mau || 1, 10) || 1);
    const hp_dich = Math.max(1, parseInt(cs_dich.mau || 1, 10) || 1);
    const linh_minh = Math.max(0, parseInt((cs_minh.linh_luc || {}).hien || 0, 10) || 0);
    const max_linh_minh = Math.max(1, parseInt((cs_minh.linh_luc || {}).max || 1, 10) || 1);
    const the_minh = Math.max(0, parseInt((cs_minh.the_luc || {}).hien || 0, 10) || 0);
    const max_the_minh = Math.max(1, parseInt((cs_minh.the_luc || {}).max || 1, 10) || 1);
    const linh_dich_max = Math.max(1, parseInt(doi_thu.linh_luc ||
      (8 + (doi_thu.bac || 1) * 2), 10) || 1);
    const the_dich_max = Math.max(1, parseInt(doi_thu.the_luc ||
      (8 + (doi_thu.bac || 1) * 2), 10) || 1);
    return {
      doan: state.doan_hien_tai,
      doi_thu: doi_thu.ma,
      ten: doi_thu.ten,
      bac: doi_thu.bac || 1,
      hp_minh, max_minh: hp_minh,
      hp_dich, max_dich: hp_dich,
      linh_minh, max_linh_minh,
      the_minh, max_the_minh,
      linh_dich: linh_dich_max, max_linh_dich: linh_dich_max,
      the_dich: the_dich_max, max_the_dich: the_dich_max,
      hiep: 0,
      nhat_ky: [`Trận đấu bắt đầu: ${doi_thu.ten} — Luyện Khí tầng ${doi_thu.bac || 1}`],
      xong: false,
      thang: null,
      rut_lui: false,
      minh_truoc: (cs_minh.toc_do || 0) >= (cs_dich.toc_do || 0),
      them_dich: parseInt(doi_thu.bua_sat_thuong || 0, 10) || 0,
      dan_dich: parseInt(doi_thu.dan_hoi_mau || 0, 10) || 0,
      so_dan_dich: parseInt(doi_thu.so_dan || 0, 10) || 0,
      vo_ky_dich: (doi_thu.vo_ky || []).slice(),
      phap_thuat_dich: (doi_thu.phap_thuat || []).slice(),
      buff_minh: { phong_thu: 0, phong_thu_hiep: 0 },
      buff_dich: { lam_cham: 0 },
      thang_den: cau_hinh.thang,
      thua_den: cau_hinh.thua,
      rut_lui_den: cau_hinh.rut_lui || "",
      snapshot: {
        sinh_luc: _tran_copy(state.chi_so.sinh_luc),
        linh_luc: _tran_copy(state.chi_so.linh_luc),
        the_luc: _tran_copy(state.chi_so.the_luc),
        tui_do: _tran_copy(state.tui_do),
        trang_bi: _tran_copy(state.trang_bi || {}),
      },
    };
  }

  function _tran_hoan_snapshot(state) {
    const b = state.tran_truyen || {};
    const snap = b.snapshot || {};
    _dam_bao_chi_so(state);
    if (snap.sinh_luc) state.chi_so.sinh_luc = _tran_copy(snap.sinh_luc);
    if (snap.linh_luc) state.chi_so.linh_luc = _tran_copy(snap.linh_luc);
    if (snap.the_luc) state.chi_so.the_luc = _tran_copy(snap.the_luc);
    if (snap.tui_do !== undefined) state.tui_do = _tran_copy(snap.tui_do);
    if (snap.trang_bi !== undefined) state.trang_bi = _tran_copy(snap.trang_bi);
  }

  function _tran_mat_sinh_luc(state, b) {
    const maxHp = Math.max(1, parseInt(b.max_minh || 1, 10) || 1);
    const con = Math.max(0, parseInt(b.hp_minh || 0, 10) || 0);
    const mat = TL_SINH_LUC_SAU_TRAN * (1 - con / maxHp);
    const sl = state.chi_so.sinh_luc;
    sl.hien = Math.max(1, parseInt(sl.hien, 10) - Math.max(1, Math.round(mat)));
  }

  function _tran_ket_thuc(state, b, thang, rut_lui) {
    if (b.xong) return;
    b.xong = true;
    b.thang = !!thang;
    b.rut_lui = !!rut_lui;
    _tran_mat_sinh_luc(state, b);
    _dam_bao_chi_so(state);
    if (b.linh_minh !== undefined) {
      state.chi_so.linh_luc.hien = Math.max(0, parseInt(b.linh_minh, 10) || 0);
    }
    if (b.the_minh !== undefined) {
      state.chi_so.the_luc.hien = Math.max(0, parseInt(b.the_minh, 10) || 0);
    }
    const doi_thu = TL_DOI_THU[b.doi_thu] || {};
    if (thang) {
      b.nhat_ky.push(`Ngươi thắng ${b.ten}.`);
      _ghi_nhat_ky(state, `Thắng ${b.ten} trong trận ở ${b.doan || "truyện"}`);
      if ((parseInt(state.chuong, 10) || 1) >= CHUONG_CO_LINH_THACH) {
        const so_lt = doi_thu.thuong_linh_thach === undefined
          ? TL_TA_TU_LINH_THACH : doi_thu.thuong_linh_thach;
        if (so_lt > 0) {
          _cong_tien(state, "linh_thach", so_lt);
          b.nhat_ky.push(`Lục túi ${b.ten}: +${so_lt} viên linh thạch`);
        } else {
          b.nhat_ky.push(`${b.ten} rút lui cùng túi đồ — không lục được gì`);
        }
      }
    } else if (rut_lui) {
      b.nhat_ky.push("Ngươi rút lui khỏi trận.");
    } else {
      b.nhat_ky.push(`Ngươi thua ${b.ten}.`);
    }
  }

  function _tran_chi_phi(state, loai, ma) {
    const mon = _ky_nang_theo_ma(loai, ma);
    if (!mon) return null;
    if (!state[loai] || !state[loai][ma]) return null;
    const cap = state[loai][ma];
    const idx = _chi_so_cap(cap);
    return { mon, cap, idx, cap_ten: _thanh_thuc(cap).ten };
  }

  function _tran_ky_dich(loai, ma) {
    const mon = _ky_nang_theo_ma(loai, ma);
    return mon ? { mon, cap: "so", idx: 0, cap_ten: "Sơ" } : null;
  }

  function _tran_danh_don(cs_tc, cs_pt, ngau) { const he = cs_tc.he || cs_tc.he_tan_cong || ""; let st = _sat_thuong(cs_tc, cs_pt, he); let bao_kich = false; if (ngau() * 1000 < (cs_tc.bao_kich || 0)) { st = st * 2 + (cs_tc.chi_mang || 0); bao_kich = true; } return { st, bao_kich }; } function _tran_hanh_dong_minh(state, b, cs_minh, cs_dich, hanh_dong, ten, pham_chat, ky) {
    if (hanh_dong === "danh") {
      const { st, bao_kich } = _tran_danh_don(cs_minh, cs_dich, () => _tl_ngau(state)); if (st > 0 && b.don_hiep) b.don_hiep.push({ phe: "minh", sat_thuong: st, bao_kich: !!bao_kich, loai: "thuong" });
      b.hp_dich = parseInt(b.hp_dich, 10) - st;
      b.nhat_ky.push(`Hiệp ${b.hiep}: ngươi đánh trúng, ${st} sát thương ` +
        `(địch còn ${Math.max(0, b.hp_dich)})`);
    } else if (hanh_dong === "thu") {
      b.thu = true;
      b.linh_minh = Math.min(b.max_linh_minh, parseInt(b.linh_minh, 10) + 1);
      b.nhat_ky.push(`Hiệp ${b.hiep}: ngươi thủ, giảm nửa sát thương hiệp này ` +
        `(linh lực ${b.linh_minh}/${b.max_linh_minh})`);
    } else if (hanh_dong === "bua") {
      const phu = _phu_theo_ten_va_pham(ten, pham_chat);
      _tl_bot(state, ten, 1, pham_chat);
      const st = parseInt(phu.sat_thuong || 0, 10) || 0; if (st > 0 && b.don_hiep) b.don_hiep.push({ phe: "minh", sat_thuong: st, bao_kich: false, loai: "phap_thuat" });
      b.hp_dich = parseInt(b.hp_dich, 10) - st;
      b.nhat_ky.push(`Hiệp ${b.hiep}: ngươi ném ${ten}, ${st} sát thương ` +
        `(địch còn ${Math.max(0, b.hp_dich)})`);
    } else if (hanh_dong === "dan") {
      const dan = _dan_theo_ten_va_pham(ten, pham_chat);
      _tl_bot(state, ten, 1, pham_chat);
      const hoi = parseInt(dan.sinh_luc || 0, 10) || 0; if (hoi > 0 && b.don_hiep) b.don_hiep.push({ phe: "minh", hoi_mau: hoi, loai: "hoi_mau" });
      b.hp_minh = Math.min(parseInt(b.max_minh, 10), parseInt(b.hp_minh, 10) + hoi);
      b.nhat_ky.push(`Hiệp ${b.hiep}: ngươi uống ${ten}, hồi ${hoi} máu ` +
        `(ngươi còn ${b.hp_minh})`);
    } else if (hanh_dong === "vo_ky") {
      const cost = ky.mon.the_luc[ky.idx];
      b.the_minh = Math.max(0, parseInt(b.the_minh, 10) - cost);
      const don = _tran_danh_don(cs_minh, cs_dich, () => _tl_ngau(state)); const st = Math.round(don.st *
        (ky.mon.sat_thuong[ky.idx] || 1));
      b.hp_dich = parseInt(b.hp_dich, 10) - st; if (st > 0 && b.don_hiep) b.don_hiep.push({ phe: "minh", sat_thuong: st, bao_kich: !!don.bao_kich, loai: hanh_dong === "vo_ky" ? "vo_ky" : "phap_thuat" });
      b.nhat_ky.push(`Hiệp ${b.hiep}: ngươi dùng ${ky.mon.ten} (${ky.cap_ten}), ` +
        `${st} sát thương, -${cost} thể lực (địch còn ${Math.max(0, b.hp_dich)})`);
    } else if (hanh_dong === "phap_thuat") {
      b.linh_minh = Math.max(0, parseInt(b.linh_minh, 10) - ky.mon.linh_luc);
      if (ky.mon.sat_thuong) {
        const cs_phap = Object.assign({}, cs_minh, { he: ky.mon.he });
        const don = _tran_danh_don(cs_phap, cs_dich, () => _tl_ngau(state)); const st = Math.round(don.st *
          (ky.mon.sat_thuong[ky.idx] || 1));
        b.hp_dich = parseInt(b.hp_dich, 10) - st; if (st > 0 && b.don_hiep) b.don_hiep.push({ phe: "minh", sat_thuong: st, bao_kich: !!don.bao_kich, loai: hanh_dong === "vo_ky" ? "vo_ky" : "phap_thuat" });
        b.nhat_ky.push(`Hiệp ${b.hiep}: ngươi dùng ${ky.mon.ten} (${ky.cap_ten}), ` +
          `${st} sát thương, -${ky.mon.linh_luc} linh lực ` +
          `(địch còn ${Math.max(0, b.hp_dich)})`);
      }
      if (ky.mon.phong_thu_pct) {
        b.buff_minh.phong_thu = ky.mon.phong_thu_pct[ky.idx];
        b.buff_minh.phong_thu_hiep = ky.mon.so_hiep || 1;
        b.nhat_ky.push(`Hiệp ${b.hiep}: ${ky.mon.ten} tăng ${b.buff_minh.phong_thu}% ` +
          `phòng thủ trong ${b.buff_minh.phong_thu_hiep} hiệp`);
      }
      if (ky.mon.hoi_mau_pct) {
        const hoi = Math.round(parseInt(b.max_minh, 10) * ky.mon.hoi_mau_pct[ky.idx] / 100);
        b.hp_minh = Math.min(parseInt(b.max_minh, 10), parseInt(b.hp_minh, 10) + hoi);
        b.nhat_ky.push(`Hiệp ${b.hiep}: ${ky.mon.ten} hồi ${hoi} máu ` +
          `(ngươi còn ${b.hp_minh})`);
      }
      if (ky.mon.lam_cham) {
        b.buff_dich.lam_cham = ky.mon.lam_cham;
        b.nhat_ky.push(`Hiệp ${b.hiep}: ${ky.mon.ten} làm chậm địch ${ky.mon.lam_cham} hiệp`);
      }
    }
  }

  function _tran_hanh_dong_dich(state, b, cs_dich, cs_minh) {
    let st = 0;
    let da_ra_don = false; let loai = "thuong"; let bao_kich = false;
    if (b.hp_dich <= b.max_dich * 0.35 && b.so_dan_dich > 0 && b.dan_dich > 0) {
      const hoi = Math.min(b.max_dich - b.hp_dich, b.dan_dich);
      b.hp_dich += hoi;
      b.so_dan_dich -= 1;
      b.nhat_ky.push(`Hiệp ${b.hiep}: ${b.ten} uống đan, hồi ${hoi} máu ` +
        `(địch còn ${b.hp_dich})`);
      da_ra_don = true;
    } else if (b.them_dich > 0) {
      st = b.them_dich; loai = "phap_thuat";
      b.them_dich = 0;
      b.nhat_ky.push(`Hiệp ${b.hiep}: ${b.ten} ném một tấm phù — đòn đầu mạnh hơn`);
      da_ra_don = true;
    } else if (b.vo_ky_dich.length) {
      const ma = b.vo_ky_dich[0];
      const ky = _tran_ky_dich("vo_ky", ma);
      if (ky && b.the_dich >= ky.mon.the_luc[ky.idx]) {
        const cost = ky.mon.the_luc[ky.idx];
        b.the_dich -= cost;
        const don = _tran_danh_don(cs_dich, cs_minh, () => _tl_ngau(state)); bao_kich = don.bao_kich; loai = "vo_ky"; st = Math.round(don.st *
          (ky.mon.sat_thuong[ky.idx] || 1));
        b.nhat_ky.push(`Hiệp ${b.hiep}: ${b.ten} dùng ${ky.mon.ten} (${ky.cap_ten}), ` +
          `-${cost} thể lực`);
        da_ra_don = true;
      }
    } else if (b.phap_thuat_dich.length) {
      const ma = b.phap_thuat_dich[0];
      const ky = _tran_ky_dich("phap_thuat", ma);
      if (ky && b.linh_dich >= ky.mon.linh_luc) {
        b.linh_dich -= ky.mon.linh_luc;
        if (ky.mon.sat_thuong) {
          const cs_phap = Object.assign({}, cs_dich, { he: ky.mon.he });
          const don = _tran_danh_don(cs_phap, cs_minh, () => _tl_ngau(state)); bao_kich = don.bao_kich; loai = "phap_thuat"; st = Math.round(don.st *
            (ky.mon.sat_thuong[ky.idx] || 1));
        } else if (ky.mon.hoi_mau_pct) {
          const hoi = Math.round(b.max_dich * ky.mon.hoi_mau_pct[ky.idx] / 100);
          b.hp_dich = Math.min(b.max_dich, b.hp_dich + hoi);
          b.nhat_ky.push(`Hiệp ${b.hiep}: ${b.ten} dùng ${ky.mon.ten}, hồi ${hoi} máu`);
        }
        b.nhat_ky.push(`Hiệp ${b.hiep}: ${b.ten} dùng ${ky.mon.ten}, ` +
          `-${ky.mon.linh_luc} linh lực`);
        da_ra_don = true;
      }
    }
    if (!da_ra_don) {
      const don = _tran_danh_don(cs_dich, cs_minh, () => _tl_ngau(state)); st = don.st; bao_kich = don.bao_kich; loai = "thuong";
    }
    if (st > 0) {
      if (b.thu) st = Math.round(st * 0.5);
      if (b.buff_minh.phong_thu_hiep > 0) {
        st = Math.round(st * (1 - b.buff_minh.phong_thu / 100));
      }
      b.hp_minh = parseInt(b.hp_minh, 10) - st; if (b.don_hiep) b.don_hiep.push({ phe: "dich", sat_thuong: st, bao_kich: !!bao_kich, loai });
      b.nhat_ky.push(`Hiệp ${b.hiep}: ${b.ten} đánh trúng, ${st} sát thương ` +
        `(ngươi còn ${Math.max(0, b.hp_minh)})`);
    }
    b.thu = false;
    if (b.buff_minh.phong_thu_hiep > 0) b.buff_minh.phong_thu_hiep -= 1;
    if (b.buff_dich.lam_cham > 0) b.buff_dich.lam_cham -= 1;
  }

  function _tran_luot(state, b, hanh_dong, ten, pham_chat, ma_ky) {
    if (b.xong) return { loi: "Trận đã kết thúc" };
    if (["danh", "thu", "bua", "dan", "vo_ky", "phap_thuat"].indexOf(hanh_dong) < 0) {
      return { loi: "Hành động không hợp lệ trong trận" };
    }
    const doi_thu = TL_DOI_THU[b.doi_thu];
    if (!doi_thu) return { loi: "Không tìm thấy đối thủ của trận" };
    const cs_minh = _cs_hieu_dung(state);
    const cs_dich = _cs_cua_thu(doi_thu);
    let ky = null;

    if (hanh_dong === "bua") {
      if (!ten) return { loi: "Chưa chọn bùa" };
      const phu = _phu_theo_ten_va_pham(ten, pham_chat);
      if (!phu || _tl_co(state, ten, pham_chat) < 1) return { loi: `Không có ${ten} trong túi` };
    } else if (hanh_dong === "dan") {
      if (!ten) return { loi: "Chưa chọn đan" };
      const dan = _dan_theo_ten_va_pham(ten, pham_chat);
      if (!dan || !dan.sinh_luc || _tl_co(state, ten, pham_chat) < 1) {
        return { loi: `Không có ${ten} trong túi` };
      }
      if (parseInt(b.hp_minh, 10) >= parseInt(b.max_minh, 10)) {
        return { loi: "Máu đã đầy, không cần uống đan" };
      }
    } else if (hanh_dong === "vo_ky") {
      ky = _tran_chi_phi(state, "vo_ky", ma_ky);
      if (!ky) return { loi: "Chưa học võ kỹ này" };
      const cost = ky.mon.the_luc[ky.idx];
      if (parseInt(b.the_minh, 10) < cost) {
        return { loi: `Không đủ thể lực (cần ${cost}, còn ${b.the_minh})` };
      }
    } else if (hanh_dong === "phap_thuat") {
      ky = _tran_chi_phi(state, "phap_thuat", ma_ky);
      if (!ky) return { loi: "Chưa học pháp thuật này" };
      if (parseInt(b.linh_minh, 10) < ky.mon.linh_luc) {
        return { loi: `Không đủ linh lực (cần ${ky.mon.linh_luc}, còn ${b.linh_minh})` };
      }
      if (ky.mon.hoi_mau_pct && parseInt(b.hp_minh, 10) >= parseInt(b.max_minh, 10)) {
        return { loi: "Máu đã đầy, không cần hồi" };
      }
    }

    b.hiep = (parseInt(b.hiep || 0, 10) || 0) + 1; b.don_hiep = [];
    if (hanh_dong === "thu") b.thu = true;
    const toc_dich = (cs_dich.toc_do || 0) * (b.buff_dich.lam_cham > 0 ? 0.5 : 1);
    const minh_truoc = (cs_minh.toc_do || 0) >= toc_dich;
    const thu_tu = minh_truoc ? ["minh", "dich"] : ["dich", "minh"];
    for (const ben of thu_tu) {
      if (parseInt(b.hp_minh, 10) <= 0 || parseInt(b.hp_dich, 10) <= 0) break;
      if (ben === "dich") {
        _tran_hanh_dong_dich(state, b, cs_dich, cs_minh);
      } else {
        _tran_hanh_dong_minh(state, b, cs_minh, cs_dich, hanh_dong, ten, pham_chat, ky);
      }
    }

    b.hp_minh = Math.max(0, parseInt(b.hp_minh, 10) || 0);
    b.hp_dich = Math.max(0, parseInt(b.hp_dich, 10) || 0);
    if (b.hp_dich <= 0) {
      _tran_ket_thuc(state, b, true);
    } else if (b.hp_minh <= 0) {
      _tran_ket_thuc(state, b, false);
    } else if (parseInt(b.hiep, 10) >= TL_SO_HIEP_TOI_DA) {
      const thang = (b.hp_minh / Math.max(1, b.max_minh)) >
        (b.hp_dich / Math.max(1, b.max_dich));
      b.nhat_ky.push(`Hết ${TL_SO_HIEP_TOI_DA} hiệp, xét theo máu còn lại.`);
      _tran_ket_thuc(state, b, thang);
    }
    return { ok: true };
  }

  function tl_tran_danh(state, ma_ky) {
    const b = state.tran_truyen;
    if (!b) return { loi: "Không có trận đang đánh" };
    const r = ma_ky
      ? _tran_luot(state, b, "vo_ky", null, null, ma_ky)
      : _tran_luot(state, b, "danh");
    if (r.loi) return r;
    return _goi_y(state);
  }

  function tl_tran_ky_nang(state, loai, ma) {
    const b = state.tran_truyen;
    if (!b) return { loi: "Không có trận đang đánh" };
    if (loai !== "vo_ky" && loai !== "phap_thuat") {
      return { loi: "Loại kỹ năng không hợp lệ" };
    }
    const r = _tran_luot(state, b, loai, null, null, ma);
    if (r.loi) return r;
    return _goi_y(state);
  }

  function tl_tran_thu(state) {
    const b = state.tran_truyen;
    if (!b) return { loi: "Không có trận đang đánh" };
    const r = _tran_luot(state, b, "thu");
    if (r.loi) return r;
    return _goi_y(state);
  }

  function _tran_chon_tu_danh(state, b) {
    const vat = _tran_vat_trong_tui(state);
    if (b.hp_minh < b.max_minh * 0.4) {
      const dan = vat.find((v) => v.loai === "dan");
      if (dan) return { hanh_dong: "dan", ten: dan.ten, pham_chat: dan.pham_chat };
    }
    const bua = vat.filter((v) => v.loai === "bua")
      .sort((a, c) => (c.sat_thuong || 0) - (a.sat_thuong || 0))[0];
    if (bua && b.hp_dich > b.max_dich * 0.25) {
      return { hanh_dong: "bua", ten: bua.ten, pham_chat: bua.pham_chat };
    }
    const phap_all = tl_ky_nang_cua(state).phap_thuat
      .filter((x) => x.linh_luc <= b.linh_minh);
    const phap_hoi = phap_all.find((x) => x.hoi_mau_pct);
    if (phap_hoi && b.hp_minh < b.max_minh * 0.5) {
      return { hanh_dong: "phap_thuat", ma: phap_hoi.ma };
    }
    const vo = tl_ky_nang_cua(state).vo_ky
      .filter((x) => x.the_luc <= b.the_minh)
      .sort((a, c) => (c.sat_thuong || 0) - (a.sat_thuong || 0))[0];
    if (vo) return { hanh_dong: "vo_ky", ma: vo.ma };
    const phap_dam = phap_all.filter((x) => x.sat_thuong)
      .sort((a, c) => (c.sat_thuong || 0) - (a.sat_thuong || 0))[0];
    if (phap_dam) return { hanh_dong: "phap_thuat", ma: phap_dam.ma };
    return { hanh_dong: "danh" };
  }

  function tl_tran_tu_danh(state) {
    const b = state.tran_truyen;
    if (!b) return { loi: "Không có trận đang đánh" };
    if (b.xong) return _goi_y(state);
    const chon = _tran_chon_tu_danh(state, b);
    const r = _tran_luot(state, b, chon.hanh_dong, chon.ten, chon.pham_chat, chon.ma);
    if (r.loi) return r;
    return _goi_y(state);
  }

  function tl_tran_dung(state, loai, ten, pham_chat) {
    const b = state.tran_truyen;
    if (!b) return { loi: "Không có trận đang đánh" };
    if (loai !== "bua" && loai !== "dan") return { loi: "Món dùng không hợp lệ" };
    const r = _tran_luot(state, b, loai, ten, pham_chat);
    if (r.loi) return r;
    return _goi_y(state);
  }

  function tl_tran_rut(state) {
    const b = state.tran_truyen;
    if (!b) return { loi: "Không có trận đang đánh" };
    if (b.xong) return { loi: "Trận đã kết thúc" };
    if (!b.thua_den && !b.rut_lui_den) return { loi: "Trận này không có nhánh thua" };
    _tran_ket_thuc(state, b, false, true);
    _ghi_nhat_ky(state, `Rút lui khỏi trận với ${b.ten}`);
    const kq = _goi_y(state);
    kq.thong_bao = ["Ngươi rút lui khỏi trận — không thu được chiến lợi phẩm."];
    return kq;
  }

  function tl_tran_tiep(state, lua_chon) {
    const b = state.tran_truyen;
    if (!b) return { loi: "Không có trận đang đánh" };
    if (!b.xong) return { loi: "Trận chưa kết thúc" };
    if (lua_chon === "danh_lai") {
      if (b.thang) return { loi: "Trận đã thắng, không cần đánh lại" };
      _tran_hoan_snapshot(state);
      const doi_thu = TL_DOI_THU[b.doi_thu];
      if (!doi_thu) return { loi: "Không tìm thấy đối thủ để đánh lại" };
      state.tran_truyen = _bat_dau_tran(state,
        { thang: b.thang_den, thua: b.thua_den, rut_lui: b.rut_lui_den }, doi_thu);
      const kq = _goi_y(state);
      kq.thong_bao = ["Đánh lại từ đầu — máu và đồ đã trở về như trước trận."];
      return kq;
    }
    if (lua_chon === "di") {
      const rutLui = !b.thang && !!b.rut_lui;
      const den = b.thang ? b.thang_den
        : (rutLui && b.rut_lui_den ? b.rut_lui_den : b.thua_den);
      if (!den) return { loi: "Trận này không có cảnh để đi tiếp" };
      if (!b.thang) {
        _ghi_nhat_ky(state, rutLui
          ? `Rút lui khỏi trận với ${b.ten} — không thu được chiến lợi phẩm`
          : `Thua ${b.ten} — không thu được chiến lợi phẩm`);
      }
      delete state.tran_truyen;
      _chuyen_doan(state, den);
      const kq = _goi_y(state);
      kq.thong_bao = b.thang ? ["Ngươi thắng — đi tiếp."]
        : rutLui ? ["Ngươi rút lui — đi tiếp."]
        : ["Ngươi thua — đi tiếp, không thu được chiến lợi phẩm."];
      return kq;
    }
    return { loi: "Lựa chọn sau trận không hợp lệ" };
  }

  function tl_tran_vat(state) {
    return _tran_vat_trong_tui(state);
  }

  function tl_ta_tu_ti_le(state) {
    return _ti_le_thang(state, TL_TA_TU_TANG8);
  }

  const TL_CONG_THUC = [
    {
      ma: "tu_khi_dan", ten: "Tụ Khí Đan", ngay: 1, bac: 2, linh_thach: 4, ti_le: 45,
      canh_gioi_can: "Luyện Khí",
      can: { "Nanh sói": 1, "Linh thảo": 2 }, tu_vi: 400, gia: 12,
      tu_vi_pham: [250, 400, 600, 850],
      mo_ta: "Đan dược cơ bản, tụ khí vào đan điền.",
    },
    {
      ma: "hoi_luc_dan", ten: "Hồi Lực Đan", ngay: 1, bac: 3, linh_thach: 6, ti_le: 40,
      canh_gioi_can: "Luyện Khí",
      can: { "Mật xà": 1, "Linh thảo": 1 }, sinh_luc: 12, gia: 16,
      mo_ta: "Hồi sinh lực, dùng được sau khi bị thương.",
    },
    {
      ma: "truc_co_dan", ten: "Trúc Cơ Đan", ngay: 2, bac: 6, linh_thach: 38, ti_le: 25,
      canh_gioi_can: "Trúc Cơ",
      can: { "Linh thảo": 4, "Mật xà": 2 }, tu_vi: 1500, gia: 70,
      mo_ta: "Đan nén đạo cơ, chỉ Trúc Cơ kỳ mới chịu nổi dược lực.",
    },
  ];

  // Hàng PHÀM NHÂN — chợ chương 1-2 là chợ của Thất Huyền trấn, phần lớn phải là
  // thứ người thường mua: lương thực, thuốc men, đồ rèn, vải vóc. Trước đây chợ
  // chỉ có đúng hai món phàm nhân chen giữa bốn chục món tu tiên.
  const TL_CHO_HANG = [
    { ma: "linh_thao", ten: "Linh thảo", gia: 2, so: 1, loai_hang: "nguyen_lieu",
      canh_gioi_can: "Phàm nhân",
      mo_ta: "Nguyên liệu luyện đan." },
    { ma: "banh_nuong", ten: "Bánh nướng", gia: 1, so: 1, loai_hang: "pham_nhan",
      canh_gioi_can: "Phàm nhân", dung: { sinh_luc: 3 },
      mo_ta: "Bánh nướng của bà bán ven đường. Ăn hồi 3 sinh lực." },
    { ma: "com_nam", ten: "Cơm nắm", gia: 2, so: 1, loai_hang: "pham_nhan",
      canh_gioi_can: "Phàm nhân", dung: { sinh_luc: 5 },
      mo_ta: "Cơm nắm muối vừng, lương khô của phu núi. Ăn hồi 5 sinh lực." },
    { ma: "thuoc_hoang", ten: "Thuốc hoang", gia: 4, so: 1, loai_hang: "pham_nhan",
      canh_gioi_can: "Phàm nhân", dung: { sinh_luc: 9 },
      mo_ta: "Rễ cây giã nhuyễn của lão thầy lang trong trấn. Uống hồi 9 sinh lực." },
    { ma: "ruou_gao", ten: "Rượu gạo", gia: 3, so: 1, loai_hang: "pham_nhan",
      canh_gioi_can: "Phàm nhân", dung: { sinh_luc: 4, than_niem: 1 },
      mo_ta: "Rượu nếp cái, uống cho ấm người. Hồi 4 sinh lực, +1 thần niệm." },
  ];

  // Giá BÁN lại. Mua vào rẻ hơn giá bán ra nên không lấy chợ làm máy in bạc. Đây
  // là đường biến nguyên liệu săn được thành bạc — trước đây chợ chỉ thu mà không
  // bán, nên nguyên liệu nằm chết trong túi.
  // Bán lại chỉ còn 22,5% giá mua — mua đi bán lại là lỗ, chợ không còn là máy
  // in tiền. Nguyên liệu bán theo lô: 10 món = 1 linh thạch (0,1/món).
  const TL_BAN_GIA = { "Nanh sói": 0.1, "Mật xà": 0.1, "Linh thảo": 0.1 };
  const TL_BAN_HE_SO = 0.225;
  for (const ds of [TL_PHAP_BAO, TL_GIAP, TL_CONG_THUC, TL_PHU_LUC]) {
    for (const m of ds) {
      if (TL_BAN_GIA[m.ten] === undefined) {
        TL_BAN_GIA[m.ten] = Math.max(1, Math.round(m.gia * TL_BAN_HE_SO));
      }
    }
  }
  // Hàng phàm nhân giữ giá bán cũ (1–2 bạc): vài đồng lẻ, không đáng cân bằng lại.
  for (const m of TL_CHO_HANG) {
    if (TL_BAN_GIA[m.ten] === undefined) {
      TL_BAN_GIA[m.ten] = Math.max(1, Math.floor(m.gia / 2));
    }
  }
  // Giá bán thực tế: nhân hệ số phẩm chất, cho phép số lẻ với nguyên liệu.
  function _gia_ban(gia_goc, pham_chat) {
    const v = (Number(gia_goc) || 0) * _pc(pham_chat).he_so;
    if (v < 1) return v;
    return Math.max(1, Math.round(v));
  }

  function _hat_giong(ten, ngay) {
    let h = 2166136261;
    const s = String(ten) + "|" + String(ngay);
    const b = new TextEncoder().encode(s);
    for (let i = 0; i < b.length; i++) {
      h ^= b[i];
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h >>> 0;
  }

    function _ngau_nhien(hat, buoc) {
    // Bản cũ là LCG thuần, hai bước liền nhau cho ra hai số gần như bằng nhau
    // (số sau luôn cùng nửa khoảng với số trước) — nên phẩm bám theo món và cả
    // bảng 17 món chỉ rơi ra 6 món. Nay trộn kiểu murmur3, vẫn tất định.
    let x = (hat ^ Math.imul(buoc + 1, 0x9E3779B1)) >>> 0;
    x = (x ^ (x >>> 16)) >>> 0;
    x = Math.imul(x, 0x85EBCA6B) >>> 0;
    x = (x ^ (x >>> 13)) >>> 0;
    x = Math.imul(x, 0xC2B2AE35) >>> 0;
    x = (x ^ (x >>> 16)) >>> 0;
    return x / 4294967296;
  }

  function tl_moi() {
    return { ngay_con: 0, ngay_da_dung: 0, nhat_ky: [] };
  }

  // ------------------------------------------------------------ tuổi / thọ nguyên
  // Thọ nguyên theo cảnh giới: đột phá là tăng thọ, đúng kiểu tu tiên. Đây là
  // mốc của truyện nên chỉ nâng, không bao giờ hạ.
  const THO_NGUYEN_THEO_CANH_GIOI = {
    "Phàm Nhân": 80,
    "Luyện Khí": THO_NGUYEN_LUYEN_KHI,
    "Trúc Cơ": 250,
    "Kết Đan": 500,
    "Nguyên Anh": 1000,
    "Hóa Thần": 2000,
  };

  function _tho_nguyen_theo_canh_gioi(canhGioi) {
    return THO_NGUYEN_THEO_CANH_GIOI[_canh_gioi_goc(canhGioi)] || THO_NGUYEN_LUYEN_KHI;
  }
  function _tho_nguyen(state) {
    return parseInt(state.tho_nguyen, 10) || THO_NGUYEN_LUYEN_KHI;
  }
  // Nâng thọ nguyên lên mốc cảnh giới mới; trả {cu, moi} khi có nâng.
  function _cap_nhat_tho_nguyen(state) {
    const moi = _tho_nguyen_theo_canh_gioi(state.canh_gioi);
    const cu = _tho_nguyen(state);
    if (moi <= cu) return null;
    state.tho_nguyen = moi;
    return { cu: cu, moi: moi };
  }
  // Tuổi suy ra từ số ngày đã tu hành chứ không cộng dồn tay: bản lưu cũ (tuổi
  // đứng yên ở 16) tự khớp lại, và không đường nào trôi thời gian mà quên tuổi.
  function _tuoi_chinh_xac(state) {
    const tl = state.tu_luyen;
    const ngay = tl ? Number(tl.ngay_da_dung) || 0 : 0;
    return TUOI_DAU + ngay / NGAY_MOI_NAM;
  }
  function _nam_con(state) {
    return Math.max(0, _tho_nguyen(state) - _tuoi_chinh_xac(state));
  }
  function _da_chet(state) {
    return !!state.chet;
  }
  // Tu vi cần để lên tầng kế tiếp, suy ra từ cảnh giới hiện tại.
  function _tu_vi_can(state) {
    const idx = Math.max(0, CANH_GIOI.indexOf(CANH_GIOI_CU[state.canh_gioi] || state.canh_gioi));
    if (idx < TL_TU_VI_CAN.length) return TL_TU_VI_CAN[idx];
    return Math.trunc(TL_TU_VI_CAN[TL_TU_VI_CAN.length - 1] *
      Math.pow(1.35, idx - TL_TU_VI_CAN.length + 1));
  }
  // Bản lưu cũ mang mốc tu vi cũ (100, 135...) — chuẩn hoá lại theo bảng mới.
  function _chuan_hoa_tu_vi(state) {
    if (!state.tu_vi) return;
    const can = _tu_vi_can(state);
    if (state.tu_vi.max !== can) {
      state.tu_vi.max = can;
      if (state.tu_vi.hien > can) state.tu_vi.hien = can;
    }
  }
  // Tọa hóa khi hết thọ nguyên mà chưa Trúc Cơ. Gọi sau mỗi lần thời gian trôi.
  function _kiem_tra_tho(state) {
    if (state.chet) return true;
    const tuoi = _tuoi_chinh_xac(state);
    state.tuoi = tuoi;
    if (tuoi < _tho_nguyen(state)) return false;
    state.chet = true;
    state.ket_thuc = true;
    state.nguyen_nhan_chet = "tọa hóa";
    return true;
  }

  function _tl(state) {
    if (!state.tu_luyen || typeof state.tu_luyen !== "object") {
      state.tu_luyen = tl_moi();
    }
    const tl = state.tu_luyen;
    if (tl.ngay_da_dung === undefined) tl.ngay_da_dung = 0;
    if (!tl.nhat_ky) tl.nhat_ky = [];
    if (state.tho_nguyen === undefined) state.tho_nguyen = THO_NGUYEN_LUYEN_KHI;
    _cap_nhat_tho_nguyen(state);
    state.tuoi = _tuoi_chinh_xac(state);
    tl.ngay_con = Math.max(0, Math.round(_nam_con(state) * NGAY_MOI_NAM));
    _chuan_hoa_tu_vi(state);
    return tl;
  }

  // Mỗi lần gọi là một số MỚI. Trước đây khoá theo ngay_da_dung và số dòng nhật
  // ký, mà hai thứ đó chỉ đổi khi tốn ngày — nên "Đổi con khác" (không tốn ngày)
  // trả về đúng một số, bấm 20 lần vẫn ra cùng con.
  function _tl_ngau(state) {
    const tl = _tl(state);
    const luot = tl.luot_ngau || 0;
    tl.luot_ngau = luot + 1;
    return _ngau_nhien(_hat_giong(state.ten_nhan_vat || "", tl.ngay_da_dung), luot);
  }

  function _tl_hat(state) {
    return Math.floor(_tl_ngau(state) * 0xFFFFFFFF) >>> 0;
  }

  function _chon_do_roi(state, r_loai, r_mon) {
    const tran = _tran_vu_khi(state);
    const loai = _chon_theo_ti_le(
      [{ ma: "phap_bao", ti_le: 40 }, { ma: "dan", ti_le: 35 },
        { ma: "phu_luc", ti_le: 25 }], r_loai * 100).ma;
    let ds;
    if (loai === "phap_bao") {
      ds = TL_PHAP_BAO.filter((x) => parseInt(x.cap || 1, 10) <= tran);
    } else if (loai === "dan") {
      ds = TL_CONG_THUC.slice();
    } else {
      ds = TL_PHU_LUC.slice();
    }
    if (!ds.length) return null;
    return { loai: loai, ten: ds[Math.min(ds.length - 1, Math.floor(r_mon * ds.length))].ten };
  }

  function _tl_ghi(state, viec, ngay) {
    const tl = _tl(state);
    if (ngay > 0) {
      tl.ngay_da_dung += ngay;
      state.tuoi = _tuoi_chinh_xac(state);
      tl.ngay_con = Math.max(0, Math.round(_nam_con(state) * NGAY_MOI_NAM));
    }
    tl.nhat_ky.push(`Ngày ${Math.round(tl.ngay_da_dung)}: ${viec}`);
    if (tl.nhat_ky.length > 40) tl.nhat_ky = tl.nhat_ky.slice(-40);
    if (ngay > 0) {
      _hoi_tai_nguyen(state, Math.min(100, 10 * ngay));
      if (_kiem_tra_tho(state)) {
        tl.nhat_ky.push(`☠ Thọ nguyên cạn — ${state.ten_nhan_vat} tọa hóa tại ${state.canh_gioi}.`);
      } else if (_nam_con(state) <= CANH_BAO_THO_NAM) {
        tl.nhat_ky.push(`⚠ Chỉ còn ${_nam_con(state).toFixed(1)} năm thọ nguyên — phải đột phá Trúc Cơ!`);
      }
    }
  }

  // Không còn trần ngày: chỉ cái chết mới chặn hành động.
  function _tl_con_ngay(state) {
    return !_da_chet(state);
  }

  function _tl_co(state, ten_vat, pham_chat) {
    return state.tui_do
      .filter((v) => v.ten === ten_vat && (pham_chat == null ||
        (v.pham_chat || TL_PHAM_CHAT_MAC) === pham_chat))
      .reduce((t, v) => t + (v.so || 0), 0);
  }

  function _tl_bot(state, ten_vat, so, pham_chat) {
    const ds = state.tui_do.filter((v) => v.ten === ten_vat && (pham_chat == null ||
      (v.pham_chat || TL_PHAM_CHAT_MAC) === pham_chat));
    ds.sort((a, b) => _pc(a.pham_chat).he_so - _pc(b.pham_chat).he_so);
    for (const v of ds) {
      if (so <= 0) return;
      const bot = Math.min(so, v.so || 0);
      v.so = (v.so || 0) - bot;
      so -= bot;
      if (v.so <= 0) {
        const i = state.tui_do.indexOf(v);
        if (i >= 0) state.tui_do.splice(i, 1);
      }
    }
  }

  // Save hỏng có thể trỏ tới chương không còn file — đoán `chuong + 1` thay vì ném
  // lỗi, vì hàm này chạy mỗi lần vẽ bảng tu luyện.
  function _chuong_sau_cua(chuong) {
    if (!chuong) return 1;
    if (!co_chuong(chuong)) return chuong + 1;
    return (load_chuong(chuong).ket || {}).chuong_sau || chuong + 1;
  }

  function _tl_con_suc(state) {
    const sl = state.chi_so.sinh_luc;
    return sl.hien > sl.max * 0.3;
  }

  function _tl_chi_so(state) {
    const cs = _cs_hieu_dung(state);
    const tl = _tl(state);
    const ngay_da = Math.round(tl.ngay_da_dung);
    const linh_can = _dam_bao_linh_can(state);
    return {
      linh_can,
      ngay_con: tl.ngay_con,
      ngay_da_dung: tl.ngay_da_dung,
      tuoi: Math.floor(_tuoi_chinh_xac(state)),
      tuoi_chinh_xac: _tuoi_chinh_xac(state),
      tuoi_le: Math.round((_tuoi_chinh_xac(state) % 1) * NGAY_MOI_NAM),
      tho_nguyen: _tho_nguyen(state),
      nam_con: _nam_con(state),
      canh_bao_tho: _nam_con(state) <= CANH_BAO_THO_NAM,
      chet: !!state.chet,
      thoi_gian_tu_hanh: {
        nam: Math.floor(ngay_da / NGAY_MOI_NAM),
        thang: Math.floor((ngay_da % NGAY_MOI_NAM) / NGAY_MOI_THANG),
        ngay: ngay_da % NGAY_MOI_THANG,
      },
      trong_dong: !!state.trong_dong,
      canh_gioi: state.canh_gioi,
      tran: _tran_canh_gioi(state),
      chuong: state.chuong,
      ket_thuc: !!state.ket_thuc,
      chuong_sau: _chuong_sau_cua(state.chuong),
      chuong_sau_mo: co_chuong(_chuong_sau_cua(state.chuong)),
      tu_vi: Object.assign({}, state.tu_vi),
      sinh_luc: Object.assign({}, cs.sinh_luc),
      linh_luc: Object.assign({}, cs.linh_luc),
      the_luc: Object.assign({}, cs.the_luc || cs.linh_luc),
      bac: state.bac,
      linh_thach: parseInt(state.linh_thach || 0, 10) || 0,
      tan_cong: cs.tan_cong,
      phong_thu: cs.phong_thu,
      nhat_ky: tl.nhat_ky.slice(-8),
      con_suc: _tl_con_suc(state),
    };
  }

  function tl_trang_thai(state) {
    const chi = _tl_chi_so(state);
    const viec = [];
    for (const ma of Object.keys(TL_VIEC)) {
      const v = TL_VIEC[ma];
      let duoc = !chi.chet;
      let ghi_chu = "";
      if (ma === "san" && !chi.con_suc) {
        duoc = false;
        ghi_chu = "Đang bị thương — nghỉ trước đã";
      }
      if (ma === "da_toa") {
        ghi_chu = `+${TL_TU_VI_DA_TOA} tu vi`;
        if (chi.tran && chi.canh_gioi === chi.tran) ghi_chu = "Đã chạm trần chương";
      }
      if (ma === "san") ghi_chu = ghi_chu || "Săn yêu thú, lấy nguyên liệu";
      if (ma === "luyen_dan") ghi_chu = `${TL_CONG_THUC.length} công thức`;
      if (ma === "cho") ghi_chu = `${TL_CHO_HANG.length} món bán`;
      if (ma === "uong_dan") {
        const co = tl_dan_uong_duoc(state).length;
        ghi_chu = co ? `${co} loại đan trong túi` : "Không có đan nào uống được";
        duoc = co > 0;
      }
      viec.push({ ma, ten: v.ten, ngay: v.ngay, ghi_chu, duoc });
    }
    return { chi_so: chi, viec };
  }

  function _tl_kiem_tra(state, ma_viec) {
    const v = TL_VIEC[ma_viec];
    if (!v) return { loi: "Việc không có trong động phủ" };
    if (_kiem_tra_tho(state)) return { loi: "Đã tọa hóa — không tu luyện được nữa" };
    if (state.ket_thuc) return { loi: "Chương đã khép lại — không tu luyện được nữa" };
    if (ma_viec === "san" && !_tl_con_suc(state)) {
      return { loi: "Đang bị thương nặng — nghỉ cho hồi sinh lực đã" };
    }
    return null;
  }

  // TL_TU_VI_DA_TOA là mức của linh căn khởi đầu, `he_so` là hệ số tương đối —
  // chia cho hệ số khởi đầu để 10 tu vi/ngày không bị nhân thêm lần nữa thành 6.
  function _tu_vi_da_toa(state) {
    const lc = _dam_bao_linh_can(state);
    return Math.round(TL_TU_VI_DA_TOA * lc.he_so / TL_LINH_CAN.ngu_hanh.he_so);
  }

  function tl_da_toa(state) {
    const loi = _tl_kiem_tra(state, "da_toa");
    if (loi) return loi;
    _tl_ghi(state, "đả tọa", TL_VIEC.da_toa.ngay);
    const goc = _tu_vi_da_toa(state);
    const cp = _cong_phap_cong(state);
    const them = Math.round(goc * cp.tu_vi_pct / 100);
    const tb = _ap_hieu_ung(state, { tu_vi: goc + them });
    if (them) tb.push(`Công pháp hỗ trợ: +${them} tu vi`);
    tb.push(..._hoi_tai_nguyen(state, 20));
    return {
      ok: true,
      thong_bao: tb.length ? tb : [`Tu vi +${goc}`],
      chi_so: _tl_chi_so(state),
    };
  }

  // Bế quan: đả tọa liên tục N ngày, tự dừng khi chạm trần chương hoặc sắp cạn thọ.
  function tl_be_quan(state, so_ngay) {
    if (_da_chet(state)) return { loi: "Đã tọa hóa — không tu luyện được nữa" };
    so_ngay = Math.max(1, parseInt(so_ngay, 10) || 1);
    const goc = _tu_vi_da_toa(state);
    const cp = _cong_phap_cong(state);
    const moi_ngay = goc + Math.round(goc * cp.tu_vi_pct / 100);
    const tb = [];
    let da = 0;
    let tu_vi = 0;
    for (let i = 0; i < so_ngay; i++) {
      if (_da_chet(state)) break;
      const tran = _tran_canh_gioi(state);
      if (tran && state.canh_gioi === tran && state.tu_vi.hien >= state.tu_vi.max) {
        tb.push(`Đã chạm trần chương này (${tran}) — dừng bế quan`);
        break;
      }
      if (_nam_con(state) <= CANH_BAO_THO_NAM) {
        tb.push(`⚠ Chỉ còn ${_nam_con(state).toFixed(1)} năm thọ nguyên — dừng bế quan`);
        break;
      }
      _tl_ghi(state, "bế quan", 1);
      const kq = _ap_hieu_ung(state, { tu_vi: moi_ngay });
      for (const t of kq) if (t.indexOf("ĐỘT PHÁ") >= 0 || t.indexOf("trần") >= 0) tb.push(t);
      tu_vi += moi_ngay;
      da += 1;
    }
    _hoi_tai_nguyen(state, 100);
    if (_da_chet(state)) tb.push(`☠ Thọ nguyên cạn — ${state.ten_nhan_vat} tọa hóa.`);
    return {
      ok: true,
      so_ngay: da,
      tu_vi: tu_vi,
      thong_bao: [`Bế quan ${da} ngày — tu vi +${tu_vi}`, `Tuổi ${Math.floor(state.tuoi)} / thọ ${_tho_nguyen(state)}`].concat(tb),
      chi_so: _tl_chi_so(state),
    };
  }

  // Lẩn tránh mục tiêu đang nhắm (Auto săn dùng khi bật bộ lọc): tốn nửa ngày.
  function tl_bo_qua(state) {
    if (_da_chet(state)) return { loi: "Đã tọa hóa — không săn được nữa" };
    const tl = _tl(state);
    const thu = TL_YEU_THU.find((t) => t.ma === tl.muc_tieu);
    _tl_ghi(state, "lẩn tránh yêu thú", 0.5);
    tl.muc_tieu = null;
    const sau = _tl_chon_thu(state);
    return {
      ok: true, bo_qua: true, ten: thu ? thu.ten : "",
      thong_bao: [`Lẩn tránh ${thu ? thu.ten : "yêu thú"} — tốn nửa ngày`],
      muc_tieu_sau: { ten: sau.ten, hang: sau.hang, ti_le: _ti_le_thang(state, sau) },
      chi_so: _tl_chi_so(state),
    };
  }

  // Một bước của Auto săn. UI gọi lặp mỗi ~1 giây; engine giữ luật, UI chỉ vẽ.
  function tl_auto_buoc(state, tuy_chon) {
    const tc = tuy_chon || {};
    if (_da_chet(state)) return { dung: true, ly_do: "Đã tọa hóa" };
    if (_nam_con(state) <= CANH_BAO_THO_NAM) {
      return { dung: true, ly_do: `Chốt an toàn: chỉ còn ${_nam_con(state).toFixed(1)} năm thọ nguyên` };
    }
    const t = tl_dau(state);
    if (t.loi) return { dung: true, ly_do: t.loi };
    const hang = t.tran.hang;
    const bo = (hang === "tinh_anh" && tc.bo_qua_tinh_anh) ||
      (hang === "yeu_vuong" && tc.bo_qua_yeu_vuong);
    if (bo) {
      const kq = tl_bo_qua(state);
      if (kq.loi) return { dung: true, ly_do: kq.loi };
      return { bo_qua: true, ten: kq.ten, dong: kq.thong_bao, chi_so: kq.chi_so };
    }
    const sl = state.chi_so.sinh_luc;
    if (sl.hien <= sl.max * 0.3) {
      if (!tc.tu_nghi) return { dung: true, ly_do: "Sinh lực <= 30% — dừng Auto" };
      const nghi = tl_nghi(state);
      if (nghi.loi) return { dung: true, ly_do: nghi.loi };
      return { nghi: true, dong: nghi.thong_bao, chi_so: nghi.chi_so };
    }
    const kq = tl_danh(state);
    if (kq.loi) return { dung: true, ly_do: kq.loi };
    return { danh: true, thang: kq.thang, ten: t.tran.ten, hang: hang,
      dong: kq.dong, chi_so: kq.chi_so };
  }

  function _tl_con_thua(state) {
    return (state.tu_luyen && state.tu_luyen.da_thua) ? state.tu_luyen.da_thua.slice() : [];
  }

  // Xáo một số ngẫu nhiên mà KHÔNG đụng bộ đếm luot_ngau. Dùng khi cần nhiều số
  // trong cùng một lượt; nếu gọi _tl_ngau hai lần thì mỗi lượt đổi con nhảy hai
  // bước, dãy ra xen kẽ đều đặn — nhìn như "chỉ có 2 con".
  function _tl_xao(state, hat) {
    return _ngau_nhien(hat, 7919);
  }

  // Chọn yêu thú: không gặp lại con vừa thua, hạng theo cảnh giới.
  function _tl_chon_thu(state) {
    const tl = _tl(state);
    const da_thua = _tl_con_thua(state);
    const bac_minh = CANH_GIOI.indexOf(state.canh_gioi);
    let hop = Object.keys(TL_NGUONG).filter(h => bac_minh >= TL_NGUONG[h]);
    if (!hop.length) hop = ["thuong"];
    // Bỏ con vừa đánh (dù thắng hay thua) — gặp lại y nguyên con cũ ngay lượt sau
    // là đúng cái người dùng báo là "kẹt".
    const vua = tl.vua_gap;
    const loai = da_thua.concat(vua ? [vua] : []);
    let ung_vien = TL_YEU_THU.filter(t => hop.includes(t.hang) && !loai.includes(t.ma));
    if (!ung_vien.length) {
      // Thua hết cả nhóm. Ban vĩnh viễn là sai: bảng sẽ cạn và quay lại đúng con
      // vừa thua. Cho thử lại từ đầu nhưng VẪN tránh con vừa đánh.
      tl.da_thua = [];
      ung_vien = TL_YEU_THU.filter(t => hop.includes(t.hang) && t.ma !== vua);
    }
    if (!ung_vien.length) ung_vien = TL_YEU_THU.filter(t => t.hang === "thuong" && t.ma !== vua);
    if (!ung_vien.length) ung_vien = TL_YEU_THU.slice();
    const r = _tl_ngau(state);
    const tong = hop.reduce((a, h) => a + TL_GAP[h], 0) || 1;
    let diem = r * tong;
    let chon_hang = hop[0];
    for (const h of hop) {
      diem -= TL_GAP[h];
      if (diem <= 0) { chon_hang = h; break; }
    }
    let trong_hang = ung_vien.filter(t => t.hang === chon_hang);
    if (!trong_hang.length) trong_hang = ung_vien;
    const r2 = _tl_xao(state, Math.floor(r * 4294967296));
    const tong_ts = trong_hang.reduce((a, t) => a + (t.trong_so || 100), 0) || 1;
    let diem_ts = r2 * tong_ts;
    let thu = trong_hang[0];
    for (const t of trong_hang) {
      diem_ts -= (t.trong_so || 100);
      if (diem_ts <= 0) { thu = t; break; }
    }
    tl.muc_tieu = thu.ma;
    tl.vua_gap = thu.ma;
    return thu;
  }

  function tl_san(state) {
    return tl_danh(state);
  }

  // Xem trận KHÔNG tốn ngày và KHÔNG khoá khi bị thương — chỉ đánh mới cần sức.
  function tl_dau(state) {
    if (state.ket_thuc) return { loi: "Chương đã khép lại — không tu luyện được nữa" };
    const tl = _tl(state);
    let thu = TL_YEU_THU.find(t => t.ma === tl.muc_tieu);
    if (!thu || _tl_con_thua(state).includes(tl.muc_tieu)) thu = _tl_chon_thu(state);
    return { ok: true, tran: { ma: thu.ma, ten: thu.ten, hang: thu.hang,
      bac: CANH_GIOI[thu.bac], ti_le: _ti_le_thang(state, thu),
      vat: thu.vat, so_vat: thu.so_vat } };
  }

  function tl_danh(state, so_hiep, dung_buff, dung_phu) {
    const loi = _tl_kiem_tra(state, "san");
    if (loi) return loi;
    const tl = _tl(state);
    let thu = TL_YEU_THU.find((t) => t.ma === tl.muc_tieu);
    if (!thu || _tl_con_thua(state).indexOf(tl.muc_tieu) >= 0) thu = _tl_chon_thu(state);

    let phu = null;
    let phu_pc = null;
    let phu_tu_o = false;
    if (!dung_phu) {
      phu = _tieu_hao_o(state, "bua");
      phu_tu_o = phu !== null;
    }
    if (dung_phu) {
      phu = TL_PHU_LUC.find((x) => x.ma === dung_phu);
      if (!phu) {
        // Phù nhặt trong truyện: khai trong TL_VAT_DUNG, không có phẩm chất.
        const vat = TL_VAT_DUNG.find((x) => x.sat_thuong && dung_phu === x.ten);
        if (!vat) return { loi: "Phù lục không có" };
        if (_tl_co(state, vat.ten) < 1) return { loi: `Không có ${vat.ten} trong túi` };
        phu = { ten: vat.ten, he: vat.he || "hoa", sat_thuong: vat.sat_thuong,
          pham_chat_ten: "" };
      } else {
        if (_tl_co(state, phu.ten) < 1) return { loi: `Không có ${phu.ten} trong túi` };
        // Dùng tấm phẩm CAO NHẤT đang có: ném phù là cố ý, phải mạnh nhất.
        const co_phu = state.tui_do.filter((v) => v.ten === phu.ten && (v.so || 0) > 0);
        phu_pc = co_phu.slice().sort((a, b) =>
          _pc(b.pham_chat).he_so - _pc(a.pham_chat).he_so)[0].pham_chat;
        phu = _phu_theo_ten_va_pham(phu.ten, phu_pc);
      }
    }

    _tl_ghi(state, `đánh ${thu.ten}`, TL_VIEC.san.ngay);
    const dong = [];
    let cs_minh = _cs_hieu_dung(state);
    const cs_dich = _cs_cua_thu(thu);
    if (phu) {
      cs_minh = Object.assign({}, cs_minh);
      cs_minh.tan_cong = (cs_minh.tan_cong || 0) + phu.sat_thuong;
      cs_minh.he = phu.he;
      if (!phu_tu_o) _tl_bot(state, phu.ten, 1, phu_pc);
      dong.push(`Ngươi ném ${phu.ten}${phu.pham_chat_ten ? " " + phu.pham_chat_ten : ""} — ` +
        `+${phu.sat_thuong} sát thương hệ ${_ten_he(phu.he)}`);
    }
    const dan_da_dung = _tieu_hao_o(state, "dan");
    if (dan_da_dung) {
      cs_minh = Object.assign({}, cs_minh);
      cs_minh.sinh_luc = Object.assign({}, cs_minh.sinh_luc);
      cs_minh.sinh_luc.max += dan_da_dung.sinh_luc;
      cs_minh.sinh_luc.hien += dan_da_dung.sinh_luc;
      cs_minh.mau = cs_minh.sinh_luc.max * TL_MAU_HE_SO;
      dong.push(`Ngươi uống ${dan_da_dung.ten} — +${dan_da_dung.sinh_luc} máu cho trận`);
    }

    let tran;
    let buff_da_dung = null;
    if (dung_buff) {
      const bp = _tl_buff(state);
      if ((bp[dung_buff] || 0) <= 0) {
        return { loi: "Hết lượt ra tay của người bạn đồng hành trong chương này" };
      }
      buff_da_dung = dung_buff;
      bp[dung_buff] = bp[dung_buff] - 1;
      tran = { thang: true, dong: [], hiep: 1, hp_minh: cs_minh.mau, hp_dich: 0 };
      dong.push(`${_TL_BUFF_TEN[dung_buff]} ra tay. Một đòn, ${thu.ten} gục tại chỗ.`);
    } else {
      const hat = (_hat_giong(state.ten_nhan_vat || "", 0)
        + Math.imul(tl.luot_ngau || 0, 2654435761)) >>> 0;
      tran = _mo_phong_tran(cs_minh, cs_dich, _ngau_mo_phong(hat));
      for (const d of tran.dong) dong.push(d);
    }

    const sl = state.chi_so.sinh_luc;
    const mau_max = Math.max(1, cs_minh.mau || 1);
    const mat = TL_SINH_LUC_SAU_TRAN * (1 - tran.hp_minh / mau_max);
    sl.hien = Math.max(1, sl.hien - Math.max(1, Math.round(mat)));

    let tb = [];
    if (tran.thang) {
      tb = tb.concat(_ap_hieu_ung(state, { them_vat: [{ ten: thu.vat, so: thu.so_vat }] }));
      tb = tb.concat(_ap_hieu_ung(state, { tu_vi: thu.tu_vi }));
      dong.push(`— THẮNG: ${thu.ten} gục sau ${tran.hiep} hiệp, ${thu.vat} +${thu.so_vat}, tu vi +${thu.tu_vi}`);
      // Linh thạch rơi theo TỪNG CON. Chương 1 chưa có: túi người chơi chỉ có bạc.
      if ((parseInt(state.chuong, 10) || 1) >= CHUONG_CO_LINH_THACH) {
        const [tiLe, soLt] = TL_ROI_LINH_THACH[thu.ma] || [0, 0];
        if (soLt && _tl_ngau(state) * 100 < tiLe) {
          _cong_tien(state, "linh_thach", soLt);
          tb.push(`Linh thạch +${soLt}`);
          dong.push(`Trong xác ${thu.ten} có ${soLt} viên linh thạch`);
        }
      }
      // Đồ rơi: GIEO XÚC XẮC mỗi trận, không phải "yêu vương thì chắc chắn có".
      // Trước đây tỉ lệ rơi 100% và hạt giống chỉ phụ thuộc (tên, bậc thú) nên farm
      // cùng con ra đúng một món y hệt — 2 con yêu vương ra 2 cái giáp thuẫn.
      const tlLe = TL_TI_LE_ROI[thu.hang] || TL_TI_LE_ROI.thuong;
      if (_tl_ngau(state) * 100 < tlLe.do) {
        const chiSoQuy = _tl_ngau(state) * 100 < tlLe.chi_so;
        const mon = _chon_do_roi(state, _tl_ngau(state), _tl_ngau(state));
        if (mon) {
          const pc = _pc_theo_hat(_tl_hat(state), chiSoQuy ? 3 : 0, thu.hang);
          tb = tb.concat(_ap_hieu_ung(state,
            { them_vat: [{ ten: mon.ten, so: 1, pham_chat: pc }] }));
          if (mon.loai === "phap_bao") {
            const pb = TL_PHAP_BAO.find((x) => x.ten === mon.ten);
            const chi = _chi_so_vat(pb.ten, pc);
            const dangMac = (state.trang_bi || {}).phap_bao;
            if (!dangMac && _vu_khi_hop(state, pb)) {
              tl_mac(state, pb.ma, pc);
              dong.push(`Đoạt được pháp bảo: ${pb.ten} ${_pc_ten(pc)} — ` +
                `đã tự trang bị (${_mo_ta_chi_so(chi)})`);
            } else {
              dong.push(`Đoạt được pháp bảo: ${pb.ten} ${_pc_ten(pc)} — ` +
                `trong túi, vào Săn yêu thú để đổi vũ khí`);
            }
          } else {
            dong.push(`Nhặt được: ${mon.ten} ${_pc_ten(pc)}`);
          }
        }
      }
      if ((tl.da_thua || []).indexOf(thu.ma) >= 0) {
        tl.da_thua = tl.da_thua.filter((m) => m !== thu.ma);
      }
      tl.muc_tieu = null;
    } else {
      // Thua là mất: 18% sinh lực tối đa, không còn tu vi an ủi.
      const mat_sl = Math.max(1, Math.round(sl.max * 0.18));
      sl.hien = Math.max(1, sl.hien - mat_sl);
      tl.da_thua = tl.da_thua || [];
      if (tl.da_thua.indexOf(thu.ma) < 0) tl.da_thua.push(thu.ma);
      tl.muc_tieu = null;
      dong.push(`— THUA: trọng thương, mất ${mat_sl} sinh lực (18% tối đa). ` +
        "Lượt sau sẽ gặp con khác.");
    }

    const goi_y = _tl_chon_thu(state);
    return { ok: true, thang: tran.thang, dong, thong_bao: tb, chi_so: _tl_chi_so(state),
      buff_da_dung,
      muc_tieu_sau: { ten: goi_y.ten, hang: goi_y.hang, ti_le: _ti_le_thang(state, goi_y) } };
  }

  function _ti_le_luyen_dan(state, ct) { const lc = _dam_bao_linh_can(state); const bonus = (lc.loai !== "ngu_hanh" && (lc.he === "hoa" || lc.he === "moc")) ? 5 : 0; return Math.min(100, (ct.ti_le || 0) + bonus); } function tl_cong_thuc(state) {
    const dungLt = (parseInt(state.chuong, 10) || 1) >= CHUONG_CO_LINH_THACH; const coLt = _so_tien(state, "linh_thach");
    const ra = [];
    for (const ct of TL_CONG_THUC) {
      const can = [];
      const thieu = [];
      let du = true;
      for (const ten of Object.keys(ct.can)) {
        const so = ct.can[ten];
        const co = _tl_co(state, ten);
        if (co < so) { du = false; thieu.push(`Thiếu ${ten} (cần ${so}, có ${co})`); }
        can.push({ ten, can: so, co });
      }
      const phiBac = dungLt ? 0 : ct.bac; const phiLt = dungLt ? (ct.linh_thach || 0) : 0; if (!dungLt && state.bac < phiBac) { du = false; thieu.push(`Thiếu ${phiBac - state.bac} bạc (cần ${phiBac}, có ${state.bac})`); } if (dungLt && coLt < phiLt) { du = false; thieu.push(`Thiếu ${phiLt - coLt} linh thạch (cần ${phiLt}, có ${coLt})`); }
      ra.push(Object.assign({}, ct, { can_chi_tiet: can, duoc: du, bac: phiBac, bac_hien: phiBac, linh_thach: phiLt, ti_le: _ti_le_luyen_dan(state, ct), ly_do_khoa: du ? "" : thieu.join(" · ") }));
    }
    return ra;
  }

  function tl_luyen_dan(state, ma) {
    const ct = TL_CONG_THUC.find((c) => c.ma === ma);
    if (!ct) return { loi: "Công thức không có" };
    if (!_tl_con_ngay(state, ct.ngay)) return { loi: `Không đủ ngày (cần ${ct.ngay})` };
    for (const ten of Object.keys(ct.can)) {
      if (_tl_co(state, ten) < ct.can[ten]) {
        return { loi: `Thiếu ${ten} (cần ${ct.can[ten]}, có ${_tl_co(state, ten)})` };
      }
    }
    const dungLt = (parseInt(state.chuong, 10) || 1) >= CHUONG_CO_LINH_THACH; const phiBac = dungLt ? 0 : ct.bac; const phiLt = dungLt ? (ct.linh_thach || 0) : 0; if (phiBac > 0 && state.bac < phiBac) return { loi: `Không đủ bạc (cần ${phiBac})` }; if (phiLt > 0 && _so_tien(state, "linh_thach") < phiLt) return { loi: `Không đủ linh thạch (cần ${phiLt})` };
    for (const ten of Object.keys(ct.can)) _tl_bot(state, ten, ct.can[ten]);
    if (phiBac > 0) state.bac -= phiBac; if (phiLt > 0) _tru_tien(state, "linh_thach", phiLt);
    _tl_ghi(state, `luyện ${ct.ten}`, ct.ngay);
    const tiLe = _ti_le_luyen_dan(state, ct); if (_tl_ngau(state) * 100 < tiLe) { const rPc = _tl_ngau(state) * 100; const phamChat = rPc < 70 ? "ha" : (rPc < 95 ? "trung" : "thuong"); const tenPc = _pc_ten(phamChat);
      // Ra lò thì đan NẰM TRONG TÚI, chưa cộng gì — uống mới có tác dụng.
      _ap_hieu_ung(state, { them_vat: [{ ten: ct.ten, so: 1, pham_chat: phamChat }] });
      return {
        ok: true, thanh_cong: true, pham_chat: phamChat,
        thong_bao: [`Ra lò ${ct.ten} (${tenPc})! Đan đã vào túi — uống mới có tác dụng.`],
        chi_so: _tl_chi_so(state),
      };
    }
    return {
      ok: true, thanh_cong: false,
      ...((_tl_ngau(state) * 100 < 15) ? (() => { const tt = 2 + Math.floor(_tl_ngau(state) * 3); if (state.chi_so && state.chi_so.sinh_luc) state.chi_so.sinh_luc.hien = Math.max(1, state.chi_so.sinh_luc.hien - tt); return { no_lo: true, ton_thuong: tt, thong_bao: [`Nổ lò! Mẻ ${ct.ten} hỏng — mất nguyên liệu, tổn thương ${tt} sinh lực.`] }; })() : { no_lo: false, thong_bao: [`Mẻ ${ct.ten} hỏng — mất nguyên liệu và chi phí.`] }), chi_so: _tl_chi_so(state),
    };
  }

  function tl_cho(state) {
    // Luật cảnh giới: chợ không bày món vượt trần hiệu dụng (trần chương và
    // cảnh giới người chơi — xem `_tran_canh_gioi_hieu_dung`).
    const ra = TL_CHO_HANG.filter((h) => _hop_canh_gioi(h, state))
      .map((h) => Object.assign({}, h));
    for (const h of ra) h.tien = _tien_cua(state, h.loai_hang);
    for (const g of TL_GIAP) {
      if (!_hop_canh_gioi(g, state)) continue;
      for (const pcx of TL_PHAM_CHAT.filter(
        (x) => _pham_cho_duoc(state.chuong).includes(x.ma))) {
        const chi = _chi_so_giap(g.ten, pcx.ma);
        ra.push({ ma: g.ma + "|" + pcx.ma, ma_goc: g.ma, ten: g.ten,
          gia: _gia_theo_pham(g.gia, pcx.ma), so: 1, mo_ta: g.mo_ta || "",
          la_giap: true, loai_hang: "giap",
          canh_gioi_can: _canh_gioi_goc(g.canh_gioi_can),
          pham_chat: pcx.ma, pham_chat_ten: pcx.ten,
          tien: _tien_cua(state, "giap"),
          chi_so: ["sinh_luc", "phong_thu", "toc_do"].reduce((o, k) => {
            if (chi[k]) o[k] = chi[k]; return o;
          }, {}) });
      }
    }
    // Đan và phù lục: bày đủ bốn phẩm như pháp bảo, để phẩm chất có ý nghĩa thật.
    for (const [ds, loai] of [[TL_CONG_THUC, "dan"], [TL_PHU_LUC, "phu_luc"]]) {
      for (const m of ds.filter((x) => _hop_canh_gioi(x, state))) {
        for (const pcx of TL_PHAM_CHAT.filter(
          (x) => _pham_tieu_hao(state).includes(x.ma))) {
          const that = _nhan_chi_so(m, pcx.ma, _CS_TIEU_HAO);
          const hieu = {};
          for (const k of _CS_TIEU_HAO) if (that[k]) hieu[k] = that[k];
          ra.push({ ma: m.ma + "|" + pcx.ma, ma_goc: m.ma, ten: m.ten,
            gia: _gia_theo_pham(m.gia || 0, pcx.ma) || 1, so: 1,
            mo_ta: m.mo_ta || "", la_phap_bao: false, loai_hang: loai,
            canh_gioi_can: _canh_gioi_goc(m.canh_gioi_can),
            pham_chat: pcx.ma, pham_chat_ten: pcx.ten,
            tien: _tien_cua(state, loai), chi_so: hieu });
        }
      }
    }
    for (const pb of TL_PHAP_BAO) {
      if (state && !_vu_khi_hop(state, pb)) continue;
      if (!_hop_canh_gioi(pb, state)) continue;
      // Đồ phàm nhân bày đủ bốn phẩm; đồ tu tiên chỉ phẩm thấp, phẩm cao phải săn.
      for (const pc of TL_PHAM_CHAT.filter((x) => _pham_cho_duoc(state.chuong).includes(x.ma))) {
        const chi = _chi_so_vat(pb.ten, pc.ma);
        ra.push({ ma: pb.ma + "|" + pc.ma, ma_goc: pb.ma, ten: pb.ten,
          gia: _gia_theo_pham(pb.gia, pc.ma), so: 1, mo_ta: pb.mo_ta,
          la_phap_bao: true, cap: pb.cap, bac_ten: TL_BAC_VU_KHI[pb.cap] || "?",
          canh_gioi_can: _canh_gioi_goc(pb.canh_gioi_can),
          loai_hang: "phap_bao",
          pham_chat: pc.ma, pham_chat_ten: pc.ten,
          tien: _tien_cua(state, "phap_bao"),
          chi_so: ["tan_cong", "phong_thu", "bao_kich", "chi_mang", "xuyen_giap", "toc_do"]
            .reduce((o, k) => { if (chi[k]) o[k] = chi[k]; return o; }, {}) });
      }
    }

    // Kỹ năng: Hoàng/Huyền bán thật; Địa/Thiên chỉ hiện ô ????.
    if ((parseInt(state.chuong, 10) || 1) >= 2) {
      for (const [loai, ds] of [["cong_phap", TL_CONG_PHAP],
        ["vo_ky", TL_VO_KY], ["phap_thuat", TL_PHAP_THUAT]]) {
        for (const mon of ds) {
          if (!mon.ban) continue;
          if (!_hop_canh_gioi({ canh_gioi_can: mon.canh_gioi }, state)) continue;
          ra.push({ ma: "ky|" + loai + "|" + mon.ma, ma_goc: mon.ma, ten: mon.ten,
            loai_hang: loai, gia: _gia_hoc(mon.pham), so: 1,
            mo_ta: mon.mo_ta || "", pham_giai: mon.pham,
            pham_giai_ten: _pham_giai(mon.pham).ten,
            canh_gioi_can: mon.canh_gioi,
            tien: "linh_thach" });
        }
        for (const pham of ["dia", "thien"]) {
          ra.push({ ma: "an|" + loai + "|" + pham, an: true, ten: "????",
            loai_hang: loai, gia: null, so: 0, mo_ta: "Không có thông tin",
            tien: "linh_thach" });
        }
      }
    }
    return ra;
  }

  function tl_mua(state, ma) {
    const ma_str = String(ma || "");
    if (ma_str.startsWith("an|")) return { loi: "Không có thông tin" };
    if (ma_str.startsWith("ky|")) {
      const [, loai, ma_ky] = ma_str.split("|");
      const mon = _ky_nang_theo_ma(loai, ma_ky);
      if (!mon) return { loi: "Kỹ năng không có" };
      if (!mon.ban) return { loi: `${mon.ten} không bán ở phường thị` };
      if (!_hop_canh_gioi({ canh_gioi_can: mon.canh_gioi }, state)) {
        return { loi: `${mon.ten} cần ${mon.canh_gioi} mới học được` };
      }
      if (state[loai] && state[loai][ma_ky]) return { loi: `Đã học ${mon.ten}` };
      const gia = _gia_hoc(mon.pham);
      if (_so_tien(state, "linh_thach") < gia) {
        return { loi: `Không đủ linh thạch (cần ${gia}, có ${_so_tien(state, "linh_thach")})` };
      }
      _tru_tien(state, "linh_thach", gia);
      const hoc = _hoc_ky_nang(state, loai, ma_ky);
      if (hoc.loi) return hoc;
      return { ok: true, thong_bao: [`Mua ${mon.ten} (-${gia} linh thạch)`].concat(hoc.thong_bao),
        chi_so: _tl_chi_so(state) };
    }
    const [ma_goc, pc_raw] = ma_str.split("|");
    let pc = pc_raw || null;
    let hang = TL_CHO_HANG.find((h) => h.ma === ma_goc);
    if (hang && !_hop_canh_gioi(hang, state)) {
      return { loi: `${hang.ten} là đồ ${_canh_gioi_goc(hang.canh_gioi_can)} — ` +
        "chương này chưa với tới" };
    }
    if (!hang) {
      // Chợ bày bán pháp bảo nhưng tl_mua chỉ tra TL_CHO_HANG → bày mà không mua được.
      const pb = TL_PHAP_BAO.find((x) => x.ma === ma_goc);
      if (pb) {
        // Luật cảnh giới đứng TRƯỚC luật bậc: Luyện Khí không mua được linh khí
        // của Trúc Cơ, dù sang chương nào đi nữa.
        if (!_hop_canh_gioi(pb, state)) {
          return { loi: `${pb.ten} là ${TL_BAC_VU_KHI[pb.cap] || "đồ cao cấp"} của ` +
            `${_canh_gioi_goc(pb.canh_gioi_can)} kỳ — cảnh giới hiện tại chưa dùng được` };
        }
        if (!_vu_khi_hop(state, pb)) {
          return { loi: `Chợ vùng này không bán ${pb.ten} — đó là ` +
            `${TL_BAC_VU_KHI[pb.cap] || "đồ cao cấp"}, phải sang chương sau` };
        }
        pc = _pc_mua(pc, _pham_cho_duoc(state.chuong));
        if (!_pham_cho_duoc(state.chuong).includes(pc)) {
          return { loi: `Chợ chỉ bán ${pb.ten} phẩm thấp — ` +
            `muốn ${_pc_ten(pc)} thì phải săn yêu vương mà đoạt` };
        }
        hang = { ma: pb.ma, ten: pb.ten, gia: _gia_theo_pham(pb.gia, pc), so: 1,
          pham_chat: pc };
      }
      if (!hang) {
        const g = TL_GIAP.find((x) => x.ma === ma_goc);
        if (g) {
          if (!_hop_canh_gioi(g, state)) {
            return { loi: `${g.ten} là đồ ${_canh_gioi_goc(g.canh_gioi_can)} — ` +
              "chương này chưa với tới" };
          }
          pc = _pc_mua(pc, _pham_cho_duoc(state.chuong));
          if (!_pham_cho_duoc(state.chuong).includes(pc)) {
            return { loi: `Phường thị chỉ bán ${g.ten} tới thượng phẩm — ` +
              `muốn ${_pc_ten(pc)} thì phải săn yêu vương mà đoạt` };
          }
          hang = { ma: g.ma, ten: g.ten, gia: _gia_theo_pham(g.gia, pc), so: 1,
            pham_chat: pc, loai_hang: "giap" };
        }
      }
      if (!hang) {
        // Đan và phù lục cũng bày bán theo phẩm — trước đây phù lục không có cách
        // nào kiếm ra nên người chơi chỉ thấy chúng trong bảng dữ liệu.
        for (const ds of [TL_CONG_THUC, TL_PHU_LUC]) {
          const m = ds.find((x) => x.ma === ma_goc);
          if (m && !_hop_canh_gioi(m, state)) {
            return { loi: `${m.ten} là đồ ${_canh_gioi_goc(m.canh_gioi_can)} — ` +
              "chương này chưa với tới" };
          }
          if (m) {
            const choPhep = _pham_tieu_hao(state);
            pc = _pc_mua(pc, choPhep);
            if (!choPhep.length) {
              return { loi: `Chợ thị trấn này không bán ${m.ten} — ` +
                "đan dược, phù lục là đồ tu tiên, phải tự luyện hoặc săn mà kiếm" };
            }
            if (!choPhep.includes(pc)) {
              return { loi: `Chợ vùng này chỉ bán ${m.ten} phẩm thấp — ` +
                `muốn ${_pc_ten(pc)} thì phải luyện hoặc săn mà kiếm` };
            }
            hang = { ma: m.ma, ten: m.ten, gia: _gia_theo_pham(m.gia || 1, pc), so: 1,
              pham_chat: pc };
            break;
          }
        }
      }
      if (!hang) return { loi: "Món này không bán" };
    }
    if (!_tl_con_ngay(state, TL_VIEC.cho.ngay)) return { loi: "Không đủ ngày" };
    const vi = _tien_cua(state, hang.loai_hang);
    if (_so_tien(state, vi) < hang.gia) {
      return { loi: `Không đủ ${_ten_tien(vi)} (cần ${hang.gia}, có ${_so_tien(state, vi)})` };
    }
    _tru_tien(state, vi, hang.gia);
    _tl_ghi(state, `mua ${hang.ten}`, TL_VIEC.cho.ngay);
    const vat = { ten: hang.ten, so: hang.so };
    if (hang.pham_chat) vat.pham_chat = hang.pham_chat;
    _ap_hieu_ung(state, { them_vat: [vat] });
    return { ok: true, thong_bao: [`Mua ${hang.ten} (-${hang.gia} ${_ten_tien(vi)})`],
      chi_so: _tl_chi_so(state) };
  }

  function tl_ban(state, ten, so, pham_chat) {
    so = Math.max(1, parseInt(so, 10) || 1);
    if (state.ket_thuc) return { loi: "Chương đã khép lại — không tu luyện được nữa" };
    const gia_goc = TL_BAN_GIA[ten];
    if (gia_goc === undefined) return { loi: `Chợ không thu ${ten}` };
    if (!_tl_con_ngay(state, TL_VIEC.cho.ngay)) return { loi: "Không đủ ngày" };
    const co = _tl_co(state, ten, pham_chat);
    if (co < so) return { loi: `Không đủ ${ten} (cần ${so}, có ${co})` };
    // Bán đồ ĐANG MẶC thì chỉ số mất ngay, không được giữ mã cũ trong trang_bi.
    const bp = state.trang_bi || {};
    const dangMac = TL_PHAP_BAO.find((x) => x.ma === bp.phap_bao);
    let thao = "";
    if (dangMac && dangMac.ten === ten &&
        _tl_co(state, ten, bp.pham_chat) <= so) {
      bp.phap_bao = null;
      bp.pham_chat = null;
      thao = ` (đã tháo ${ten} đang mặc)`;
    }
    const dangGiap = TL_GIAP.find((x) => x.ma === bp.giap);
    if (dangGiap && dangGiap.ten === ten &&
        _tl_co(state, ten, bp.giap_pham_chat) <= so) {
      bp.giap = null;
      bp.giap_pham_chat = null;
      thao += ` (đã tháo ${ten} đang mặc)`;
    }
    const don_gia = _gia_ban(gia_goc, pham_chat);
    const tien = Math.floor(don_gia * so);
    if (tien < 1) {
      return { loi: `Chợ chỉ thu ${ten} theo lô 10 món (10 món = 1 linh thạch)` };
    }
    _tl_ghi(state, `bán ${ten} x${so}`, TL_VIEC.cho.ngay);
    _tl_bot(state, ten, so, pham_chat);
    const vi = _vi_ban(state, ten);
    _cong_tien(state, vi, tien);
    return { ok: true, thong_bao: [`Bán ${ten} x${so} (+${tien} ${_ten_tien(vi)})${thao}`],
      chi_so: _tl_chi_so(state) };
  }

  // Những thứ trong túi mà chợ thu, kèm giá — để giao diện hiện trước khi bấm.
  // Thông tin đầy đủ của MỘT vật phẩm để người chơi bấm vào xem: nó là gì, dùng
  // làm gì, đang mặc hay không, chỉ số, giá bán.
  function tl_vat_chi_tiet(state, ten, pham_chat) {
    if (!ten) return { loi: "Không có vật phẩm" };
    const bp = state.trang_bi || {};
    const v = (state.tui_do || []).find((x) => x.ten === ten &&
      (pham_chat == null || (x.pham_chat || TL_PHAM_CHAT_MAC) === pham_chat));
    if (!v) return { loi: `Không có ${ten} trong túi` };

    const ra = { ten: ten, so: v.so || 0, pham_chat: v.pham_chat || null,
      pham_chat_ten: v.pham_chat ? _pc_ten(v.pham_chat) : null,
      trang_thai: v.trang_thai, dang_mac: false, loai: "khac",
      cong_dung: "", chi_so: {}, gia_ban: null, dung_duoc: [] };

    const pb = TL_PHAP_BAO.find((x) => x.ten === ten);
    if (pb) {
      const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
      const chi = _chi_so_vat(ten, pc);
      Object.assign(ra, {
        loai: "phap_bao", cap: pb.cap, cap_ten: TL_BAC_VU_KHI[pb.cap] || "?",
        he: pb.he, mo_ta: pb.mo_ta || "",
        cong_dung: "Mặc để cộng chỉ số khi đánh. Chỉ mặc được MỘT món.",
        chi_so: ["tan_cong", "phong_thu", "bao_kich", "chi_mang", "xuyen_giap", "toc_do"]
          .reduce((o, k) => { if (chi[k]) o[k] = chi[k]; return o; }, {}),
        gia_ban: _gia_theo_pham(pb.gia, pc),
        dang_mac: bp.phap_bao === pb.ma && (bp.pham_chat || TL_PHAM_CHAT_MAC) === pc,
        dung_duoc: ["mặc"],
      });
      if (!_vu_khi_hop(state, pb)) {
        ra.dung_duoc = [];
        ra.khoa = `${TL_BAC_VU_KHI[pb.cap] || "đồ cao cấp"} — cảnh giới hiện tại chưa dùng được`;
      }
      return ra;
    }
    const g = TL_GIAP.find((x) => x.ten === ten);
    if (g) {
      const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
      const chi = _chi_so_giap(ten, pc);
      Object.assign(ra, {
        loai: "giap", mo_ta: g.mo_ta || "",
        cong_dung: "Mặc vào ô Giáp để cộng máu và phòng thủ khi đánh.",
        chi_so: ["sinh_luc", "phong_thu", "toc_do"].reduce((o, k) => {
          if (chi[k]) o[k] = chi[k]; return o;
        }, {}),
        gia_ban: _gia_theo_pham(g.gia, pc),
        dang_mac: bp.giap === g.ma && (bp.giap_pham_chat || TL_PHAM_CHAT_MAC) === pc,
        dung_duoc: ["mặc"],
      });
      return ra;
    }
    const ct = TL_CONG_THUC.find((c) => c.ten === ten);
    if (ct) {
      const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
      const that = _dan_theo_ten_va_pham(ten, pc);
      const goc = ["tu_vi", "sinh_luc"].reduce((o, k) => { if (ct[k]) o[k] = ct[k]; return o; }, {});
      Object.assign(ra, {
        loai: "dan", mo_ta: ct.mo_ta || "",
        cong_dung: "Uống để nhận hiệu ứng ngay, không tốn ngày. " +
          `${_pc_ten(pc)} cho hiệu ứng mạnh hơn.`,
        chi_so: ["tu_vi", "sinh_luc"].reduce((o, k) => { if (that[k]) o[k] = that[k]; return o; }, {}),
        gia_ban: _gia_theo_pham(TL_BAN_GIA[ten] || 1, pc),
        dung_duoc: ["uống"],
      });
      if (JSON.stringify(goc) !== JSON.stringify(ra.chi_so)) ra.chi_so_goc = goc;
      return ra;
    }
    const phu = TL_PHU_LUC.find((x) => x.ten === ten);
    if (phu) {
      const pc = v.pham_chat || TL_PHAM_CHAT_MAC;
      const that = _phu_theo_ten_va_pham(ten, pc);
      Object.assign(ra, {
        loai: "phu_luc", he: phu.he, mo_ta: phu.mo_ta || "",
        cong_dung: "Chọn ở ô Bùa trước khi đánh: cộng sát thương đòn đầu, dùng là mất.",
        chi_so: { sat_thuong: that.sat_thuong },
        gia_ban: _gia_theo_pham(TL_BAN_GIA[ten] || 1, pc),
        dung_duoc: ["chọn cho trận tới"],
      });
      if (that.sat_thuong !== phu.sat_thuong) ra.chi_so_goc = { sat_thuong: phu.sat_thuong };
      return ra;
    }
    const vat = TL_VAT_DUNG.find((x) => x.ten === ten);
    if (vat && vat.sinh_luc) {
      Object.assign(ra, { loai: "vat_dung", mo_ta: vat.mo_ta || "",
        cong_dung: vat.mo_ta, chi_so: { sinh_luc: vat.sinh_luc },
        gia_ban: null, dung_duoc: ["uống"] });
      return ra;
    }
    if (vat) {
      Object.assign(ra, { loai: "vat_dung", mo_ta: vat.mo_ta || "", he: vat.he,
        cong_dung: "Chọn ở ô Phù lục trước khi đánh — cộng sát thương một trận, " +
          "dùng là mất.",
        chi_so: { sat_thuong: vat.sat_thuong }, gia_ban: null,
        dung_duoc: ["chọn cho trận tới"] });
      return ra;
    }
    const cot = TL_VAT_COT_TRUYEN.find((x) => x.ten === ten);
    if (cot) {
      Object.assign(ra, { cong_dung: cot.cong_dung, loai: "cot_truyen",
        gia_ban: null, dung_duoc: [] });
      return ra;
    }
    Object.assign(ra, {
      cong_dung: "Nguyên liệu — bán lấy linh thạch hoặc dùng để luyện đan.",
      gia_ban: TL_BAN_GIA[ten] === undefined ? null : TL_BAN_GIA[ten],
      tien_ban: _vi_ban(state, ten),
      dung_duoc: ["bán"],
    });
    return ra;
  }
  function tl_vut_bo(state, ten, so, pham_chat) {
    const pc = pham_chat || null;
    if (!state || !Array.isArray(state.tui_do)) {
      return { loi: `Không có ${ten} trong túi` };
    }
    const hien_co = _tl_co(state, ten, pc);
    if (hien_co <= 0) {
      return { loi: `Không có ${ten} trong túi` };
    }
    let so_vut;
    if (so === undefined || so === null || so === "") {
      so_vut = hien_co;
    } else {
      const n = parseInt(so, 10);
      so_vut = Number.isNaN(n) ? hien_co : Math.max(1, Math.min(hien_co, n));
    }
    _tl_bot(state, ten, so_vut, pc);
    return { thong_bao: ["Đã vứt bỏ " + so_vut + " " + ten] };
  }

  function tl_ban_duoc(state) {
    const ra = [];
    for (const v of (state.tui_do || [])) {
      const ten = v.ten, so = v.so || 0;
      const gia_goc = TL_BAN_GIA[ten];
      if (gia_goc !== undefined && so > 0) {
        const giaDonVi = _gia_ban(gia_goc, v.pham_chat);
        const buoc = giaDonVi > 0 && giaDonVi < 1 ? Math.ceil(1 / giaDonVi) : 1;
        const gia = giaDonVi > 0 && giaDonVi < 1 ? Math.round(giaDonVi * buoc) : giaDonVi;
        ra.push({ ten: ten, so: so, gia: gia, buoc: buoc,
          tien: _vi_ban(state, ten),
          pham_chat: v.pham_chat,
          pham_chat_ten: v.pham_chat ? _pc_ten(v.pham_chat) : null });
      }
    }
    return ra;
  }

  function tl_nghi(state) {
    if (!_tl_con_ngay(state, 1)) return { loi: "Không còn ngày để nghỉ" };
    _tl_ghi(state, "nghỉ cho hồi sức", 1);
    const tb = _ap_hieu_ung(state, { sinh_luc: 12 });
    tb.push(..._hoi_tai_nguyen(state, 50));
    return { ok: true, thong_bao: ["Nghỉ một ngày."].concat(tb), chi_so: _tl_chi_so(state) };
  }

  function vao_dong(state) {
    if (state.ket_thuc) return { loi: "Chương đã khép lại — không tu luyện được nữa" };
    if (!state.mo_tu_luyen) {
      return { loi: "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện" };
    }
    state.trong_dong = true;
    return Object.assign({ ok: true }, tl_trang_thai(state));
  }

  function ra_dong(state) {
    state.trong_dong = false;
    _ghi_nhat_ky(state, `Xuất động (tu vi ${state.tu_vi.hien}, ${state.canh_gioi})`);
    const kq = state.ket_thuc ? _man_ket_chuong(state) : _goi_y(state);
    kq.thong_bao = [`Xuất động: ${state.canh_gioi}, tu vi ${state.tu_vi.hien}`];
    return kq;
  }


  function _zero_he() {
    const o = {};
    for (const h of HE_PHAP) o[h] = 0;
    return o;
  }

  function _saoChepSau(x) {
    return typeof structuredClone === "function"
      ? structuredClone(x)
      : JSON.parse(JSON.stringify(x));
  }

  function _now() {
    // Giống Python datetime.now().isoformat(timespec="seconds")
    const d = new Date();
    const p = (n) => String(n).padStart(2, "0");
    return (
      d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate()) +
      "T" + p(d.getHours()) + ":" + p(d.getMinutes()) + ":" + p(d.getSeconds())
    );
  }

  // ---------------------------------------------------------------- dữ liệu
  let _xt = null;
  const _chuong = {};

  function napXuatThan(o) {
    _xt = o;
  }

  let _tinh_cach = null;

  function napTinhCach(o) {
    _tinh_cach = o;
  }

  function load_tinh_cach() {
    if (!_tinh_cach) throw new Error("Chưa nạp tinh_cach.json (gọi napTinhCach trước)");
    return _tinh_cach;
  }

  function tinh_cach_cua(ten) {
    for (const n of load_tinh_cach().nhan_vat) {
      if (n.ten === ten) return n;
    }
    return null;
  }

  function napChuong(so, o) {
    const loi = kiem_chuong(o);
    if (loi.length) {
      throw new Error(`chuong${so}.json hỏng: ` + loi.slice(0, 5).join("; "));
    }
    o._theo_id = {};
    for (const d of o.doan) o._theo_id[d.id] = d;
    _chuong[so] = o;
  }

  function load_xuat_than() {
    if (!_xt) throw new Error("Chưa nạp xuat_than.json (gọi napXuatThan trước)");
    return _xt;
  }

  function ds_xuat_than(ke_ca_an) {
    return load_xuat_than().nhom.filter((n) => ke_ca_an || !n.an);
  }

  function _khong_dau(s) {
    return String(s || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/đ/g, "d");
  }

  function nhan_dien_xuat_than(xuat_than) {
    const t = _khong_dau(xuat_than);
    for (const n of load_xuat_than().nhom) {
      if (n.an) continue;
      for (const tk of n.tu_khoa || []) {
        if (t.includes(_khong_dau(tk))) return n.ma;
      }
    }
    return "mon_phai";
  }

  function doan_dau_cua(nhom, so_chuong) {
    if (so_chuong === undefined || so_chuong === null) {
      for (const n of load_xuat_than().nhom) {
        if (n.ma === nhom) return n.doan_dau;
      }
      return null;
    }
    let ch;
    try {
      ch = load_chuong(so_chuong);
    } catch (e) {
      return null;
    }
    const bang = ch.doan_dau_theo_nhom || {};
    if (nhom in bang) return bang[nhom];
    if ("chung" in bang) return bang.chung;
    const theo_id = new Set((ch.doan || []).map((d) => d.id));
    for (const n of load_xuat_than().nhom) {
      if (n.ma === nhom && theo_id.has(n.doan_dau)) return n.doan_dau;
    }
    return ch.doan && ch.doan.length ? ch.doan[0].id : null;
  }

  // Chỉ số khởi đầu dùng chung khi nhóm không khai `chi_so_dau` (vd nhóm ẩn).
  const CHI_SO_DAU_MAC_DINH = {
    bac: 3,
    tu_vi: { hien: 12, max: 100 },
    chi_so: {
      sinh_luc: { hien: 30, max: 30 },
      linh_luc: { hien: 10, max: 10 },
      than_niem: 8,
      tan_cong: 5,
      phong_thu: 3,
      chi_mang: 2,
      bao_kich: 150,
      xuyen_giap: 0,
      toc_do: 10,
    },
    ky_nang: ["Hô hấp pháp", "Nhận biết linh khí"],
  };

  const _chep = (o) => JSON.parse(JSON.stringify(o));

  // Chỉ số khởi đầu riêng của từng xuất thân (khai ở `chi_so_dau` trong JSON).
  function chi_so_dau_cua(nhom) {
    const n = load_xuat_than().nhom.find((x) => x.ma === nhom);
    return (n && n.chi_so_dau) || CHI_SO_DAU_MAC_DINH;
  }

  function trang_thai_moi(ten_nhan_vat, xuat_than, nhom) {
    ten_nhan_vat = ten_nhan_vat || "";
    xuat_than = xuat_than || "";
    nhom = nhom || "";
    if (!xuat_than.trim()) xuat_than = "đệ tử ngoại môn Thất Huyền Môn";
    const hop_le = new Set(ds_xuat_than().map((n) => n.ma));
    if (!hop_le.has(nhom)) nhom = nhan_dien_xuat_than(xuat_than);
    const dau = chi_so_dau_cua(nhom);
    const st = {
      ten_nhan_vat: ten_nhan_vat.trim() || "Vô Danh",
      xuat_than: xuat_than.trim(),
      nhom_xuat_than: nhom,
      canh_gioi: CANH_GIOI[0],
      linh_can: { loai: "ngu_hanh", he: "kim", cac_he: HE_NGU_HANH.slice() },
      tuoi: TUOI_DAU,
      tho_nguyen: THO_NGUYEN_LUYEN_KHI,
      chet: false,
      tu_vi: _chep(dau.tu_vi),
      chi_so: Object.assign(_chep(dau.chi_so), {
        tan_cong_phep: _zero_he(),
        khang_phep: _zero_he(),
      }),
      bac: dau.bac,
      linh_thach: 0,
      phien_ban_tien: PHIEN_BAN_TIEN,
      tui_do: [
        { ten: "Bạc vụn", so: dau.bac, mo_ta: "Tiền tệ nơi phàm trần." },
      ],
      ky_nang: dau.ky_nang.slice(),
      trang_bi: { phap_bao: null, pham_chat: null,
        giap: null, giap_pham_chat: null,
        bua: null, bua_pham_chat: null,
        dan: null, dan_pham_chat: null },
      buff: { kiem_linh: TL_BUFF_MOI_CHUONG, tuyet_co: TL_BUFF_MOI_CHUONG },
      co_su_kien: [],
      npc: {},
      nhat_ky: [],
      khoai_lac: klo_moi(),
      tu_luyen: tl_moi(),
      trong_dong: false,
      mo_tu_luyen: false,
      da_nhac_dong_phu: false,
      chuong: 1,
      doan_hien_tai: null,
      da_qua: [],
      ket_thuc: false,
      tao_luc: _now(),
    };
    _dam_bao_chi_so(st);
    _dam_bao_ky_nang(st);
    st.tu_vi.max = _tu_vi_can(st);
    if (st.tu_vi.hien > st.tu_vi.max) st.tu_vi.hien = st.tu_vi.max;
    return st;
  }

  // ---------------------------------------------------------------- nạp chương
  function load_chuong(so) {
    if (!_chuong[so]) throw new Error("Chưa nạp chương " + so);
    return _chuong[so];
  }

  // Chương đã nạp trong trình duyệt chưa (bản Pages nạp lười chương 2 trở đi).
  function co_chuong(so) {
    return !!_chuong[so];
  }

  function kiem_chuong(data) {
    const loi = [];
    const ids = (data.doan || []).map((d) => d.id);
    const co = new Set(ids);
    const trung = [...new Set(ids.filter((i, k) => ids.indexOf(i) !== k))];
    if (trung.length) loi.push(`mã đoạn trùng: ${trung.join(", ")}`);
    for (const d of data.doan || []) {
      for (const lc of d.lua_chon || []) {
        // Lựa chọn có `tran_dau` thì rẽ theo thắng/thua, không có `den`.
        if (lc.tran_dau) {
          for (const khoa of ["thang", "thua", "rut_lui"]) {
            const dich = lc.tran_dau[khoa];
            if (khoa === "rut_lui" && (dich === undefined || dich === null)) continue;
            if (!co.has(dich)) {
              loi.push(`${d.id} → tran_dau.${khoa} '${dich}' không có đoạn này`);
            }
          }
          continue;
        }
        if (lc.den !== "__ket_thuc__" && !co.has(lc.den)) {
          loi.push(`${d.id} → '${lc.den}' không có đoạn này`);
        }
      }
    }
    for (const [nhom, did] of Object.entries(data.doan_dau_theo_nhom || {})) {
      if (!co.has(did)) loi.push(`doan_dau_theo_nhom[${nhom}] → '${did}' không có đoạn này`);
    }
    return loi;
  }

  function _doan(state) {
    const ch = load_chuong(state.chuong);
    let did = state.doan_hien_tai;
    if (did === null || did === undefined) {
      const nhom = state.nhom_xuat_than || "mon_phai";
      did = doan_dau_cua(nhom, state.chuong) || ch.doan[0].id;
      if (!ch._theo_id[did]) {
        // Đoán bừa sẽ ném người chơi về đoạn 1 mà không ai biết vì sao.
        throw new Error(
          `Chương ${state.chuong} không có đoạn mở đầu '${did}' cho nhóm '${nhom}' ` +
          `— kiểm doan_dau_theo_nhom trong chuong${state.chuong}.json`
        );
      }
      state.doan_hien_tai = did;
    }
    if (!ch._theo_id[did]) {
      throw new Error(
        `Chương ${state.chuong} không có đoạn '${did}' — bản lưu trỏ tới đoạn không tồn tại`
      );
    }
    const d = ch._theo_id[did];
    _ap_hieu_ung_vao(state, d);
    return d;
  }

  // Hiệu ứng của chính đoạn, áp đúng một lần khi người chơi bước vào — dùng cho
  // thứ phải có mặt NGAY lúc mở đoạn (bạn đồng hành trong sổ NPC, cờ sự kiện),
  // chứ không đợi bấm lựa chọn đầu tiên.
  function _ap_hieu_ung_vao(state, d) {
    const hu = d.hieu_ung_vao;
    if (!hu) return;
    if (!state.da_ap_vao) state.da_ap_vao = [];
    if (state.da_ap_vao.includes(d.id)) return;
    state.da_ap_vao.push(d.id);
    _ap_hieu_ung(state, hu);
  }

  // ---------------------------------------------------------------- tiện ích
  function _dieu_kien_hop(state, dk) {
    if (!dk) return true;
    if ("nhom" in dk) {
      let ds = dk.nhom;
      if (typeof ds === "string") ds = [ds];
      if (!ds.includes(state.nhom_xuat_than || "")) return false;
    }
    if (dk.bac !== undefined && dk.bac !== null && state.bac < dk.bac) return false;
    if (dk.linh_thach !== undefined && dk.linh_thach !== null &&
        _so_tien(state, "linh_thach") < dk.linh_thach) return false;
    if ("co_su_kien" in dk) {
      if (!dk.co_su_kien.every((f) => state.co_su_kien.includes(f))) return false;
    }
    if ("co_vat" in dk) {
      const co = new Set(state.tui_do.filter((v) => (v.so || 0) > 0).map((v) => v.ten));
      if (!co.has(dk.co_vat)) return false;
    }
    if ("canh_gioi" in dk) {
      // Cổng boss: so theo bậc trong CANH_GIOI, không so chuỗi.
      const can = dk.canh_gioi;
      if (!CANH_GIOI.includes(state.canh_gioi) || !CANH_GIOI.includes(can)) return false;
      if (CANH_GIOI.indexOf(state.canh_gioi) < CANH_GIOI.indexOf(can)) return false;
    }
    return true;
  }

  // Ghi nhận đã gặp NPC. Chỉ số lưu lần đầu, không ghi đè lần gặp sau.
  function _gap_npc(state, ten, info) {
    if (!(ten in state.npc)) state.npc[ten] = {};
    if (info) {
      for (const [k, v] of Object.entries(info)) state.npc[ten][k] = v;
    }
  }

  // Đánh dấu NPC đã chết. Giữ lại trong sổ để người chơi còn nhớ đã gặp ai.
  function _npc_chet(state, ten) {
    _gap_npc(state, ten);
    state.npc[ten].da_chet = true;
  }

  function _ap_hieu_ung(state, hu) {
    if (!hu) return [];
    const tb = [];
    if (hu.bac !== undefined && hu.bac !== null) {
      state.bac = Math.max(0, state.bac + hu.bac);
      tb.push(`Bạc ${hu.bac > 0 ? "+" : ""}${hu.bac}`);
    }
    if (hu.linh_thach !== undefined && hu.linh_thach !== null) {
      _cong_tien(state, "linh_thach", hu.linh_thach);
      tb.push(`Linh thạch ${hu.linh_thach > 0 ? "+" : ""}${hu.linh_thach}`);
    }
    if ("tu_vi" in hu) {
      const tv = state.tu_vi;
      // Không kẹp ở max: phần dư phải mang sang tầng sau, không thì bế quan
      // theo tháng/năm nuốt mất hàng nghìn tu vi mỗi lần đột phá.
      tv.hien = Math.max(0, tv.hien + hu.tu_vi);
      tb.push(`Tu vi +${hu.tu_vi}`);
      _thang_cap(state, tb);
    }
    if ("sinh_luc" in hu) {
      const sl = state.chi_so.sinh_luc;
      sl.hien = Math.max(0, Math.min(sl.max, sl.hien + hu.sinh_luc));
      tb.push(`Sinh lực ${hu.sinh_luc > 0 ? "+" : ""}${hu.sinh_luc}`);
    }
    if ("than_niem" in hu) {
      state.chi_so.than_niem = Math.max(0, state.chi_so.than_niem + hu.than_niem);
      tb.push(`Thần niệm ${hu.than_niem > 0 ? "+" : ""}${hu.than_niem}`);
    }
    if ("co_su_kien" in hu) {
      for (const f of hu.co_su_kien) {
        if (!state.co_su_kien.includes(f)) state.co_su_kien.push(f);
      }
    }
    if ("gap_npc" in hu) {
      for (const [ten, info] of Object.entries(hu.gap_npc)) {
        _gap_npc(state, ten, info);
        tb.push(`Gặp: ${ten}`);
      }
    }
    if ("npc_chet" in hu) {
      for (const ten of hu.npc_chet) {
        _npc_chet(state, ten);
        tb.push(`${ten} đã chết`);
      }
    }
    if ("them_vat" in hu) {
      // Gộp theo (tên, trạng thái, phẩm chất): hạ phẩm và cực phẩm phải là hai
      // dòng riêng, không cộng dồn thành một.
      for (const v of hu.them_vat) {
        if (!v || typeof v !== "object" || !(v.ten || "").trim()) continue;
        const laPb = TL_PHAP_BAO.some((x) => x.ten === v.ten);
        const pc = v.pham_chat || (laPb ? TL_PHAM_CHAT_MAC : null);
        const cu = state.tui_do.find((x) => x.ten === v.ten &&
          x.trang_thai === v.trang_thai && (x.pham_chat || null) === pc);
        if (cu) { cu.so = (cu.so || 0) + (v.so || 1); }
        else {
          const moi = _saoChepSau(v);
          if (pc) moi.pham_chat = pc;
          if (moi.so === undefined) moi.so = 1;
          state.tui_do.push(moi);
        }
        tb.push(`Nhận: ${v.ten}${pc ? " (" + _pc_ten(pc) + ")" : ""}`);
      }
    }
    if ("doi_trang_thai" in hu) {
      for (const [ten, ttMoi] of Object.entries(hu.doi_trang_thai)) {
        const v = state.tui_do.find((x) => x.ten === ten);
        if (v) {
          v.trang_thai = ttMoi;
          tb.push(`${ten}: ${ttMoi}`);
        }
      }
    }
    if ("ky_nang" in hu) {
      for (const k of hu.ky_nang) {
        const m = _ma_theo_ten(k);
        if (m) {
          const r = _hoc_ky_nang(state, m.loai, m.ma);
          if (r.ok) tb.push(...r.thong_bao);
        } else if (!state.ky_nang.includes(k)) {
          state.ky_nang.push(k);
          tb.push(`Học được: ${k}`);
        }
      }
    }
    return tb;
  }

  function _thang_cap(state, tb) {
    const tv = state.tu_vi;
    const tran = _tran_canh_gioi(state);
    while (tv.hien >= tv.max) {
      const idx = CANH_GIOI.indexOf(CANH_GIOI_CU[state.canh_gioi] || state.canh_gioi);
      if (idx + 1 >= CANH_GIOI.length) break;
      if (tran && idx + 1 >= CANH_GIOI.indexOf(tran) + 1) {
        // Chạm trần: giữ tu vi đầy, không lên tầng, báo để người chơi biết vì sao.
        tv.hien = tv.max;
        if (!tb.some((t) => t.includes("chạm trần"))) {
          tb.push(`⚠ Đã chạm trần chương này (${tran}) — cần cơ duyên mới vượt được`);
        }
        break;
      }
      const can_cu = tv.max;
      state.canh_gioi = CANH_GIOI[idx + 1];
      const tho = _cap_nhat_tho_nguyen(state);
      if (tho) tb.push(`☯ Thọ nguyên tăng: ${tho.cu} → ${tho.moi} năm`);
      tv.max = _tu_vi_can(state);
      tv.hien = Math.max(0, tv.hien - can_cu);
      const cs = state.chi_so;
      cs.sinh_luc.max += 6;
      cs.sinh_luc.hien = cs.sinh_luc.max;
      cs.linh_luc.max += 4;
      cs.linh_luc.hien = cs.linh_luc.max;
      _dam_bao_chi_so(state);
      cs.the_luc.max += 4;
      cs.the_luc.hien = cs.the_luc.max;
      cs.than_niem += 4;
      cs.tan_cong += 2;
      cs.phong_thu += 1;
      cs.toc_do += 1;
      tb.push(`⚡ ĐỘT PHÁ: ${state.canh_gioi}!`);
    }
  }

  // ---------------------------------------------------------------- API chính
  function bat_dau(state) {
    return _goi_y(state);
  }

  const SO_TIENG = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín",
    "mười", "mười một", "mười hai", "mười ba"];

  // Cảnh giới dạng chữ để chèn vào lời kể: "Luyện Khí tầng 3" → "Luyện Khí tầng ba".
  function canh_gioi_chu(canh) {
    if (canh.startsWith("Luyện Khí") && CANH_GIOI.includes(canh)) {
      const bac = CANH_GIOI.indexOf(canh) + 1;
      if (bac < SO_TIENG.length) return `Luyện Khí tầng ${SO_TIENG[bac]}`;
    }
    return canh;
  }

  // Câu mô tả khoảng cách cảnh giới giữa người chơi và địch. Địch hơn thì nói
  // hơn mấy bậc; người chơi bằng hoặc hơn thì nói không còn thua kém — nhờ vậy
  // lời thoại không sai khi người chơi đã luyện vượt mốc kịch bản viết cứng.
  function _khoang_cach_canh_gioi(state, canh_dich) {
    const minh = state.canh_gioi;
    const dich = canh_dich;
    if (!CANH_GIOI.includes(minh) || !CANH_GIOI.includes(dich)) return "hơn ngươi một bậc";
    const lech = CANH_GIOI.indexOf(dich) - CANH_GIOI.indexOf(minh);
    if (lech >= 2) return `hơn ngươi ${SO_TIENG[Math.min(lech, SO_TIENG.length - 1)]} bậc`;
    if (lech === 1) return "hơn ngươi một bậc";
    return "không còn hơn ngươi nữa";
  }

  // Lời khuyên cho người chơi, dựa trên tỉ lệ thắng THẬT chứ không phải cảm tính.
  // Kịch bản viết cứng câu "ngươi chỉ có thể chọn cách sống sót", nhưng người chơi
  // luyện tới tầng sáu thì thắng tà tu tầng năm tới 98% — câu ấy thành sai.
  function _loi_khuyen_song_sot(state) {
    const ti_le = tl_ta_tu_ti_le(state);
    if (ti_le >= 60) return "Ngươi đánh được, nhưng đừng đánh như kẻ muốn thắng.";
    if (ti_le >= 20) return "Ngươi có thể thử, nhưng đừng đánh như kẻ muốn thắng.";
    return "Ngươi chỉ có thể chọn cách sống sót.";
  }

  // Thay chỗ trống trong lời kể bằng dữ kiện thật của lượt chơi hiện tại.
  // `{canh_gioi}` → cảnh giới thật; `{hon_nguoi}` → khoảng cách tới
  // `canh_gioi_dich` khai ở đoạn; `{loi_khuyen}` → lời khuyên theo tỉ lệ thắng thật.
  function _dien_loi_ke(ke, state, d) {
    if (!ke.includes("{")) return ke;
    let ra = ke.replace(/\{canh_gioi\}/g, canh_gioi_chu(state.canh_gioi || ""));
    if (ra.includes("{hon_nguoi}")) {
      ra = ra.replace(/\{hon_nguoi\}/g, _khoang_cach_canh_gioi(state, d.canh_gioi_dich || ""));
    }
    if (ra.includes("{loi_khuyen}")) {
      ra = ra.replace(/\{loi_khuyen\}/g, _loi_khuyen_song_sot(state));
    }
    return ra;
  }

  // Chọn biến thể lời kể theo cờ sự kiện người chơi đã đi qua. Đoạn khai
  // `ke_theo_su_kien`: danh sách {su_kien: [...], ke}. Lấy biến thể ĐẦU TIÊN mà
  // mọi cờ đều có; không có thì dùng lời kể gốc. Dùng cho chỗ mà nhân vật chỉ có
  // thể biết một điều nếu người chơi đã thật sự trải qua cảnh đó.
  function _ke_theo_su_kien(d, state, ke_goc) {
    for (const bt of d.ke_theo_su_kien || []) {
      if ((bt.su_kien || []).every((f) => state.co_su_kien.includes(f))) {
        return bt.ke !== undefined ? bt.ke : ke_goc;
      }
    }
    return ke_goc;
  }

  function _man_ket_chuong(state) {
    // Lời kết nằm trong chính file chương (`ket`), không viết cứng ở đây — nếu không,
    // sang chương 2 sẽ vẫn hiện lời kết của chương 1.
    const ch = load_chuong(state.chuong);
    const ket = ch.ket || {};
    const sau = ket.chuong_sau || state.chuong + 1;
    return {
      doan_id: "__ket_thuc__",
      hoi: "Kết",
      boi_canh: ket.boi_canh || `Chương ${state.chuong} — hết`,
      chuong: state.chuong,
      ten_chuong: ch.ten,
      ke: ket.ke || `Chương ${state.chuong} khép lại.`,
      hinh_anh: ket.hinh_anh || null,
      video: null,
      lua_chon: [],
      cho_phep_tu_do: false,
      ket_thuc: true,
      chuong_sau: sau,
      chuong_sau_mo: co_chuong(sau),
      thong_bao: [],
      trang_thai: _trang_thai_gon(state),
    };
  }

  function sang_chuong(state, so) {
    // Mang nguyên nhân vật sang chương sau: chỉ đổi `chuong` + `doan_hien_tai`.
    // Cảnh giới, bạc, túi đồ, sổ NPC, cờ sự kiện giữ nguyên.
    // Chuyển chương là chuyện của CỐT TRUYỆN, không phải của ngày tu luyện. Trước
    // đây không kiểm `ket_thuc` nên nút "Sang chương" trong động phủ đưa người chơi
    // đang ở giữa truyện sang chương sau, bỏ lại phần lớn cốt truyện và không có
    // đường quay lại. Chốt ở đây để mọi đường gọi đều bị chặn như nhau.
    if (!state.ket_thuc) {
      return { loi: "Chưa hết chương hiện tại — đi hết cốt truyện rồi mới sang được" };
    }
    if (so === undefined || so === null) {
      so = (load_chuong(state.chuong).ket || {}).chuong_sau || state.chuong + 1;
    }
    if (!co_chuong(so)) return { loi: `Chương ${so} chưa mở` };
    state.chuong = so;
    state.doan_hien_tai = null;
    state.ket_thuc = false;
    // Động phủ đóng lại khi sang chương: mỗi chương tự mở ở đoạn truyện của nó.
    state.mo_tu_luyen = false;
    // Mỗi chương một ngân sách ngày riêng. Giữ `ngay_da_dung` để dãy ngẫu nhiên
    // không lặp lại y nguyên ở chương sau; tin đã biết cũng mang theo.
    const tl = _tl(state);
    tl.nhat_ky.push(`— Chương ${so}: tiếp tục tu hành, tuổi ${Math.floor(state.tuoi)} —`);
    // Bạn đồng hành được ra tay lại ở chương mới: 2 lần mỗi chương.
    const bp = _tl_buff(state);
    for (const k of Object.keys(bp)) bp[k] = TL_BUFF_MOI_CHUONG;
    _ghi_nhat_ky(state, `Sang chương ${so}`);
    const kq = _goi_y(state);
    kq.thong_bao = [`— Chương ${so}: ${load_chuong(so).ten} —`];
    return kq;
  }

  // NPC của đoạn kèm hồ sơ tính cách, để AI kể đúng giọng. Chỉ báo NPC người chơi
  // đã thật sự gặp — chưa gặp thì chưa biết tính ai.
  function _npc_trong_canh(d, state) {
    const ra = [];
    for (const t of d.npc || []) {
      const info = state.npc[t];
      if (!info) continue;
      const ho_so = tinh_cach_cua(t) || {};
      ra.push({
        ten: t,
        tinh_cach: ho_so.tinh_cach || [],
        cach_noi: ho_so.cach_noi || [],
        quan_he: info.quan_he || "",
        da_chet: !!info.da_chet,
      });
    }
    return ra;
  }

  function _doan_thua(state) {
    // Đoạn kết thua là đoạn có `ket_thuc: true` + `thua: true` nằm trong chương,
    // khác màn khép chương. Trả null khi đang ở màn khép chương bình thường.
    if (!state.ket_thuc) return null;
    const ch = load_chuong(state.chuong);
    const d = ch._theo_id ? ch._theo_id[state.doan_hien_tai] : null;
    return d && d.ket_thuc && d.thua ? d : null;
  }

  function _man_ket_thua(state, d) {
    // Không có nút sang chương: người chơi lùi lại đánh khác, hoặc chơi lại từ đầu.
    return {
      doan_id: d.id,
      hoi: d.hoi || "Kết",
      boi_canh: d.boi_canh,
      chuong: state.chuong,
      ten_chuong: load_chuong(state.chuong).ten,
      ke: d.ke || "",
      hinh_anh: d.hinh_anh || null,
      video: d.video || null,
      lua_chon: [],
      cho_phep_tu_do: false,
      ket_thuc: true,
      thua: true,
      chuong_sau: null,
      chuong_sau_mo: false,
      thong_bao: [],
      trang_thai: _trang_thai_gon(state),
    };
  }

  function _man_tu_vong(state) {
    let ten_chuong = "";
    try { ten_chuong = load_chuong(state.chuong).ten; } catch (e) { ten_chuong = ""; }
    return {
      doan_id: "__tu_vong__",
      hoi: "Tọa hóa",
      boi_canh: "Động phủ — hơi tàn",
      chuong: state.chuong,
      ten_chuong: ten_chuong,
      ke: `${state.ten_nhan_vat} ngồi kiết già trong động phủ, hơi thở mỗi lúc một mỏng. ` +
        `Thọ nguyên ${_tho_nguyen(state)} năm của Luyện Khí kỳ đã cạn, mà Trúc Cơ vẫn chưa thành. ` +
        "Thân xác hóa thành tro bụi, đạo tiêu tan theo gió núi.",
      hinh_anh: null,
      video: null,
      lua_chon: [],
      cho_phep_tu_do: false,
      ket_thuc: true,
      chet: true,
      tuoi: Math.floor(_tuoi_chinh_xac(state)),
      tuoi_chinh_xac: _tuoi_chinh_xac(state),
      tho_nguyen: _tho_nguyen(state),
      thong_bao: [],
      trang_thai: _trang_thai_gon(state),
    };
  }

  function _goi_y(state) {
    if (state.chet) return _man_tu_vong(state);
    if (state.ket_thuc) {
      const dThua = _doan_thua(state);
      if (dThua) return _man_ket_thua(state, dThua);
      return _man_ket_chuong(state);
    }
    const d = _doan(state);
    // Đoạn khai `npc` nghĩa là người đó có mặt trong cảnh — người chơi đã gặp.
    for (const ten of d.npc || []) _gap_npc(state, ten);
    if (d.thua && d.ket_thuc) {
      // Đặt cờ để bản lưu và payload khớp nhau; `_doan_thua` dựa vào cờ này.
      state.ket_thuc = true;
      return _man_ket_thua(state, d);
    }

    if (d.mo_tu_luyen) {
      // Chốt mở một chiều: tới đoạn truyện cho phép thì động phủ mở và ở mở suốt
      // phần còn lại của chương, để người chơi cày đủ mạnh cho trận sắp tới.
      state.mo_tu_luyen = true;
    }

    const lua_chon = [];
    (d.lua_chon || []).forEach((lc, i) => {
      const hop = _dieu_kien_hop(state, lc.dieu_kien);
      lua_chon.push({
        chi_so: i,
        chu: lc.chu,
        khoa: !hop,
        ly_do_khoa: !hop ? lc.ly_do_khoa || "Chưa đủ điều kiện" : null,
      });
    });
    const kq = {
      doan_id: d.id,
      hoi: d.hoi,
      boi_canh: d.boi_canh,
      chuong: state.chuong,
      ten_chuong: load_chuong(state.chuong).ten,
      ke: _dien_loi_ke(_ke_theo_su_kien(d, state, d.ke || ""), state, d),
      npc_trong_canh: _npc_trong_canh(d, state),
      hinh_anh: d.hinh_anh,
      video: d.video,
      lua_chon: lua_chon,
      cho_phep_tu_do: d.cho_phep_tu_do !== undefined ? d.cho_phep_tu_do : true,
      ket_thuc: d.ket_thuc || false,
      thong_bao: [],
      trang_thai: _trang_thai_gon(state),
    };
    const tran = _tran_view(state);
    if (tran) kq.tran_truyen = tran;
    return kq;
  }

  function goi_y_hien_tai(state) {
    return _goi_y(state);
  }

  function _trang_thai_gon(state) {
    const cs = _cs_hieu_dung(state);
    return {
      ten_nhan_vat: state.ten_nhan_vat,
      xuat_than: state.xuat_than,
      nhom_xuat_than: state.nhom_xuat_than || "",
      canh_gioi: state.canh_gioi,
      tuoi: Math.floor(_tuoi_chinh_xac(state)),
      tuoi_chinh_xac: _tuoi_chinh_xac(state),
      tho_nguyen: _tho_nguyen(state),
      nam_con: _nam_con(state),
      canh_bao_tho: _nam_con(state) <= CANH_BAO_THO_NAM,
      chet: !!state.chet,
      ngay_da_dung: _tl(state).ngay_da_dung,
      tu_vi: Object.assign({}, state.tu_vi),
      sinh_luc: Object.assign({}, cs.sinh_luc),
      linh_luc: Object.assign({}, cs.linh_luc),
      the_luc: Object.assign({}, cs.the_luc || cs.linh_luc),
      than_niem: cs.than_niem,
      tan_cong: cs.tan_cong,
      phong_thu: cs.phong_thu,
      toc_do: cs.toc_do,
      bac: state.bac,
      linh_thach: parseInt(state.linh_thach || 0, 10) || 0,
      phien_ban_tien: PHIEN_BAN_TIEN,
      tui_do: state.tui_do.map((v) => Object.assign({}, v)),
      ky_nang: state.ky_nang.slice(),
      npc: Object.fromEntries(Object.entries(state.npc).map(([k, v]) => [k, Object.assign({}, v)])),
      co_su_kien: state.co_su_kien.slice(),
      chuong: state.chuong,
      mo_tu_luyen: !!state.mo_tu_luyen,
    };
  }

  function chon(state, chi_so) {
    if (state.ket_thuc) return _goi_y(state);
    if (state.tran_truyen) {
      if (state.tran_truyen.xong) {
        return { loi: "Trận đã kết thúc — hãy chọn đánh lại hoặc đi tiếp" };
      }
      return { loi: "Đang trong trận — hãy đánh hoặc rút lui" };
    }
    chi_so = parseInt(chi_so, 10);
    if (Number.isNaN(chi_so)) return { loi: "Lựa chọn không hợp lệ" };
    const d = _doan(state);
    const lcs = d.lua_chon || [];
    if (!(chi_so >= 0 && chi_so < lcs.length)) return { loi: "Lựa chọn không hợp lệ" };
    const lc = lcs[chi_so];
    if (!_dieu_kien_hop(state, lc.dieu_kien)) {
      return { loi: lc.ly_do_khoa || "Chưa đủ điều kiện" };
    }
    const tb = _ap_hieu_ung(state, lc.hieu_ung);
    _ghi_nhat_ky(state, `Chọn: ${lc.chu}`);
    if (lc.tran_dau) {
      // Lựa chọn dẫn vào một trận đánh thật. Không tính xong cả trận ở đây:
      // mở trận để giao diện cho người chơi đánh từng hiệp.
      const doi_thu = TL_DOI_THU[lc.tran_dau.doi_thu] || null;
      if (!doi_thu) return { loi: `Không tìm thấy đối thủ ${lc.tran_dau.doi_thu}` };
      state.tran_truyen = _bat_dau_tran(state, lc.tran_dau, doi_thu);
      const kq = _goi_y(state);
      kq.thong_bao = tb;
      return kq;
    }
    _chuyen_doan(state, lc.den);
    const ket_qua = _goi_y(state);
    ket_qua.thong_bao = tb;
    return ket_qua;
  }

  function _boi_canh(state) {
    if (state.ket_thuc) return "Chương đã khép lại.";
    const d = _doan(state);
    const npc = Object.entries(state.npc)
      .map(([ten, v]) => `${ten} (${v.da_chet ? "đã chết" : (v.quan_he || "đã gặp")})`)
      .join(", ");
    return (
      `Xuất thân người chơi: ${state.xuat_than || ""}. ` +
      `Đoạn: ${d.boi_canh || ""}. Cảnh giới: ${state.canh_gioi}. ` +
      `Sinh lực ${state.chi_so.sinh_luc.hien}/${state.chi_so.sinh_luc.max}. ` +
      `NPC đã gặp: ${npc || "chưa gặp ai"}.`
    );
  }

  function _so_nguyen(v) {
    if (typeof v === "boolean" || typeof v !== "number" || !Number.isFinite(v)) return null;
    return Math.trunc(v);
  }

  function _loc_y_dinh(state, y) {
    const hu = {};
    for (const [khoa, [lo, hi]] of [
      ["sinh_luc", [-15, 10]], ["tu_vi", [0, 8]], ["bac", [-10, 10]], ["than_niem", [0, 2]],
    ]) {
      const n = _so_nguyen(y[khoa]);
      if (n !== null) hu[khoa] = Math.max(lo, Math.min(hi, n));
    }
    return hu;
  }

  async function hanh_dong_tu_do(state, van_ban, AI) {
    van_ban = typeof van_ban === "string" ? van_ban.trim() : "";
    if (!van_ban) return { loi: "Hãy nhập hành động" };
    if (state.ket_thuc) return { loi: "Chương đã khép lại" };
    const d = _doan(state);
    _ghi_nhat_ky(state, `Tự do: ${van_ban}`);
    const hien_thi = van_ban.toLowerCase().startsWith("ta ") ? van_ban.slice(3) : van_ban;
    const tb = [`(tự do) Ta ${hien_thi}…`];
    let y_dinh = {};
    if (AI) {
      try {
        if (AI.san_sang()) y_dinh = await AI.nhan_dien(van_ban, _boi_canh(state));
      } catch (e) {
        y_dinh = {};
      }
    }
    if (typeof y_dinh !== "object" || y_dinh === null) y_dinh = {};
    const hu = _loc_y_dinh(state, y_dinh);
    if (Object.keys(hu).length) tb.push(..._ap_hieu_ung(state, hu));
    if (y_dinh.nhan_xet) tb.push(`⟡ ${y_dinh.nhan_xet}`);

    const ket_qua = _goi_y(state);
    ket_qua.thong_bao = tb;
    if (AI) {
      try {
        if (AI.san_sang()) {
          const thay_doi = tb.slice(1).join("; ") || "không đổi chỉ số";
          const ke_moi = await AI.ke_lai(d.ke || "", van_ban, thay_doi);
          if (ke_moi) {
            ket_qua.ke = ke_moi;
            tb.push("AI kể: kết quả có thể khác mỗi lần");
            return ket_qua;
          }
        }
      } catch (e) {
        /* AI lỗi → rơi về chế độ viết sẵn */
      }
    }
    ket_qua.ke =
      `Ta ${van_ban}. Chưa có gì đổi khác rõ rệt, nhưng ta cảm thấy ` +
      `thời cơ đang tới gần.\n\n` + (d.ke || "");
    return ket_qua;
  }

  function _chuyen_doan(state, den) {
    if (!state.da_qua.includes(state.doan_hien_tai)) state.da_qua.push(state.doan_hien_tai);
    state.doan_hien_tai = den;
    const ch = load_chuong(state.chuong);
    if (!ch._theo_id[den]) state.ket_thuc = true;
  }

  function _ghi_nhat_ky(state, viec) {
    state.nhat_ky.push({ luc: _now(), viec: viec });
    if (state.nhat_ky.length > 60) state.nhat_ky = state.nhat_ky.slice(-60);
  }

  // ---------------------------------------------------------------- lưu / nạp
  function _safe_name(ten) {
    const s = String(ten || "").replace(/[^a-zA-Z0-9_-]/g, "_").slice(0, 40);
    return s || "khach";
  }

  function luu(state, slot) {
    const key = KHOA_LUU + _safe_name(slot);
    goc.localStorage.setItem(key, JSON.stringify(state));
    return key;
  }

  function nap(slot) {
    const key = KHOA_LUU + _safe_name(slot);
    const raw = goc.localStorage.getItem(key);
    if (raw === null) return null;
    const state = JSON.parse(raw);
    // Bản lưu cũ: `linh_thach` từng là bí danh của `bac`, nên chỉ có một trong
    // hai khoá và cả hai đều là bạc. Nay là ví riêng — chỉ đọc nó khi bản lưu đã
    // có `phien_ban_tien`, còn không thì dồn hết về bạc.
    if (!("phien_ban_tien" in state)) {
      if (!("bac" in state)) state.bac = state.linh_thach || 0;
      delete state.linh_thach;
    }
    state.linh_thach = parseInt(state.linh_thach || 0, 10) || 0;
    state.phien_ban_tien = PHIEN_BAN_TIEN;
    if (!("mo_tu_luyen" in state)) {
      state.mo_tu_luyen = _da_qua_cong_mo(state);
    }
    // Động phủ chỉ mở ở Chương 2. Bản lưu cũ đang mở ở Chương 1 phải đóng lại,
    // kể cả khi người chơi đã từng vào động phủ trước đây.
    if (Number(state.chuong || 1) === 1) {
      state.mo_tu_luyen = false;
      state.trong_dong = false;
    } else if (Number(state.chuong || 1) === 2) {
      state.mo_tu_luyen = true;
    }
    if (!("da_nhac_dong_phu" in state)) state.da_nhac_dong_phu = false;
    _dam_bao_chi_so(state);
    _dam_bao_ky_nang(state);
    _trang_bi(state);
    return state;
  }

  // Bản lưu cũ chưa có `mo_tu_luyen`: mở nếu người chơi đã đi qua đoạn cho phép.
  // Không suy ra từ số ngày đã dùng: người chơi có thể đã tiêu ngày ở chương trước.
  // Chỉ tin `da_qua` — nó ghi đúng những đoạn đã bước vào.
  function _da_qua_cong_mo(state) {
    let ch;
    try {
      ch = load_chuong(state.chuong || 1);
    } catch (e) {
      return false;
    }
    const daDi = new Set(state.da_qua || []);
    if (state.doan_hien_tai) daDi.add(state.doan_hien_tai);
    return (ch.doan || []).some((d) => d.mo_tu_luyen && daDi.has(d.id));
  }

  function ds_luu() {
    const ds = [];
    for (let i = 0; i < goc.localStorage.length; i++) {
      const k = goc.localStorage.key(i);
      if (k && k.startsWith(KHOA_LUU)) ds.push(k.slice(KHOA_LUU.length));
    }
    return ds;
  }

  function xoa_luu(slot) {
    goc.localStorage.removeItem(KHOA_LUU + _safe_name(slot));
  }

  function tom_tat(state) {
    if (state.ket_thuc) return `Chương ${state.chuong} đã khép lại.`;
    const d = _doan(state);
    const npcs = Object.entries(state.npc)
      .map(([ten, v]) => `${ten} (${v.da_chet ? "đã chết" : (v.quan_he || "đã gặp")})`)
      .join(", ") || "chưa gặp ai";
    return (
      `Chương ${state.chuong}: ${load_chuong(state.chuong).ten}. ` +
      `Đoạn ${d.id} (${d.boi_canh}). ` +
      `Cảnh giới ${state.canh_gioi}, bạc ${state.bac}, ` +
      `linh thạch ${parseInt(state.linh_thach || 0, 10) || 0}. ` +
      `Nhân vật đã gặp: ${npcs}. ` +
      `Sự kiện: ${state.co_su_kien.join(", ") || "chưa có"}.`
    );
  }

  const Engine = {
    HE_PHAP, CANH_GIOI,
    napTinhCach, load_tinh_cach, tinh_cach_cua, _zero_he, canh_gioi_chu,
    napXuatThan, napChuong,
    load_xuat_than, ds_xuat_than, nhan_dien_xuat_than, doan_dau_cua, chi_so_dau_cua,
    trang_thai_moi, load_chuong,
    bat_dau, goi_y_hien_tai, chon, sang_chuong, hanh_dong_tu_do,
    tl_moi, tl_trang_thai, tl_da_toa, tl_san, tl_dau, tl_danh, tl_cong_thuc,
    tl_be_quan, tl_bo_qua, tl_auto_buoc, TL_TU_VI_CAN,
    tl_luyen_dan, tl_cho, tl_mua, tl_ban, tl_ban_duoc, tl_vut_bo, tl_nghi, vao_dong, ra_dong,
    tl_tran_danh, tl_tran_dung, tl_tran_rut, tl_tran_tiep, tl_tran_vat,
    tl_tran_ky_nang, tl_tran_thu, tl_tran_tu_danh, _bat_dau_tran,
    TL_PHAM_GIAI, TL_THANH_THUC, TL_CONG_PHAP, TL_VO_KY, TL_PHAP_THUAT,
    _pham_giai, _thanh_thuc, _gia_hoc, _gia_nang,
    tl_ky_nang_cua, tl_nang_cap, tl_phan_thuong_an, KLO_MEDIA,
    KLO_NPC, TAQ_MON, KLO_BAC_THIEN_CAM, KLO_HANH_DONG,
    klo_moi, klo_dam_bao, klo_bac, klo_thien_cam, klo_tang, klo_npc,
    TL_VIEC, TL_YEU_THU, TL_CONG_THUC, TL_CHO_HANG, TL_BAN_GIA, TL_TU_VI_THUA, TRAN_CANH_GIOI,
    NGAY_MOI_NAM, THANG_MOI_NAM, NGAY_MOI_THANG,
    TUOI_DAU, THO_NGUYEN_LUYEN_KHI, CANH_BAO_THO_NAM,
    THO_NGUYEN_THEO_CANH_GIOI, _tho_nguyen_theo_canh_gioi, _cap_nhat_tho_nguyen,
    _tuoi_chinh_xac, _nam_con, _tho_nguyen, _tu_vi_can, _gia_ban, TL_BAN_HE_SO, TL_PHAM_ROI_THEO_HANG,
    TL_TU_VI_DA_TOA, _hat_giong, _ngau_nhien,
    PHIEN_BAN_TIEN, CHUONG_CO_LINH_THACH, TL_ROI_LINH_THACH, TL_TA_TU_LINH_THACH,
    _tien_cua, _ten_tien, _vi_ban,
    // chiến đấu
    TL_PHAP_BAO, TL_GIAP, TL_PHU_LUC, TL_TA_TU, TL_TA_TU_TANG8,
    TL_HAN_LAP_D, TL_HAN_LAP_P, TL_DOI_THU,
    KHAC_CHE, HE_PHU, HE_PHAP,
    TL_SAT_THUONG_K, TL_MAU_HE_SO, TL_SINH_LUC_SAU_TRAN, TL_SO_HIEP_TOI_DA,
    TL_BUFF_MOI_CHUONG, TL_NGUONG, TL_GAP,
    _sat_thuong, _danh_mot_don, _mo_phong_tran, _ngau_mo_phong,
    _cs_hieu_dung, _cs_cua_thu, _ti_le_thang, _tl_buff, buff_cua_minh,
    danh_nhan_vat, tl_ta_tu_ti_le,
    tl_uong, tl_dan_uong_duoc, tl_phap_bao_co, tl_mac, tl_phap_bao_dang_mac,
    tl_giap_co, tl_bua_co, tl_dan_tran_co, tl_mac_o, _chi_so_giap,
    _tl_co, _tl_chi_so, tl_nghi, tl_danh, tl_dau, _ap_hieu_ung,
    TL_BAC_VU_KHI, TL_TRAN_VU_KHI, _tran_vu_khi, _vu_khi_hop, _mo_ta_chi_so,
    TL_PHAM_CHAT, TL_PHAM_CHAT_MAC, _pc, _pc_ten, _chi_so_vat, _gia_theo_pham,
    _pc_theo_hat, tl_vat_chi_tiet,
    _nhan_chi_so, _dan_theo_ten_va_pham, _phu_theo_ten_va_pham,
    _CS_PHAP_BAO, _CS_TIEU_HAO,
    TL_VAT_DUNG, TL_VAT_COT_TRUYEN, _npc_chet,
    CANH_GIOI_GOC, _canh_gioi_goc, _thu_hang_canh_gioi, _tran_canh_gioi_chuong,
    _tran_canh_gioi_hieu_dung, _hop_canh_gioi,
    TL_TI_LE_ROI, TL_TI_LE_PHAM_ROI, TL_PHAM_CHO, _pham_cho_duoc, _pham_tieu_hao,
    _chon_theo_ti_le, _chon_do_roi, _tl_hat, _tl_ngau,
    co_chuong, kiem_chuong,
    luu, nap, ds_luu, xoa_luu, tom_tat,
    _khong_dau, _trang_thai_gon, _boi_canh, _thang_cap, _dieu_kien_hop,
  };

  goc.Engine = Engine;
  if (typeof module !== "undefined" && module.exports) module.exports = Engine;
})(typeof globalThis !== "undefined" ? globalThis : this);
