#!/usr/bin/env python3
"""Nén ảnh tài nguyên trước khi lưu vào game (mức "vừa").

Quy tắc:
  - Ảnh cần trong suốt (seal, avatar-ring) -> giữ PNG + alpha, thu nhỏ.
  - Ảnh khung dùng border-image (panel-story, btn-choice) -> GIỮ NGUYÊN CỠ,
    chỉ nén JPEG, vì CSS cắt viền theo pixel cố định nên đổi cỡ sẽ méo.
  - Còn lại -> thu nhỏ theo bề rộng + JPEG q80.

Thiếu Pillow thì trả None để nơi gọi lưu ảnh nguyên gốc (không vỡ luồng).
"""

from __future__ import annotations

import io
import os

try:
    from PIL import Image
except Exception:
    Image = None

JPEG_Q = 80

# key -> (kiểu, bề rộng đích). kiểu: "jpeg" (nền/khung), "png" (giữ trong suốt).
# Bề rộng phải khớp cỡ ảnh game đang dùng: panel-story/btn-choice cắt viền bằng
# border-image theo pixel cố định nên đổi cỡ sẽ lệch viền.
QUY_TAC = {
    "bg-main": ("jpeg", 820),
    "panel-character": ("jpeg", 800),
    "panel-story": ("jpeg", 800),
    "btn-choice": ("jpeg", 1100),
    "divider-ink": ("jpeg", 1400),
    "avatar-ring": ("png", 512),
    "seal": ("png", 300),
    "bc_tan_xa_sang": ("jpeg", 900),
    "bc_tan_xa_dem": ("jpeg", 900),
    "vt_ngoc_cot": ("jpeg", 900),
    "nv_tuyet_co": ("jpeg", 900),
}

MAC_DINH = ("jpeg", 900)

# Avatar cắt sát người: phải giữ alpha, nếu chuyển JPEG sẽ mất nền trong suốt.
PNG_KEYS = {"nv_nguoi_choi_tran", "nv_ta_tu_cam_dau"}


def co_pillow() -> bool:
    return Image is not None


def quy_tac(key: str, ten_file: str) -> tuple:
    """Trả (kiểu, bề rộng). Suy theo key; ảnh cảnh (bc_/vt_/nv_) luôn JPEG."""
    if key in QUY_TAC:
        return QUY_TAC[key]
    if key in PNG_KEYS:
        return ("png", 900)
    if ten_file.endswith(".png") and key in ("seal", "avatar-ring"):
        return ("png", 512)
    return MAC_DINH


def _tach_nen_xanh(im):
    """Xóa nền xanh lá đơn sắc của ảnh avatar, giữ lại nhân vật."""
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and g > 80 and g > r * 1.35 and g > b * 1.35:
                px[x, y] = (r, g, b, 0)
    return im


def nen(data: bytes, key: str = "", ten_file: str = "") -> bytes:
    """Nén bytes ảnh theo quy tắc. Trả bytes mới, hoặc None nếu không nén được."""
    if Image is None:
        return None
    kieu, rong = quy_tac(key, ten_file)
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return None

    if key in PNG_KEYS:
        im = _tach_nen_xanh(im)

    # Giữ đúng định dạng theo quy tắc để đuôi file (.png/.jpg) khớp nội dung.
    if rong and rong < im.width:
        cao = round(im.height * rong / im.width)
        im = im.resize((rong, cao), Image.LANCZOS)

    out = io.BytesIO()
    if kieu == "png":
        im.convert("RGBA").save(out, "PNG", optimize=True)
    else:
        im.convert("RGB").save(out, "JPEG", quality=JPEG_Q, optimize=True, progressive=True)
    return out.getvalue()
