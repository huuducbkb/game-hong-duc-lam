"""Lop 2 chong quen — so SO TIEN DO voi JSON THAT.

So tay `tai-lieu/VIET-LAI-CHUONG2.md` ghi trang thai tung doan. Tool nay doi
chieu ba nguon, de khong the bao "da xong" ma may khong xac nhan:

  1. So tay        — dong nao ghi ✅ / ⏭️
  2. JSON that     — `game/chapters/chuong2.json` con doan do khong
  3. Dau vet sua    — md5 doan co khac ban goc trong git khong

Ba phep kiem:
  A. Doan ghi ✅ ma noi dung VAN Y BAN GOC  -> bao "xong khong that".
  B. Doan KHONG co trong so tay             -> bao "so tay thieu dong".
  C. Doan co trong so tay ma JSON khong co  -> bao "doan da bi xoa, so tay loi".

Chay: python3 tools/cot-truyen/kiem_viet_lai.py [--nghiem] [--chi-tiet]
  --nghiem   : thoat 1 neu con doan chua xong (dung cho bo test)
  --chi-tiet : in ca danh sach doan con lai
"""
import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys

SO_TAY = "tai-lieu/VIET-LAI-CHUONG2.md"
JSON_CHUONG = "game/chapters/chuong2.json"
MOC_GOC = "HEAD"


def _doc_so_tay():
    """Tra ve {id: trang_thai}."""
    if not os.path.exists(SO_TAY):
        raise SystemExit(
            f"Không có {SO_TAY} — sổ của bản 166 đoạn đã lưu trữ ở "
            "tai-lieu/luu-tru/VIET-LAI-CHUONG2-cu.md.\n"
            "Chương 2 nay viết theo cụm: dùng tools/cot-truyen/kiem_cum_chuong2.py.")
    s = io.open(SO_TAY, encoding="utf-8").read()
    ket = {}
    for m in re.finditer(r"^\|\s*`([^`]+)`\s*\|\s*(\S+)", s, re.M):
        ket[m.group(1)] = m.group(2)
    return ket


def _doc_json():
    d = json.load(io.open(JSON_CHUONG, encoding="utf-8"))
    return {x["id"]: x.get("ke", "") for x in d["doan"]}


def _doc_goc():
    """Doc ban goc tu git. Khong co git thi tra ve {}."""
    try:
        s = subprocess.run(
            ["git", "show", f"{MOC_GOC}:{JSON_CHUONG}"],
            capture_output=True, text=True, check=True,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {}
    d = json.loads(s)
    return {x["id"]: x.get("ke", "") for x in d["doan"]}


def _md5(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def kiem():
    so_tay = _doc_so_tay()
    hien_tai = _doc_json()
    goc = _doc_goc()

    loi_a, loi_b, loi_c = [], [], []

    for i in hien_tai:
        if i not in so_tay:
            loi_b.append(i)

    for i in so_tay:
        if i not in hien_tai:
            loi_c.append(i)

    for i, tt in so_tay.items():
        if tt in ("✅", "⏭️") and i in hien_tai and i in goc:
            if _md5(hien_tai[i]) == _md5(goc[i]):
                loi_a.append(i)

    return so_tay, hien_tai, loi_a, loi_b, loi_c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nghiem", action="store_true")
    ap.add_argument("--chi-tiet", action="store_true")
    a = ap.parse_args()

    so_tay, hien_tai, loi_a, loi_b, loi_c = kiem()

    xong = sum(1 for v in so_tay.values() if v in ("✅", "⏭️"))
    dang = sum(1 for v in so_tay.values() if v == "🔄")
    chua = sum(1 for v in so_tay.values() if v == "⬜")
    tong = len(so_tay)

    print(f"SỔ TAY: {tong} đoạn · ✅ {xong} · 🔄 {dang} · ⬜ {chua}")
    print(f"JSON  : {len(hien_tai)} đoạn")

    if loi_a:
        print(f"\n[LỖI A] {len(loi_a)} đoạn ghi xong nhưng nội dung VẪN Y BẢN GỐC:")
        for i in loi_a:
            print(f"   {i}  (md5 trùng {MOC_GOC})")

    if loi_b:
        print(f"\n[LỖI B] {len(loi_b)} đoạn có trong JSON mà THIẾU dòng trong sổ tay:")
        for i in loi_b:
            print(f"   {i}")

    if loi_c:
        print(f"\n[LỖI C] {len(loi_c)} đoạn có trong sổ tay mà KHÔNG có trong JSON:")
        for i in loi_c:
            print(f"   {i}")

    if a.chi_tiet:
        con = [i for i, v in so_tay.items() if v == "⬜"]
        print(f"\nCÒN LẠI {len(con)} đoạn: {', '.join(con)}")

    co_loi = bool(loi_a or loi_b or loi_c)
    print(f"\nKẾT LUẬN: {'CÓ LỖI' if co_loi else 'khớp'} · còn {chua} đoạn chưa viết")

    if a.nghiem:
        sys.exit(1 if (co_loi or chua) else 0)


if __name__ == "__main__":
    main()
