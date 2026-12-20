"""Kiem van phong — tieu chi #22 va #23.

#22 Cau ket doan la TOM TAT TRUU TUONG thay cho canh cu the.
    Loi that: c2_p12 / c2_d15 ket bang "Ta biet mot thu ma Han Lap khong biet
    ta biet." Cau nay NEN toan bo ngu canh (Han Lap dinh ban sach, sach co co
    duyen, Tuyet Co biet) thanh mot cau truu tuong. Nguoi doc khong hieu gi,
    va hai lua chon "Noi / Giau" thanh hai nut bam vo nghia.

#23 Lua chon khong du thong tin de can.
    Nhan lua chon phai truy duoc ve mot thu DA XUAT HIEN trong chinh doan.
    Neu nhan noi ve mot vat / viec khong co trong doan, nguoi choi khong biet
    minh dang chon cai gi.

Chay: python3 tools/cot-truyen/kiem_van_phong.py [--chuong 1 2 3]
Thoat 1 neu co loi (de cam vao bo test).
"""
import argparse
import io
import json
import re
import sys

# Cau ket doan mo bang mot trong cac cum nay = dau hieu tom tat truu tuong.
MAU_TOM_TAT = (
    r"^Ta biết\b",
    r"^Ta hiểu\b",
    r"^Ta đã biết\b",
    r"^Ta không biết vì sao\b",
    r"^Đó là\b",
    r"^Đó mới là\b",
    r"^Đó chính là\b",
    r"^Điều đó\b",
    r"^Đấy là\b",
    r"^Có một thứ\b",
    r"^Ta biết một thứ\b",
)

# Tu truu tuong: xuat hien nhieu thi cau nghieng ve tom tat, khong ta canh.
TU_TRUU_TUONG = (
    "thứ", "điều", "cảm giác", "cái gì đó", "một loại", "ý nghĩa",
    "số phận", "duyên", "cơ duyên", "bí mật", "sự thật",
)

NGUONG_TU = 5  # câu kết ngan hon nguong nay la thoai cut, bo qua

# Nhan lua chon chi duoc nhac toi vat nay neu vat da xuat hien trong chuong.
VAT_CU_THE = (
    "sách", "quyển", "ngọc", "lệnh", "bình", "kiếm", "đan", "túi", "hòm",
    "ngọc cốt", "phù lục", "linh thạch", "sổ tay", "mảnh ngọc", "cái bình",
)


def _cau(van):
    return [c.strip() for c in re.split(r"(?<=[.!?…])\s+", van) if c.strip()]


def _doan(van):
    return [p.strip() for p in re.split(r"\n\s*\n", van) if p.strip()]


MO_NGOAC = "\"“"
DONG_NGOAC = "\"”"


def _cac_cau_va_thoai(doan_van):
    """Tra ve (cau, la_thoai) cho tung cau trong doan.

    Khong the chi nhin ky tu dau cau: thoai dai thuong mo ngoac o cau truoc roi
    keo sang cau sau, nen phai dem so ngoac da mo chua dong.
    """
    ket = []
    mo = 0
    for cau in _cau(doan_van):
        la_thoai = mo % 2 == 1 or cau[0] in MO_NGOAC
        ket.append((cau, la_thoai))
        mo += sum(cau.count(ch) for ch in MO_NGOAC)
        mo -= sum(cau.count(ch) for ch in DONG_NGOAC)
    return ket


def kiem_22(doan_id, van):
    """Tra ve cau ket doan nghi la tom tat truu tuong.

    Chi bat khi: la LOI KE (khong phai thoai), >= NGUONG_TU tu, va mo bang
    mau tom tat. Cau thoai cut nhu "Ta biet." la dung giong nhan vat, bo qua.
    """
    loi = []
    for p in _doan(van):
        cau = _cac_cau_va_thoai(p)
        if not cau:
            continue
        cuoi, la_thoai = cau[-1]
        if la_thoai:
            continue
        if len(cuoi.split()) < NGUONG_TU:
            continue
        if not any(re.match(m, cuoi) for m in MAU_TOM_TAT):
            continue
        loi.append((doan_id, cuoi, len(cuoi.split())))
    return loi


def kiem_23(doan_id, doan, van_truoc):
    """Nhan lua chon nhac vat cu the chua tung xuat hien trong chuong.

    Khong so nhan voi chinh doan: nhan thuong mo ta viec SAP lam ("Di tim
    Han Lap"), nen doi chieu voi doan la sai. Cai can bat la vat duoc nhac
    toi ma nguoi doc chua tung thay — vi du "cuon sach mua duoc o quay ben
    kia" trong khi ca chuong chi noi sach la di vat.
    """
    loi = []
    lua_chon = doan.get("lua_chon") or []
    if len(lua_chon) < 2:
        return loi

    for lc in lua_chon:
        nhan = lc.get("chu", "").lower()
        for vat in VAT_CU_THE:
            if vat in nhan and vat not in van_truoc:
                loi.append((doan_id, lc.get("chu", ""), vat))
    return loi


def chay(so_chuong):
    tong22 = tong23 = 0
    for ch in so_chuong:
        duong = f"game/chapters/chuong{ch}.json"
        d = json.load(io.open(duong, encoding="utf-8"))
        van_truoc = ""
        for doan in d["doan"]:
            for loi in kiem_22(doan["id"], doan.get("ke", "")):
                tong22 += 1
                print(f"[#22] {loi[0]:16s} câu kết {loi[2]:2d} từ: {loi[1][:88]}")
            for loi in kiem_23(doan["id"], doan, van_truoc):
                tong23 += 1
                print(f"[#23] {loi[0]:16s} nhãn '{loi[1][:50]}' — vật '{loi[2]}' chưa từng xuất hiện")
            van_truoc += "\n" + doan.get("ke", "")
    print(f"\nKẾT QUẢ: #22 {tong22} chỗ · #23 {tong23} chỗ")
    return tong22 + tong23


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chuong", nargs="*", type=int, default=[1, 2, 3])
    a = ap.parse_args()
    sys.exit(1 if chay(a.chuong) else 0)


if __name__ == "__main__":
    main()
