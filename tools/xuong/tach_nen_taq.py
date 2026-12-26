#!/usr/bin/env python3
"""Tự tách nền AI (rembg) + cắt viền + căn tỉ lệ 3:4 (900x1200) cho ảnh Thanh Âm quán."""
import argparse
import re
import sys
from io import BytesIO
from pathlib import Path

import numpy as np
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
ALPHA_SACH = 18
MATTING = dict(
    alpha_matting=True,
    alpha_matting_foreground_threshold=240,
    alpha_matting_background_threshold=10,
    alpha_matting_erode_size=8,
)


def _lan_mau_vien(rgb: np.ndarray, known: np.ndarray, so_vong: int = 12) -> np.ndarray:
    """Lan màu foreground vào vùng alpha mờ để resize không tạo quầng đen."""
    fill = rgb.astype(np.float32).copy()
    biet = known.copy()
    for _ in range(so_vong):
        if biet.all():
            break
        pad_biet = np.pad(biet, 1, constant_values=False)
        pad_fill = np.pad(fill, ((1, 1), (1, 1), (0, 0)), mode="edge")
        tong = np.zeros_like(fill)
        dem = np.zeros(biet.shape, dtype=np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                k = pad_biet[1 + dy:1 + dy + biet.shape[0], 1 + dx:1 + dx + biet.shape[1]]
                mau = pad_fill[1 + dy:1 + dy + biet.shape[0], 1 + dx:1 + dx + biet.shape[1]]
                tong += mau * k[..., None]
                dem += k
        moi = (~biet) & (dem > 0)
        if not moi.any():
            break
        fill[moi] = tong[moi] / dem[moi, None]
        biet[moi] = True
    return np.clip(fill, 0, 255).astype(np.uint8)


def lam_sach_vien(img: Image.Image) -> Image.Image:
    """Khử quầng tối ở viền: ngưỡng alpha rác + lan màu foreground vào biên mờ."""
    arr = np.array(img.convert("RGBA"), dtype=np.uint8)
    alpha = arr[..., 3].copy()
    alpha[alpha < ALPHA_SACH] = 0
    # Chỉ lấy pixel gần đục làm nguồn màu; màu semi-trong suốt thường đã bị ám nền.
    nguon = alpha >= 235
    if not nguon.any():
        nguon = alpha >= 128
    if nguon.any():
        mau = _lan_mau_vien(arr[..., :3], nguon)
        # Thay cả pixel semi-trong suốt bằng màu foreground gần nhất.
        arr[..., :3] = np.where((alpha < 235)[..., None], mau, arr[..., :3])
    arr[..., 3] = alpha
    return Image.fromarray(arr, "RGBA")


def can_ti_le_3_4(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    alpha = rgba.getchannel("A")
    # Lấy khung bao chủ thể theo alpha > 18 để bỏ vùng nhiễu mờ sát rìa.
    mask = alpha.point(lambda a: 255 if a > ALPHA_SACH else 0)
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
    arr = np.array(canvas)
    alpha_cuoi = arr[..., 3]
    alpha_cuoi[alpha_cuoi < ALPHA_SACH] = 0
    arr[..., 3] = alpha_cuoi
    return Image.fromarray(arr, "RGBA")


def tim_slot(name: str) -> str | None:
    slot, _ = TA.tach_ten(name)
    return slot


def ten_dich(name: str) -> str | None:
    slot, so = TA.tach_ten(name)
    if not slot:
        return None
    return TA.ten_cho(slot, so, ".png")


def tao_session(model: str):
    """Tạo session; auto thử birefnet trước rồi fallback isnet-general-use."""
    ds = ["birefnet-general", "isnet-general-use"] if model == "auto" else [model]
    if "isnet-general-use" not in ds:
        ds.append("isnet-general-use")
    for ten in ds:
        try:
            print(f"[MODEL] Đang nạp {ten}…")
            return new_session(ten), ten
        except Exception as e:
            print(f"[MODEL] {ten} lỗi: {type(e).__name__}: {e}")
    raise RuntimeError("Không nạp được model rembg nào")


def tach_nen(raw_bytes: bytes, session) -> bytes:
    try:
        return remove(raw_bytes, session=session, **MATTING)
    except Exception as e:
        print(f"[MATTING] Lỗi matting ({type(e).__name__}: {e}) — thử lại không matting")
        return remove(raw_bytes, session=session, alpha_matting=False)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inbox", default=str(INBOX_DIR))
    ap.add_argument("--out", default=str(OUT_DIR))
    ap.add_argument("--model", default="isnet-general-use",
                    help="isnet-general-use (mặc định), birefnet-general, hoặc auto")
    ap.add_argument("--reprocess-all", action="store_true",
                    help="Tách nền lại cả ảnh đã có PNG đích")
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

    session, model_dung = tao_session(args.model)
    out_dir.mkdir(parents=True, exist_ok=True)
    da_xu_ly = 0
    bo_qua = 0

    for f in files:
        dich = ten_dich(f.name)
        if not dich:
            print(f"[BO QUA] Khong nhan dien duoc slot 01..08 tu ten file: {f.name}")
            continue
        dest = out_dir / dich
        if dest.exists() and not args.reprocess_all:
            print(f"[BO QUA] Đã có {dest.name} (dùng --reprocess-all để làm lại)")
            bo_qua += 1
            continue
        raw_bytes = f.read_bytes()
        cut_bytes = tach_nen(raw_bytes, session)
        cut_img = Image.open(BytesIO(cut_bytes))
        final_img = can_ti_le_3_4(lam_sach_vien(cut_img))
        final_img.save(dest, format="PNG", optimize=True)
        print(f"[OK] {f.name} -> {dest.resolve().relative_to(ROOT)} ({TARGET_W}x{TARGET_H})")
        da_xu_ly += 1

    TA.ghi_manifest(out_dir)
    print(f"Model: {model_dung} · đã tách nền: {da_xu_ly} · bỏ qua: {bo_qua}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
