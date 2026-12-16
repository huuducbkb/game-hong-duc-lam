"""Đọc gốc tài nguyên nặng (ảnh cảnh, video, tiếng) để các trang sinh ra trỏ đúng chỗ.

Một chỗ duy nhất: dòng `window.TAI_SAN_GOC = "..."` trong docs/assets/tai-san.js.
Rỗng thì trỏ `../assets/...` như cũ (đọc cục bộ trên GitHub Pages).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEP = ROOT / "docs" / "assets" / "tai-san.js"


def goc() -> str:
    try:
        s = TEP.read_text(encoding="utf-8")
    except OSError:
        return ""
    m = re.search(r'window\.TAI_SAN_GOC\s*=\s*"([^"]*)"', s)
    return m.group(1) if m else ""


def duong(trong_assets: str) -> str:
    """'scene/x.jpg' -> '<gốc>scene/x.jpg', hoặc '../assets/scene/x.jpg' khi gốc rỗng."""
    g = goc()
    if g:
        return g + trong_assets.lstrip("/")
    return "../assets/" + trong_assets.lstrip("/")
