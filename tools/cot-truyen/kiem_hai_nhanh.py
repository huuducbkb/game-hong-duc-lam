"""Kiem hai nhanh — quy tac phu "Hai dong thoi gian".

Nhanh `tan_tu` (`c*_d*`) va `mon_phai` (`c*_p*`) la HAI DONG THOI GIAN rieng:
khong duoc dung chung canh, chung loi ke, chung thoai.

Loi that (do 2026-11-17): chuong 2 co 16/79 doan nhanh P gan y het mot doan
nhanh D, trong do:
    c2_p19 == c2_d22                  (trung 100% byte)
    c2_p23c_thang == c2_d27c_thang    (trung 100% byte)
    c2_p17 / c2_d20                   (chi khac "di theo" / "di voi")
Nguoi choi hai nhanh doc cung mot canh, nen lua chon xuat than mat y nghia.

Quy tac phu nay co trong tai-lieu/BO-TIEU-CHI-VIET-COT-TRUYEN.md tu lau, nhung KHONG co tool
nao kiem — nen 580 test van xanh trong khi quy tac bi vi pham 16 lan.

Chay: python3 tools/cot-truyen/kiem_hai_nhanh.py [--chuong 1 2 3] [--nguong 0.80]
Thoat 1 neu co cap vuot nguong.
"""
import argparse
import difflib
import io
import json
import re
import sys

NGUONG = 0.80


def _chuan(s):
    """Bo khoang trang thua va dau cau de so noi dung, khong so dinh dang."""
    s = re.sub(r"\s+", " ", s)
    return re.sub(r"[“”\"'.,!?…—–-]", "", s).strip().lower()


def _nhanh(doan):
    m = re.match(r"c\d+_([pd])", doan["id"])
    return m.group(1) if m else None


def so_cap(ds_doan, nguong):
    P = [x for x in ds_doan if _nhanh(x) == "p"]
    D = [x for x in ds_doan if _nhanh(x) == "d"]
    ket = []
    for p in P:
        a = _chuan(p.get("ke", ""))
        if not a:
            continue
        tot = None
        for d in D:
            b = _chuan(d.get("ke", ""))
            if not b:
                continue
            r = difflib.SequenceMatcher(None, a, b).ratio()
            if tot is None or r > tot[0]:
                tot = (r, d["id"])
        if tot and tot[0] >= nguong:
            ket.append((tot[0], p["id"], tot[1]))
    return ket, len(P), len(D)


def trung_dich(ds_doan):
    """Cac doan co hai lua chon cung `den` — lua chon mat gia tri (#8)."""
    loi = []
    for x in ds_doan:
        dens = [c.get("den") for c in x.get("lua_chon", []) if c.get("den")]
        if len(dens) != len(set(dens)):
            loi.append(x["id"])
    return loi


def chay(so_chuong, nguong):
    tong = 0
    for ch in so_chuong:
        duong = f"game/chapters/chuong{ch}.json"
        d = json.load(io.open(duong, encoding="utf-8"))
        ket, np_, nd = so_cap(d["doan"], nguong)
        trung = trung_dich(d["doan"])
        print(f"=== chuong {ch}: nhánh P {np_} đoạn · nhánh D {nd} đoạn · trùng đích {len(trung)}")
        if not ket:
            print("  không có cặp nào vượt ngưỡng")
        for r, a, b in sorted(ket, reverse=True):
            tong += 1
            print(f"  {r:.3f}  {a:16s} ≈ {b}")
        for x in trung:
            tong += 1
            print(f"  trùng đích: {x}")
    print(f"\nKẾT QUẢ: {tong} lỗi (cặp vượt ngưỡng {nguong:.2f} + trùng đích)")
    return tong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chuong", nargs="*", type=int, default=[1, 2, 3])
    ap.add_argument("--nguong", type=float, default=NGUONG)
    a = ap.parse_args()
    sys.exit(1 if chay(a.chuong, a.nguong) else 0)


if __name__ == "__main__":
    main()
