#!/usr/bin/env python3
"""Quy ước tên + manifest album ảnh tiểu nhị Thanh Âm quán."""
from __future__ import annotations

import json
import re
from pathlib import Path

TAQ_KEYS = [
    "tra_sen", "banh_dau", "che_hat_sen", "ruou_nep_cam",
    "goi_ngo_sen", "pho_ga", "ruou_bau_da", "nem_cong",
]
KEY_BY_SLOT = {f"{i:02d}": key for i, key in enumerate(TAQ_KEYS, 1)}
SLOT_BY_KEY = {key: slot for slot, key in KEY_BY_SLOT.items()}
TEN_RE = re.compile(r"^klo_npc_taq_mon_(0[1-8])(?:_(\d{2,}))?\.(?:png|jpe?g|webp)$", re.IGNORECASE)


def tach_ten(ten: str) -> tuple[str | None, int]:
    """Trả (slot 01..08, số thứ tự). Base không hậu tố là số 1."""
    m = TEN_RE.match(Path(ten).name)
    if not m:
        return None, 0
    return m.group(1), int(m.group(2)) if m.group(2) else 1


def ten_cho(slot: str, so: int, ext: str = ".png") -> str:
    slot = f"{int(slot):02d}"
    hau = "" if so <= 1 else f"_{so:02d}"
    return f"klo_npc_taq_mon_{slot}{hau}{ext}"


def so_lon_nhat(ds: list[str]) -> int:
    lon = 0
    for ten in ds or []:
        slot, so = tach_ten(ten)
        if slot:
            lon = max(lon, so)
    return lon


def manifest_tu_thu_muc(out_dir: str | Path) -> dict[str, list[str]]:
    out_dir = Path(out_dir)
    ds = {key: [] for key in TAQ_KEYS}
    if not out_dir.is_dir():
        return ds
    for f in out_dir.iterdir():
        if not f.is_file() or f.suffix.lower() != ".png":
            continue
        slot, so = tach_ten(f.name)
        if not slot:
            continue
        key = KEY_BY_SLOT[slot]
        ds[key].append((so, f.name))
    for key in TAQ_KEYS:
        ds[key] = [ten for _, ten in sorted(ds[key], key=lambda x: (x[0], x[1].lower()))]
    return ds


def ghi_manifest(out_dir: str | Path, manifest_path: str | Path | None = None) -> dict:
    out_dir = Path(out_dir)
    manifest_path = Path(manifest_path) if manifest_path else out_dir / "taq-mon-anh.json"
    ds = manifest_tu_thu_muc(out_dir)
    meta = {}
    if manifest_path.exists():
        try:
            cu = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(cu.get("meta"), dict):
                meta = cu["meta"]
        except (OSError, ValueError):
            meta = {}
    if meta:
        ds["meta"] = meta
    manifest_path.write_text(json.dumps(ds, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return ds
