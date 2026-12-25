#!/usr/bin/env python3
"""Bung các URL playlist YouTube (PL... / Mix RD...) trong taq-mon-video.json thành từng URL video đơn youtu.be/<ID>."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_JSON = ROOT / "docs/assets/klo/taq-mon-video.json"
DEFAULT_BACKUP = ROOT / "tai-lieu/xuong/taq-playlist-goc.json"

VIDEO_ID_RE = re.compile(r"(?:youtu\.be/|youtube\.com/(?:watch\?[^#]*v=|shorts/|embed/))([\w-]{11})", re.I)
PLAYLIST_RE = re.compile(r"[?&]list=([\w-]+)", re.I)


def la_playlist(url: str) -> str | None:
    if not isinstance(url, str) or "youtube.com" not in url.lower():
        return None
    m = PLAYLIST_RE.search(url)
    if not m:
        return None
    if "/playlist" in url.lower() or not re.search(r"[?&]v=", url, re.I):
        return m.group(1)
    return None


def lay_video_id(url: str) -> str | None:
    m = VIDEO_ID_RE.search(url or "")
    return m.group(1) if m else None


def bung_playlist(url: str, max_items: int) -> list[str]:
    cmd = [
        "yt-dlp",
        "--flat-playlist",
        "--playlist-end", str(max_items),
        "--dump-single-json",
        "--no-warnings",
        url,
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"[CANH BAO] Khong chay duoc yt-dlp cho {url}: {e}", file=sys.stderr)
        return []
    if proc.returncode != 0:
        print(f"[CANH BAO] Khong bung duoc {url}: {proc.stderr.strip()[:200]}", file=sys.stderr)
        return []
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as e:
        print(f"[CANH BAO] yt-dlp tra JSON loi cho {url}: {e}", file=sys.stderr)
        return []
    out = []
    for entry in data.get("entries") or []:
        vid = entry.get("id") if isinstance(entry, dict) else None
        if vid and re.fullmatch(r"[\w-]{11}", str(vid)):
            out.append(f"https://youtu.be/{vid}")
    return out


def xu_ly_mang(ds: list[str], max_mix: int, max_pl: int, luu_goc: list[str]) -> list[str]:
    ket_qua: list[str] = []
    da_co_url: set[str] = set()
    da_co_vid: set[str] = set()

    def them(u: str) -> None:
        if not u or u in da_co_url:
            return
        vid = lay_video_id(u)
        if vid and vid in da_co_vid:
            return
        da_co_url.add(u)
        if vid:
            da_co_vid.add(vid)
        ket_qua.append(u)

    for raw in ds:
        u = (raw or "").strip()
        if not u:
            continue
        pid = la_playlist(u)
        if not pid:
            them(u)
            continue
        if u not in luu_goc:
            luu_goc.append(u)
        gioi_han = max_mix if pid.upper().startswith("RD") else max_pl
        vids = bung_playlist(u, gioi_han)
        if not vids:
            them(u)
        else:
            for v in vids:
                them(v)
    return ket_qua


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(DEFAULT_JSON))
    ap.add_argument("--backup", default=str(DEFAULT_BACKUP))
    ap.add_argument("--max-mix", type=int, default=15)
    ap.add_argument("--max-playlist", type=int, default=30)
    args = ap.parse_args()

    json_path = Path(args.json)
    backup_path = Path(args.backup)
    data = json.loads(json_path.read_text(encoding="utf-8"))

    backup = {"kho_thuong": [], "kho_dac_biet": []}
    if backup_path.exists():
        backup = json.loads(backup_path.read_text(encoding="utf-8"))

    for key in ("kho_thuong", "kho_dac_biet"):
        if isinstance(data.get(key), list):
            truoc = len(data[key])
            goc = backup.setdefault(key, [])
            data[key] = xu_ly_mang(data[key], args.max_mix, args.max_playlist, goc)
            print(f"{key}: {truoc} -> {len(data[key])} muc")

    backup_path.parent.mkdir(parents=True, exist_ok=True)
    backup_path.write_text(json.dumps(backup, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
