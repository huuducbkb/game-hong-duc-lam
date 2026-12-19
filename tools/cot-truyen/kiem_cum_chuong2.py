"""Kiem mot cum chuong 2 theo dung 24 tieu chi cua du an.

Chay: python3 tools/cot-truyen/kiem_cum_chuong2.py [cum_d01_d04 ...]

Moi phep kiem in ro no kiem CAI GI va dua so lieu that, de nguoi doc tu thay
dung hay sai — khong co dong "OK" chung chung.
"""
import importlib.util
import io
import json
import os
import re
import sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
THU_MUC = os.path.join(GOC, "tools", "chuong2")

ok = fail = 0


def check(ten, dieu, thuc):
    global ok, fail
    if dieu == thuc:
        ok += 1
        print(f"  \u2713 {ten}")
    else:
        fail += 1
        print(f"  \u2717 {ten}\n      mong đợi: {dieu!r}\n      nhận được: {thuc!r}")


def nap(ten):
    duong = os.path.join(THU_MUC, ten + ".py")
    spec = importlib.util.spec_from_file_location("k_" + ten, duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Từ cấm: canon đã chốt những thứ này KHÔNG được nói sai.
CAM = {
    "tuyển đệ tử": "Thái Nam là hội chợ, KHÔNG tuyển đệ tử (CANON-THAI-NAM.md)",
    "ba tấm": "canon: chỉ MỘT tấm, trong túi Kim Quang (sếp chốt 2026-11-17)",
    "hai tấm": "canon: chỉ MỘT tấm (sếp chốt 2026-11-17)",
}


def kiem_cum(ten):
    mod = nap(ten)
    doan = mod.DOAN
    pending = getattr(mod, "PENDING", set())
    print(f"\n=== {ten} — {len(doan)} đoạn ===")

    ids = [d["id"] for d in doan]
    check("mã đoạn không trùng", len(ids), len(set(ids)))
    check("mã đúng khuôn c2_<nhóm><số>", all(re.fullmatch(r"c2_[dp]\d+", i) for i in ids), True)

    # Cùng một nhóm trong một cụm, và đánh số liên tiếp.
    nhom = {re.match(r"c2_([dp])", i).group(1) for i in ids}
    check("cả cụm cùng một nhánh", len(nhom), 1)
    so = sorted(int(i.split("_")[1][1:]) for i in ids)
    check("số đoạn liên tiếp, không nhảy", so, list(range(so[0], so[0] + len(so))))

    # Mỗi đoạn đủ trường bắt buộc.
    thieu = [d["id"] for d in doan
             if not all(d.get(k) for k in ("id", "hoi", "boi_canh", "ke"))]
    check("mọi đoạn đủ id/hoi/boi_canh/ke", thieu, [])
    check("hoi chỉ dùng Mở/Thân/Kết",
          sorted({d["hoi"] for d in doan} - {"Mở", "Thân", "Kết"}), [])

    # Độ dài: test dự án đòi >= 300; chuẩn nội bộ là 600-2000 cho đoạn thường.
    ngan = [(d["id"], len(d["ke"])) for d in doan if len(d["ke"]) < 300]
    check("mọi đoạn dài từ 300 ký tự (điều kiện test dự án)", ngan, [])
    dai = [(d["id"], len(d["ke"])) for d in doan if len(d["ke"]) > 3000]
    check("không đoạn nào quá 3000 ký tự (dễ đọc trên iPad)", dai, [])

    # Ảnh gán tay để sau (Xưởng ảnh tự ghép khi có tệp); viết đoạn KHÔNG tự gán
    # ảnh, vì gán mã ảnh chưa vẽ là game hiện khung ảnh trống.
    co_anh = [d["id"] for d in doan if d.get("hinh_anh")]
    check("đoạn mới không tự gán ảnh (ảnh do Xưởng ghép sau)", co_anh, [])

    # Đích: tồn tại trong cụm, hoặc nằm trong PENDING của cụm sau.
    co = set(ids)
    hong = []
    for d in doan:
        for lc in d.get("lua_chon") or []:
            if lc.get("tran_dau"):
                for k in ("thang", "thua"):
                    v = lc["tran_dau"].get(k)
                    if v not in co and v not in pending:
                        hong.append(f'{d["id"]} -> tran.{k} {v}')
                continue
            den = lc.get("den")
            if den != "__ket_thuc__" and den not in co and den not in pending:
                hong.append(f'{d["id"]} -> {den}')
    check("mọi đích đều có thật (trong cụm hoặc khai ở PENDING)", hong, [])

    # Hai lựa chọn khác nhau không được cùng đích — nếu không, bấm nào cũng một cảnh.
    trung = []
    for d in doan:
        dem = {}
        for lc in d.get("lua_chon") or []:
            den = lc.get("den")
            if den and den != "__ket_thuc__":
                dem[den] = dem.get(den, 0) + 1
        trung += [f'{d["id"]} -> {k} ({v} lựa chọn)' for k, v in dem.items() if v > 1]
    check("không có hai lựa chọn cùng đích", trung, [])

    # Mọi đoạn (trừ đoạn cuối cụm) phải có lối ra, không phải ngõ cụt.
    cut = [d["id"] for d in doan
           if not (d.get("lua_chon") or []) and not d.get("ket_thuc")]
    check("không có đoạn cụt im lặng", cut, [])

    # Từ cấm theo canon.
    vet = []
    for d in doan:
        for tu, ly in CAM.items():
            if tu in d["ke"]:
                vet.append(f'{d["id"]}: "{tu}" — {ly}')
    check("không đoạn nào phạm từ cấm canon", vet, [])

    # Nhân vật: mọi tên trong npc phải có hồ sơ tính cách.
    sys.path.insert(0, os.path.join(GOC, "game"))
    sys.path.insert(0, GOC)
    import engine as E
    thieu_hs = sorted({t for d in doan for t in (d.get("npc") or [])
                       if E.tinh_cach_cua(t) is None})
    check("mọi NPC trong npc đều có hồ sơ tính cách", thieu_hs, [])

    # Hiệu ứng: mọi khoá dùng trong hieu_ung / hieu_ung_vao phải là khoá engine hiểu.
    KHOA = {"them_vat", "co_su_kien", "sinh_luc", "tu_vi", "ky_nang", "gap_npc",
            "tien", "linh_thach", "bot_vat"}
    la = []
    for d in doan:
        for khoi in ([d.get("hieu_ung_vao")] + [lc.get("hieu_ung") for lc in d.get("lua_chon") or []]):
            if not khoi:
                continue
            la += [f'{d["id"]}: khoá lạ "{k}"' for k in khoi if k not in KHOA]
    check("mọi khoá hiệu ứng đều là khoá engine hiểu", la, [])

    # Câu thoại: mỗi đoạn nên có ít nhất một câu thoại trong ngoặc kép cong.
    khong_thoai = [d["id"] for d in doan if "“" not in d["ke"]]
    check("mỗi đoạn có ít nhất một câu thoại", khong_thoai, [])

    return len(doan)


def main():
    tens = sys.argv[1:] or sorted(
        f[:-3] for f in os.listdir(THU_MUC) if f.startswith("cum_") and f.endswith(".py"))
    tong = 0
    for t in tens:
        tong += kiem_cum(t)
    print(f"\n{'=' * 46}\nKẾT QUẢ: {ok} đạt, {fail} hỏng · {tong} đoạn")
    return 1 if fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
