# -*- coding: utf-8 -*-
"""Báo cáo dung lượng kho để quyết định chuyển file nặng đi nơi khác.

Chỉ đọc, không sửa gì. Chạy: python3 tools/ban-giao/bao_cao_dung_luong.py
"""
import subprocess
from collections import defaultdict
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent.parent


def git(*args):
    return subprocess.run(["git", *args], cwd=GOC, capture_output=True, text=True, check=True).stdout


def chinh():
    ra = subprocess.run(["git", "ls-files", "-z"], cwd=GOC, capture_output=True, check=True).stdout
    tong = 0
    theo_thu_muc = defaultdict(int)
    tep = []
    for ten in ra.decode("utf-8").split("\0"):
        if not ten:
            continue
        p = GOC / ten
        if not p.is_file():
            continue
        n = p.stat().st_size
        tong += n
        theo_thu_muc[ten.split("/")[0] if "/" in ten else "(gốc)"] += n
        tep.append((n, ten))
    return tong, theo_thu_muc, sorted(tep, reverse=True)


def mb(n):
    return f"{n / 1024 / 1024:.1f} MB"


if __name__ == "__main__":
    tong, theo_thu_muc, tep = chinh()
    print("Tệp đang dùng (không tính lịch sử):", mb(tong))
    print("\nTheo thư mục:")
    for ten, n in sorted(theo_thu_muc.items(), key=lambda x: -x[1])[:10]:
        print(f"  {ten:20s} {mb(n)}")
    print("\n15 tệp nặng nhất:")
    for n, ten in tep[:15]:
        print(f"  {mb(n):>9s}  {ten}")
    print("\nLịch sử git:")
    print(git("count-objects", "-vH").strip())
