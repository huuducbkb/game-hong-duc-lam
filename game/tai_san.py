"""Đọc gốc tài nguyên nặng (ảnh cảnh, video, tiếng) để các trang sinh ra trỏ đúng chỗ.

Một chỗ duy nhất: dòng `window.TAI_SAN_GOC = "..."` trong docs/assets/tai-san.js.
Rỗng thì trỏ `../assets/...` như cũ (đọc cục bộ trên GitHub Pages).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
TEP = ASSETS / "tai-san.js"
DANH_MUC = ASSETS / "tai-san-co-gi.json"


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


_danh_muc: set[str] | None = None


def danh_muc() -> set[str]:
    """Tệp đã đẩy lên kho (docs/assets/tai-san-co-gi.json), đọc một lần."""
    global _danh_muc
    if _danh_muc is None:
        try:
            _danh_muc = set(json.loads(DANH_MUC.read_text(encoding="utf-8")).get("tep", []))
        except (OSError, ValueError):
            _danh_muc = set()
    return _danh_muc


def co_gi(trong_assets: str) -> bool:
    """Tệp này có dùng được không: có cục bộ, hoặc đã có trên kho."""
    ten = trong_assets.lstrip("/")
    return (ASSETS / ten).is_file() or ten in danh_muc()
