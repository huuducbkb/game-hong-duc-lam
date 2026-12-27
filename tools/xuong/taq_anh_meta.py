#!/usr/bin/env python3
"""Sinh metadata zoom cho ảnh tiểu nhị dựa trên alpha bounding-box.

Ảnh toàn thân (bề rộng vùng nhân vật / chiều cao < 0.50) được zoom nhẹ,
neo mép trên để đầu không bị cắt và phần chân chìm sau thanh thoại.
Không chạy rembg, không sửa/xoá PNG.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

NGUONG_GAY = 0.50
ZOOM_TOAN_THAN = 1.35


def tinh_meta(out_dir: str | Path, nguong: float = NGUONG_GAY,
              zoom: float = ZOOM_TOAN_THAN) -> dict[str, dict]:
    meta: dict[str, dict] = {}
    for p in sorted(Path(out_dir).glob("klo_npc_taq_mon_*.png")):
        with Image.open(p) as im:
            alpha = im.convert("RGBA").getchannel("A")
            hop = alpha.point(lambda v: 255 if v > 24 else 0).getbbox()
        if not hop:
            continue
        w, h = hop[2] - hop[0], hop[3] - hop[1]
        if h > 0 and w / h < nguong:
            meta[p.name] = {"zoom": zoom, "originY": 0}
    return meta


def ghi_meta(out_dir: str | Path, manifest_path: str | Path | None = None,
             nguong: float = NGUONG_GAY, zoom: float = ZOOM_TOAN_THAN) -> dict:
    out_dir = Path(out_dir)
    manifest_path = Path(manifest_path) if manifest_path else out_dir / "taq-mon-anh.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    meta = tinh_meta(out_dir, nguong, zoom)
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
    ap.add_argument("--nguong", type=float, default=NGUONG_GAY)
    ap.add_argument("--zoom", type=float, default=ZOOM_TOAN_THAN)
    args = ap.parse_args()
    meta = ghi_meta(args.out_dir, args.manifest, args.nguong, args.zoom)
    print(json.dumps(meta, ensure_ascii=False, indent=1))
