"""Engine game Hồng Đức Tu Tiên Lộ — cơ chế "chương + đoạn".

Mỗi chương là một chuỗi đoạn (18 đoạn ≈ 45 phút). Đoạn đi một chiều, đánh dấu `da_qua`
để chống lặp. Trạng thái lưu ra file, nạp lại mỗi lượt để AI không "quên".

Không phụ thuộc thư viện ngoài — chỉ dùng thư viện chuẩn Python.
"""

from __future__ import annotations

import copy
import json
import math
import os
import random
import re
import unicodedata
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS_DIR = os.path.join(ROOT, "game", "chapters")
SAVES_DIR = os.path.join(ROOT, "data", "saves")
XUAT_THAN_PATH = os.path.join(ROOT, "game", "xuat_than.json")

HE_PHAP = ["kim", "moc", "thuy", "hoa", "tho", "loi", "phong", "bang", "doc"]

CANH_GIOI = [
    "Luyện Khí tầng 1", "Luyện Khí tầng 2", "Luyện Khí tầng 3", "Luyện Khí tầng 4",
    "Luyện Khí tầng 5", "Luyện Khí tầng 6", "Luyện Khí tầng 7", "Luyện Khí tầng 8",
    "Luyện Khí tầng 9", "Luyện Khí tầng 10", "Luyện Khí tầng 11", "Luyện Khí tầng 12",
    "Luyện Khí tầng 13",
    "Trúc Cơ sơ kỳ", "Trúc Cơ trung kỳ", "Trúc Cơ hậu kỳ",
    "Kết Đan sơ kỳ", "Kết Đan trung kỳ", "Kết Đan hậu kỳ",
    "Nguyên Anh sơ kỳ", "Nguyên Anh trung kỳ", "Nguyên Anh hậu kỳ",
    "Hóa Thần sơ kỳ", "Hóa Thần trung kỳ", "Hóa Thần hậu kỳ",
]

CANH_GIOI_CU = {
    "Trúc Cơ": "Trúc Cơ sơ kỳ",
    "Kết Đan": "Kết Đan sơ kỳ",
    "Nguyên Anh": "Nguyên Anh sơ kỳ",
    "Hóa Thần": "Hóa Thần sơ kỳ",
}

HE_NGU_HANH = ["kim", "moc", "thuy", "hoa", "tho"]

TL_LINH_CAN = {
    "thien": {"ten": "Thiên Linh Căn", "he_so": 2.0, "sat_thuong_pct": 20, "mo_ta": "Đơn hệ thuần khiết, tu luyện ×2.0, sát thương hệ tương ứng +20%."},
    "dia": {"ten": "Địa Linh Căn", "he_so": 1.5, "sat_thuong_pct": 20, "mo_ta": "Song hệ thượng phẩm, tu luyện ×1.5, sát thương hệ tương ứng +20%."},
    "chan": {"ten": "Chân Linh Căn", "he_so": 1.1, "sat_thuong_pct": 10, "mo_ta": "Tam hệ trung phẩm, tu luyện ×1.1, sát thương hệ tương ứng +10%."},
    "ngu_hanh": {"ten": "Ngũ Hành Tạp Linh Căn", "he_so": 0.6, "sat_thuong_pct": 10, "mo_ta": "Ngũ hành tạp căn, tu luyện ×0.6, sát thương ngũ hành +10%."},
}


def _dam_bao_linh_can(state: dict) -> dict:
    lc = state.get("linh_can")
    if not isinstance(lc, dict):
        lc = {"loai": "ngu_hanh", "he": "kim", "cac_he": list(HE_NGU_HANH)}
        state["linh_can"] = lc
    loai = lc.get("loai") if lc.get("loai") in TL_LINH_CAN else "ngu_hanh"
    lc["loai"] = loai
    he = lc.get("he") if lc.get("he") in HE_NGU_HANH else "kim"
    lc["he"] = he
    if not isinstance(lc.get("cac_he"), list) or not lc["cac_he"]:
        lc["cac_he"] = list(HE_NGU_HANH) if loai == "ngu_hanh" else [he]
    tt = TL_LINH_CAN[loai]
    return {
        "loai": loai,
        "ten": tt["ten"],
        "he_so": tt["he_so"],
        "he": he,
        "cac_he": list(lc["cac_he"]),
        "sat_thuong_pct": tt["sat_thuong_pct"],
        "mo_ta": tt["mo_ta"],
    }

def _tu_vi_da_toa(state: dict) -> int:
    """Tu vi một ngày đả tọa: 10 với linh căn khởi đầu, cao hơn với linh căn tốt.

    TL_TU_VI_DA_TOA là mức của linh căn khởi đầu, còn `he_so` trong TL_LINH_CAN là
    hệ số tương đối — chia cho hệ số khởi đầu để mốc 10 tu vi/ngày (3 350 ngày cho
    33 500 tu vi) không bị nhân đôi lần nữa thành 6.
    """
    lc = _dam_bao_linh_can(state)
    return _lam_tron(TL_TU_VI_DA_TOA * lc["he_so"] / TL_LINH_CAN["ngu_hanh"]["he_so"])


TINH_CACH_PATH = os.path.join(ROOT, "game", "tinh_cach.json")
_tinh_cach_cache: dict | None = None


def load_tinh_cach() -> dict:
    """Nạp hồ sơ tính cách NPC (thay cho thang hảo cảm đã bỏ)."""
    global _tinh_cach_cache
    if _tinh_cach_cache is None:
        with open(TINH_CACH_PATH, encoding="utf-8") as f:
            _tinh_cach_cache = json.load(f)
    return _tinh_cach_cache


def tinh_cach_cua(ten: str) -> dict | None:
    for n in load_tinh_cach()["nhan_vat"]:
        if n["ten"] == ten:
            return n
    return None



def _zero_he():
    return {h: 0 for h in HE_PHAP}


# ---------------------------------------------------------------- tu luyện
#
# Phần "Vào động phủ": nhân vật vào động phủ, tiêu ngày để luyện/cày, rồi
# quay ra truyện với chỉ số đã đổi. Ngân sách ngày dùng CHUNG cho cả chương
# (cách A): vào nhiều lần vẫn còn ngần ấy ngày, tiêu hết là hết.
#
# Mọi phép đổ xúc xắc dùng số ngẫu nhiên CÓ HẠT GIỐNG, sinh từ (tên nhân vật,
# số ngày đã dùng). Chơi lại cùng nhân vật ở cùng ngày ra cùng kết quả, nên
# test kiểm được. Bản Python và bản JS phải cho ra đúng cùng một dãy số —
# sửa một bên là phải sửa bên kia (test đối chiếu ở khối TL).

# Không còn trần ngày: thời gian chỉ còn ý nghĩa TUỔI. Một năm = 360 ngày
# (12 tháng × 30 ngày) để tuổi tính tròn theo năm tu hành.
NGAY_MOI_NAM = 360
THANG_MOI_NAM = 12
NGAY_MOI_THANG = 30
TUOI_DAU = 16               # khớp chương 1: thiếu niên nhập môn
THO_NGUYEN_LUYEN_KHI = 120  # Luyện Khí kỳ sống 120 năm
CANH_BAO_THO_NAM = 3        # còn <= 3 năm thì cảnh báo đỏ
# Giữ hằng số cũ để bản lưu / UI cũ không vỡ; KHÔNG còn dùng để chặn hành động.

# Hai ví tiền tách hẳn. Chương 1 là chợ phàm nhân, chỉ biết bạc. Từ chương 2
# người chơi bước vào Thái Nam Tiểu Hội — chợ của người tu, nơi canon nói rõ
# "không mua bán bằng bạc" (c2_d09): hàng phàm nhân vẫn trả bạc, còn đan dược,
# phù lục, pháp bảo và nguyên liệu trả linh thạch. Không có tỉ giá giữa hai ví —
# linh thạch chỉ đến từ giết yêu thú, giết tà tu và bán đồ tu tiên.
PHIEN_BAN_TIEN = 2

# Chương nào dùng linh thạch cho hàng tu tiên. Trước chương này mọi thứ vẫn bạc.
CHUONG_CO_LINH_THACH = 2

# Tỉ lệ rơi linh thạch của từng con, khai riêng chứ không theo hạng: con càng
# khó đánh càng phải cho nhiều. Tỉ lệ thắng đo được (chương 2) là 100% với Bạch
# Thố Tinh ở tầng 1, còn Hắc Xà Yêu Vương chỉ 0-6% ngay ở tầng 6 — dùng chung
# một tỉ lệ theo hạng thì con dễ thành máy in và con khó không ai buồn đánh.
TL_ROI_LINH_THACH = {
    "son_tru": (2, 1),
    "thanh_xa": (3, 1),
    "bach_tho": (2, 1),
    "da_lang": (3, 1),
    "hac_thu": (2, 1),
    "hac_lang": (9, 1),
    "thiet_giap": (10, 1),
    "xich_vien": (8, 1),
    "bach_lang_vuong": (100, 1),
    "hac_xa_vuong": (100, 1),
    "huyet_ho_vuong": (100, 2),
    "liet_diem_su": (40, 1),
    "loi_ung_vuong": (100, 3),
    "huyen_bang_giao": (50, 2),
    "kim_cuong_vien_vuong": (100, 4),
    "u_minh_bao": (60, 2),
    "cuu_vi_yeu_ho": (100, 5),
}

# Tà tu chết để lại túi — truyện đã ghi "trong túi hắn có ba viên linh thạch"
# (c2_d25c_1). Số này cố định, không đổ xúc xắc: giết người là mốc truyện.
TL_TA_TU_LINH_THACH = 3


# Trần cảnh giới theo chương: cày bao nhiêu cũng không vượt. Chương 2 chặn ở
# tầng 6 — cũng là lý do phải tìm đường khác qua cổng boss.
TRAN_CANH_GIOI = {1: "Luyện Khí tầng 3", 2: "Luyện Khí tầng 6"}

# Chương 1 có hai nhánh kể chuyện, mỗi nhánh đột phá ở một tầng khác nhau:
# `mon_phai` đột phá tầng hai ở c1_p12 rồi khép chương ở tầng hai, `tan_tu` đột
# phá tầng ba ở c1_d10. Trần chung tầng ba từng để nhánh `mon_phai` cày vượt mốc
# truyện, rồi tới c1_p12 câu thoại "Luyện Khí tầng hai" hoá sai.
TRAN_CANH_GIOI_THEO_NHOM = {
    1: {"mon_phai": "Luyện Khí tầng 2"},
}


def _tran_canh_gioi(state: dict) -> str | None:
    """Trần cảnh giới của lượt chơi: trần riêng của nhánh trước, rồi trần chương."""
    chuong = int(state.get("chuong") or 1)
    rieng = (TRAN_CANH_GIOI_THEO_NHOM.get(chuong) or {}).get(
        state.get("nhom_xuat_than") or "")
    return rieng or TRAN_CANH_GIOI.get(chuong)

# Cảnh giới GỐC — bỏ phần tầng. Người chơi Luyện Khí tầng 1 và tầng 13 dùng
# chung một hạng đồ; Luyện Khí KHÔNG dùng được đồ Trúc Cơ. Mọi món hàng khai
# `canh_gioi_can` theo đúng thang này, không khai theo tầng.
CANH_GIOI_GOC = ["Phàm nhân", "Luyện Khí", "Trúc Cơ", "Kết Đan", "Nguyên Anh", "Hóa Thần"]


def _canh_gioi_goc(canh_gioi: str | None) -> str:
    """'Luyện Khí tầng 7' -> 'Luyện Khí'; 'Trúc Cơ' -> 'Trúc Cơ'."""
    ten = str(canh_gioi or "").strip()
    if not ten:
        return CANH_GIOI_GOC[0]
    for goc in CANH_GIOI_GOC:
        if ten == goc or ten.startswith(goc + " "):
            return goc
    return CANH_GIOI_GOC[0]


def _thu_hang_canh_gioi(canh_gioi: str | None) -> int:
    """Thứ hạng của cảnh giới gốc trong thang — để so sánh 'đủ trình' hay chưa."""
    goc = _canh_gioi_goc(canh_gioi)
    return CANH_GIOI_GOC.index(goc) if goc in CANH_GIOI_GOC else 0


def _tran_canh_gioi_chuong(chuong: int | None) -> str | None:
    """Trần cảnh giới gốc của chương — None khi chương chưa khai.

    Trước đây chưa khai thì đoán "Kết Đan". Đoán sai: chương 3 (chưa viết) mở
    toang đồ Kết Đan, và người chơi Luyện Khí mua được Tử Điện Đao của Trúc Cơ —
    trái hẳn luật "cảnh giới, không phải tầng". Không khai thì trả None để luật
    dưới tự dựa vào cảnh giới người chơi.
    """
    tran = TRAN_CANH_GIOI.get(int(chuong or 1))
    return _canh_gioi_goc(tran) if tran else None


def _tran_canh_gioi_hieu_dung(state: dict) -> str:
    """Trần hiệu dụng = thấp hơn giữa trần chương (nếu khai) và cảnh giới người chơi.

    Trần chương là thứ thay thế cho "vùng này bán tới đâu"; luật thật là cảnh giới
    người chơi. Lấy cả hai nên chương 2 vẫn không bày đồ Trúc Cơ (trần chương),
    và Luyện Khí ở chương 3+ cũng không thấy đồ Trúc Cơ (cảnh giới người chơi).
    Chương chưa khai trần thì chỉ còn cảnh giới người chơi — không đoán.
    """
    ung_vien = [_thu_hang_canh_gioi(state.get("canh_gioi"))]
    tran_chuong = _tran_canh_gioi_chuong(state.get("chuong"))
    if tran_chuong is not None:
        ung_vien.append(_thu_hang_canh_gioi(tran_chuong))
    return CANH_GIOI_GOC[min(ung_vien)]


def _hop_canh_gioi(mon: dict, state: dict) -> bool:
    """Món này có được phép bày bán với người chơi ở trạng thái này không."""
    can = _canh_gioi_goc(mon.get("canh_gioi_can"))
    return CANH_GIOI_GOC.index(can) <= CANH_GIOI_GOC.index(_tran_canh_gioi_hieu_dung(state))

TL_VIEC = {
    "da_toa": {"ten": "Đả tọa", "ngay": 1},
    "san": {"ten": "Săn yêu thú", "ngay": 3},
    "luyen_dan": {"ten": "Luyện đan", "ngay": 1},
    "cho": {"ten": "Đi phường thị", "ngay": 0},
}

# 10 tu vi/ngày là mức của LINH CĂN KHỞI ĐẦU (Ngũ Hành Tạp Linh Căn, ×0,6 trong
# TL_LINH_CAN). Linh căn tốt hơn vẫn nhân lên theo tỉ lệ cũ, nên đây là mốc chuẩn:
# 33 500 tu vi của Luyện Khí 1→6 ÷ 10 = 3 350 ngày (~9,3 năm) — vừa một phần tư
# thọ nguyên 120 năm. Chú thích cũ ("35/ngày, 30 ngày lên tầng 6, mốc 992") đã
# sai từ lúc bảng mốc nới lên 2 800…11 500, xoá đi để không ai đọc nhầm.
TL_TU_VI_DA_TOA = 10
# Mốc tu vi của từng tầng (chỉ số = tầng hiện tại - 1). Tầng 6 trở đi giữ nhịp
# ×1,35 cũ để chương sau không phải sửa lại bảng.
TL_TU_VI_CAN = [2800, 4200, 6200, 8800, 11500]

# Yêu thú vùng Thái Nam Sơn Cốc. `bac` là bậc trong CANH_GIOI; `hang` chia độ khó:
# "thuong" (dễ, cho người mới), "tinh_anh" (khá), "yeu_vuong" (boss nhỏ, thưởng lớn).
# `nguy_hiem` là % bị cắn mỗi lần săn. `tu_vi` là tu vi khi giết được.
TL_YEU_THU = [
    # --- Thường: vào được ngay từ Luyện Khí tầng 1 ---
    {"ma": "son_tru", "ten": "Sơn Trư", "hang": "thuong", "bac": 1, "vat": "Nanh sói", "so_vat": 1,
     "tu_vi": 70, "nguy_hiem": 25, "he": "tho", "sinh_luc": 22, "tan_cong": 4, "phong_thu": 2, "toc_do": 8},
    {"ma": "thanh_xa", "ten": "Thanh Xà", "hang": "thuong", "bac": 1, "vat": "Mật xà", "so_vat": 1,
     "tu_vi": 70, "nguy_hiem": 30, "he": "doc", "sinh_luc": 32, "tan_cong": 3, "phong_thu": 1, "toc_do": 12},
    {"ma": "bach_tho", "ten": "Bạch Thố Tinh", "hang": "thuong", "bac": 1, "vat": "Linh thảo", "so_vat": 2,
     "tu_vi": 60, "nguy_hiem": 15, "he": "moc", "sinh_luc": 30, "tan_cong": 2, "phong_thu": 2, "toc_do": 14},
    {"ma": "da_lang", "ten": "Dã Lang", "hang": "thuong", "bac": 2, "vat": "Nanh sói", "so_vat": 2,
     "tu_vi": 80, "nguy_hiem": 35, "he": "phong", "sinh_luc": 42, "tan_cong": 4, "phong_thu": 3, "toc_do": 13},
    {"ma": "hac_thu", "ten": "Hắc Thử", "hang": "thuong", "bac": 1, "vat": "Nanh sói", "so_vat": 1,
     "tu_vi": 60, "nguy_hiem": 20, "he": "doc", "sinh_luc": 22, "tan_cong": 4, "phong_thu": 1, "toc_do": 15},
    # --- Tinh anh: gặp được từ tầng 1, nhưng chỉ nên đánh khi đã khá. ---
    {"ma": "hac_lang", "ten": "Hắc Lang Tinh Anh", "hang": "tinh_anh", "bac": 3, "vat": "Nanh sói", "so_vat": 3,
     "tu_vi": 130, "nguy_hiem": 40, "he": "phong", "sinh_luc": 64, "tan_cong": 10, "phong_thu": 4, "toc_do": 15,
     "vo_ky": ["luu_van_chuong"], "trong_so": 80},
    {"ma": "thiet_giap", "ten": "Thiết Giáp Thử", "hang": "tinh_anh", "bac": 3, "vat": "Mật xà", "so_vat": 2,
     "tu_vi": 130, "nguy_hiem": 40, "he": "kim", "sinh_luc": 74, "tan_cong": 11, "phong_thu": 9, "toc_do": 10,
     "vo_ky": ["pha_son_quyen"], "trong_so": 80},
    {"ma": "xich_vien", "ten": "Xích Viên Tinh Anh", "hang": "tinh_anh", "bac": 4, "vat": "Linh thảo", "so_vat": 4,
     "tu_vi": 150, "nguy_hiem": 45, "he": "hoa", "sinh_luc": 88, "tan_cong": 11, "phong_thu": 5, "toc_do": 14,
     "phap_thuat": ["hoa_cau_thuat"], "trong_so": 68},
    # --- Yêu vương: thưởng lớn, đánh rất khó. Chỉ thắng được khi đã tầng 5-6
    #     hoặc có pháp bảo tốt / dùng Tuyết Cơ - Kiếm Linh. ---
    {"ma": "bach_lang_vuong", "ten": "Bạch Lang Yêu Vương", "hang": "yeu_vuong", "bac": 5, "vat": "Nanh sói", "so_vat": 6,
     "tu_vi": 475, "nguy_hiem": 55, "he": "phong", "sinh_luc": 110, "tan_cong": 13, "phong_thu": 8, "toc_do": 17, "bao_kich": 90,
     "vo_ky": ["luu_van_chuong", "pha_son_quyen"], "trong_so": 240},
    {"ma": "hac_xa_vuong", "ten": "Hắc Xà Yêu Vương", "hang": "yeu_vuong", "bac": 6, "vat": "Mật xà", "so_vat": 5,
     "tu_vi": 525, "nguy_hiem": 60, "he": "doc", "sinh_luc": 120, "tan_cong": 14, "phong_thu": 9, "toc_do": 16, "bao_kich": 100,
     "vo_ky": ["that_huyen_quyen"], "phap_thuat": ["bang_cham_thuat"], "trong_so": 240},
    # --- Quái bậc 7–13 ---
    {"ma": "huyet_ho_vuong", "ten": "Huyết Hổ Vương", "hang": "yeu_vuong", "bac": 7, "vat": "Nanh sói", "so_vat": 7,
     "tu_vi": 680, "nguy_hiem": 68, "he": "hoa", "sinh_luc": 126, "tan_cong": 17, "phong_thu": 9, "toc_do": 17, "bao_kich": 100,
     "vo_ky": ["pha_son_quyen"], "phap_thuat": ["hoa_cau_thuat"], "trong_so": 6},
    {"ma": "liet_diem_su", "ten": "Liệt Diễm Sư", "hang": "tinh_anh", "bac": 8, "vat": "Nanh sói", "so_vat": 5,
     "tu_vi": 320, "nguy_hiem": 70, "he": "hoa", "sinh_luc": 142, "tan_cong": 18, "phong_thu": 10, "toc_do": 16, "bao_kich": 90,
     "phap_thuat": ["hoa_cau_thuat"], "trong_so": 5},
    {"ma": "loi_ung_vuong", "ten": "Lôi Ưng Vương", "hang": "yeu_vuong", "bac": 9, "vat": "Linh thảo", "so_vat": 8,
     "tu_vi": 900, "nguy_hiem": 75, "he": "loi", "sinh_luc": 150, "tan_cong": 21, "phong_thu": 10, "toc_do": 22, "bao_kich": 110,
     "vo_ky": ["luu_van_chuong"], "phap_thuat": ["loi_dien_thuat"], "trong_so": 4},
    {"ma": "huyen_bang_giao", "ten": "Huyền Băng Giao", "hang": "tinh_anh", "bac": 10, "vat": "Mật xà", "so_vat": 6,
     "tu_vi": 420, "nguy_hiem": 78, "he": "bang", "sinh_luc": 185, "tan_cong": 22, "phong_thu": 13, "toc_do": 18, "bao_kich": 100,
     "phap_thuat": ["bang_cham_thuat"], "trong_so": 4},
    {"ma": "kim_cuong_vien_vuong", "ten": "Kim Cương Viên Vương", "hang": "yeu_vuong", "bac": 11, "vat": "Linh thảo", "so_vat": 9,
     "tu_vi": 1150, "nguy_hiem": 82, "he": "kim", "sinh_luc": 230, "tan_cong": 25, "phong_thu": 18, "toc_do": 16, "bao_kich": 110,
     "vo_ky": ["pha_son_quyen"], "phap_thuat": ["tho_giap_thuat"], "trong_so": 3},
    {"ma": "u_minh_bao", "ten": "U Minh Báo", "hang": "tinh_anh", "bac": 12, "vat": "Nanh sói", "so_vat": 7,
     "tu_vi": 540, "nguy_hiem": 86, "he": "doc", "sinh_luc": 250, "tan_cong": 27, "phong_thu": 16, "toc_do": 24, "bao_kich": 120,
     "vo_ky": ["luu_van_chuong"], "trong_so": 3},
    {"ma": "cuu_vi_yeu_ho", "ten": "Cửu Vĩ Yêu Hồ", "hang": "yeu_vuong", "bac": 13, "vat": "Linh thảo", "so_vat": 12,
     "tu_vi": 1500, "nguy_hiem": 92, "he": "hoa", "sinh_luc": 290, "tan_cong": 30, "phong_thu": 19, "toc_do": 23, "bao_kich": 130,
     "phap_thuat": ["hoa_cau_thuat", "hoi_xuan_thuat"], "trong_so": 2},
]

# Tà tu phong toả Thái Nam Cốc (chương 2, ngày cuối). Không nằm trong vòng săn
# thường — hắn có chỉ số đầy đủ như người chơi, nên trận được tính bằng cách so
# từng chỉ số chứ không chỉ so bậc cảnh giới.
TL_TA_TU = {
    "ma": "ta_tu_tang5", "ten": "Tà tu áo xám", "hang": "ta_tu", "bac": 5,
    "he": "kim", "sinh_luc": 98, "tan_cong": 6, "phong_thu": 6, "toc_do": 12,
    "bao_kich": 70, "chi_mang": 3, "xuyen_giap": 10,
    "vat": "Phù lục chưa dùng", "so_vat": 1, "tu_vi": 400,
}

# Tên cầm đầu toán tà tu ở khe núi (c2_p10), Luyện Khí tầng 8. Đây là trận
# "tự đánh một mình" thật: người chơi phải luyện tới tầng 5-6 và mặc đủ đồ.
# Số đo 200 trận/ô với Phá Giáp Đao + Giáp da thú, không dùng bùa/đan:
#   tầng 6 + vũ khí thượng + giáp thượng → 79%
#   tầng 6 + vũ khí thượng + giáp hạ     → 18%
#   tầng 5 + vũ khí cực phẩm + giáp hạ   → 85%
# Hắn có một tấm phù, nên đòn đầu của hắn mạnh hơn — không phải "máu giấy".
TL_TA_TU_TANG8 = {
    "ma": "ta_tu_tang8", "ten": "Tà tu cầm đầu", "hang": "ta_tu", "bac": 8,
    "he": "kim", "sinh_luc": 165, "tan_cong": 25, "phong_thu": 16, "toc_do": 18,
    "bao_kich": 90, "chi_mang": 3, "xuyen_giap": 15,
    "bua_sat_thuong": 25,
    "linh_luc": 18, "the_luc": 25, "dan_hoi_mau": 50, "so_dan": 2,
    "vo_ky": ["that_huyen_quyen"], "phap_thuat": [],
    "vat": "Túi trữ vật", "so_vat": 1, "tu_vi": 600, "thuong_linh_thach": 5,
}

# Hàn Lập ở trận cuối chương 2. Canon: lúc này hắn Luyện Khí tầng 9, nhưng vừa
# đánh nhau với tà tu nên đã kiệt — đó là lý do người chơi tầng 6 hạ được hắn.
# Hắn KHÔNG BAO GIỜ bị giết: cả bốn lối kết đều là hắn rút lui, chỉ khác cách rút.
# `thuong_linh_thach: 0` vì hắn chạy cùng túi đồ — không lục túi được.
#
# HAI BỘ SỐ, không phải một: hai nhánh là hai dòng thời gian riêng (luật A), nên
# Hàn Lập gặp ở mỗi nhánh là một lần gặp khác — hắn đã kiệt khác nhau, và người
# chơi đối đầu hắn với thực lực khác nhau. Dùng chung một bộ thì nhánh P thắng
# 100% trong khi nhánh D chỉ 58%: P mạnh hơn D ở CẢ BỐN chỉ số, nên không có bộ
# số chung nào cho ra hai tỉ lệ mong muốn.
#
# Số đo 3000 trận/ô, mục tiêu D 60% / P 70%:
#   han_lap_d: D tầng 6 + Huyền Thiết Đao → 58%
#   han_lap_p: P tầng 6 + Huyền Thiết Đao → 70%
# Tay không vẫn thua gần chắc (0% / 2%) — giữ ý "phải chuẩn bị mới thắng".
TL_HAN_LAP_D = {
    "ma": "han_lap_d", "ten": "Hàn Lập", "hang": "nguoi", "bac": 9,
    "he": "", "sinh_luc": 44, "tan_cong": 16, "phong_thu": 16, "toc_do": 14,
    "bao_kich": 45, "chi_mang": 2, "xuyen_giap": 8,
    "vat": "Túi vải", "so_vat": 1, "tu_vi": 200, "thuong_linh_thach": 0,
}

# Nhánh P: hắn đã hồi được nhiều hơn, nhưng bạo kích thấp — P có Thất Huyền quyền
# nên đỡ đòn tốt hơn, muốn hạ được phải đánh bền chứ không ăn may.
TL_HAN_LAP_P = {
    "ma": "han_lap_p", "ten": "Hàn Lập", "hang": "nguoi", "bac": 9,
    "he": "", "sinh_luc": 50, "tan_cong": 20, "phong_thu": 16, "toc_do": 14,
    "bao_kich": 10, "chi_mang": 2, "xuyen_giap": 8,
    "vat": "Túi vải", "so_vat": 1, "tu_vi": 200, "thuong_linh_thach": 0,
}

# Mọi đối thủ của `tran_dau` phải nằm đây — trước kia chỉ so với một hằng số
# nên thêm đối thủ thứ hai là lỗi "Không tìm thấy đối thủ".
TL_DOI_THU = {
    TL_TA_TU["ma"]: TL_TA_TU,
    TL_TA_TU_TANG8["ma"]: TL_TA_TU_TANG8,
    TL_HAN_LAP_D["ma"]: TL_HAN_LAP_D,
    TL_HAN_LAP_P["ma"]: TL_HAN_LAP_P,
}

# Tu vi khi THUA: cọ xát cũng ngộ đạo, nhưng ít hơn thắng nhiều. Nhờ đây mà đường
# săn tự lên được tầng, không phải chỉ đả tọa. Xem cách tính trong tl_danh.
TL_TU_VI_THUA = 0

# Tỉ lệ gặp theo hạng. Yêu vương hiếm — gặp phải là chuyện lớn, không phải ngày thường.
TL_GAP = {"thuong": 62, "tinh_anh": 30, "yeu_vuong": 8}

# Hạng nào thì cần cảnh giới nào mới săn được. Dưới ngưỡng vẫn gặp nhưng tỉ lệ
# thắng rất thấp — không chặn cứng, để người chơi tự thấy mình yếu.

# Hạ ngưỡng gặp: tầng nào cũng có cơ hội gặp tinh anh/yêu vương. Vẫn rất khó
# thắng nếu yếu — nhưng gặp được, để buff Tuyết Cơ/Kiếm Linh có chỗ dùng.
# Ngưỡng cảnh giới để GẶP mỗi hạng thú — CỐ Ý để 0 (người dùng chốt 2026-11-28):
# tầng nào cũng có cơ duyên gặp yêu vương, nhưng tỉ lệ thắng phải rất thấp. Đừng
# dựng lại ngưỡng ở đây để "chữa" chuyện thắng dễ — gốc nằm ở bảng máu bên dưới.
TL_NGUONG = {"thuong": 0, "tinh_anh": 0, "yeu_vuong": 0}

# ---------------------------------------------------------------- 9 hệ nguyên tố
#
# 5 hệ chính khắc vòng tròn: kim → mộc → thổ → thủy → hỏa → kim.
# 4 hệ phụ (lôi/phong/băng/độc) không khắc ai, nhưng xuyên kháng: kháng của địch
# chỉ còn một nửa khi bị hệ phụ đánh.
HE_NGUYEN_TO = ["kim", "moc", "thuy", "hoa", "tho", "loi", "phong", "bang", "doc"]
KHAC_CHE = {"kim": "moc", "moc": "tho", "tho": "thuy", "thuy": "hoa", "hoa": "kim"}
HE_PHU = ("loi", "phong", "bang", "doc")
# Mã hệ trong dữ liệu là tiếng Việt không dấu; hiện ra phải có dấu mới đọc được.
TL_NHAN_HE = {"kim": "kim", "moc": "mộc", "thuy": "thủy", "hoa": "hỏa", "tho": "thổ",
              "loi": "lôi", "phong": "phong", "bang": "băng", "doc": "độc"}

# Sát thương nhân hệ số này để con số đủ lớn mà đánh nhau (tan_cong 3-13).
# Đổi số này là đổi nhịp trận: to hơn thì trận ngắn hơn.
TL_SAT_THUONG_K = 4

# Máu chiến đấu TÁCH KHỎI sinh lực. Sinh lực là sức lao động trong ngày (26 điểm,
# mỗi trận tiêu vài điểm); máu là thứ quyết định thắng thua trong một trận. Gộp
# hai thứ làm một thì trận nào cũng chỉ hai đòn là xong — mọi tỉ lệ thắng nhảy
# 0% hoặc 100%, không điều chỉnh được.
TL_MAU_HE_SO = 6

# Sinh lực mất sau trận = máu đã mất quy đổi, tối thiểu 1.
TL_SINH_LUC_SAU_TRAN = 5
# Trận đánh tối đa bao nhiêu hiệp trước khi phân thắng bại theo máu còn lại.
TL_SO_HIEP_TOI_DA = 30

# Người bạn đồng hành ra tay. Mỗi chương được 2 lần, giết chắc một con.
# Nhánh tán tu có Kiếm Linh, nhánh môn phái có Tuyết Cơ — chương 2 viết hai nhánh
# riêng, không ai có cả hai (xem `doan_dau_theo_nhom` trong chuong2.json).
TL_BUFF_MOI_CHUONG = 2
_TL_BUFF_TEN = {"kiem_linh": "Kiếm Linh", "tuyet_co": "Tuyết Cơ"}


def _tl_buff(state: dict) -> dict:
    """Lượt ra tay còn lại của bạn đồng hành trong chương này."""
    bp = state.get("buff")
    if not isinstance(bp, dict):
        bp = {}
        state["buff"] = bp
    bp.setdefault("kiem_linh", TL_BUFF_MOI_CHUONG)
    bp.setdefault("tuyet_co", TL_BUFF_MOI_CHUONG)
    return bp


def buff_cua_minh(state: dict) -> str | None:
    """Nhánh nào thì bạn đồng hành nấy: tán tu → Kiếm Linh, môn phái → Tuyết Cơ."""
    nhom = state.get("nhom_xuat_than") or ""
    if nhom == "mon_phai":
        return "tuyet_co"
    return "tuyet_co"


def _he_he_so(he_tc: str, he_pt: str) -> float:
    """Hệ tấn công khắc hệ phòng thủ thì 1.5, bị khắc thì 0.8."""
    if not he_tc or not he_pt:
        return 1.0
    if KHAC_CHE.get(he_tc) == he_pt:
        return 1.5
    if KHAC_CHE.get(he_pt) == he_tc:
        return 0.8
    return 1.0


TL_VO_KY = [
    {"ma": "that_huyen_quyen", "ten": "Thất Huyền quyền", "pham": "hoang", "canh_gioi": "Luyện Khí",
     "ban": True, "nguon": "chuong_1",
     "sat_thuong": [1.2, 1.4, 1.6, 1.8], "the_luc": [5, 6, 7, 8], "linh_luc": 0,
     "mo_ta": "Bài quyền nhập môn của Thất Huyền Môn, đòn nặng."},
    {"ma": "luu_van_chuong", "ten": "Lưu Vân Chưởng", "pham": "hoang", "canh_gioi": "Luyện Khí",
     "ban": True, "nguon": "phuong_thi",
     "sat_thuong": [1.1, 1.2, 1.3, 1.4], "the_luc": [3, 4, 5, 6], "linh_luc": 0,
     "mo_ta": "Chưởng pháp nhẹ và nhanh, tốn ít thể lực."},
    {"ma": "pha_son_quyen", "ten": "Phá Sơn Quyền", "pham": "hoang", "canh_gioi": "Luyện Khí",
     "ban": True, "nguon": "phuong_thi",
     "sat_thuong": [1.3, 1.5, 1.7, 1.9], "the_luc": [7, 9, 11, 13], "linh_luc": 0,
     "mo_ta": "Quyền nặng phá đá, sát thương cao nhưng tốn thể lực."},
]

TL_PHAP_THUAT = [
    {"ma": "hoa_cau_thuat", "ten": "Hỏa Cầu Thuật", "pham": "hoang", "canh_gioi": "Luyện Khí",
     "he": "hoa", "ban": True, "nguon": "phuong_thi", "linh_luc": 3,
     "sat_thuong": [1.2, 1.3, 1.4, 1.5],
     "mo_ta": "Ném cầu lửa vào địch, sát thương hệ hỏa."},
    {"ma": "bang_cham_thuat", "ten": "Băng Châm Thuật", "pham": "hoang", "canh_gioi": "Luyện Khí",
     "he": "bang", "ban": True, "nguon": "phuong_thi", "linh_luc": 3,
     "sat_thuong": [1.0, 1.1, 1.2, 1.3], "lam_cham": 1,
     "mo_ta": "Băng châm làm chậm địch 1 hiệp."},
    {"ma": "loi_dien_thuat", "ten": "Lôi Điện Thuật", "pham": "huyen", "canh_gioi": "Luyện Khí",
     "he": "loi", "ban": True, "nguon": "phuong_thi", "linh_luc": 5,
     "sat_thuong": [1.6, 1.8, 2.0, 2.2],
     "mo_ta": "Sấm sét đánh thẳng, sát thương cao."},
    {"ma": "tho_giap_thuat", "ten": "Thổ Giáp Thuật", "pham": "hoang", "canh_gioi": "Luyện Khí",
     "he": "tho", "ban": True, "nguon": "phuong_thi", "linh_luc": 2,
     "phong_thu_pct": [30, 35, 40, 45], "so_hiep": 1,
     "mo_ta": "Dựng giáp đá, tăng phòng thủ 1 hiệp."},
    {"ma": "hoi_xuan_thuat", "ten": "Hồi Xuân Thuật", "pham": "hoang", "canh_gioi": "Luyện Khí",
     "he": "moc", "ban": True, "nguon": "phuong_thi", "linh_luc": 4,
     "hoi_mau_pct": [20, 25, 30, 35],
     "mo_ta": "Hồi sinh lực bằng linh khí hệ mộc."},
]


def _ds_ky_nang(loai: str) -> list[dict]:
    if loai == "vo_ky":
        return TL_VO_KY
    if loai == "phap_thuat":
        return TL_PHAP_THUAT
    return []


def _ky_nang_theo_ma(loai: str, ma: str) -> dict | None:
    return next((x for x in _ds_ky_nang(loai) if x["ma"] == ma), None)


def _dam_bao_chi_so(state: dict) -> None:
    if state.get("canh_gioi") in CANH_GIOI_CU:
        state["canh_gioi"] = CANH_GIOI_CU[state["canh_gioi"]]
    cs = state.get("chi_so")
    if not isinstance(cs, dict):
        cs = {}
        state["chi_so"] = cs
    if not isinstance(cs.get("the_luc"), dict):
        ll = cs.get("linh_luc") or {"hien": 10, "max": 10}
        cs["the_luc"] = {"hien": ll.get("hien", 10), "max": ll.get("max", 10)}
    for khoa in ("linh_luc", "the_luc"):
        o = cs.get(khoa)
        if isinstance(o, dict) and "max" in o and "hien" in o:
            o["hien"] = max(0, min(o["max"], o["hien"]))
    _dam_bao_linh_can(state)


def _sat_thuong(cs_tc: dict, cs_pt: dict, he_tc: str) -> int:
    """Sát thương một đòn. Bốn lớp: công, kháng hệ, phòng thủ (xuyên giáp), khắc hệ."""
    he_pt = cs_pt.get("he") or ""
    cong_phep = cs_tc.get("tan_cong_phep") or {}
    goc = (cs_tc.get("tan_cong", 0) + cong_phep.get(he_tc, 0)) * TL_SAT_THUONG_K
    # 1. Kháng hệ. Hệ phụ xuyên kháng nên chỉ còn nửa.
    khang = (cs_pt.get("khang_phep") or {}).get(he_tc, 0)
    if he_tc in HE_PHU:
        khang = khang / 2
    goc *= (100 - min(80, khang)) / 100
    # 2. Phòng thủ giảm theo tỉ lệ (không trừ thẳng, nếu trừ thẳng thì đòn nhỏ
    #    luôn về 1 và chỉ số phòng thủ thành vô nghĩa). Xuyên giáp bỏ qua một phần.
    pt = cs_pt.get("phong_thu", 0) * (1 - cs_tc.get("xuyen_giap", 0) / 100)
    goc *= 100 / (100 + pt * 8)
    # 3. Khắc hệ.
    goc *= _he_he_so(he_tc, he_pt)
    lc = cs_tc.get("linh_can")
    if lc and he_tc:
        hop = (lc.get("he") == he_tc) or (he_tc in (lc.get("cac_he") or []))
        if hop and lc.get("sat_thuong_pct"):
            goc *= 1 + lc["sat_thuong_pct"] / 100
    return max(1, _lam_tron(goc))


def _danh_mot_don(cs_tc: dict, cs_pt: dict, ngau) -> int:
    """Một đòn, có thể bạo kích. `ngau` là hàm trả số [0,1)."""
    ne = max(3, min(25, 5 + (cs_pt.get("toc_do", 0) - cs_tc.get("toc_do", 0))))
    if ngau() * 100 < ne:
        return 0
    he = cs_tc.get("he") or cs_tc.get("he_tan_cong") or ""
    st = _sat_thuong(cs_tc, cs_pt, he)
    st = max(1, _lam_tron(st * (0.85 + ngau() * 0.3)))
    if ngau() * 1000 < cs_tc.get("bao_kich", 0):
        st = st * 2 + cs_tc.get("chi_mang", 0)
    return st


def _mo_phong_tran(cs_minh: dict, cs_dich: dict, ngau) -> dict:
    """Mô phỏng trận tới khi một bên gục. Trả về thắng/thua + nhật ký hiệp.

    Không ai chết: `sinh_luc` về 0 nghĩa là bị thương nặng, không phải chết.
    Quá `TL_SO_HIEP_TOI_DA` hiệp thì xét theo phần trăm máu còn lại.
    """
    hp_minh = cs_minh.get("mau") or cs_minh["sinh_luc"]["max"] * TL_MAU_HE_SO
    hp_dich = cs_dich.get("mau") or cs_dich["sinh_luc"]["max"]
    max_minh = max(1, hp_minh)
    max_dich = max(1, hp_dich)
    dong = []
    # Ai nhanh hơn đánh trước. Bằng nhau thì người chơi đánh trước.
    minh_truoc = cs_minh.get("toc_do", 0) >= cs_dich.get("toc_do", 0)
    # Bùa/đan dùng một lần: cộng vào đòn ĐẦU TIÊN, không cộng vào cả trận.
    them_minh = cs_minh.get("sat_thuong_mot_lan", 0)
    them_dich = cs_dich.get("sat_thuong_mot_lan", 0)
    ll_m = cs_minh.get("linh_luc", 0)
    linh_minh = (ll_m.get("max") or ll_m.get("hien") or 0) if isinstance(ll_m, dict) else (ll_m or 0)
    tl_m = cs_minh.get("the_luc", 0)
    the_minh = (tl_m.get("max") or tl_m.get("hien") or 0) if isinstance(tl_m, dict) else (tl_m or 0)
    vk_minh_raw = cs_minh.get("vo_ky") or {}
    pt_minh_raw = cs_minh.get("phap_thuat") or {}
    vk_minh = list(vk_minh_raw.keys()) if isinstance(vk_minh_raw, dict) else list(vk_minh_raw)
    pt_minh = list(pt_minh_raw.keys()) if isinstance(pt_minh_raw, dict) else list(pt_minh_raw)
    pt_buff_minh = 0
    linh_dich = cs_dich.get("linh_luc", 0)
    the_dich = cs_dich.get("the_luc", 0)
    vk_dich = list(cs_dich.get("vo_ky") or [])
    pt_dich = list(cs_dich.get("phap_thuat") or [])
    pt_buff_dich = 0
    hiep = 0
    while hp_minh > 0 and hp_dich > 0 and hiep < TL_SO_HIEP_TOI_DA:
        hiep += 1
        thu_tu = ["minh", "dich"] if minh_truoc else ["dich", "minh"]
        for ben in thu_tu:
            if hp_minh <= 0 or hp_dich <= 0:
                break
            if ben == "minh":
                pt_buff_minh = 0
                cs_dich_ht = (
                    {**cs_dich, "phong_thu": _lam_tron(cs_dich.get("phong_thu", 0) * (1 + pt_buff_dich / 100))}
                    if pt_buff_dich else cs_dich
                )
                thu_pt_truoc_m = (hiep % 2 == 0)

                def thu_vk_m() -> bool:
                    nonlocal hp_dich, them_minh, the_minh
                    if not vk_minh:
                        return False
                    ma = vk_minh[(hiep - 1) % len(vk_minh)]
                    kn = _ky_nang_theo_ma("vo_ky", ma)
                    if not kn:
                        return False
                    idx_kn = _chi_so_cap(vk_minh_raw[ma]) if isinstance(vk_minh_raw, dict) else 0
                    tl_val = kn.get("the_luc", 0)
                    ton = tl_val[min(idx_kn, len(tl_val) - 1)] if isinstance(tl_val, list) else (tl_val or 0)
                    if the_minh < ton:
                        return False
                    the_minh -= ton
                    st_val = kn.get("sat_thuong", 1)
                    he_so = st_val[min(idx_kn, len(st_val) - 1)] if isinstance(st_val, list) else (st_val or 1)
                    st_goc = _danh_mot_don({**cs_minh, "he": kn.get("he") or cs_minh.get("he", "")}, cs_dich_ht, ngau)
                    if st_goc == 0:
                        dong.append(f"Hiệp {hiep}: ngươi thi triển {kn['ten']}, địch né được")
                        return True
                    st = max(1, _lam_tron(st_goc * he_so)) + them_minh
                    them_minh = 0
                    hp_dich -= st
                    dong.append(f"Hiệp {hiep}: ngươi thi triển {kn['ten']}, {st} sát thương "
                                f"(địch còn {max(0, hp_dich)})")
                    return True

                def thu_pt_m() -> bool:
                    nonlocal hp_minh, hp_dich, them_minh, linh_minh, pt_buff_minh
                    if not pt_minh:
                        return False
                    ma = pt_minh[(hiep - 1) % len(pt_minh)]
                    kn = _ky_nang_theo_ma("phap_thuat", ma)
                    if not kn:
                        return False
                    idx_kn = _chi_so_cap(pt_minh_raw[ma]) if isinstance(pt_minh_raw, dict) else 0
                    ll_val = kn.get("linh_luc", 0)
                    ton = ll_val[min(idx_kn, len(ll_val) - 1)] if isinstance(ll_val, list) else (ll_val or 0)
                    if linh_minh < ton:
                        return False
                    if kn.get("hoi_mau_pct"):
                        if hp_minh >= max_minh:
                            return False
                        linh_minh -= ton
                        hm = kn["hoi_mau_pct"]
                        pct = hm[min(idx_kn, len(hm) - 1)] if isinstance(hm, list) else hm
                        hoi = max(1, _lam_tron(max_minh * pct / 100))
                        hp_minh = min(max_minh, hp_minh + hoi)
                        dong.append(f"Hiệp {hiep}: ngươi thi triển {kn['ten']}, hồi {hoi} sinh lực "
                                    f"(ngươi còn {hp_minh})")
                        return True
                    linh_minh -= ton
                    if kn.get("phong_thu_pct"):
                        ptp = kn["phong_thu_pct"]
                        pct = ptp[min(idx_kn, len(ptp) - 1)] if isinstance(ptp, list) else ptp
                        pt_buff_minh = pct
                        dong.append(f"Hiệp {hiep}: ngươi thi triển {kn['ten']}, tăng {pct}% phòng thủ")
                        return True
                    st_val = kn.get("sat_thuong", 1)
                    he_so = st_val[min(idx_kn, len(st_val) - 1)] if isinstance(st_val, list) else (st_val or 1)
                    st_goc = _danh_mot_don({**cs_minh, "he": kn.get("he") or cs_minh.get("he", "")}, cs_dich_ht, ngau)
                    if st_goc == 0:
                        dong.append(f"Hiệp {hiep}: ngươi thi triển {kn['ten']}, địch né được")
                        return True
                    st = max(1, _lam_tron(st_goc * he_so)) + them_minh
                    them_minh = 0
                    hp_dich -= st
                    dong.append(f"Hiệp {hiep}: ngươi thi triển {kn['ten']}, {st} sát thương "
                                f"(địch còn {max(0, hp_dich)})")
                    return True

                da_dung_m = (thu_pt_m() or thu_vk_m()) if thu_pt_truoc_m else (thu_vk_m() or thu_pt_m())
                if not da_dung_m:
                    st_goc = _danh_mot_don(cs_minh, cs_dich_ht, ngau)
                    if st_goc == 0:
                        dong.append(f"Hiệp {hiep}: ngươi đánh hụt (địch né được)")
                    else:
                        st = st_goc + them_minh
                        them_minh = 0
                        hp_dich -= st
                        dong.append(f"Hiệp {hiep}: ngươi đánh trúng, {st} sát thương "
                                    f"(địch còn {max(0, hp_dich)})")
            else:
                pt_buff_dich = 0
                cs_minh_ht = (
                    {**cs_minh, "phong_thu": _lam_tron(cs_minh.get("phong_thu", 0) * (1 + pt_buff_minh / 100))}
                    if pt_buff_minh else cs_minh
                )
                thu_pt_truoc = (hiep % 2 == 0)

                def thu_vk() -> bool:
                    nonlocal hp_minh, them_dich, the_dich
                    if not vk_dich:
                        return False
                    ma = vk_dich[(hiep - 1) % len(vk_dich)]
                    kn = _ky_nang_theo_ma("vo_ky", ma)
                    if not kn:
                        return False
                    tl_val = kn.get("the_luc", 0)
                    ton = tl_val[0] if isinstance(tl_val, list) else (tl_val or 0)
                    if the_dich < ton:
                        return False
                    the_dich -= ton
                    st_val = kn.get("sat_thuong", 1)
                    he_so = st_val[0] if isinstance(st_val, list) else (st_val or 1)
                    st_goc = _danh_mot_don({**cs_dich, "he": kn.get("he") or cs_dich.get("he", "")}, cs_minh_ht, ngau)
                    if st_goc == 0:
                        dong.append(f"Hiệp {hiep}: địch thi triển {kn['ten']}, ngươi né được")
                        return True
                    st = max(1, _lam_tron(st_goc * he_so)) + them_dich
                    them_dich = 0
                    hp_minh -= st
                    dong.append(f"Hiệp {hiep}: địch thi triển {kn['ten']}, {st} sát thương "
                                f"(ngươi còn {max(0, hp_minh)})")
                    return True

                def thu_pt() -> bool:
                    nonlocal hp_minh, hp_dich, them_dich, linh_dich, pt_buff_dich
                    if not pt_dich:
                        return False
                    ma = pt_dich[(hiep - 1) % len(pt_dich)]
                    kn = _ky_nang_theo_ma("phap_thuat", ma)
                    if not kn:
                        return False
                    ll_val = kn.get("linh_luc", 0)
                    ton = ll_val[0] if isinstance(ll_val, list) else (ll_val or 0)
                    if linh_dich < ton:
                        return False
                    linh_dich -= ton
                    if kn.get("hoi_mau_pct"):
                        hm = kn["hoi_mau_pct"]
                        pct = hm[0] if isinstance(hm, list) else hm
                        hoi = max(1, _lam_tron(max_dich * pct / 100))
                        hp_dich = min(max_dich, hp_dich + hoi)
                        dong.append(f"Hiệp {hiep}: địch thi triển {kn['ten']}, hồi {hoi} sinh lực "
                                    f"(địch còn {hp_dich})")
                        return True
                    if kn.get("phong_thu_pct"):
                        ptp = kn["phong_thu_pct"]
                        pct = ptp[0] if isinstance(ptp, list) else ptp
                        pt_buff_dich = pct
                        dong.append(f"Hiệp {hiep}: địch thi triển {kn['ten']}, tăng {pct}% phòng thủ")
                        return True
                    st_val = kn.get("sat_thuong", 1)
                    he_so = st_val[0] if isinstance(st_val, list) else (st_val or 1)
                    st_goc = _danh_mot_don({**cs_dich, "he": kn.get("he") or cs_dich.get("he", "")}, cs_minh_ht, ngau)
                    if st_goc == 0:
                        dong.append(f"Hiệp {hiep}: địch thi triển {kn['ten']}, ngươi né được")
                        return True
                    st = max(1, _lam_tron(st_goc * he_so)) + them_dich
                    them_dich = 0
                    hp_minh -= st
                    dong.append(f"Hiệp {hiep}: địch thi triển {kn['ten']}, {st} sát thương "
                                f"(ngươi còn {max(0, hp_minh)})")
                    return True

                da_dung_kn = (thu_pt() or thu_vk()) if thu_pt_truoc else (thu_vk() or thu_pt())
                if not da_dung_kn:
                    st_goc = _danh_mot_don(cs_dich, cs_minh_ht, ngau)
                    if st_goc == 0:
                        dong.append(f"Hiệp {hiep}: địch đánh hụt (ngươi né được)")
                    else:
                        st = st_goc + them_dich
                        them_dich = 0
                        hp_minh -= st
                        dong.append(f"Hiệp {hiep}: địch đánh trúng, {st} sát thương "
                                    f"(ngươi còn {max(0, hp_minh)})")
    if hp_dich <= 0:
        thang = True
    elif hp_minh <= 0:
        thang = False
    else:
        thang = (hp_minh / max_minh) > (hp_dich / max_dich)
    return {"thang": thang, "dong": dong, "hiep": hiep,
            "hp_minh": max(0, hp_minh), "hp_dich": max(0, hp_dich)}


def _ngau_mo_phong(hat: int):
    """Bộ ngẫu nhiên RIÊNG cho mô phỏng ước lượng.

    Không dùng `_tl_ngau` vì mỗi lần gọi sẽ đẩy bộ đếm của ván chơi thật — chạy
    thử 200 trận để hiện tỉ lệ thắng mà lại làm lệch dãy số thật là sai. Hạt
    giống cố định để bản Python và bản JS ra cùng kết quả.
    """
    trang_thai = {"hat": hat & 0xFFFFFFFF, "buoc": 0}

    def ngau() -> float:
        trang_thai["buoc"] += 1
        return _ngau_nhien(trang_thai["hat"], trang_thai["buoc"])

    return ngau


def _cs_hieu_dung(state: dict) -> dict:
    """Chỉ số chiến đấu thật: chỉ số gốc + pháp bảo đang mặc."""
    cs = dict(state["chi_so"])
    cs = {k: (dict(v) if isinstance(v, dict) else v) for k, v in cs.items()}
    cs["linh_can"] = _dam_bao_linh_can(state)
    bp = state.get("trang_bi") or {}
    ma = bp.get("phap_bao")
    pb = next((x for x in TL_PHAP_BAO if x["ma"] == ma), None)
    if pb:
        # Chỉ số phụ thuộc phẩm chất: cùng cây đao, hạ phẩm yếu hơn cực phẩm.
        pb = _chi_so_vat(pb["ten"], bp.get("pham_chat"))
    if pb:
        cs["tan_cong"] = cs.get("tan_cong", 0) + pb.get("tan_cong", 0)
        cs["phong_thu"] = cs.get("phong_thu", 0) + pb.get("phong_thu", 0)
        cs["bao_kich"] = cs.get("bao_kich", 0) + pb.get("bao_kich", 0)
        cs["chi_mang"] = cs.get("chi_mang", 0) + pb.get("chi_mang", 0)
        cs["xuyen_giap"] = cs.get("xuyen_giap", 0) + pb.get("xuyen_giap", 0)
        cs["toc_do"] = cs.get("toc_do", 0) + pb.get("toc_do", 0)
        if pb.get("he"):
            cs["he"] = pb["he"]
    giap = next((x for x in TL_GIAP if x["ma"] == bp.get("giap")), None)
    if giap:
        giap = _chi_so_giap(giap["ten"], bp.get("giap_pham_chat"))
    if giap:
        cs["phong_thu"] = cs.get("phong_thu", 0) + giap.get("phong_thu", 0)
        cs["toc_do"] = cs.get("toc_do", 0) + giap.get("toc_do", 0)
        cs["sinh_luc"] = dict(cs["sinh_luc"])
        cs["sinh_luc"]["max"] += giap.get("sinh_luc", 0)
        cs["sinh_luc"]["hien"] = min(cs["sinh_luc"]["hien"] + giap.get("sinh_luc", 0),
                                     cs["sinh_luc"]["max"])
    cs["mau"] = cs["sinh_luc"]["max"] * TL_MAU_HE_SO
    cs["vo_ky"] = dict(state.get("vo_ky") or {})
    cs["phap_thuat"] = dict(state.get("phap_thuat") or {})
    return cs


def _cs_cua_thu(thu: dict) -> dict:
    """Chỉ số chiến đấu của quái — cùng khuôn với người chơi để so được.

    `mau` của quái là `sinh_luc` khai trong bảng, nhân cùng hệ số với người chơi
    để hai bên cùng thang đo.
    """
    bac = thu.get("bac", 1)
    mau = thu.get("sinh_luc", 20 + bac * 6) * TL_MAU_HE_SO
    return {
        "sinh_luc": {"hien": mau, "max": mau},
        "mau": mau,
        "tan_cong": thu.get("tan_cong", 2 + bac * 2),
        "phong_thu": thu.get("phong_thu", 1 + bac),
        "bao_kich": thu.get("bao_kich", 50),
        "chi_mang": thu.get("chi_mang", 1),
        "xuyen_giap": thu.get("xuyen_giap", 0),
        "toc_do": thu.get("toc_do", 8 + bac),
        "he": thu.get("he", ""),
        "bac": bac,
        "linh_luc": thu.get("linh_luc") or (8 + bac * 2),
        "the_luc": thu.get("the_luc") or (8 + bac * 2),
        "vo_ky": list(thu.get("vo_ky") or []),
        "phap_thuat": list(thu.get("phap_thuat") or []),
        "tan_cong_phep": thu.get("tan_cong_phep") or {},
        "khang_phep": thu.get("khang_phep") or {},
    }


def _ti_le_thang(state: dict, thu: dict, so_lan: int = 200) -> int:
    """Ước lượng tỉ lệ thắng bằng cách chạy thử `so_lan` trận.

    Trước đây là công thức một dòng. Nay trận đánh có bạo kích, khắc hệ, tốc độ,
    phòng thủ — không còn suy ra bằng một công thức được nữa.
    """
    cs_minh = _cs_hieu_dung(state)
    cs_dich = _cs_cua_thu(thu)
    hat = _hat_giong("tile|" + thu.get("ma", "") + "|" + state.get("canh_gioi", ""), 0)
    thang = 0
    for i in range(so_lan):
        ngau = _ngau_mo_phong(hat + i * 7919)
        if _mo_phong_tran(cs_minh, cs_dich, ngau)["thang"]:
            thang += 1
    return max(0, min(100, int(round(thang * 100 / so_lan))))

# ---------------------------------------------------------------- pháp bảo
#
# Pháp bảo là vũ khí: mặc vào thì cộng chỉ số. `he` là hệ nguyên tố của đòn đánh
# (9 hệ ở HE_NGUYEN_TO). Rơi từ quái và bán ở chợ.
# Phẩm chất: cùng một món, phẩm càng cao thì chỉ số càng mạnh. `he_so` nhân vào
# chỉ số gốc của bảng, `ti_le` là trọng số khi rơi đồ / bày bán.
TL_PHAM_CHAT = [
    {"ma": "ha", "ten": "Hạ phẩm", "he_so": 0.6, "ti_le": 50},
    {"ma": "trung", "ten": "Trung phẩm", "he_so": 1.0, "ti_le": 30},
    {"ma": "thuong", "ten": "Thượng phẩm", "he_so": 1.4, "ti_le": 15},
    {"ma": "cuc", "ten": "Cực phẩm", "he_so": 1.9, "ti_le": 5},
]
TL_PHAM_CHAT_MAC = "trung"


def _pc(ma: str | None) -> dict:
    return next((x for x in TL_PHAM_CHAT if x["ma"] == ma), None) or \
        next(x for x in TL_PHAM_CHAT if x["ma"] == TL_PHAM_CHAT_MAC)


def _pc_ten(ma: str | None) -> str:
    return _pc(ma)["ten"]


def _pc_mua(ma: str | None, cho_phep: tuple) -> str:
    """Phẩm để mua: phẩm người chơi ghi, hoặc phẩm RẺ NHẤT chợ đang bày.

    Không ghi phẩm mà mặc định "trung" thì ở chương 2 (chỉ bán hạ phẩm) người
    chơi bấm mua món đang thấy trên kệ lại bị báo "chợ không bán phẩm đó".
    """
    if ma:
        return _pc(ma)["ma"]
    return cho_phep[0] if cho_phep else TL_PHAM_CHAT_MAC


def _chi_so_vat(ten: str, pham_chat: str | None) -> dict | None:
    """Chỉ số THẬT của một món pháp bảo theo phẩm chất (bảng gốc × hệ số)."""
    pb = next((x for x in TL_PHAP_BAO if x["ten"] == ten), None)
    if pb is None:
        return None
    ra = _nhan_chi_so(pb, pham_chat, _CS_PHAP_BAO)
    ra["pham_chat"] = _pc(pham_chat)["ma"]
    ra["pham_chat_ten"] = _pc_ten(pham_chat)
    return ra


# Giáp dùng hệ số phẩm RIÊNG, thấp hơn vũ khí. Lý do là cân bằng: nếu giáp
# cũng nhân 0,6 / 1,4 / 1,9 như vũ khí thì hạ phẩm quá yếu, người chơi tầng 6
# cầm một món hạ phẩm không thể thắng tà tu tầng 8. Hệ số này cho hạ phẩm vẫn
# đủ dùng, còn thượng phẩm mạnh hơn rõ nhưng không lấn át vũ khí.
_HS_GIAP = {
    "ha": {"sinh_luc": 1.0, "phong_thu": 1.0},
    "trung": {"sinh_luc": 18 / 14, "phong_thu": 4 / 3},
    "thuong": {"sinh_luc": 22 / 14, "phong_thu": 5 / 3},
    "cuc": {"sinh_luc": 28 / 14, "phong_thu": 6 / 3},
}


def _chi_so_giap(ten: str, pham_chat: str | None) -> dict | None:
    g = next((x for x in TL_GIAP if x["ten"] == ten), None)
    if g is None:
        return None
    hs = _HS_GIAP.get(_pc(pham_chat)["ma"], _HS_GIAP["ha"])
    ra = dict(g)
    for k in ("sinh_luc", "phong_thu", "toc_do"):
        if g.get(k):
            ra[k] = max(1, _lam_tron(g[k] * hs.get(k, 1.0)))
    ra["pham_chat"] = _pc(pham_chat)["ma"]
    ra["pham_chat_ten"] = _pc_ten(pham_chat)
    return ra


# Tỉ lệ RƠI ĐỒ khi thắng, theo hạng thú. Trước đây yêu vương luôn rơi đúng một
# món, nên farm 2 con ra 2 cái y hệt — người chơi báo đúng. Nay đồ rơi là chuyện
# may rủi: giết 10 con yêu vương mới chắc được vài món.
#   `chi_so` là món có chỉ số tốt hơn hàng chợ cùng phẩm (rơi được cả bậc cao hơn
#   trần chợ một bậc, nhờ may mắn chứ không phải cày bạc).
TL_TI_LE_ROI = {
    "thuong": {"do": 0.8, "chi_so": 0},
    "tinh_anh": {"do": 2.5, "chi_so": 0},
    "yeu_vuong": {"do": 9, "chi_so": 0},
}
# Phẩm chất đồ rơi theo hạng thú (tổng 100 mỗi hạng). Thường chỉ ra hạ phẩm;
# cực phẩm gần như chỉ có ở yêu vương (9% × 8% ≈ 0,7% mỗi trận).
TL_PHAM_ROI_THEO_HANG = {
    "thuong": [{"ma": "ha", "ti_le": 100}],
    "tinh_anh": [{"ma": "ha", "ti_le": 52}, {"ma": "trung", "ti_le": 40},
                 {"ma": "thuong", "ti_le": 8}],
    "yeu_vuong": [{"ma": "ha", "ti_le": 25}, {"ma": "trung", "ti_le": 40},
                  {"ma": "thuong", "ti_le": 27}, {"ma": "cuc", "ti_le": 8}],
}

# Phẩm chất đồ rơi — KHÁC hẳn tỉ lệ hàng chợ. Chợ là tiền đổi lấy đồ chắc chắn,
# còn rơi là may mắn, nên phẩm tốt phải hiếm hơn nhiều. Bậc thú càng cao càng
# đẩy về phía phẩm tốt (xem `_pc_theo_hat` với `cong_bac`).
TL_TI_LE_PHAM_ROI = TL_PHAM_ROI_THEO_HANG["thuong"]


def _pc_theo_hat(hat: int, cong_bac: int = 0, hang: str | None = None) -> str:
    """Chọn phẩm chất theo hạt giống — tất định, bản JS phải ra cùng kết quả."""
    ds = TL_PHAM_ROI_THEO_HANG.get(hang or "thuong", TL_PHAM_ROI_THEO_HANG["thuong"])
    r = _ngau_nhien(hat, 4242) * 100 + cong_bac * 2
    cong = 0
    for x in ds:
        cong += x["ti_le"]
        if r < cong:
            return x["ma"]
    return ds[-1]["ma"]


def _chon_theo_ti_le(ds: list[dict], r: float) -> dict:
    """Chọn một phần tử theo trọng số `ti_le` (phần trăm). `r` trong [0, 100)."""
    cong = 0
    for x in ds:
        cong += x["ti_le"]
        if r < cong:
            return x
    return ds[-1]


def _gia_theo_pham(gia_goc: int, pham_chat: str | None) -> int:
    return max(1, _lam_tron(gia_goc * _pc(pham_chat)["he_so"]))


def _gia_ban(gia_goc: float, pham_chat: str | None) -> float:
    """Giá bán lại: nhân hệ số phẩm; nguyên liệu (giá gốc < 1) giữ số lẻ."""
    v = float(gia_goc) * _pc(pham_chat)["he_so"]
    if v < 1:
        return v
    return max(1, _lam_tron(v))


# Chỉ số nào được nhân theo phẩm chất, tuỳ loại vật phẩm. Pháp bảo dùng chỉ số
# chiến đấu; đan và phù lục dùng hiệu ứng tiêu hao.
_CS_PHAP_BAO = ("tan_cong", "phong_thu", "bao_kich", "chi_mang", "xuyen_giap", "toc_do")
_CS_TIEU_HAO = ("tu_vi", "sinh_luc", "sat_thuong")


def _lam_tron(x: float) -> int:
    """Làm tròn .5 LÊN, khớp `Math.round` của JS.

    `round()` của Python làm tròn chẵn (28.5 → 28) còn JS lên (28.5 → 29), nên
    cùng một món lại ra hai chỉ số khác nhau ở hai bản engine.
    """
    return int(x + 0.5)


def _ten_he(ma: str | None) -> str:
    return TL_NHAN_HE.get(ma or "", ma or "")


def _nhan_chi_so(goc: dict, pham_chat: str | None, ds_khoa: tuple) -> dict:
    """Nhân chỉ số gốc theo hệ số phẩm. Dùng chung cho pháp bảo, đan và phù lục."""
    hs = _pc(pham_chat)["he_so"]
    ra = dict(goc)
    idx = next((i for i, x in enumerate(TL_PHAM_CHAT) if x["ma"] == _pc(pham_chat)["ma"]), 0)
    for k in ds_khoa:
        if k == "tu_vi" and goc.get("tu_vi_pham"):
            ds = goc["tu_vi_pham"]
            ra["tu_vi"] = ds[max(0, min(len(ds) - 1, idx))]
            continue
        if goc.get(k):
            ra[k] = max(1, _lam_tron(goc[k] * hs))
    return ra


def _dan_theo_ten_va_pham(ten: str, pham_chat: str | None) -> dict | None:
    """Công thức đan kèm hiệu ứng đã nhân theo phẩm chất."""
    ct = next((c for c in TL_CONG_THUC if c["ten"] == ten), None)
    if ct is None:
        return None
    ra = _nhan_chi_so(ct, pham_chat, _CS_TIEU_HAO)
    ra["pham_chat"] = _pc(pham_chat)["ma"]
    ra["pham_chat_ten"] = _pc_ten(pham_chat)
    return ra


def _phu_theo_ten_va_pham(ten: str, pham_chat: str | None) -> dict | None:
    """Phù lục kèm sát thương đã nhân theo phẩm chất."""
    phu = next((x for x in TL_PHU_LUC if x["ten"] == ten), None)
    if phu is None:
        return None
    ra = _nhan_chi_so(phu, pham_chat, _CS_TIEU_HAO)
    ra["pham_chat"] = _pc(pham_chat)["ma"]
    ra["pham_chat_ten"] = _pc_ten(pham_chat)
    return ra


# Bậc vũ khí — TÊN ĐI THEO CẢNH GIỚI NGƯỜI DÙNG, không phải theo độ mạnh:
# đồ cho người Luyện Khí gọi là PHÁP KHÍ (dù tầng 1 hay tầng 13), đồ cho người
# Trúc Cơ gọi là LINH KHÍ, đồ cho Kết Đan gọi là PHÁP BẢO. Luyện Khí không dùng
# được linh khí — đó là luật của `canh_gioi_can` bên dưới, không phụ thuộc bảng này.
TL_BAC_VU_KHI = {1: "Pháp khí", 2: "Pháp khí", 3: "Linh khí", 4: "Pháp bảo"}

# Chương -> bậc vũ khí cao nhất được phép BÁN Ở CHỢ và RƠI TỪ YÊU THÚ.
# Trần này KHÔNG thay cho luật cảnh giới: món còn phải qua `_hop_canh_gioi`.
TL_TRAN_VU_KHI = {1: 1, 2: 2, 3: 3, 4: 4, 5: 4}

TL_PHAP_BAO = [
    # --- Pháp khí (bậc 1): Luyện Khí tầng nào cũng dùng được ---
    {"ma": "thanh_moc_kiet", "ten": "Thanh Mộc Kiếm", "he": "moc", "gia": 8,
     "cap": 1, "canh_gioi_can": "Luyện Khí", "tan_cong": 3, "bao_kich": 30,
     "mo_ta": "Kiếm gỗ tẩm linh khí — món đầu tay của kẻ mới nhập đạo."},
    {"ma": "huyen_thiet_dao", "ten": "Huyền Thiết Đao", "he": "kim", "gia": 12,
     "cap": 1, "canh_gioi_can": "Luyện Khí", "tan_cong": 5, "xuyen_giap": 15,
     "mo_ta": "Đao sắt đen của thợ rèn làng, xuyên giáp 15%."},
    {"ma": "thach_giap_thuong", "ten": "Thạch Giáp Thuẫn", "he": "tho", "gia": 10,
     "cap": 1, "canh_gioi_can": "Luyện Khí", "tan_cong": 1, "phong_thu": 6, "toc_do": -2,
     "mo_ta": "Thuẫn đá thô, phòng thủ cao nhưng chậm."},
    # --- Pháp khí (bậc 2): vẫn là đồ Luyện Khí, mạnh hơn bậc 1 ---
    {"ma": "hoa_van_phu", "ten": "Hỏa Vân Chủy", "he": "hoa", "gia": 20,
     "cap": 2, "canh_gioi_can": "Luyện Khí", "tan_cong": 4, "chi_mang": 4,
     "bao_kich": 40, "mo_ta": "Chủy lửa, bạo kích mạnh."},
    {"ma": "huyen_thuy_cham", "ten": "Huyền Thủy Châm", "he": "thuy", "gia": 22,
     "cap": 2, "canh_gioi_can": "Luyện Khí", "tan_cong": 6, "toc_do": 9,
     "mo_ta": "Châm nước, đánh trước."},
    {"ma": "loi_dinh_chuy", "ten": "Lôi Đình Chùy", "he": "loi", "gia": 30,
     "cap": 2, "canh_gioi_can": "Luyện Khí", "tan_cong": 7, "xuyen_giap": 25,
     "mo_ta": "Chùy sấm, xuyên kháng hệ phụ."},
    # Vũ khí nặng của phường thị chương 2. Tấn công cao, đổi lại không có
    # bạo kích/tốc độ — đây là món để người chơi đủ sức đối đầu tà tu tầng 8.
    {"ma": "pha_giap_dao", "ten": "Phá Giáp Đao", "he": "kim", "gia": 40,
     "cap": 2, "canh_gioi_can": "Luyện Khí", "tan_cong": 22, "xuyen_giap": 25, "toc_do": -3,
     "mo_ta": "Đao nặng chuyên bổ giáp, lực chém lớn nhưng chậm."},
    {"ma": "phong_van_dai", "ten": "Phong Vân Đái", "he": "phong", "gia": 24,
     "cap": 2, "canh_gioi_can": "Luyện Khí", "tan_cong": 3, "toc_do": 10,
     "bao_kich": 50, "mo_ta": "Đai gió, nhanh và hiểm."},
    {"ma": "bang_tam_cham", "ten": "Băng Tâm Châm", "he": "bang", "gia": 26,
     "cap": 2, "canh_gioi_can": "Luyện Khí", "tan_cong": 8, "chi_mang": 5, "bao_kich": 30,
     "mo_ta": "Châm băng, xuyên kháng."},
    {"ma": "doc_long_chu", "ten": "Độc Long Châu", "he": "doc", "gia": 28,
     "cap": 2, "canh_gioi_can": "Luyện Khí", "tan_cong": 6, "bao_kich": 35,
     "mo_ta": "Châu độc, sát thương cao."},

    # --- Linh khí (bậc 3): đồ của TRÚC CƠ. Người Luyện Khí không dùng được. ---
    # Có sẵn để luật cảnh giới có cái chứng minh: chương 2 (trần Luyện Khí) không
    # bao giờ bày mấy món này, vì `canh_gioi_can` vượt trần chương.
    {"ma": "tu_dien_dao", "ten": "Tử Điện Đao", "he": "loi", "gia": 60,
     "cap": 3, "canh_gioi_can": "Trúc Cơ", "tan_cong": 26, "xuyen_giap": 35,
     "mo_ta": "Đao tím quấn điện — linh khí của Trúc Cơ kỳ."},
    {"ma": "huyen_bang_kiem", "ten": "Huyền Băng Kiếm", "he": "bang", "gia": 64,
     "cap": 3, "canh_gioi_can": "Trúc Cơ", "tan_cong": 18, "chi_mang": 6,
     "bao_kich": 60, "mo_ta": "Kiếm băng ngàn năm, chí mạng cao."},
    {"ma": "thanh_lien_an", "ten": "Thanh Liên Ấn", "he": "moc", "gia": 58,
     "cap": 3, "canh_gioi_can": "Trúc Cơ", "tan_cong": 14, "phong_thu": 14,
     "mo_ta": "Ấn sen xanh, công thủ đều."},

    # --- Pháp bảo (bậc 4): đồ của KẾT ĐAN ---
    {"ma": "kim_dan_chung", "ten": "Kim Đan Chung", "he": "kim", "gia": 130,
     "cap": 4, "canh_gioi_can": "Kết Đan", "tan_cong": 20, "phong_thu": 14,
     "xuyen_giap": 40, "mo_ta": "Chuông vàng của Kết Đan lão tổ."},
]

# Giáp — ô trang bị thứ hai. Giáp cộng máu và phòng thủ, không cộng tấn công.
# Chỉ số gốc lấy theo phẩm bằng `_HS_GIAP` riêng (xem lý do ở hàm đó).
TL_GIAP = [
    {"ma": "giap_da_thu", "ten": "Giáp da thú", "gia": 10,
     "canh_gioi_can": "Luyện Khí", "sinh_luc": 14, "phong_thu": 3,
     "mo_ta": "Giáp da thú săn được, dày và bền — cộng máu, cộng phòng thủ."},
]

# Phù lục dùng được trong một trận, tiêu hao. `sat_thuong` cộng thẳng vào đòn
# đánh, `he` là hệ để tính khắc chế.
TL_PHU_LUC = [
    {"ma": "bao_viem_phu", "ten": "Bạo Viêm Phù", "canh_gioi_can": "Luyện Khí", "he": "hoa", "sat_thuong": 14, "gia": 12,
     "mo_ta": "Ném ra một luồng lửa: +14 sát thương hệ hỏa trong trận."},
    {"ma": "loi_hoa_phu", "ten": "Lôi Hỏa Phù", "canh_gioi_can": "Luyện Khí", "he": "loi", "sat_thuong": 18, "gia": 16,
     "mo_ta": "Sấm lửa: +18 sát thương, xuyên kháng."},
    {"ma": "kim_quang_phu", "ten": "Kim Quang Phù", "canh_gioi_can": "Luyện Khí", "he": "kim", "sat_thuong": 12, "gia": 10,
     "mo_ta": "Ánh kim: +12 sát thương hệ kim."},
]

# Vật phẩm TRUYỆN tặng: chợ không bán, không nằm trong TL_CONG_THUC / TL_CHO_HANG,
# nên trước đây rơi vào túi là nằm chết — mô tả ghi "dùng được" mà bấm không được.
# Bảng này khai tác dụng thật cho chúng. Truyện tặng bằng tên (`them_vat`), không
# kèm phẩm chất, nên `pham_chat` luôn là None.
TL_VAT_DUNG = [
    {"ten": "Gói thuốc phòng thân", "sinh_luc": 18,
     "mo_ta": "Gói thuốc bắc Mạc Đại Phu đưa. Hồi 18 sinh lực."},
    # Phù nhặt được trong truyện không ghi hệ — khai hệ hỏa cho khớp chuyện
    # "một luồng nóng quất ngang vai".
    {"ten": "Phù lục chưa dùng", "he": "hoa", "sat_thuong": 14,
     "mo_ta": "Tấm phù đoạt được từ kẻ định giết mình. +14 sát thương một trận."},
    {"ten": "Tráo phù chưa dùng", "he": "hoa", "sat_thuong": 14,
     "mo_ta": "Tấm phù đoạt được trong lúc hỗn chiến. +14 sát thương một trận."},
]

# Vật phẩm CỐT TRUYỆN: không bán, không tiêu hao, không phải nguyên liệu. Mô tả
# trong truyện đã nói rõ công dụng dài hạn; hiện "nguyên liệu — bán lấy bạc" là
# sai, và giá còn là None nên bán cũng không được. Chỉ khai để hiện đúng nghĩa.
TL_VAT_COT_TRUYEN = [
    {"ten": "Hồng Trần Kiếm Hạp",
     "cong_dung": "Cặp kiếm dài–ngắn trong hộp gỗ đen, chứa kiếm linh ngàn năm. "
                  "Kiếm linh theo ngươi từ chương 1; hộp chỉ để chứa, không dùng một lần."},
    {"ten": "Ngọc cốt bí ẩn",
     "cong_dung": "Khối ngọc lạnh buốt, phong ấn một phân thân nữ tu Hợp Hoan Tông. "
                  "Là chỗ Tuyết Cơ trú trong những đêm đầu — không bán, không tiêu được."},
    {"ten": "Thăng Tiên Lệnh",
     "cong_dung": "Lệnh bài cho phép bái nhập thẳng một trong Thất Đại Môn Phái, "
                  "không khảo hạch, không xét linh căn. Cả Thái Nam Cốc chỉ có một tấm, trong túi Kim Quang Thượng Nhân."},
    {"ten": "Hồng Đức Nguyên Bảo",
     "cong_dung": "Tiền tệ đặc biệt của Khoái Lạc Oa. Công dụng chi tiết sẽ nối sau "
                  "khi thiết kế xong ba khu vực Thanh Âm quán, Đổ phường và Di Hồng Viện."},
]

# Media của Khoái Lạc Oa — một nguồn cho cả Python, JS và Xưởng video.
# Đường dẫn tính từ `docs/` (trang game dùng `../` + đường dẫn này).
KLO_NPC = [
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
TAQ_MON = [
    {
        "id": "tra_sen",
        "icon": "🍵",
        "name": "Trà Sen Tây Hồ",
        "price": 2,
        "special": False,
        "dacBiet": False,
        "maxClips": 5,
        "img": "../assets/klo/klo_npc_taq_mon_01.png",
        "desc": "Ướp hương sen sớm trong sương, uống một ngụm thanh mát tận tâm can ạ."
    },
    {
        "id": "banh_dau",
        "icon": "🥮",
        "name": "Bánh Đậu Xanh",
        "price": 3,
        "special": False,
        "dacBiet": False,
        "maxClips": 10,
        "img": "../assets/klo/klo_npc_taq_mon_02.png",
        "desc": "Nhuyễn mịn tan ngay đầu lưỡi, dùng cùng trà sen nóng thì đúng bài."
    },
    {
        "id": "che_hat_sen",
        "icon": "🥣",
        "name": "Chè Hạt Sen Long Nhãn",
        "price": 4,
        "special": False,
        "dacBiet": False,
        "maxClips": 15,
        "img": "../assets/klo/klo_npc_taq_mon_03.png",
        "desc": "Hạt sen bùi gói trong cùi nhãn ngọt thanh, mát lòng cả đêm khuya."
    },
    {
        "id": "ruou_nep_cam",
        "icon": "🍶",
        "name": "Rượu Nếp Cẩm",
        "price": 5,
        "special": False,
        "dacBiet": False,
        "maxClips": 20,
        "img": "../assets/klo/klo_npc_taq_mon_04.png",
        "desc": "Men nếp cẩm tím ủ chum đất, vị ngọt dịu mà hậu ấm nồng rất đưa chuyện."
    },
    {
        "id": "goi_ngo_sen",
        "icon": "🥗",
        "name": "Gỏi Ngó Sen Tôm Thịt",
        "price": 20,
        "special": True,
        "dacBiet": True,
        "maxClips": 30,
        "img": "../assets/klo/klo_npc_taq_mon_05.png",
        "desc": "Ngó sen giòn sần sật, tôm thịt ngọt tự nhiên kèm chút rau thơm cay nhẹ."
    },
    {
        "id": "pho_ga",
        "icon": "🍜",
        "name": "Phở Gà Đêm Sương",
        "price": 25,
        "special": True,
        "dacBiet": True,
        "maxClips": 40,
        "img": "../assets/klo/klo_npc_taq_mon_06.png",
        "desc": "Nước dùng trong ngọt mùi quế hồi, nóng hổi sưởi ấm ngay giữa đêm lạnh."
    },
    {
        "id": "ruou_bau_da",
        "icon": "🏺",
        "name": "Rượu Bầu Đá Cửu Chưng",
        "price": 30,
        "special": True,
        "dacBiet": True,
        "maxClips": 50,
        "img": "../assets/klo/klo_npc_taq_mon_07.png",
        "desc": "Rượu đất võ trong vắt như nước suối, nồng đượm lắm — công tử uống từ từ nhé."
    },
    {
        "id": "nem_cong",
        "icon": "🍗",
        "name": "Nem Công Chả Phượng",
        "price": 35,
        "special": True,
        "dacBiet": True,
        "maxClips": 0,
        "img": "../assets/klo/klo_npc_taq_mon_08.png",
        "desc": "Món quý của yến tiệc đêm nay, bày biện cầu kỳ — đặc sản đắt khách nhất quán."
    }
]
KLO_BAC_THIEN_CAM = [
    {"ma": "khach_la", "ten": "Khách lạ", "tu": 0, "den": 24},
    {"ma": "quen_mat", "ten": "Quen mặt", "tu": 25, "den": 49},
    {"ma": "tri_ky", "ten": "Tri kỷ", "tu": 50, "den": 79},
    {"ma": "hong_nhan", "ten": "Hồng nhan", "tu": 80, "den": 100},
]

KLO_HANH_DONG = [
    {"ma": "doi_am", "ten": "Đối ẩm", "diem": 6, "gia_hdb": 0,
     "mo_ta": "Một chén trà nóng, vài câu chuyện không vội."},
    {"ma": "tram_ngoc", "ten": "Trâm ngọc", "diem": 14, "gia_hdb": 0,
     "mo_ta": "Cài lên tóc nàng một cành ngọc nhỏ."},
    {"ma": "dai_lua", "ten": "Dải lụa gấm", "diem": 24, "gia_hdb": 0,
     "mo_ta": "Một dải gấm thêu hoa, màu đã chọn theo ý nàng."},
    {"ma": "dem_rieng", "ten": "Đêm riêng", "diem": 25, "gia_hdb": 1,
     "mo_ta": "Một đêm chỉ có hai người — màn khép, ánh nến mờ."},
]

def klo_npc(ma: str) -> dict | None:
    return next((n for n in KLO_NPC if n["ma"] == ma), None)


def klo_hanh_dong(ma: str) -> dict | None:
    return next((h for h in KLO_HANH_DONG if h["ma"] == ma), None)


def klo_moi() -> dict:
    return {"thien_cam": {n["ma"]: int(n["diem_dau"]) for n in KLO_NPC}, "da_gap": []}


def klo_dam_bao(state: dict) -> dict:
    """Chuẩn hoá sổ thiện cảm; bản lưu cũ thiếu khu này vẫn mở được."""
    kl = state.get("khoai_lac")
    if not isinstance(kl, dict):
        kl = {}
        state["khoai_lac"] = kl
    tc = kl.get("thien_cam")
    if not isinstance(tc, dict):
        tc = {}
        kl["thien_cam"] = tc
    for n in KLO_NPC:
        try:
            v = int(tc.get(n["ma"], n["diem_dau"]))
        except (TypeError, ValueError):
            v = int(n["diem_dau"])
        tc[n["ma"]] = max(0, min(100, v))
    hop_le = {n["ma"] for n in KLO_NPC}
    for ma in list(tc):
        if ma not in hop_le:
            del tc[ma]
    if not isinstance(kl.get("da_gap"), list):
        kl["da_gap"] = []
    return kl


def klo_thien_cam(state: dict, ma: str) -> int:
    return int(klo_dam_bao(state)["thien_cam"].get(ma, 0))


def klo_bac(diem: int) -> dict:
    d = max(0, min(100, int(diem or 0)))
    for b in KLO_BAC_THIEN_CAM:
        if b["tu"] <= d <= b["den"]:
            return dict(b)
    return dict(KLO_BAC_THIEN_CAM[-1])


def _klo_hdb(state: dict) -> int:
    return sum(int(v.get("so") or 0) for v in state.get("tui_do") or []
               if v.get("ten") == "Hồng Đức Nguyên Bảo")


def _klo_tru_hdb(state: dict, so: int = 1) -> bool:
    con = so
    for v in state.get("tui_do") or []:
        if con <= 0:
            break
        if v.get("ten") != "Hồng Đức Nguyên Bảo":
            continue
        co = int(v.get("so") or 0)
        lay = min(co, con)
        v["so"] = co - lay
        con -= lay
    if con > 0:
        return False
    state["tui_do"] = [v for v in state.get("tui_do") or [] if int(v.get("so") or 0) > 0]
    return True


def klo_tang(state: dict, ma: str, hanh_dong: str) -> dict:
    """Tăng thiện cảm; đêm riêng trừ 1 Hồng Đức Nguyên Bảo. Không đụng tu vi/cốt truyện."""
    n = klo_npc(ma)
    if n is None:
        return {"ok": False, "loi": "Giai nhân không có trong Di Hồng Viện"}
    h = klo_hanh_dong(hanh_dong)
    if h is None:
        return {"ok": False, "loi": "Hành động không có trong Di Hồng Viện"}
    kl = klo_dam_bao(state)
    cu = int(kl["thien_cam"].get(ma, n["diem_dau"]))
    if cu >= 100:
        return {"ok": False, "loi": f"{n['ten']} đã đạt Hồng nhan 100/100"}
    if h.get("gia_hdb") and not _klo_tru_hdb(state, int(h["gia_hdb"])):
        return {"ok": False, "loi": f"Cần {h['gia_hdb']} Hồng Đức Nguyên Bảo"}
    moi = min(100, cu + int(h["diem"]))
    kl["thien_cam"][ma] = moi
    if ma not in kl["da_gap"]:
        kl["da_gap"].append(ma)
    return {"ok": True, "npc": dict(n), "hanh_dong": dict(h), "truoc": cu,
            "diem": moi, "them": moi - cu, "bac": klo_bac(moi), "hdb_con": _klo_hdb(state)}


KLO_MEDIA = [
    {
        "ma": "thanh_am_quan",
        "ten": "Thanh Âm quán",
        "icon": "🫖",
        "mo_ta": "Tiệc trà, tiếng đàn và những câu chuyện chỉ nói khi đêm đã khuya.",
        "anh_nen": "assets/klo/klo_bg_thanh_am_quan.jpg",
        "video": "assets/klo/klo_vid_thanh_am_quan",
    },
    {
        "ma": "do_phuong",
        "ten": "Đổ phường",
        "icon": "🎲",
        "mo_ta": "Nơi bạn làm chủ cuộc chơi — đỏ đen, cược và vận may.",
        "anh_nen": "assets/klo/klo_bg_do_phuong.jpg",
        "video": "assets/klo/klo_vid_do_phuong",
    },
    {
        "ma": "di_hong_vien",
        "ten": "Di Hồng Viện",
        "icon": "👩🏻‍❤️‍💋‍👩🏼",
        "mo_ta": "Hành lang đèn lồng, 25 giai nhân và những bí mật riêng.",
        "anh_nen": "assets/klo/klo_bg_di_hong_vien.jpg",
        "video": "assets/klo/klo_vid_di_hong_vien",
        "npc": KLO_NPC,
    },
]

# Công thức luyện đan. `can` là nguyên liệu, `bac` là tiền, `ti_le` là % thành công.
TL_CONG_THUC = [
    {
        "ma": "tu_khi_dan", "ten": "Tụ Khí Đan", "ngay": 1, "bac": 2, "linh_thach": 4, "ti_le": 45,
        "canh_gioi_can": "Luyện Khí",
        "can": {"Nanh sói": 1, "Linh thảo": 2}, "tu_vi": 400, "gia": 12,
        "tu_vi_pham": [250, 400, 600, 850],
        "mo_ta": "Đan dược cơ bản, tụ khí vào đan điền.",
    },
    {
        "ma": "hoi_luc_dan", "ten": "Hồi Lực Đan", "ngay": 1, "bac": 3, "linh_thach": 6, "ti_le": 40,
        "canh_gioi_can": "Luyện Khí",
        "can": {"Mật xà": 1, "Linh thảo": 1}, "sinh_luc": 12, "gia": 16,
        "mo_ta": "Hồi sinh lực, dùng được sau khi bị thương.",
    },
    # Đan của TRÚC CƠ — để luật cảnh giới có cái chứng minh ở chợ.
    {
        "ma": "truc_co_dan", "ten": "Trúc Cơ Đan", "ngay": 2, "bac": 6, "linh_thach": 38, "ti_le": 25,
        "canh_gioi_can": "Trúc Cơ",
        "can": {"Linh thảo": 4, "Mật xà": 2}, "tu_vi": 1500, "gia": 70,
        "mo_ta": "Đan nén đạo cơ, chỉ Trúc Cơ kỳ mới chịu nổi dược lực.",
    },
]

# Hàng PHÀM NHÂN — chợ chương 1-2 là chợ của Thất Huyền trấn, phần lớn phải là thứ
# người thường mua: lương thực, thuốc men, đồ rèn, vải vóc. Trước đây chợ chỉ có
# đúng hai món phàm nhân chen giữa bốn chục món tu tiên, nên người chơi mở chợ ra
# thấy toàn đan dược với linh khí.
#   `dung` là hiệu ứng khi ăn/uống.
TL_CHO_HANG = [
    # Nguyên liệu — để riêng khu, không tính là "đồ phàm nhân".
    {"ma": "linh_thao", "ten": "Linh thảo", "gia": 2, "so": 1, "loai_hang": "nguyen_lieu",
     "canh_gioi_can": "Phàm nhân",
     "mo_ta": "Nguyên liệu luyện đan."},
    # Bốn món phàm nhân duy nhất còn bán: đều dùng được, không phải đồ trang trí.
    {"ma": "banh_nuong", "ten": "Bánh nướng", "gia": 1, "so": 1, "loai_hang": "pham_nhan",
     "canh_gioi_can": "Phàm nhân",
     "dung": {"sinh_luc": 3},
     "mo_ta": "Bánh nướng của bà bán ven đường. Ăn hồi 3 sinh lực."},
    {"ma": "com_nam", "ten": "Cơm nắm", "gia": 2, "so": 1, "loai_hang": "pham_nhan",
     "canh_gioi_can": "Phàm nhân",
     "dung": {"sinh_luc": 5},
     "mo_ta": "Cơm nắm muối vừng, lương khô của phu núi. Ăn hồi 5 sinh lực."},
    {"ma": "thuoc_hoang", "ten": "Thuốc hoang", "gia": 4, "so": 1, "loai_hang": "pham_nhan",
     "canh_gioi_can": "Phàm nhân",
     "dung": {"sinh_luc": 9},
     "mo_ta": "Rễ cây giã nhuyễn của lão thầy lang trong trấn. Uống hồi 9 sinh lực."},
    {"ma": "ruou_gao", "ten": "Rượu gạo", "gia": 3, "so": 1, "loai_hang": "pham_nhan",
     "canh_gioi_can": "Phàm nhân",
     "dung": {"sinh_luc": 4, "than_niem": 1},
     "mo_ta": "Rượu nếp cái, uống cho ấm người. Hồi 4 sinh lực, +1 thần niệm."},
]

# Giá BÁN lại. Chợ mua của ngươi rẻ hơn giá bán ra, nên không lấy chợ làm máy in bạc.
# Đây là đường để nguyên liệu săn được biến thành bạc — trước đây săn xong chỉ có
# một đống nguyên liệu nằm chết trong túi vì chợ chỉ bán mà không thu.
# Bán lại chỉ còn 22,5% giá mua — mua đi bán lại là lỗ. Nguyên liệu bán theo lô:
# 10 món = 1 linh thạch (0,1/món).
TL_BAN_GIA = {"Nanh sói": 0.1, "Mật xà": 0.1, "Linh thảo": 0.1}
TL_BAN_HE_SO = 0.225
# Pháp bảo bán lại được ở nửa giá chợ bán ra. Trước đây chợ KHÔNG thu pháp bảo,
# nên yêu vương rơi đồ mà người chơi không xoay được thành bạc — đồ nằm chết.
for _pb in TL_PHAP_BAO:
    TL_BAN_GIA.setdefault(_pb["ten"], max(1, _lam_tron(_pb["gia"] * TL_BAN_HE_SO)))
# Phù lục cũng bán lại được. Trước đây chúng nằm trong bảng nhưng KHÔNG có cách
# nào kiếm ra: chợ không bán, quái không rơi, luyện đan không ra.
for _ph in TL_PHU_LUC:
    TL_BAN_GIA.setdefault(_ph["ten"], max(1, _lam_tron(_ph["gia"] * TL_BAN_HE_SO)))
for _g in TL_GIAP:
    TL_BAN_GIA.setdefault(_g["ten"], max(1, _lam_tron(_g["gia"] * TL_BAN_HE_SO)))
# Hàng phàm nhân mua ở chợ cũng phải bán lại được, nếu không thì mua nhầm là mất
# trắng — túi đầy gạo mà chợ không thu.
for _h in TL_CHO_HANG:
    TL_BAN_GIA.setdefault(_h["ten"], max(1, _h["gia"] // 2))


def _hat_giong(ten: str, ngay: int) -> int:
    """Băm FNV-1a 32 bit — bản JS phải cho đúng cùng một số."""
    h = 2166136261
    for b in (str(ten) + "|" + str(ngay)).encode("utf-8"):
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def _ngau_nhien(hat: int, buoc: int) -> float:
    """Số thực [0, 1) từ (hạt, bước). Bản JS dùng Math.imul, phải khớp tuyệt đối.

    Bản cũ là LCG thuần: `x = hat + buoc*2654435761` rồi nhân 1664525. Hai bước
    LIÊN TIẾP cho ra hai số gần như bằng nhau (đo được: số sau luôn nằm cùng nửa
    khoảng với số trước). Hậu quả: chọn món rơi rồi chọn phẩm thì phẩm bám theo
    món, và cả bảng 17 món chỉ rơi ra 6 món.

    Nay băm trộn kiểu murmur3 (`^= x >> 16`, nhân hằng số lẻ) để hai số liền nhau
    không còn dính nhau. Vẫn tất định theo (hạt, bước) nên test kiểm được.
    """
    x = (hat ^ (((buoc + 1) * 0x9E3779B1) & 0xFFFFFFFF)) & 0xFFFFFFFF
    x ^= x >> 16
    x = (x * 0x85EBCA6B) & 0xFFFFFFFF
    x ^= x >> 13
    x = (x * 0xC2B2AE35) & 0xFFFFFFFF
    x ^= x >> 16
    return x / 4294967296.0


def tl_moi() -> dict:
    return {"ngay_con": 0, "ngay_da_dung": 0, "nhat_ky": []}


# ------------------------------------------------------------ tuổi / thọ nguyên
# Thọ nguyên theo cảnh giới: đột phá là tăng thọ, đúng kiểu tu tiên. Mốc của
# truyện nên chỉ nâng, không bao giờ hạ.
THO_NGUYEN_THEO_CANH_GIOI = {
    "Phàm nhân": 80,
    "Luyện Khí": THO_NGUYEN_LUYEN_KHI,
    "Trúc Cơ": 250,
    "Kết Đan": 500,
    "Nguyên Anh": 1000,
    "Hóa Thần": 2000,
}


def _tho_nguyen_theo_canh_gioi(canh_gioi: str | None) -> int:
    return THO_NGUYEN_THEO_CANH_GIOI.get(_canh_gioi_goc(canh_gioi), THO_NGUYEN_LUYEN_KHI)


def _tho_nguyen(state: dict) -> int:
    return int(state.get("tho_nguyen") or THO_NGUYEN_LUYEN_KHI)


def _cap_nhat_tho_nguyen(state: dict) -> tuple[int, int] | None:
    """Nâng thọ nguyên lên mốc cảnh giới mới; trả (cũ, mới) khi có nâng."""
    moi = _tho_nguyen_theo_canh_gioi(state.get("canh_gioi"))
    cu = _tho_nguyen(state)
    if moi <= cu:
        return None
    state["tho_nguyen"] = moi
    return cu, moi


def _tuoi_chinh_xac(state: dict) -> float:
    """Tuổi suy ra từ số ngày đã tu hành, không cộng dồn tay."""
    tl = state.get("tu_luyen") or {}
    return TUOI_DAU + float(tl.get("ngay_da_dung") or 0) / NGAY_MOI_NAM


def _nam_con(state: dict) -> float:
    return max(0.0, _tho_nguyen(state) - _tuoi_chinh_xac(state))


def _da_chet(state: dict) -> bool:
    return bool(state.get("chet"))


def _tu_vi_can(state: dict) -> int:
    """Tu vi cần để lên tầng kế tiếp, suy ra từ cảnh giới hiện tại."""
    cg = CANH_GIOI_CU.get(state.get("canh_gioi"), state.get("canh_gioi"))
    idx = max(0, CANH_GIOI.index(cg)) if cg in CANH_GIOI else 0
    if idx < len(TL_TU_VI_CAN):
        return TL_TU_VI_CAN[idx]
    return int(TL_TU_VI_CAN[-1] * (1.35 ** (idx - len(TL_TU_VI_CAN) + 1)))


def _chuan_hoa_tu_vi(state: dict) -> None:
    """Bản lưu cũ mang mốc tu vi cũ (100, 135...) — chuẩn hoá theo bảng mới."""
    tv = state.get("tu_vi")
    if not isinstance(tv, dict):
        return
    can = _tu_vi_can(state)
    if tv.get("max") != can:
        tv["max"] = can
        if tv.get("hien", 0) > can:
            tv["hien"] = can


def _kiem_tra_tho(state: dict) -> bool:
    """Tọa hóa khi hết thọ nguyên mà chưa Trúc Cơ. Gọi sau mỗi lần thời gian trôi."""
    if state.get("chet"):
        return True
    tuoi = _tuoi_chinh_xac(state)
    state["tuoi"] = tuoi
    if tuoi < _tho_nguyen(state):
        return False
    state["chet"] = True
    state["ket_thuc"] = True
    state["nguyen_nhan_chet"] = "tọa hóa"
    return True


def _tl(state: dict) -> dict:
    """Lấy khối tu luyện, tạo nếu bản lưu cũ chưa có."""
    tl = state.get("tu_luyen")
    if not isinstance(tl, dict):
        tl = tl_moi()
        state["tu_luyen"] = tl
    tl.setdefault("ngay_da_dung", 0)
    tl.setdefault("nhat_ky", [])
    state.setdefault("tho_nguyen", THO_NGUYEN_LUYEN_KHI)
    _cap_nhat_tho_nguyen(state)
    state["tuoi"] = _tuoi_chinh_xac(state)
    tl["ngay_con"] = max(0, int(round(_nam_con(state) * NGAY_MOI_NAM)))
    _chuan_hoa_tu_vi(state)
    return tl


def _tl_ngau(state: dict) -> float:
    """Số ngẫu nhiên kế tiếp. Mỗi lần gọi là một số MỚI.

    Trước đây khoá theo `ngay_da_dung` và số dòng nhật ký. Hai thứ đó chỉ đổi khi
    tốn ngày, nên "Đổi con khác" (không tốn ngày) trả về đúng một số — bấm 20 lần
    vẫn ra cùng con. Bộ đếm `luot_ngau` tách rời khỏi ngày, và vẫn ghi vào hạt
    giống để chơi lại cùng tên vẫn ra cùng dãy.
    """
    tl = _tl(state)
    luot = tl.get("luot_ngau", 0)
    tl["luot_ngau"] = luot + 1
    return _ngau_nhien(
        _hat_giong(state.get("ten_nhan_vat", ""), tl["ngay_da_dung"]),
        luot,
    )


def _tl_hat(state: dict) -> int:
    """Hạt giống nguyên cho các hàm băm (như `_pc_theo_hat`). Vẫn tiêu một lượt ngẫu nhiên."""
    return int(_tl_ngau(state) * 0xFFFFFFFF)


def _tl_ghi(state: dict, viec: str, ngay: float) -> None:
    tl = _tl(state)
    if ngay > 0:
        tl["ngay_da_dung"] += ngay
        state["tuoi"] = _tuoi_chinh_xac(state)
        tl["ngay_con"] = max(0, int(round(_nam_con(state) * NGAY_MOI_NAM)))
    tl["nhat_ky"].append(f"Ngày {int(round(tl['ngay_da_dung']))}: {viec}")
    if len(tl["nhat_ky"]) > 40:
        tl["nhat_ky"] = tl["nhat_ky"][-40:]
    if ngay > 0:
        _hoi_tai_nguyen(state, min(100, 10 * ngay))
        if _kiem_tra_tho(state):
            tl["nhat_ky"].append(
                f"☠ Thọ nguyên cạn — {state['ten_nhan_vat']} tọa hóa tại {state['canh_gioi']}.")
        elif _nam_con(state) <= CANH_BAO_THO_NAM:
            tl["nhat_ky"].append(
                f"⚠ Chỉ còn {_nam_con(state):.1f} năm thọ nguyên — phải đột phá Trúc Cơ!")


def _tl_con_ngay(state: dict, ngay: float = 0) -> bool:
    """Không còn trần ngày: chỉ cái chết mới chặn hành động."""
    return not _da_chet(state)


def _tl_co(state: dict, ma_vat: str, pham_chat: str | None = None) -> int:
    """Đếm theo tên. Bỏ trống `pham_chat` thì cộng mọi phẩm chất."""
    return sum(v.get("so") or 0 for v in state["tui_do"]
               if v.get("ten") == ma_vat
               and (pham_chat is None or (v.get("pham_chat") or TL_PHAM_CHAT_MAC) == pham_chat))


def _tl_bot(state: dict, ma_vat: str, so: int, pham_chat: str | None = None) -> None:
    """Trừ theo tên. Có `pham_chat` thì chỉ trừ đúng phẩm đó, phẩm thấp trước."""
    ds = [v for v in state["tui_do"] if v.get("ten") == ma_vat
          and (pham_chat is None or (v.get("pham_chat") or TL_PHAM_CHAT_MAC) == pham_chat)]
    ds.sort(key=lambda v: _pc(v.get("pham_chat"))["he_so"])
    for v in ds:
        if so <= 0:
            return
        bot = min(so, v.get("so") or 0)
        v["so"] = (v.get("so") or 0) - bot
        so -= bot
        if v["so"] <= 0:
            state["tui_do"].remove(v)


def _tl_chi_so(state: dict) -> dict:
    cs = _cs_hieu_dung(state)
    tl = _tl(state)
    ngay_da = int(round(tl["ngay_da_dung"]))
    linh_can = _dam_bao_linh_can(state)
    return {
        "linh_can": linh_can,
        "ngay_con": tl["ngay_con"],
        "ngay_da_dung": tl["ngay_da_dung"],
        "tuoi": int(_tuoi_chinh_xac(state)),
        "tuoi_chinh_xac": _tuoi_chinh_xac(state),
        "tho_nguyen": _tho_nguyen(state),
        "nam_con": _nam_con(state),
        "canh_bao_tho": _nam_con(state) <= CANH_BAO_THO_NAM,
        "chet": bool(state.get("chet")),
        "thoi_gian_tu_hanh": {
            "nam": ngay_da // NGAY_MOI_NAM,
            "thang": (ngay_da % NGAY_MOI_NAM) // NGAY_MOI_THANG,
            "ngay": ngay_da % NGAY_MOI_THANG,
        },
        "trong_dong": state.get("trong_dong", False),
        "canh_gioi": state["canh_gioi"],
        "tran": _tran_canh_gioi(state),
        "chuong": state.get("chuong"),
        "ket_thuc": bool(state.get("ket_thuc")),
        "chuong_sau": _chuong_sau_cua(state.get("chuong")),
        "chuong_sau_mo": co_chuong(_chuong_sau_cua(state.get("chuong"))),
        "tu_vi": dict(state["tu_vi"]),
        "sinh_luc": dict(cs["sinh_luc"]),
        "linh_luc": dict(cs["linh_luc"]),
        "the_luc": dict(cs.get("the_luc") or cs["linh_luc"]),
        "bac": state["bac"],
        "linh_thach": int(state.get("linh_thach") or 0),
        "tan_cong": cs["tan_cong"],
        "phong_thu": cs["phong_thu"],
        "nhat_ky": list(tl["nhat_ky"][-8:]),
        "con_suc": _tl_con_suc(state),
    }


def _chuong_sau_cua(chuong: int | None) -> int:
    """Số chương kế tiếp theo khai báo `ket` của chương hiện tại.

    Save hỏng có thể trỏ tới chương không còn file — đoán `chuong + 1` thay vì ném
    lỗi, vì hàm này chạy mỗi lần vẽ bảng tu luyện.
    """
    if not chuong:
        return 1
    if not co_chuong(chuong):
        return chuong + 1
    return (load_chuong(chuong).get("ket") or {}).get("chuong_sau") or chuong + 1


def _tl_con_suc(state: dict) -> bool:
    """Bị thương nặng thì phải nghỉ, không săn được cho tới khi hồi."""
    sl = state["chi_so"]["sinh_luc"]
    return sl["hien"] > sl["max"] * 0.3


def tl_trang_thai(state: dict) -> dict:
    """Màn Động phủ: chỉ số + danh sách việc kèm GIÁ và DỰ KIẾN trước khi bấm."""
    chi = _tl_chi_so(state)
    viec = []
    for ma, v in TL_VIEC.items():
        duoc = not chi["chet"]
        ghi_chu = ""
        if ma == "san" and not chi["con_suc"]:
            duoc = False
            ghi_chu = "Đang bị thương — nghỉ trước đã"
        if ma == "da_toa":
            ghi_chu = f"+{TL_TU_VI_DA_TOA} tu vi"
            if chi["tran"] and chi["canh_gioi"] == chi["tran"]:
                ghi_chu = "Đã chạm trần chương"
        if ma == "san":
            ghi_chu = ghi_chu or "Săn yêu thú, lấy nguyên liệu"
        if ma == "luyen_dan":
            ghi_chu = f"{len(TL_CONG_THUC)} công thức"
        if ma == "cho":
            ghi_chu = f"{len(TL_CHO_HANG)} món bán"
        viec.append({
            "ma": ma, "ten": v["ten"], "ngay": v["ngay"],
            "ghi_chu": ghi_chu, "duoc": duoc,
        })
    return {"chi_so": chi, "viec": viec}


def _tl_kiem_tra(state: dict, ma_viec: str) -> dict | None:
    """Trả lỗi nếu không làm được việc này; None nếu được."""
    v = TL_VIEC.get(ma_viec)
    if v is None:
        return {"loi": "Việc không có trong động phủ"}
    if _kiem_tra_tho(state):
        return {"loi": "Đã tọa hóa — không tu luyện được nữa"}
    if state.get("ket_thuc"):
        return {"loi": "Chương đã khép lại — không tu luyện được nữa"}
    if ma_viec == "san" and not _tl_con_suc(state):
        return {"loi": "Đang bị thương nặng — nghỉ cho hồi sinh lực đã"}
    return None


def tl_da_toa(state: dict) -> dict:
    """Đả tọa: ăn chắc tu vi, không rủi ro. Đường chính để lên cảnh giới."""
    loi = _tl_kiem_tra(state, "da_toa")
    if loi:
        return loi
    _tl_ghi(state, "đả tọa", TL_VIEC["da_toa"]["ngay"])
    goc = _tu_vi_da_toa(state)
    tb = _ap_hieu_ung(state, {"tu_vi": goc})
    return {"ok": True, "thong_bao": tb or [f"Tu vi +{goc}"],
            "chi_so": _tl_chi_so(state)}


def _tl_con_thua(state: dict) -> list[str]:
    """Mã những con ĐÃ THUA mà chưa giết lại được — không gặp lại cho tới khi thắng."""
    return list(_tl(state).get("da_thua", []))


def _tl_xao(state: dict, hat: int) -> float:
    """Xáo một số ngẫu nhiên mà KHÔNG đụng bộ đếm `luot_ngau`.

    Dùng khi cần nhiều số trong cùng một lượt (chọn hạng rồi chọn con). Nếu gọi
    `_tl_ngau` hai lần thì mỗi lượt đổi con lại nhảy hai bước, dãy ra bị xen kẽ
    đều đặn — nhìn như "chỉ có 2 con".
    """
    return _ngau_nhien(hat, 7919)


def _tl_chon_thu(state: dict) -> dict:
    """Chọn yêu thú cho lượt này.

    Hai điều bắt buộc:
    1. Con vừa thua thì KHÔNG gặp lại ngay — người chơi kẹt cứng vì cứ gặp đúng
       con mình không đánh lại được (lỗi báo 2026-11-28).
    2. Hạng phải theo cảnh giới: tầng 1 không gặp yêu vương, trừ khi xui rất hiếm.
    """
    tl = _tl(state)
    da_thua = _tl_con_thua(state)
    cg = CANH_GIOI_CU.get(state.get("canh_gioi"), state.get("canh_gioi"))
    bac_minh = CANH_GIOI.index(cg) if cg in CANH_GIOI else 0

    # Chỉ những hạng đã đủ ngưỡng. Yêu vương cần Luyện Khí tầng 5.
    hop = [h for h, nguong in TL_NGUONG.items() if bac_minh >= nguong]
    if not hop:
        hop = ["thuong"]

    # Bỏ con vừa đánh (dù thắng hay thua) — gặp lại y nguyên con cũ ngay lượt sau
    # là đúng cái người dùng báo là "kẹt".
    vua = tl.get("vua_gap")
    loai = set(da_thua) | ({vua} if vua else set())
    ung_vien = [t for t in TL_YEU_THU if t["hang"] in hop and t["ma"] not in loai]
    if not ung_vien:
        # Thua hết cả nhóm. Ban vĩnh viễn là sai: bảng sẽ cạn và quay lại đúng
        # con vừa thua. Thay vào đó cho thử lại từ đầu, nhưng VẪN tránh con vừa
        # đánh — nên không bao giờ trả về y nguyên con vừa gặp.
        tl["da_thua"] = []
        ung_vien = [t for t in TL_YEU_THU if t["hang"] in hop and t["ma"] != vua]
    if not ung_vien:
        ung_vien = [t for t in TL_YEU_THU if t["hang"] == "thuong" and t["ma"] != vua]
    if not ung_vien:
        ung_vien = TL_YEU_THU

    # Chọn hạng theo tỉ lệ, rồi chọn con trong hạng đó.
    r = _tl_ngau(state)
    tong = sum(TL_GAP[h] for h in hop) or 1
    diem = r * tong
    chon_hang = hop[0]
    for h in hop:
        diem -= TL_GAP[h]
        if diem <= 0:
            chon_hang = h
            break
    trong_hang = [t for t in ung_vien if t["hang"] == chon_hang]
    if not trong_hang:  # hạng này vừa thua hết — lấy tạm hạng khác còn ứng viên
        trong_hang = ung_vien
    # Bước chọn con dùng số phái sinh từ `r`, không lấy thêm số mới.
    r2 = _tl_xao(state, int(r * 4294967296))
    tong_ts = sum(t.get("trong_so", 100) for t in trong_hang) or 1
    diem_ts = r2 * tong_ts
    thu = trong_hang[0]
    for t in trong_hang:
        diem_ts -= t.get("trong_so", 100)
        if diem_ts <= 0:
            thu = t
            break
    tl["muc_tieu"] = thu["ma"]
    tl["vua_gap"] = thu["ma"]
    return thu


def tl_san(state: dict) -> dict:
    """Đi săn: chọn mục tiêu rồi đánh luôn một trận ngắn."""
    return tl_danh(state)


def tl_dau(state: dict) -> dict:
    """Xem trận trước: hiện con đang nhắm và tỉ lệ thắng BẰNG SỐ.

    Không tốn ngày và KHÔNG bị khoá khi đang bị thương — xem còn xem được, chỉ
    đánh mới cần sức. Trước đây hàm này khoá luôn nên người chơi kẹt: bị thương,
    bấm Săn chỉ ra đúng con cũ, không xem được con khác.
    """
    if state.get("ket_thuc"):
        return {"loi": "Chương đã khép lại — không tu luyện được nữa"}
    tl = _tl(state)
    # Nhắm lại con cũ nếu còn đó; hết lượt thì chọn con mới.
    ma = tl.get("muc_tieu")
    thu = next((t for t in TL_YEU_THU if t["ma"] == ma), None)
    if thu is None or ma in _tl_con_thua(state):
        thu = _tl_chon_thu(state)
    return {
        "ok": True,
        "tran": {
            "ma": thu["ma"], "ten": thu["ten"], "hang": thu["hang"],
            "bac": CANH_GIOI[thu["bac"]], "ti_le": _ti_le_thang(state, thu),
            "vat": thu["vat"], "so_vat": thu["so_vat"],
        },
    }


def _chon_do_roi(state: dict, r_loai: float, r_mon: float) -> dict | None:
    """Chọn MÓN rơi (chưa chọn phẩm). Chỉ trong bậc chương hiện tại cho phép."""
    tran = _tran_vu_khi(state)
    loai = _chon_theo_ti_le(
        [{"ma": "phap_bao", "ti_le": 40}, {"ma": "dan", "ti_le": 35},
         {"ma": "phu_luc", "ti_le": 25}], r_loai * 100)["ma"]
    if loai == "phap_bao":
        ds = [x for x in TL_PHAP_BAO if int(x.get("cap") or 1) <= tran]
    elif loai == "dan":
        ds = list(TL_CONG_THUC)
    else:
        ds = list(TL_PHU_LUC)
    if not ds:
        return None
    return {"loai": loai, "ten": ds[min(len(ds) - 1, int(r_mon * len(ds)))]["ten"]}


def tl_danh(state: dict, so_hiep: int = 3, dung_buff: str | None = None,
            dung_phu: str | None = None) -> dict:
    """Đánh con đang nhắm bằng mô phỏng trận thật.

    Thua thì bị thương (không chết) và KHÔNG gặp lại con đó ngay.

    `dung_buff`: "kiem_linh" | "tuyet_co" — ra tay giết chắc trận này (2 lần/chương).
    `dung_phu`: mã phù lục — cộng sát thương một trận, tiêu hao.
    """
    loi = _tl_kiem_tra(state, "san")
    if loi:
        return loi
    tl = _tl(state)
    ma = tl.get("muc_tieu")
    thu = next((t for t in TL_YEU_THU if t["ma"] == ma), None)
    if thu is None or ma in _tl_con_thua(state):
        thu = _tl_chon_thu(state)

    # Phù lục: cộng sát thương cho trận này. Không truyền mã thì lấy ô Bùa
    # đã chọn trong bảng trang bị.
    phu = None
    phu_pc = None
    phu_tu_o = False
    if not dung_phu:
        phu = _tieu_hao_o(state, "bua")
        phu_tu_o = phu is not None
    if dung_phu:
        phu = next((x for x in TL_PHU_LUC if x["ma"] == dung_phu), None)
        if phu is None:
            # Phù nhặt trong truyện: khai trong TL_VAT_DUNG, không có phẩm chất.
            vat = next((x for x in TL_VAT_DUNG
                        if x.get("sat_thuong") and dung_phu == x["ten"]), None)
            if vat is None:
                return {"loi": "Phù lục không có"}
            if _tl_co(state, vat["ten"]) < 1:
                return {"loi": f"Không có {vat['ten']} trong túi"}
            phu = {"ten": vat["ten"], "he": vat.get("he", "hoa"),
                   "sat_thuong": vat["sat_thuong"], "pham_chat_ten": ""}
        else:
            if _tl_co(state, phu["ten"]) < 1:
                return {"loi": f"Không có {phu['ten']} trong túi"}
            # Dùng tấm phẩm CAO NHẤT đang có: ném phù là cố ý, phải mạnh nhất.
            co_phu = [v for v in state["tui_do"] if v.get("ten") == phu["ten"]
                      and (v.get("so") or 0) > 0]
            phu_pc = max(co_phu,
                         key=lambda v: _pc(v.get("pham_chat"))["he_so"]).get("pham_chat")
            phu = _phu_theo_ten_va_pham(phu["ten"], phu_pc)

    _tl_ghi(state, f"đánh {thu['ten']}", TL_VIEC["san"]["ngay"])
    dong = []
    cs_minh = _cs_hieu_dung(state)
    cs_dich = _cs_cua_thu(thu)
    if phu:
        cs_minh = dict(cs_minh)
        cs_minh["tan_cong"] = cs_minh.get("tan_cong", 0) + phu["sat_thuong"]
        cs_minh["he"] = phu["he"]
        if not phu_tu_o:
            _tl_bot(state, phu["ten"], 1, phu_pc)
        dong.append(f"Ngươi ném {phu['ten']}{' ' + phu['pham_chat_ten'] if phu.get('pham_chat_ten') else ''} — "
                    f"+{phu['sat_thuong']} sát thương hệ {_ten_he(phu['he'])}")
    dan_da_dung = _tieu_hao_o(state, "dan")
    if dan_da_dung:
        cs_minh = dict(cs_minh)
        cs_minh["sinh_luc"] = dict(cs_minh["sinh_luc"])
        cs_minh["sinh_luc"]["max"] += dan_da_dung["sinh_luc"]
        cs_minh["sinh_luc"]["hien"] += dan_da_dung["sinh_luc"]
        cs_minh["mau"] = cs_minh["sinh_luc"]["max"] * TL_MAU_HE_SO
        dong.append(f"Ngươi uống {dan_da_dung['ten']} — +{dan_da_dung['sinh_luc']} máu cho trận")

    # Tuyết Cơ / Kiếm Linh ra tay: giết chắc, trừ một lượt.
    buff_da_dung = None
    if dung_buff:
        bp = _tl_buff(state)
        if bp.get(dung_buff, 0) <= 0:
            return {"loi": "Hết lượt ra tay của người bạn đồng hành trong chương này"}
        buff_da_dung = dung_buff
        bp[dung_buff] = bp[dung_buff] - 1
        ten_buff = _TL_BUFF_TEN[dung_buff]
        tran = {"thang": True, "dong": [], "hiep": 1, "hp_minh": cs_minh["sinh_luc"]["hien"], "hp_dich": 0}
        dong.append(f"{ten_buff} ra tay. Một đòn, {thu['ten']} gục tại chỗ.")
    else:
        hat = _hat_giong(state.get("ten_nhan_vat", ""), 0) + tl.get("luot_ngau", 0) * 2654435761
        ngau = _ngau_mo_phong(hat)
        tran = _mo_phong_tran(cs_minh, cs_dich, ngau)
        dong += tran["dong"]

    thang = tran["thang"]
    # Sinh lực tiêu theo TỈ LỆ máu đã mất, không gán thẳng máu vào sinh lực:
    # hai thang đo khác nhau (máu ~ sinh_lực.max × TL_MAU_HE_SO).
    sl = state["chi_so"]["sinh_luc"]
    mau_max = max(1, cs_minh.get("mau") or 1)
    mat = TL_SINH_LUC_SAU_TRAN * (1 - tran["hp_minh"] / mau_max)
    sl["hien"] = max(1, sl["hien"] - max(1, int(round(mat))))

    tb = []
    if thang:
        tb += _ap_hieu_ung(state, {"them_vat": [{"ten": thu["vat"], "so": thu["so_vat"]}]})
        tb += _ap_hieu_ung(state, {"tu_vi": thu["tu_vi"]})
        dong.append(f"— THẮNG: {thu['ten']} gục sau {tran['hiep']} hiệp, "
                    f"{thu['vat']} +{thu['so_vat']}, tu vi +{thu['tu_vi']}")
        # Linh thạch rơi theo TỪNG CON (xem TL_ROI_LINH_THACH). Chương 1 chưa có
        # linh thạch: người chơi còn là phàm nhân, túi chỉ có bạc.
        if int(state.get("chuong") or 1) >= CHUONG_CO_LINH_THACH:
            ti_le, so_lt = TL_ROI_LINH_THACH.get(thu["ma"], (0, 0))
            if so_lt and _tl_ngau(state) * 100 < ti_le:
                _cong_tien(state, "linh_thach", so_lt)
                tb.append(f"Linh thạch +{so_lt}")
                dong.append(f"Trong xác {thu['ten']} có {so_lt} viên linh thạch")
        # Đồ rơi: GIEO XÚC XẮC mỗi trận, không phải "yêu vương thì chắc chắn có".
        # Trước đây tỉ lệ rơi là 100% và hạt giống chỉ phụ thuộc (tên, bậc thú) nên
        # farm cùng con ra đúng một món y hệt — 2 con yêu vương ra 2 cái giáp thuẫn.
        tl_le = TL_TI_LE_ROI.get(thu["hang"], TL_TI_LE_ROI["thuong"])
        if _tl_ngau(state) * 100 < tl_le["do"]:
            # Con càng cao bậc càng dễ cho đồ chỉ số; vàng mã may mắn mới ra đồ quý.
            chi_so_quy = _tl_ngau(state) * 100 < tl_le["chi_so"]
            mon = _chon_do_roi(state, _tl_ngau(state), _tl_ngau(state))
            if mon:
                pc = _pc_theo_hat(_tl_hat(state), 3 if chi_so_quy else 0, thu["hang"])
                tb += _ap_hieu_ung(state, {"them_vat": [{"ten": mon["ten"], "so": 1,
                                                         "pham_chat": pc}]})
                if mon["loai"] == "phap_bao":
                    pb = next(x for x in TL_PHAP_BAO if x["ten"] == mon["ten"])
                    chi = _chi_so_vat(pb["ten"], pc)
                    dang_mac = (state.get("trang_bi") or {}).get("phap_bao")
                    if not dang_mac and _vu_khi_hop(state, pb):
                        tl_mac(state, pb["ma"], pc)
                        dong.append(f"Đoạt được pháp bảo: {pb['ten']} {_pc_ten(pc)} — "
                                    f"đã tự trang bị ({_mo_ta_chi_so(chi)})")
                    else:
                        dong.append(f"Đoạt được pháp bảo: {pb['ten']} {_pc_ten(pc)} — "
                                    f"trong túi, vào Săn yêu thú để đổi vũ khí")
                else:
                    dong.append(f"Nhặt được: {mon['ten']} {_pc_ten(pc)}")
        if thu["ma"] in tl.get("da_thua", []):
            tl["da_thua"].remove(thu["ma"])
        tl["muc_tieu"] = None
    else:
        # Thua là mất: 18% sinh lực tối đa, không còn tu vi an ủi.
        mat_sl = max(1, _lam_tron(sl["max"] * 0.18))
        sl["hien"] = max(1, sl["hien"] - mat_sl)
        da_thua = tl.setdefault("da_thua", [])
        if thu["ma"] not in da_thua:
            da_thua.append(thu["ma"])
        tl["muc_tieu"] = None
        dong.append(f"— THUA: trọng thương, mất {mat_sl} sinh lực (18% tối đa). "
                    "Lượt sau sẽ gặp con khác.")

    goi_y = _tl_chon_thu(state)
    return {"ok": True, "thang": thang, "dong": dong,
            "thong_bao": tb, "chi_so": _tl_chi_so(state),
            "buff_da_dung": buff_da_dung,
            "muc_tieu_sau": {"ten": goi_y["ten"], "hang": goi_y["hang"],
                             "ti_le": _ti_le_thang(state, goi_y)}}


def danh_nhan_vat(state: dict, doi_thu: dict) -> dict:
    """Đánh một NHÂN VẬT có chỉ số đầy đủ (tà tu), không phải quái cày.

    Dùng đúng công thức của `tl_danh`, nhưng đối thủ không lấy từ bảng săn. Nhờ
    vậy pháp bảo, phù lục, khắc hệ và từng chỉ số đều tính — đúng ý "nếu cùng
    tầng 5 thì căn cứ vào chỉ số và pháp bảo để quyết thắng thua".
    """
    cs_minh = _cs_hieu_dung(state)
    cs_dich = _cs_cua_thu(doi_thu)
    dong = []
    # Bùa và đan là hai ô riêng: bùa cộng sát thương đòn đầu, đan tiếp máu cho
    # trận. Cả hai đều tiêu hao và xoá ô sau khi dùng.
    phu_da_dung = _tieu_hao_o(state, "bua")
    if phu_da_dung:
        cs_minh = dict(cs_minh)
        cs_minh["sat_thuong_mot_lan"] = cs_minh.get("sat_thuong_mot_lan", 0) + phu_da_dung["sat_thuong"]
        dong.append(f"Ngươi ném {phu_da_dung['ten']} — +{phu_da_dung['sat_thuong']} sát thương đòn đầu")
    dan_da_dung = _tieu_hao_o(state, "dan")
    if dan_da_dung:
        cs_minh = dict(cs_minh)
        cs_minh["sinh_luc"] = dict(cs_minh["sinh_luc"])
        cs_minh["sinh_luc"]["max"] += dan_da_dung["sinh_luc"]
        cs_minh["sinh_luc"]["hien"] += dan_da_dung["sinh_luc"]
        cs_minh["mau"] = cs_minh["sinh_luc"]["max"] * TL_MAU_HE_SO
        dong.append(f"Ngươi uống {dan_da_dung['ten']} — +{dan_da_dung['sinh_luc']} máu cho trận")
    # Đối thủ cũng có bùa: đòn đầu của hắn mạnh hơn.
    if doi_thu.get("bua_sat_thuong"):
        cs_dich = dict(cs_dich)
        cs_dich["sat_thuong_mot_lan"] = doi_thu["bua_sat_thuong"]
        dong.append(f"{doi_thu['ten']} ném một tấm phù — đòn đầu mạnh hơn")
    hat = _hat_giong("nhv|" + doi_thu["ma"] + "|" + state.get("canh_gioi", ""), 0)
    tran = _mo_phong_tran(cs_minh, cs_dich, _ngau_mo_phong(hat))
    dong += tran["dong"]
    sl = state["chi_so"]["sinh_luc"]
    mau_max = max(1, cs_minh.get("mau") or 1)
    mat = TL_SINH_LUC_SAU_TRAN * (1 - tran["hp_minh"] / mau_max)
    sl["hien"] = max(1, sl["hien"] - max(1, int(round(mat))))
    if tran["thang"] and int(state.get("chuong") or 1) >= CHUONG_CO_LINH_THACH:
        # Đối thủ chạy được thì mang túi đi — `thuong_linh_thach: 0` là không lục được.
        so_lt = doi_thu.get("thuong_linh_thach", TL_TA_TU_LINH_THACH)
        if so_lt > 0:
            _cong_tien(state, "linh_thach", so_lt)
            dong.append(f"Lục túi {doi_thu['ten']}: +{so_lt} viên linh thạch")
        else:
            dong.append(f"{doi_thu['ten']} rút lui cùng túi đồ — không lục được gì")
    return {"ok": True, "thang": tran["thang"], "dong": dong, "hiep": tran["hiep"],
            "phu_da_dung": phu_da_dung["ten"] if phu_da_dung else None}



# ---------------------------------------------------------------- trận truyện
#
# Trận trong truyện KHÔNG được tính xong ngay khi bấm lựa chọn. Người chơi phải
# đánh từng hiệp, thấy máu hai bên, dùng bùa/đan và chọn đánh lại khi thua. Khối
# này giữ trạng thái trận trong `state["tran_truyen"]` để lưu/nạp lại vẫn còn.

def _tran_vat_trong_tui(state: dict) -> list[dict]:
    """Bùa và đan đang có trong túi, mỗi tên + phẩm một dòng."""
    ra = []
    for v in state["tui_do"]:
        ten = v.get("ten")
        so = int(v.get("so") or 0)
        if so <= 0:
            continue
        pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
        phu = _phu_theo_ten_va_pham(ten, pc)
        if phu:
            ra.append({
                "loai": "bua", "ten": ten, "pham_chat": pc,
                "pham_chat_ten": _pc_ten(pc), "so": so,
                "sat_thuong": phu.get("sat_thuong", 0),
                "mo_ta": phu.get("mo_ta", ""),
            })
            continue
        dan = _dan_theo_ten_va_pham(ten, pc)
        if dan and dan.get("sinh_luc"):
            ra.append({
                "loai": "dan", "ten": ten, "pham_chat": pc,
                "pham_chat_ten": _pc_ten(pc), "so": so,
                "sinh_luc": dan.get("sinh_luc", 0),
                "mo_ta": dan.get("mo_ta", ""),
            })
    ra.sort(key=lambda x: (0 if x["loai"] == "bua" else 1,
                           -_pc(x["pham_chat"])["he_so"], x["ten"]))
    return ra


def _tran_view(state: dict) -> dict | None:
    b = state.get("tran_truyen")
    if not b:
        return None
    return {
        "ten": b.get("ten"),
        "bac": b.get("bac"),
        "hp_minh": max(0, int(b.get("hp_minh") or 0)),
        "max_minh": max(1, int(b.get("max_minh") or 1)),
        "hp_dich": max(0, int(b.get("hp_dich") or 0)),
        "max_dich": max(1, int(b.get("max_dich") or 1)),
        "hiep": int(b.get("hiep") or 0),
        "nhat_ky": list(b.get("nhat_ky") or []),
        "xong": bool(b.get("xong")),
        "thang": b.get("thang"),
        "rut_lui": bool(b.get("rut_lui")),
        "rut_lui_den": b.get("rut_lui_den") or "",
        "vat": _tran_vat_trong_tui(state),
    }


def _bat_dau_tran(state: dict, cau_hinh: dict, doi_thu: dict) -> dict:
    cs_minh = _cs_hieu_dung(state)
    cs_dich = _cs_cua_thu(doi_thu)
    hp_minh = max(1, int(cs_minh.get("mau") or 1))
    hp_dich = max(1, int(cs_dich.get("mau") or 1))
    return {
        "doan": state.get("doan_hien_tai"),
        "doi_thu": doi_thu["ma"],
        "ten": doi_thu["ten"],
        "bac": doi_thu.get("bac", 1),
        "hp_minh": hp_minh,
        "max_minh": hp_minh,
        "hp_dich": hp_dich,
        "max_dich": hp_dich,
        "hiep": 0,
        "nhat_ky": [f"Trận đấu bắt đầu: {doi_thu['ten']} — Luyện Khí tầng {doi_thu.get('bac', 1)}"],
        "xong": False,
        "thang": None,
        "rut_lui": False,
        "minh_truoc": int(cs_minh.get("toc_do", 0)) >= int(cs_dich.get("toc_do", 0)),
        "them_dich": int(doi_thu.get("bua_sat_thuong") or 0),
        "thang_den": cau_hinh.get("thang"),
        "thua_den": cau_hinh.get("thua"),
        "rut_lui_den": cau_hinh.get("rut_lui") or "",
        "snapshot": {
            "sinh_luc": copy.deepcopy(state["chi_so"]["sinh_luc"]),
            "tui_do": copy.deepcopy(state["tui_do"]),
            "trang_bi": copy.deepcopy(state.get("trang_bi") or {}),
        },
    }


def _tran_hoan_snapshot(state: dict) -> None:
    b = state.get("tran_truyen") or {}
    snap = b.get("snapshot") or {}
    if snap.get("sinh_luc"):
        state["chi_so"]["sinh_luc"] = copy.deepcopy(snap["sinh_luc"])
    if snap.get("tui_do") is not None:
        state["tui_do"] = copy.deepcopy(snap["tui_do"])
    if snap.get("trang_bi") is not None:
        state["trang_bi"] = copy.deepcopy(snap["trang_bi"])


def _tran_mat_sinh_luc(state: dict, b: dict) -> None:
    max_hp = max(1, int(b.get("max_minh") or 1))
    con = max(0, int(b.get("hp_minh") or 0))
    mat = TL_SINH_LUC_SAU_TRAN * (1 - con / max_hp)
    sl = state["chi_so"]["sinh_luc"]
    sl["hien"] = max(1, int(sl["hien"]) - max(1, int(round(mat))))


def _tran_ket_thuc(state: dict, b: dict, thang: bool, rut_lui: bool = False) -> None:
    if b.get("xong"):
        return
    b["xong"] = True
    b["thang"] = bool(thang)
    b["rut_lui"] = bool(rut_lui)
    _tran_mat_sinh_luc(state, b)
    doi_thu = TL_DOI_THU.get(b.get("doi_thu")) or {}
    if thang:
        b["nhat_ky"].append(f"Ngươi thắng {b['ten']}.")
        _ghi_nhat_ky(state, f"Thắng {b['ten']} trong trận ở {b.get('doan') or 'truyện'}")
        if int(state.get("chuong") or 1) >= CHUONG_CO_LINH_THACH:
            so_lt = doi_thu.get("thuong_linh_thach", TL_TA_TU_LINH_THACH)
            if so_lt > 0:
                _cong_tien(state, "linh_thach", so_lt)
                b["nhat_ky"].append(f"Lục túi {b['ten']}: +{so_lt} viên linh thạch")
            else:
                b["nhat_ky"].append(f"{b['ten']} rút lui cùng túi đồ — không lục được gì")
    elif rut_lui:
        b["nhat_ky"].append("Ngươi rút lui khỏi trận.")
    else:
        b["nhat_ky"].append(f"Ngươi thua {b['ten']}.")


def _tran_luot(state: dict, b: dict, hanh_dong: str,
               ten: str | None = None, pham_chat: str | None = None) -> dict:
    if b.get("xong"):
        return {"loi": "Trận đã kết thúc"}
    if hanh_dong not in ("danh", "bua", "dan"):
        return {"loi": "Hành động không hợp lệ trong trận"}
    doi_thu = TL_DOI_THU.get(b.get("doi_thu"))
    if doi_thu is None:
        return {"loi": "Không tìm thấy đối thủ của trận"}
    cs_minh = _cs_hieu_dung(state)
    cs_dich = _cs_cua_thu(doi_thu)

    # Kiểm món trước khi tiêu lượt: bấm một món không có thì không được mất hiệp.
    if hanh_dong == "bua":
        if not ten:
            return {"loi": "Chưa chọn bùa"}
        phu = _phu_theo_ten_va_pham(ten, pham_chat)
        if not phu or _tl_co(state, ten, pham_chat) < 1:
            return {"loi": f"Không có {ten} trong túi"}
    elif hanh_dong == "dan":
        if not ten:
            return {"loi": "Chưa chọn đan"}
        dan = _dan_theo_ten_va_pham(ten, pham_chat)
        if not dan or not dan.get("sinh_luc") or _tl_co(state, ten, pham_chat) < 1:
            return {"loi": f"Không có {ten} trong túi"}
        if int(b["hp_minh"]) >= int(b["max_minh"]):
            return {"loi": "Máu đã đầy, không cần uống đan"}

    b["hiep"] = int(b.get("hiep") or 0) + 1
    thu_tu = ["minh", "dich"] if b.get("minh_truoc") else ["dich", "minh"]
    for ben in thu_tu:
        if int(b["hp_minh"]) <= 0 or int(b["hp_dich"]) <= 0:
            break
        if ben == "dich":
            if int(b.get("them_dich") or 0):
                b["nhat_ky"].append(f"Hiệp {b['hiep']}: {b['ten']} ném một tấm phù — đòn đầu mạnh hơn")
            st = _danh_mot_don(cs_dich, cs_minh, lambda: _tl_ngau(state))
            st += int(b.get("them_dich") or 0)
            b["them_dich"] = 0
            b["hp_minh"] = int(b["hp_minh"]) - st
            b["nhat_ky"].append(
                f"Hiệp {b['hiep']}: địch đánh trúng, {st} sát thương "
                f"(ngươi còn {max(0, int(b['hp_minh']))})")
            continue
        if hanh_dong == "danh":
            st = _danh_mot_don(cs_minh, cs_dich, lambda: _tl_ngau(state))
            b["hp_dich"] = int(b["hp_dich"]) - st
            b["nhat_ky"].append(
                f"Hiệp {b['hiep']}: ngươi đánh trúng, {st} sát thương "
                f"(địch còn {max(0, int(b['hp_dich']))})")
        elif hanh_dong == "bua":
            phu = _phu_theo_ten_va_pham(ten, pham_chat)
            _tl_bot(state, ten, 1, pham_chat)
            st = int(phu.get("sat_thuong") or 0)
            b["hp_dich"] = int(b["hp_dich"]) - st
            b["nhat_ky"].append(
                f"Hiệp {b['hiep']}: ngươi ném {ten}, {st} sát thương "
                f"(địch còn {max(0, int(b['hp_dich']))})")
        else:
            dan = _dan_theo_ten_va_pham(ten, pham_chat)
            _tl_bot(state, ten, 1, pham_chat)
            hoi = int(dan.get("sinh_luc") or 0)
            b["hp_minh"] = min(int(b["max_minh"]), int(b["hp_minh"]) + hoi)
            b["nhat_ky"].append(
                f"Hiệp {b['hiep']}: ngươi uống {ten}, hồi {hoi} máu "
                f"(ngươi còn {int(b['hp_minh'])})")

    b["hp_minh"] = max(0, int(b["hp_minh"]))
    b["hp_dich"] = max(0, int(b["hp_dich"]))
    if b["hp_dich"] <= 0:
        _tran_ket_thuc(state, b, True)
    elif b["hp_minh"] <= 0:
        _tran_ket_thuc(state, b, False)
    elif int(b["hiep"]) >= TL_SO_HIEP_TOI_DA:
        thang = (b["hp_minh"] / max(1, b["max_minh"])) > (b["hp_dich"] / max(1, b["max_dich"]))
        b["nhat_ky"].append(f"Hết {TL_SO_HIEP_TOI_DA} hiệp, xét theo máu còn lại.")
        _tran_ket_thuc(state, b, thang)
    return {"ok": True}


def tl_tran_danh(state: dict) -> dict:
    """Đánh một hiệp. Trả về màn hiện tại kèm trạng thái trận để giao diện vẽ."""
    b = state.get("tran_truyen")
    if not b:
        return {"loi": "Không có trận đang đánh"}
    r = _tran_luot(state, b, "danh")
    if r.get("loi"):
        return r
    return _goi_y(state)


def tl_tran_dung(state: dict, loai: str, ten: str, pham_chat: str | None = None) -> dict:
    """Dùng một tấm bùa hoặc một viên đan trong trận; mất lượt."""
    b = state.get("tran_truyen")
    if not b:
        return {"loi": "Không có trận đang đánh"}
    if loai not in ("bua", "dan"):
        return {"loi": "Món dùng không hợp lệ"}
    r = _tran_luot(state, b, loai, ten, pham_chat)
    if r.get("loi"):
        return r
    return _goi_y(state)


def tl_tran_rut(state: dict) -> dict:
    """Rút lui = chịu thua, đi thẳng nhánh thua, không thu chiến lợi phẩm."""
    b = state.get("tran_truyen")
    if not b:
        return {"loi": "Không có trận đang đánh"}
    if b.get("xong"):
        return {"loi": "Trận đã kết thúc"}
    den = b.get("rut_lui_den") or b.get("thua_den")
    if not den:
        return {"loi": "Trận này không có nhánh thua"}
    _tran_ket_thuc(state, b, False, True)
    _ghi_nhat_ky(state, f"Rút lui khỏi trận với {b['ten']}")
    state.pop("tran_truyen", None)
    _chuyen_doan(state, den)
    kq = _goi_y(state)
    kq["thong_bao"] = ["Ngươi rút lui — đi theo nhánh rút lui, không thu chiến lợi phẩm."]
    return kq


def tl_tran_tiep(state: dict, lua_chon: str) -> dict:
    """Sau khi trận xong: đánh lại, hoặc đi tiếp sang cảnh thắng/thua."""
    b = state.get("tran_truyen")
    if not b:
        return {"loi": "Không có trận đang đánh"}
    if not b.get("xong"):
        return {"loi": "Trận chưa kết thúc"}
    if lua_chon == "danh_lai":
        if b.get("thang"):
            return {"loi": "Trận đã thắng, không cần đánh lại"}
        _tran_hoan_snapshot(state)
        doi_thu = TL_DOI_THU.get(b.get("doi_thu"))
        if doi_thu is None:
            return {"loi": "Không tìm thấy đối thủ để đánh lại"}
        cau_hinh = {"thang": b.get("thang_den"), "thua": b.get("thua_den"),
                    "rut_lui": b.get("rut_lui_den")}
        state["tran_truyen"] = _bat_dau_tran(state, cau_hinh, doi_thu)
        kq = _goi_y(state)
        kq["thong_bao"] = ["Đánh lại từ đầu — máu và đồ đã trở về như trước trận."]
        return kq
    if lua_chon == "di":
        rut_lui = not b.get("thang") and bool(b.get("rut_lui"))
        if b.get("thang"):
            den = b.get("thang_den")
        elif rut_lui and b.get("rut_lui_den"):
            den = b.get("rut_lui_den")
        else:
            den = b.get("thua_den")
        if not den:
            return {"loi": "Trận này không có cảnh để đi tiếp"}
        if not b.get("thang"):
            _ghi_nhat_ky(state, (f"Rút lui khỏi trận với {b['ten']} — không thu được chiến lợi phẩm"
                                 if rut_lui
                                 else f"Thua {b['ten']} — không thu được chiến lợi phẩm"))
        state.pop("tran_truyen", None)
        _chuyen_doan(state, den)
        kq = _goi_y(state)
        kq["thong_bao"] = (["Ngươi thắng — đi tiếp."] if b.get("thang")
                           else ["Ngươi rút lui — đi tiếp."] if rut_lui
                           else ["Ngươi thua — đi tiếp, không thu được chiến lợi phẩm."])
        return kq
    return {"loi": "Lựa chọn sau trận không hợp lệ"}


def tl_tran_vat(state: dict) -> list[dict]:
    """Danh sách bùa/đan dùng được trong trận, cho giao diện."""
    return _tran_vat_trong_tui(state)


def tl_ta_tu_ti_le(state: dict) -> int:
    """Tỉ lệ thắng tà tu cầm đầu tầng 8 — để biết trước khi liều."""
    return _ti_le_thang(state, TL_TA_TU_TANG8)


def _ti_le_luyen_dan(state: dict, ct: dict) -> int:
    lc = _dam_bao_linh_can(state)
    return ct["ti_le"] + (5 if lc["loai"] != "ngu_hanh" and lc["he"] in ("hoa", "moc") else 0)


def tl_cong_thuc(state: dict) -> list[dict]:
    """Danh sách công thức kèm nguyên liệu ĐANG CÓ / CẦN, để bấm là biết ngay."""
    ra = []
    mien_bac = int(state.get("chuong", 1) or 1) >= CHUONG_CO_LINH_THACH
    for ct in TL_CONG_THUC:
        phi_bac = 0 if mien_bac else ct["bac"]
        phi_lt = ct.get("linh_thach", 0) if mien_bac else 0
        thieu = []
        can = []
        du = True
        for ten, so in ct["can"].items():
            co = _tl_co(state, ten)
            if co < so:
                du = False
                thieu.append(f"Thiếu {ten} (cần {so}, có {co})")
            can.append({"ten": ten, "can": so, "co": co})
        if mien_bac:
            lt_hien = state.get("linh_thach", 0)
            if lt_hien < phi_lt:
                du = False
                thieu.append(f"Thiếu {phi_lt - lt_hien} linh thạch (cần {phi_lt}, có {lt_hien})")
        elif state["bac"] < phi_bac:
            du = False
            thieu.append(f"Thiếu {phi_bac - state['bac']} bạc (cần {phi_bac}, có {state['bac']})")
        ra.append({**ct, "bac": phi_bac, "bac_hien": phi_bac, "linh_thach": phi_lt, "ti_le": _ti_le_luyen_dan(state, ct), "can_chi_tiet": can, "duoc": du, "ly_do_khoa": "" if du else " · ".join(thieu)})
    return ra


def tl_luyen_dan(state: dict, ma: str) -> dict:
    ct = next((c for c in TL_CONG_THUC if c["ma"] == ma), None)
    if ct is None:
        return {"loi": "Công thức không có"}
    if not _tl_con_ngay(state, ct["ngay"]):
        return {"loi": f"Không đủ ngày (cần {ct['ngay']})"}
    for ten, so in ct["can"].items():
        if _tl_co(state, ten) < so:
            return {"loi": f"Thiếu {ten} (cần {so}, có {_tl_co(state, ten)})"}
    mien_bac = int(state.get("chuong", 1) or 1) >= CHUONG_CO_LINH_THACH
    phi_bac = 0 if mien_bac else ct["bac"]
    phi_lt = ct.get("linh_thach", 0) if mien_bac else 0
    if phi_lt > 0 and state.get("linh_thach", 0) < phi_lt:
        return {"loi": f"Không đủ linh thạch (cần {phi_lt})"}
    if phi_bac > 0 and state["bac"] < phi_bac:
        return {"loi": f"Không đủ bạc (cần {phi_bac})"}
    for ten, so in ct["can"].items():
        _tl_bot(state, ten, so)
    if phi_bac > 0:
        state["bac"] -= phi_bac
    if phi_lt > 0:
        state["linh_thach"] = state.get("linh_thach", 0) - phi_lt
    _tl_ghi(state, f"luyện {ct['ten']}", ct["ngay"])
    ti_le = _ti_le_luyen_dan(state, ct)
    if _tl_ngau(state) * 100 < ti_le:
        # Ra lò thì đan NẰM TRONG TÚI, chưa cộng gì. Phải uống mới có tác dụng
        # (tl_uong) — trước đây ra lò là cộng tu vi ngay, không mang theo được.
        r_pc = _tl_ngau(state) * 100
        pc = "ha" if r_pc < 70 else ("trung" if r_pc < 95 else "thuong")
        _nhan_vat(state, {"ten": ct["ten"], "so": 1, "mo_ta": ct.get("mo_ta", ""), "pham_chat": pc})
        return {"ok": True, "thanh_cong": True,
                "thong_bao": [f"Ra lò {ct['ten']} ({_pc_ten(pc)})! Đan đã vào túi — uống mới có tác dụng."],
                "chi_so": _tl_chi_so(state)}
    if _tl_ngau(state) * 100 < 15:
        ton_thuong = 2 + int(_tl_ngau(state) * 3)
        sl = state["chi_so"]["sinh_luc"]
        sl["hien"] = max(1, sl["hien"] - ton_thuong)
        return {"ok": True, "thanh_cong": False,
                "thong_bao": [f"Nổ lò! Mẻ {ct['ten']} hỏng — mất nguyên liệu, tổn thương {ton_thuong} sinh lực."],
                "chi_so": _tl_chi_so(state)}
    return {"ok": True, "thanh_cong": False,
            "thong_bao": [f"Mẻ {ct['ten']} hỏng — mất nguyên liệu và chi phí."], "chi_so": _tl_chi_so(state)}


def _tl_dan_theo_ten(ten: str) -> dict | None:
    return next((c for c in TL_CONG_THUC if c["ten"] == ten), None)


def tl_uong(state: dict, ten: str, pham_chat: str | None = None) -> dict:
    """Uống đan hoặc ăn đồ phàm nhân trong túi. Món mất, hiệu ứng áp ngay.

    Không chỉ định phẩm thì uống món phẩm THẤP NHẤT — giữ lại đồ quý cho lúc
    cần, thay vì tự tiêu mất món cực phẩm khi người chơi bấm vội.
    """
    ct = _tl_dan_theo_ten(ten)
    if ct is None:
        # Vật phẩm TRUYỆN tặng: không phải đan, không bán ở chợ, nhưng mô tả đã
        # hứa "dùng để hồi phục sinh lực" thì phải dùng được thật.
        vat = next((x for x in TL_VAT_DUNG if ten == x["ten"]), None)
        if vat is not None:
            if _tl_co(state, vat["ten"]) < 1:
                return {"loi": f"Không có {vat['ten']} trong túi"}
            if not vat.get("sinh_luc"):
                return {"loi": f"{vat['ten']} dùng trong trận, không uống được"}
            _tl_bot(state, vat["ten"], 1)
            tb = [f"Dùng {vat['ten']}."] + _ap_hieu_ung(
                state, {"sinh_luc": vat["sinh_luc"]})
            _ghi_nhat_ky(state, f"dùng {vat['ten']}")
            return {"ok": True, "thong_bao": tb, "chi_so": _tl_chi_so(state)}
        # Đồ ăn chợ phàm nhân cũng dùng được — mua về rồi không ăn được thì vô nghĩa.
        do_an = next((h for h in TL_CHO_HANG
                      if h.get("dung") and ten in (h["ten"], h["ma"])), None)
        if do_an is None:
            return {"loi": f"{ten} không phải đan uống được"}
        ten = do_an["ten"]      # cho phép gọi bằng mã hàng, nhưng túi ghi theo tên
        if _tl_co(state, ten) < 1:
            return {"loi": f"Không có {ten} trong túi"}
        _tl_bot(state, ten, 1)
        tb = [f"Dùng {ten}."] + _ap_hieu_ung(state, dict(do_an["dung"]))
        _ghi_nhat_ky(state, f"dùng {ten}")
        return {"ok": True, "thong_bao": tb, "chi_so": _tl_chi_so(state)}
    co = [v for v in state["tui_do"] if v.get("ten") == ten and (v.get("so") or 0) > 0]
    if not co:
        return {"loi": f"Không có {ten} trong túi"}
    if pham_chat is None:
        pham_chat = min(co, key=lambda v: _pc(v.get("pham_chat"))["he_so"]).get("pham_chat")
    if _tl_co(state, ten, pham_chat) < 1:
        return {"loi": f"Không có {ten} {_pc_ten(pham_chat)} trong túi"}
    ct = _dan_theo_ten_va_pham(ten, pham_chat)
    _tl_bot(state, ten, 1, pham_chat)
    hieu = {}
    if "tu_vi" in ct:
        hieu["tu_vi"] = ct["tu_vi"]
    if "sinh_luc" in ct:
        hieu["sinh_luc"] = ct["sinh_luc"]
    tb = [f"Uống {ten} ({ct['pham_chat_ten']})."] + _ap_hieu_ung(state, hieu or None)
    _ghi_nhat_ky(state, f"uống {ten} {ct['pham_chat_ten']}")
    return {"ok": True, "thong_bao": tb, "chi_so": _tl_chi_so(state)}


def tl_dan_uong_duoc(state: dict) -> list[dict]:
    """Đan trong túi uống được, kèm tác dụng để hiện nút."""
    ra = []
    for ct in TL_CONG_THUC:
        for v in state["tui_do"]:
            if v.get("ten") != ct["ten"] or (v.get("so") or 0) <= 0:
                continue
            pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
            that = _dan_theo_ten_va_pham(ct["ten"], pc)
            ra.append({"ten": ct["ten"], "so": v.get("so"), "ma": ct["ma"],
                       "pham_chat": pc, "pham_chat_ten": _pc_ten(pc),
                       "tu_vi": that.get("tu_vi", 0), "sinh_luc": that.get("sinh_luc", 0),
                       "mo_ta": ct.get("mo_ta", "")})
    # Đồ ăn phàm nhân mua ở chợ cũng uống/ăn được — nếu không thì mua về nằm chết.
    for h in TL_CHO_HANG:
        if not h.get("dung"):
            continue
        so = _tl_co(state, h["ten"])
        if so < 1:
            continue
        d = h["dung"]
        ra.append({"ten": h["ten"], "so": so, "ma": h["ma"], "pham_chat": None,
                   "pham_chat_ten": None, "tu_vi": d.get("tu_vi", 0),
                   "sinh_luc": d.get("sinh_luc", 0),
                   "than_niem": d.get("than_niem", 0), "mo_ta": h.get("mo_ta", "")})
    # Vật phẩm truyện tặng hồi sinh lực (Gói thuốc phòng thân). Phù nhặt trong
    # truyện thì vào danh sách phù của trận, không phải danh sách uống.
    for vat in TL_VAT_DUNG:
        if not vat.get("sinh_luc"):
            continue
        so = _tl_co(state, vat["ten"])
        if so < 1:
            continue
        ra.append({"ten": vat["ten"], "so": so, "ma": vat["ten"], "pham_chat": None,
                   "pham_chat_ten": None, "tu_vi": 0, "sinh_luc": vat["sinh_luc"],
                   "than_niem": 0, "mo_ta": vat.get("mo_ta", "")})
    return ra


# Chợ chỉ bán phẩm thấp của đồ TU TIÊN (linh khí trở lên). Thượng phẩm và cực
# phẩm phải SĂN mới có — nếu chợ bán hết thì "đoạt bảo" chẳng còn nghĩa gì, và
# người chơi báo đúng: chợ chương 1-2 toàn đồ phàm nhân, thiếu đồ tu tiên.
# Phàm khí (bậc 1) là đồ phàm nhân, bán đủ bốn phẩm cho ai có tiền.
# Phẩm pháp bảo chợ bày, khoá theo CHƯƠNG (không theo bậc vũ khí — phàm khí bán
# ở chương 2 vẫn phải theo luật của chương 2). Chương 2 mở tới thượng phẩm cho
# đủ bốn loại; cực phẩm vẫn phải SĂN hoặc LUYỆN mới có.
TL_PHAM_CHO = {
    1: ("ha", "trung"),
    2: ("ha", "trung", "thuong"),
}


def _pham_cho_duoc(chuong: int) -> tuple:
    ch = int(chuong or 1)
    return TL_PHAM_CHO.get(ch, tuple(x["ma"] for x in TL_PHAM_CHAT))


def _tien_cua(state: dict, loai_hang: str | None) -> str:
    """Ví nào phải trả cho món hàng này: `"bac"` hay `"linh_thach"`.

    Hàng phàm nhân (bánh nướng, nón lá, gạo) luôn trả bạc — người tu cũng phải
    ăn. Hàng tu tiên (đan, phù lục, pháp bảo, nguyên liệu) trả linh thạch, nhưng
    chỉ từ chương 2: chương 1 người chơi còn là phàm nhân, chợ trấn chỉ biết bạc.
    """
    if loai_hang == "pham_nhan":
        return "bac"
    if int(state.get("chuong") or 1) >= CHUONG_CO_LINH_THACH:
        return "linh_thach"
    return "bac"


def _ten_tien(vi: str) -> str:
    return "linh thạch" if vi == "linh_thach" else "bạc"


def _so_tien(state: dict, vi: str) -> int:
    return int(state.get(vi) or 0)


def _tru_tien(state: dict, vi: str, so: int) -> None:
    state[vi] = max(0, _so_tien(state, vi) - so)


def _cong_tien(state: dict, vi: str, so: int) -> None:
    state[vi] = _so_tien(state, vi) + so


def _pham_tieu_hao(state: dict) -> tuple:
    """Phẩm đan/phù lục bày bán. Rỗng nghĩa là chợ KHÔNG bán loại đó.

    Đan dược và phù lục là đồ tu tiên, không phải thứ bán ở chợ thị trấn phàm
    nhân: chương 1 người chơi vẫn là phàm nhân, chợ chỉ có lương thực, thuốc
    hoang, đồ rèn. Muốn đan thì phải LUYỆN (có nguyên liệu săn được) — đó là
    đường chơi, không phải thiếu sót.

    Chương 2 là Thái Nam Tiểu Hội, lần đầu chạm giới tu tiên: bày hạ phẩm.
    """
    ch = int(state.get("chuong") or 1)
    if ch <= 1:
        return ()
    if ch == 2:
        # Phường thị chương 2 mở thêm thượng phẩm cho cả bốn loại. Cực phẩm
        # vẫn chỉ có từ săn boss/luyện đan, không bán.
        return ("ha", "trung", "thuong")
    return tuple(x["ma"] for x in TL_PHAM_CHAT)


def _tran_vu_khi(state: dict) -> int:
    """Bậc vũ khí cao nhất chương hiện tại cho phép (chợ bán, yêu thú rơi)."""
    return TL_TRAN_VU_KHI.get(int(state.get("chuong") or 1), 4)


def _vu_khi_hop(state: dict, pb: dict) -> bool:
    return int(pb.get("cap") or 1) <= _tran_vu_khi(state)


def _mo_ta_chi_so(pb: dict) -> str:
    """Chỉ số một pháp bảo thành câu ngắn, để người chơi biết nó mạnh ở đâu."""
    NHAN = {"tan_cong": "tấn công", "phong_thu": "phòng thủ", "xuyen_giap": "xuyên giáp",
            "toc_do": "tốc độ", "bao_kich": "bạo kích", "chi_mang": "chí mạng"}
    phan = [f"+{pb[k]} {NHAN[k]}" for k in NHAN if pb.get(k)]
    return ", ".join(phan) if phan else "không cộng chỉ số"


def _ti_le_neu_mac(state: dict, pb: dict, pham_chat: str) -> int | None:
    """Tỉ lệ thắng tà tu NẾU mặc món này — để người chơi so trước khi đổi đồ.

    Cùng bậc, cùng phẩm mà tỉ lệ thắng chênh rất xa (bạo kích và tốc độ quyết
    định), mà bảng chỉ số không cho thấy điều đó. Trả None khi không mặc được.
    """
    if not _vu_khi_hop(state, pb):
        return None
    truoc = dict(state.get("trang_bi") or {})
    state["trang_bi"] = {"phap_bao": pb["ma"], "pham_chat": _pc(pham_chat)["ma"]}
    try:
        return tl_ta_tu_ti_le(state)
    finally:
        state["trang_bi"] = truoc


def tl_phap_bao_co(state: dict) -> list[dict]:
    """Pháp bảo trong túi, MỖI PHẨM CHẤT MỘT DÒNG.

    Trước đây mỗi tên chỉ trả một dòng, nên hai Thạch Giáp Thuẫn hạ phẩm và cực
    phẩm bị gộp làm một — người chơi không thấy mình đang có hai món khác nhau.
    """
    bp = state.get("trang_bi") or {}
    ra = []
    for pb in TL_PHAP_BAO:
        for v in state["tui_do"]:
            if v.get("ten") != pb["ten"] or (v.get("so") or 0) <= 0:
                continue
            pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
            chi = _chi_so_vat(pb["ten"], pc)
            dang_mac = bp.get("phap_bao") == pb["ma"] and (bp.get("pham_chat") or TL_PHAM_CHAT_MAC) == pc
            ra.append({
                "ma": pb["ma"], "ten": pb["ten"], "he": pb.get("he"),
                "cap": pb.get("cap"), "cap_ten": TL_BAC_VU_KHI.get(pb.get("cap"), "?"),
                "pham_chat": pc, "pham_chat_ten": _pc_ten(pc),
                "so": v.get("so"), "dang_mac": dang_mac,
                "mo_ta": pb.get("mo_ta", ""),
                "chi_so": {k: chi.get(k) for k in
                           ("tan_cong", "phong_thu", "bao_kich", "chi_mang", "xuyen_giap", "toc_do")
                           if chi.get(k)},
                "gia_ban": _gia_theo_pham(pb["gia"], pc),
                "ti_le_thang": _ti_le_neu_mac(state, pb, pc),
            })
    ra.sort(key=lambda x: (x["cap"], -_pc(x["pham_chat"])["he_so"]))
    return ra


def tl_mac(state: dict, ma: str, pham_chat: str | None = None) -> dict:
    """Mặc pháp bảo theo mã + phẩm chất. Mã rỗng = tháo ra.

    Không truyền `pham_chat` thì mặc món phẩm CAO NHẤT đang có — người chơi bấm
    một lần là được đồ tốt nhất, khỏi phải tự so.
    """
    bp = state.setdefault("trang_bi", {})
    if not ma:
        bp["phap_bao"] = None
        bp["pham_chat"] = None
        return {"ok": True, "thong_bao": ["Đã tháo pháp bảo"], "chi_so": _tl_chi_so(state)}
    pb = next((x for x in TL_PHAP_BAO if x["ma"] == ma), None)
    if pb is None:
        return {"loi": "Pháp bảo không có"}
    if not _vu_khi_hop(state, pb):
        return {"loi": f"{pb['ten']} là {TL_BAC_VU_KHI.get(pb['cap'], 'đồ cao cấp')} — "
                       f"cảnh giới hiện tại chưa dùng được, phải sang chương sau"}
    co = [v for v in state["tui_do"] if v.get("ten") == pb["ten"] and (v.get("so") or 0) > 0]
    if not co:
        return {"loi": f"Không có {pb['ten']} trong túi"}
    if pham_chat is None:
        pham_chat = max(co, key=lambda v: _pc(v.get("pham_chat"))["he_so"]).get("pham_chat")
    if _tl_co(state, pb["ten"], pham_chat) < 1:
        return {"loi": f"Không có {pb['ten']} {_pc_ten(pham_chat)} trong túi"}
    bp["phap_bao"] = ma
    bp["pham_chat"] = _pc(pham_chat)["ma"]
    _ghi_nhat_ky(state, f"mặc {pb['ten']} {_pc_ten(pham_chat)}")
    return {"ok": True,
            "thong_bao": [f"Đã mặc {pb['ten']} ({_pc_ten(pham_chat)})"],
            "chi_so": _tl_chi_so(state)}


def tl_phap_bao_dang_mac(state: dict) -> dict | None:
    ma = (state.get("trang_bi") or {}).get("phap_bao")
    if not ma:
        return None
    return next((dict(x) for x in TL_PHAP_BAO if x["ma"] == ma), None)


def _trang_bi(state: dict) -> dict:
    """Bốn ô trang bị. Bản lưu cũ chỉ có `phap_bao`; các ô mới mặc định rỗng."""
    bp = state.setdefault("trang_bi", {})
    for k in ("phap_bao", "giap", "bua", "dan"):
        bp.setdefault(k, None)
    for k in ("pham_chat", "giap_pham_chat", "bua_pham_chat", "dan_pham_chat"):
        bp.setdefault(k, None)
    return bp


def tl_giap_co(state: dict) -> list[dict]:
    """Giáp trong túi, mỗi phẩm một dòng — cùng kiểu với `tl_phap_bao_co`."""
    bp = _trang_bi(state)
    ra = []
    for g in TL_GIAP:
        for v in state["tui_do"]:
            if v.get("ten") != g["ten"] or (v.get("so") or 0) <= 0:
                continue
            pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
            chi = _chi_so_giap(g["ten"], pc)
            dang_mac = bp.get("giap") == g["ma"] and (bp.get("giap_pham_chat") or TL_PHAM_CHAT_MAC) == pc
            ra.append({
                "ma": g["ma"], "ten": g["ten"], "so": v.get("so"),
                "pham_chat": pc, "pham_chat_ten": _pc_ten(pc),
                "dang_mac": dang_mac, "mo_ta": g.get("mo_ta", ""),
                "chi_so": {k: chi.get(k) for k in ("sinh_luc", "phong_thu", "toc_do")
                           if chi.get(k)},
                "gia_ban": _gia_theo_pham(g["gia"], pc),
            })
    return ra


def tl_bua_co(state: dict) -> list[dict]:
    """Bùa trong túi để chọn cho trận tới. Chọn xong vẫn nằm trong túi tới khi đánh."""
    bp = _trang_bi(state)
    ra = []
    for ph in TL_PHU_LUC:
        for v in state["tui_do"]:
            if v.get("ten") != ph["ten"] or (v.get("so") or 0) <= 0:
                continue
            pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
            that = _phu_theo_ten_va_pham(ph["ten"], pc)
            dang_chon = bp.get("bua") == ph["ma"] and (bp.get("bua_pham_chat") or TL_PHAM_CHAT_MAC) == pc
            ra.append({
                "ma": ph["ma"], "ten": ph["ten"], "so": v.get("so"),
                "pham_chat": pc, "pham_chat_ten": _pc_ten(pc),
                "dang_chon": dang_chon, "sat_thuong": that["sat_thuong"],
                "he": ph.get("he"), "mo_ta": ph.get("mo_ta", ""),
                "gia_ban": _gia_theo_pham(ph["gia"], pc),
            })
    return ra


def tl_dan_tran_co(state: dict) -> list[dict]:
    """Đan tiếp sức trong túi (đan có hồi sinh lực), mỗi phẩm một dòng."""
    bp = _trang_bi(state)
    ra = []
    for ct in TL_CONG_THUC:
        if not ct.get("sinh_luc"):
            continue
        for v in state["tui_do"]:
            if v.get("ten") != ct["ten"] or (v.get("so") or 0) <= 0:
                continue
            pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
            that = _dan_theo_ten_va_pham(ct["ten"], pc)
            dang_chon = bp.get("dan") == ct["ma"] and (bp.get("dan_pham_chat") or TL_PHAM_CHAT_MAC) == pc
            ra.append({
                "ma": ct["ma"], "ten": ct["ten"], "so": v.get("so"),
                "pham_chat": pc, "pham_chat_ten": _pc_ten(pc),
                "dang_chon": dang_chon, "sinh_luc": that["sinh_luc"],
                "mo_ta": ct.get("mo_ta", ""),
                "gia_ban": _gia_theo_pham(ct["gia"], pc),
            })
    return ra


def tl_mac_o(state: dict, o: str, ma: str | None, pham_chat: str | None = None) -> dict:
    """Mặc/chọn một trong bốn ô: phap_bao, giap, bua, dan. Mã rỗng = bỏ chọn."""
    if o == "phap_bao":
        return tl_mac(state, ma, pham_chat)
    bp = _trang_bi(state)
    if not ma:
        bp[o] = None
        bp[o + "_pham_chat"] = None
        return {"ok": True, "thong_bao": ["Đã bỏ chọn"], "chi_so": _tl_chi_so(state)}
    if o == "giap":
        g = next((x for x in TL_GIAP if x["ma"] == ma), None)
        if g is None:
            return {"loi": "Giáp không có"}
        ten = g["ten"]
    elif o == "bua":
        g = next((x for x in TL_PHU_LUC if x["ma"] == ma), None)
        if g is None:
            return {"loi": "Bùa không có"}
        ten = g["ten"]
    elif o == "dan":
        g = next((x for x in TL_CONG_THUC if x["ma"] == ma and x.get("sinh_luc")), None)
        if g is None:
            return {"loi": "Đan không có"}
        ten = g["ten"]
    else:
        return {"loi": "Ô trang bị không có"}
    if _tl_co(state, ten, pham_chat) < 1:
        return {"loi": f"Không có {ten} trong túi"}
    if pham_chat is None:
        pham_chat = max((v for v in state["tui_do"] if v.get("ten") == ten),
                        key=lambda v: _pc(v.get("pham_chat"))["he_so"]).get("pham_chat")
    bp[o] = ma
    bp[o + "_pham_chat"] = _pc(pham_chat)["ma"]
    _ghi_nhat_ky(state, f"chọn {ten} {_pc_ten(pham_chat)}")
    return {"ok": True, "thong_bao": [f"Đã chọn {ten} ({_pc_ten(pham_chat)})"],
            "chi_so": _tl_chi_so(state)}


def _tieu_hao_o(state: dict, o: str) -> dict | None:
    """Lấy món trong ô bùa/đan, trừ 1 khỏi túi và xoá ô. Không có thì trả None."""
    bp = _trang_bi(state)
    ma = bp.get(o)
    if not ma:
        return None
    pc = bp.get(o + "_pham_chat")
    if o == "bua":
        g = next((x for x in TL_PHU_LUC if x["ma"] == ma), None)
        if g is None or _tl_co(state, g["ten"], pc) < 1:
            bp[o] = None
            bp[o + "_pham_chat"] = None
            return None
        that = _phu_theo_ten_va_pham(g["ten"], pc)
        _tl_bot(state, g["ten"], 1, pc)
        bp[o] = None
        bp[o + "_pham_chat"] = None
        return that
    if o == "dan":
        g = next((x for x in TL_CONG_THUC if x["ma"] == ma and x.get("sinh_luc")), None)
        if g is None or _tl_co(state, g["ten"], pc) < 1:
            bp[o] = None
            bp[o + "_pham_chat"] = None
            return None
        that = _dan_theo_ten_va_pham(g["ten"], pc)
        _tl_bot(state, g["ten"], 1, pc)
        bp[o] = None
        bp[o + "_pham_chat"] = None
        return that
    return None


def tl_cho(state: dict) -> list[dict]:
    """Hàng chợ: nguyên liệu, đồ ăn, và pháp bảo bán sẵn."""
    # Luật cảnh giới: chợ không bày món vượt trần hiệu dụng (trần chương, và
    # cảnh giới người chơi — xem `_tran_canh_gioi_hieu_dung`).
    ra = [dict(h) for h in TL_CHO_HANG if _hop_canh_gioi(h, state)]
    for _h in ra:
        _h["tien"] = _tien_cua(state, _h.get("loai_hang"))
    # Giáp: cùng luật phẩm với vũ khí. Chương 2 mở tới thượng phẩm.
    for g in TL_GIAP:
        if not _hop_canh_gioi(g, state):
            continue
        for pc in [x for x in TL_PHAM_CHAT if x["ma"] in _pham_cho_duoc(state.get("chuong"))]:
            chi = _chi_so_giap(g["ten"], pc["ma"])
            ra.append({"ma": g["ma"] + "|" + pc["ma"], "ma_goc": g["ma"],
                       "ten": g["ten"], "gia": _gia_theo_pham(g["gia"], pc["ma"]), "so": 1,
                       "mo_ta": g["mo_ta"], "la_giap": True,
                       "loai_hang": "giap",
                       "canh_gioi_can": _canh_gioi_goc(g.get("canh_gioi_can")),
                       "pham_chat": pc["ma"], "pham_chat_ten": pc["ten"],
                       "tien": _tien_cua(state, "giap"),
                       "chi_so": {k: chi.get(k) for k in ("sinh_luc", "phong_thu", "toc_do")
                                  if chi.get(k)}})
    # Đan và phù lục: chỉ bày khi chợ vùng này có bán (xem `_pham_tieu_hao`).
    for _ds, _loai in ((TL_CONG_THUC, "dan"), (TL_PHU_LUC, "phu_luc")):
        for _m in [x for x in _ds if _hop_canh_gioi(x, state)]:
            for _pcx in [x for x in TL_PHAM_CHAT if x["ma"] in _pham_tieu_hao(state)]:
                _that = _nhan_chi_so(_m, _pcx["ma"], _CS_TIEU_HAO)
                _hieu = {k: _that.get(k) for k in ("tu_vi", "sinh_luc", "sat_thuong")
                         if _that.get(k)}
                ra.append({"ma": _m["ma"] + "|" + _pcx["ma"], "ma_goc": _m["ma"],
                           "ten": _m["ten"],
                           "gia": _gia_theo_pham(_m.get("gia") or 0, _pcx["ma"]) or 1,
                           "so": 1, "mo_ta": _m.get("mo_ta", ""),
                           "la_phap_bao": False, "loai_hang": _loai,
                           "canh_gioi_can": _canh_gioi_goc(_m.get("canh_gioi_can")),
                           "pham_chat": _pcx["ma"], "pham_chat_ten": _pcx["ten"],
                           "tien": _tien_cua(state, _loai),
                           "chi_so": _hieu})
    for pb in TL_PHAP_BAO:
        # Chợ vùng nào bán đồ vùng đó: chương 1 chỉ pháp khí, chương 2 thêm đồ
        # mạnh hơn nhưng vẫn trong trần cảnh giới của chương.
        if not _vu_khi_hop(state, pb) or not _hop_canh_gioi(pb, state):
            continue
        # Đồ phàm nhân bày đủ bốn phẩm; đồ tu tiên chỉ phẩm thấp, phẩm cao phải săn.
        for pc in [x for x in TL_PHAM_CHAT if x["ma"] in _pham_cho_duoc(state.get("chuong"))]:
            chi = _chi_so_vat(pb["ten"], pc["ma"])
            ra.append({"ma": pb["ma"] + "|" + pc["ma"], "ma_goc": pb["ma"],
                       "ten": pb["ten"], "gia": _gia_theo_pham(pb["gia"], pc["ma"]), "so": 1,
                       "mo_ta": pb["mo_ta"], "la_phap_bao": True, "cap": pb["cap"],
                       "loai_hang": "phap_bao",
                       "bac_ten": TL_BAC_VU_KHI.get(pb["cap"], "?"),
                       "canh_gioi_can": _canh_gioi_goc(pb.get("canh_gioi_can")),
                       "pham_chat": pc["ma"], "pham_chat_ten": pc["ten"],
                       "tien": _tien_cua(state, "phap_bao"),
                       "chi_so": {k: chi.get(k) for k in
                                  ("tan_cong", "phong_thu", "bao_kich", "chi_mang",
                                   "xuyen_giap", "toc_do") if chi.get(k)}})
    return ra


def tl_mua(state: dict, ma: str) -> dict:
    """Mua hàng chợ. Mã pháp bảo có dạng `ma|pham_chat` (ví dụ `loi_dinh_chuy|cuc`)."""
    ma_goc, _, pc = str(ma).partition("|")
    pc = pc or None
    hang = next((h for h in TL_CHO_HANG if h["ma"] == ma_goc), None)
    if hang is not None:
        if not _hop_canh_gioi(hang, state):
            return {"loi": f"{hang['ten']} là đồ {_canh_gioi_goc(hang.get('canh_gioi_can'))} — "
                           f"chương này chưa với tới"}
        hang = dict(hang)
    if hang is None:
        # Chợ BÀY BÁN pháp bảo (tl_cho gắn chúng vào), nhưng trước đây tl_mua chỉ
        # tra TL_CHO_HANG nên bấm mua là báo "Món này không bán" — bày mà không bán được.
        pb = next((x for x in TL_PHAP_BAO if x["ma"] == ma_goc), None)
        if pb is not None:
            # Luật cảnh giới đứng TRƯỚC luật bậc: Luyện Khí không mua được linh khí
            # của Trúc Cơ, dù sang chương nào đi nữa.
            if not _hop_canh_gioi(pb, state):
                return {"loi": f"{pb['ten']} là {TL_BAC_VU_KHI.get(pb['cap'], 'đồ cao cấp')} "
                               f"của {_canh_gioi_goc(pb.get('canh_gioi_can'))} kỳ — "
                               f"cảnh giới hiện tại chưa dùng được"}
            if not _vu_khi_hop(state, pb):
                return {"loi": f"Chợ vùng này không bán {pb['ten']} — "
                               f"đó là {TL_BAC_VU_KHI.get(pb['cap'], 'đồ cao cấp')}, "
                               f"phải sang chương sau"}
            pc = _pc_mua(pc, _pham_cho_duoc(state.get("chuong")))
            # Chợ bậc này không bày phẩm đó (thượng/cực phẩm của linh khí) — phải
            # săn boss mới có. Chặn ở đây chứ không chỉ ẩn khỏi danh sách.
            if pc not in _pham_cho_duoc(state.get("chuong")):
                return {"loi": f"Chợ chỉ bán {pb['ten']} phẩm thấp — "
                               f"muốn {_pc_ten(pc)} thì phải săn yêu vương mà đoạt"}
            hang = {"ma": pb["ma"], "ten": pb["ten"], "gia": _gia_theo_pham(pb["gia"], pc),
                    "so": 1, "pham_chat": pc}
    if hang is None:
        g = next((x for x in TL_GIAP if x["ma"] == ma_goc), None)
        if g is not None:
            if not _hop_canh_gioi(g, state):
                return {"loi": f"{g['ten']} là đồ {_canh_gioi_goc(g.get('canh_gioi_can'))} — "
                               f"chương này chưa với tới"}
            pc = _pc_mua(pc, _pham_cho_duoc(state.get("chuong")))
            if pc not in _pham_cho_duoc(state.get("chuong")):
                return {"loi": f"Phường thị chỉ bán {g['ten']} tới thượng phẩm — "
                               f"muốn {_pc_ten(pc)} thì phải săn yêu vương mà đoạt"}
            hang = {"ma": g["ma"], "ten": g["ten"], "gia": _gia_theo_pham(g["gia"], pc),
                    "so": 1, "pham_chat": pc, "loai_hang": "giap"}
    if hang is None:
        # Đan và phù lục cũng bày bán theo phẩm — trước đây phù lục không có cách
        # nào kiếm ra nên người chơi chỉ thấy chúng trong bảng dữ liệu.
        for _ds in (TL_CONG_THUC, TL_PHU_LUC):
            m = next((x for x in _ds if x["ma"] == ma_goc), None)
            if m is not None and not _hop_canh_gioi(m, state):
                return {"loi": f"{m['ten']} là đồ {_canh_gioi_goc(m.get('canh_gioi_can'))} — "
                               f"chương này chưa với tới"}
            if m is not None:
                cho_phep = _pham_tieu_hao(state)
                pc = _pc_mua(pc, cho_phep)
                if not cho_phep:
                    return {"loi": f"Chợ thị trấn này không bán {m['ten']} — "
                                   f"đan dược, phù lục là đồ tu tiên, phải tự luyện "
                                   f"hoặc săn mà kiếm"}
                if pc not in cho_phep:
                    return {"loi": f"Chợ vùng này chỉ bán {m['ten']} phẩm thấp — "
                                   f"muốn {_pc_ten(pc)} thì phải luyện hoặc săn mà kiếm"}
                hang = {"ma": m["ma"], "ten": m["ten"],
                        "gia": _gia_theo_pham(m.get("gia") or 1, pc), "so": 1,
                        "pham_chat": pc}
                break
    if hang is None:
        return {"loi": "Món này không bán"}
    if not _tl_con_ngay(state, TL_VIEC["cho"]["ngay"]):
        return {"loi": "Không đủ ngày"}
    vi = _tien_cua(state, hang.get("loai_hang"))
    if _so_tien(state, vi) < hang["gia"]:
        return {"loi": f"Không đủ {_ten_tien(vi)} (cần {hang['gia']}, có {_so_tien(state, vi)})"}
    _tru_tien(state, vi, hang["gia"])
    _tl_ghi(state, f"mua {hang['ten']}", TL_VIEC["cho"]["ngay"])
    vat = {"ten": hang["ten"], "so": hang["so"]}
    if hang.get("pham_chat"):
        vat["pham_chat"] = hang["pham_chat"]
    _ap_hieu_ung(state, {"them_vat": [vat]})
    tb = []
    return {"ok": True, "thong_bao": [f"Mua {hang['ten']} (-{hang['gia']} {_ten_tien(vi)})"] + tb,
            "chi_so": _tl_chi_so(state)}


def _vi_ban(state: dict, ten: str) -> str:
    """Ví nhận tiền khi BÁN một món: hàng phàm nhân trả bạc, còn lại trả linh thạch.

    Nguyên liệu săn được (nanh sói, mật xà, linh thảo) là hàng tu tiên — bán ở
    chợ Thái Nam phải thu linh thạch, đúng câu "người ta không mua bán bằng bạc".
    """
    if any(h["ten"] == ten and h.get("loai_hang") == "pham_nhan" for h in TL_CHO_HANG):
        return "bac"
    return _tien_cua(state, None)


def tl_ban(state: dict, ten: str, so: int = 1, pham_chat: str | None = None) -> dict:
    """Bán nguyên liệu hoặc đan dược lấy tiền.

    Chợ trước đây chỉ bán ra, nên mọi thứ săn được đều nằm chết trong túi: người
    chơi có 20 nanh sói mà không có bạc để mua linh thảo luyện đan. Đó là ngõ cụt
    kinh tế, không phải chuyện cân bằng.
    """
    so = max(1, int(so or 1))
    if state.get("ket_thuc"):
        return {"loi": "Chương đã khép lại — không tu luyện được nữa"}
    gia_goc = TL_BAN_GIA.get(ten)
    if gia_goc is None:
        return {"loi": f"Chợ không thu {ten}"}
    if not _tl_con_ngay(state, TL_VIEC["cho"]["ngay"]):
        return {"loi": "Không đủ ngày"}
    co = _tl_co(state, ten, pham_chat)
    if co < so:
        return {"loi": f"Không đủ {ten} (cần {so}, có {co})"}
    # Bán đồ ĐANG MẶC thì chỉ số mất ngay. Trước đây trang_bi vẫn giữ mã cũ nên
    # người chơi bán đồ lấy bạc mà vẫn được cộng chỉ số — ăn gian vô hạn.
    bp = state.get("trang_bi") or {}
    dang_mac = next((x for x in TL_PHAP_BAO if x["ma"] == bp.get("phap_bao")), None)
    thao = ""
    if dang_mac and dang_mac["ten"] == ten and _tl_co(state, ten, bp.get("pham_chat")) <= so:
        bp["phap_bao"] = None
        bp["pham_chat"] = None
        thao = f" (đã tháo {ten} đang mặc)"
    dang_giap = next((x for x in TL_GIAP if x["ma"] == bp.get("giap")), None)
    if dang_giap and dang_giap["ten"] == ten and _tl_co(state, ten, bp.get("giap_pham_chat")) <= so:
        bp["giap"] = None
        bp["giap_pham_chat"] = None
        thao += f" (đã tháo {ten} đang mặc)"
    don_gia = _gia_ban(gia_goc, pham_chat)
    tien = int(don_gia * so)
    if tien < 1:
        return {"loi": f"Chợ chỉ thu {ten} theo lô 10 món (10 món = 1 linh thạch)"}
    _tl_ghi(state, f"bán {ten} x{so}", TL_VIEC["cho"]["ngay"])
    _tl_bot(state, ten, so, pham_chat)
    vi = _vi_ban(state, ten)
    _cong_tien(state, vi, tien)
    return {"ok": True, "thong_bao": [f"Bán {ten} x{so} (+{tien} {_ten_tien(vi)}){thao}"],
            "chi_so": _tl_chi_so(state)}


def tl_vat_chi_tiet(state: dict, ten: str, pham_chat: str | None = None) -> dict:
    """Thông tin đầy đủ của MỘT vật phẩm để người chơi bấm vào xem.

    Gồm: nó là gì, dùng làm gì, đang mặc hay không, chỉ số, giá bán. Người chơi
    trước đây chỉ thấy một cái tên trơ trọi, không biết món đó để làm gì.
    """
    if not ten:
        return {"loi": "Không có vật phẩm"}
    bp = state.get("trang_bi") or {}
    v = next((x for x in state.get("tui_do", []) if x.get("ten") == ten
              and (pham_chat is None or (x.get("pham_chat") or TL_PHAM_CHAT_MAC) == pham_chat)), None)
    if v is None:
        return {"loi": f"Không có {ten} trong túi"}

    ra = {"ten": ten, "so": v.get("so") or 0, "pham_chat": v.get("pham_chat"),
          "pham_chat_ten": _pc_ten(v.get("pham_chat")) if v.get("pham_chat") else None,
          "trang_thai": v.get("trang_thai"), "dang_mac": False,
          "loai": "khác", "cong_dung": "", "chi_so": {}, "gia_ban": None, "dung_duoc": []}

    pb = next((x for x in TL_PHAP_BAO if x["ten"] == ten), None)
    if pb:
        pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
        chi = _chi_so_vat(ten, pc)
        ra.update({
            "loai": "phap_bao", "cap": pb.get("cap"),
            "cap_ten": TL_BAC_VU_KHI.get(pb.get("cap"), "?"),
            "he": pb.get("he"), "mo_ta": pb.get("mo_ta", ""),
            "cong_dung": "Mặc để cộng chỉ số khi đánh. Chỉ mặc được MỘT món.",
            "chi_so": {k: chi.get(k) for k in
                       ("tan_cong", "phong_thu", "bao_kich", "chi_mang", "xuyen_giap", "toc_do")
                       if chi.get(k)},
            "gia_ban": _gia_theo_pham(pb["gia"], pc),
            "dang_mac": bp.get("phap_bao") == pb["ma"] and
                        (bp.get("pham_chat") or TL_PHAM_CHAT_MAC) == pc,
            "dung_duoc": ["mặc"],
        })
        if not _vu_khi_hop(state, pb):
            ra["dung_duoc"] = []
            ra["khoa"] = (f"{TL_BAC_VU_KHI.get(pb['cap'], 'đồ cao cấp')} — "
                          f"cảnh giới hiện tại chưa dùng được")
        return ra

    g = next((x for x in TL_GIAP if x["ten"] == ten), None)
    if g:
        pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
        chi = _chi_so_giap(ten, pc)
        ra.update({
            "loai": "giap", "mo_ta": g.get("mo_ta", ""),
            "cong_dung": "Mặc vào ô Giáp để cộng máu và phòng thủ khi đánh.",
            "chi_so": {k: chi.get(k) for k in ("sinh_luc", "phong_thu", "toc_do")
                       if chi.get(k)},
            "gia_ban": _gia_theo_pham(g["gia"], pc),
            "dang_mac": bp.get("giap") == g["ma"] and
                        (bp.get("giap_pham_chat") or TL_PHAM_CHAT_MAC) == pc,
            "dung_duoc": ["mặc"],
        })
        return ra

    ct = _tl_dan_theo_ten(ten)
    if ct:
        pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
        that = _dan_theo_ten_va_pham(ten, pc)
        goc = {k: ct[k] for k in ("tu_vi", "sinh_luc") if ct.get(k)}
        ra.update({
            "loai": "dan", "mo_ta": ct.get("mo_ta", ""),
            "cong_dung": f"Uống để nhận hiệu ứng ngay, không tốn ngày. "
                          f"{_pc_ten(pc)} cho hiệu ứng mạnh hơn.",
            "chi_so": {k: that[k] for k in ("tu_vi", "sinh_luc") if that.get(k)},
            "gia_ban": _gia_theo_pham(TL_BAN_GIA.get(ten) or 1, pc),
            "dung_duoc": ["uống"],
        })
        if goc != ra["chi_so"]:
            ra["chi_so_goc"] = goc
        return ra

    phu = next((x for x in TL_PHU_LUC if x["ten"] == ten), None)
    if phu:
        pc = v.get("pham_chat") or TL_PHAM_CHAT_MAC
        that = _phu_theo_ten_va_pham(ten, pc)
        ra.update({
            "loai": "phu_luc", "he": phu.get("he"), "mo_ta": phu.get("mo_ta", ""),
            "cong_dung": "Chọn ở ô Bùa trước khi đánh: cộng sát thương đòn đầu, dùng là mất.",
            "chi_so": {"sat_thuong": that.get("sat_thuong")},
            "gia_ban": _gia_theo_pham(TL_BAN_GIA.get(ten) or 1, pc),
            "dung_duoc": ["chọn cho trận tới"],
        })
        if that.get("sat_thuong") != phu.get("sat_thuong"):
            ra["chi_so_goc"] = {"sat_thuong": phu.get("sat_thuong")}
        return ra

    vat = next((x for x in TL_VAT_DUNG if x["ten"] == ten), None)
    if vat is not None and vat.get("sinh_luc"):
        ra.update({"loai": "vat_dung", "mo_ta": vat.get("mo_ta", ""),
                   "cong_dung": vat["mo_ta"], "chi_so": {"sinh_luc": vat["sinh_luc"]},
                   "gia_ban": None, "dung_duoc": ["uống"]})
        return ra
    if vat is not None:
        ra.update({"loai": "vat_dung", "mo_ta": vat.get("mo_ta", ""),
                   "he": vat.get("he"),
                   "cong_dung": "Chọn ở ô Phù lục trước khi đánh — cộng sát thương "
                                "một trận, dùng là mất.",
                   "chi_so": {"sat_thuong": vat["sat_thuong"]},
                   "gia_ban": None, "dung_duoc": ["chọn cho trận tới"]})
        return ra
    cot = next((x for x in TL_VAT_COT_TRUYEN if x["ten"] == ten), None)
    if cot is not None:
        ra.update({"cong_dung": cot["cong_dung"], "loai": "cot_truyen",
                   "gia_ban": None, "dung_duoc": []})
        return ra
    ra.update({"cong_dung": "Nguyên liệu — bán lấy linh thạch hoặc dùng để luyện đan.",
               "gia_ban": TL_BAN_GIA.get(ten), "dung_duoc": ["bán"]})
    ra["tien_ban"] = _vi_ban(state, ten)
    return ra

def tl_vut_bo(state: dict, ten: str, so: int | None = None, pham_chat: str | None = None) -> dict:
    """Vứt bỏ vật phẩm khỏi túi (không tốn ngày, không cộng tiền)."""
    pc = pham_chat or None
    if not state.get("tui_do"):
        return {"loi": f"Không có {ten} trong túi"}
    hien_co = _tl_co(state, ten, pc)
    if hien_co <= 0:
        return {"loi": f"Không có {ten} trong túi"}
    if so is None:
        so_vut = hien_co
    else:
        try:
            so_vut = int(so)
        except (TypeError, ValueError):
            so_vut = hien_co
        so_vut = max(1, min(hien_co, so_vut))
    _tl_bot(state, ten, so_vut, pc)
    return {"thong_bao": [f"Đã vứt bỏ {so_vut} {ten}"]}


def tl_ban_duoc(state: dict) -> list[dict]:
    """Những thứ trong túi mà chợ thu, kèm giá — để giao diện hiện trước khi bấm."""
    ra = []
    for v in state.get("tui_do", []):
        ten, so = v.get("ten"), v.get("so") or 0
        gia_goc = TL_BAN_GIA.get(ten)
        if gia_goc is not None and so > 0:
            pc = v.get("pham_chat")
            gia_don_vi = _gia_ban(gia_goc, pc)
            if 0 < gia_don_vi < 1:
                buoc = math.ceil(1 / gia_don_vi)
                gia = _lam_tron(gia_don_vi * buoc)
            else:
                buoc = 1
                gia = int(gia_don_vi)
            ra.append({"ten": ten, "so": so, "gia": gia, "buoc": buoc,
                       "tien": _vi_ban(state, ten),
                       "pham_chat": pc, "pham_chat_ten": _pc_ten(pc) if pc else None})
    return ra


def _cong_phap_cong(state: dict) -> dict:
    """Cộng dồn hiệu ứng công pháp. Bản Python chưa có hệ kỹ năng đầy đủ như bản
    JS (bảng công pháp nằm bên đó), nên ở đây trả 0 — giữ đúng chữ ký để hai bản
    gọi cùng một hàm."""
    return {"linh_luc": 0, "the_luc": 0, "sinh_luc": 0, "than_niem": 0, "tu_vi_pct": 0}


def _hoi_tai_nguyen(state: dict, phan_tram: float) -> list[str]:
    """Hồi linh lực/thể lực theo % tối đa. Trả các dòng thông báo đã đổi."""
    eff = _cs_hieu_dung(state)
    tb = []
    for khoa, ten in (("linh_luc", "Linh lực"), ("the_luc", "Thể lực")):
        o = state["chi_so"].get(khoa)
        if not o:
            continue
        mx = max(o["max"], (eff.get(khoa) or {}).get("max") or 0)
        cu = o["hien"]
        o["hien"] = min(mx, o["hien"] + max(1, _lam_tron(mx * phan_tram / 100)))
        if o["hien"] != cu:
            tb.append(f"{ten} +{o['hien'] - cu}")
    return tb


def tl_be_quan(state: dict, so_ngay: int) -> dict:
    """Bế quan: đả tọa liên tục N ngày, tự dừng khi chạm trần hoặc sắp cạn thọ."""
    if _da_chet(state):
        return {"loi": "Đã tọa hóa — không tu luyện được nữa"}
    so_ngay = max(1, int(so_ngay or 1))
    goc = _tu_vi_da_toa(state)
    cp = _cong_phap_cong(state)
    moi_ngay = goc + _lam_tron(goc * cp.get("tu_vi_pct", 0) / 100)
    tb = []
    da = 0
    tu_vi = 0
    for _ in range(so_ngay):
        if _da_chet(state):
            break
        tran = _tran_canh_gioi(state)
        if tran and state["canh_gioi"] == tran and state["tu_vi"]["hien"] >= state["tu_vi"]["max"]:
            tb.append(f"Đã chạm trần chương này ({tran}) — dừng bế quan")
            break
        if _nam_con(state) <= CANH_BAO_THO_NAM:
            tb.append(f"⚠ Chỉ còn {_nam_con(state):.1f} năm thọ nguyên — dừng bế quan")
            break
        _tl_ghi(state, "bế quan", 1)
        kq = _ap_hieu_ung(state, {"tu_vi": moi_ngay})
        for t in kq:
            if "ĐỘT PHÁ" in t or "trần" in t:
                tb.append(t)
        tu_vi += moi_ngay
        da += 1
    _hoi_tai_nguyen(state, 100)
    if _da_chet(state):
        tb.append(f"☠ Thọ nguyên cạn — {state['ten_nhan_vat']} tọa hóa.")
    return {
        "ok": True,
        "so_ngay": da,
        "tu_vi": tu_vi,
        "thong_bao": [f"Bế quan {da} ngày — tu vi +{tu_vi}",
                      f"Tuổi {int(state['tuoi'])} / thọ {_tho_nguyen(state)}"] + tb,
        "chi_so": _tl_chi_so(state),
    }


def tl_bo_qua(state: dict) -> dict:
    """Lẩn tránh mục tiêu đang nhắm (Auto săn dùng khi bật bộ lọc): tốn nửa ngày."""
    if _da_chet(state):
        return {"loi": "Đã tọa hóa — không săn được nữa"}
    tl = _tl(state)
    thu = next((t for t in TL_YEU_THU if t["ma"] == tl.get("muc_tieu")), None)
    _tl_ghi(state, "lẩn tránh yêu thú", 0.5)
    tl["muc_tieu"] = None
    sau = _tl_chon_thu(state)
    return {
        "ok": True, "bo_qua": True, "ten": thu["ten"] if thu else "",
        "thong_bao": [f"Lẩn tránh {thu['ten'] if thu else 'yêu thú'} — tốn nửa ngày"],
        "muc_tieu_sau": {"ten": sau["ten"], "hang": sau["hang"],
                         "ti_le": _ti_le_thang(state, sau)},
        "chi_so": _tl_chi_so(state),
    }


def tl_auto_buoc(state: dict, tuy_chon: dict | None = None) -> dict:
    """Một bước của Auto săn. UI gọi lặp mỗi ~1 giây; engine giữ luật."""
    tc = tuy_chon or {}
    if _da_chet(state):
        return {"dung": True, "ly_do": "Đã tọa hóa"}
    if _nam_con(state) <= CANH_BAO_THO_NAM:
        return {"dung": True,
                "ly_do": f"Chốt an toàn: chỉ còn {_nam_con(state):.1f} năm thọ nguyên"}
    t = tl_dau(state)
    if t.get("loi"):
        return {"dung": True, "ly_do": t["loi"]}
    hang = t["tran"]["hang"]
    bo = (hang == "tinh_anh" and tc.get("bo_qua_tinh_anh")) or          (hang == "yeu_vuong" and tc.get("bo_qua_yeu_vuong"))
    if bo:
        kq = tl_bo_qua(state)
        if kq.get("loi"):
            return {"dung": True, "ly_do": kq["loi"]}
        return {"bo_qua": True, "ten": kq["ten"], "dong": kq["thong_bao"],
                "chi_so": kq["chi_so"]}
    sl = state["chi_so"]["sinh_luc"]
    if sl["hien"] <= sl["max"] * 0.3:
        if not tc.get("tu_nghi"):
            return {"dung": True, "ly_do": "Sinh lực <= 30% — dừng Auto"}
        nghi = tl_nghi(state)
        if nghi.get("loi"):
            return {"dung": True, "ly_do": nghi["loi"]}
        return {"nghi": True, "dong": nghi["thong_bao"], "chi_so": nghi["chi_so"]}
    kq = tl_danh(state)
    if kq.get("loi"):
        return {"dung": True, "ly_do": kq["loi"]}
    return {"danh": True, "thang": kq["thang"], "ten": t["tran"]["ten"], "hang": hang,
            "dong": kq["dong"], "chi_so": kq["chi_so"]}


def tl_nghi(state: dict) -> dict:
    """Nghỉ một ngày để hồi sinh lực — cần thiết sau khi bị thương."""
    if not _tl_con_ngay(state, 1):
        return {"loi": "Không còn ngày để nghỉ"}
    _tl_ghi(state, "nghỉ cho hồi sức", 1)
    tb = _ap_hieu_ung(state, {"sinh_luc": 12})
    return {"ok": True, "thong_bao": ["Nghỉ một ngày."] + tb, "chi_so": _tl_chi_so(state)}


def vao_dong(state: dict) -> dict:
    """Bước vào động phủ. Chỉ số nền không đổi — đây là chế độ, không phải hành động."""
    if state.get("ket_thuc"):
        return {"loi": "Chương đã khép lại — không tu luyện được nữa"}
    if not state.get("mo_tu_luyen"):
        return {"loi": "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện"}
    state["trong_dong"] = True
    return {"ok": True, **tl_trang_thai(state)}


def ra_dong(state: dict) -> dict:
    """Xuất động: trả về màn truyện, chỉ số đã đổi. Đây là cầu nối hai phần."""
    state["trong_dong"] = False
    _ghi_nhat_ky(state, f"Xuất động (tu vi {state['tu_vi']['hien']}, {state['canh_gioi']})")
    kq = _goi_y(state) if not state.get("ket_thuc") else _man_ket_chuong(state)
    kq["thong_bao"] = [f"Xuất động: {state['canh_gioi']}, tu vi {state['tu_vi']['hien']}"]
    return kq





# ---------------------------------------------------------------- xuất thân

_xt_cache: dict | None = None


def load_xuat_than() -> dict:
    """Nạp bảng xuất thân (5 nhóm chơi được + 1 nhóm ẩn)."""
    global _xt_cache
    if _xt_cache is None:
        with open(XUAT_THAN_PATH, encoding="utf-8") as f:
            _xt_cache = json.load(f)
    return _xt_cache


def ds_xuat_than(ke_ca_an: bool = False) -> list[dict]:
    """Danh sách nhóm xuất thân cho giao diện (mặc định giấu nhóm ẩn)."""
    return [n for n in load_xuat_than()["nhom"] if ke_ca_an or not n.get("an")]


def _khong_dau(s: str) -> str:
    """Bỏ dấu tiếng Việt để dò từ khoá chắc chắn hơn."""
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")


def nhan_dien_xuat_than(xuat_than: str) -> str:
    """Xếp xuất thân tự do vào mã nhóm (không dùng AI — chỉ dò từ khoá).

    Không khớp gì → 'mon_phai'. Nhóm ẩn (Tuyết Cơ) KHÔNG bao giờ tự nhận.
    """
    t = _khong_dau(xuat_than or "")
    for n in load_xuat_than()["nhom"]:
        if n.get("an"):
            continue
        for tk in n.get("tu_khoa", []):
            if _khong_dau(tk) in t:
                return n["ma"]
    return "mon_phai"


def doan_dau_cua(nhom: str, so_chuong: int | None = None) -> str | None:
    """Đoạn mở đầu của một nhóm xuất thân trong một chương.

    Thứ tự dò: bảng `doan_dau_theo_nhom[nhóm]` của chương → khoá `chung` của bảng
    (chương đã gộp nhánh) → `doan_dau` của nhóm trong xuat_than.json → đoạn đầu
    tiên của chương. Bậc cuối là để chương gộp nhánh không làm chết người chơi.
    """
    if so_chuong is None:
        for n in load_xuat_than()["nhom"]:
            if n["ma"] == nhom:
                return n.get("doan_dau")
        return None
    try:
        ch = load_chuong(so_chuong)
    except FileNotFoundError:
        return None
    bang = ch.get("doan_dau_theo_nhom") or {}
    if nhom in bang:
        return bang[nhom]
    if "chung" in bang:
        return bang["chung"]
    for n in load_xuat_than()["nhom"]:
        if n["ma"] == nhom and n.get("doan_dau") in ch["_theo_id"]:
            return n["doan_dau"]
    dau = ch["doan"]
    return dau[0]["id"] if dau else None


# Chỉ số khởi đầu dùng chung khi nhóm không khai `chi_so_dau` (vd nhóm ẩn).
CHI_SO_DAU_MAC_DINH = {
    "bac": 3,
    "tu_vi": {"hien": 12, "max": 100},
    "chi_so": {
        "sinh_luc": {"hien": 30, "max": 30},
        "linh_luc": {"hien": 10, "max": 10},
        "than_niem": 8,
        "tan_cong": 5,
        "phong_thu": 3,
        "chi_mang": 2,
        "bao_kich": 150,
        "xuyen_giap": 0,
        "toc_do": 10,
    },
    "ky_nang": ["Hô hấp pháp", "Nhận biết linh khí"],
}


def chi_so_dau_cua(nhom: str) -> dict:
    """Chỉ số khởi đầu riêng của từng xuất thân (khai ở `chi_so_dau` trong JSON).

    Thiếu thì dùng bảng mặc định — nhóm ẩn không khai, và dữ liệu cũ vẫn chạy.
    """
    for n in load_xuat_than()["nhom"]:
        if n["ma"] == nhom and n.get("chi_so_dau"):
            return n["chi_so_dau"]
    return CHI_SO_DAU_MAC_DINH


def trang_thai_moi(ten_nhan_vat: str, xuat_than: str = "", nhom: str = "") -> dict:
    """Tạo trạng thái nhân vật mới ở Luyện Khí tầng 1.

    `nhom`: mã nhóm xuất thân (nếu người chơi bấm nút chọn sẵn). Bỏ trống thì
    tự xếp theo từ khoá trong `xuat_than`. Quyết định đoạn mở đầu của hành trình.
    """
    if not xuat_than.strip():
        xuat_than = "đệ tử ngoại môn Thất Huyền Môn"
    hop_le = {n["ma"] for n in ds_xuat_than()}
    if nhom not in hop_le:
        nhom = nhan_dien_xuat_than(xuat_than)
    dau = chi_so_dau_cua(nhom)
    st = {
        "ten_nhan_vat": ten_nhan_vat.strip() or "Vô Danh",
        "xuat_than": xuat_than.strip(),
        "nhom_xuat_than": nhom,
        "canh_gioi": CANH_GIOI[0],
        "linh_can": {"loai": "ngu_hanh", "he": "kim", "cac_he": list(HE_NGU_HANH)},
        "tuoi": TUOI_DAU,
        "tho_nguyen": THO_NGUYEN_LUYEN_KHI,
        "chet": False,
        "tu_vi": dict(dau["tu_vi"]),
        "chi_so": {
            **{k: dict(v) if isinstance(v, dict) else v
               for k, v in dau["chi_so"].items()},
            "tan_cong_phep": _zero_he(),
            "khang_phep": _zero_he(),
        },
        "bac": dau["bac"],
        "linh_thach": 0,
        "phien_ban_tien": PHIEN_BAN_TIEN,
        "tui_do": [
            {"ten": "Bạc vụn", "so": dau["bac"], "mo_ta": "Tiền tệ nơi phàm trần."},
        ],
        "ky_nang": list(dau["ky_nang"]),
        "trang_bi": {"phap_bao": None, "pham_chat": None,
                     "giap": None, "giap_pham_chat": None,
                     "bua": None, "bua_pham_chat": None,
                     "dan": None, "dan_pham_chat": None},
        "buff": {"kiem_linh": TL_BUFF_MOI_CHUONG, "tuyet_co": TL_BUFF_MOI_CHUONG},
        "co_su_kien": [],
        "npc": {},
        "nhat_ky": [],
        "khoai_lac": klo_moi(),
        "tu_luyen": tl_moi(),
        "trong_dong": False,
        "mo_tu_luyen": False,
        "da_nhac_dong_phu": False,
        "chuong": 1,
        "doan_hien_tai": None,
        "da_qua": [],
        "ket_thuc": False,
        "tao_luc": datetime.now().isoformat(timespec="seconds"),
    }
    _dam_bao_chi_so(st)
    st["tu_vi"]["max"] = _tu_vi_can(st)
    if st["tu_vi"]["hien"] > st["tu_vi"]["max"]:
        st["tu_vi"]["hien"] = st["tu_vi"]["max"]
    return st


# ---------------------------------------------------------------- nạp chương

_cache: dict[int, dict] = {}


def kiem_chuong(data: dict) -> list[str]:
    """Liệt kê lỗi dữ liệu của một chương: mã đoạn trùng, đích trỏ vào hư không.

    Chạy ngay sau khi nạp để một chữ gõ sai báo lỗi rõ ràng, thay vì âm thầm
    đặt `ket_thuc` và cắt ngang chương giữa đường.
    """
    loi: list[str] = []
    ids = [d.get("id") for d in data.get("doan") or []]
    trung = {i for i in ids if ids.count(i) > 1}
    if trung:
        loi.append(f"mã đoạn trùng: {sorted(trung)}")
    co = set(ids)
    for d in data.get("doan") or []:
        for lc in d.get("lua_chon") or []:
            # Lựa chọn có `tran_dau` thì rẽ theo thắng/thua, không có `den`.
            tran = lc.get("tran_dau")
            if tran:
                for khoa in ("thang", "thua", "rut_lui"):
                    if khoa == "rut_lui" and not tran.get(khoa):
                        continue
                    if tran.get(khoa) not in co:
                        loi.append(f"{d.get('id')} → tran_dau.{khoa} "
                                   f"'{tran.get(khoa)}' không có đoạn này")
                continue
            den = lc.get("den")
            if den != "__ket_thuc__" and den not in co:
                loi.append(f"{d.get('id')} → '{den}' không có đoạn này")
    for nhom, did in (data.get("doan_dau_theo_nhom") or {}).items():
        if did not in co:
            loi.append(f"doan_dau_theo_nhom[{nhom}] → '{did}' không có đoạn này")
    return loi


def load_chuong(so: int) -> dict:
    if so in _cache:
        return _cache[so]
    path = os.path.join(CHAPTERS_DIR, f"chuong{so}.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    loi = kiem_chuong(data)
    if loi:
        raise ValueError(f"chuong{so}.json hỏng: " + "; ".join(loi[:5]))
    data["_theo_id"] = {d["id"]: d for d in data["doan"]}
    _cache[so] = data
    return data


def co_chuong(so: int) -> bool:
    """Chương đã có file dữ liệu chưa (dùng để khoá nút chuyển chương)."""
    return os.path.exists(os.path.join(CHAPTERS_DIR, f"chuong{so}.json"))


def _doan(state: dict) -> dict:
    ch = load_chuong(state["chuong"])
    did = state["doan_hien_tai"]
    if did is None:
        nhom = state.get("nhom_xuat_than") or "mon_phai"
        did = (doan_dau_cua(nhom, state["chuong"])
               or next(iter(ch["doan"]))["id"])
        if did not in ch["_theo_id"]:
            # Đoán bừa sẽ ném người chơi về đoạn 1 mà không ai biết vì sao.
            raise KeyError(
                f"Chương {state['chuong']} không có đoạn mở đầu '{did}' "
                f"cho nhóm '{nhom}' — kiểm doan_dau_theo_nhom trong chuong{state['chuong']}.json"
            )
        state["doan_hien_tai"] = did
    if did not in ch["_theo_id"]:
        raise KeyError(
            f"Chương {state['chuong']} không có đoạn '{did}' — "
            f"bản lưu trỏ tới đoạn không tồn tại"
        )
    d = ch["_theo_id"][did]
    _ap_hieu_ung_vao(state, d)
    if d.get("mo_tu_luyen"):
        # Chốt mở một chiều: tới đoạn truyện cho phép thì động phủ mở và ở mở
        # suốt phần còn lại của chương, để người chơi cày đủ mạnh cho trận sắp tới.
        state["mo_tu_luyen"] = True
    return d


def _ap_hieu_ung_vao(state: dict, d: dict) -> None:
    """Hiệu ứng của chính đoạn, áp đúng một lần khi người chơi bước vào.

    Dùng cho thứ phải có mặt NGAY lúc mở đoạn — bạn đồng hành xuất hiện trong
    sổ NPC, cờ sự kiện bật sẵn — chứ không phải đợi bấm lựa chọn đầu tiên.
    """
    hu = d.get("hieu_ung_vao")
    if not hu:
        return
    da_ap = state.setdefault("da_ap_vao", [])
    if d["id"] in da_ap:
        return
    da_ap.append(d["id"])
    _ap_hieu_ung(state, hu)


# ---------------------------------------------------------------- tiện ích

def _dieu_kien_hop(state: dict, dk: dict | None) -> bool:
    """Kiểm tra điều kiện của một lựa chọn."""
    if not dk:
        return True
    if "nhom" in dk:
        ds = dk["nhom"]
        if isinstance(ds, str):
            ds = [ds]
        if (state.get("nhom_xuat_than") or "") not in ds:
            return False
    tien = dk.get("bac")
    if tien is not None and state["bac"] < tien:
        return False
    tien = dk.get("linh_thach")
    if tien is not None and _so_tien(state, "linh_thach") < tien:
        return False
    if "co_su_kien" in dk:
        if not all(f in state["co_su_kien"] for f in dk["co_su_kien"]):
            return False
    if "co_vat" in dk:
        co = {v["ten"] for v in state["tui_do"] if v.get("so", 0) > 0}
        if dk["co_vat"] not in co:
            return False
    if "canh_gioi" in dk:
        # Cổng boss: chỉ mở đường "đánh thẳng" khi đã đủ cảnh giới. So theo bậc
        # trong CANH_GIOI chứ không so chuỗi, để "tầng 10" không bị coi là thấp.
        cg = CANH_GIOI_CU.get(state.get("canh_gioi"), state.get("canh_gioi"))
        can = CANH_GIOI_CU.get(dk["canh_gioi"], dk["canh_gioi"])
        if cg not in CANH_GIOI or can not in CANH_GIOI:
            return False
        if CANH_GIOI.index(cg) < CANH_GIOI.index(can):
            return False
    return True


def _gap_npc(state: dict, ten: str, info: dict | None = None) -> None:
    """Ghi nhận đã gặp NPC. Chỉ số lưu lần đầu, không ghi đè lần gặp sau."""
    if ten not in state["npc"]:
        state["npc"][ten] = {}
    if info:
        for k, v in info.items():
            state["npc"][ten][k] = v


def _npc_chet(state: dict, ten: str) -> None:
    """Đánh dấu NPC đã chết. Giữ lại trong sổ để người chơi còn nhớ đã gặp ai."""
    _gap_npc(state, ten)
    state["npc"][ten]["da_chet"] = True


def _ap_hieu_ung(state: dict, hu: dict | None) -> list[str]:
    """Áp hiệu ứng của một lựa chọn. Trả về danh sách thông báo."""
    if not hu:
        return []
    tb = []
    if "bac" in hu:
        state["bac"] = max(0, state["bac"] + hu["bac"])
        tb.append(f"Bạc {'+' if hu['bac'] > 0 else ''}{hu['bac']}")
    if "linh_thach" in hu:
        _cong_tien(state, "linh_thach", hu["linh_thach"])
        tb.append(f"Linh thạch {'+' if hu['linh_thach'] > 0 else ''}{hu['linh_thach']}")
    if "tu_vi" in hu:
        tv = state["tu_vi"]
        # Không kẹp ở max: phần dư mang sang tầng sau, không thì bế quan theo
        # tháng/năm nuốt mất hàng nghìn tu vi mỗi lần đột phá.
        tv["hien"] = max(0, tv["hien"] + hu["tu_vi"])
        tb.append(f"Tu vi +{hu['tu_vi']}")
        _thang_cap(state, tb)
    if "sinh_luc" in hu:
        sl = state["chi_so"]["sinh_luc"]
        sl["hien"] = max(0, min(sl["max"], sl["hien"] + hu["sinh_luc"]))
        tb.append(f"Sinh lực {'+' if hu['sinh_luc'] > 0 else ''}{hu['sinh_luc']}")
    if "than_niem" in hu:
        state["chi_so"]["than_niem"] = max(0, state["chi_so"]["than_niem"] + hu["than_niem"])
        tb.append(f"Thần niệm {'+' if hu['than_niem'] > 0 else ''}{hu['than_niem']}")
    if "co_su_kien" in hu:
        for f in hu["co_su_kien"]:
            if f not in state["co_su_kien"]:
                state["co_su_kien"].append(f)
    if "gap_npc" in hu:
        for ten, info in hu["gap_npc"].items():
            _gap_npc(state, ten, info)
            tb.append(f"Gặp: {ten}")
    if "npc_chet" in hu:
        for ten in hu["npc_chet"]:
            _npc_chet(state, ten)
            tb.append(f"{ten} đã chết")
    if "them_vat" in hu:
        for v in hu["them_vat"]:
            _nhan_vat(state, v)
            tb.append(f"Nhận: {v['ten']}")
    if "doi_trang_thai" in hu:
        for ten, tt_moi in hu["doi_trang_thai"].items():
            for v in state["tui_do"]:
                if v["ten"] == ten:
                    v["trang_thai"] = tt_moi
                    tb.append(f"{ten}: {tt_moi}")
                    break
    if "ky_nang" in hu:
        for k in hu["ky_nang"]:
            if k not in state["ky_nang"]:
                state["ky_nang"].append(k)
                tb.append(f"Học được: {k}")
    return tb


def _nhan_vat(state: dict, v: dict) -> None:
    """Thêm vật phẩm vào túi.

    Gộp theo (tên, trạng thái, phẩm chất) — hai Thạch Giáp Thuẫn hạ phẩm và cực
    phẩm phải là HAI dòng riêng, không được cộng dồn thành một.
    """
    if not isinstance(v, dict) or not (v.get("ten") or "").strip():
        return
    la_pb = any(x["ten"] == v["ten"] for x in TL_PHAP_BAO)
    pc = v.get("pham_chat") or (TL_PHAM_CHAT_MAC if la_pb else None)
    for cu in state["tui_do"]:
        if (cu.get("ten") == v["ten"] and cu.get("trang_thai") == v.get("trang_thai")
                and (cu.get("pham_chat") or None) == pc):
            cu["so"] = (cu.get("so") or 0) + (v.get("so") or 1)
            return
    moi = copy.deepcopy(v)
    if pc:
        moi["pham_chat"] = pc
    moi.setdefault("so", 1)
    state["tui_do"].append(moi)


def _thang_cap(state: dict, tb: list[str]) -> None:
    """Tu vi đầy → lên tầng cảnh giới, nhưng không vượt trần của chương."""
    tv = state["tu_vi"]
    tran = _tran_canh_gioi(state)
    while tv["hien"] >= tv["max"]:
        cg = CANH_GIOI_CU.get(state.get("canh_gioi"), state.get("canh_gioi"))
        idx = CANH_GIOI.index(cg) if cg in CANH_GIOI else 0
        if idx + 1 >= len(CANH_GIOI):
            break
        if tran is not None and idx + 1 >= CANH_GIOI.index(tran) + 1:
            # Chạm trần: giữ tu vi đầy, không lên tầng, báo để người chơi biết vì sao.
            tv["hien"] = tv["max"]
            if not any("chạm trần" in t for t in tb):
                tb.append(f"⚠ Đã chạm trần chương này ({tran}) — cần cơ duyên mới vượt được")
            break
        can_cu = tv["max"]
        state["canh_gioi"] = CANH_GIOI[idx + 1]
        tho = _cap_nhat_tho_nguyen(state)
        if tho:
            tb.append(f"☯ Thọ nguyên tăng: {tho[0]} → {tho[1]} năm")
        tv["max"] = _tu_vi_can(state)
        tv["hien"] = max(0, tv["hien"] - can_cu)
        cs = state["chi_so"]
        cs["sinh_luc"]["max"] += 6
        cs["sinh_luc"]["hien"] = cs["sinh_luc"]["max"]
        cs["linh_luc"]["max"] += 4
        cs["linh_luc"]["hien"] = cs["linh_luc"]["max"]
        _dam_bao_chi_so(state)
        cs["the_luc"]["max"] += 4
        cs["the_luc"]["hien"] = cs["the_luc"]["max"]
        cs["than_niem"] += 4
        cs["tan_cong"] += 2
        cs["phong_thu"] += 1
        cs["toc_do"] += 1
        tb.append(f"⚡ ĐỘT PHÁ: {state['canh_gioi']}!")


# ---------------------------------------------------------------- API chính

def bat_dau(state: dict) -> dict:
    """Vào đoạn đầu tiên của chương hiện tại."""
    return _goi_y(state)


SO_TIENG = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín",
            "mười", "mười một", "mười hai", "mười ba"]


def canh_gioi_chu(canh: str) -> str:
    """Cảnh giới dạng chữ để chèn vào lời kể: "Luyện Khí tầng 3" → "Luyện Khí tầng ba"."""
    if canh.startswith("Luyện Khí") and canh in CANH_GIOI:
        bac = CANH_GIOI.index(canh) + 1
        if bac < len(SO_TIENG):
            return f"Luyện Khí tầng {SO_TIENG[bac]}"
    return canh


def _khoang_cach_canh_gioi(state: dict, canh_dich: str) -> str:
    """Câu mô tả khoảng cách cảnh giới giữa người chơi và địch.

    Địch hơn người chơi thì nói địch hơn mấy bậc; người chơi bằng hoặc hơn thì
    nói người chơi không còn thua kém. Nhờ vậy lời thoại không sai khi người
    chơi đã luyện vượt mốc mà kịch bản viết cứng.
    """
    minh = CANH_GIOI_CU.get(state.get("canh_gioi"), state.get("canh_gioi"))
    dich = CANH_GIOI_CU.get(canh_dich, canh_dich)
    if minh not in CANH_GIOI or dich not in CANH_GIOI:
        return "hơn ngươi một bậc"
    lech = CANH_GIOI.index(dich) - CANH_GIOI.index(minh)
    if lech >= 2:
        return f"hơn ngươi {SO_TIENG[min(lech, len(SO_TIENG) - 1)]} bậc"
    if lech == 1:
        return "hơn ngươi một bậc"
    return "không còn hơn ngươi nữa"


def _loi_khuyen_song_sot(state: dict) -> str:
    """Lời khuyên cho người chơi, dựa trên tỉ lệ thắng THẬT chứ không phải cảm tính.

    Kịch bản viết cứng câu "ngươi chỉ có thể chọn cách sống sót", nhưng người chơi
    luyện tới tầng sáu thì thắng tà tu tầng năm tới 98% — câu ấy thành sai.
    """
    ti_le = tl_ta_tu_ti_le(state)
    if ti_le >= 60:
        return "Ngươi đánh được, nhưng đừng đánh như kẻ muốn thắng."
    if ti_le >= 20:
        return "Ngươi có thể thử, nhưng đừng đánh như kẻ muốn thắng."
    return "Ngươi chỉ có thể chọn cách sống sót."


def _dien_loi_ke(ke: str, state: dict, d: dict) -> str:
    """Thay chỗ trống trong lời kể bằng dữ kiện thật của lượt chơi hiện tại.

    Đoạn truyện không nên viết cứng cảnh giới người chơi: người chơi luyện vượt
    mốc thì câu thoại sẽ nói sai. Dùng `{canh_gioi}` cho cảnh giới thật,
    `{hon_nguoi}` cho khoảng cách tới cảnh giới của `canh_gioi_dich` khai ở đoạn,
    và `{loi_khuyen}` cho lời khuyên dựa trên tỉ lệ thắng thật.
    """
    if "{" not in ke:
        return ke
    ra = ke.replace("{canh_gioi}", canh_gioi_chu(state.get("canh_gioi", "")))
    if "{hon_nguoi}" in ra:
        ra = ra.replace("{hon_nguoi}",
                        _khoang_cach_canh_gioi(state, d.get("canh_gioi_dich") or ""))
    if "{loi_khuyen}" in ra:
        ra = ra.replace("{loi_khuyen}", _loi_khuyen_song_sot(state))
    return ra


def _ke_theo_su_kien(d: dict, state: dict, ke_goc: str) -> str:
    """Chọn biến thể lời kể theo cờ sự kiện người chơi đã đi qua.

    Đoạn khai `ke_theo_su_kien`: danh sách {su_kien: [...], ke}. Lấy biến thể
    ĐẦU TIÊN mà mọi cờ đều có; không có thì dùng lời kể gốc. Dùng cho chỗ mà
    nhân vật chỉ có thể biết một điều nếu người chơi đã thật sự trải qua cảnh
    đó — ví dụ chỉ nói ra thiên linh căn khi đã đi đo linh căn.
    """
    for bt in d.get("ke_theo_su_kien") or []:
        if all(f in state["co_su_kien"] for f in bt.get("su_kien") or []):
            return bt.get("ke", ke_goc)
    return ke_goc


def _man_ket_chuong(state: dict) -> dict:
    """Màn hình khi đã khép chương (thay vì tra đoạn không tồn tại).

    Lời kết nằm trong chính file chương (`ket`), không viết cứng ở đây — nếu không,
    sang chương 2 sẽ vẫn hiện lời kết của chương 1.
    """
    ch = load_chuong(state["chuong"])
    ket = ch.get("ket") or {}
    sau = ket.get("chuong_sau") or state["chuong"] + 1
    return {
        "doan_id": "__ket_thuc__",
        "hoi": "Kết",
        "boi_canh": ket.get("boi_canh") or f"Chương {state['chuong']} — hết",
        "chuong": state["chuong"],
        "ten_chuong": ch["ten"],
        "ke": ket.get("ke") or f"Chương {state['chuong']} khép lại.",
        "hinh_anh": ket.get("hinh_anh"),
        "video": None,
        "lua_chon": [],
        "cho_phep_tu_do": False,
        "ket_thuc": True,
        "chuong_sau": sau,
        "chuong_sau_mo": co_chuong(sau),
        "thong_bao": [],
        "trang_thai": _trang_thai_gon(state),
    }


def sang_chuong(state: dict, so: int | None = None) -> dict:
    """Mang nguyên nhân vật sang chương sau, đứng ở đoạn mở đầu của nhóm mình.

    Chỉ đổi `chuong` + `doan_hien_tai`; cảnh giới, bạc, túi đồ, sổ NPC, cờ sự kiện
    giữ nguyên. `da_qua` cũng giữ nguyên vì mã đoạn có tiền tố chương nên không đụng nhau.
    """
    # Chuyển chương là chuyện của CỐT TRUYỆN, không phải của ngày tu luyện. Trước
    # đây không kiểm `ket_thuc` nên nút "Sang chương" trong động phủ đưa người chơi
    # đang ở giữa truyện sang chương sau, bỏ lại phần lớn cốt truyện và không có
    # đường quay lại. Chốt ở đây để mọi đường gọi đều bị chặn như nhau.
    if not state.get("ket_thuc"):
        return {"loi": "Chưa hết chương hiện tại — đi hết cốt truyện rồi mới sang được"}
    so = so if so is not None else (load_chuong(state["chuong"]).get("ket") or {}).get(
        "chuong_sau", state["chuong"] + 1)
    if not co_chuong(so):
        return {"loi": f"Chương {so} chưa mở"}
    state["chuong"] = so
    state["doan_hien_tai"] = None
    state["ket_thuc"] = False
    # Động phủ đóng lại khi sang chương: mỗi chương tự mở ở đoạn truyện của nó.
    state["mo_tu_luyen"] = False
    # Mỗi chương một ngân sách ngày riêng. Giữ `ngay_da_dung` để dãy ngẫu nhiên
    # không lặp lại y nguyên ở chương sau; tin đã biết cũng mang theo.
    tl = _tl(state)
    tl["nhat_ky"].append(f"— Chương {so}: tiếp tục tu hành, tuổi {int(state['tuoi'])} —")
    # Bạn đồng hành được ra tay lại ở chương mới: 2 lần mỗi chương.
    bp = _tl_buff(state)
    for k in bp:
        bp[k] = TL_BUFF_MOI_CHUONG
    _ghi_nhat_ky(state, f"Sang chương {so}")
    kq = _goi_y(state)
    kq["thong_bao"] = [f"— Chương {so}: {load_chuong(so)['ten']} —"]
    return kq


def _npc_trong_canh(d: dict, state: dict) -> list[dict]:
    """NPC của đoạn kèm hồ sơ tính cách, để AI kể đúng giọng.

    Chỉ báo NPC người chơi đã thật sự gặp — chưa gặp thì chưa biết tính ai.
    """
    ra = []
    for t in d.get("npc") or []:
        info = state["npc"].get(t)
        if info is None:
            continue
        ho_so = tinh_cach_cua(t) or {}
        ra.append({
            "ten": t,
            "tinh_cach": ho_so.get("tinh_cach") or [],
            "cach_noi": ho_so.get("cach_noi") or [],
            "quan_he": info.get("quan_he") or "",
            "da_chet": bool(info.get("da_chet")),
        })
    return ra


def _doan_thua(state: dict) -> dict | None:
    """Đoạn kết thua đang đứng, nếu có.

    Kết thua là đoạn khai `ket_thuc: true` (+ `thua: true`) nằm trong chương,
    khác màn khép chương. Trả None khi đang ở màn khép chương bình thường.
    """
    if not state.get("ket_thuc"):
        return None

    ch = load_chuong(state["chuong"])
    d = ch["_theo_id"].get(state.get("doan_hien_tai"))
    if d and d.get("ket_thuc") and d.get("thua"):
        return d
    return None


def _man_ket_thua(state: dict, d: dict) -> dict:
    """Màn kết thua: không có nút sang chương, chỉ có lùi lại hoặc chơi lại."""
    return {
        "doan_id": d["id"],
        "hoi": d.get("hoi") or "Kết",
        "boi_canh": d.get("boi_canh"),
        "chuong": state["chuong"],
        "ten_chuong": load_chuong(state["chuong"])["ten"],
        "ke": d.get("ke", ""),
        "hinh_anh": d.get("hinh_anh"),
        "video": d.get("video"),
        "lua_chon": [],
        "cho_phep_tu_do": False,
        "ket_thuc": True,
        "thua": True,
        "chuong_sau": None,
        "chuong_sau_mo": False,
        "thong_bao": [],
        "trang_thai": _trang_thai_gon(state),
    }


def _man_tu_vong(state: dict) -> dict:
    try:
        ten_chuong = load_chuong(state["chuong"])["ten"]
    except Exception:
        ten_chuong = ""
    return {
        "doan_id": "__tu_vong__",
        "hoi": "Tọa hóa",
        "boi_canh": "Động phủ — hơi tàn",
        "chuong": state.get("chuong"),
        "ten_chuong": ten_chuong,
        "ke": f"{state['ten_nhan_vat']} ngồi kiết già trong động phủ, hơi thở mỗi lúc một mỏng. "
              f"Thọ nguyên {_tho_nguyen(state)} năm của Luyện Khí kỳ đã cạn, mà Trúc Cơ vẫn chưa thành. "
              "Thân xác hóa thành tro bụi, đạo tiêu tan theo gió núi.",
        "hinh_anh": None,
        "video": None,
        "lua_chon": [],
        "cho_phep_tu_do": False,
        "ket_thuc": True,
        "chet": True,
        "tuoi": int(_tuoi_chinh_xac(state)),
        "tuoi_chinh_xac": _tuoi_chinh_xac(state),
        "tho_nguyen": _tho_nguyen(state),
        "thong_bao": [],
        "trang_thai": _trang_thai_gon(state),
    }


def _goi_y(state: dict) -> dict:
    """Trả về đoạn hiện tại ở dạng cho giao diện (giấu thông tin nội bộ)."""
    if state.get("chet"):
        return _man_tu_vong(state)
    if state.get("ket_thuc"):
        d_thua = _doan_thua(state)
        if d_thua:
            return _man_ket_thua(state, d_thua)
        return _man_ket_chuong(state)
    d = _doan(state)
    # Đoạn khai `npc` nghĩa là người đó có mặt trong cảnh — người chơi đã gặp.
    for ten in d.get("npc") or []:
        _gap_npc(state, ten)
    if d.get("thua") and d.get("ket_thuc"):
        # Đặt cờ để bản lưu và payload khớp nhau; `_doan_thua` dựa vào cờ này.
        state["ket_thuc"] = True
        return _man_ket_thua(state, d)

    lua_chon = []
    for i, lc in enumerate(d.get("lua_chon", [])):
        hop = _dieu_kien_hop(state, lc.get("dieu_kien"))
        lua_chon.append({
            "chi_so": i,
            "chu": lc["chu"],
            "khoa": not hop,
            "ly_do_khoa": lc.get("ly_do_khoa", "Chưa đủ điều kiện") if not hop else None,
        })
    kq = {
        "doan_id": d["id"],
        "hoi": d.get("hoi"),
        "boi_canh": d.get("boi_canh"),
        "chuong": state["chuong"],
        "ten_chuong": load_chuong(state["chuong"])["ten"],
        "ke": _dien_loi_ke(_ke_theo_su_kien(d, state, d.get("ke", "")), state, d),
        "npc_trong_canh": _npc_trong_canh(d, state),
        "hinh_anh": d.get("hinh_anh"),
        "video": d.get("video"),
        "lua_chon": lua_chon,
        "cho_phep_tu_do": d.get("cho_phep_tu_do", True),
        "ket_thuc": d.get("ket_thuc", False),
        "thong_bao": [],
        "trang_thai": _trang_thai_gon(state),
    }
    tran = _tran_view(state)
    if tran:
        kq["tran_truyen"] = tran
    return kq


def goi_y_hien_tai(state: dict) -> dict:
    """Trả về đoạn đang dừng (dùng khi nạp lại phiên)."""
    return _goi_y(state)


def _trang_thai_gon(state: dict) -> dict:
    cs = state["chi_so"]
    return {
        "ten_nhan_vat": state["ten_nhan_vat"],
        "xuat_than": state["xuat_than"],
        "nhom_xuat_than": state.get("nhom_xuat_than", ""),
        "canh_gioi": state["canh_gioi"],
        "tuoi": int(_tuoi_chinh_xac(state)),
        "tuoi_chinh_xac": _tuoi_chinh_xac(state),
        "tho_nguyen": _tho_nguyen(state),
        "nam_con": _nam_con(state),
        "tu_vi": dict(state["tu_vi"]),
        "sinh_luc": dict(cs["sinh_luc"]),
        "linh_luc": dict(cs["linh_luc"]),
        "than_niem": cs["than_niem"],
        "tan_cong": cs["tan_cong"],
        "phong_thu": cs["phong_thu"],
        "toc_do": cs["toc_do"],
        "bac": state["bac"],
        "linh_thach": int(state.get("linh_thach") or 0),
        "phien_ban_tien": PHIEN_BAN_TIEN,
        "tui_do": [dict(v) for v in state["tui_do"]],
        "ky_nang": list(state["ky_nang"]),
        "npc": {k: dict(v) for k, v in state["npc"].items()},
        "co_su_kien": list(state["co_su_kien"]),
        "chuong": state["chuong"],
        "mo_tu_luyen": bool(state.get("mo_tu_luyen")),
    }


def chon(state: dict, chi_so: int) -> dict:
    """Người chơi bấm một lựa chọn."""
    if state.get("ket_thuc"):
        return _goi_y(state)
    if state.get("tran_truyen"):
        if state["tran_truyen"].get("xong"):
            return {"loi": "Trận đã kết thúc — hãy chọn đánh lại hoặc đi tiếp"}
        return {"loi": "Đang trong trận — hãy đánh hoặc rút lui"}
    try:
        chi_so = int(chi_so)
    except (TypeError, ValueError):
        return {"loi": "Lựa chọn không hợp lệ"}
    d = _doan(state)
    lcs = d.get("lua_chon", [])
    if not (0 <= chi_so < len(lcs)):
        return {"loi": "Lựa chọn không hợp lệ"}
    lc = lcs[chi_so]
    if not _dieu_kien_hop(state, lc.get("dieu_kien")):
        return {"loi": lc.get("ly_do_khoa", "Chưa đủ điều kiện")}

    tb = _ap_hieu_ung(state, lc.get("hieu_ung"))
    _ghi_nhat_ky(state, f"Chọn: {lc['chu']}")

    tran = lc.get("tran_dau")
    if tran:
        # Lựa chọn dẫn vào một trận đánh thật. Không tính xong cả trận ở đây:
        # mở trận để giao diện cho người chơi đánh từng hiệp.
        doi_thu = TL_DOI_THU.get(tran.get("doi_thu"))
        if doi_thu is None:
            return {"loi": f"Không tìm thấy đối thủ {tran.get('doi_thu')}"}
        state["tran_truyen"] = _bat_dau_tran(state, tran, doi_thu)
        ket_qua = _goi_y(state)
        ket_qua["thong_bao"] = tb
        return ket_qua

    _chuyen_doan(state, lc["den"])
    ket_qua = _goi_y(state)
    ket_qua["thong_bao"] = tb
    return ket_qua


def _boi_canh(state: dict) -> str:
    """Bối cảnh ngắn cho AI nhận diện hành động tự do."""
    if state.get("ket_thuc"):
        return "Chương đã khép lại."
    d = _doan(state)
    npc = ", ".join(
        f"{ten} ({'đã chết' if v.get('da_chet') else (v.get('quan_he') or 'đã gặp')})"
        for ten, v in state["npc"].items())
    return (
        f"Xuất thân người chơi: {state.get('xuat_than', '')}. "
        f"Đoạn: {d.get('boi_canh', '')}. Cảnh giới: {state['canh_gioi']}. "
        f"Sinh lực {state['chi_so']['sinh_luc']['hien']}/{state['chi_so']['sinh_luc']['max']}. "
        f"NPC đã gặp: {npc or 'chưa gặp ai'}."
    )


def _so_nguyen(v) -> int | None:
    """Ép về số nguyên nếu hợp lệ; ngược lại trả None."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return int(v)


def _loc_y_dinh(state: dict, y: dict) -> dict:
    """Chỉ giữ thay đổi hợp lệ: khoá đã biết + NPC đã gặp + trong giới hạn.

    Chống dữ liệu rác từ AI: None, chuỗi, số ngoài miền, NPC lạ.
    """
    hu: dict = {}
    for khoa, (lo, hi) in (("sinh_luc", (-15, 10)), ("tu_vi", (0, 8)),
                           ("bac", (-10, 10)), ("than_niem", (0, 2))):
        n = _so_nguyen(y.get(khoa))
        if n is not None:
            hu[khoa] = max(lo, min(hi, n))
    return hu


def hanh_dong_tu_do(state: dict, van_ban: str, AI=None) -> dict:
    """Người chơi gõ hành động tự do.

    Chế độ không AI: trả về đoạn kể chung và GIỮ NGUYÊN đoạn hiện tại (không lạc truyện).
    Chế độ có AI: AI đọc hành động → áp thay đổi chỉ số NHỎ (đã lọc), rồi kể lại đoạn.
    Đoạn truyện KHÔNG đổi — chỉ chỉ số thay đổi.
    """
    van_ban = van_ban.strip() if isinstance(van_ban, str) else ""
    if not van_ban:
        return {"loi": "Hãy nhập hành động"}
    if state.get("ket_thuc"):
        return {"loi": "Chương đã khép lại"}
    d = _doan(state)
    _ghi_nhat_ky(state, f"Tự do: {van_ban}")
    hien_thi = van_ban[3:] if van_ban.lower().startswith("ta ") else van_ban
    tb = [f"(tự do) Ta {hien_thi}…"]
    y_dinh: dict = {}
    if AI is not None:
        try:
            if AI.san_sang():
                y_dinh = AI.nhan_dien(van_ban, _boi_canh(state))
        except Exception:  # noqa: BLE001 - AI lỗi thì bỏ qua, không áp gì
            y_dinh = {}
    if not isinstance(y_dinh, dict):
        y_dinh = {}
    hu = _loc_y_dinh(state, y_dinh)
    if hu:
        tb.extend(_ap_hieu_ung(state, hu))
    if y_dinh.get("nhan_xet"):
        tb.append(f"⟡ {y_dinh['nhan_xet']}")

    ket_qua = _goi_y(state)
    ket_qua["thong_bao"] = tb
    if AI is not None:
        try:
            if AI.san_sang():
                thay_doi = "; ".join(tb[1:]) or "không đổi chỉ số"
                ket_qua["ke"] = AI.ke_lai(d.get("ke", ""), van_ban, thay_doi)
                tb.append("AI kể: kết quả có thể khác mỗi lần")
                return ket_qua
        except Exception:  # noqa: BLE001 - AI lỗi thì rơi về chế độ viết sẵn
            pass
    ket_qua["ke"] = (
        f"Ta {van_ban}. Chưa có gì đổi khác rõ rệt, nhưng ta cảm thấy "
        f"thời cơ đang tới gần.\n\n" + (d.get("ke", "") or "")
    )
    return ket_qua


def _chuyen_doan(state: dict, den: str) -> None:
    if state["doan_hien_tai"] not in state["da_qua"]:
        state["da_qua"].append(state["doan_hien_tai"])
    state["doan_hien_tai"] = den
    ch = load_chuong(state["chuong"])
    if den not in ch["_theo_id"]:
        state["ket_thuc"] = True


def _ghi_nhat_ky(state: dict, viec: str) -> None:
    state["nhat_ky"].append({"luc": datetime.now().isoformat(timespec="seconds"), "viec": viec})
    if len(state["nhat_ky"]) > 60:
        state["nhat_ky"] = state["nhat_ky"][-60:]


# ---------------------------------------------------------------- lưu / nạp

def _safe_name(ten: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "_", ten)[:40] or "khach"


def luu(state: dict, slot: str) -> str:
    os.makedirs(SAVES_DIR, exist_ok=True)
    path = os.path.join(SAVES_DIR, f"{_safe_name(slot)}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    return path


def nap(slot: str) -> dict | None:
    path = os.path.join(SAVES_DIR, f"{_safe_name(slot)}.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        state = json.load(f)
    # Bản lưu trước khi tách hai ví: `linh_thach` từng là BÍ DANH của `bac`, nên
    # bản lưu cũ chỉ có một trong hai khoá và cả hai đều là bạc. Nay `linh_thach`
    # là ví riêng — chỉ đọc nó khi bản lưu đã có `phien_ban_tien`, còn không thì
    # coi như bản cũ và dồn hết về bạc.
    if "phien_ban_tien" not in state:
        if "bac" not in state:
            state["bac"] = state.pop("linh_thach", 0)
        state.pop("linh_thach", None)
    state["linh_thach"] = int(state.get("linh_thach") or 0)
    state["phien_ban_tien"] = PHIEN_BAN_TIEN
    if "mo_tu_luyen" not in state:
        state["mo_tu_luyen"] = _da_qua_cong_mo(state)
    # Động phủ chỉ mở ở Chương 2. Bản lưu cũ đang mở ở Chương 1 phải đóng lại,
    # kể cả khi người chơi đã từng vào động phủ trước đây.
    if int(state.get("chuong") or 1) == 1:
        state["mo_tu_luyen"] = False
        state["trong_dong"] = False
    elif int(state.get("chuong") or 1) == 2:
        state["mo_tu_luyen"] = True
    state.setdefault("da_nhac_dong_phu", False)
    _dam_bao_chi_so(state)
    _trang_bi(state)
    return state


def _da_qua_cong_mo(state: dict) -> bool:
    """Bản lưu cũ chưa có `mo_tu_luyen`: mở nếu người chơi đã đi qua đoạn cho phép.

    Không suy ra từ số ngày đã dùng: người chơi có thể đã tiêu ngày ở chương trước.
    Chỉ tin `da_qua` — nó ghi đúng những đoạn đã bước vào.
    """
    try:
        ch = load_chuong(state.get("chuong") or 1)
    except (OSError, ValueError, KeyError):
        return False
    da_di = set(state.get("da_qua") or [])
    if state.get("doan_hien_tai"):
        da_di.add(state["doan_hien_tai"])
    return any(d.get("mo_tu_luyen") and d.get("id") in da_di for d in ch["doan"])


def tom_tat(state: dict) -> str:
    """Tóm tắt luỹ tiến — dùng cho thẻ ngữ cảnh gửi AI (tiết kiệm token)."""
    if state.get("ket_thuc"):
        return f"Chương {state['chuong']} đã khép lại."
    d = _doan(state)
    npcs = ", ".join(
        f"{ten} ({'đã chết' if v.get('da_chet') else (v.get('quan_he') or 'đã gặp')})"
        for ten, v in state["npc"].items()
    ) or "chưa gặp ai"
    return (
        f"Chương {state['chuong']}: {load_chuong(state['chuong'])['ten']}. "
        f"Đoạn {d['id']} ({d.get('boi_canh')}). "
        f"Cảnh giới {state['canh_gioi']}, bạc {state['bac']}, "
        f"linh thạch {int(state.get('linh_thach') or 0)}. "
        f"Nhân vật đã gặp: {npcs}. "
        f"Sự kiện: {', '.join(state['co_su_kien']) or 'chưa có'}."
    )
