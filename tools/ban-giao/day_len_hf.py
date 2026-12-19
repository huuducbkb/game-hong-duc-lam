"""Đẩy tài nguyên nặng của docs/assets/ lên Hugging Face Dataset.

Tách khỏi repo để GitHub Pages nhẹ đi: mỗi lần deploy không phải tải lại 55 MB
ảnh, video, tiếng.

    export HF_TOKEN=hf_...            # token quyền Write, KHÔNG commit vào repo
    python3 tools/ban-giao/day_len_hf.py --thu # xem sẽ đẩy gì, không đẩy
    python3 tools/ban-giao/day_len_hf.py       # đẩy thật
    python3 tools/ban-giao/day_len_hf.py --goc ""   # quay lại đọc tài nguyên cục bộ

Tài khoản lấy từ --tai-khoan hoặc biến HF_TAI_KHOAN; tên kho từ --dataset
(mặc định hong-duc-tu-tien-assets).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import urllib.request
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent.parent
ASSETS = GOC / "docs" / "assets"
# Thư mục nặng, đẩy cả cây. ui/ nhỏ nhưng nằm trong CSS nên vẫn đẩy để dùng được
# khi cần; riêng tệp CSS/JS cấu hình thì để lại repo.
THU_MUC = ["scene", "ui", "video", "am", "library"]
TEP_LE = ["bia.jpg"]
MAU_KIEM = ["scene/bc_c2_p01_roi_mon.jpg", "video/intro.mp4", "am/c2_p01_roi_mon.mp3"]


def thu_thap(chi: str = "") -> list[tuple[Path, str]]:
    """(đường dẫn trên đĩa, đường dẫn trong kho) cho mọi tệp cần đẩy.

    `chi` = "am" hay "scene/nho" thì chỉ lấy phần đó (bot chỉ có tệp mới).
    """
    ra: list[tuple[Path, str]] = []
    for ten in THU_MUC:
        if chi and not (ten == chi or chi.startswith(ten + "/") or ten.startswith(chi + "/")):
            continue
        d = ASSETS / ten
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                ra.append((p, p.relative_to(ASSETS).as_posix()))
    for ten in TEP_LE:
        if chi and chi not in ten:
            continue
        p = ASSETS / ten
        if p.is_file():
            ra.append((p, ten))
    return ra


def _bam(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for khuc in iter(lambda: f.read(1 << 20), b""):
            h.update(khuc)
    return h.hexdigest()[:10]


def ghi_danh_muc(ds: list[tuple[Path, str]], url: str) -> None:
    """Danh mục tệp đã có trên kho — nguồn sự thật cho Xưởng và test.

    `bam` là dấu nội dung từng tệp: Xưởng gắn vào `?v=` để không dính bản cũ
    trong bộ nhớ đệm, và so dấu để biết ảnh vừa gửi đã thay bản cũ chưa.
    """
    import json
    import time

    p = ASSETS / "tai-san-co-gi.json"
    cu_tep: list[str] = []
    cu_bam: dict[str, str] = {}
    if p.is_file():
        try:
            cu = json.loads(p.read_text(encoding="utf-8"))
            cu_tep = cu.get("tep", [])
            cu_bam = cu.get("bam", {}) or {}
        except ValueError:
            pass
    tep = sorted(set(cu_tep) | {ten for _, ten in ds})
    bam = dict(cu_bam)
    for duong, ten in ds:
        try:
            bam[ten] = _bam(duong)
        except OSError:
            continue
    p.write_text(json.dumps({
        "goc": url,
        "cap_nhat": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tep": tep,
        "bam": dict(sorted(bam.items())),
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"đã ghi danh mục {p.name}: {len(tep)} tệp")


def goc_url(tai_khoan: str, dataset: str) -> str:
    return f"https://huggingface.co/datasets/{tai_khoan}/{dataset}/resolve/main/"


def ghi_goc(url: str) -> None:
    """Ghi địa chỉ gốc vào docs/assets/tai-san.js — một chỗ duy nhất."""
    p = ASSETS / "tai-san.js"
    s = p.read_text(encoding="utf-8")
    dau, cuoi = 'window.TAI_SAN_GOC = "', '";'
    i = s.index(dau) + len(dau)
    j = s.index(cuoi, i)
    p.write_text(s[:i] + url + s[j:], encoding="utf-8")
    print(f"đã ghi TAI_SAN_GOC = {url or '(rỗng — đọc cục bộ)'}")


def kiem_link(url: str) -> None:
    """Hỏi thử vài tệp: mã trả về, kiểu nội dung, có cho phép CORS và Range không."""
    for ten in MAU_KIEM:
        u = url + ten
        req = urllib.request.Request(u, method="HEAD")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                h = r.headers
                print(f"  {ten:34s} {r.status}  {h.get('content-type', '?'):28s}"
                      f" CORS={h.get('access-control-allow-origin', 'KHÔNG')}"
                      f" Range={h.get('accept-ranges', 'KHÔNG')}"
                      f" {int(h.get('content-length', 0)) / 1024:.0f} KB")
        except Exception as e:  # noqa: BLE001
            print(f"  {ten:34s} LỖI {e}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tai-khoan", default=os.environ.get("HF_TAI_KHOAN", ""),
                    help="tên tài khoản hoặc tổ chức trên Hugging Face")
    ap.add_argument("--dataset", default="hong-duc-tu-tien-assets")
    ap.add_argument("--token", default=os.environ.get("HF_TOKEN", ""),
                    help="token quyền Write; mặc định lấy từ HF_TOKEN")
    ap.add_argument("--thu", action="store_true", help="chỉ liệt kê, không đẩy")
    ap.add_argument("--chi", default="",
                    help="chỉ đẩy một phần, vd: am · scene/nho · video")
    ap.add_argument("--goc", default=None,
                    help="ghi địa chỉ gốc vào docs/assets/tai-san.js (rỗng = cục bộ)")
    a = ap.parse_args()

    ds = thu_thap(a.chi)
    tong = sum(p.stat().st_size for p, _ in ds)
    print(f"{len(ds)} tệp, {tong / 1048576:.1f} MB")

    if a.goc is not None:
        ghi_goc(a.goc)

    if a.thu or not a.tai_khoan:
        if not a.tai_khoan:
            print("thiếu --tai-khoan (hoặc HF_TAI_KHOAN) — chỉ liệt kê, không đẩy")
        for p, ten in ds[:8]:
            print(f"  {ten:44s} {p.stat().st_size / 1024:8.0f} KB")
        if len(ds) > 8:
            print(f"  … và {len(ds) - 8} tệp nữa")
        return 0

    if not a.token:
        print("thiếu token: đặt HF_TOKEN trong môi trường (đừng ghi vào repo)", file=sys.stderr)
        return 2

    from huggingface_hub import HfApi

    api = HfApi(token=a.token)
    api.create_repo(repo_id=f"{a.tai_khoan}/{a.dataset}", repo_type="dataset",
                    private=False, exist_ok=True)
    print(f"kho: {a.tai_khoan}/{a.dataset}")

    for ten in THU_MUC:
        if a.chi and not (ten == a.chi or a.chi.startswith(ten + "/")
                          or ten.startswith(a.chi + "/")):
            continue
        d = ASSETS / ten
        if not d.is_dir():
            continue
        print(f"đẩy {ten}/ …")
        api.upload_folder(
            repo_id=f"{a.tai_khoan}/{a.dataset}", repo_type="dataset",
            folder_path=str(d), path_in_repo=ten,
            ignore_patterns=["*.tmp", ".*", "**/.*"],
            commit_message=f"tài nguyên {ten}/ từ game-hong-duc-lam",
        )
    for ten in TEP_LE:
        if a.chi and a.chi not in ten:
            continue
        p = ASSETS / ten
        if p.is_file():
            print(f"đẩy {ten} …")
            api.upload_file(repo_id=f"{a.tai_khoan}/{a.dataset}", repo_type="dataset",
                            path_or_fileobj=str(p), path_in_repo=ten,
                            commit_message=f"tài nguyên {ten}")

    url = goc_url(a.tai_khoan, a.dataset)
    ghi_danh_muc(ds, url)
    print("kiểm link trực tiếp:")
    kiem_link(url)
    if a.goc is None:
        ghi_goc(url)
    print(f"gốc tài nguyên: {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
