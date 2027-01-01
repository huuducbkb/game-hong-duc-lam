#!/usr/bin/env python3
"""Tự tách nền AI (rembg) + cắt viền + căn tỉ lệ 3:4 GIỮ ĐỘ PHÂN GIẢI GỐC cho ảnh Thanh Âm quán.

Khung 3:4 to bằng đúng nhân vật gốc (không ép về 900×1200 nữa) để zoom cận mặt không vỡ;
chỉ kẹp trần MAX_W×MAX_H và giữ khung tối thiểu 900×1200 cho ảnh gốc nhỏ (không upscale giả).
"""
import argparse
import re
import sys
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove

sys.path.insert(0, str(Path(__file__).parent))
import taq_album as TA  # noqa: E402
import taq_anh_meta as TAQ_META  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
INBOX_DIR = ROOT / "xuong-inbox/taq-mon"
OUT_DIR = ROOT / "docs/assets/klo"
EXTS = {".png", ".jpg", ".jpeg", ".webp"}
TARGET_W, TARGET_H = 900, 1200  # khung 3:4 tối thiểu (ảnh gốc nhỏ vẫn đủ khung)
MAX_W, MAX_H = 1600, 2133       # trần 3:4: giữ nét gốc mà không phình repo/Pages
# Lề khung: đỉnh đầu 5%, đáy 1.5% (khớp taq_anh_meta.LE_TREN/LE_DAY).
ALPHA_SACH = 24
MIN_RAC = 48
MATTING = dict(alpha_matting=False)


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


def _bo_rac_nho(alpha: np.ndarray, min_area: int = MIN_RAC) -> np.ndarray:
    """Bỏ các đảo alpha nhỏ rời rạc (rác nền), giữ vùng liền mạch của nhân vật."""
    mask = alpha > 0
    if not mask.any():
        return alpha
    seen = np.zeros(mask.shape, dtype=bool)
    h, w = mask.shape
    for y, x in zip(*np.nonzero(mask)):
        y, x = int(y), int(x)
        if seen[y, x]:
            continue
        stack = [(y, x)]
        seen[y, x] = True
        pts = []
        while stack:
            cy, cx = stack.pop()
            pts.append((cy, cx))
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if len(pts) < min_area:
            for py, px in pts:
                alpha[py, px] = 0
    return alpha


def lam_sach_vien(img: Image.Image) -> Image.Image:
    """Bỏ rác nền, ngưỡng alpha rác và khử ám tối ở viền (không ăn mòn chi tiết)."""
    arr = np.array(img.convert("RGBA"), dtype=np.uint8)
    alpha = arr[..., 3].copy()
    alpha[alpha < ALPHA_SACH] = 0
    alpha = _bo_rac_nho(alpha)
    # Chỉ lấy pixel gần đục làm nguồn màu; màu semi-trong suốt thường đã bị ám nền.
    nguon = alpha >= 235
    if not nguon.any():
        nguon = alpha >= 128
    if nguon.any():
        mau = _lan_mau_vien(arr[..., :3], nguon)
        # Chỉ đổi các pixel viền còn tối; giữ màu tóc/voan/da mảnh.
        am_toi = (alpha < 235) & (arr[..., :3].mean(axis=2) < 110)
        arr[..., :3] = np.where(am_toi[..., None], mau, arr[..., :3])
    arr[..., 3] = alpha
    return Image.fromarray(arr, "RGBA")


def khung_dich(img: Image.Image) -> tuple[int, int]:
    """Khung 3:4 lớn nhất mà nhân vật vẫn giữ nguyên độ phân giải gốc.

    Lấy alpha bbox rồi nới đúng phần lề của `chuan_bo_cuc` (trên/dưới/ngang) để khung
    chứa trọn nhân vật mà KHÔNG phải thu nhỏ: ảnh gốc 1024×1536 ra ~1200×1600, ảnh gốc
    1280×1920 ra ~1480×1975. Chỉ kẹp trần MAX_H/MAX_W và sàn 900×1200 (không upscale giả).
    """
    rgba = img.convert("RGBA")
    hop = TAQ_META.hop_alpha(rgba) or (0, 0, rgba.width, rgba.height)
    rong_nv = max(1, hop[2] - hop[0])
    cao_nv = max(1, hop[3] - hop[1])
    can_cao = cao_nv / max(1e-6, 1 - TAQ_META.LE_TREN - TAQ_META.LE_DAY)
    can_rong = rong_nv / max(1e-6, 1 - 2 * TAQ_META.LE_NGANG)
    cao = int(round(max(can_cao, can_rong * 4 / 3)))
    cao = max(TARGET_H, min(MAX_H, cao))
    rong = max(TARGET_W, min(MAX_W, int(round(cao * 3 / 4))))
    return rong, int(round(rong * 4 / 3))


def can_ti_le_3_4(img: Image.Image, rong: int | None = None,
                  cao: int | None = None) -> Image.Image:
    """Chuẩn hoá bố cục 3:4: alpha bbox > 24 → cùng tầm mắt, cùng tỷ lệ thân.

    Dùng chung `TAQ_META.chuan_bo_cuc` với Xưởng video (bản JS chép đúng thuật
    toán này) để ảnh úp qua bot và ảnh úp thẳng PNG ra cùng một khung.
    Khung mặc định lấy từ `khung_dich()` — giữ độ phân giải gốc, không ép 900×1200.
    """
    if not rong or not cao:
        rong, cao = khung_dich(img)
    canvas = TAQ_META.chuan_bo_cuc(img, rong, cao)
    arr = np.array(canvas)
    # Feather ~1px cho mép mềm tự nhiên, rồi dọn alpha rác sau khi resize.
    alpha_mem = Image.fromarray(arr[..., 3], "L").filter(ImageFilter.GaussianBlur(0.8))
    alpha_cuoi = np.array(alpha_mem)
    # Giữ ruột nhân vật đục hoàn toàn; chỉ feather dải mép mỏng.
    alpha_cuoi[alpha_cuoi >= 250] = 255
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


def _ram_con_trong_gb() -> float | None:
    """RAM + swap còn trống; birefnet cần khoảng 9 GB lúc suy luận."""
    try:
        tong = 0
        thay = False
        for dong in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if dong.startswith("MemAvailable:"):
                tong += int(dong.split()[1]) / 1024 / 1024
                thay = True
            elif dong.startswith("SwapFree:"):
                tong += int(dong.split()[1]) / 1024 / 1024
        return tong if thay else None
    except Exception:
        return None


def tao_session(model: str):
    """Tạo session; birefnet mặc định, fallback isnet-general-use nếu thiếu RAM/tải lỗi."""
    ds = ["birefnet-general", "isnet-general-use"] if model in ("auto", "birefnet-general") else [model]
    if "isnet-general-use" not in ds:
        ds.append("isnet-general-use")
    ram = _ram_con_trong_gb()
    # birefnet-general cần ~9 GB RAM lúc suy luận; runner GitHub 7 GB sẽ bị OOM.
    if ds[0] == "birefnet-general" and ram is not None and ram < 10:
        print(f"[MODEL] RAM trống {ram:.1f} GB < 10 GB — bỏ qua birefnet-general, dùng isnet-general-use")
        ds = ["isnet-general-use"]
    for ten in dict.fromkeys(ds):
        try:
            print(f"[MODEL] Đang nạp {ten}…")
            return new_session(ten), ten
        except Exception as e:
            print(f"[MODEL] {ten} lỗi: {type(e).__name__}: {e}")
    raise RuntimeError("Không nạp được model rembg nào")


def tach_nen(raw_bytes: bytes, session) -> bytes:
    """Tách nền không alpha matting để không ăn mất cánh tay/vùng tối."""
    return remove(raw_bytes, session=session, **MATTING)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inbox", default=str(INBOX_DIR))
    ap.add_argument("--out", default=str(OUT_DIR))
    ap.add_argument("--model", default="birefnet-general",
                    help="birefnet-general (mặc định), isnet-general-use, hoặc auto")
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
        try:
            cut_bytes = tach_nen(raw_bytes, session)
        except Exception as e:
            if model_dung == "isnet-general-use":
                raise
            print(f"[FALLBACK] {model_dung} lỗi khi xử lý {f.name}: {type(e).__name__}: {e}")
            session, model_dung = tao_session("isnet-general-use")
            cut_bytes = tach_nen(raw_bytes, session)
        cut_img = Image.open(BytesIO(cut_bytes))
        final_img = can_ti_le_3_4(lam_sach_vien(cut_img))
        final_img.save(dest, format="PNG", optimize=True)
        try:
            rel = dest.resolve().relative_to(ROOT)
        except ValueError:
            rel = dest
        bo_cuc = TAQ_META.do_bo_cuc(final_img) or {}
        print(f"[OK] {f.name} -> {rel} ({final_img.width}x{final_img.height})"
              f" · nhân vật {bo_cuc.get('h_ratio', 0) * 100:.1f}% cao"
              f" · lề trên {bo_cuc.get('top_ratio', 0) * 100:.1f}%"
              f" · model={model_dung}")
        da_xu_ly += 1

    TA.ghi_manifest(out_dir)
    TAQ_META.ghi_meta(out_dir)
    print(f"Model thực tế: {model_dung} · đã tách nền: {da_xu_ly} · bỏ qua: {bo_qua}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
