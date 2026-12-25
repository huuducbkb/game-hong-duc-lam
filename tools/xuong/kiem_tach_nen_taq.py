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
    assert mod.tim_slot("mon_3.png") == "03"
    assert mod.tim_slot("klo_npc_taq_mon_09.png") is None
    assert mod.tim_slot("random.png") is None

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
