#!/usr/bin/env python3
"""Sinh metadata zoom cho ảnh tiểu nhị dựa trên alpha bounding-box.

Mọi PNG trong `docs/assets/klo/` đã được căn 3:4 nên chiều cao vùng nhân vật
gần như bằng nhau (h_ratio ~0.92); chỗ lệch là bề ngang (w_ratio): ảnh cận
(người sát máy, áo rộng) cho bề ngang lớn, ảnh toàn thân mảnh cho bề ngang nhỏ.
Vì vậy zoom lấy theo bề ngang để ảnh "to bè" thu lại, ảnh mảnh phóng lên, nhưng
nâng lên luỹ thừa 0.7 để chiều cao hiển thị cũng đỡ lệch nhau.

- `zoom` kẹp trong [0.86, 1.35].
- `originY = 0` khi phóng (neo mép trên, không cắt đầu).
- `originY = 1` khi thu (neo mép dưới, chân vẫn chìm sau thanh thoại/xác nhận).

Không chạy rembg, không sửa/xoá pixel của PNG.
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


def doc_hop_alpha(p: Path, nguong: int = NGUONG_ALPHA) -> dict | None:
    with Image.open(p) as im:
        w, h = im.size
        alpha = im.convert("RGBA").getchannel("A")
        hop = alpha.point(lambda v: 255 if v > nguong else 0).getbbox()
    if not hop:
        return None
    left, top, right, bottom = hop
    if right <= left or bottom <= top:
        return None
    return {
        "ten": p.name, "w": w, "h": h,
        "top": top, "bottom": bottom, "left": left, "right": right,
        "h_ratio": (bottom - top) / h,
        "w_ratio": (right - left) / w,
    }


def tinh_meta(out_dir: str | Path, nguong: int = NGUONG_ALPHA, mu: float = MU,
              zoom_min: float = ZOOM_MIN, zoom_max: float = ZOOM_MAX) -> dict[str, dict]:
    anh = [h for p in sorted(Path(out_dir).glob("klo_npc_taq_mon_*.png"))
           if (h := doc_hop_alpha(p, nguong))]
    if not anh:
        return {}
    # Bề ngang chuẩn = trung vị album, để không lô ảnh nào bị phóng/thu cả loạt.
    chuan = median(a["w_ratio"] for a in anh)
    meta: dict[str, dict] = {}
    for a in anh:
        zoom = (chuan / a["w_ratio"]) ** mu
        zoom = round(max(zoom_min, min(zoom_max, zoom)), 3)
        meta[a["ten"]] = {"zoom": zoom, "originY": 0 if zoom >= 1 else 1}
    return meta


def ghi_meta(out_dir: str | Path, manifest_path: str | Path | None = None,
             nguong: int = NGUONG_ALPHA, mu: float = MU,
             zoom_min: float = ZOOM_MIN, zoom_max: float = ZOOM_MAX) -> dict:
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
