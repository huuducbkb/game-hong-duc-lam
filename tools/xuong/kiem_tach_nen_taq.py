#!/usr/bin/env python3
"""Kiểm logic tách nền/căn 3:4 mà không cần tải model rembg."""
import importlib.util
import sys
import types
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]

# Module thật import rembg ở top-level; stub đủ để kiểm các hàm hình ảnh.
rembg = types.ModuleType("rembg")
rembg.new_session = lambda model: object()
rembg.remove = lambda data, session=None, alpha_matting=False: data
sys.modules.setdefault("rembg", rembg)

spec = importlib.util.spec_from_file_location("tach_nen_taq", ROOT / "tools/xuong/tach_nen_taq.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def main() -> int:
    assert mod.tim_slot("klo_npc_taq_mon_01.webp") == "01"
    assert mod.tim_slot("klo_npc_taq_mon_08.jpg") == "08"
    assert mod.tim_slot("klo_npc_taq_mon_01_02.webp") == "01"
    assert mod.ten_dich("klo_npc_taq_mon_01_02.webp") == "klo_npc_taq_mon_01_02.png"
    assert mod.ten_dich("klo_npc_taq_mon_05.webp") == "klo_npc_taq_mon_05.png"
    assert mod.tim_slot("klo_npc_taq_mon_09.png") is None
    assert mod.tim_slot("random.png") is None
    import taq_album as TA
    assert TA.ten_cho("01", 1) == "klo_npc_taq_mon_01.png"
    assert TA.ten_cho("01", 2) == "klo_npc_taq_mon_01_02.png"
    assert TA.ten_cho("05", 21) == "klo_npc_taq_mon_05_21.png"
    assert TA.so_lon_nhat(["klo_npc_taq_mon_01.png", "klo_npc_taq_mon_01_02.png",
                           "klo_npc_taq_mon_01_20.png"]) == 20

    # Viền semi-trong suốt bị ám tối phải được thay bằng màu foreground gần nhất.
    import numpy as np
    fringe = np.zeros((80, 80, 4), dtype=np.uint8)
    fringe[20:60, 20:60] = (240, 220, 200, 255)
    fringe[16:20, 20:60] = (18, 18, 18, 100)
    fringe[60:64, 20:60] = (18, 18, 18, 100)
    fringe[20:60, 16:20] = (18, 18, 18, 100)
    fringe[20:60, 60:64] = (18, 18, 18, 100)
    fringe[0:8, 0:8, 3] = 5
    fringe[70:74, 70:74] = (255, 255, 255, 255)  # đảo nhỏ 16 px phải bị bỏ
    sach = mod.lam_sach_vien(Image.fromarray(fringe, "RGBA"))
    a = np.array(sach)[..., 3]
    assert a[0:8, 0:8].max() == 0, "alpha rác < 24 phải về 0"
    assert a[70:74, 70:74].max() == 0, "đảo alpha nhỏ phải bị bỏ"
    vien = np.array(sach)[16:64, 16:64][:, :, :3]
    assert vien.mean() > 120, "viền tối phải được khử ám màu"

    img = Image.new("RGBA", (400, 300), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((80, 30, 320, 270), fill=(200, 120, 80, 255))
    out = mod.can_ti_le_3_4(img)
    assert out.size == (900, 1200), out.size
    assert out.mode == "RGBA", out.mode
    assert out.getchannel("A").getextrema()[0] == 0, "phải còn vùng trong suốt"

    # Ảnh đã kín alpha vẫn phải ra đúng khung 3:4.
    solid = Image.new("RGBA", (100, 400), (10, 20, 30, 255))
    out2 = mod.can_ti_le_3_4(solid)
    assert out2.size == (900, 1200), out2.size
    assert out2.getchannel("A").getextrema()[1] == 255

    print("OK: tim_slot + can_ti_le_3_4 (900x1200, RGBA, alpha)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
