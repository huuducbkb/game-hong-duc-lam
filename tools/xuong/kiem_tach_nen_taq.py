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

    # --- Khung đích: giữ độ phân giải gốc, chỉ kẹp sàn 900×1200 / trần MAX ----------
    assert (mod.TARGET_W, mod.TARGET_H) == (900, 1200)
    assert (mod.MAX_W, mod.MAX_H) == (1600, 2133)

    def khung_chu_the(w, h):
        """Khung đích cho ảnh có chủ thể đúng w×h (nền trong suốt)."""
        anh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
        ImageDraw.Draw(anh).rectangle((20, 20, 20 + w - 1, 20 + h - 1),
                                      fill=(210, 180, 160, 255))
        return mod.khung_dich(anh)

    # Ảnh gốc nhỏ: giữ khung tối thiểu, không upscale giả quá 900×1200.
    assert khung_chu_the(240, 260) == (900, 1200), khung_chu_the(240, 260)
    assert khung_chu_the(100, 400) == (900, 1200), khung_chu_the(100, 400)
    # Ảnh gốc 1024×1536 (điện thoại) → ~1200×1600, KHÔNG còn bị ép về 900×1200.
    r, c = khung_chu_the(950, 1490)
    assert r > 900 and c > 1200, (r, c)
    assert abs(r / c - 0.75) < 0.002, (r, c)
    assert (r * c) / (mod.TARGET_W * mod.TARGET_H) > 1.5, \
        "số điểm ảnh phải nhiều hơn khung cũ 900×1200 ít nhất 1,5× (nét khi zoom)"
    # Ảnh gốc 1280×1920 giữ nguyên cỡ, không bị thu nhỏ.
    r2, c2 = khung_chu_the(1200, 1860)
    assert c2 > 1900 and c2 <= mod.MAX_H and r2 <= mod.MAX_W, (r2, c2)
    # Ảnh khổng lồ bị kẹp trần 1600×2133 (3:4), không phình repo.
    assert khung_chu_the(3000, 4000) == (1600, 2133), khung_chu_the(3000, 4000)

    img = Image.new("RGBA", (400, 300), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((80, 30, 320, 270), fill=(200, 120, 80, 255))
    out = mod.can_ti_le_3_4(img)
    assert out.size == (900, 1200), out.size
    assert out.mode == "RGBA", out.mode
    assert out.getchannel("A").getextrema()[0] == 0, "phải còn vùng trong suốt"

    # Ép khung thủ công vẫn tôn trọng tham số (dùng cho ảnh cũ/khung lạ).
    assert mod.can_ti_le_3_4(img, 750, 1000).size == (750, 1000)

    # Ảnh đã kín alpha vẫn phải ra đúng khung 3:4.
    solid = Image.new("RGBA", (100, 400), (10, 20, 30, 255))
    out2 = mod.can_ti_le_3_4(solid)
    assert out2.size == (900, 1200), out2.size
    assert out2.getchannel("A").getextrema()[1] == 255

    # --- Căn đều 2 ảnh giả lập: "cận to" vs "toàn thân nhỏ" -------------------
    # Ảnh cận: khung 800×1000, chủ thể 600×880 (bề ngang lớn).
    can = Image.new("RGBA", (800, 1000), (0, 0, 0, 0))
    ImageDraw.Draw(can).rounded_rectangle((100, 60, 700, 940), radius=120,
                                          fill=(220, 180, 160, 255))
    # Ảnh toàn thân: khung 1400×2000, chủ thể 280×1600 (mảnh, cao).
    toan = Image.new("RGBA", (1400, 2000), (0, 0, 0, 0))
    ImageDraw.Draw(toan).rounded_rectangle((560, 300, 840, 1900), radius=80,
                                           fill=(200, 170, 150, 255))
    bo_can = mod.TAQ_META.do_bo_cuc(mod.can_ti_le_3_4(can))
    bo_toan = mod.TAQ_META.do_bo_cuc(mod.can_ti_le_3_4(toan))
    for ten, bo in (("cận", bo_can), ("toàn thân", bo_toan)):
        assert abs(bo["h_ratio"] - 0.935) < 0.006, (ten, "cao", bo["h_ratio"])
        assert abs(bo["top_ratio"] - 0.05) < 0.006, (ten, "lề trên", bo["top_ratio"])
        assert abs(bo["bottom_ratio"] - 0.015) < 0.006, (ten, "lề dưới", bo["bottom_ratio"])
    assert abs(bo_can["h_ratio"] - bo_toan["h_ratio"]) < 0.004, (bo_can, bo_toan)
    assert abs(bo_can["top_ratio"] - bo_toan["top_ratio"]) < 0.004, (bo_can, bo_toan)
    assert bo_can["w_ratio"] > bo_toan["w_ratio"] + 0.2, (bo_can, bo_toan)

    # Alpha trong suốt giữ nguyên 100%: góc trong, ruột đục.
    for anh in (mod.can_ti_le_3_4(can), mod.can_ti_le_3_4(toan)):
        a = np.array(anh)[..., 3]
        assert a[0, 0] == 0 and a[-1, -1] == 0, "góc phải trong suốt"
        assert a[anh.height // 2, anh.width // 2] == 255, "ruột nhân vật phải đục"

    # Ảnh quá bè (rộng hơn 3:4): vẫn nằm trọn khung, neo đáy.
    be = Image.new("RGBA", (1600, 900), (0, 0, 0, 0))
    ImageDraw.Draw(be).rectangle((50, 100, 1550, 800), fill=(180, 160, 140, 255))
    ra = mod.can_ti_le_3_4(be)
    bo_be = mod.TAQ_META.do_bo_cuc(ra)
    assert ra.size == mod.khung_dich(be), ra.size
    assert bo_be["left"] >= 0 and bo_be["right"] <= ra.width, bo_be
    assert abs(bo_be["bottom_ratio"] - 0.015) < 0.006, bo_be["bottom_ratio"]

    print("OK: tim_slot + khung_dich (giữ nét gốc: 950x1490 → {}x{}, trần {}x{}) "
          "+ can_ti_le_3_4 (RGBA, alpha) + căn đều cận/toàn thân "
          "(cao {:.1f}% · lề trên {:.1f}%)".format(
              r, c, mod.MAX_W, mod.MAX_H,
              bo_can["h_ratio"] * 100, bo_can["top_ratio"] * 100))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
