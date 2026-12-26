#!/usr/bin/env python3
"""Tự tách nền AI (rembg) + cắt viền + căn tỉ lệ 3:4 (900x1200) cho ảnh Thanh Âm quán."""
import argparse
import re
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image
from rembg import new_session, remove

sys.path.insert(0, str(Path(__file__).parent))
import taq_album as TA  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
INBOX_DIR = ROOT / "xuong-inbox/taq-mon"
OUT_DIR = ROOT / "docs/assets/klo"
EXTS = {".png", ".jpg", ".jpeg", ".webp"}
TARGET_W, TARGET_H = 900, 1200  # 3:4
MARGIN_RATIO = 0.04  # chừa lề 4% mỗi cạnh


def can_ti_le_3_4(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    alpha = rgba.getchannel("A")
    # Lấy khung bao chủ thể theo alpha > 16 để bỏ vùng nhiễu mờ sát rìa.
    mask = alpha.point(lambda a: 255 if a > 16 else 0)
    bbox = mask.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)

    max_w = int(TARGET_W * (1 - MARGIN_RATIO * 2))
    max_h = int(TARGET_H * (1 - MARGIN_RATIO * 2))
    scale = min(max_w / rgba.width, max_h / rgba.height)
    new_w = max(1, int(round(rgba.width * scale)))
    new_h = max(1, int(round(rgba.height * scale)))
    resized = rgba.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    offset_x = (TARGET_W - new_w) // 2
    # Căn sát nhẹ xuống đáy khung để nhân vật/món đứng tự nhiên.
    offset_y = TARGET_H - new_h - int(TARGET_H * 0.02)
    if offset_y < int(TARGET_H * MARGIN_RATIO):
        offset_y = (TARGET_H - new_h) // 2
    canvas.paste(resized, (offset_x, offset_y), resized)
    return canvas


def tim_slot(name: str) -> str | None:
    slot, _ = TA.tach_ten(name)
    return slot


def ten_dich(name: str) -> str | None:
    slot, so = TA.tach_ten(name)
    if not slot:
        return None
    return TA.ten_cho(slot, so, ".png")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inbox", default=str(INBOX_DIR))
    ap.add_argument("--out", default=str(OUT_DIR))
    ap.add_argument("--model", default="isnet-anime")
    args = ap.parse_args()

    inbox = Path(args.inbox)
    out_dir = Path(args.out)
    if not inbox.exists():
        print("Khong co thu muc inbox, bo qua.")
        return 0

    files = sorted([p for p in inbox.iterdir() if p.is_file() and p.suffix.lower() in EXTS])
    if not files:
        print("Khong co anh nao trong inbox.")
        return 0

    session = new_session(args.model)
    out_dir.mkdir(parents=True, exist_ok=True)
    da_xu_ly = 0

    for f in files:
        dich = ten_dich(f.name)
        if not dich:
            print(f"[BO QUA] Khong nhan dien duoc slot 01..08 tu ten file: {f.name}")
            continue
        raw_bytes = f.read_bytes()
        cut_bytes = remove(raw_bytes, session=session, alpha_matting=False)
        cut_img = Image.open(BytesIO(cut_bytes))
        final_img = can_ti_le_3_4(cut_img)
        dest = out_dir / dich
        final_img.save(dest, format="PNG", optimize=True)
        print(f"[OK] {f.name} -> {dest.relative_to(ROOT)} ({TARGET_W}x{TARGET_H})")
        da_xu_ly += 1

    TA.ghi_manifest(out_dir)
    print(f"Tong da tach nen: {da_xu_ly} anh")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
