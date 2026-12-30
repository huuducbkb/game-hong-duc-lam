#!/usr/bin/env python3
"""Làm nét ảnh Tiểu nhị Khoái Lạc Oa (docs/assets/klo/klo_npc_taq_mon_*.png).

Chỉ làm nét (unsharp mask) — KHÔNG đổi kích thước, KHÔNG cắt, KHÔNG tách nền,
KHÔNG đổi tên tệp, giữ nguyên kênh alpha.

    python3 tools/xuong/lam_net_anh_klo.py --thu    # xem trước, không ghi
    python3 tools/xuong/lam_net_anh_klo.py          # chạy, ghi đè tại chỗ
    python3 tools/xuong/lam_net_anh_klo.py --check  # kiểm sổ đã làm nét còn khớp
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageFilter

GOC = Path(__file__).resolve().parents[2]
THU_MUC = GOC / "docs" / "assets" / "klo"
SO = THU_MUC / "lam-net-anh-klo.json"
MAU = "klo_npc_taq_mon_*.png"


def bam(duong: Path) -> str:
    h = hashlib.sha256()
    with duong.open("rb") as f:
        for khuc in iter(lambda: f.read(1 << 20), b""):
            h.update(khuc)
    return h.hexdigest()


def do_net(duong: Path, ban_kinh: float, phan_tram: int, nguong: int) -> dict:
    im = Image.open(duong)
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    rgb = im.convert("RGB").filter(
        ImageFilter.UnsharpMask(radius=ban_kinh, percent=phan_tram, threshold=nguong)
    )
    ra = Image.merge("RGBA", (*rgb.split(), im.getchannel("A")))
    ra.save(duong, format="PNG", optimize=True)
    return {"rong": im.width, "cao": im.height}


def doc_so() -> dict:
    if not SO.exists():
        return {"luong": {"ban_kinh": 1.2, "phan_tram": 90, "nguong": 3}, "tep": {}}
    return json.loads(SO.read_text(encoding="utf-8"))


def ghi_so(so: dict) -> None:
    SO.write_text(json.dumps(so, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def chay(thu: bool, ban_kinh: float, phan_tram: int, nguong: int) -> int:
    ds = sorted(THU_MUC.glob(MAU))
    if not ds:
        print("Không thấy ảnh nào để làm nét.")
        return 1
    so = doc_so()
    so["luong"] = {"ban_kinh": ban_kinh, "phan_tram": phan_tram, "nguong": nguong}
    tep = so.setdefault("tep", {})
    moi = bo = 0
    for duong in ds:
        khoa = duong.name
        truoc = duong.stat().st_size
        if tep.get(khoa) == bam(duong):
            bo += 1
            continue
        if thu:
            print(f"  · {khoa}: {truoc / 1024:.0f} KB → sẽ làm nét")
            moi += 1
            continue
        kt = do_net(duong, ban_kinh, phan_tram, nguong)
        tep[khoa] = bam(duong)
        sau = duong.stat().st_size
        print(f"  ✓ {khoa}: {kt['rong']}×{kt['cao']} · {truoc / 1024:.0f} KB → {sau / 1024:.0f} KB")
        moi += 1
    if not thu:
        # ảnh đã bị xoá khỏi kho thì bỏ luôn khỏi sổ, khỏi báo hỏng oan
        for k in [k for k in tep if not (THU_MUC / k).exists()]:
            tep.pop(k)
        ghi_so(so)
    print(f"\n{'Sẽ làm nét' if thu else 'Đã làm nét'}: {moi} ảnh · bỏ qua (đã nét): {bo} · tổng {len(ds)}")
    return 0


def kiem() -> int:
    so = doc_so()
    tep = so.get("tep") or {}
    hong = []
    for khoa, ma in tep.items():
        duong = THU_MUC / khoa
        if not duong.exists():
            continue  # ảnh đã xoá — không phải lỗi của sổ
        if bam(duong) != ma:
            hong.append(f"{khoa}: tệp đã đổi sau khi làm nét")
    print(f"Sổ làm nét: {len(tep)} ảnh · hỏng: {len(hong)}")
    for d in hong:
        print("  ✗", d)
    return 1 if hong else 0


def main() -> int:
    p = argparse.ArgumentParser(description="Làm nét ảnh Tiểu nhị Khoái Lạc Oa (giữ nguyên cỡ + alpha).")
    p.add_argument("--thu", action="store_true", help="chỉ in danh sách, không ghi")
    p.add_argument("--check", action="store_true", help="kiểm sổ làm nét còn khớp tệp")
    p.add_argument("--ban-kinh", type=float, default=1.2)
    p.add_argument("--phan-tram", type=int, default=90)
    p.add_argument("--nguong", type=int, default=3)
    a = p.parse_args()
    if a.check:
        return kiem()
    return chay(a.thu, a.ban_kinh, a.phan_tram, a.nguong)


if __name__ == "__main__":
    sys.exit(main())
