# -*- coding: utf-8 -*-
"""Chép dữ liệu chương từ nguồn chuẩn (game/) sang bản web (docs/game/du-lieu/).

Nguồn chuẩn: game/chapters/*.json, game/tinh_cach.json, game/xuat_than.json.
Bản web chỉ là bản chép, không sửa tay.

Chạy:
    python3 tools/ban-giao/dong_bo_du_lieu.py          # chép
    python3 tools/ban-giao/dong_bo_du_lieu.py --check  # chỉ kiểm, lệch thì báo lỗi
"""
import filecmp
import shutil
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent.parent
NGUON = GOC / "game"
DICH = GOC / "docs" / "game" / "du-lieu"

CAP = [
    (NGUON / "chapters" / "chuong1.json", DICH / "chuong1.json"),
    (NGUON / "chapters" / "chuong2.json", DICH / "chuong2.json"),
    (NGUON / "chapters" / "chuong3.json", DICH / "chuong3.json"),
    (NGUON / "tinh_cach.json", DICH / "tinh_cach.json"),
    (NGUON / "xuat_than.json", DICH / "xuat_than.json"),
]


def kiem_tra():
    loi = []
    for nguon, dich in CAP:
        if not nguon.is_file():
            loi.append(f"thiếu nguồn: {nguon.relative_to(GOC)}")
        elif not dich.is_file():
            loi.append(f"thiếu bản web: {dich.relative_to(GOC)}")
        elif not filecmp.cmp(nguon, dich, shallow=False):
            loi.append(f"lệch: {nguon.relative_to(GOC)} != {dich.relative_to(GOC)}")
    return loi


def chep():
    DICH.mkdir(parents=True, exist_ok=True)
    for nguon, dich in CAP:
        shutil.copyfile(nguon, dich)
        print(f"đã chép {nguon.relative_to(GOC)} -> {dich.relative_to(GOC)}")


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        loi = kiem_tra()
        if loi:
            print("Dữ liệu chưa đồng bộ:")
            for d in loi:
                print(" -", d)
            sys.exit(1)
        print("Dữ liệu chương đã đồng bộ.")
        sys.exit(0)

    chep()
    loi = kiem_tra()
    if loi:
        print("Sau khi chép vẫn còn lệch:")
        for d in loi:
            print(" -", d)
        sys.exit(1)
    print("Xong: bản web đã khớp nguồn chuẩn.")
