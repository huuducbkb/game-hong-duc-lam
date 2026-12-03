"""Dot 1 — nhanh D: doan giao + 4 loi ket.

Gieo bien o cac doan cu (co_su_kien), roi dung dieu_kien de re 4 nhanh ket.
Sua CA HAI ban JSON (game/chapters + docs/game/du-lieu) — luat Two-source.
"""
import io
import json
import os

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAN = [f"{GOC}/game/chapters/chuong2.json", f"{GOC}/docs/game/du-lieu/chuong2.json"]

BOI_CANH = "Sườn đông — rạng sáng ngày cuối"

DOI_DAU = {
    "id": "c2_d_doi_dau",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "Ta trèo lên sườn đông trước khi trời sáng, chỗ ta đoán hắn sẽ đi qua.\n\n"
        "Hắn tới khi sao mai còn một chấm. Áo xám ướt sương, túi vải buộc chéo "
        "trước ngực, và một tay hắn luôn để trong vạt áo — chỗ có tấm lệnh.\n\n"
        "Hắn dừng cách ta bốn bước. Không rút kiếm.\n\n"
        "“Ta đoán là ngươi,” — hắn nói. — “Ngươi đứng trên đường ta đi từ hôm qua.”\n\n"
        "“Ta cần một tấm.”\n\n"
        "“Ta biết.” — Hắn nhìn ta, không ngạc nhiên, không giận. — “Cả cái cốc này "
        "đều cần một tấm. Khác nhau ở chỗ ai tới trước.”\n\n"
        "Ta nhìn bàn tay hắn trong vạt áo. Đêm qua kiếm linh nói hắn chậm hơn ta "
        "một nhịp. Nhưng đêm qua hắn cũng vừa giết một kẻ tầng chín.\n\n"
        "“Ngươi có thể đi,” — ta nói. — “Ta không cần cả ba tấm.”\n\n"
        "“Nhưng ngươi cần một.” — Hắn đứng yên. — “Vậy thì đánh. Đánh xong, "
        "người đứng được sẽ đi tiếp.”"
    ),
    "lua_chon": [
        {
            "chu": "Rút kiếm.",
            "den": None,
            "tran_dau": {
                "doi_thu": "han_lap_d",
                "thang": "c2_d_thang",
                "thua": "c2_d_thua",
            },
        },
        {"chu": "Bỏ đi. Không đáng.", "den": "c2_d_bo_di"},
    ],
    "canh_gioi_dich": "Luyện Khí tầng 9",
}

THANG = {
    "id": "c2_d_thang",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "Hắn lao tới trước — vẫn thế, vẫn nhanh hơn ta tưởng.\n\n"
        "Nhưng đêm qua hắn đã đánh một trận, và ta thì ngủ được hai khắc. "
        "Đòn thứ ba của hắn chậm đi nửa nhịp. Ta thấy nửa nhịp ấy.\n\n"
        "Kiếm ta chạm sườn hắn, và ta nghe tiếng hắn thở ra — không phải tiếng đau, "
        "mà tiếng của người vừa hiểu ra một việc.\n\n"
        "Hắn lùi. Không ngã. Hắn đứng lại được, tay ôm sườn, và nhìn ta bằng con mắt khác hẳn.\n\n"
        "“Ngươi đánh được,” — hắn nói. — “Thật.”\n\n"
        "Rồi hắn làm một việc ta không ngờ: hắn lấy từ vạt áo ra một tấm lệnh, "
        "đặt xuống tảng đá giữa hai người, và lùi lại.\n\n"
        "“Cầm. Ta còn hai tấm, đủ dùng.” — Hắn nhìn ta lần cuối. — “Đêm nay ta "
        "đã giết một kẻ vì tấm lệnh này. Ta không muốn giết thêm.”\n\n"
        "Hắn quay đi về phía bắc. Ta đứng đó, tấm lệnh trên đá còn ấm hơi tay hắn."
    ),
    "hieu_ung": {
        "them_vat": [{"ten": "Thăng Tiên Lệnh", "so": 1}],
        "tu_vi": 90,
        "co_su_kien": ["ha_han_lap"],
    },
    "lua_chon": [
        {"chu": "Gọi hắn lại, nói một câu.", "den": "c2_d_thang_hao_huu"},
        {"chu": "Cầm lệnh, đi. Không nói gì.", "den": "c2_d_thang_tu_dich"},
    ],
}

THANG_HAO_HUU = {
    "id": "c2_d_thang_hao_huu",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "“Hàn Lập.”\n\n"
        "Hắn dừng, không quay lại.\n\n"
        "“Sổ tay của Mạc Đại Phu,” — ta nói. — “Ta đã đọc. Có mười bảy cái tên "
        "trong đó. Mười bốn gạch chéo. Ba còn trắng.”\n\n"
        "Lần này hắn quay lại.\n\n"
        "“Ngươi nói với ta việc này,” — hắn nói chậm — “trong khi ngươi đang cầm "
        "tấm lệnh của ta.”\n\n"
        "“Vì ngươi đưa nó cho ta trước.”\n\n"
        "Hắn im rất lâu. Sương trên vai hắn tan thành nước, chảy xuống tay áo.\n\n"
        "“Ba cái tên còn trắng,” — cuối cùng hắn nói. — “Ta sẽ nhớ. Và ta nợ ngươi "
        "một lần.”\n\n"
        "Hắn đi. Ta ngồi lại trên tảng đá tới khi trời sáng hẳn, và ta đọc lại "
        "mười bảy cái tên trong đầu, từ đầu tới cuối, như đọc một danh sách người sẽ chết."
    ),
    "hieu_ung": {
        "co_su_kien": ["hao_huu_han_lap", "da_noi_sach"],
        "tu_vi": 40,
    },
    "lua_chon": [{"chu": "Rời thung lũng.", "den": "__ket_thuc__"}],
}

THANG_TU_DICH = {
    "id": "c2_d_thang_tu_dich",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "Ta cầm tấm lệnh, cất vào vạt áo, rồi đi về phía nam. Không nói một câu.\n\n"
        "Sau lưng ta nghe tiếng hắn đứng dậy. Chậm. Hắn đau, và hắn không giấu việc mình đau.\n\n"
        "“Ngươi đi,” — hắn nói.\n\n"
        "Ta không dừng.\n\n"
        "“Ta sẽ nhớ mặt ngươi.” — Giọng hắn không cao, không the thé, chỉ đều như "
        "người đang ghi một con số vào sổ. — “Không phải để trả thù. Để ta biết, "
        "lần sau gặp, ai là người phải chết trước.”\n\n"
        "Ta xuống tới chân núi thì trời sáng. Trong túi ta có một tấm lệnh, và trên "
        "lưng ta có một cái tên vừa được ghi vào một cuốn sổ mà ta không được đọc."
    ),
    "hieu_ung": {"co_su_kien": ["tu_dich_han_lap"], "tu_vi": 40},
    "lua_chon": [{"chu": "Rời thung lũng.", "den": "__ket_thuc__"}],
}

THUA = {
    "id": "c2_d_thua",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "Ta ra đòn trước. Hắn đỡ.\n\n"
        "Đòn thứ hai ta đánh vào chỗ hắn vừa bị thương đêm qua, và ta thấy hắn "
        "nhíu mày — chỉ một cái nhíu, nhưng ta thấy.\n\n"
        "Rồi hắn thôi giữ sức.\n\n"
        "Ta không kịp thấy đòn thứ ba. Ta chỉ thấy trời nghiêng, đá dưới lưng ta "
        "lạnh, và tiếng kiếm ta rơi cách tay ta hai bước.\n\n"
        "Hắn đứng trên ta. Hắn thở dốc, và hắn cũng đang chảy máu — nhưng hắn đứng.\n\n"
        "“Ngươi đánh tốt hơn ta nghĩ,” — hắn nói. — “Nhưng ngươi đánh như kẻ "
        "không còn gì để mất. Kẻ ấy thường thua.”\n\n"
        "Hắn cúi xuống, bàn tay lần vào vạt áo ta, tìm tấm lệnh. Ta không giữ nổi."
    ),
    "lua_chon": [
        {"chu": "Nhìn thẳng vào mắt hắn.", "den": "c2_d_thua_hao_huu"},
        {"chu": "Nhắm mắt lại.", "den": "c2_d_thua_tu_dich"},
    ],
}

THUA_HAO_HUU = {
    "id": "c2_d_thua_hao_huu",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "Ta nhìn thẳng vào mắt hắn.\n\n"
        "Tay hắn dừng lại ở vạt áo ta. Hắn không lấy gì.\n\n"
        "Hắn đứng dậy, lùi một bước, rồi ngồi xuống tảng đá đối diện — ngồi hẳn "
        "xuống, như người đã quyết định không vội nữa.\n\n"
        "“Ngươi biết ta là ai không?” — hắn hỏi.\n\n"
        "“Biết.”\n\n"
        "“Vậy ngươi biết vì sao ta không lấy.” — Hắn nhìn hai thanh kiếm của ta "
        "trên đá. — “Ngươi tới đây với hai thanh kiếm và không có gì khác. Ta tới "
        "đây với một cái túi và ba tấm lệnh. Ngươi nghèo hơn ta, và ngươi vẫn đánh ta.”\n\n"
        "Hắn đứng dậy, phủi bụi, rồi đi về phía bắc.\n\n"
        "Trước khi khuất, hắn nói một câu mà ta nghe rõ từng chữ: “Đừng chết ở "
        "chỗ ta không tìm được.”"
    ),
    "hieu_ung": {"co_su_kien": ["hao_huu_han_lap"], "tu_vi": 30},
    "lua_chon": [{"chu": "Nằm tới sáng, rồi đi.", "den": "__ket_thuc__"}],
}

THUA_TU_DICH = {
    "id": "c2_d_thua_tu_dich",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "Ta nhắm mắt.\n\n"
        "Ta nghe hắn lục vạt áo ta — nhanh, gọn, không thô. Ta nghe tiếng vải "
        "sột soạt, tiếng túi ta bị mở, rồi tiếng hắn đứng dậy.\n\n"
        "Hắn lấy hết. Hai thanh kiếm, mấy viên linh thạch, cả mảnh phù ta còn giữ "
        "từ đêm trước.\n\n"
        "“Ngươi còn sống,” — hắn nói từ trên cao. — “Ta để ngươi sống, không phải "
        "vì thương. Vì một cái xác thì không ai nhớ, còn một kẻ thua thì nhớ suốt đời.”\n\n"
        "Bước chân hắn xa dần.\n\n"
        "Ta nằm trên đá tới khi nắng lên tới mặt. Rồi ta ngồi dậy, và ta phát hiện "
        "điều tệ nhất không phải là mất kiếm — mà là ta vẫn còn nhớ chính xác bàn "
        "tay hắn đã lấy thứ gì, theo thứ tự nào."
    ),
    "hieu_ung": {"co_su_kien": ["tu_dich_han_lap"], "tu_vi": 20},
    "lua_chon": [{"chu": "Đứng dậy. Đi bộ về nam.", "den": "__ket_thuc__"}],
}

BO_DI = {
    "id": "c2_d_bo_di",
    "hoi": "Thân",
    "boi_canh": BOI_CANH,
    "ke": (
        "Ta hạ kiếm xuống.\n\n"
        "Hắn không đổi mặt, nhưng ta thấy vai hắn hạ xuống một chút — cái hạ vai "
        "của người vừa bớt phải đề phòng.\n\n"
        "“Ngươi không đánh.”\n\n"
        "“Không đáng.” — Ta nói, và ta nghe giọng mình lạ. — “Ngươi đã giết một "
        "kẻ đêm qua vì tấm lệnh này. Nếu ta đánh ngươi, ta thành kẻ thứ hai. "
        "Ta không muốn vào danh sách ấy.”\n\n"
        "Hắn nhìn ta rất lâu.\n\n"
        "“Vậy thì ngươi sẽ phải tìm đường khác,” — hắn nói. — “Và đường khác thì dài hơn.”\n\n"
        "“Ta biết.”\n\n"
        "Hắn đi về phía bắc. Ta đi về phía nam, tay không, và trong túi ta không "
        "có gì mới. Nhưng ta biết chính xác mình đã không làm gì."
    ),
    "hieu_ung": {"tu_vi": 25, "co_su_kien": ["khong_danh_han_lap"]},
    "lua_chon": [{"chu": "Rời thung lũng.", "den": "__ket_thuc__"}],
}

MOI = [DOI_DAU, THANG, THANG_HAO_HUU, THANG_TU_DICH, THUA, THUA_HAO_HUU,
       THUA_TU_DICH, BO_DI]


def sua(duong):
    d = json.loads(io.open(duong, encoding="utf-8").read())
    co = {x["id"]: x for x in d["doan"]}

    a = co["c2_d14a"]["lua_chon"][0]
    a.setdefault("hieu_ung", {})["co_su_kien"] = ["da_cuu_him"]

    if "c2_d16a" in co:
        for lc in co["c2_d16a"]["lua_chon"]:
            lc.setdefault("hieu_ung", {})["co_su_kien"] = ["da_noi_sach"]

    for lc in co["c2_d27b"]["lua_chon"]:
        if lc.get("den") == "c2_d27c_0":
            lc["chu"] = "Quay lại tìm hắn"

    co["c2_d27c_thang"]["lua_chon"][0]["den"] = "c2_d_doi_dau"

    for x in MOI:
        if x["id"] not in co:
            d["doan"].append(x)
        else:
            i = next(k for k, v in enumerate(d["doan"]) if v["id"] == x["id"])
            d["doan"][i] = x

    io.open(duong, "w", encoding="utf-8").write(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    )
    return len(d["doan"])


if __name__ == "__main__":
    for b in BAN:
        print(b.split("project/")[1], "→", sua(b), "đoạn")
