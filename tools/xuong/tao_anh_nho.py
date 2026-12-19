# -*- coding: utf-8 -*-
"""Tạo ảnh nhỏ cho ảnh cảnh: docs/assets/scene/nho/ từ docs/assets/scene/.

Lúc chạy truyện, game tải bản nhỏ (rộng 300px) trước cho nhẹ, bấm vào mới mở bản
gốc. Thay ảnh gốc mà quên bản nhỏ thì game vẫn hiện ảnh cũ — nên mỗi lần thay
ảnh phải chạy lại tệp này.

    python3 tools/xuong/tao_anh_nho.py             # tạo bản thiếu/lệch, dọn bản mồ côi
    python3 tools/xuong/tao_anh_nho.py --tat-ca    # tạo lại tất cả
    python3 tools/xuong/tao_anh_nho.py --kiem-tra  # chỉ kiểm, mã thoát 1 nếu còn lệch

Bản nhỏ cũ hay mới được xác định bằng dấu vân tay nội dung ảnh gốc ghi trong
docs/assets/anh-phien-ban.json (không dùng giờ sửa tệp: bản clone mới cho mọi
tệp cùng một giờ, nên giờ sửa không nói được gì). Tệp dấu ấy cũng là `?v=` mà
play.html gắn vào địa chỉ ảnh để Safari không dùng bản cũ trong 10 phút.
"""
import argparse
import hashlib
import io
import json
import os
import sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCENE = os.path.join(GOC, "docs", "assets", "scene")
NHO = os.path.join(SCENE, "nho")
DAU = os.path.join(GOC, "docs", "assets", "anh-phien-ban.json")
RONG = 300          # bề rộng bản nhỏ
CHAT = 82           # chất lượng JPEG của bản nhỏ
DUOI = (".jpg", ".jpeg", ".png")


def anh_goc():
    return sorted(f for f in os.listdir(SCENE)
                  if f.lower().endswith(DUOI) and os.path.isfile(os.path.join(SCENE, f)))


def duong_nho(ten):
    return os.path.join(NHO, ten)


def bam_tep(duong, ngan=10):
    h = hashlib.md5()
    with open(duong, "rb") as f:
        for khoi in iter(lambda: f.read(1 << 20), b""):
            h.update(khoi)
    return h.hexdigest()[:ngan]


def doc_dau():
    try:
        with io.open(DAU, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def do_lech(ten, bam_nguon, bam_cu):
    """Vì sao bản nhỏ cần tạo lại; trả "" nếu đã đúng."""
    nguon, dich = os.path.join(SCENE, ten), duong_nho(ten)
    if not os.path.exists(dich):
        return "thiếu"
    if bam_cu.get(ten) != bam_nguon:
        return "ảnh gốc đã đổi"
    if os.path.getsize(dich) >= os.path.getsize(nguon):
        return "nặng hơn ảnh gốc"
    from PIL import Image
    with Image.open(nguon) as im:
        rong_mong = min(RONG, im.width)
    with Image.open(dich) as im:
        if im.width != rong_mong:
            return f"rộng {im.width}px, cần {rong_mong}px"
    return ""


def tao(nguon, dich):
    from PIL import Image, ImageOps
    with Image.open(nguon) as im:
        im = ImageOps.exif_transpose(im)
        rong = min(RONG, im.width)
        cao = max(1, round(im.height * rong / im.width))
        nho = im.resize((rong, cao), Image.LANCZOS)
        if dich.lower().endswith(".png"):
            nho.convert("RGBA").save(dich, "PNG", optimize=True)
        else:
            nho.convert("RGB").save(dich, "JPEG", quality=CHAT, optimize=True)


def dau_phien_ban(ten_anh):
    """Dấu `v` cho `?v=`: đổi bất kỳ ảnh gốc hay ảnh nhỏ nào là đổi dấu."""
    h = hashlib.md5()
    for ten in ten_anh:
        for duong in (os.path.join(SCENE, ten), duong_nho(ten)):
            if os.path.exists(duong):
                h.update(ten.encode("utf-8"))
                h.update(str(os.path.getsize(duong)).encode())
                h.update(bytes.fromhex(bam_tep(duong, 32)))
    return h.hexdigest()[:10]


def ghi_dau(ten_anh, bam_nguon, kiem_tra):
    du_lieu = {
        "v": dau_phien_ban(ten_anh),
        "so_anh": len(ten_anh),
        "nguon": bam_nguon,
        "ghi_chu": "Dấu phiên bản ảnh cảnh — tools/xuong/tao_anh_nho.py tự ghi.",
    }
    moi = json.dumps(du_lieu, ensure_ascii=False, indent=1) + "\n"
    cu = ""
    if os.path.exists(DAU):
        cu = io.open(DAU, encoding="utf-8").read()
    if cu == moi:
        return du_lieu["v"], False
    if not kiem_tra:
        io.open(DAU, "w", encoding="utf-8").write(moi)
    return du_lieu["v"], True


def main():
    ap = argparse.ArgumentParser(description="Tạo ảnh nhỏ cho ảnh cảnh.")
    ap.add_argument("--tat-ca", action="store_true", help="tạo lại tất cả")
    ap.add_argument("--kiem-tra", action="store_true", help="chỉ kiểm, không ghi")
    ap.add_argument("--don-dep", action="store_true", help="xoá ảnh nhỏ không còn ảnh gốc")
    a = ap.parse_args()

    try:
        import PIL  # noqa: F401
    except ImportError:
        print("Thiếu Pillow. Cài: pip install Pillow")
        return 2
    os.makedirs(NHO, exist_ok=True)

    ten_anh = anh_goc()
    bam_cu = doc_dau().get("nguon") or {}
    bam_nguon = {ten: bam_tep(os.path.join(SCENE, ten)) for ten in ten_anh}

    con_lech, tao_moi = [], []
    for ten in ten_anh:
        ly_do = "tạo lại tất cả" if a.tat_ca else do_lech(ten, bam_nguon[ten], bam_cu)
        if not ly_do:
            continue
        con_lech.append((ten, ly_do))
        if not a.kiem_tra:
            tao(os.path.join(SCENE, ten), duong_nho(ten))
            tao_moi.append(ten)

    mo_coi = sorted(f for f in os.listdir(NHO)
                    if f.lower().endswith(DUOI) and f not in bam_nguon)
    if mo_coi and a.don_dep and not a.kiem_tra:
        for ten in mo_coi:
            os.remove(duong_nho(ten))

    v, dau_doi = ghi_dau(ten_anh, bam_nguon, a.kiem_tra)

    if a.kiem_tra:
        for ten, ly_do in con_lech:
            print(f"  ✗ {ten}: {ly_do}")
        for ten in mo_coi:
            print(f"  ✗ {ten}: ảnh nhỏ mồ côi (không có ảnh gốc)")
        if dau_doi:
            print("  ✗ docs/assets/anh-phien-ban.json: dấu chưa cập nhật")
        hong = len(con_lech) + len(mo_coi) + (1 if dau_doi else 0)
        print(f"Ảnh nhỏ: {hong} chỗ lệch / {len(ten_anh)} ảnh gốc.")
        return 1 if hong else 0

    print(f"Ảnh nhỏ: tạo lại {len(tao_moi)}, giữ nguyên {len(ten_anh) - len(tao_moi)}"
          f"{f', dọn {len(mo_coi)} mồ côi' if mo_coi and a.don_dep else ''}"
          f" · dấu phiên bản v={v}{' (mới)' if dau_doi else ''}")
    if mo_coi and not a.don_dep:
        print(f"  ⚠️ {len(mo_coi)} ảnh nhỏ mồ côi: {', '.join(mo_coi)} — thêm --don-dep để xoá.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
