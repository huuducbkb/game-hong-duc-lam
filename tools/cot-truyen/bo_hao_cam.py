"""Bỏ thang hảo cảm khỏi dữ liệu truyện — chạy một lần, ghi cả hai nguồn.

Sếp chốt: thang hảo cảm 0..100 gần như vô dụng (chỉ 14/242 đoạn đổi nội dung;
Chương 1 tặng tối đa +10 nên 3/6 mức không bao giờ tới được). Thay bằng:
  - mỗi đoạn một lời kể cố định, chọn tay bản hay nhất;
  - tính cách NPC (`game/tinh_cach.json`) điều khiển giọng điệu;
  - hai bạn đồng hành đã khế ước (Tuyết Cơ, kiếm linh Hồng Trần) luôn nói
    kiểu tri kỷ, ghi bằng `quan_he` trong sổ NPC.

Lựa chọn từng đoạn ghi ở `CHON` — không suy diễn bằng máy, vì bản nào hay là
quyết định của người viết. Đoạn không có trong `CHON` giữ `ke` gốc.

Bản biến thể của bạn đồng hành viết cứng cảnh giới, nên khi lấy phải trả lại
placeholder động — không thì người chơi luyện vượt mốc sẽ đọc câu sai.
"""

import io
import json
import os

GOC_THU_MUC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
NGUON = [
    os.path.join(GOC_THU_MUC, "game", "chapters", "chuong1.json"),
    os.path.join(GOC_THU_MUC, "game", "chapters", "chuong2.json"),
]
BAN_SAO = [
    os.path.join(GOC_THU_MUC, "docs", "game", "du-lieu", "chuong1.json"),
    os.path.join(GOC_THU_MUC, "docs", "game", "du-lieu", "chuong2.json"),
]

BAN_DONG_HANH = {"Tuyết Cơ", "Hồng Trần"}

# mã đoạn -> mức của bản giữ lại. "goc" = giữ nguyên `ke`.
CHON = {
    # Kiếm linh kể chuyện mình đã sống qua bao nhiêu đời chủ — đúng chất tri kỷ.
    "c1_d11": "tri kỷ",
    # Hàn Lập lần đầu chạm mặt: hắn cân người như cân hàng.
    "c1_d16": "người dưng",
    "c1_p13": "tri kỷ",
    "c1_p17": "goc",
    "c2_d06": "goc",
    "c2_d12": "tri kỷ",
    # Hắn quan sát được bà bán đan bớt giá vì có người nhìn, và im.
    "c2_d20": "quen biết",
    "c2_d24b": "tri kỷ",
    "c2_d28": "goc",
    "c2_p02": "goc",
    "c2_p08": "tri kỷ",
    "c2_p17": "quen biết",
    "c2_p21b": "tri kỷ",
    "c2_p24": "goc",
}

# Bản biến thể viết cứng cảnh giới; câu gốc dùng placeholder động.
TRA_PLACEHOLDER = {
    "c2_d24b": ("Ngươi mới Luyện Khí tầng hai. Một tên tà tu thấp nhất ở đây cũng tầng năm. "
                "Ngươi không thắng được. Ngươi chỉ có thể chọn cách sống sót.",
                "Ngươi mới {canh_gioi}. Một tên tà tu thấp nhất ở đây cũng tầng năm — "
                "hắn {hon_nguoi}. {loi_khuyen}"),
    "c2_p21b": ("Ngươi mới Luyện Khí tầng hai. Một tên tà tu thấp nhất ở đây cũng tầng năm. "
                "Ngươi không thắng được. Ngươi chỉ có thể chọn cách sống sót.",
                "Ngươi mới {canh_gioi}. Một tên tà tu thấp nhất ở đây cũng tầng năm — "
                "hắn {hon_nguoi}. {loi_khuyen}"),
    "c1_p13": ("Ngươi mới tầng hai, đủ để sống, nhưng không đủ để thắng.",
               "Ngươi mới {canh_gioi}, đủ để sống, nhưng không đủ để thắng."),
}


def _doc(p):
    raw = io.open(p, encoding="utf-8").read()
    return json.loads(raw), raw


def _ghi(p, data, raw_cu):
    ra = json.dumps(data, ensure_ascii=False, indent=2)
    if raw_cu.endswith("\n"):
        ra += "\n"
    io.open(p, "w", encoding="utf-8").write(ra)


def _chuyen(data):
    tk = {"go_bien_the": 0, "go_dieu_kien": 0, "go_hieu_ung": 0, "giu": [], "tra": []}
    for x in data["doan"]:
        bts = x.get("bien_the") or []
        npc_trong_canh = sorted({b["npc"] for b in bts if b.get("npc")})
        muc = CHON.get(x["id"], "goc")

        if bts and muc != "goc":
            ban = next((b for b in bts
                        if b.get("muc") == muc and b.get("npc") in npc_trong_canh), None)
            assert ban, f"{x['id']}: không có bản mức '{muc}'"
            ke = ban["ke"]
            if x["id"] in TRA_PLACEHOLDER:
                cu, moi = TRA_PLACEHOLDER[x["id"]]
                assert cu in ke, f"{x['id']}: không thấy câu viết cứng để trả lại"
                ke = ke.replace(cu, moi)
                tk["tra"].append(x["id"])
            x["ke"] = ke
            tk["giu"].append((x["id"], muc, ban["npc"]))

        # Giữ danh sách NPC trong cảnh: AI kể chuyện cần biết ai đang nói.
        if npc_trong_canh and not x.get("npc"):
            x["npc"] = npc_trong_canh
        if bts:
            del x["bien_the"]
            tk["go_bien_the"] += 1

        for lc in x.get("lua_chon") or []:
            dk = lc.get("dieu_kien")
            if dk and ("hao_cam" in dk or "hao_cam_max" in dk):
                # Sếp chốt: giữ lối rẽ bạn/thù, mở bằng lựa chọn người chơi.
                for k in ("hao_cam", "hao_cam_max"):
                    dk.pop(k, None)
                if not dk:
                    del lc["dieu_kien"]
                tk["go_dieu_kien"] += 1

        for hu in [x.get("hieu_ung_vao")] + [lc.get("hieu_ung") for lc in x.get("lua_chon") or []]:
            if not hu:
                continue
            if hu.pop("hao_cam", None) is not None:
                tk["go_hieu_ung"] += 1
            for ten, info in (hu.get("gap_npc") or {}).items():
                if "hao_cam" in info:
                    del info["hao_cam"]
                    tk["go_hieu_ung"] += 1
                    if ten in BAN_DONG_HANH:
                        # Khế ước xong: hai bạn đồng hành nói kiểu tri kỷ.
                        info["quan_he"] = "tri kỷ"
    return tk


def main():
    for nguon, ban_sao in zip(NGUON, BAN_SAO):
        data, raw = _doc(nguon)
        tk = _chuyen(data)
        _ghi(nguon, data, raw)
        _, raw_sao = _doc(ban_sao)
        _ghi(ban_sao, data, raw_sao)
        print(f"{os.path.basename(nguon)}: bỏ {tk['go_bien_the']} bien_the, "
              f"{tk['go_dieu_kien']} điều kiện hảo cảm, {tk['go_hieu_ung']} hiệu ứng hảo cảm")
        for did, muc, npc in tk["giu"]:
            print(f"   giữ bản {muc:11} · {did} ({npc})")
        if tk["tra"]:
            print(f"   trả placeholder: {tk['tra']}")


if __name__ == "__main__":
    main()
