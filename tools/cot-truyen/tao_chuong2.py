"""Sinh chuong2.json cho CA HAI nguon (luat Two-source).

Nguon su that la cac cum trong tools/chuong2/ — moi cum mot module, viet tay.
Module nay chi ghep lai va ghi ra dia, khong tu nghi ra chu.

    python3 tools/cot-truyen/tao_chuong2.py           # ghi ca hai ban
    python3 tools/cot-truyen/tao_chuong2.py --kiem    # chi kiem, khong ghi
"""
import argparse
import importlib.util
import io
import json
import os

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
THU_MUC_CUM = os.path.join(GOC, "tools", "chuong2")
BAN = [os.path.join(GOC, "game", "chapters", "chuong2.json"),
       os.path.join(GOC, "docs", "game", "du-lieu", "chuong2.json")]

# Thu tu nay quyet dinh thu tu doan trong JSON — giu cho de doc, khong anh huong engine.
CUM = ["cum_d01_d04", "cum_d05_d08", "cum_d09_d12", "cum_d13_d16",
       "cum_d17_d20", "cum_d21_d24", "cum_d25_d28", "cum_d29_d32",
       "cum_d33_d36", "cum_p01_p04", "cum_p05_p08", "cum_p09_p12",
       "cum_p13_p16", "cum_p17_p20", "cum_p21_p24", "cum_p25_p28",
       "cum_p29_p32", "cum_p33_p36"]


def _nap(ten: str):
    duong = os.path.join(THU_MUC_CUM, ten + ".py")
    if not os.path.exists(duong):
        return None
    spec = importlib.util.spec_from_file_location("c2_" + ten, duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Lời kết TẠM khi chương còn đang viết dở (sếp chốt 2026-11-17, cách b). Phải có
# `ke` vì màn kết đọc nó, và test cũng đọc. Sinh lời kết thật thì ghi đè KET_THAT.
KET_TAM = {
    "boi_canh": "Chương 2 — đang viết",
    "ke": "Chương hai còn đang viết. Đoạn này là chỗ dừng tạm, không phải kết chương.",
    "chuong_sau": 3,
}

KET_THAT: dict = {}


def _da_du_nhanh(doan: list[dict]) -> bool:
    """Chương chỉ khép được khi CẢ HAI nhánh đã có đoạn kết thật."""
    return (any(d["id"].startswith("c2_d") for d in doan)
            and any(d["id"].startswith("c2_p") for d in doan))


def ghep() -> dict:
    doan = []
    for ten in CUM:
        mod = _nap(ten)
        if mod is not None:
            doan.extend(mod.DOAN)
    # Chỉ khai nhóm đã có đoạn đầu thật: engine ném lỗi nếu bảng này trỏ vào đoạn
    # không tồn tại, mà nhánh chưa viết thì chưa có c2_p01.
    dau = {"tan_tu": "c2_d01", "mon_phai": "c2_p01"}
    co = {d["id"] for d in doan}
    return {
        "chuong": 2,
        "ten": "Tiểu hội Thái Nam Sơn Cốc",
        "tom_tat": "Hội chợ tán tu mấy năm mở một lần, và tấm Thăng Tiên Lệnh "
                   "trong túi một kẻ sắp chết.",
        "doan_dau_theo_nhom": {k: v for k, v in dau.items() if v in co},
        "doan": doan,
        "ket": KET_TAM if not _da_du_nhanh(doan) else KET_THAT,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kiem", action="store_true", help="chỉ kiểm, không ghi")
    args = ap.parse_args()

    data = ghep()
    chu = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    if args.kiem:
        for p in BAN:
            cu = io.open(p, encoding="utf-8").read() if os.path.exists(p) else ""
            print(f"{p}: {'khớp' if cu == chu else 'LỆCH'}")
        return 0
    for p in BAN:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        io.open(p, "w", encoding="utf-8").write(chu)
        print(f"ghi {p}: {len(data['doan'])} đoạn")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
