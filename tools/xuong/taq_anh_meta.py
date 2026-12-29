#!/usr/bin/env python3
"""Chuẩn hoá bố cục 3:4 (900×1200) + sinh metadata zoom cho ảnh tiểu nhị.

Hai phần, dùng chung cho bot tách nền (`tach_nen_taq.py`) và cho Xưởng video
(JS trong `docs/xuong-video/index.html` chép lại đúng thuật toán này):

1. `chuan_bo_cuc()` — cắt theo alpha bounding box, scale vừa khung rồi dán vào
   canvas 900×1200 trong suốt:
   - nhân vật cao `1 - 5% - 1.5%` chiều cao khung → mọi cô cùng tỷ lệ thân;
   - đỉnh đầu cách mép trên đúng `LE_TREN` → cùng tầm mắt;
   - nếu bề ngang bị chặn (nhân vật quá bè) thì neo đáy `LE_DAY` cho chân bám
     mép dưới, đỉnh đầu tụt xuống chút.
   Không nền, không đổi pixel màu, alpha giữ nguyên 100%.

2. `tinh_meta()` — `zoom`/`originY` để ảnh hiển thị đều nhau trong game.

Mọi PNG trong `docs/assets/klo/` đã được căn 3:4 nên chiều cao vùng nhân vật
gần như bằng nhau (h_ratio ~0.92); chỗ lệch là bề ngang (w_ratio): ảnh cận
(người sát máy, áo rộng) cho bề ngang lớn, ảnh toàn thân mảnh cho bề ngang nhỏ.
Vì vậy zoom lấy theo bề ngang để ảnh "to bè" thu lại, ảnh mảnh phóng lên, nhưng
nâng lên luỹ thừa 0.7 để chiều cao hiển thị cũng đỡ lệch nhau.

- `zoom` kẹp trong [0.86, 1.35].
- `originY = 0` khi phóng (neo mép trên, không cắt đầu).
- `originY = 1` khi thu (neo mép dưới, chân vẫn chìm sau thanh thoại/xác nhận).

Không chạy rembg, không sửa/xoá pixel của PNG cũ.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import median

from PIL import Image

NGUONG_ALPHA = 24
ZOOM_MIN = 0.86
ZOOM_MAX = 1.35
MU = 0.7

KHUNG_W, KHUNG_H = 900, 1200  # 3:4
LE_TREN = 0.05      # đỉnh đầu cách mép trên 5%
LE_DAY = 0.015      # đáy cách mép dưới 1.5%
LE_NGANG = 0.03     # mỗi bên 3%


def hop_alpha(img: Image.Image, nguong: int = NGUONG_ALPHA):
    """Bounding box vùng alpha > nguong của ảnh (None nếu trong suốt hoàn toàn)."""
    alpha = img.convert("RGBA").getchannel("A")
    return alpha.point(lambda v: 255 if v > nguong else 0).getbbox()


def chuan_bo_cuc(img: Image.Image, rong: int = KHUNG_W, cao: int = KHUNG_H,
                 le_tren: float = LE_TREN, le_day: float = LE_DAY,
                 le_ngang: float = LE_NGANG) -> Image.Image:
    """Cắt theo alpha bbox rồi dán vào khung `rong×cao` trong suốt, cùng tầm mắt."""
    rgba = img.convert("RGBA")
    hop = hop_alpha(rgba)
    if hop:
        rgba = rgba.crop(hop)
    if rgba.width < 1 or rgba.height < 1:
        return Image.new("RGBA", (rong, cao), (0, 0, 0, 0))

    cao_nv = max(1, round(cao * (1 - le_tren - le_day)))
    rong_nv = max(1, round(rong * (1 - 2 * le_ngang)))
    scale = min(cao_nv / rgba.height, rong_nv / rgba.width)
    nw = max(1, round(rgba.width * scale))
    nh = max(1, round(rgba.height * scale))
    if (nw, nh) != rgba.size:
        rgba = rgba.resize((nw, nh), Image.Resampling.LANCZOS)

    x = (rong - nw) // 2
    if nh >= cao_nv:
        y = round(cao * le_tren)            # chạm trần: neo đỉnh, lề trên cố định
    else:
        y = cao - nh - round(cao * le_day)  # bị chặn ngang: neo đáy cho chân bám mép
    y = max(0, min(cao - nh, y))

    canvas = Image.new("RGBA", (rong, cao), (0, 0, 0, 0))
    canvas.paste(rgba, (x, y))
    return canvas


def do_bo_cuc(img: Image.Image):
    """Đo bố cục thật của ảnh: bbox + tỉ lệ so với khung."""
    rgba = img.convert("RGBA")
    hop = hop_alpha(rgba)
    if not hop:
        return None
    left, top, right, bottom = hop
    if right <= left or bottom <= top:
        return None
    return {
        "w": rgba.width, "h": rgba.height,
        "left": left, "top": top, "right": right, "bottom": bottom,
        "w_ratio": (right - left) / rgba.width,
        "h_ratio": (bottom - top) / rgba.height,
        "top_ratio": top / rgba.height,
        "bottom_ratio": (rgba.height - bottom) / rgba.height,
    }


def doc_hop_alpha(p: Path, nguong: int = NGUONG_ALPHA):
    with Image.open(p) as im:
        d = do_bo_cuc(im)
        if not d:
            return None
        d["ten"] = p.name
        return d


def tinh_meta(out_dir, nguong: int = NGUONG_ALPHA, mu: float = MU,
              zoom_min: float = ZOOM_MIN, zoom_max: float = ZOOM_MAX):
    anh = []
    for p in sorted(Path(out_dir).glob("klo_npc_taq_mon_*.png")):
        with Image.open(p) as im:
            d = do_bo_cuc(im)
        if d:
            d["ten"] = p.name
            anh.append(d)
    if not anh:
        return {}
    # Bề ngang chuẩn = trung vị album, để không lô ảnh nào bị phóng/thu cả loạt.
    chuan = median(a["w_ratio"] for a in anh)
    meta = {}
    for a in anh:
        zoom = (chuan / a["w_ratio"]) ** mu
        zoom = round(max(zoom_min, min(zoom_max, zoom)), 3)
        meta[a["ten"]] = {"zoom": zoom, "originY": 0 if zoom >= 1 else 1,
                          "w_ratio": round(a["w_ratio"], 3)}
    return meta


def ghi_meta(out_dir, manifest_path=None, nguong: int = NGUONG_ALPHA, mu: float = MU,
             zoom_min: float = ZOOM_MIN, zoom_max: float = ZOOM_MAX):
    out_dir = Path(out_dir)
    manifest_path = Path(manifest_path) if manifest_path else out_dir / "taq-mon-anh.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    meta = tinh_meta(out_dir, nguong, mu, zoom_min, zoom_max)
    if meta:
        data["meta"] = meta
    else:
        data.pop("meta", None)
    manifest_path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out_dir", nargs="?", default="docs/assets/klo")
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--nguong", type=int, default=NGUONG_ALPHA)
    ap.add_argument("--mu", type=float, default=MU)
    ap.add_argument("--zoom-min", type=float, default=ZOOM_MIN)
    ap.add_argument("--zoom-max", type=float, default=ZOOM_MAX)
    args = ap.parse_args()
    meta = ghi_meta(args.out_dir, args.manifest, args.nguong, args.mu,
                    args.zoom_min, args.zoom_max)
    print(json.dumps(meta, ensure_ascii=False, indent=1))
