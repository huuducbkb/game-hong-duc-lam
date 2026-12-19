"""Kiem cau khang dinh TUYET DOI — tiêu chí #21.

Cau dang "chua tung thay ... nhu the nay", "dam nhat ta tung", "lan dau tien",
"duy nhat" la noi loi an: no khang dinh mot MENH DE VE THE GIOI, ma khong ai
kiem menh de do. Loi that da xay ra:

    c2_p06 — Tuyet Co (phong an ngan nam, tung song o Hop Hoan Tong) noi
    "Ta chua thay linh khi dam the nay tu khi con song" trong khi Thai Nam Coc
    la hoi cho tan tu Luyen Khi ky, linh khi chi loang.

20 tieu chi cu deu so TRUYEN VOI CHINH TRUYEN nen khong bat duoc loi nay.
Them tieu chi #21: so TRUYEN VOI THIET LAP THE GIOI (tai-lieu/CANON-THE-GIOI.md).

Cong cu nay KHONG tu biet dung sai. No lam hai viec:
  1. Liet ke moi cau tuyet doi, kem muc rui ro.
  2. Doi mot DAN CHUNG cho tung cau, luu o tai-lieu/tuyet-doi-da-duyet.json.
     Cau chua co dan chung ma rui ro CAO thi thoat ma 1.

Chay:
    python3 tools/cot-truyen/kiem_tuyet_doi.py            # kiem, thoat 1 neu thieu dan chung
    python3 tools/cot-truyen/kiem_tuyet_doi.py --tat-ca   # in ca cau rui ro thap
    python3 tools/cot-truyen/kiem_tuyet_doi.py --ghi      # ghi bo khung dan chung con thieu
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent.parent
DUYET = GOC / "tai-lieu" / "tuyet-doi-da-duyet.json"
CANON = GOC / "tai-lieu" / "CANON-THE-GIOI.md"

# Menh de KHANG DINH VE THE GIOI. Gap tu nao trong day thi cau phai co dan
# chung — khong the chỉ "so trong doi nhan vat" la xong.
TU_THE_GIOI = (
    "linh khí", "canh giới", "cảnh giới", "tầng", "tông môn", "môn phái",
    "linh thạch", "linh căn", "đậm", "loãng", "nồng", "giá", "pháp khí",
    "đan dược", "tà tu", "yêu thú", "cửu châu", "việt quốc", "thăng tiên lệnh",
)

MAU = [
    # "chưa từng thấy X", "chưa thấy X", "chưa gặp ai"
    # CÓ "chưa thấy" riêng: câu lỗi thật c2_p06 viết "Ta chưa thấy linh khí đậm
    # thế này" — KHÔNG có chữ "từng", nên mẫu chỉ khớp "chưa từng" đã bỏ lọt
    # đúng câu cần bắt. Đây là bài học: mẫu hẹp hơn ngôn ngữ thật.
    (re.compile(r"chưa\s+(?:từng\s+)?(?:thấy|gặp|nghe|nói|uống|ăn|được)\b"), "chưa …"),
    (re.compile(r"chưa\s+bao\s+giờ\s+\w+"), "chưa bao giờ"),
    # "từ khi còn sống" — so với cả một đời, luôn cần dẫn chứng
    (re.compile(r"từ\s+khi\s+còn\s+sống"), "từ khi còn sống"),
    # "loãng hơn động phủ ta từng ở" — so sánh với kinh nghiệm cả đời
    (re.compile(r"hơn\s+.{0,35}\btừng\b"), "hơn … từng"),
    (re.compile(r"trong\s+đời\s+(?:ta|ngươi)"), "trong đời"),
    # "đậm nhất ta từng", "khó nhất ta từng làm"
    (re.compile(r"nhất\s+(?:ta|ngươi|hắn|nàng)\s+(?:từng|gặp|thấy|làm)"), "nhất … từng"),
    (re.compile(r"\bnhất\s+trong\b"), "nhất trong"),
    (re.compile(r"\bduy\s+nhất\b"), "duy nhất"),
    (re.compile(r"lần\s+đầu(?:\s+tiên)?\b"), "lần đầu"),
    (re.compile(r"chưa\s+(?:một\s+lần|ai|kẻ\s+nào)"), "chưa một lần"),
    (re.compile(r"không\s+ai\s+(?:từng|làm|biết)"), "không ai …"),
    # cấu trúc so sánh với cả đời: "thứ xa xỉ nhất ta từng tiêu"
    (re.compile(r"(?:nhất|hơn\s+cả)\b.{0,40}(?:đời|kiếp|ngàn\s+năm)"), "so với cả đời"),
]


def bo_cau(ke: str) -> list[str]:
    """Tach cau, giu ca cau trong ngoac kep (loi NPC)."""
    return [c.strip() for c in re.split(r"(?<=[.!?…])\s+|\n+", ke) if c.strip()]


def la_loi_npc(cau: str) -> bool:
    return "“" in cau or '"' in cau


def rui_ro(cau: str) -> str:
    """CAO khi cau khang dinh ve the gioi, hoac la loi NPC noi ve the gioi."""
    thap = cau.lower()
    co_tu = any(t in thap for t in TU_THE_GIOI)
    if co_tu:
        return "CAO"
    if la_loi_npc(cau) and re.search(r"ngươi|ta\s+đã|ở\s+đây", thap):
        return "VỪA"
    return "THẤP"


def doc_da_duyet() -> dict:
    if not DUYET.exists():
        return {"ghi_chu": "", "cau": []}
    return json.loads(io.open(DUYET, encoding="utf-8").read())


def co_dan_chung(ban_ghi: list[dict], doan: str, cau: str) -> dict | None:
    """Khop mem: cung doan + mot doan trich trong cau nam trong cau that."""
    for b in ban_ghi:
        if b.get("doan") != doan:
            continue
        trich = b.get("trich", "")
        if trich and trich in cau:
            return b
    return None


def quet() -> list[dict]:
    ra = []
    for p in sorted((GOC / "game" / "chapters").glob("chuong*.json")):
        ch = json.loads(io.open(p, encoding="utf-8").read())
        for d in ch["doan"]:
            ke = d.get("ke") or ""
            for cau in bo_cau(ke):
                for mau, ten in MAU:
                    if mau.search(cau):
                        ra.append({
                            "chuong": ch["chuong"],
                            "doan": d["id"],
                            "mau": ten,
                            "rui_ro": rui_ro(cau),
                            "cau": cau,
                        })
                        break
    return ra


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tat-ca", action="store_true", help="in cả câu rủi ro thấp")
    ap.add_argument("--ghi", action="store_true",
                    help="ghi bộ khung dẫn chứng còn thiếu vào tệp duyệt")
    a = ap.parse_args()

    tat = quet()
    da = doc_da_duyet()["cau"]
    thieu = [x for x in tat if not co_dan_chung(da, x["doan"], x["cau"])]
    thieu_cao = [x for x in thieu if x["rui_ro"] == "CAO"]

    dem = {}
    for x in tat:
        dem[x["rui_ro"]] = dem.get(x["rui_ro"], 0) + 1

    print(f"Quét {len(tat)} câu tuyệt đối trong chương 1–2.")
    print("  " + " · ".join(f"{k}: {v}" for k, v in sorted(dem.items())))
    print(f"  đã có dẫn chứng: {len(tat) - len(thieu)} · còn thiếu: {len(thieu)}"
          f" (trong đó CAO: {len(thieu_cao)})")
    print()

    if a.tat_ca or thieu_cao:
        for x in (thieu if a.tat_ca else thieu_cao):
            print(f"  [{x['rui_ro']}] {x['doan']}  ({x['mau']})")
            print(f"        {x['cau']}")
            if x["rui_ro"] == "CAO":
                print(f"        ↳ phải truy về một dòng trong {CANON.name}")
            print()

    if a.ghi:
        khung = [{"doan": x["doan"], "trich": "", "ly_do": "",
                  "canon": ""} for x in thieu_cao]
        DUYET.parent.mkdir(parents=True, exist_ok=True)
        io.open(DUYET, "w", encoding="utf-8").write(
            json.dumps({"ghi_chu": "Dẫn chứng cho câu tuyệt đối — xem "
                        "tools/cot-truyen/kiem_tuyet_doi.py", "cau": da + khung},
                       ensure_ascii=False, indent=2) + "\n")
        print(f"Đã ghi bộ khung vào {DUYET} — điền 'trich' + 'ly_do' rồi chạy lại.")

    if thieu_cao and not a.ghi:
        print(f"THIẾU DẪN CHỨNG: {len(thieu_cao)} câu rủi ro CAO.")
        print("Điền vào tai-lieu/tuyet-doi-da-duyet.json, hoặc viết lại câu.")
        return 1

    print("Không còn câu tuyệt đối rủi ro CAO nào thiếu dẫn chứng.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
