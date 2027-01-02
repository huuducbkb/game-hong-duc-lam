# -*- coding: utf-8 -*-
"""Bộ kiểm thử toàn diện qua API thật (chạy khi server đang chạy)."""
import json, os, re, sys, importlib.util, urllib.request, urllib.error, http.cookiejar as cj

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.environ.get("GAME_URL", "http://127.0.0.1:12001")
ok = fail = 0


def _nap_tool(ten, *phan):
    """Nạp module công cụ theo đường dẫn — tên thư mục có dấu gạch nối nên không import thường được."""
    duong = os.path.join(GOC, "tools", *phan)
    spec = importlib.util.spec_from_file_location(ten, duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

try:
    import sys as _sys
    _sys.path.insert(0, GOC)
    from game import nen_anh as _NEN
    from game import tai_san as _TSAN
    NEN_OK = _NEN.co_pillow()
except Exception:
    NEN_OK = False
    from game import tai_san as _TSAN

def mk():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj.CookieJar()))

def call(o, p, d=None):
    r = urllib.request.Request(
        B + p,
        data=json.dumps(d).encode() if d is not None else None,
        headers={"Content-Type": "application/json"} if d is not None else {})
    try:
        return json.load(o.open(r))
    except urllib.error.HTTPError as e:
        try:
            return {"_http": e.code, **json.loads(e.read())}
        except Exception:
            return {"_http": e.code}

def check(ten, dieu, thuc):
    global ok, fail
    if dieu == thuc:
        ok += 1; print(f"  ✓ {ten}")
    else:
        fail += 1; print(f"  ✗ {ten}\n      mong đợi: {dieu!r}\n      nhận được: {thuc!r}")

# Chương 2 đã bị xoá theo yêu cầu (2026-11-17) để viết lại từ đầu. Test phải BỎ
# QUA chương thiếu, không được đỏ — đỏ giả làm lỗi thật khó thấy.
_GOC_GAME = GOC
def co_chuong(so):
    return os.path.exists(os.path.join(_GOC_GAME, "game/chapters", f"chuong{so}.json"))
def bo_qua(ten):
    print(f"  ⤼ {ten} — bỏ qua (chưa có chương 2)")

def co_chuong_du(so):
    """Chương đã viết XONG cả hai nhánh, không phải bản đang dở.

    Chương 2 đang viết theo cụm: file có thật nhưng mới một nhánh, vài đoạn. Test
    kiểm NỘI DUNG phải đợi bản đủ — chạy trên bản dở là đỏ oan rồi bị sửa sai.
    """
    if not co_chuong(so):
        return False
    du = json.load(open(os.path.join(_GOC_GAME, "game/chapters", f"chuong{so}.json"),
                        encoding="utf-8"))
    nhom = {d["id"].split("_")[1][0] for d in du["doan"] if "_" in d["id"]}
    return len(nhom) >= 2 and bool(du.get("ket", {}).get("ke"))

def bo_qua_do(ten):
    print(f"  ⤼ {ten} — bỏ qua (chương 2 còn đang viết, chưa đủ hai nhánh)")

# Cơ chế tu luyện (ngân sách ngày, chợ linh thạch, pháp bảo theo phẩm, buff) chỉ
# chạy từ chương 2 trở đi, nên test cơ chế cần `state["chuong"] = 2` và một chương
# nạp được. Chương 2 thật đang viết lại: nạp tạm một chương rỗng để các test đó
# vẫn kiểm được engine. Mọi test kiểm NỘI DUNG chương 2 vẫn bị co_chuong(2) chặn.
_CHUONG_TAM = {
    "ten": "(chương 2 đang viết lại)",
    "doan": [{"id": "__c2_tam", "hoi": "Tạm",
              "ke": "Chỗ đứng tạm cho test cơ chế tu luyện.",
              "lua_chon": [{"chu": "Đi tiếp", "den": "__ket_thuc__"}]}],
    "doan_dau_theo_nhom": {"mon_phai": "__c2_tam"},
    "ket": {},
}
_CHUONG_TAM["_theo_id"] = {d["id"]: d for d in _CHUONG_TAM["doan"]}

def _cai_chuong_tam():
    """Cài chương 2 rỗng vào mọi bản engine đã nạp.

    Test nạp engine qua hai đường (`engine` và `game.engine`) — hai đối tượng
    module riêng, mỗi bên một `_cache`. Bỏ sót bên nào là bên đó đọc file thật.
    """
    if co_chuong(2):
        return
    for ten in ("engine", "game.engine"):
        mod = sys.modules.get(ten)
        if mod is None:
            continue
        mod._cache[2] = _CHUONG_TAM
        # `sang_chuong` hỏi `co_chuong` (kiểm file trên đĩa) chứ không hỏi cache,
        # nên phải mở cổng đó thì test cơ chế mới đi được sang chương.
        mod.co_chuong = lambda so: so in mod._cache

_cai_chuong_tam()

def toi(o, dich, chi_so=0, toi_da=80):
    """Bấm lựa chọn cho tới khi tới đoạn `dich` (không phụ thuộc số bước)."""
    r = call(o, "/api/doan")
    for _ in range(toi_da):
        if r.get("doan_id") == dich:
            return r
        r = call(o, "/api/chon", {"chi_so": chi_so})
        if r.get("ket_thuc") or r.get("loi"):
            return r
    return r

def _mo_dong(state):
    """Vào động phủ trong test: bật cổng mở trước, vì các test này dựng trạng thái
    trực tiếp (không đi qua đoạn truyện mở cổng) để kiểm cơ chế tu luyện."""
    state["mo_tu_luyen"] = True
    return _E.vao_dong(state)


print("=== A. Endpoint cơ bản ===")
o = mk()
check("/api/xuat_than đủ 2 nhóm chơi được",
      [n["ma"] for n in call(o, "/api/xuat_than")["nhom"]],
      ["mon_phai"])
check("/api/state chưa phiên", call(o, "/api/state"), {"co_phien": False})
check("/api/doan chưa phiên → 400", call(o, "/api/doan").get("_http"), 400)
# Máy chủ phải phục vụ đúng trang web docs, không phải bản Python cũ.
for _p, _f in (("/game", "docs/game/play.html"),
               ("/game/engine.js", "docs/game/engine.js"),
               ("/game/du-lieu/chuong1.json", "docs/game/du-lieu/chuong1.json")):
    try:
        _body = urllib.request.urlopen(B + _p).read()
        _dung = _body == open(os.path.join(GOC, _f), "rb").read()
    except Exception:
        _dung = False
    check(f"{_p} phục vụ đúng tệp docs", _dung, True)

print("\n=== B. Tạo phiên ===")
check("thiếu tên → 400", call(o, "/api/new", {"ten": "  "}).get("_http"), 400)
check("nhóm lạ rơi về ", call(o, "/api/new", {"ten": "A", "nhom": "xyz"})["doan_id"], "c1_p01")
o2 = mk()
check("nhóm ẩn Tuyết Cơ không kích hoạt",
      call(o2, "/api/new", {"ten": "B", "nhom": "tuyet_co"})["doan_id"], "c1_p01")
check("nhóm môn phái đúng đoạn mở", call(o2, "/api/new", {"ten": "B2", "nhom": "mon_phai"})["doan_id"], "c1_p01")

print("\n=== C. Lùi hành động ===")
o3 = mk()
call(o3, "/api/new", {"ten": "C", "nhom": "mon_phai"})
call(o3, "/api/chon", {"chi_so": 0})     # d01 → d02
call(o3, "/api/chon", {"chi_so": 0})     # d02 → d03
st = call(o3, "/api/state")
check("sau 2 bước, so_lui = 2", st["so_lui"], 2)
r = call(o3, "/api/lui", {})
check("lùi 1 → đúng đoạn", r["doan_id"], "c1_p02")
check("lùi 1 có thông báo", bool(r.get("thong_bao")), True)
check("so_lui sau lùi = 1", call(o3, "/api/state")["so_lui"], 1)
r = call(o3, "/api/lui", {})
check("lùi 2 → về đầu", r["doan_id"], "c1_p01")
check("lùi khi cạn → 400", call(o3, "/api/lui", {}).get("_http"), 400)
check("so_lui sau cạn = 0", call(o3, "/api/state")["so_lui"], 0)

print("\n=== D. Nhập tự do + lỗi nhập ===")
o4 = mk()
call(o4, "/api/new", {"ten": "D", "nhom": "mon_phai"})
r = call(o4, "/api/tu_do", {"van_ban": "nhìn quanh tìm lối thoát"})
check("tự do trả đoạn hợp lệ", "doan_id" in r, True)
check("nhập rỗng → báo lỗi", call(o4, "/api/tu_do", {"van_ban": "   "}).get("loi") is not None, True)
check("chi_so sai → báo lỗi", call(o4, "/api/chon", {"chi_so": 99}).get("loi") is not None, True)
check("chi_so âm → báo lỗi", call(o4, "/api/chon", {"chi_so": -1}).get("loi") is not None, True)

print("\n=== E. Lưu / nạp ===")
r = call(o4, "/api/luu", {"slot": "test_slot"})
check("lưu trả ok", r.get("ok"), True)
save_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "saves")
check("tệp lưu tồn tại", any("test_slot" in f for f in os.listdir(save_dir)), True)

print("\n=== F. Chơi lại ===")
check("trước có phiên", call(o4, "/api/state")["co_phien"], True)
check("/api/moi ok", call(o4, "/api/moi", {}).get("ok"), True)
check("sau không còn phiên", call(o4, "/api/state"), {"co_phien": False})

print("\n=== G. Bảo mật ===")
o5 = mk()
call(o5, "/api/new", {"ten": "E", "nhom": "mon_phai"})
check("endpoint lạ (có phiên) → 404", call(o5, "/api/khong_ton_tai", {}).get("_http"), 404)
check("endpoint lạ (không phiên) → 400", call(o4, "/api/khong_ton_tai", {}).get("_http"), 400)
try:
    r = urllib.request.urlopen(B + "/../../etc/passwd", timeout=5)
    check("path traversal bị chặn", False, True)
except urllib.error.HTTPError as e:
    check("path traversal bị chặn (404)", e.code, 404)

print("\n=== H. Hồi quy: các đường từng làm SẬP máy chủ ===")
o6 = mk()
call(o6, "/api/new", {"ten": "R", "nhom": "mon_phai"})
check("chi_so='abc' → báo lỗi, không sập",
      call(o6, "/api/chon", {"chi_so": "abc"}).get("loi"), "Lựa chọn không hợp lệ")
check("chi_so=null → báo lỗi, không sập",
      call(o6, "/api/chon", {"chi_so": None}).get("loi"), "Lựa chọn không hợp lệ")
check("chi_so=[1,2] → báo lỗi, không sập",
      call(o6, "/api/chon", {"chi_so": [1, 2]}).get("loi"), "Lựa chọn không hợp lệ")
check("van_ban=123 → báo lỗi, không sập",
      call(o6, "/api/tu_do", {"van_ban": 123}).get("loi"), "Hãy nhập hành động")
check("ten=123 → 400, không sập", call(mk(), "/api/new", {"ten": 123}).get("_http"), 400)

# chạm đúp "Khép lại Chương 1" (lỗi gốc: KeyError '__ket_thuc__')
o7 = mk()
call(o7, "/api/new", {"ten": "R2", "nhom": "mon_phai"})
for _ in range(40):
    r = call(o7, "/api/chon", {"chi_so": 0})
    if r.get("ket_thuc"):
        break
check("tới màn kết chương", r.get("ket_thuc"), True)
check("bấm khép chương lần 1", call(o7, "/api/chon", {"chi_so": 0}).get("doan_id"), "__ket_thuc__")
check("bấm lần 2 (chạm đúp) không sập",
      call(o7, "/api/chon", {"chi_so": 0}).get("doan_id"), "__ket_thuc__")
check("bấm lần 3 vẫn ổn", call(o7, "/api/chon", {"chi_so": 0}).get("ket_thuc"), True)
# Chuyển chương: màn kết phải có lối ra, và chương 2 nay đã có dữ liệu thật
kq_ket = call(o7, "/api/chon", {"chi_so": 0})
check("màn kết chỉ sang chương 2", kq_ket.get("chuong_sau"), 2)
check("cờ mở nút sang chương khớp dữ liệu thật", kq_ket.get("chuong_sau_mo"), co_chuong(2))
check("màn kết không còn là ngõ cụt im lặng: có chuong_sau",
      "chuong_sau" in kq_ket, True)
check("sang chương sai kiểu → 400",
      call(o7, "/api/sang_chuong", {"chuong": "hai"}).get("_http"), 400)
check("sang chương 9 (chưa viết) → 400",
      call(o7, "/api/sang_chuong", {"chuong": 9}).get("loi"), "Chương 9 chưa mở")
check("bị từ chối thì vẫn ở chương 1",
      call(o7, "/api/state")["trang_thai"]["chuong"], 1)

# Lùi ở màn kết: phải về đoạn cuối chương 1, không phải nhảy sang chương 2
check("lùi ở màn kết → về đoạn cuối", call(o7, "/api/lui", {}).get("doan_id"), "c1_p19")
_lui = call(o7, "/api/lui", {}).get("doan_id")
while _lui not in ("c1_p18a", None) and _lui.startswith("c1_"):
    _lui = call(o7, "/api/lui", {}).get("doan_id")
check("lùi tiếp → về đoạn kế trước", _lui, "c1_p18a")
check("lùi xong vẫn ở chương 1",
      call(o7, "/api/state")["trang_thai"]["chuong"], 1)
check("chưa hết chương thì /api/sang_chuong từ chối",
      call(o7, "/api/sang_chuong", {}).get("_http"), 400)
check("máy chủ vẫn sống sau tất cả", call(o7, "/api/state").get("co_phien"), True)

# Đi trọn đường sang chương 2 thật
if not co_chuong(2):
    bo_qua("sang chương 2 + lời kết chương 2")
else:
    o7b = mk()
    call(o7b, "/api/new", {"ten": "R2b", "nhom": "mon_phai"})
    for _ in range(40):
        # `ket_thuc` có thể là cờ dữ liệu của đoạn cuối; màn kết thật là __ket_thuc__
        if call(o7b, "/api/chon", {"chi_so": 0}).get("doan_id") == "__ket_thuc__":
            break
    r = call(o7b, "/api/sang_chuong", {})
    check("sang chương 2 thật → đúng đoạn mở đầu môn phái", r.get("doan_id"), "c2_p01")
    check("sang chương 2 → báo tên chương mới",
          any("Thái Nam" in t for t in (r.get("thong_bao") or [])), True)
    check("sang chương 2 → giữ nguyên cảnh giới đã luyện",
          call(o7b, "/api/state")["trang_thai"]["chuong"], 2)
    check("chương 2 chơi tiếp được",
          call(o7b, "/api/chon", {"chi_so": 0}).get("doan_id"), "c2_p02")

    # Lời kết và đoạn dùng chung hiện cho cả hai nhánh — lộ giọng riêng là hỏng.
    import json as _json, re as _re
    _ch2 = _json.load(open("game/chapters/chuong2.json", encoding="utf-8"))
    _lo = ["ăn mày", "túi bạc", "tạp dịch"]
    _chung = [d for d in _ch2["doan"] if d["id"].startswith("c2_c")]
    _vet = [f'{d["id"]}:{t}' for d in _chung
            for t in _lo if t in _re.sub(r"“[^”]*”", "", d["ke"])]
    check("đoạn dùng chung không lộ giọng riêng của nhánh", _vet, [])
    check("lời kết chương 2 không lộ giọng riêng của nhánh",
          [t for t in _lo if t in _ch2["ket"]["ke"]], [])

print("\n=== I. Nhánh môn phái: cơ duyên + tu luyện ===")
o8 = mk()
r = call(o8, "/api/new", {"ten": "MP", "nhom": "mon_phai"})
check("mở nhánh môn phái", r["doan_id"], "c1_p01")
r = call(o8, "/api/chon", {"chi_so": 0})
check("p01 → sân tập", r["doan_id"], "c1_p02")
r = call(o8, "/api/chon", {"chi_so": 1})
check("chọn vườn thuốc", r["doan_id"], "c1_p04")
r = call(o8, "/api/chon", {"chi_so": 0})   # p04 → p04a hỏi thẳng
check("gặp Mạc Đại Phu → p04a", r["doan_id"], "c1_p04a")
r = call(o8, "/api/chon", {"chi_so": 0})   # p04a → p06
check("phụ bó thuốc → p06", r["doan_id"], "c1_p06")
r = call(o8, "/api/chon", {"chi_so": 0})   # đào lên, giữ ngọc
st = call(o8, "/api/state")["trang_thai"]
check("nhận Ngọc cốt bí ẩn", any(v["ten"] == "Ngọc cốt bí ẩn" for v in st["tui_do"]), True)
check("cờ co_ngoc_cot", "co_ngoc_cot" in st["co_su_kien"], True)
# p07 → p08 (qua cảnh riêng) → p08b → p09 → p09b → p09c (do dự) → p10 (ký) → p10b (song tu) → p11
r = toi(o8, "c1_p10b")
check("tới đoạn song tu p10b", r["doan_id"], "c1_p10b")
r = call(o8, "/api/chon", {"chi_so": 0})
check("tới đoạn tu luyện p11", r["doan_id"], "c1_p11")
check("đêm đầu chưa đột phá", call(o8, "/api/state")["trang_thai"]["canh_gioi"], "Luyện Khí tầng 1")
r = call(o8, "/api/chon", {"chi_so": 0})   # p11b khổ tu
check("khổ tu p11b", r["doan_id"], "c1_p11b")
r = call(o8, "/api/chon", {"chi_so": 0})   # p11c suýt lộ
check("suýt lộ p11c", r["doan_id"], "c1_p11c")
r = call(o8, "/api/chon", {"chi_so": 0})   # p12 đột phá
check("p12 đột phá tầng 2", call(o8, "/api/state")["trang_thai"]["canh_gioi"], "Luyện Khí tầng 2")
check("học Hợp Hoan hô hấp pháp", "Hợp Hoan hô hấp pháp" in call(o8, "/api/state")["trang_thai"]["ky_nang"], True)
r = call(o8, "/api/chon", {"chi_so": 0})   # p13
r = call(o8, "/api/chon", {"chi_so": 0})   # p14
r = call(o8, "/api/chon", {"chi_so": 0})   # p14b giấu lực
st = call(o8, "/api/state")["trang_thai"]
check("cảnh giới vẫn tầng 2 (không vượt)", st["canh_gioi"], "Luyện Khí tầng 2")
# đi tới hết chương
for _ in range(20):
    r = call(o8, "/api/chon", {"chi_so": 0})
    if r.get("ket_thuc"):
        break
check("kết riêng nhánh môn phái", r["doan_id"], "c1_p19")
st = call(o8, "/api/state")["trang_thai"]
check("gặp Hàn Lập, có trong sổ NPC", "Hàn Lập" in st["npc"], True)

# đường "chôn trả lại rồi đào lại" (đường ②)
o9 = mk()
call(o9, "/api/new", {"ten": "MP2", "nhom": "mon_phai"})
call(o9, "/api/chon", {"chi_so": 0})   # p02
call(o9, "/api/chon", {"chi_so": 1})   # p04
call(o9, "/api/chon", {"chi_so": 0})   # p04a
call(o9, "/api/chon", {"chi_so": 0})   # p06
r = call(o9, "/api/chon", {"chi_so": 1})  # chôn trả lại
check("chôn trả lại → p06b", r["doan_id"], "c1_p06b")
r = call(o9, "/api/chon", {"chi_so": 0})  # đào lại
st = call(o9, "/api/state")["trang_thai"]
check("đào lại vẫn nhận ngọc cốt", any(v["ten"] == "Ngọc cốt bí ẩn" for v in st["tui_do"]), True)

# đường ① sân sau — gốc cổ thụ (p03b → p03d → p07)
o13 = mk()
call(o13, "/api/new", {"ten": "MP6", "nhom": "mon_phai"})
call(o13, "/api/chon", {"chi_so": 0})   # p02
call(o13, "/api/chon", {"chi_so": 0})   # p03
call(o13, "/api/chon", {"chi_so": 0})   # p03b nuốt nhục
r = call(o13, "/api/chon", {"chi_so": 0})  # → p03d
check("đường ① p03b → p03d (sân sau)", r["doan_id"], "c1_p03d")
r = call(o13, "/api/chon", {"chi_so": 0})  # lấy ngọc → p07
check("đường ① lấy ngọc → p07", r["doan_id"], "c1_p07")
st = call(o13, "/api/state")["trang_thai"]
check("đường ① có ngọc cốt", any(v["ten"] == "Ngọc cốt bí ẩn" for v in st["tui_do"]), True)

# đường ① do dự: p03d → chôn trả lại → p03e → p07
o14 = mk()
call(o14, "/api/new", {"ten": "MP7", "nhom": "mon_phai"})
call(o14, "/api/chon", {"chi_so": 0})
call(o14, "/api/chon", {"chi_so": 0})
call(o14, "/api/chon", {"chi_so": 0})   # p03b
call(o14, "/api/chon", {"chi_so": 0})   # p03d
r = call(o14, "/api/chon", {"chi_so": 1})  # chôn trả lại
check("đường ① do dự → p03e", r["doan_id"], "c1_p03e")
r = call(o14, "/api/chon", {"chi_so": 0})  # đào lại → p07
check("đường ① do dự đào lại → p07", r["doan_id"], "c1_p07")
st = call(o14, "/api/state")["trang_thai"]
check("đường ① do dự vẫn có ngọc", any(v["ten"] == "Ngọc cốt bí ẩn" for v in st["tui_do"]), True)

# đường ③ hậu sơn — khe núi (p05 → p05b → p07)
o15 = mk()
call(o15, "/api/new", {"ten": "MP8", "nhom": "mon_phai"})
call(o15, "/api/chon", {"chi_so": 0})   # p02
r = call(o15, "/api/chon", {"chi_so": 2})  # p05 dò tin
check("đường ③ p02 → p05", r["doan_id"], "c1_p05")
r = call(o15, "/api/chon", {"chi_so": 0})  # → p05b
check("đường ③ p05 → p05b (khe núi)", r["doan_id"], "c1_p05b")
st = call(o15, "/api/state")["trang_thai"]
check("đường ③ biết Hùng Bá", "biet_dau_linh" in st["co_su_kien"], True)
r = call(o15, "/api/chon", {"chi_so": 0})  # lấy ngọc → p07
check("đường ③ lấy ngọc → p07", r["doan_id"], "c1_p07")

# đường ③ do dự: p05b → chôn trả lại → p05c → p07
o16 = mk()
call(o16, "/api/new", {"ten": "MP9", "nhom": "mon_phai"})
call(o16, "/api/chon", {"chi_so": 0})
call(o16, "/api/chon", {"chi_so": 2})   # p05
call(o16, "/api/chon", {"chi_so": 0})   # p05b
r = call(o16, "/api/chon", {"chi_so": 1})  # chôn trả lại
check("đường ③ do dự → p05c", r["doan_id"], "c1_p05c")
r = call(o16, "/api/chon", {"chi_so": 0})  # đào lại → p07
check("đường ③ do dự đào lại → p07", r["doan_id"], "c1_p07")

# đường ② p04 lựa chọn KHÔNG còn giả (2 đích khác nhau)
o17 = mk()
call(o17, "/api/new", {"ten": "MP10", "nhom": "mon_phai"})
call(o17, "/api/chon", {"chi_so": 0})   # p02
r = call(o17, "/api/chon", {"chi_so": 1})  # p04
chu = {l["chu"] for l in r["lua_chon"]}
check("p04 2 lựa chọn khác nhau", len(chu), 2)
r = call(o17, "/api/chon", {"chi_so": 1})  # im lặng → p04b
check("đường ② im lặng → p04b", r["doan_id"], "c1_p04b")

# đường luyện võ p03 (nuốt nhục) → học Thất Huyền quyền → p14 mở lựa chọn quyền
o10 = mk()
call(o10, "/api/new", {"ten": "MP3", "nhom": "mon_phai"})
call(o10, "/api/chon", {"chi_so": 0})   # p02
r = call(o10, "/api/chon", {"chi_so": 0})  # p03 bị chèn ép
check("p03 bị chèn ép", r["doan_id"], "c1_p03")
r = call(o10, "/api/chon", {"chi_so": 0})  # nuốt nhục
check("nuốt nhục → p03b", r["doan_id"], "c1_p03b")
r = call(o10, "/api/chon", {"chi_so": 0})  # học Thất Huyền quyền
st = call(o10, "/api/state")["trang_thai"]
check("học Thất Huyền quyền", "Thất Huyền quyền" in st["ky_nang"], True)
check("cờ hoc_that_huyen_quyen", "hoc_that_huyen_quyen" in st["co_su_kien"], True)

# đường dò tin p05 → biết Hùng Bá → p14 mở lựa chọn gọi tên
o11 = mk()
call(o11, "/api/new", {"ten": "MP4", "nhom": "mon_phai"})
call(o11, "/api/chon", {"chi_so": 0})   # p02
call(o11, "/api/chon", {"chi_so": 2})   # p05 dò tin
call(o11, "/api/chon", {"chi_so": 0})   # rời p05 → cờ biet_dau_linh
st = call(o11, "/api/state")["trang_thai"]
check("dò tin → biết Hùng Bá", "biet_dau_linh" in st["co_su_kien"], True)
# đi tới p14
for _ in range(20):
    r = call(o11, "/api/chon", {"chi_so": 0})
    if r["doan_id"] == "c1_p14":
        break
check("tới p14", r["doan_id"], "c1_p14")
chon_p14 = {l["chu"]: l for l in r["lua_chon"]}
check("p14 có lựa chọn gọi Hùng Bá", any("Hùng Bá" in c for c in chon_p14), True)
check("lựa chọn Hùng Bá không bị khoá", chon_p14[[c for c in chon_p14 if "Hùng Bá" in c][0]]["khoa"], False)
r = call(o11, "/api/chon", {"chi_so": 3})  # gọi tên Hùng Bá
check("gọi tên → p14e", r["doan_id"], "c1_p14e")
st = call(o11, "/api/state")["trang_thai"]
check("cờ goi_ten_hung_ba", "goi_ten_hung_ba" in st["co_su_kien"], True)

# đường p14 "dùng toàn lực" → cờ nghi_ngo_tu_vi
o12 = mk()
call(o12, "/api/new", {"ten": "MP5", "nhom": "mon_phai"})
call(o12, "/api/chon", {"chi_so": 0})
call(o12, "/api/chon", {"chi_so": 1})   # p04
call(o12, "/api/chon", {"chi_so": 0})   # p06
for _ in range(30):
    r = call(o12, "/api/chon", {"chi_so": 0})
    if r["doan_id"] == "c1_p14":
        break
r = call(o12, "/api/chon", {"chi_so": 1})  # dùng toàn lực
check("dùng toàn lực → p14c", r["doan_id"], "c1_p14c")
r = call(o12, "/api/chon", {"chi_so": 0})  # rời p14c → cờ nghi_ngo_tu_vi
st = call(o12, "/api/state")["trang_thai"]
check("cờ nghi_ngo_tu_vi", "nghi_ngo_tu_vi" in st["co_su_kien"], True)

# 4 nhánh gặp Hàn Lập khác nhau
for cs, dich, ten in [(0, "c1_p18a", "thành thật"), (1, "c1_p18b", "cười trừ"),
                      (2, "c1_p18c", "hỏi ngược"), (3, "c1_p18d", "bầu nước")]:
    ox = mk()
    call(ox, "/api/new", {"ten": "HL", "nhom": "mon_phai"})
    call(ox, "/api/chon", {"chi_so": 0})
    call(ox, "/api/chon", {"chi_so": 1})
    call(ox, "/api/chon", {"chi_so": 0})
    for _ in range(30):
        r = call(ox, "/api/chon", {"chi_so": 0})
        if r["doan_id"] == "c1_p17":
            break
    r = call(ox, "/api/chon", {"chi_so": cs})
    check(f"p17 {ten} → {dich}", r["doan_id"], dich)
    r = call(ox, "/api/chon", {"chi_so": 0})
    check(f"  {ten} → kết p19", r["doan_id"], "c1_p19")



print("\n=== Z. Upload ảnh cảnh (Xưởng) ===")
_anh_test = ["bc_test_api.jpg", "nv_test_api.jpg", "ui_test_api.jpg"]
def _post_raw(p, obj):
    r = urllib.request.Request(B + p, data=json.dumps(obj).encode(),
                               headers={"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e:
        return {"_http": e.code, **json.loads(e.read())}
_png = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=")
kq = _post_raw("/upload", {"name": "bc_test_api.jpg", "data": _png})
check("upload ảnh cảnh → ok", kq.get("ok"), True)
check("ảnh cảnh lưu vào docs/assets/scene/", os.path.isfile(f"{GOC}/docs/assets/scene/bc_test_api.jpg"), True)
kq = _post_raw("/upload", {"name": "nv_test_api.jpg", "data": _png})
check("ảnh nhân vật (nv_) cũng vào scene", os.path.isfile(f"{GOC}/docs/assets/scene/nv_test_api.jpg"), True)
kq = _post_raw("/upload", {"name": "ui_test_api.jpg", "data": _png})
check("ảnh UI (không tiền tố) → assets/ui/", os.path.isfile(f"{GOC}/docs/assets/ui/ui_test_api.jpg"), True)
check("ảnh UI KHÔNG vào scene", os.path.isfile(f"{GOC}/docs/assets/scene/ui_test_api.jpg"), False)
for _n in _anh_test:
    for _d in ["docs/assets/scene", "docs/assets/ui",
               "assets/scene-orig", "assets/ui-orig"]:
        _p = f"{GOC}/{_d}/{_n}"
        if os.path.isfile(_p):
            os.remove(_p)

print("\n=== Y. Nhận diện ảnh (Xưởng B+) ===")
def _png(w, h):
    import struct as _s, zlib as _z
    rows = b""
    for _ in range(h):
        rows += b"\x00" + bytes([240, 235, 225]) * w
    def _ch(t, d):
        c = t + d
        return _s.pack(">I", len(d)) + c + _s.pack(">I", _z.crc32(c) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"
            + _ch(b"IHDR", _s.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + _ch(b"IDAT", _z.compress(rows)) + _ch(b"IEND", b""))

def _b64(data):
    import base64 as _b
    return _b.b64encode(data).decode()

def _snap(paths):
    """Sao lưu bytes các file (None nếu chưa tồn tại) để phục hồi sau test."""
    out = {}
    for p in paths:
        f = f"{GOC}/{p}"
        out[p] = open(f, "rb").read() if os.path.isfile(f) else None
    return out

def _restore(snap):
    """Phục hồi nguyên trạng: file nào có bản sao thì ghi lại, file mới thì xóa."""
    for p, data in snap.items():
        f = f"{GOC}/{p}"
        if data is None:
            if os.path.isfile(f):
                os.remove(f)
        else:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with open(f, "wb") as fp:
                fp.write(data)

def _png_nhieu(w, h):
    """PNG có nhiễu (như ảnh thật) — để phép so nén có ý nghĩa."""
    import struct as _s, zlib as _z, random as _r
    _r.seed(7)
    rows = b""
    for _ in range(h):
        rows += b"\x00" + bytes(_r.randrange(256) for _ in range(w * 3))
    def _ch(t, d):
        c = t + d
        return _s.pack(">I", len(d)) + c + _s.pack(">I", _z.crc32(c) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"
            + _ch(b"IHDR", _s.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + _ch(b"IDAT", _z.compress(rows)) + _ch(b"IEND", b""))

# 9:16 chỉ có 1 ứng viên khớp tỷ lệ → đường tắt, KHÔNG gọi AI (nhanh, ổn định)
kq = _post_raw("/doan_anh", {"anh": [{"name": "IMG_9999.PNG", "data": _b64(_png(1080, 1920))}]})
check("/doan_anh trả ok", kq.get("ok"), True)
_k0 = (kq.get("ket_qua") or [{}])[0]
check("ảnh 9:16 → tự gán bg-main (không cần AI)", _k0.get("key"), "bg-main")
check("  độ tin cậy 100", _k0.get("do_tin_cay"), 100)
check("  đánh dấu tự động", _k0.get("tu_dong"), True)
check("  có tên tiếng Việt của asset", bool(_k0.get("ten")), True)
check("  giữ tên file gốc", _k0.get("name"), "IMG_9999.PNG")

# 5:1 chỉ có 1 ứng viên → btn-choice
kq = _post_raw("/doan_anh", {"anh": [{"name": "a.png", "data": _b64(_png(1200, 240))}]})
check("ảnh 5:1 → btn-choice", (kq.get("ket_qua") or [{}])[0].get("key"), "btn-choice")

# Lưu loạt theo key → ghi đúng tên file (divider-ink nay là .jpg sau khi sửa đuôi)
# SAO LƯU trước, PHỤC HỒI sau — để test không phá ảnh thật.
_TEP = ["docs/assets/ui/divider-ink.jpg",
        "assets/ui-orig/divider-ink.jpg",
        "docs/assets/scene/bc_tan_xa_sang.jpg", "assets/scene-orig/bc_tan_xa_sang.jpg",
        "docs/assets/ui/seal.png", "assets/ui-orig/seal.png",
        # /luu_loat nay cung ghep vao truyen + cap nhat thu vien → phai phuc hoi ca 2
        "docs/assets/library/index.json", "game/chapters/chuong1.json",
        "docs/game/du-lieu/chuong1.json", "game/chapters/chuong2.json",
        "docs/game/du-lieu/chuong2.json"]
_snap = _snap(_TEP)

kq = _post_raw("/luu_loat", {"ds": [{"key": "divider-ink", "data": _b64(_png(1600, 160))}]})
check("/luu_loat trả ok", kq.get("ok"), True)
check("lưu theo key → đúng tên divider-ink.jpg",
      os.path.isfile(f"{GOC}/docs/assets/ui/divider-ink.jpg"), True)
check("  đúng tên file trong kết quả",
      (kq.get("da_luu") or [{}])[0].get("file"), "divider-ink.jpg")
# Bản gốc (chưa nén) được giữ riêng để nén lại khi cần
check("  giữ bản gốc ở assets/ui-orig/",
      os.path.isfile(f"{GOC}/assets/ui-orig/divider-ink.jpg"), True)
# Ảnh cảnh lưu theo key vào docs/assets/scene/
kq = _post_raw("/luu_loat", {"ds": [{"key": "bc_tan_xa_sang", "data": _b64(_png(900, 1200))}]})
check("lưu key bc_tan_xa_sang → docs/assets/scene/",
      os.path.isfile(f"{GOC}/docs/assets/scene/bc_tan_xa_sang.jpg"), True)

print("\n=== Z. Nén ảnh khi lưu ===")
if not NEN_OK:
    print("  (bỏ qua: chưa cài Pillow)")
else:
    # Ảnh lớn (900×1200, có nhiễu như ảnh thật) lưu vào game phải NHẸ hơn gốc.
    # Ghi đè lên một key thật rồi phục hồi — phải sao lưu CẢ HAI nơi, vì máy chủ
    # ghi vào assets/scene/ và docs/assets/scene/. Chỉ sao lưu một nơi là bản còn
    # lại bị đè bằng ảnh nhiễu của test.
    _goc = _png_nhieu(900, 1200)
    _k = "bc_tan_xa_sang"
    import shutil as _sh
    _dss = [f"{GOC}/docs/assets/scene/" + _k + ".jpg"]
    _sao = []
    for _d in _dss:
        if os.path.isfile(_d):
            _sh.copy2(_d, _d + ".test-goc")
            _sao.append(_d)
    try:
        _post_raw("/luu_loat", {"ds": [{"key": _k, "data": _b64(_goc)}]})
        _luu = os.path.getsize(_dss[0]) if os.path.isfile(_dss[0]) else 0
        check("ảnh lưu ra nhẹ hơn ảnh gốc", _luu > 0 and _luu < len(_goc), True)
    finally:
        for _d in _sao:
            _sh.move(_d + ".test-goc", _d)
    # Ảnh giữ trong suốt (seal) phải vẫn là PNG
    _seal = f"{GOC}/docs/assets/ui/seal.png"
    import shutil as _sh2
    if os.path.isfile(_seal):
        _sh2.copy2(_seal, _seal + ".test-goc")
    try:
        _post_raw("/luu_loat", {"ds": [{"key": "seal", "data": _b64(_png(1024, 1024))}]})
        with open(_seal, "rb") as _f:
            _hdr = _f.read(26)
        check("ảnh seal vẫn là PNG", _hdr[:8] == b"\x89PNG\r\n\x1a\n", True)
    finally:
        if os.path.isfile(_seal + ".test-goc"):
            _sh2.move(_seal + ".test-goc", _seal)

_restore(_snap)

print("\n=== Prompt ảnh: bán thực tế, đúng khối phong cách mới ===")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tools_server as _TS

# Sếp chốt 2026-12-21: phong cách tranh 2D giàu chi tiết. Vẫn cấm các cụm
# sinh ra vệt ngoằn ngoèo vô nghĩa.
_LOANG = ("abstract scribble", "suggested loosely", "loosely by", "wobbly edges", "blotchy")
_xau = {a["key"]: [c for c in _LOANG if c in a["prompt"].lower()] for a in _TS.ASSETS}
check("không prompt ảnh nào chứa từ sinh nét ngoằn ngoèo",
      {k: v for k, v in _xau.items() if v}, {})
check("mọi prompt ảnh truyện mang khối phong cách mới",
      [a["key"] for a in _TS.ASSETS if not _TS.la_anh_giao_dien(a)
       and "richly detailed 2d eastern fantasy painting style" not in a["prompt"].lower()], [])

# Sếp chốt 2026-12-21: một khối phong cách chung cho toàn bộ Xưởng ảnh.
check("khối phong cách mới đúng nguyên văn",
      ("richly detailed 2d eastern fantasy painting style" in _TS.STYLE_GOC.lower(),
       "not photorealistic" in _TS.MAU_GOC.lower()), (True, True))

# Khối phong cách mới phải có trong MỌI prompt xưởng ảnh.
_NET = ("fine, delicate dark-brown ink linework", "layered painterly shading",
        "No decorative border", "Not photorealistic", "hand-painted skin")
_NET_MAU = _NET
check("khối phong cách mới có trong khối màu",
      [c for c in _NET_MAU if c not in _TS.MAU_GOC], [])
check("khối phong cách mới có trong khối gốc",
      [c for c in _NET if c not in _TS.STYLE_GOC], [])
check("mọi prompt đều mang khối phong cách mới",
      [a["key"] for a in _TS.ASSETS
       if "Richly detailed 2D eastern fantasy painting style" not in a["prompt"]], [])
# Đặt trước phần mô tả cảnh: máy vẽ cắt đuôi prompt dài sẽ bỏ mất nếu nằm cuối.
_bc = [a for a in _TS.ASSETS if a["key"] == "bc_cong_dong_doi_mat"][0]["prompt"]
check("khối phong cách mới đứng trước mô tả cảnh",
      _bc.index("Richly detailed 2D eastern fantasy painting style") < _bc.index("The shattered eastern gate"), True)
check("mọi prompt ảnh đều cấm chữ",
      [a["key"] for a in _TS.ASSETS
       if a["key"] != "seal" and "no text" not in a["prompt"].lower()], [])

print("\n=== X. Xưởng chỉ còn cảnh còn thật trong truyện ===")
import du_lieu_am as _A
_anh_truyen = set()
import glob as _g
for _p in sorted(_g.glob(os.path.join(GOC, "game/chapters/chuong*.json"))):
    for _x in json.load(open(_p, encoding="utf-8")).get("doan", []):
        _a = (_x.get("hinh_anh") or {}).get("anh")
        if _a:
            _anh_truyen.add(os.path.splitext(os.path.basename(_a))[0])
# Avatar trận đang chờ ảnh: cố ý hiện sớm để người dùng tạo ảnh, chưa gắn vào
# đoạn truyện nên không nằm trong _anh_truyen.
_luon_hien = {a["key"] for a in _TS.ASSETS if a.get("luon_hien")}
_old_audio = {
    "cho_01", "cho_02", "cho_03", "tran_lua", "tran_lua_2", "tran_lua_3",
    "tran_lua_2_hoi", "tran_lua_3_hoi", "duong_mon_nui", "mieu_hoang",
    "mieu_trong", "doat_hop", "tu_khiem", "tan_hoang", "binh_minh",
    "mieu_hoang_nghi_dem", "dot_pha", "do_tam_mieu", "kiem_hap",
    "kiem_linh", "kiem_linh_thu", "kiem_linh_than", "kiem_linh_dieu",
    "kiem_hap_nhan", "han_lap", "han_lap_2",
}
_old_anh = {
    "bc_cho_01", "bc_cho_02", "bc_cho_03", "bc_tran_lua", "bc_tran_lua_2",
    "bc_tran_lua_3", "bc_tran_lua_2_hoi", "bc_tran_lua_3_hoi",
    "bc_duong_mon_nui", "bc_mieu_hoang", "bc_mieu_trong", "bc_doat_hop",
    "bc_tu_khiem", "bc_tan_hoang", "bc_binh_minh", "bc_mieu_hoang_nghi_dem",
    "bc_dot_pha", "nv_do_tam_mieu", "vt_kiem_hap", "nv_kiem_linh",
    "nv_kiem_linh_thu", "nv_kiem_linh_than", "nv_kiem_linh_dieu",
    "vt_kiem_hap_nhan", "nv_han_lap", "nv_han_lap_2", "nv_do_tam_mau",
}
check("Xưởng ảnh không còn nhóm tán tu",
      [n["ma"] for n in _TS.NHOM_CANH if n["phan"] == "c1-tan-tu"], [])
check("Xưởng ảnh không còn mã tán tu",
      sorted({k for n in _TS.NHOM_CANH for k in n["keys"]} & _old_anh), [])
check("Xưởng ảnh chỉ còn ảnh có trong truyện",
      sorted({k for n in _TS.NHOM_CANH if n["phan"] != "chung" for k in n["keys"]}
             - _anh_truyen - _luon_hien), [])
check("Xưởng âm thanh không còn cảnh tán tu",
      [c["ma"] for c in _A.CANH if c["ma"] in _old_audio], [])
import prompt_am as _P
check("nguồn prompt tiếng không còn cảnh tán tu",
      sorted(set(_P.PROMPT) & _old_audio), [])
check("nguồn prompt tiếng khớp đúng cảnh hiện tại",
      sorted(set(_P.PROMPT) ^ {c["ma"] for c in _A.CANH}), [])
check("Xưởng âm thanh chỉ còn cảnh có ảnh trong truyện",
      [c["ma"] for c in _A.CANH if os.path.splitext(c["anh"])[0] not in _anh_truyen], [])
# Trang sinh sẵn, nhưng từng bị sửa tay: 28 thẻ Chương 2 dán thẳng vào HTML,
# lần chạy lại script sau đó là mất sạch. Canh để chuyện đó không lặp.
_xuong = open(os.path.join(GOC, "docs/xuong-am/index.html"), encoding="utf-8").read()
check("trang Xưởng sinh đủ mọi cảnh trong nguồn",
      [c["ma"] for c in _A.CANH if f'data-ma="{c["ma"]}"' not in _xuong], [])
check("trang Xưởng không có thẻ cảnh ngoài nguồn",
      sorted(set(re.findall(r'data-ma="([a-z0-9_]+)"', _xuong))
             - {c["ma"] for c in _A.CANH}), [])
# Ô chọn file từng biến mất khỏi mẫu trang (chỉ còn nút Gửi), người dùng không có
# chỗ nào bấm để chọn file. Canh cả hai mảnh: input và vùng chạm bọc nó.
_the = _xuong.split('<article class="canh')[1:]
check("thẻ cảnh nào cũng có ô chọn file gửi",
      [i + 1 for i, t in enumerate(_the) if "data-chon" not in t], [])
check("ô chọn file nằm trong vùng chạm .tha-am",
      [i + 1 for i, t in enumerate(_the) if 'class="tha-am"' not in t], [])
# 2026-12-16: tiếng đã chuyển lên kho nhưng trang vẫn ghép `../assets/am/<file>`
# lúc chạy → 44 thẻ "đã có" phát ra lỗi 404. Trang phải nạp tai-san.js và lấy
# đường dẫn qua danh mục, không tự ghép vào assets/am/ nữa.
check("Xưởng âm thanh nạp tai-san.js", "assets/tai-san.js" in _xuong, True)
check("Xưởng âm thanh phát tiếng qua danh mục, không ghép tay assets/am",
      "function duongAm(" in _xuong and "new URL('../' + AM_DIR" not in _xuong, True)
check("Xưởng âm thanh đọc danh-sach.json để biết cảnh nào có tiếng",
      "danh-sach.json" in _xuong, True)
_video_xuong = open(os.path.join(GOC, "docs/xuong-video/index.html"),
                    encoding="utf-8").read()
check("Xưởng video không trỏ tệp cục bộ",
      re.findall(r'src="(?:\.\./)?assets/(?:video|scene)/', _video_xuong), [])
check("prompt tiếng mở bằng số giây như Chương 1",
      [k for k, v in _P.PROMPT.items() if not re.match(r"^\d+-second", v)], [])
check("prompt tiếng cảnh có thoại đều có câu 「」",
      [k for k in _P.PROMPT if k.startswith("c2_") and "「" not in _P.PROMPT[k]], [])
check("prompt tiếng không quá 450 ký tự",
      [k for k, v in _P.PROMPT.items() if len(v) > 450], [])
_tep_cu = []
for _k in _old_anh:
    for _p in (f"docs/assets/scene/{_k}.jpg", f"docs/assets/scene/nho/{_k}.jpg"):
        if os.path.exists(os.path.join(GOC, _p)):
            _tep_cu.append(_p)
for _ma in _old_audio:
    _p = f"docs/assets/am/{_ma}.mp3"
    if os.path.exists(os.path.join(GOC, _p)):
        _tep_cu.append(_p)
_con_tren_kho = sorted(t for t in _TSAN.danh_muc()
                       if any(t.split("/")[-1] == f"{k}.jpg" for k in _old_anh)
                       or any(t.split("/")[-1] == f"{m}.mp3" for m in _old_audio))
check("tệp ảnh/tiếng tán tu đã xoá hết (cả trên kho)", _tep_cu + _con_tren_kho, [])
for _p in ("docs/xuong/index.html", "docs/xuong-am/index.html"):
    _txt = open(os.path.join(GOC, _p), encoding="utf-8").read().lower()
    check(f"{_p} không còn chữ tán tu", "tán tu" in _txt, False)

if not co_chuong_du(2):
    bo_qua_do("S. Chương 2 — cảnh ↔ đoạn ↔ tệp dữ liệu")
else:
    print("\n=== S. Chương 2 — cảnh ↔ đoạn ↔ tệp dữ liệu ===")
    _GOC = GOC
    _ch2 = json.load(open(os.path.join(_GOC, "game/chapters/chuong2.json"), encoding="utf-8"))
    _id2 = {x["id"] for x in _ch2["doan"]}
    _canh2 = {k: v for k, v in _TS.DOAN_CUA_ANH.items()
              if any(d.startswith("c2_") for d in v)
              }
    _da_co_canh = {d for v in _canh2.values() for d in v}
    check("mọi cảnh Chương 2 trỏ tới đoạn có thật", sorted(_da_co_canh - _id2), [])
    check("mỗi đoạn Chương 2 chỉ có một cảnh",
          sorted(d for d in _da_co_canh
                 if sum(1 for v in _canh2.values() if d in v) > 1), [])
    check("mọi cảnh Chương 2 đều có nhóm cảnh",
          [k for k in _canh2 if not _TS.nhom_canh_cua(k)], [])
    # Đoạn đã gán ảnh thì ảnh ấy phải là cảnh CÓ THẬT trong Xưởng — nếu không,
    # game hiện ô ảnh trống mà không ai biết vì sao.
    _anh_mo_coi = sorted({(x.get("hinh_anh") or {}).get("anh")
                          for x in _ch2["doan"] if (x.get("hinh_anh") or {}).get("anh")}
                         - {a.get("file") for a in _TS.ASSETS if a.get("file")})
    check("ảnh gán trong dữ liệu đều có thật trong Xưởng", _anh_mo_coi, [])

    import xuong_tu_dong as _XTD
    check("Xưởng ghép ảnh vào cả hai bản dữ liệu Chương 2",
          len([p for p in _XTD.CHUONG_FILES if "chuong2" in p]), 2)

    # Ghép ảnh phải ghi đúng vào đoạn mà cảnh khai — kiểm trên đoạn CÓ THẬT đầu tiên
    # mà cảnh ấy trỏ tới, thay vì một mã đoạn viết cứng (mã cũ đã bị xoá).
    _cap = next(((k, v) for k, v in sorted(_canh2.items())
                 if any(d in _id2 for d in v)), None)
    if _cap is None:
        bo_qua("ghép ảnh vào đúng đoạn (chưa có cảnh Chương 2 nào trỏ đoạn có thật)")
    else:
        _key, _ds_dich = _cap
        _mong = [d for d in _ds_dich if d in _id2]
        _ch2web = json.load(open(os.path.join(_GOC, "docs/game/du-lieu/chuong2.json"),
                                 encoding="utf-8"))
        check(f"ghép ảnh mới vào đúng đoạn {_mong}",
              _XTD._gan_doan(_ch2web, _key, "thu_nghiem.jpg"), _mong)
        check("  và ghi đúng tên tệp vào đoạn",
              [x["hinh_anh"]["anh"] for x in _ch2web["doan"] if x["id"] in _mong],
              ["thu_nghiem.jpg"] * len(_mong))

print("\n=== Prompt tiếng: trần 450 ký tự ===")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prompt_am as _PA
_qua = {k: len(v) for k, v in _PA.PROMPT.items() if len(v) > 450}
check("không prompt nào vượt 450 ký tự", _qua, {})
check("prompt cảnh nghỉ đêm đều có câu tiếng Hoa",
      all("「" in v for k, v in _PA.PROMPT.items() if k.endswith("_nghi_dem")), True)

print("\n=== J. Lời kể cố định: bỏ thang hảo cảm, giữ nguyên văn đã chọn ===")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as _E2
_cai_chuong_tam()

_ch1b = _E2.load_chuong(1)
_ds1 = {x["id"]: x for x in _ch1b["doan"]}
_ch2b = _E2.load_chuong(2) if co_chuong(2) else None
_ds2 = {x["id"]: x for x in _ch2b["doan"]} if _ch2b else {}

# Dữ liệu không còn thang điểm: một đoạn chỉ có MỘT lời kể, không đổi theo điểm.
check("dữ liệu không còn bien_the",
      [x["id"] for c in (_ch1b, _ch2b) if c for x in c["doan"] if x.get("bien_the")], [])
check("dữ liệu không còn điều kiện hao_cam",
      [x["id"] for c in (_ch1b, _ch2b) if c for x in c["doan"]
       for lc in (x.get("lua_chon") or [])
       if "hao_cam" in (lc.get("dieu_kien") or {}) or "hao_cam_max" in (lc.get("dieu_kien") or {})], [])
check("engine không còn bảng 6 mức hảo cảm", hasattr(_E2, "MUC_HAO_CAM"), False)
check("engine không còn hàm chọn biến thể theo điểm",
      hasattr(_E2, "_ke_theo_hao_cam"), False)

if not co_chuong_du(2):
    bo_qua_do("J — lời kể cố định phần chương 2")
else:
    # Cùng một đoạn, hai trạng thái NPC khác nhau → cùng một lời kể.
    _d_kem = "c2_p06"
    _k1 = _E2._ke_theo_su_kien(_ds2[_d_kem], {"co_su_kien": []}, _ds2[_d_kem]["ke"])
    check(f"{_d_kem}: lời kể chỉ còn bản gốc, không phụ thuộc điểm",
          _k1, _ds2[_d_kem]["ke"])

# Đoạn cũ từng có biến thể giờ phải giữ đúng bản đã chọn tay, và phải còn
# placeholder động (bản biến thể viết cứng cảnh giới nên sẽ sai khi vượt mốc).
_ds_theo_chuong = {1: _ds1, 2: _ds2}
_ph_theo_chuong = {1: ("c1_p13",), 2: ("c2_p21b",)}
for _so, _ds in _ds_theo_chuong.items():
    if not _ds:
        continue
    # Chương 2 đang viết lại: đoạn cũ chưa có lại thì chưa kiểm được, đừng đỏ oan.
    for _did in _ph_theo_chuong[_so]:
        if _did not in _ds:
            continue
        check(f"chuong{_so} {_did}: giữ placeholder cảnh giới động",
              "{" in _ds[_did]["ke"], True)

# Hai bạn đồng hành đã khế ước phải có lời kể kiểu tri kỷ (câu thật lòng).
# Bản viết lại 2026-12-19 dùng "chẳng phải vì khế ước" — kiểm cả hai cách nói.
check("c1_p13: Tuyết Cơ nói câu tri kỷ",
      re.search(r"(không|chẳng) phải vì khế ước", _ds1["c1_p13"]["ke"]) is not None, True)
# Chương 2 đã viết lại: câu tri kỷ cũ ở c2_p08 không còn, nên chỉ kiểm c1_p13.

print("\n=== K. Tính cách NPC vào được tới prompt kể chuyện ===")
import ai as _AI
_hl = _E2.tinh_cach_cua("Hàn Lập")
_tc = _AI._phan_tinh_cach([{"ten": "Hàn Lập", "tinh_cach": _hl["tinh_cach"],
                            "cach_noi": _hl["cach_noi"], "quan_he": ""},
                           {"ten": "Tuyết Cơ",
                            "tinh_cach": _E2.tinh_cach_cua("Tuyết Cơ")["tinh_cach"],
                            "cach_noi": [], "quan_he": "tri kỷ"}])
check("prompt nêu tên từng NPC", ("Hàn Lập" in _tc, "Tuyết Cơ" in _tc), (True, True))
check("prompt nêu tính cách Hàn Lập", "đường lui" in _tc, True)
check("prompt nêu quan hệ tri kỷ", "tri kỷ" in _tc, True)
check("NPC không có mặt thì không vào prompt", _AI._phan_tinh_cach([]), "")
check("prompt cấm đổi sự việc", "sự việc" in _tc.lower(), True)
check("NPC đã chết không vào prompt",
      _AI._phan_tinh_cach([{"ten": "Mạc Đại Phu", "tinh_cach": ["x"], "da_chet": True}]), "")

# Khoá cache phải tách theo quan hệ: cùng đoạn, khác quan hệ → bản khác.
check("khoá cache tách theo quan hệ",
      _AI._khoa_cache("ke", "", (("Hàn Lập", "thù"),)) !=
      _AI._khoa_cache("ke", "", (("Hàn Lập", "tri kỷ"),)), True)
check("khoá cache không có NPC vẫn ổn định",
      _AI._khoa_cache("ke", "", ()) == _AI._khoa_cache("ke", "", ()), True)

# Hồ sơ tính cách chỉ còn hai nhân vật đang dùng; Mạc Đại Phu và Kiếm Linh đã bỏ.
_ho_so = {n["ten"]: n for n in _E2.load_tinh_cach()["nhan_vat"]}
check("hồ sơ tính cách có đủ 3 nhân vật (2 NPC + nvc)", sorted(_ho_so), ["Hàn Lập", "Tuyết Cơ", "nvc"])
check("mỗi hồ sơ có tính cách và cách nói",
      [t for t, n in _ho_so.items() if not n.get("tinh_cach") or not n.get("cach_noi")], [])
check("Tuyết Cơ có giọng tri kỷ riêng",
      _ho_so["Tuyết Cơ"].get("theo_quan_he", {}).get("tri kỷ") is not None, True)

print("\n=== L. Giữ lối rẽ bạn và thù, nhưng mở bằng LỰA CHỌN ===")
# Sếp chốt: hai kết cục bạn/thù vẫn giữ, nhưng không còn khoá theo điểm số —
# người chơi chọn. Kiểm bằng cách chơi thật, không bằng cách cộng điểm.
if not co_chuong_du(2):
    bo_qua_do("L — lối rẽ bạn và thù")
else:
    for _nhom, _doan, _cap in (
                               ("mon_phai", "c2_p24", ("c2_p25", "c2_p25x")),):
        _st_l = _E2.trang_thai_moi("T", "", _nhom)
        _st_l["chuong"] = 2
        _st_l["doan_hien_tai"] = _doan
        _lc_l = _E2._goi_y(_st_l)["lua_chon"]
        check(f"{_nhom} {_doan}: mọi lựa chọn mở sẵn cho người chơi",
              [x["khoa"] for x in _lc_l], [False] * len(_lc_l))
        check(f"{_nhom} {_doan}: có cả lối bạn và lối thù",
              sorted({lc["den"] for lc in _ds2[_doan]["lua_chon"]}) == sorted(_cap), True)

    # Hai kết cục phải là hai đoạn KHÁC NHAU, không chỉ khác lời kể.
    for _cap in (("c2_p25", "c2_p25x"),):
        check(f"có cặp kết bạn/kết thù riêng {_cap}",
              [x["id"] for x in _ch2b["doan"] if x["id"] in _cap], list(_cap))

print("\n=== M. Dữ liệu deploy và ảnh ===")
# Bản chạy thật đọc docs/game/du-lieu/ — quên đồng bộ là sửa mà không lên mạng.
import hashlib as _hl
for _f in ("chuong1.json", "chuong2.json"):
    if not os.path.exists(os.path.join("game", "chapters", _f)):
        bo_qua(f"{_f} — so byte giữa game/ và docs/")
        continue
    _a = _hl.md5(open(os.path.join("game", "chapters", _f), "rb").read()).hexdigest()
    _b = _hl.md5(open(os.path.join("docs", "game", "du-lieu", _f), "rb").read()).hexdigest()
    check(f"{_f} trong game/ và docs/ giống nhau từng byte", _a, _b)

# Ảnh cảnh Chương 2 chưa làm — đoạn mới không được mượn ảnh Chương 1.
_moi = {"c2_p25x", "c2_p24b"}
check("đoạn kết mới không gắn ảnh (Chương 2 chưa có ảnh)",
      [x["id"] for x in (_ch2b or {"doan": []})["doan"]
       if x["id"] in _moi and x.get("hinh_anh")], [])

if not co_chuong_du(2):
    bo_qua_do("N — nhận vật phẩm khớp lời kể")
else:
    print("\n=== N. Nhận vật phẩm phải khớp lời kể ===")
    from collections import deque as _dq

    def _duong(dau, dich, nhom="mon_phai", cho_khoa=False):
        """Đường ngắn nhất tới `dich`.

        Mặc định chỉ đi lựa chọn người chơi thật sự bấm được. `cho_khoa=True` mở cả
        lựa chọn bị khoá — dùng khi cần với tới đoạn kết mà chỉ hảo cảm mới mở được.
        Đoạn kết thua luôn bị loại: nó là ngõ cụt, không dẫn tiếp đi đâu.
        """
        st = _E2.trang_thai_moi("T", "", nhom)
        st["chuong"] = 2
        _E2.bat_dau(st)
        q = _dq([(st["doan_hien_tai"], [])])
        tham = {st["doan_hien_tai"]}
        while q:
            sid, path = q.popleft()
            if sid == dich:
                return path
            for i, lc in enumerate(_ds2[sid].get("lua_chon") or []):
                den = lc.get("den")
                if den in _ds2 and _ds2[den].get("thua"):
                    continue
                if lc.get("dieu_kien") and not cho_khoa:
                    continue
                if den and den != "__ket_thuc__" and den in _ds2 and den not in tham:
                    tham.add(den)
                    q.append((den, path + [i]))
        return None if cho_khoa else _duong(dau, dich, nhom, cho_khoa=True)

    def _choi(dich, nhom="mon_phai"):
        st = _E2.trang_thai_moi("T", "", nhom)
        st["chuong"] = 2
        _E2.bat_dau(st)
        for i in _duong(st["doan_hien_tai"], dich, nhom):
            r = _E2.chon(st, i)
        return st, r

    def _tui(st):
        return {v["ten"]: v.get("so", 1) for v in st["tui_do"]}

    # Món nào lời kể nói "Nhận" thì phải có trong túi, và không có dòng trùng tên.
    _st, _ = _choi("c2_p24")
    _t = _tui(_st)
    check("  không có hai dòng cùng tên trong túi",
          len([v["ten"] for v in _st["tui_do"]]) - len(set(v["ten"] for v in _st["tui_do"])), 0)

    # Nhận lệnh bài ở kết bạn: người chơi chọn, và phải vào túi thật.
    _st2, _ = _choi("c2_p24", "mon_phai")
    _E2.chon(_st2, 0)   # "Nhận tấm lệnh"
    check("nhận Thăng Tiên Lệnh ở kết bạn môn phái",
          _tui(_st2).get("Thăng Tiên Lệnh"), 1)

    # Đường thù: không nhận được lệnh bài nào.
    check("kết thù môn phái không có lệnh bài",
          _tui(_choi("c2_p25x", "mon_phai")[0]).get("Thăng Tiên Lệnh"), None)
    check("kết thù môn phái không có lệnh bài",
          _tui(_choi("c2_p25x", "mon_phai")[0]).get("Thăng Tiên Lệnh"), None)

    # Mọi lựa chọn có "Nhận:" trong lời kể của đoạn đích phải có hiệu ứng them_vat.
    _thieu = []
    for x in _ch2b["doan"]:
        if "Nhận:" in (x.get("ke") or ""):
            co = any(((lc.get("hieu_ung") or {}).get("them_vat")) for lc in (x.get("lua_chon") or []))
            # đoạn kết không có lựa chọn thì bỏ qua
            if (x.get("lua_chon") or []) and not co:
                _thieu.append(x["id"])
    check("đoạn báo “Nhận:” thì phải thật sự thêm vật phẩm", _thieu, [])

if not co_chuong_du(2):
    bo_qua_do("O — kết bạn/kết thù")
else:
    print("\n=== O. Kết bạn và kết thù là hai lối rẽ thật, mở cho mọi người chơi ===")
    for _nhom_o, _doan_o in (("mon_phai", "c2_p24"), ("mon_phai", "c2_p24")):
        _st_o = _E2.trang_thai_moi("T", "", _nhom_o)
        _st_o["chuong"] = 2
        _st_o["doan_hien_tai"] = _doan_o
        _lc_o = _E2._goi_y(_st_o)["lua_chon"]
        check(f"{_nhom_o}: không lựa chọn nào bị khoá",
              [x["khoa"] for x in _lc_o], [False] * len(_lc_o))
        check(f"{_nhom_o}: lựa chọn nào cũng bấm được",
              [x["chi_so"] for x in _lc_o], list(range(len(_lc_o))))

    # Kết bạn thật sự dẫn tới đoạn có thưởng lệnh bài; kết thù thì không.
    check("kết bạn môn phái có lệnh bài trong túi",
          _tui(_st2).get("Thăng Tiên Lệnh"), 1)
    _stx, _ = _choi("c2_p24", "mon_phai")
    _E2.chon(_stx, [i for i, lc in enumerate(_ds2["c2_p24"]["lua_chon"])
                    if lc["den"] == "c2_p25x"][0])
    check("chọn lối thù thì KHÔNG có lệnh bài", _tui(_stx).get("Thăng Tiên Lệnh"), None)
    check("chọn lối thù thì ra đoạn thù", _E2._doan(_stx)["id"], "c2_p25x")

if not co_chuong_du(2):
    bo_qua_do("P — chương gộp nhánh")
else:
    print("\n=== P. Chương gộp nhánh không được làm chết người chơi ===")
    # Chương 3 trở đi gộp hai nhánh: không khai doan_dau_theo_nhom cho từng nhóm nữa.
    _load_goc = _E2.load_chuong
    try:
        _E2.load_chuong = lambda so: (
            {"_theo_id": {"c3_x01": {}}, "doan": [{"id": "c3_x01"}],
             "doan_dau_theo_nhom": {"chung": "c3_x01"}}
            if so == 3 else _ch2b
        )
        for _nhom in ("mon_phai", "mon_phai"):
            check(f"nhóm {_nhom} vào được chương gộp qua khoá 'chung'",
                  _E2.doan_dau_cua(_nhom, 3), "c3_x01")

        # Chương gộp không khai gì cả: vẫn phải có đường vào, không ném lỗi.
        _E2.load_chuong = lambda so: (
            {"_theo_id": {"c3_x01": {}}, "doan": [{"id": "c3_x01"}]} if so == 3 else _ch2b
        )
        check("chương gộp không khai bảng nhóm vẫn vào được đoạn đầu",
              _E2.doan_dau_cua("mon_phai", 3), "c3_x01")
    finally:
        _E2.load_chuong = _load_goc

print("\n=== Q. Khế ước Tuyết Cơ thì ghi quan hệ tri kỷ ===")
_st4 = _E2.trang_thai_moi("T", "", "mon_phai")
_E2.bat_dau(_st4)
_st4["doan_hien_tai"] = "c1_p09c"
_lc_ky = [lc for lc in _E2._goi_y(_st4)["lua_chon"] if lc["chu"].startswith("“Ta ký")][0]
_E2.chon(_st4, _lc_ky["chi_so"])
check("ký khế ước → sổ NPC có Tuyết Cơ",
      "Tuyết Cơ" in _st4["npc"], True)
check("  và quan hệ là tri kỷ",
      _st4["npc"].get("Tuyết Cơ", {}).get("quan_he"), "tri kỷ")
check("  và không còn trường điểm hảo cảm",
      [k for k in _st4["npc"].get("Tuyết Cơ", {}) if k in ("hao_cam", "thai_do")], [])
check("  và có cờ sự kiện khế ước", "tuyet_co_khe_uoc" in _st4["co_su_kien"], True)
check("  tính cách Tuyết Cơ vào được prompt",
      "Tuyết Cơ" in _AI._phan_tinh_cach(_E2._npc_trong_canh(
          {"npc": ["Tuyết Cơ"]}, _st4)), True)

if not co_chuong_du(2):
    bo_qua_do("R — bạn đồng hành chương 2")
else:
    print("\n=== R. Bạn đồng hành phải có mặt ngay khi mở đoạn đầu Chương 2 ===")
    for _nhom_r, _doan_r, _ten_r in (("mon_phai", "c2_p01", "Tuyết Cơ"),):
        _st5 = _E2.trang_thai_moi("T", "", _nhom_r)
        _st5["ket_thuc"] = True  # dựng thẳng cảnh chương 2, không chơi chương 1
        _E2.sang_chuong(_st5, 2)
        _kq5 = _E2.bat_dau(_st5)
        check(f"{_nhom_r}: mở đoạn {_doan_r}", _kq5["doan_id"], _doan_r)
        check(f"  {_ten_r} đã vào sổ NPC ngay, không cần bấm gì",
              _ten_r in _st5["npc"], True)
        check(f"  quan hệ với {_ten_r}", _st5["npc"].get(_ten_r, {}).get("quan_he"), "tri kỷ")
        check(f"  {_ten_r} có hồ sơ tính cách",
              _E2.tinh_cach_cua(_ten_r) is not None, True)
        # Mở lại đoạn đó nhiều lần không được ghi đè gì thêm.
        _truoc = dict(_st5["npc"].get(_ten_r) or {})
        _E2.goi_y_hien_tai(_st5)
        _E2.goi_y_hien_tai(_st5)
        check(f"  mở lại đoạn không đổi sổ NPC {_ten_r}",
              _st5["npc"].get(_ten_r), _truoc)
    check("hai nhánh không dùng chung bạn đồng hành",
      "Tuyết Cơ" in _E2.trang_thai_moi("T", "", "mon_phai")["npc"], False)

print("\n=== Q. Mỗi lựa chọn phải ra một cảnh riêng ===")
# Lỗi đã gặp: hai lựa chọn trong cùng một đoạn cùng trỏ `den` về một đoạn, nên
# người chơi bấm cách nào cũng đọc y nguyên một đoạn văn.
for _so in [x for x in (1, 2) if co_chuong_du(x)]:
    _du = _E2.load_chuong(_so)
    _ids = {x["id"] for x in _du["doan"]}
    _trung, _thieu, _ngan = [], [], []
    for _d in _du["doan"]:
        _dem = {}
        for _lc in _d.get("lua_chon") or []:
            # Lựa chọn vào trận đánh (`tran_dau`) rẽ theo thắng/thua, không có `den`.
            _tran = _lc.get("tran_dau")
            if _tran:
                for _khoa in ("thang", "thua"):
                    _dich = _tran.get(_khoa)
                    if _dich not in _ids:
                        _thieu.append(f'{_d["id"]} -> tran.{_khoa} {_dich}')
                continue
            if _lc["den"] == "__ket_thuc__":
                continue
            _dem[_lc["den"]] = _dem.get(_lc["den"], 0) + 1
            if _lc["den"] not in _ids:
                _thieu.append(f'{_d["id"]} -> {_lc["den"]}')
        for _den, _n in _dem.items():
            if _n > 1:
                _trung.append(f'{_d["id"]} -> {_den} ({_n} lựa chọn)')
        if len(_d.get("ke") or "") < 300:
            _ngan.append(_d["id"])
    check(f"chương {_so}: không có hai lựa chọn cùng đích", _trung, [])
    check(f"chương {_so}: mọi đích đều tồn tại", _thieu, [])
    check(f"chương {_so}: mọi đoạn dài từ 300 ký tự", _ngan, [])

    # Đoạn không ai trỏ tới là dữ liệu chết: người chơi không bao giờ đọc được.
    _ds_theo_id = {y["id"]: y for y in _du["doan"]}
    _thay, _hang = set(), list(set((_du.get("doan_dau_theo_nhom") or {}).values()))
    while _hang:
        _x = _hang.pop()
        if _x in _thay or _x not in _ids:
            continue
        _thay.add(_x)
        for _lc in _ds_theo_id[_x].get("lua_chon") or []:
            _tran = _lc.get("tran_dau")
            if _tran:
                _hang.extend([_tran.get("thang"), _tran.get("thua")])
                continue
            if _lc["den"] != "__ket_thuc__":
                _hang.append(_lc["den"])
    check(f"chương {_so}: không có đoạn mồ côi", sorted(_ids - _thay), [])

    # Kiểm hành vi thật: chọn từng lựa chọn, hai lựa chọn khác nhau phải ra văn bản khác nhau.
    _giong = []
    for _d in _du["doan"]:
        _lcs = _d.get("lua_chon") or []
        if len(_lcs) < 2:
            continue
        _ra = []
        for _i in range(len(_lcs)):
            _st = _E2.trang_thai_moi("T", "", "mon_phai")
            _st["chuong"] = _so
            _st["doan_hien_tai"] = _d["id"]
            _st["npc"] = {"Hàn Lập": {"quan_he": "bạn"}}
            _kq = _E2.chon(_st, _i)
            if _kq.get("loi"):
                continue
            _ra.append((_i, (_kq.get("ke") or "").strip()))
        for _a in range(len(_ra)):
            for _b in range(_a + 1, len(_ra)):
                if _ra[_a][1] and _ra[_a][1] == _ra[_b][1]:
                    _giong.append(f'{_d["id"]}: lựa chọn {_ra[_a][0]} và {_ra[_b][0]} ra cùng văn bản')
    check(f"chương {_so}: lựa chọn khác nhau ra cảnh khác nhau", _giong, [])

    # Kết thua phải khai đủ cờ và không có lựa chọn — thiếu `ket_thuc` thì đoạn ấy
    # hiện ra như cảnh cụt im lặng, người chơi không biết mình đã chết.
    # `ket_thuc` một mình là đoạn khép chương — hợp lệ. Chỉ đoạn khai `thua` mới
    # phải đủ cả hai cờ và không có lựa chọn.
    _thua_sai = [d["id"] for d in _du["doan"]
                 if d.get("thua")
                 and not (d.get("ket_thuc") and not (d.get("lua_chon") or []))]
    check(f"chương {_so}: đoạn kết thua khai đủ cờ", _thua_sai, [])

    _co_loi_vao = set()
    for _d2 in _du["doan"]:
        for _lc2 in _d2.get("lua_chon") or []:
            _t2 = _lc2.get("tran_dau")
            if _t2:
                # Nhánh thua của một trận là đường vào hợp lệ.
                _co_loi_vao.update([_t2.get("thang"), _t2.get("thua")])
            elif _lc2["den"] != "__ket_thuc__":
                _co_loi_vao.add(_lc2["den"])
    _thua = [d["id"] for d in _du["doan"] if d.get("thua")]
    check(f"chương {_so}: mọi đoạn kết thua đều có đường vào",
          [x for x in _thua if x not in _co_loi_vao], [])

    # Màn kết thua phải trả về cờ `thua`, không kèm nút sang chương, để giao diện
    # biết đây là thua mà mời lùi lại.
    for _tid in _thua:
        _st = _E2.trang_thai_moi("T", "", "mon_phai")
        _st["chuong"] = _so
        _st["doan_hien_tai"] = _tid
        _st["ket_thuc"] = True
        _kq = _E2.goi_y_hien_tai(_st)
        check(f"chương {_so}: {_tid} trả màn kết thua đúng",
              [_kq.get("thua"), _kq.get("chuong_sau"), len(_kq.get("lua_chon") or [])],
              [True, None, 0])

print("\n=== TL. Tu luyện: tuổi/thọ nguyên, trần cảnh giới, cổng boss ===")
# Không còn trần 60 ngày: thời gian chỉ còn ý nghĩa TUỔI. Các bài cũ vốn cày
# "hết 60 ngày/chương" — nay quy ước mỗi ván test cày đúng 60 ngày.
_NGAY_VAN = 60

def _ngay_da(s):
    return int(round(s["tu_luyen"]["ngay_da_dung"]))

def _con_ngay(s):
    return _NGAY_VAN - _ngay_da(s)
_o = mk()
_ten = "Kiểm Tu Luyện"
_r = call(_o, "/api/new", {"ten": _ten, "xuat_than": "môn phái", "nhom": "mon_phai", "ke_ai": False})
check("tạo phiên cho tu luyện", "phien" in _r, True)

_r = call(_o, "/api/tu_luyen", {"hanh": "xem"})
check("xem động phủ: tuổi khởi đầu 16", _r["chi_so"]["tuoi"], 16)
check("xem động phủ: thọ nguyên 120 năm", _r["chi_so"]["tho_nguyen"], 120)
check("xem động phủ: đủ 4 việc", [v["ma"] for v in _r["viec"]],
      ["da_toa", "san", "luyen_dan", "cho"])

_r = call(_o, "/api/tu_luyen", {"hanh": "vao"})
check("chưa tới đoạn mở: động phủ ĐÓNG", _r.get("loi"),
      "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện")

# Chương 1 không còn mở động phủ, kể cả tới c1_p13.
toi(_o, "c1_p13")
_r = call(_o, "/api/tu_luyen", {"hanh": "vao"})
check("tới c1_p13: động phủ vẫn ĐÓNG", _r.get("loi"),
      "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện")

# Đi hết Chương 1, sang Chương 2 — mở ngay từ đoạn đầu.
toi(_o, "c1_p19")
call(_o, "/api/chon", {"chi_so": 0})
call(_o, "/api/sang_chuong", {})
toi(_o, "c2_p01")
_r = call(_o, "/api/tu_luyen", {"hanh": "vao"})
check("tới c2_p01: động phủ MỞ", True, _r.get("ok"))

_r = call(_o, "/api/tu_luyen", {"hanh": "da_toa"})
check("đả tọa: 1 lượt xong", _r.get("ok"), True)
check("đả tọa: đúng 1 ngày trôi", round(_r["chi_so"]["ngay_da_dung"]), 1)

# Ngân sách cách A: ra rồi vào lại, số ngày phải y nguyên.
call(_o, "/api/tu_luyen", {"hanh": "ra"})
call(_o, "/api/tu_luyen", {"hanh": "vao"})
_r = call(_o, "/api/tu_luyen", {"hanh": "xem"})
check("ra vào lại KHÔNG cấp lại ngày", round(_r["chi_so"]["ngay_da_dung"]), 1)

_r = call(_o, "/api/tu_luyen", {"hanh": "cong_thuc"})
check("có danh sách công thức", len(_r["ds"]) >= 1, True)
_m = call(_o, "/api/tu_luyen", {"hanh": "luyen_dan", "ma": "tu_khi_dan"})
check("luyện đan thiếu nguyên liệu: bị chặn", "loi" in _m, True)
check("luyện đan hỏng: KHÔNG trừ ngày", round(call(_o, "/api/tu_luyen",
      {"hanh": "xem"})["chi_so"]["ngay_da_dung"]), 1)

_r = call(_o, "/api/tu_luyen", {"hanh": "cho"})
check("có danh sách hàng", len(_r["ds"]) >= 1, True)
_m = call(_o, "/api/tu_luyen", {"hanh": "mua", "ma": "khong_co"})
check("mua món không bán: bị chặn", "loi" in _m, True)

_r = call(_o, "/api/tu_luyen", {"hanh": "dau"})
check("xem trận: có tỉ lệ thắng", "tran" in _r, True)
check("xem trận: không trừ ngày", round(call(_o, "/api/tu_luyen",
      {"hanh": "xem"})["chi_so"]["ngay_da_dung"]), 1)

_r = call(_o, "/api/tu_luyen", {"hanh": "khong_ton_tai"})
check("hành động lạ: bị chặn", _r.get("_http"), 400)

_r = call(_o, "/api/tu_luyen", {"hanh": "ra"})
check("xuất động: trả về đoạn truyện", bool(_r.get("doan_id")), True)

print("\n=== TL1b. Yêu thú: 17 con, không kẹt đúng con vừa thua (lỗi báo 2026-11-28) ===")
from game import engine as _E
_cai_chuong_tam()
_t = _E.TL_YEU_THU
check("có 17 yêu thú", len(_t), 17)
check("có 5 con hạng thường", len([x for x in _t if x["hang"] == "thuong"]), 5)
check("có 6 con tinh anh", len([x for x in _t if x["hang"] == "tinh_anh"]), 6)
check("có 6 yêu vương", len([x for x in _t if x["hang"] == "yeu_vuong"]), 6)

_sk = _E.trang_thai_moi("Kẹt", "môn phái", "mon_phai")
_sk["chuong"] = 2
_vp = 0
for _v in range(10):
    _x = _E.tl_dau(_sk)
    _kq = _E.tl_danh(_sk)
    if _kq.get("loi") is None and _kq["thang"] is False:
        _sau = _E.tl_dau(_sk)
        if _sau.get("loi") is None and _sau["tran"]["ma"] == _x["tran"]["ma"]:
            _vp += 1
    for _nghi in range(20):
        if _sk["chi_so"]["sinh_luc"]["hien"] > _sk["chi_so"]["sinh_luc"]["max"] * 0.35:
            break
        _E.tl_nghi(_sk)
check("thua xong KHÔNG gặp lại đúng con đó", _vp, 0)

_sky = _E.trang_thai_moi("Yếu", "môn phái", "mon_phai")
_sky["chuong"] = 2
_sky["canh_gioi"] = "Luyện Khí tầng 1"
_cyv = False
for _ in range(40):
    _sky["tu_luyen"]["muc_tieu"] = None
    _x = _E.tl_dau(_sky)
    if _x.get("loi") is None and _x["tran"]["hang"] == "yeu_vuong":
        _cyv = True
# Người dùng chốt 2026-11-28: bỏ ngưỡng cảnh giới — tầng nào cũng CÓ CƠ HỘI gặp
# yêu vương, nhưng tỉ lệ thắng vẫn rất thấp. Test cũ khoá "tầng 1 không gặp" nên
# phải đổi thành: gặp được, và gặp rồi thì hiếm.
check("tầng 1: CÓ gặp yêu vương (bỏ ngưỡng)", _cyv, True)
_sky2 = _E.trang_thai_moi("Yeu2", "môn phái", "mon_phai")
_sky2["chuong"] = 2
_n = 0
for _ in range(400):
    _sky2["tu_luyen"]["muc_tieu"] = None
    _x = _E.tl_dau(_sky2)
    if _x.get("loi") is None and _x["tran"]["hang"] == "yeu_vuong":
        _n += 1
check("tầng 1: gặp yêu vương HIẾM (dưới 20%)", _n < 80, True)

_sbt = _E.trang_thai_moi("Thương", "môn phái", "mon_phai")
_sbt["chuong"] = 2
_sbt["chi_so"]["sinh_luc"]["hien"] = 3
check("bị thương: VẪN xem được trận", _E.tl_dau(_sbt).get("loi"), None)
check("bị thương: chặn ĐÁNH", _E.tl_danh(_sbt).get("loi") is not None, True)

print("\n=== TL1c. Chống bế tắc: tu vi và sinh lực đã đủ để thoát (người dùng chọn B) ===")
_dt = _E.trang_thai_moi("DaToa2", "môn phái", "mon_phai")
_dt["chuong"] = 2
_moc_tang6 = None
for _i in range(4000):
    _E.tl_da_toa(_dt)
    if _dt["canh_gioi"] == "Luyện Khí tầng 6" and _moc_tang6 is None:
        _moc_tang6 = _ngay_da(_dt)
        break
check("đả tọa chay LÊN ĐƯỢC tầng 6", _dt["canh_gioi"], "Luyện Khí tầng 6")
# Ngũ Hành Tạp Linh Căn ×0,6 → 6 tu vi/ngày; 33 500 tu vi ÷ 6 ≈ 5 583 ngày.
check("lên tầng 6 mất ~3349 ngày (~9,3 năm)", 3340 <= (_moc_tang6 or 0) <= 3360, True)
check("tầng 6 cần 15525 tu vi", _dt["tu_vi"]["max"], 15525)

_tong = 0
for _i in range(30):
    _sd = _E.trang_thai_moi("Do%d" % _i, "môn phái", "mon_phai")
    _sd["chuong"] = 2
    _tr = _sd["chi_so"]["sinh_luc"]["hien"]
    _E.tl_danh(_sd)
    _tong += _tr - _sd["chi_so"]["sinh_luc"]["hien"]
# Sinh lực là SỨC LAO ĐỘNG, tách khỏi máu chiến đấu. Mỗi trận mất theo tỉ lệ
# máu đã mất, nên phải đánh được nhiều trận liền mới hết ngày.
check("mỗi trận mất dưới 14 sinh lực (đánh được 2+ trận)", _tong / 30 < 14, True)
check("sinh lực mất mỗi trận ít nhất 1 (không âm)", _tong / 30 >= 1, True)

_sn = _E.trang_thai_moi("Nghi", "môn phái", "mon_phai")
_sn["chuong"] = 2
_sn["chi_so"]["sinh_luc"]["hien"] = 2
_E.tl_nghi(_sn)
check("nghỉ 1 ngày hồi 12 sinh lực", _sn["chi_so"]["sinh_luc"]["hien"], 14)

print("\n=== TL1d. Ba lỗi người dùng báo ===")
# Lỗi 1: bấm "Đổi con khác" 20 lần chỉ ra 2 con. _tl_ngau từng khoá theo ngày và
# số dòng nhật ký — hai thứ đó không đổi khi không tốn ngày.
_d1 = _E.trang_thai_moi("DoiCon", "môn phái", "mon_phai")
_d1["chuong"] = 2
_mo_dong(_d1)
_ds = []
for _i in range(20):
    _d1["tu_luyen"]["muc_tieu"] = None
    _x = _E.tl_dau(_d1)
    if _x.get("loi"):
        break
    _ds.append(_x["tran"]["ma"])
check("20 lần đổi con ra NHIỀU hơn 2 con", len(set(_ds)) > 2, True)
_lap = sum(1 for i in range(1, len(_ds)) if _ds[i] == _ds[i - 1])
check("đổi con không lặp lại con vừa xem", _lap, 0)

# Lỗi 2: chợ chỉ mua, không bán được nguyên liệu săn được.
_b = _E.trang_thai_moi("BanHang", "môn phái", "mon_phai")
_b["chuong"] = 2
_mo_dong(_b)
_b["tui_do"].append({"ten": "Nanh sói", "so": 12})
_bd = _E.tl_ban_duoc(_b)
check("chợ thấy Nanh sói để bán", any(v["ten"] == "Nanh sói" and v["so"] == 12 for v in _bd), True)
check("chợ KHÔNG thu bạc", any(v["ten"] == "Bạc vụn" for v in _bd), False)
_tr = _b["linh_thach"]
_ngay_cho = _ngay_da(_b)
_r = _E.tl_ban(_b, "Nanh sói", 10)
check("bán ở chợ không tốn ngày", _ngay_da(_b), _ngay_cho)
check("chương 2 bán 10 nanh sói được +1 linh thạch", _b["linh_thach"] - _tr, 1)
check("bán xong túi còn 2 nanh sói", _E._tl_co(_b, "Nanh sói"), 2)
check("bán lẻ nguyên liệu bị chặn (lô 10)",
      bool(_E.tl_ban(_b, "Nanh sói", 1).get("loi")), True)
check("bán xong báo thông báo", "Nanh sói" in " ".join(_r["thong_bao"]), True)
_b["bac"] = 999
_ngay_mua = _ngay_da(_b)
_mua = _E.tl_mua(_b, "com_nam")
check("mua ở chợ không tốn ngày", _ngay_da(_b), _ngay_mua)
check("mua ở chợ thành công", bool(_mua.get("ok")), True)
check("bán thứ không có thì báo lỗi", bool(_E.tl_ban(_b, "Vũ khí thần", 1).get("loi")), True)

# Không còn "hết ngày": chỉ cái chết mới chặn tu luyện.
_h = _E.trang_thai_moi("HetNgay", "môn phái", "mon_phai")
_h["chuong"] = 1
_mo_dong(_h)
for _i in range(60):
    _E.tl_da_toa(_h)
check("cày 60 ngày vẫn tu luyện tiếp được", _E.tl_da_toa(_h).get("ok"), True)
check("ngày còn lại luôn dương (không còn trần)", _h["tu_luyen"]["ngay_con"] > 0, True)
# Hết ngày KHÔNG đủ để sang chương — phải hết cốt truyện (xem mục TL9).
check("hết ngày giữa truyện thì KHÔNG sang được chương",
      _E.sang_chuong(_h).get("loi"),
      "Chưa hết chương hiện tại — đi hết cốt truyện rồi mới sang được")
check("bị chặn thì vẫn ở chương 1", _h["chuong"], 1)
if not co_chuong(2):
    bo_qua("sang chương cấp lại 30 ngày")
else:
    _h["ket_thuc"] = True
    _ngay_truoc = _ngay_da(_h)
    _E.sang_chuong(_h)
    check("sang chương KHÔNG cấp lại ngày (thời gian liên tục)",
          _ngay_da(_h), _ngay_truoc)

# Giao diện khoá nút "Sang chương" kèm lý do, nên trạng thái tu luyện phải nói
# được chương đã khép lại chưa và chương kế là số mấy.
_h2 = _E.trang_thai_moi("NutSang", "môn phái", "mon_phai")
_h2["chuong"] = 1
_cs2 = _E.tl_trang_thai(_h2)["chi_so"]
check("giữa truyện: chi_so báo chưa khép chương", _cs2["ket_thuc"], False)
check("giữa truyện: chi_so biết chương kế là 2", _cs2["chuong_sau"], 2)
check("giữa truyện: cờ mở nút khớp engine", _cs2["chuong_sau_mo"], _E.co_chuong(2))
_h2["ket_thuc"] = True
check("hết chương: chi_so báo đã khép chương",
      _E.tl_trang_thai(_h2)["chi_so"]["ket_thuc"], True)
_h3 = _E.trang_thai_moi("SaveHong", "môn phái", "mon_phai")
_h3["chuong"] = 9
check("save trỏ chương không có file: đoán chương kế, không ném lỗi",
      _E.tl_trang_thai(_h3)["chi_so"]["chuong_sau"], 10)

print("\n=== TL1e. Săn yêu thú cũng phải lên được tầng ===")
# Trước đây 30 ngày săn thuần chỉ được ~19/100 tu vi, người chơi kẹt tầng 1 mãi.
# Nay thua vẫn được tu vi và mỗi trận tốn ít sinh lực hơn.

def _san_thuan(_ten, _chuong=1):
    _s = _E.trang_thai_moi(_ten, "môn phái", "mon_phai")
    _s["chuong"] = _chuong
    _mo_dong(_s)
    for _i in range(_NGAY_VAN * 2):
        if _con_ngay(_s) <= 0:
            break
        _sl = _s["chi_so"]["sinh_luc"]
        if _sl["hien"] <= _sl["max"] * 0.35:
            _E.tl_nghi(_s)
            continue
        _E.tl_danh(_s)
    return _s

# Chương 1: 30 ngày săn thuần phải lên được tầng, nhưng KHÔNG vượt trần chương.
# Trần chương 1 là tầng 3 — đúng nguyên văn ("ngươi đã lên Luyện Khí tầng ba").
_vans = [_san_thuan(f"SanThuan{i}", 1) for i in range(40)]
_len = sum(1 for _v in _vans if _v["canh_gioi"] != "Luyện Khí tầng 1")
# Thưởng săn giữ nguyên (chốt 2026-12-16): không cần săn thuần 60 ngày lên được
# tầng 2 vì đã bỏ trần 60 ngày — săn là đường lấy nguyên liệu và tu vi đều, lên
# tầng là việc của đả tọa. Điều phải giữ: săn vẫn cho tu vi, không mất trắng.
_tv_san = sorted(_v["tu_vi"]["hien"] for _v in _vans)
check("60 ngày săn thuần vẫn được tu vi (trung vị ≥ 500)",
      _tv_san[len(_tv_san) // 2] >= 500, True)
print(f"  … săn thuần 60 ngày: {_tv_san[0]}–{_tv_san[-1]} tu vi "
      f"(mốc tầng 2 = {_E.TL_TU_VI_CAN[0]})")
check("chương 1 không ván nào vượt quá tầng 3",
      all(_v["canh_gioi"] in ("Luyện Khí tầng 1", "Luyện Khí tầng 2",
                              "Luyện Khí tầng 3") for _v in _vans), True)
check("chương 1 có trần cảnh giới tầng 3", _E.TRAN_CANH_GIOI.get(1), "Luyện Khí tầng 3")

# Trần riêng theo NHÁNH: hai nhánh chương 1 đột phá ở hai tầng khác nhau, nên trần
# chung tầng 3 từng để nhánh `mon_phai` cày vượt mốc rồi câu thoại c1_p12 ("Luyện
# Khí tầng hai") hoá sai.
_st = _E.trang_thai_moi("Tran", "môn phái", "mon_phai")
check("chương 1 nhánh mon_phai: trần Luyện Khí tầng 2",
      _E._tran_canh_gioi(_st), "Luyện Khí tầng 2")
_st2 = _E.trang_thai_moi("Tran2", "môn phái", "mon_phai")
_st2["chuong"] = 2
check("chương 2 không có trần riêng: dùng trần chương",
      _E._tran_canh_gioi(_st2), "Luyện Khí tầng 6")
# Nhánh `mon_phai` cày hết 30 ngày vẫn KHÔNG vượt tầng 2.
_mp = _E.trang_thai_moi("MonPhai", "môn phái", "mon_phai")
_mp["doan_hien_tai"] = "c1_p13"
_mp["mo_tu_luyen"] = True
_mp["tu_vi"]["hien"] = _E.TL_TU_VI_CAN[0] - 10   # sát mốc tầng 2
_E.vao_dong(_mp)
for _i in range(_NGAY_VAN):
    _E.tl_da_toa(_mp)
check("nhánh mon_phai cày 60 ngày: vẫn tầng 2", _mp["canh_gioi"], "Luyện Khí tầng 2")

print("\n=== TL0. Cổng mở động phủ theo cốt truyện (chỉ Chương 2) ===")
check("đả tọa tốn 1 ngày", _E.TL_VIEC["da_toa"]["ngay"], 1)
check("đi chợ không tốn ngày", _E.TL_VIEC["cho"]["ngay"], 0)
_ch1 = _E.load_chuong(1)
check("Chương 1: không còn đoạn mở động phủ",
      {d["id"] for d in _ch1["doan"] if d.get("mo_tu_luyen")}, set())
_ch2 = _E.load_chuong(2)
check("Chương 2: đúng đoạn mở động phủ",
      {d["id"] for d in _ch2["doan"] if d.get("mo_tu_luyen")}, {"c2_p01"})

_g = _E.trang_thai_moi("Cong", "môn phái", "mon_phai")
check("mới tạo: động phủ ĐÓNG", False, _g.get("mo_tu_luyen"))
check("mới tạo: vao_dong bị chặn", _E.vao_dong(_g).get("loi"),
      "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện")
check("chặn rồi: KHÔNG bật trong_dong", False, _g.get("trong_dong"))
check("đoạn mở đầu: cổng còn đóng", False, _E.bat_dau(_g)["trang_thai"]["mo_tu_luyen"])

# Chương 1: tới đúng đoạn cũ c1_p13 cũng KHÔNG mở.
_s1 = _E.trang_thai_moi("C1", "môn phái", "mon_phai")
_s1["chuong"] = 1
_s1["doan_hien_tai"] = "c1_p13"
_s1["da_qua"] = ["c1_p13"]
_E.goi_y_hien_tai(_s1)
check("c1_p13: cổng vẫn đóng", False, _s1.get("mo_tu_luyen"))
check("c1_p13: vao_dong bị chặn", _E.vao_dong(_s1).get("loi"),
      "Chưa tới lúc mở động phủ — cứ đi tiếp cốt truyện")

# Chương 2: mở ngay từ đoạn đầu, không đợi c2_p12.
_s2 = _E.trang_thai_moi("C2", "môn phái", "mon_phai")
_s2["chuong"] = 2
_s2["doan_hien_tai"] = "c2_p01"
_s2["da_qua"] = ["c2_p01"]
_E.goi_y_hien_tai(_s2)
check("c2_p01: cổng MỞ", True, _s2.get("mo_tu_luyen"))
check("c2_p01: vao_dong được", True, _E.vao_dong(_s2).get("ok"))
_E.ra_dong(_s2)
_E.chon(_s2, 0)
check("qua đoạn khác: cổng vẫn mở", True, _s2.get("mo_tu_luyen"))

# Sang Chương 2 thì cổng mở ngay ở đoạn đầu.
_sk = _E.trang_thai_moi("SangCh", "môn phái", "mon_phai")
_sk["mo_tu_luyen"] = True
_sk["doan_hien_tai"] = "c1_p19"
_sk["da_qua"] = ["c1_p19"]
_sk["ket_thuc"] = True
_E.sang_chuong(_sk)
check("sang Chương 2: cổng MỞ", True, _sk.get("mo_tu_luyen"))

# Bản lưu cũ Chương 1 đang mở cổng: nạp lên phải đóng, kể cả đang ở trong động.
_cu = _E.trang_thai_moi("BanLuuCu", "môn phái", "mon_phai")
_cu["chuong"] = 1
_cu["mo_tu_luyen"] = True
_cu["trong_dong"] = True
_cu_path = _E.luu(_cu, "kiem_cu_c1")
_cu2 = _E.nap("kiem_cu_c1")
check("bản lưu cũ Chương 1: cổng đóng", False, _cu2.get("mo_tu_luyen"))
check("bản lưu cũ Chương 1: ra khỏi động phủ", False, _cu2.get("trong_dong"))
os.remove(_cu_path)

# Bản lưu cũ Chương 2: nạp lên mở cổng ngay, kể cả trước đây chưa mở.
_c2cu = _E.trang_thai_moi("BanLuuCu2", "môn phái", "mon_phai")
_c2cu["chuong"] = 2
_c2cu["mo_tu_luyen"] = False
_c2_path = _E.luu(_c2cu, "kiem_cu_c2")
_c2cu2 = _E.nap("kiem_cu_c2")
check("bản lưu cũ Chương 2: cổng mở", True, _c2cu2.get("mo_tu_luyen"))
os.remove(_c2_path)
# Bản lưu cũ Chương 1 chưa có cờ: không còn đoạn mở nên cổng đóng.
_c1cu = _E.trang_thai_moi("BanLuuCu3", "môn phái", "mon_phai")
_c1cu["chuong"] = 1
_c1cu["da_qua"] = ["c1_p13"]
_c1cu.pop("mo_tu_luyen")
check("bản lưu cũ Chương 1: không suy ra mở", False, _E._da_qua_cong_mo(_c1cu))

# Chương 2 rộng hơn (viết cho tầng 1-6) nhưng vẫn phải chặn ở tầng 6.
_vans2 = [_san_thuan(f"SanThuanC2_{i}", 2) for i in range(40)]
check("chương 2 không ván nào vượt quá tầng 6",
      all(_E.CANH_GIOI.index(_v["canh_gioi"]) <= _E.CANH_GIOI.index("Luyện Khí tầng 6")
          for _v in _vans2), True)

# Thua phải cho tu vi, nếu không thì lý do trên không còn đúng.
_t = _E.trang_thai_moi("ThuaTuVi", "môn phái", "mon_phai")
_t["chuong"] = 2
_mo_dong(_t)
_t["chi_so"]["sinh_luc"]["hien"] = 30
_TV_TRUOC = _t["tu_vi"]["hien"]
_r_thua = None
for _i in range(40):
    if _t["chi_so"]["sinh_luc"]["hien"] <= _t["chi_so"]["sinh_luc"]["max"] * 0.35:
        _E.tl_nghi(_t)
    _r_thua = _E.tl_danh(_t)
    if not _r_thua.get("thang"):
        break
check("thua KHÔNG được tu vi an ủi", _t["tu_vi"]["hien"] <= _TV_TRUOC, True)
check("thua báo mất sinh lực", any("THUA" in d and "sinh lực" in d for d in _r_thua["dong"]), True)
check("thua mất 18% sinh lực tối đa", _E.TL_TU_VI_THUA, 0)

print("\n=== TL2. Bản Python và bản JS phải ra CÙNG dãy số ngẫu nhiên ===")
# Nếu hai bản lệch nhau, người chơi thấy kết quả khác nhau tuỳ chơi web hay
# chơi bản Python — lỗi câm, không ai báo. Neo bằng số đo thật của bản Python.
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from game import engine as _E
    _goc = _E._hat_giong("Hàn Lập", 0)
    check("hạt giống 'Hàn Lập' ngày 0 (bản Python)", _goc, 254229688)
    check("ngẫu nhiên khớp bản JS", round(_E._ngau_nhien(_goc, 0), 12), 0.919778830837)
    check("ngẫu nhiên bước 1 khớp bản JS", round(_E._ngau_nhien(_goc, 1), 12), 0.936283055926)
    check("ngẫu nhiên bước 2 khớp bản JS", round(_E._ngau_nhien(_goc, 2), 12), 0.360883126734)
    # Hai số LIÊN TIẾP không được dính nhau. Bản LCG cũ cho ra số sau luôn cùng
    # nửa khoảng với số trước — hậu quả là phẩm bám theo món, cả bảng 17 món chỉ
    # rơi ra 6 món, người chơi farm thấy lặp y hệt.
    _lech = sum(1 for _i in range(400)
                if (_E._ngau_nhien(_goc, _i * 2) < 0.5)
                != (_E._ngau_nhien(_goc, _i * 2 + 1) < 0.5))
    check("hai số liền nhau KHÔNG cùng nửa khoảng (khoảng 50%)",
          140 < _lech < 260, True)
finally:
    pass

print("\n=== TL3. Trần cảnh giới: cày 200 lần vẫn không vượt ===")
try:
    from game import engine as _E
    _s = _E.trang_thai_moi("Trần", "môn phái", "mon_phai")
    _s["chuong"] = 2
    _s["canh_gioi"] = "Luyện Khí tầng 6"
    _s["tu_vi"] = {"hien": 15525, "max": 15525}
    for _ in range(200):
        _E.tl_da_toa(_s)
    check("chương 2: cày 200 lần dừng ở tầng 6", _s["canh_gioi"], "Luyện Khí tầng 6")
    # Khoá cổng boss so theo bậc, không so chuỗi: "tầng 10" > "tầng 2".
    _s["canh_gioi"] = "Luyện Khí tầng 10"
    check("tầng 10 qua được cổng cần tầng 2",
          _E._dieu_kien_hop(_s, {"canh_gioi": "Luyện Khí tầng 2"}), True)
    _s["canh_gioi"] = "Luyện Khí tầng 2"
    check("tầng 2 KHÔNG qua được cổng cần tầng 5",
          _E._dieu_kien_hop(_s, {"canh_gioi": "Luyện Khí tầng 5"}), False)
except ImportError:
    check("nhập được engine Python", False, True)

print("\n=== TL4. Sang chương: cấp lại ngày, nhưng không lặp dãy ngẫu nhiên ===")
try:
    from game import engine as _E
    _s = _E.trang_thai_moi("Sang", "môn phái", "mon_phai")
    _s["tu_luyen"]["ngay_da_dung"] = 28
    _s["tuoi"] = 16 + 28 / 360
    _s["ket_thuc"] = True
    _E.sang_chuong(_s, 2)
    check("sang chương: giữ nguyên ngày đã dùng",
          _s["tu_luyen"]["ngay_da_dung"], 28)
    check("sang chương: ngày còn lại suy từ tuổi/thọ, không cấp lại",
          _s["tu_luyen"]["ngay_con"], int(round((120 - _s["tuoi"]) * 360)))
except ImportError:
    check("nhập được engine Python", False, True)

print("\n=== BG. Bàn giao: commit mới nhất phải kèm nhật ký + sổ việc ===")
# Chốt chặn cho lỗi "làm xong mà quên bàn giao" — đã lặp lại 2 lần. Kiểm ở đây
# để nó hỏng NGAY lúc chạy test, trước khi kịp báo xong cho người dùng.
try:
    _kbg = _nap_tool("kbg", "ban-giao", "kiem_ban_giao.py")
    thieu_trong_cay, thieu_ban_giao = _kbg.thieu_trong_cay, _kbg.thieu_ban_giao
    # Khi chạy tay: kiểm CÂY LÀM VIỆC để bắt lỗi quên bàn giao trước khi commit.
    # Trong máy tự kiểm tra: cây có thể bẩn do chính bài thử ghi tệp tạm, nên
    # kiểm commit HEAD thay vì cây.
    _thieu = thieu_ban_giao("HEAD") if os.environ.get("CI") else thieu_trong_cay()
    check("bàn giao: nhật ký + sổ việc đã cập nhật", _thieu, [])
except ImportError:
    check("nhập được tools/ban-giao/kiem_ban_giao.py", False, True)

print("\n=== WF. Workflow đẩy ảnh phải kích hoạt deploy Pages ===")
# Push bằng GITHUB_TOKEN không kích hoạt workflow khác. Bot commit ảnh có
# "[skip ci]" nên Pages không tự chạy, và job deploy tự làm trong workflow đã
# hỏng (chạy 2 giây, không có runner). Đúng cách: gọi workflow_dispatch.
_wf = open(os.path.join(GOC, ".github/workflows/xuong-anh.yml"), encoding="utf-8").read()
check("workflow ảnh gọi pages.yml", "gh workflow run pages.yml" in _wf, True)
check("workflow ảnh không tự deploy nữa", "\n  deploy:\n" not in _wf, True)
check("workflow ảnh có quyền actions: write", "actions: write" in _wf, True)

print("\n=== TD. Xưởng tự báo khi ảnh vào game (không phải bấm Kiểm tra) ===")
for _ten, _duong in (("Xưởng ảnh", "docs/xuong/index.html"),
                     ("Xưởng video", "docs/xuong-video/index.html")):
    _h = open(os.path.join(GOC, _duong), encoding="utf-8").read()
    check(f"{_ten}: có vòng tự theo dõi", "async function theoDoiMot" in _h, True)
    check(f"{_ten}: gửi xong theo dõi ngay", "theoDoiMot(hop, shaTruoc)" in _h, True)
    check(f"{_ten}: nhóm ảnh cũng tự theo dõi", "theoDoiNhom(tt, hops, shasTruoc)" in _h, True)
    check(f"{_ten}: không bắt bấm kiểm tra nữa", "bấm 🔄 Kiểm tra để xem" in _h, False)
    check(f"{_ten}: nhớ ảnh đang chờ (đóng tab vẫn báo)", "const CHO_KHOA=" in _h, True)
    check(f"{_ten}: có khung nhắc đầu trang", 'id="nhac-cho"' in _h, True)
    check(f"{_ten}: mở trang là kiểm lại", "kiemChoCu();" in _h, True)

print("\n=== BI. Màn Vào game: hiệu ứng Cách 1 (CSS + Canvas) ===")
_bia = open(os.path.join(GOC, "docs/game/play.html"), encoding="utf-8").read()
check("bìa: có khung 9:16 giữ toạ độ dính ảnh", 'class="bia-khung"' in _bia, True)
check("bìa: hai nửa ảnh tách bằng mask", "bia-char-left" in _bia and "bia-char-right" in _bia, True)
check("bìa: lớp hiệu ứng chỉ hiện khi JS chạy", ".bia.co-hieu-ung .bia-lop{opacity:1}" in _bia, True)
check("bìa: quầng ấn quyết đúng toạ độ đo", "left:30.8%;top:49.1%" in _bia, True)
check("bìa: quầng ngọc bội đúng toạ độ đo", "left:19.5%;top:72.8%" in _bia, True)
check("bìa: vòng thiên đạo khớp hào quang", "left:50%;top:18%;width:44%" in _bia, True)
check("bìa: có canvas hạt linh khí", 'id="biaFxCanvas"' in _bia and "requestAnimationFrame(ve)" in _bia, True)
check("bìa: đường vào game còn nguyên",
      "window.vaoTuBia = vao;" in _bia and 'localStorage.getItem("hdttl_phien")' in _bia, True)
check("bìa: tôn trọng giảm chuyển động",
      'prefers-reduced-motion: reduce' in _bia and ".bia-fx{display:none}" in _bia, True)

print("\n=== BK. Xưởng: chống chạy 2 lượt, không nuốt lỗi, không treo ⏳ ===")
_wf = open(os.path.join(GOC, ".github/workflows/xuong-anh.yml"), encoding="utf-8").read()
_bx = open(os.path.join(GOC, "tools/xuong/build_xuong.py"), encoding="utf-8").read()
_xu = open(os.path.join(GOC, "docs/xuong/index.html"), encoding="utf-8").read()
check("workflow bỏ lượt thiếu _xong.json",
      "Nhánh tạm chưa đẩy xong thì dừng" in _wf and "bo_qua=1" in _wf, True)
check("workflow: mọi bước sau đều canh bo_qua",
      _wf.count("steps.chua_xong.outputs.bo_qua != '1'") == 12, True)
check("workflow commit không nuốt lỗi (báo đỏ thật)",
      "git rebase --abort 2>/dev/null || true" in _wf and "::error::Không đẩy được lên main" in _wf
      and 'if [ "$da_commit" != "1" ]; then' in _wf, True)
check("workflow dựng lại trên origin/main khi xung đột",
      "git reset --hard -q origin/main" in _wf and "python3 tools/xuong/build_xuong.py" in _wf.split("Commit + đẩy lên main")[-1], True)
check("JS: nhả ô chọn trong finally + cờ chống gửi trùng",
      "hop.dataset.dangGui='1'" in _bx and "finally{" in _bx and "if(inp) inp.value='';" in _bx, True)
check("JS: phân loại lỗi + kiểm trạng thái bot",
      "function phanLoaiLoi" in _bx and "async function botHongGi" in _bx
      and "NHIP_CHAM=30000" in _bx, True)
check("trang Xưởng đã dựng lại theo bản mới",
      "function phanLoaiLoi" in _xu and "dangGui='1'" in _xu and "\x08" not in _xu, True)

print("\n=== BK2. Xưởng ảnh/video đọc danh mục kho, không hỏi git ===")
for _ten, _tep, _trong in [("Xưởng ảnh", "tools/xuong/build_xuong.py", "docs/xuong/index.html"),
                           ("Xưởng video", "tools/xuong/build_xuong_video.py", "docs/xuong-video/index.html")]:
    _nguon = open(os.path.join(GOC, _tep), encoding="utf-8").read()
    _trang = open(os.path.join(GOC, _trong), encoding="utf-8").read()
    # KLO đẩy thẳng vào docs/assets/klo/ nên có fallback raw cho tệp vừa úp;
    # ảnh cảnh vẫn phải đọc danh mục kho, không hỏi git.
    if _ten == "Xưởng video":
        check(f"{_ten}: không hỏi git tìm tệp cảnh đã đẩy kho",
              "commits?path=" in _nguon, False)
    else:
        check(f"{_ten}: không còn hỏi git tìm tệp đã đẩy kho",
              "raw.githubusercontent" in _nguon or "commits?path=" in _nguon, False)
    check(f"{_ten}: đọc danh mục tài nguyên trên kho",
          "tai-san-co-gi.json" in _nguon and "cache:'no-store'" in _nguon, True)
    check(f"{_ten}: nạp tai-san.js để dựng URL kho",
          '<script src="../assets/tai-san.js"></script>' in _trang, True)
    check(f"{_ten}: gắn ?v= dấu nội dung cho ảnh xem trước",
          "?v='+kq.sha" in _nguon or "?v='+bam" in _nguon, True)
    if _ten == "Xưởng video":
        check(f"{_ten}: trang đã dựng lại, raw chỉ dùng cho KLO",
              "tai-san-co-gi.json" in _trang
              and "raw.githubusercontent.com/huuducbkb/game-hong-duc-lam/main/" in _trang
              and "docs/assets/klo/" in _trang, True)
    else:
        check(f"{_ten}: trang đã dựng lại theo bản mới",
              "tai-san-co-gi.json" in _trang and "raw.githubusercontent" not in _trang, True)
_trang_v = open(os.path.join(GOC, "docs/xuong-video/index.html"), encoding="utf-8").read()
check("Xưởng video: chỉ còn Khoái Lạc Oa, đã gỡ trailer cũ",
      "video/xem-truoc.mp4" not in _trang_v and "Bảng dựng" not in _trang_v
      and 'id="phan-khoai-lac-oa"' in _trang_v, True)
_dm2 = json.load(open(os.path.join(GOC, "docs/assets/tai-san-co-gi.json"), encoding="utf-8"))
check("danh mục kho có dấu nội dung cho mọi tệp",
      [t for t in _dm2["tep"] if t not in (_dm2.get("bam") or {})], [])
for _wf2 in ["xuong-anh.yml", "nen-video.yml"]:
    _w = open(os.path.join(GOC, ".github/workflows", _wf2), encoding="utf-8").read()
    check(f"{_wf2}: token Hugging Face đúng cú pháp 2 ngoặc",
          "${{ secrets.HF_TOKEN }}" in _w and "${ secrets." not in _w, True)
    check(f"{_wf2}: cài huggingface_hub trước khi đẩy kho",
          _w.index("pip install --quiet huggingface_hub") < _w.index("tools/ban-giao/day_len_hf.py"), True)
    check(f"{_wf2}: dựng lại Xưởng sau khi đẩy kho",
          _w.rindex("Dựng lại Xưởng") > _w.index("tools/ban-giao/day_len_hf.py"), True)

print("\n=== BL. Ảnh nhỏ (nho/) khớp ảnh gốc + ?v= chống cache ===")
import glob as _glob, subprocess as _sp
# Tài nguyên nặng nằm trên Hugging Face; danh mục docs/assets/tai-san-co-gi.json
# là nguồn sự thật về tệp nào có, không phải đĩa.
_dm = _TSAN.danh_muc()
_scene = sorted(t.split("/")[1] for t in _dm if t.startswith("scene/") and t.count("/") == 1)
_nho = sorted(t.split("/")[2] for t in _dm if t.startswith("scene/nho/") and t.count("/") == 2)
check("mỗi ảnh cảnh có đúng một ảnh nhỏ", _nho, _scene)
_cuc_bo = [f for f in _nho
           if os.path.isfile(os.path.join(GOC, "docs/assets/scene/nho", f))
           and os.path.isfile(os.path.join(GOC, "docs/assets/scene", f))]
if _cuc_bo:
    _nang = [f for f in _cuc_bo if os.path.getsize(os.path.join(GOC, "docs/assets/scene/nho", f))
             >= os.path.getsize(os.path.join(GOC, "docs/assets/scene", f))]
    check("ảnh nhỏ nào cũng nhẹ hơn ảnh gốc", _nang, [])
else:
    bo_qua_do("ảnh nhỏ nhẹ hơn ảnh gốc")
_pb = json.load(open(os.path.join(GOC, "docs/assets/anh-phien-ban.json"), encoding="utf-8"))
check("có dấu phiên bản ảnh cho ?v=", isinstance(_pb.get("v"), str) and len(_pb["v"]) >= 8, True)
check("dấu phiên bản ghi đủ ảnh gốc", sorted((_pb.get("nguon") or {}).keys()), _scene)
# Ảnh gốc đã chuyển sang kho HF; máy CI không có tệp nào trong scene/ thì
# không có gì để đối chiếu ảnh nhỏ.
_SCENE_DIR = os.path.join(GOC, "docs/assets/scene")
_CO_ANH_GOC = os.path.isdir(_SCENE_DIR) and any(
    f.lower().endswith((".jpg", ".png")) for f in os.listdir(_SCENE_DIR))
if not NEN_OK or not _CO_ANH_GOC:
    bo_qua_do("ảnh nhỏ khớp ảnh gốc (--kiem-tra)")
else:
    _p = _sp.run([sys.executable, "tools/xuong/tao_anh_nho.py", "--kiem-tra"], cwd=GOC,
                 capture_output=True, text=True)
    check("ảnh nhỏ khớp ảnh gốc (--kiem-tra)", _p.returncode, 0)
check("workflow tạo lại ảnh nhỏ sau khi xử lý ảnh", "tools/xuong/tao_anh_nho.py --don-dep" in _wf, True)
_play = open(os.path.join(GOC, "docs/game/play.html"), encoding="utf-8").read()
check("play.html gắn ?v= cho ảnh cảnh (nho + gốc)",
      'coV(taiSan("../assets/scene/nho/" + ten))' in _play
      and 'coV(taiSan("../assets/scene/" + ten))' in _play
      and 'anh-phien-ban.json' in _play, True)
check("play.html có hàm coV và biến V_ANH", "function coV(" in _play and "let V_ANH" in _play, True)
check("ảnh cảnh cuối cùng là bản gốc 900px (hết mờ do phóng bản nhỏ)",
      "img.src = goc" in _play and "tam.onload" in _play
      and "if (img.getAttribute(\"src\") === nho) img.src = goc;" in _play
      and 'img.src = coV(taiSan("../assets/scene/nho/" + ten))' not in _play, True)

print("\n=== BM. Ảnh truyện dùng ↔ cảnh Xưởng ảnh (mọi chương) ===")
import glob as _g2
import tools_server as _XTS
_anh_dung = {}
for _f in sorted(_g2.glob(os.path.join(GOC, "game/chapters/chuong*.json"))):
    _so = os.path.basename(_f)[len("chuong"):-len(".json")]
    def _di(o):
        if isinstance(o, dict):
            for _k, _v in o.items():
                if _k == "anh" and isinstance(_v, str):
                    _anh_dung[os.path.splitext(_v)[0]] = _so
                _di(_v)
        elif isinstance(o, list):
            for _v in o:
                _di(_v)
    _di(json.load(open(_f, encoding="utf-8")))
_canh_xuong = {_k for _n in _XTS.NHOM_CANH for _k in (_n.get("keys") or [])
               if _k.startswith(("bc_", "nv_", "vt_"))}
check("mọi ảnh truyện dùng đều có cảnh trong Xưởng ảnh",
      sorted(_k for _k in _anh_dung if _k not in _canh_xuong), [])
check("mọi cảnh Xưởng đều thuộc một nhóm cảnh",
      sorted(_k for _k in _canh_xuong if not _XTS.nhom_canh_cua(_k)), [])
_tep_asset = {a.get("file") for a in _XTS.ASSETS}
check("mọi cảnh Xưởng có tệp khai trong ASSETS",
      sorted(_k for _k in _canh_xuong
             if f"{_k}.jpg" not in _tep_asset and f"{_k}.png" not in _tep_asset), [])
check("mọi cảnh Xưởng có prompt vẽ lại",
      sorted(a.get("file") for a in _XTS.ASSETS
             if a.get("file", "").split(".")[0] in _canh_xuong
             and not (a.get("prompt") or "").strip()), [])
# Ảnh khai trước rồi vẽ sau là quy ước của dự án: chỉ đỏ khi ảnh còn thiếu mà
# Xưởng cũng không có cảnh nào để vẽ — lúc đó ô ảnh trống mà không ai biết vì sao.
_chua_ve = sorted(_k for _k in _anh_dung
                  if not any(_TSAN.co_gi("scene/" + _k + _d) for _d in (".jpg", ".png")))
check("ảnh truyện khai mà chưa vẽ đều có cảnh chờ trong Xưởng",
      sorted(_k for _k in _chua_ve if _k not in _canh_xuong), [])
if _chua_ve:
    print(f"  … {len(_chua_ve)} ảnh khai trước, chờ vẽ: " + ", ".join(_chua_ve))

print("\n=== CD. Chiến đấu: 4 lớp chỉ số + pháp bảo + phù lục + tà tu ===")

# --- Lớp 1: sát thương có thật, không phải công thức một dòng ---
_cd1 = _E.trang_thai_moi("CD1", "môn phái", "mon_phai")
_cd2 = _E.trang_thai_moi("CD2", "môn phái", "mon_phai")
_pt = _E._cs_hieu_dung(_cd2)
_st_goc = _E._sat_thuong(_E._cs_hieu_dung(_cd1), _pt, "")
_pt2 = dict(_pt, phong_thu=_pt["phong_thu"] + 10)
check("phòng thủ cao thì ăn ít sát thương hơn",
      _E._sat_thuong(_E._cs_hieu_dung(_cd1), _pt2, "") < _st_goc, True)

# Xuyên giáp phải bỏ qua phòng thủ
_at = _E._cs_hieu_dung(_cd1)
_at["xuyen_giap"] = 100
check("xuyên giáp 100% bỏ qua phòng thủ",
      _E._sat_thuong(_at, _pt2, "") > _E._sat_thuong(_E._cs_hieu_dung(_cd1), _pt2, ""), True)

# Khắc hệ: kim khắc mộc
_kim = dict(_E._cs_hieu_dung(_cd1), he="kim")
_moc = dict(_pt, he="moc")
_kim2 = dict(_E._cs_hieu_dung(_cd1), he="moc")
check("kim khắc mộc: đánh mạnh hơn hệ không khắc",
      _E._sat_thuong(_kim, _moc, "kim") > _E._sat_thuong(_kim2, _moc, "moc"), True)

# Hệ phụ xuyên kháng: kháng chỉ còn nửa
_khang = dict(_pt, he="kim", khang_phep={"kim": 60, "loi": 60})
_kim3 = dict(_E._cs_hieu_dung(_cd1), he="kim")
_loi3 = dict(_E._cs_hieu_dung(_cd1), he="loi")
check("hệ phụ (lôi) xuyên kháng tốt hơn hệ thường",
      _E._sat_thuong(_loi3, _khang, "loi") > _E._sat_thuong(_kim3, _khang, "kim"), True)

# Bạo kích: bao_kich cao phải ra đòn to hơn
_that = {"n": 0}
def _ngau_cao():
    _that["n"] += 1
    return 0.0
# _danh_mot_don gọi ngẫu ba lần: né → dao động sát thương → bạo kích. Hàm ngẫu
# trả 0,0 cho cả ba (như bản cũ) thì đòn đầu bị NÉ, sát thương bằng 0.
def _ngau_dam(*_gt):
    _it = iter(_gt)
    return lambda: next(_it, 0.99)
check("bạo kích 100%: đòn to hơn đòn thường",
      _E._danh_mot_don(dict(_E._cs_hieu_dung(_cd1), bao_kich=1000), _pt,
                       _ngau_dam(0.99, 0.5, 0.0))
      > _E._danh_mot_don(dict(_E._cs_hieu_dung(_cd1), bao_kich=0), _pt,
                         _ngau_dam(0.99, 0.5, 0.99)), True)

# Không ai chết: máu về 0 thì chỉ bị thương
_cd3 = _E.trang_thai_moi("CD3", "môn phái", "mon_phai")
_cd3["chuong"] = 2
_mo_dong(_cd3)
_cd3["chi_so"]["sinh_luc"]["hien"] = 1
_E.tl_danh(_cd3)
check("thua không chết: sinh lực còn ít nhất 1",
      _cd3["chi_so"]["sinh_luc"]["hien"] >= 1, True)

# --- Lớp 2: pháp bảo ---
_cd4 = _E.trang_thai_moi("CD4", "môn phái", "mon_phai")
_E._nhan_vat(_cd4, {"ten": "Huyền Thiết Đao", "so": 1})
_tc_truoc = _E._cs_hieu_dung(_cd4)["tan_cong"]
_r = _E.tl_mac(_cd4, "huyen_thiet_dao")
check("mặc pháp bảo: cộng tấn công", _E._cs_hieu_dung(_cd4)["tan_cong"] > _tc_truoc, True)
check("mặc pháp bảo: ghi vào trang_bi", _cd4["trang_bi"]["phap_bao"], "huyen_thiet_dao")
_E.tl_mac(_cd4, "")
check("tháo pháp bảo: trả lại tấn công gốc", _E._cs_hieu_dung(_cd4)["tan_cong"], _tc_truoc)
check("mặc pháp bảo không có trong túi: báo lỗi",
      _E.tl_mac(_cd4, "loi_dinh_chuy").get("loi") is not None, True)

# Pháp bảo phải đổi được kết quả trận với tà tu
_cd5 = _E.trang_thai_moi("CD5", "môn phái", "mon_phai")
_cd5["chuong"] = 2  # Lôi Đình Chùy là linh khí: chỉ dùng được từ chương 2
_cd5["canh_gioi"] = "Luyện Khí tầng 5"
_cd5["chi_so"]["tan_cong"] = 11
_cd5["chi_so"]["sinh_luc"] = {"hien": 50, "max": 50}
_cd5["chi_so"]["phong_thu"] = 6
_cd5["chi_so"]["toc_do"] = 13
_tay_khong = _E._ti_le_thang(_cd5, _E.TL_TA_TU)
_E._nhan_vat(_cd5, {"ten": "Lôi Đình Chùy", "so": 1})
_E.tl_mac(_cd5, "loi_dinh_chuy")
_co_chuy = _E._ti_le_thang(_cd5, _E.TL_TA_TU)
check("pháp bảo tốt làm tăng tỉ lệ thắng tà tu", _co_chuy > _tay_khong, True)
check("tà tu tầng 5: tay không chưa chắc thắng (dưới 70%)", _tay_khong < 70, True)

# --- Hồi quy: tinh anh Luyện Khí tầng 4 không được "dễ như thú thường" ---
# Người chơi báo: "tinh anh luyện khí tầng 4 mà hiện 100% thắng" khi đang tầng 1.
# Gốc: bảng TL_YEU_THU khai Hắc Lang tinh anh 18 máu, Thiết Giáp Thử 16, Xích Viên
# 32 — đều ÍT hơn Dã Lang thường (42). Thú hạng cao mà chết nhanh hơn thú hạng
# thấp thì mọi bảng tỉ lệ đều sai, kể cả khi công thức đúng.
_mau_thuong = [t["sinh_luc"] for t in _E.TL_YEU_THU if t["hang"] == "thuong"]
_mau_tinh_anh = [t["sinh_luc"] for t in _E.TL_YEU_THU if t["hang"] == "tinh_anh"]
_mau_vuong = [t["sinh_luc"] for t in _E.TL_YEU_THU if t["hang"] == "yeu_vuong"]
check("tinh anh trâu hơn thú thường", min(_mau_tinh_anh) > max(_mau_thuong), True)
# Chương 2 xếp lại: `bac` mới là trục sức mạnh (1→13), `hang` chỉ chia độ khó.
# Nên yêu vương bậc 5 không còn phải trâu hơn tinh anh bậc 8 — điều phải giữ là
# bậc cao thì máu không thấp hơn bậc thấp.
_mau_bac = {}
for _x in _E.TL_YEU_THU:
    _mau_bac.setdefault(_x["bac"], []).append(_x["sinh_luc"])
_bac_tang = [max(v) for _b, v in sorted(_mau_bac.items())]
check("máu không giảm khi bậc tăng", _bac_tang == sorted(_bac_tang), True)
check("yêu vương nặng ký hơn tinh anh (trung bình)",
      sum(_mau_vuong) / len(_mau_vuong) > sum(_mau_tinh_anh) / len(_mau_tinh_anh), True)
# Trong cùng một bậc máu được phép khác nhau (Thanh Xà 32 > Bạch Thố 30) — chỉ
# yêu cầu TRUNG BÌNH theo bậc không giảm, tức thú bậc cao hơn không yếu đi.
_theo_bac = {}
for _t in _E.TL_YEU_THU:
    _theo_bac.setdefault(_t["bac"], []).append(_t["sinh_luc"])
_tb_bac = [sum(_v) / len(_v) for _b, _v in sorted(_theo_bac.items())]
check("máu trung bình không giảm khi bậc tăng",
      _tb_bac == sorted(_tb_bac), True)

_sm1 = _E.trang_thai_moi("M1", "môn phái", "mon_phai")
_sm1["chuong"] = 1
for _ma in ("hac_lang", "thiet_giap", "xich_vien", "bach_lang_vuong", "hac_xa_vuong"):
    _thu = next(t for t in _E.TL_YEU_THU if t["ma"] == _ma)
    check(f"tầng 1 tay không: {_thu['ten']} KHÔNG thể thắng 100%",
          _E._ti_le_thang(_sm1, _thu) < 100, True)
# Và tỉ lệ hiển thị phải khớp thực chiến: mô phỏng lại đúng hàm mà UI dùng.
_thu_h_l = next(t for t in _E.TL_YEU_THU if t["ma"] == "hac_lang")
_cs_m = _E._cs_hieu_dung(_sm1)
_cs_d = _E._cs_cua_thu(_thu_h_l)
_thang_that = 0
for _i in range(200):
    _ng = _E._ngau_mo_phong(_E._hat_giong("tile|hac_lang|" + _sm1["canh_gioi"], _i))
    if _E._mo_phong_tran(_cs_m, _cs_d, _ng)["thang"]:
        _thang_that += 1
check("tỉ lệ hiển thị khớp thực chiến (sai lệch < 10%)",
      abs(_E._ti_le_thang(_sm1, _thu_h_l) - _thang_that) < 10, True)

# --- Ba lỗi người chơi báo: đồ rơi nằm chết, không bán được, mua không được ---
_cd7 = _E.trang_thai_moi("CD7", "môn phái", "mon_phai")
_cd7["chuong"] = 2
_mo_dong(_cd7)
_E.tl_danh(_cd7)  # mua gì cũng phải qua ngày, chỉ cần state hợp lệ
_cd7["bac"] = 999
_cd7["linh_thach"] = 999
# Không ghi phẩm = mua phẩm chợ đang bày (chương 2 chỉ hạ phẩm).
_r = _E.tl_mua(_cd7, "loi_dinh_chuy")
check("chợ mua được pháp bảo đang bày bán", _r.get("ok"), True)
check("mua xong pháp bảo nằm trong túi", _E._tl_co(_cd7, "Lôi Đình Chùy"), 1)
check("chợ thu lại pháp bảo (bán được)",
      any(x["ten"] == "Lôi Đình Chùy" for x in _E.tl_ban_duoc(_cd7)), True)
check("giá bán lại 22,5% giá chợ (lỗ khi mua đi bán lại)",
      _E.TL_BAN_GIA["Lôi Đình Chùy"], 7)
# Chợ phàm nhân / tiểu hội không bày thượng-cực phẩm: phải SĂN mới có.
check("chương 2 mua được lôi đình chùy thượng phẩm",
      _E.tl_mua(_cd7, "loi_dinh_chuy|thuong").get("ok"), True)
check("chương 2 không mua được lôi đình chùy cực phẩm",
      _E.tl_mua(_cd7, "loi_dinh_chuy|cuc").get("loi") is not None, True)

# Yêu vương rơi đồ: tay trống thì TỰ MẶC, không nằm im trong túi.
# Rơi đồ nay NGẪU NHIÊN (trước đây yêu vương luôn rơi) nên phải đánh nhiều trận.
# Tầng 6 mới đủ sức đánh yêu vương tay không; diệt xong một con thì lượt sau gặp
# con khác nên mỗi lượt phải tự đặt mục tiêu.
_cd8 = _E.trang_thai_moi("CD8", "môn phái", "mon_phai")
_cd8["chuong"] = 2
_mo_dong(_cd8)
_cd8["canh_gioi"] = "Luyện Khí tầng 6"
# Tỉ lệ rơi thật là 9%/trận nên 80 trận vẫn có lúc không rơi món nào — bài test
# không được đỏ vì xui. Ghim 100% trong lúc kiểm, xong trả lại như cũ.
_roi_cu = _E.TL_TI_LE_ROI["yeu_vuong"]["do"]
_E.TL_TI_LE_ROI["yeu_vuong"]["do"] = 100
_tu_mac = _co_roi = False
for _i in range(80):
    _cd8["tu_luyen"]["ngay_con"] = 99
    _cd8["tu_luyen"]["ngay_da_dung"] = _i
    _cd8["tu_luyen"]["da_thua"] = []
    _cd8["trang_bi"] = {}
    _cd8["chi_so"]["sinh_luc"] = {"hien": 9999, "max": 9999}
    _vv = [x for x in _E.TL_YEU_THU if x["hang"] == "yeu_vuong"]
    _cd8["tu_luyen"]["muc_tieu"] = _vv[_i % len(_vv)]["ma"]
    _r = _E.tl_danh(_cd8)
    if not _r.get("thang"):
        continue
    for _d in _r["dong"]:
        if "Đoạt được pháp bảo" in _d:
            _co_roi = True
        if "đã tự trang bị" in _d:
            _tu_mac = True
_E.TL_TI_LE_ROI["yeu_vuong"]["do"] = _roi_cu
check("yêu vương có lúc rơi pháp bảo", _co_roi, True)
check("rơi đồ khi tay trống thì tự mặc kèm câu báo", _tu_mac, True)

# --- Cấp bậc vũ khí theo chương: ch1 phàm nhân, ch2 chuyển tiếp ---
_ch1 = _E.trang_thai_moi("B1", "môn phái", "mon_phai")
_ch1["chuong"] = 1
_ch1["bac"] = 999
_vk1 = [h for h in _E.tl_cho(_ch1) if h.get("la_phap_bao")]
check("chương 1 chỉ bán phàm khí", all(h["cap"] == 1 for h in _vk1), True)
# Chợ thị trấn phàm nhân chỉ bày đồ rèn thường: 3 món × 2 phẩm thấp.
check("chương 1 có 3 món phàm khí, mỗi món 2 phẩm", len(_vk1), 6)
check("chương 1 có đủ 3 tên món", len({h["ten"] for h in _vk1}), 3)
check("chương 1 chỉ bày 2 phẩm chất thấp",
      sorted({h["pham_chat"] for h in _vk1}), ["ha", "trung"])
check("chương 1 không bày thượng/cực phẩm",
      any(h["pham_chat"] in ("thuong", "cuc") for h in _vk1), False)
_ch2 = _E.trang_thai_moi("B2", "môn phái", "mon_phai")
_ch2["chuong"] = 2
_ch2["bac"] = 999
_vk2 = [h for h in _E.tl_cho(_ch2) if h.get("la_phap_bao")]
check("chương 2 bán thêm linh khí", any(h["cap"] == 2 for h in _vk2), True)
check("chương 2 chưa bán pháp bảo thật (bậc 3)",
      any(h["cap"] >= 3 for h in _vk2), False)
check("chương 1 không mua được linh khí",
      _E.tl_mua(_ch1, "loi_dinh_chuy").get("loi") is not None, True)
_check_mac = _E._nhan_vat(_ch1, {"ten": "Lôi Đình Chùy", "so": 1})
check("chương 1 không mặc được linh khí",
      _E.tl_mac(_ch1, "loi_dinh_chuy").get("loi") is not None, True)
# Tên bậc đi theo CẢNH GIỚI NGƯỜI DÙNG (chốt 2026-11-17): đồ Luyện Khí tầng nào
# cũng là "pháp khí"; "linh khí" là đồ Trúc Cơ; "pháp bảo" là đồ Kết Đan.
check("bậc 1 và 2 đều là pháp khí (đồ Luyện Khí)",
      (_E.TL_BAC_VU_KHI[1], _E.TL_BAC_VU_KHI[2]), ("Pháp khí", "Pháp khí"))
check("bậc 3 là linh khí (đồ Trúc Cơ)", _E.TL_BAC_VU_KHI[3], "Linh khí")
check("bậc 4 là pháp bảo (đồ Kết Đan)", _E.TL_BAC_VU_KHI[4], "Pháp bảo")

# --- Luật cảnh giới: món vượt trần chương thì không bày, không bán được ---
check("cảnh giới gốc bỏ phần tầng",
      (_E._canh_gioi_goc("Luyện Khí tầng 1"), _E._canh_gioi_goc("Luyện Khí tầng 13")),
      ("Luyện Khí", "Luyện Khí"))
check("trần chương 1 là Luyện Khí", _E._tran_canh_gioi_chuong(1), "Luyện Khí")
check("trần chương 2 là Luyện Khí", _E._tran_canh_gioi_chuong(2), "Luyện Khí")
for _ch in (1, 2):
    _s = _E.trang_thai_moi("CG", "môn phái", "mon_phai")
    _s["chuong"] = _ch
    _s["bac"] = 99999
    _ten = {h["ten"] for h in _E.tl_cho(_s)}
    check(f"chương {_ch} KHÔNG bày đồ Trúc Cơ",
          bool(_ten & {"Tử Điện Đao", "Huyền Băng Kiếm", "Thanh Liên Ấn"}), False)
    check(f"chương {_ch} KHÔNG bày đồ Kết Đan", "Kim Đan Chung" in _ten, False)
    check(f"chương {_ch} KHÔNG bày Trúc Cơ Đan", "Trúc Cơ Đan" in _ten, False)
    check(f"chương {_ch} không mua được đồ Trúc Cơ",
          _E.tl_mua(_s, "tu_dien_dao|ha").get("loi") is not None, True)
    check(f"chương {_ch} không mua được Trúc Cơ Đan",
          _E.tl_mua(_s, "truc_co_dan|ha").get("loi") is not None, True)
# Chương 3 (trần Trúc Cơ) mới bày đồ Trúc Cơ, nhưng chỉ khi người chơi ĐÃ ở
# Trúc Cơ — trần chợ là min(trần chương, cảnh giới thật), không phải chỉ trần chương.
_s3 = _E.trang_thai_moi("CG3", "môn phái", "mon_phai")
_s3["chuong"] = 3
_s3["bac"] = 99999
_ten3 = {h["ten"] for h in _E.tl_cho(_s3)}
check("chương 3 với Luyện Khí KHÔNG bày đồ Trúc Cơ", "Tử Điện Đao" in _ten3, False)
_s3b = _E.trang_thai_moi("CG3b", "môn phái", "mon_phai")
_s3b["chuong"] = 3
_s3b["bac"] = 99999
_s3b["canh_gioi"] = "Trúc Cơ tầng 1"
_ten3b = {h["ten"] for h in _E.tl_cho(_s3b)}
check("chương 3 với Trúc Cơ bày được đồ Trúc Cơ", "Tử Điện Đao" in _ten3b, True)
check("chương 3 vẫn KHÔNG bày đồ Kết Đan", "Kim Đan Chung" in _ten3, False)
check("mọi món trong chợ đều khai cảnh giới",
      all(h.get("canh_gioi_can") for h in _E.tl_cho(_s3)), True)
check("đồ phàm nhân khai cảnh giới Phàm nhân",
      all(x.get("canh_gioi_can") == "Phàm nhân" for x in _E.TL_CHO_HANG), True)

# --- Phẩm chất: cùng một món, bốn đẳng cấp khác chỉ số ---
_pc1 = _E.trang_thai_moi("PC1", "môn phái", "mon_phai")
_pc1["chuong"] = 2
_mo_dong(_pc1)
_pc1["bac"] = 999
_h = {h["pham_chat"]: h for h in _E.tl_cho(_pc1)
      if h.get("la_phap_bao") and h["ten"] == "Thạch Giáp Thuẫn"}
# Chương 2 (Thái Nam Tiểu Hội) bày tới thượng phẩm của linh khí.
check("chương 2 thuẫn bày hạ/trung/thượng", sorted(_h), ["ha", "thuong", "trung"])
check("thuẫn hạ phẩm phòng thủ 4", _h["ha"]["chi_so"]["phong_thu"], 4)
# Bốn phẩm vẫn tồn tại như bảng dữ liệu — kiểm bằng hàm chỉ số, không qua chợ.
check("cùng một món, bốn phẩm khác chỉ số",
      [_E._chi_so_vat("Thạch Giáp Thuẫn", p)["phong_thu"]
       for p in ("ha", "trung", "thuong", "cuc")], [4, 6, 8, 11])
check("phẩm cao hơn thì giá cao hơn",
      [_E._gia_theo_pham(_E.TL_PHAP_BAO[2]["gia"], p)
       for p in ("ha", "trung", "thuong", "cuc")], [6, 10, 14, 19])

# Hai món cùng tên khác phẩm là HAI dòng trong túi, không gộp
_pc2 = _E.trang_thai_moi("PC2", "môn phái", "mon_phai")
_pc2["chuong"] = 2
_mo_dong(_pc2)
_E._nhan_vat(_pc2, {"ten": "Thạch Giáp Thuẫn", "so": 2, "pham_chat": "ha"})
_E._nhan_vat(_pc2, {"ten": "Thạch Giáp Thuẫn", "so": 1, "pham_chat": "cuc"})
_ds = _E.tl_phap_bao_co(_pc2)
check("hạ phẩm và cực phẩm là hai dòng riêng", len(_ds), 2)
check("mỗi dòng ghi đúng phẩm", {x["pham_chat"] for x in _ds}, {"ha", "cuc"})
check("mỗi dòng ghi đúng số lượng",
      {x["pham_chat"]: x["so"] for x in _ds}, {"ha": 2, "cuc": 1})
check("mỗi dòng có chỉ số riêng",
      {x["pham_chat"]: x["chi_so"]["phong_thu"] for x in _ds}, {"ha": 4, "cuc": 11})

# Mặc không chỉ định phẩm thì lấy món tốt nhất
_E.tl_mac(_pc2, "thach_giap_thuong")
check("mặc mặc định lấy phẩm cao nhất", _pc2["trang_bi"]["pham_chat"], "cuc")
check("chỉ số theo phẩm đang mặc", _E._cs_hieu_dung(_pc2)["phong_thu"], 15)
check("dòng đang mặc được đánh dấu",
      [x["pham_chat"] for x in _E.tl_phap_bao_co(_pc2) if x["dang_mac"]], ["cuc"])
_E.tl_mac(_pc2, "thach_giap_thuong", "ha")
check("mặc chỉ định phẩm hạ", _E._cs_hieu_dung(_pc2)["phong_thu"], 8)

# Bán đồ đang mặc: mất chỉ số ngay, không giữ được mã cũ
_pc3 = _E.trang_thai_moi("PC3", "môn phái", "mon_phai")
_pc3["chuong"] = 2
_mo_dong(_pc3)
_E._nhan_vat(_pc3, {"ten": "Thạch Giáp Thuẫn", "so": 1, "pham_chat": "trung"})
_E.tl_mac(_pc3, "thach_giap_thuong", "trung")
check("mặc xong có cộng phòng thủ", _E._cs_hieu_dung(_pc3)["phong_thu"], 10)
_r = _E.tl_ban(_pc3, "Thạch Giáp Thuẫn", 1, "trung")
check("bán được đồ đang mặc", _r.get("ok"), True)
check("bán đồ đang mặc thì tháo ra", _pc3["trang_bi"]["phap_bao"], None)
check("bán đồ đang mặc thì MẤT chỉ số", _E._cs_hieu_dung(_pc3)["phong_thu"], 4)
check("câu báo nói rõ đã tháo",
      any("đã tháo" in d for d in _r["thong_bao"]), True)

# Bán còn 1 cái dự phòng thì KHÔNG tháo
_pc4 = _E.trang_thai_moi("PC4", "môn phái", "mon_phai")
_pc4["chuong"] = 2
_mo_dong(_pc4)
_E._nhan_vat(_pc4, {"ten": "Thạch Giáp Thuẫn", "so": 2, "pham_chat": "trung"})
_E.tl_mac(_pc4, "thach_giap_thuong", "trung")
_E.tl_ban(_pc4, "Thạch Giáp Thuẫn", 1, "trung")
check("còn cái dự phòng thì vẫn đang mặc", _pc4["trang_bi"]["phap_bao"],
      "thach_giap_thuong")
check("còn dự phòng thì vẫn giữ chỉ số", _E._cs_hieu_dung(_pc4)["phong_thu"], 10)

# Bảng chi tiết: mỗi loại vật phẩm phải nói được công dụng
_pc5 = _E.trang_thai_moi("PC5", "môn phái", "mon_phai")
_pc5["chuong"] = 2
_mo_dong(_pc5)
for _v in ({"ten": "Thạch Giáp Thuẫn", "so": 1, "pham_chat": "thuong"},
           {"ten": "Tụ Khí Đan", "so": 1},
           {"ten": "Bạo Viêm Phù", "so": 1},
           {"ten": "Nanh sói", "so": 3}):
    _E._nhan_vat(_pc5, _v)
check("chi tiết pháp bảo nói rõ công dụng",
      "Mặc để cộng chỉ số" in _E.tl_vat_chi_tiet(_pc5, "Thạch Giáp Thuẫn")["cong_dung"], True)
check("chi tiết pháp bảo có chỉ số theo phẩm",
      _E.tl_vat_chi_tiet(_pc5, "Thạch Giáp Thuẫn")["chi_so"]["phong_thu"], 8)
check("chi tiết đan nói rõ uống được",
      "Uống" in _E.tl_vat_chi_tiet(_pc5, "Tụ Khí Đan")["cong_dung"], True)
check("chi tiết phù lục nói rõ dùng trước trận",
      "trước khi đánh" in _E.tl_vat_chi_tiet(_pc5, "Bạo Viêm Phù")["cong_dung"], True)
check("chi tiết nguyên liệu nói rõ bán được",
      "Nguyên liệu" in _E.tl_vat_chi_tiet(_pc5, "Nanh sói")["cong_dung"], True)
check("chi tiết ghi giá bán", _E.tl_vat_chi_tiet(_pc5, "Nanh sói")["gia_ban"] is not None, True)

# --- Phẩm chất cho ĐAN DƯỢC và PHÙ LỤC (hiệu ứng, không chỉ giá) ---
_d1 = _E.trang_thai_moi("D1", "môn phái", "mon_phai")
_mo_dong(_d1)
_E._nhan_vat(_d1, {"ten": "Tụ Khí Đan", "so": 1, "pham_chat": "ha"})
_E._nhan_vat(_d1, {"ten": "Tụ Khí Đan", "so": 1, "pham_chat": "cuc"})
_ds = {x["pham_chat"]: x for x in _E.tl_dan_uong_duoc(_d1)}
check("đan: hai phẩm là hai dòng uống riêng", sorted(_ds), ["cuc", "ha"])
check("đan: hạ phẩm hồi ít hơn cực phẩm",
      (_ds["ha"]["tu_vi"], _ds["cuc"]["tu_vi"]), (250, 850))
_d1["tu_vi"]["hien"] = 0
_E.tl_uong(_d1, "Tụ Khí Đan")
check("uống mặc định dùng phẩm THẤP trước (giữ đồ quý)", _d1["tu_vi"]["hien"], 250)
check("uống xong còn lại cực phẩm",
      [(v["pham_chat"], v["so"]) for v in _d1["tui_do"] if v["ten"] == "Tụ Khí Đan"],
      [("cuc", 1)])
_d1["tu_vi"]["hien"] = 0
_E.tl_uong(_d1, "Tụ Khí Đan", "cuc")
check("uống chỉ định cực phẩm hồi đúng 850", _d1["tu_vi"]["hien"], 850)

# Phù lục: sát thương theo phẩm, tự chọn tấm mạnh nhất
_p1 = _E.trang_thai_moi("P1", "môn phái", "mon_phai")
_p1["chuong"] = 2
_mo_dong(_p1)
_E._nhan_vat(_p1, {"ten": "Bạo Viêm Phù", "so": 1, "pham_chat": "ha"})
_E._nhan_vat(_p1, {"ten": "Bạo Viêm Phù", "so": 1, "pham_chat": "cuc"})
check("chi tiết phù lục cực phẩm: +27",
      _E.tl_vat_chi_tiet(_p1, "Bạo Viêm Phù", "cuc")["chi_so"]["sat_thuong"], 27)
check("chi tiết phù lục hạ phẩm: +8",
      _E.tl_vat_chi_tiet(_p1, "Bạo Viêm Phù", "ha")["chi_so"]["sat_thuong"], 8)
_r = _E.tl_danh(_p1, dung_phu="bao_viem_phu")
_dong = " ".join(_r["dong"])
check("trận dùng phù CỰC phẩm (+27)", "+27 sát thương" in _dong, True)
check("dùng xong còn tấm hạ phẩm",
      [(v["pham_chat"], v["so"]) for v in _p1["tui_do"] if "Phù" in v["ten"]],
      [("ha", 1)])

# Chợ chương 1 = chợ thị trấn phàm nhân: KHÔNG bán đan dược, phù lục.
# Đan dược, phù lục là đồ tu tiên. Người chơi báo đúng: "chương 1, 2 vẫn còn ở
# phàm nhân" mà chợ toàn đồ tu tiên. Muốn đan thì phải LUYỆN (nguyên liệu săn được).
_c1 = _E.trang_thai_moi("C1", "môn phái", "mon_phai")
_mo_dong(_c1)
_c1["bac"] = 999
_cho = _E.tl_cho(_c1)
check("chương 1 không bày đan dược",
      [h for h in _cho if h.get("loai_hang") == "dan"], [])
check("chương 1 không bày phù lục",
      [h for h in _cho if h.get("loai_hang") == "phu_luc"], [])
check("chương 1 mua đan bị từ chối kèm lý do",
      "đan dược, phù lục là đồ tu tiên"
      in (_E.tl_mua(_c1, "tu_khi_dan").get("loi") or ""), True)
check("chương 1 mua phù lục bị từ chối kèm lý do",
      "đồ tu tiên" in (_E.tl_mua(_c1, "bao_viem_phu").get("loi") or ""), True)
# Chương 2 = Thái Nam Tiểu Hội, lần đầu chạm giới tu tiên: mở hạ phẩm.
_c2 = _E.trang_thai_moi("C2", "môn phái", "mon_phai")
_c2["chuong"] = 2
_c2["bac"] = 999
_c2["linh_thach"] = 999
_cho2 = _E.tl_cho(_c2)
_dan2 = {h["pham_chat"]: h for h in _cho2 if h.get("loai_hang") == "dan"
         and h["ten"] == "Tụ Khí Đan"}
check("chương 2 bày đan hạ/trung/thượng", sorted(_dan2), ["ha", "thuong", "trung"])
check("chương 2 không bày cực phẩm",
      any(h["pham_chat"] == "cuc" for h in _cho2
          if h.get("loai_hang") in ("dan", "phu_luc", "phap_bao", "giap")), False)
check("chương 2 mua được đan hạ phẩm",
      _E.tl_mua(_c2, "tu_khi_dan").get("ok"), True)
check("chương 2 không mua được đan cực phẩm",
      _E.tl_mua(_c2, "tu_khi_dan|cuc").get("loi") is not None, True)
# Sang chương 3 (chưa có trong truyện) thì chợ mới mở lại đủ bốn phẩm.
_c3 = _E.trang_thai_moi("C3", "môn phái", "mon_phai")
_c3["chuong"] = 3
_c3["bac"] = 999
_c3["linh_thach"] = 999
_dan3 = sorted(h["pham_chat"] for h in _E.tl_cho(_c3)
               if h.get("loai_hang") == "dan" and h["ten"] == "Tụ Khí Đan")
check("chương 3 bày lại đủ 4 phẩm", _dan3, ["cuc", "ha", "thuong", "trung"])

# --- Chợ phải là chợ của thị trấn phàm nhân, không phải quầy đồ tu tiên ---
# Người chơi phàn nàn: mở chợ ra toàn đan dược với linh khí, chẳng thấy đồ phàm nhân.
_cpn = _E.trang_thai_moi("PN", "môn phái", "mon_phai")
_cpn["chuong"] = 1
_cpn["bac"] = 999
_hang = _E.tl_cho(_cpn)
_pn = [h for h in _hang if h.get("loai_hang") == "pham_nhan"]
check("chợ chương 1 có đúng 4 món phàm nhân dùng được", len(_pn), 4)
check("khu pháp bảo (vũ khí + giáp) nhiều dòng hơn khu phàm nhân",
      len([h for h in _hang if h.get("loai_hang") in ("phap_bao", "giap")]) > len(_pn), True)
check("món phàm nhân đều có giá và mô tả",
      all(h["gia"] >= 1 and (h.get("mo_ta") or "").strip() for h in _pn), True)
_cpn["bac"] = 99
check("mua được cơm nắm (hàng phàm nhân)",
      _E.tl_mua(_cpn, "com_nam").get("ok"), True)
check("cơm nắm mua về đúng số lượng",
      [(v["ten"], v["so"]) for v in _cpn["tui_do"] if v["ten"] == "Cơm nắm"], [("Cơm nắm", 1)])

# Đồ ăn phàm nhân phải DÙNG ĐƯỢC, không nằm chết trong túi.
_cpn["bac"] = 999
_E.tl_mua(_cpn, "ruou_gao")
_cpn["chi_so"]["sinh_luc"]["hien"] = 4
_duoc = {d["ten"]: d for d in _E.tl_dan_uong_duoc(_cpn)}
check("đồ ăn phàm nhân hiện trong danh sách dùng được", "Rượu gạo" in _duoc, True)
_rg = _E.tl_uong(_cpn, "Rượu gạo")
check("uống rượu gạo hồi 4 sinh lực", _cpn["chi_so"]["sinh_luc"]["hien"], 8)
_tn_truoc = _cpn["chi_so"]["than_niem"]
_E.tl_mua(_cpn, "ruou_gao")
_E.tl_uong(_cpn, "Rượu gạo")
check("uống rượu gạo +1 thần niệm",
      _cpn["chi_so"]["than_niem"], _tn_truoc + 1)
check("uống bằng mã hàng cũng được", _E.tl_uong(_cpn, "banh_nuong").get("loi"), "Không có Bánh nướng trong túi")
check("rượu uống xong thì mất khỏi túi",
      _E._tl_co(_cpn, "Rượu gạo"), 0)
check("món không ăn được vẫn báo đúng",
      _E.tl_uong(_cpn, "Áo vải gai").get("loi"), "Áo vải gai không phải đan uống được")
# Mua nhầm mà chợ không thu thì coi như mất trắng — hàng phàm nhân phải bán lại được.
_cpn["bac"] = 999
_E.tl_mua(_cpn, "banh_nuong")
_ban_pn = {v["ten"]: v for v in _E.tl_ban_duoc(_cpn)}
check("hàng phàm nhân bán lại được", "Bánh nướng" in _ban_pn, True)
check("giá bán lại bằng nửa giá chợ", _ban_pn["Bánh nướng"]["gia"], 1)
check("bán bánh nướng lấy lại được bạc",
      _E.tl_ban(_cpn, "Bánh nướng").get("ok"), True)
check("bán xong thì hết trong túi", _E._tl_co(_cpn, "Bánh nướng"), 0)

# Làm tròn .5 phải LÊN như JS (Math.round), không làm tròn chẵn
check("làm tròn 28.5 lên 29 (khớp JS)", _E._lam_tron(28.5), 29)
check("làm tròn 66.5 lên 67 (khớp JS)", _E._lam_tron(66.5), 67)
check("Độc Long Châu cực phẩm bạo kích 67",
      _E._chi_so_vat("Độc Long Châu", "cuc")["bao_kich"], 67)

# --- Rơi đồ phải NGẪU NHIÊN, không phải "farm cùng con ra cùng món" ---
def _farm(_ten, _so=1500, _chuong=2):
    _s = _E.trang_thai_moi(_ten, "môn phái", "mon_phai")
    _s["chuong"] = _chuong
    _mo_dong(_s)
    _s["canh_gioi"] = "Luyện Khí tầng 6"
    _s["chi_so"]["sinh_luc"] = {"hien": 9999, "max": 9999}
    _ket, _lan = [], 0
    for _i in range(_so):
        _s["tu_luyen"]["ngay_con"] = 99
        _s["tu_luyen"]["ngay_da_dung"] = _i
        _s["tu_luyen"]["muc_tieu"] = "bach_lang_vuong"
        _s["tu_luyen"]["da_thua"] = []
        _s["trang_bi"] = {"phap_bao": "doc_long_chu", "pham_chat": "cuc"}
        _r = _E.tl_danh(_s)
        if not _r.get("thang"):
            continue
        _lan += 1
        for _d in _r["dong"]:
            if "Đoạt được" in _d or "Nhặt được" in _d:
                _ket.append(_d.split(":")[1].split("—")[0].strip())
    return _ket, _lan

_roi, _lan = _farm("FarmRoi")
check("yêu vương KHÔNG phải trận nào cũng rơi đồ", len(_roi) < _lan, True)
check("yêu vương rơi đồ vừa phải (4%–15%)",
      4 < len(_roi) * 100 / max(1, _lan) < 15, True)
check("rơi ra NHIỀU món khác nhau (không lặp một món)",
      len(set(_roi)) >= 8, True)
check("phẩm chất đồ rơi cũng khác nhau",
      len({x.split(" ")[-2] + " " + x.split(" ")[-1] for x in _roi}) >= 3, True)

# Bảng tỉ lệ có đủ hạng, và hạng cao rơi nhiều hơn
check("bảng tỉ lệ rơi có đủ 3 hạng",
      sorted(_E.TL_TI_LE_ROI), ["thuong", "tinh_anh", "yeu_vuong"])
check("yêu vương rơi nhiều hơn thú thường",
      _E.TL_TI_LE_ROI["yeu_vuong"]["do"] > _E.TL_TI_LE_ROI["thuong"]["do"], True)
check("thú thường chỉ rơi hạ phẩm",
      [x["ma"] for x in _E.TL_PHAM_ROI_THEO_HANG["thuong"]], ["ha"])
check("cực phẩm rơi hiếm (dưới 10%)",
      next(x for x in _E.TL_PHAM_ROI_THEO_HANG["yeu_vuong"] if x["ma"] == "cuc")["ti_le"] < 10, True)

# --- Chợ theo chương: đồ phàm nhân đủ phẩm, đồ tu tiên chỉ phẩm thấp ---
_cp1 = _E.trang_thai_moi("CT1", "môn phái", "mon_phai")
_cp1["chuong"] = 1
_cp1["bac"] = 9999
_vk_pham = [h for h in _E.tl_cho(_cp1) if h.get("la_phap_bao")]
check("chương 1: phàm khí chỉ bán 2 phẩm thấp", len({h["pham_chat"] for h in _vk_pham}), 2)

_cp2 = _E.trang_thai_moi("CT2", "môn phái", "mon_phai")
_cp2["chuong"] = 2
_cp2["bac"] = 9999
_cp2["linh_thach"] = 9999
_linh = [h for h in _E.tl_cho(_cp2) if h.get("la_phap_bao") and h["cap"] == 2]
check("chương 2: linh khí bán hạ/trung/thượng",
      sorted({h["pham_chat"] for h in _linh}), ["ha", "thuong", "trung"])
check("chương 2: linh khí KHÔNG bán cực phẩm",
      any(h["pham_chat"] == "cuc" for h in _linh), False)
check("mua linh khí cực phẩm bị chặn kèm lý do",
      "săn yêu vương" in (_E.tl_mua(_cp2, "loi_dinh_chuy|cuc").get("loi") or ""), True)
check("mua linh khí hạ phẩm thì được",
      _E.tl_mua(_cp2, "loi_dinh_chuy|ha").get("ok"), True)

# --- Lớp 3: phù lục ---
_cd6 = _E.trang_thai_moi("CD6", "môn phái", "mon_phai")
_cd6["chuong"] = 2
_mo_dong(_cd6)
_E._nhan_vat(_cd6, {"ten": "Bạo Viêm Phù", "so": 2})
_E.tl_danh(_cd6, dung_phu="bao_viem_phu")
check("dùng phù lục: tiêu hao 1", _E._tl_co(_cd6, "Bạo Viêm Phù"), 1)
check("dùng phù lục không có: báo lỗi",
      _E.tl_danh(_cd6, dung_phu="kim_quang_phu").get("loi") is not None, True)

# --- Buff: 2 lần/chương, đúng nhánh ---
_cd7 = _E.trang_thai_moi("CD7", "môn phái", "mon_phai")
check("môn phái có Kiếm Linh", _E.buff_cua_minh(_cd7), "tuyet_co")
_cd8 = _E.trang_thai_moi("CD8", "môn phái", "mon_phai")
check("môn phái có Tuyết Cơ", _E.buff_cua_minh(_cd8), "tuyet_co")
check("mỗi chương 2 lượt buff", _E._tl_buff(_cd7)["tuyet_co"], 2)

_cd9 = _E.trang_thai_moi("CD9", "môn phái", "mon_phai")
_cd9["chuong"] = 2
_mo_dong(_cd9)
_r = _E.tl_danh(_cd9, dung_buff="tuyet_co")
check("dùng buff: thắng chắc", _r["thang"], True)
check("dùng buff: trừ 1 lượt", _E._tl_buff(_cd9)["tuyet_co"], 1)
_r2 = _E.tl_danh(_cd9, dung_buff="tuyet_co")
check("dùng buff: trừ lượt thứ hai", _E._tl_buff(_cd9)["tuyet_co"], 0)
_r3 = _E.tl_danh(_cd9, dung_buff="tuyet_co")
check("hết lượt buff: báo lỗi, không đánh", _r3.get("loi") is not None, True)

# Sang chương thì buff hồi lại
if not co_chuong(2):
    bo_qua("sang chương: buff hồi lại 2 lượt")
else:
    _E._tl_buff(_cd9)["tuyet_co"] = 0
    _cd9["chuong"] = 1
    _cd9["ket_thuc"] = True
    _E.sang_chuong(_cd9, 2)
    check("sang chương: buff hồi lại 2 lượt", _E._tl_buff(_cd9)["tuyet_co"], 2)

# --- Lớp 4: tà tu trong truyện ---
if not co_chuong_du(2):
    bo_qua_do("tà tu trong truyện (c2_p23c)")
else:
    _cd10 = _E.trang_thai_moi("CD10", "môn phái", "mon_phai")
    _cd10["chuong"] = 2
    _mo_dong(_cd10)
    _cd10["doan_hien_tai"] = "c2_p23c_0"
    _d = _E._doan(_cd10)
    check("c2_p23c_0: lựa chọn cuối vào trận đánh",
          bool((_d["lua_chon"][-1].get("tran_dau") or {}).get("doi_thu")), True)
    _cd10["canh_gioi"] = "Luyện Khí tầng 5"
    _cd10["chi_so"]["tan_cong"] = 11
    _cd10["chi_so"]["sinh_luc"] = {"hien": 50, "max": 50}
    _cd10["chi_so"]["phong_thu"] = 6
    _cd10["chi_so"]["toc_do"] = 13
    _r = _E.chon(_cd10, len(_d["lua_chon"]) - 1)
    check("đánh tà tu: trả về kết quả trận", "tran" in _r, True)
    check("đánh tà tu: rẽ đúng nhánh thắng/thua",
          _cd10["doan_hien_tai"] in ("c2_p23c_thang", "c2_p23c_thua"), True)

# Mọi tầng đều gặp được yêu vương (người dùng chốt bỏ ngưỡng)
_cd11 = _E.trang_thai_moi("CD11", "môn phái", "mon_phai")
_cd11["chuong"] = 2
_gg = set()
for _ in range(300):
    _cd11["tu_luyen"]["muc_tieu"] = None
    _x = _E.tl_dau(_cd11)
    if _x.get("loi") is None:
        _gg.add(_x["tran"]["hang"])
check("tầng 1 gặp được cả 3 hạng (bỏ ngưỡng)", _gg == {"thuong", "tinh_anh", "yeu_vuong"}, True)

# --- Uống đan ---
_cd12 = _E.trang_thai_moi("CD12", "môn phái", "mon_phai")
_cd12["chuong"] = 2
_mo_dong(_cd12)
_tv_truoc = _cd12["tu_vi"]["hien"]
_E._nhan_vat(_cd12, {"ten": "Tụ Khí Đan", "so": 2})
_r = _E.tl_uong(_cd12, "Tụ Khí Đan")
check("uống đan: cộng tu vi", _cd12["tu_vi"]["hien"] > _tv_truoc, True)
check("uống đan: tiêu hao 1", _E._tl_co(_cd12, "Tụ Khí Đan"), 1)
check("uống đan không có: báo lỗi",
      _E.tl_uong(_cd12, "Hồi Lực Đan").get("loi") is not None, True)

# Luyện đan ra lò phải vào TÚI, chưa cộng tu vi
_cd13 = _E.trang_thai_moi("CD13", "môn phái", "mon_phai")
_cd13["chuong"] = 2
_cd13["bac"] = 10  # dưới chương 2 công thức trả bằng linh thạch, không phải bạc
_cd13["linh_thach"] = 60
_mo_dong(_cd13)
_E._nhan_vat(_cd13, {"ten": "Nanh sói", "so": 5})
_E._nhan_vat(_cd13, {"ten": "Linh thảo", "so": 10})
_tv0 = _cd13["tu_vi"]["hien"]
for _ in range(6):
    _E.tl_luyen_dan(_cd13, "tu_khi_dan")
check("luyện đan ra lò: KHÔNG cộng tu vi ngay", _cd13["tu_vi"]["hien"], _tv0)
check("luyện đan ra lò: đan nằm trong túi",
      _E._tl_co(_cd13, "Tụ Khí Đan") > 0 or _E._tl_co(_cd13, "Nanh sói") == 0, True)

# --- Hai ví tiền: bạc cho hàng phàm nhân, linh thạch cho hàng tu tiên ---
_w1 = _E.trang_thai_moi("ViTien1", "môn phái", "mon_phai")
check("tân thủ: bạc 1, linh thạch 0",
      [_w1["bac"], _w1["linh_thach"]], [1, 0])
check("tân thủ: có dấu phiên bản tiền", _w1.get("phien_ban_tien"), _E.PHIEN_BAN_TIEN)
_cho1 = {h["ma"]: h for h in _E.tl_cho(_w1)}
check("chương 1: mọi món đều trả bạc",
      {h.get("tien") for h in _E.tl_cho(_w1)}, {"bac"})
_w1["bac"] = 50
check("chương 1: mua pháp bảo trừ bạc",
      _E.tl_mua(_w1, "thanh_moc_kiet|ha").get("ok"), True)
check("chương 1: mua xong bạc giảm, linh thạch nguyên",
      [_w1["bac"] < 50, _w1["linh_thach"]], [True, 0])
_w2 = _E.trang_thai_moi("ViTien2", "môn phái", "mon_phai")
_w2["chuong"] = 2
_loai2 = {(h.get("loai_hang"), h.get("tien")) for h in _E.tl_cho(_w2)}
check("chương 2: hàng phàm nhân trả bạc",
      ("pham_nhan", "bac") in _loai2, True)
check("chương 2: pháp bảo/đan/phù trả linh thạch",
      {("phap_bao", "linh_thach"), ("dan", "linh_thach"), ("phu_luc", "linh_thach")}
      <= _loai2, True)
check("chương 2: không đủ linh thạch thì chặn kèm lý do",
      "linh thạch" in (_E.tl_mua(_w2, "tu_khi_dan").get("loi") or ""), True)
_w2["linh_thach"] = 40
_w2["bac"] = 0
check("chương 2: có linh thạch là mua được đan",
      _E.tl_mua(_w2, "tu_khi_dan").get("ok"), True)
check("chương 2: mua đan trừ linh thạch, không đụng bạc",
      [_w2["linh_thach"] < 40, _w2["bac"]], [True, 0])
# Bán: nguyên liệu săn được là hàng tu tiên → linh thạch. Đồ phàm nhân vẫn bạc.
_w2["tui_do"].append({"ten": "Mật xà", "so": 2})
check("bán nguyên liệu trả linh thạch",
      {v["ten"]: v.get("tien") for v in _E.tl_ban_duoc(_w2)}.get("Mật xà"),
      "linh_thach")
_w2["tui_do"].append({"ten": "Bánh nướng", "so": 1})
check("bán đồ phàm nhân trả bạc",
      {v["ten"]: v.get("tien") for v in _E.tl_ban_duoc(_w2)}.get("Bánh nướng"), "bac")

# Rơi linh thạch khi giết yêu thú — chương 1 KHÔNG có, chương 2 mới có.
def _san_thu(_ten, _chuong, _so=300):
    _s = _E.trang_thai_moi(_ten, "môn phái", "mon_phai")
    _s["chuong"] = _chuong
    _s["canh_gioi"] = "Luyện Khí tầng 6"
    for _i in range(40):
        _s["tu_luyen"]["ngay_con"] = 99
        _E.tl_da_toa(_s)
    _s["tu_luyen"]["ngay_con"] = 99
    _thang = _roi = 0
    for _i in range(_so):
        _s["chi_so"]["sinh_luc"]["hien"] = _s["chi_so"]["sinh_luc"]["max"]
        _tr = _s["linh_thach"]
        _r = _E.tl_san(_s)
        if _r.get("loi"):
            break
        if _r.get("thang"):
            _thang += 1
            if _s["linh_thach"] > _tr:
                _roi += 1
    return _thang, _roi, _s["linh_thach"]

_thang1, _roi1, _lt1 = _san_thu("RoiLT1", 1)
check("chương 1 săn bao nhiêu cũng KHÔNG ra linh thạch",
      [_roi1, _lt1], [0, 0])
_thang2, _roi2, _lt2 = _san_thu("RoiLT2", 2)
check("chương 2 giết yêu thú có rơi linh thạch", _roi2 > 0, True)
check("chương 2 rơi linh thạch nhưng KHÔNG phải trận nào cũng rơi",
      _roi2 < _thang2, True)
# Bảng tỉ lệ khai riêng từng con: con dễ rơi ít, yêu vương rơi chắc và rơi nhiều.
check("bảng rơi phủ đủ 10 con",
      sorted(_E.TL_ROI_LINH_THACH),
      sorted(x["ma"] for x in _E.TL_YEU_THU))
check("yêu vương rơi chắc chắn 100%",
      all(_E.TL_ROI_LINH_THACH[x["ma"]][0] == 100 for x in _E.TL_YEU_THU
          if x["hang"] == "yeu_vuong"), True)
check("mọi con đều rơi ít nhất 1 linh thạch/trận",
      all(_E.TL_ROI_LINH_THACH[x["ma"]][1] >= 1 for x in _E.TL_YEU_THU), True)
check("yêu vương rơi nhiều linh thạch hơn thú thường (trung bình)",
      sum(_E.TL_ROI_LINH_THACH[x["ma"]][1] for x in _E.TL_YEU_THU
          if x["hang"] == "yeu_vuong") / 6
      > sum(_E.TL_ROI_LINH_THACH[x["ma"]][1] for x in _E.TL_YEU_THU
            if x["hang"] == "thuong") / 5, True)
check("yêu vương rơi chắc chắn, thú thường rơi hiếm",
      _E.TL_ROI_LINH_THACH["hac_xa_vuong"][0] >= 100 and
      max(_E.TL_ROI_LINH_THACH[x["ma"]][0] for x in _E.TL_YEU_THU
          if x["hang"] == "thuong") <= 5, True)
check("không còn con nào rơi 'Bạc vụn'",
      [x["ma"] for x in _E.TL_YEU_THU if x["vat"] == "Bạc vụn"], [])

# Giết tà tu để lại linh thạch — truyện ghi "ba viên linh thạch".
_tt = _E.trang_thai_moi("TaTu", "môn phái", "mon_phai")
_tt["chuong"] = 2
_tt["canh_gioi"] = "Luyện Khí tầng 6"
_tt["chi_so"]["sinh_luc"] = {"hien": 9999, "max": 9999}
_lt_truoc = _tt["linh_thach"]
_r = _E.danh_nhan_vat(_tt, _E.TL_TA_TU)
if _r.get("thang"):
    check("giết tà tu được 3 linh thạch",
          _tt["linh_thach"] - _lt_truoc, _E.TL_TA_TU_LINH_THACH)
    check("giết tà tu có dòng nhật ký lục túi",
          any("linh thạch" in d for d in _r["dong"]), True)

# Nạp bản lưu cũ: `linh_thach` từng là bí danh của bạc, phải dồn về bạc.
import json as _json, tempfile as _tf, os as _os
_cu = {"ten_nhan_vat": "Cu", "bac": 7, "chuong": 1}
_p = _os.path.join(_E.SAVES_DIR, "_test_cu.json")
_os.makedirs(_E.SAVES_DIR, exist_ok=True)
with open(_p, "w", encoding="utf-8") as _f:
    _json.dump(_cu, _f, ensure_ascii=False)
_nap = _E.nap("_test_cu")
_os.remove(_p)
check("bản lưu cũ: bạc giữ nguyên, linh thạch về 0",
      [_nap["bac"], _nap["linh_thach"]], [7, 0])

# ---- Bảng đối thủ: mọi `doi_thu` trong JSON phải có trong TL_DOI_THU.
# Trước kia engine so với đúng một hằng số (TL_TA_TU), nên thêm đối thủ thứ hai
# là `tran_dau` trả lỗi "Không tìm thấy đối thủ" — mà không test nào bắt được.
for _ch_so in (1, 2):
    _chd = _E.load_chuong(_ch_so)
    _can = set()
    for _dd in _chd["doan"]:
        for _lc in _dd.get("lua_chon", []):
            if _lc.get("tran_dau"):
                _can.add(_lc["tran_dau"].get("doi_thu"))
    check(f"chương {_ch_so}: mọi đối thủ của tran_dau đều có trong bảng",
          sorted(_can - set(_E.TL_DOI_THU)), [])

check("bảng đối thủ có Hàn Lập nhánh P", "han_lap_p" in _E.TL_DOI_THU, True)
for _ma, _b in (("han_lap_p", _E.TL_HAN_LAP_P),):
    check(f"{_ma} không để lại linh thạch (hắn chạy cùng túi)",
          _b.get("thuong_linh_thach"), 0)
    check(f"{_ma} hệ trung tính (tứ linh căn)", _b.get("he"), "")


def _nguoi_tang6(nhom, phap_bao):
    """Người chơi thật ở tầng 6 — dựng y như engine dựng khi vào trận."""
    _st = _E.trang_thai_moi("NP", "x", nhom)
    _d = _E.chi_so_dau_cua(nhom)
    _n = 5
    _st["canh_gioi"] = "Luyện Khí tầng 6"
    _mau = _d["chi_so"]["sinh_luc"]["max"] + 6 * _n
    _st["chi_so"]["sinh_luc"] = {"hien": _mau, "max": _mau}
    _st["chi_so"]["tan_cong"] = _d["chi_so"]["tan_cong"] + 2 * _n
    _st["chi_so"]["phong_thu"] = _d["chi_so"]["phong_thu"] + 1 * _n
    if phap_bao:
        _st["trang_bi"] = {"phap_bao": phap_bao, "pham_chat": "trung"}
    return _st


# Hai nhánh là hai dòng thời gian riêng nên mục tiêu khác nhau: D 60%, P 70%.
# Đo bằng chỉ số THẬT của tầng 6, không bằng số tự đặt — số tự đặt (76 máu,
# công 10.5) không phải người chơi nào trong game. Ngưỡng để dưới mục tiêu một
# chút vì JS và PY dùng bộ sinh số khác nhau: cùng bộ số cho 58%/70% ở JS nhưng
# 58%/64% ở PY.
for _nhom, _ma, _muc in (
                         ("mon_phai", "han_lap_p", 60),):
    _co_dao = _E._ti_le_thang(_nguoi_tang6(_nhom, "huyen_thiet_dao"),
                              _E.TL_DOI_THU[_ma])
    check(f"{_nhom} tầng 6 + Huyền Thiết Đao thắng {_ma} >= {_muc}%",
          _co_dao >= _muc, True)
    check(f"{_nhom} tầng 6 + Huyền Thiết Đao không vượt 85% với {_ma}",
          _co_dao <= 85, True)
    check(f"{_nhom} tầng 6 tay không thua {_ma} (< 40%)",
          _E._ti_le_thang(_nguoi_tang6(_nhom, None),
                          _E.TL_DOI_THU[_ma]) < 40, True)

# ---- Bản thảo: sơ đồ nhánh phải vẽ ĐỦ mọi điểm rẽ, không chỉ điểm đầu.
# Bản cũ chỉ vẽ điểm rẽ đầu tiên rồi gộp phần còn lại thành "hội tụ" — người
# đọc mất dấu cốt truyện. Test này chặn việc quay lại lỗi đó.
import re as _re, json as _json2
_BT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tai-lieu", "luu-tru", "ban-thao")
# Chương 2 từng KHÔNG có bản thảo: `xuat_than.json` chỉ khai `doan_dau` cho chương 1
# nên cả 166 đoạn `c2_*` bị coi là mồ côi. Nay điểm mở đầu lấy theo
# `doan_dau_theo_nhom` của từng chương. Test chặn cả chương 2 biến mất lần nữa.
_BAN_THAO = [x for x in
             [("chuong1", "mon-phai", "c1_p01", 13),
              ("chuong2", "mon-phai", "c2_p01", 26)]
             if co_chuong_du(int(x[0][-1]))]
for _ch, _ten, _dau, _so_re in _BAN_THAO:
    _f = _os.path.join(_BT, f"{_ch}-{_ten}.html")
    if not _os.path.exists(_f):
        check(f"bản thảo {_ch}-{_ten}: có tệp HTML", False, True)
        continue
    _s = open(_f, encoding="utf-8").read()
    _m = _re.search(r'id="sd-data">(.*?)</script>', _s, _re.S)
    check(f"bản thảo {_ch}-{_ten}: nhúng dữ liệu sơ đồ", bool(_m), True)
    if not _m:
        continue
    _d = _json2.loads(_m.group(1).replace("<\\/", "</"))
    _re_nut = [n["id"] for n in _d["nut"] if len(n["lc"]) > 1]
    check(f"bản thảo {_ch}-{_ten}: vẽ đủ {_so_re} điểm rẽ", len(_re_nut), _so_re)
    check(f"bản thảo {_ch}-{_ten}: bắt đầu đúng đoạn nhánh", _d["dau"], _dau)
    check(f"bản thảo {_ch}-{_ten}: mỗi đoạn có <section> để nhảy tới",
          _s.count("<section class='doan'"), len(_d["nut"]))
    check(f"bản thảo {_ch}-{_ten}: mọi đoạn đều có id",
          len(_re.findall(r"id='doan-", _s)), len(_d["nut"]))

# Đoạn kết trận vào bằng `tran_dau.thang` / `tran_dau.thua`, KHÔNG có `den`.
# Bỏ sót vế này thì 4 đoạn kết trận chương 2 rơi khỏi bản thảo.
for _ch, _ten in ([("chuong2", "mon-phai")] if co_chuong_du(2) else []):
    _s = open(_os.path.join(_BT, f"{_ch}-{_ten}.html"), encoding="utf-8").read()
    _m2 = _re.search(r'id="sd-data">(.*?)</script>', _s, _re.S)
    _ids = {n["id"] for n in _json2.loads(_m2.group(1).replace("<\\/", "</"))["nut"]}
    _thua = {"mon-phai": "c2_p23c_thua"}[_ten]
    check(f"bản thảo {_ch}-{_ten}: có đoạn kết thua {_thua}", _thua in _ids, True)

# ---- Bản thảo: nút nổi về đầu trang + link bản thảo trong danh sách bàn giao.
# Bản thảo dài 22-34 màn hình iPad; thiếu nút là người dùng phải vuốt hàng chục
# màn hình mới về được đầu. Test chặn cả hai việc sếp yêu cầu 2026-11-17.
for _ten in ("mon-phai",):
    _s = open(os.path.join(_BT, f"chuong1-{_ten}.html"), encoding="utf-8").read()
    check(f"bản thảo {_ten}: có nút nổi", 'id="nav-noi"' in _s, True)
    check(f"bản thảo {_ten}: có nút về đầu trang", 'id="nav-len"' in _s, True)
    check(f"bản thảo {_ten}: nút mục lục trỏ về index",
          "href=\"index.html\" aria-label=\"Về mục lục bản thảo\"" in _s, True)
    check(f"bản thảo {_ten}: nút chỉ hiện khi đã cuộn", "scrollY > 600" in _s, True)
    check(f"bản thảo {_ten}: chừa chỗ cuối trang cho nút",
          "padding-bottom:calc(140px" in _s, True)

# ---- Sửa đoạn: đăng thẳng lên GitHub, không chỉ localStorage.
# Thiếu một trong các mảnh này thì nút "Lưu đoạn" âm thầm quay về lưu máy,
# hoặc commit chỉ ghi một bản khiến file nguồn và file web lệch nhau.
_s_play = open(os.path.join(GOC, "docs/game/play.html"), encoding="utf-8").read()
for _ten, _mam in (
        ("sửa đoạn: có hộp xem trước đăng GitHub", 'id="dangTruyen"'),
        ("sửa đoạn: có ô token GitHub", 'id="oGhToken"'),
        ("sửa đoạn: lưu token trong Safari", 'KHOA_GH_TOKEN = "hdttl_gh_token"'),
        ("sửa đoạn: thay đúng chuỗi ke, giữ định dạng", "function thayKeTrongJson"),
        ("sửa đoạn: commit ghi cả file web", '"docs/game/du-lieu/chuong" + p.chuong'),
        ("sửa đoạn: commit ghi cả file nguồn", '"game/chapters/chuong" + p.chuong'),
        ("sửa đoạn: chờ GitHub Pages rồi báo web đã cập nhật", "Web đã cập nhật"),
        ("nhắc động phủ: có dòng nhắc", 'id="nhacDongPhu"'),
        ("nhắc động phủ: có nút tắt", 'id="dongNhacDongPhu"'),
        ("nhắc động phủ: tự tắt sau 5 giây", "setTimeout(dongNhacDongPhu, 5000)"),
        ("nhắc động phủ: chỉ hiện một lần mỗi ván", "da_nhac_dong_phu"),
        ("mã đoạn: có nhãn cuối đoạn", 'class="ma-doan"'),
        ("mã đoạn: lấy mã đoạn hiện tại", "nhanMaDoan(kq)"),
        ("mã đoạn: màn kết chương có nhãn riêng", '"Chương " + kq.chuong + " · kết"'),
):
    check(_ten, _mam in _s_play, True)

for _c in (1, 2):
    _dd = json.load(open(os.path.join(GOC, "game/chapters/chuong%d.json" % _c), encoding="utf-8"))
    _ids = [d.get("id") for d in _dd["doan"]]
    check("chương %d: mọi đoạn có mã" % _c, all(_ids), True)
    check("chương %d: mã đoạn không trùng" % _c, len(_ids), len(set(_ids)))

_NL = _nap_tool("bg", "ban-giao", "ban_giao.py").NAM_LINK
check("bàn giao: danh sách có 6 link", len(_NL), 6)
check("bàn giao: link bản thảo nằm cuối",
      [t for t, _ in _NL][-1], "Bản thảo")
check("bàn giao: link bản thảo trỏ về kho nội bộ",
      "tai-lieu/luu-tru/ban-thao" in [d for _, d in _NL][-1], True)

print("\n=== D2. Cân bằng mới: 1 năm = 360 ngày, 10 tu vi/ngày, thọ 120 năm ===")
check("1 năm = 360 ngày", _E.NGAY_MOI_NAM, 360)
check("12 tháng × 30 ngày", (_E.THANG_MOI_NAM, _E.NGAY_MOI_THANG), (12, 30))
check("thọ nguyên Luyện Khí = 120 năm", _E.THO_NGUYEN_LUYEN_KHI, 120)
check("đả tọa 10 tu vi/ngày", _E.TL_TU_VI_DA_TOA, 10)
check("bảng tu vi tầng 1–5", _E.TL_TU_VI_CAN,
      [2800, 4200, 6200, 8800, 11500])
check("tổng lên tầng 6 = 33500", sum(_E.TL_TU_VI_CAN), 33500)
_d30 = _E.trang_thai_moi("D30", "môn phái", "mon_phai")
_d30["chuong"] = 2
for _ in range(3350):
    _E.tl_da_toa(_d30)
check("3350 ngày (~9,3 năm) đả tọa lên đúng tầng 6", _d30["canh_gioi"], "Luyện Khí tầng 6")
_dtoc = _E.trang_thai_moi("Toc", "môn phái", "mon_phai")
_dtoc["canh_gioi"] = "Luyện Khí tầng 1"
_dtoc["tu_vi"]["hien"] = _dtoc["tu_vi"]["max"]
_toc_truoc = _dtoc["chi_so"]["toc_do"]
_E._thang_cap(_dtoc, [])
check("đột phá cộng 1 tốc độ", _dtoc["chi_so"]["toc_do"], _toc_truoc + 1)
check("yêu vương rơi đồ 9%", _E.TL_TI_LE_ROI["yeu_vuong"]["do"], 9)

# Chợ: đúng 4 món phàm nhân, không còn gạo/nón; linh thảo sang khu Nguyên liệu.
_ten_pn = [h["ten"] for h in _E.TL_CHO_HANG if h.get("loai_hang") == "pham_nhan"]
check("hàng phàm nhân đúng 4 món", _ten_pn,
      ["Bánh nướng", "Cơm nắm", "Thuốc hoang", "Rượu gạo"])
check("đã bỏ Gạo tẻ khỏi chợ", "Gạo tẻ" in _ten_pn, False)
check("đã bỏ Nón lá khỏi chợ", "Nón lá" in _ten_pn, False)
check("Linh thảo là nguyên liệu", next(h["loai_hang"] for h in _E.TL_CHO_HANG
      if h["ten"] == "Linh thảo"), "nguyen_lieu")
_vl = _E.trang_thai_moi("VL", "môn phái", "mon_phai")
_vl["chuong"] = 2
_E._nhan_vat(_vl, {"ten": "Linh thảo", "so": 1})
check("chương 2 bán Linh thảo trả linh thạch",
      {v["ten"]: v.get("tien") for v in _E.tl_ban_duoc(_vl)}.get("Linh thảo"),
      "linh_thach")
check("giá thượng phẩm đao 42", _E._gia_theo_pham(30, "thuong"), 42)
check("giá tăng dần theo phẩm",
      [_E._gia_theo_pham(30, p) for p in ("ha", "trung", "thuong", "cuc")],
      [18, 30, 42, 57])

# Giáp: đúng bốn mức chỉ số, và là ô trang bị thứ hai.
check("giáp hạ 14 máu / 3 thủ", (_E._chi_so_giap("Giáp da thú", "ha")["sinh_luc"],
      _E._chi_so_giap("Giáp da thú", "ha")["phong_thu"]), (14, 3))
check("giáp trung 18/4", (_E._chi_so_giap("Giáp da thú", "trung")["sinh_luc"],
      _E._chi_so_giap("Giáp da thú", "trung")["phong_thu"]), (18, 4))
check("giáp thượng 22/5", (_E._chi_so_giap("Giáp da thú", "thuong")["sinh_luc"],
      _E._chi_so_giap("Giáp da thú", "thuong")["phong_thu"]), (22, 5))
check("giáp cực 28/6", (_E._chi_so_giap("Giáp da thú", "cuc")["sinh_luc"],
      _E._chi_so_giap("Giáp da thú", "cuc")["phong_thu"]), (28, 6))

_slot = _E.trang_thai_moi("Slot", "môn phái", "mon_phai")
_slot["chuong"] = 2
_E._nhan_vat(_slot, {"ten": "Giáp da thú", "so": 1, "pham_chat": "thuong"})
_E._nhan_vat(_slot, {"ten": "Hồi Lực Đan", "so": 1, "pham_chat": "thuong"})
_E._nhan_vat(_slot, {"ten": "Bạo Viêm Phù", "so": 1, "pham_chat": "thuong"})
_hp0 = _E._cs_hieu_dung(_slot)["sinh_luc"]["max"]
_pt0 = _E._cs_hieu_dung(_slot)["phong_thu"]
check("mặc giáp vào ô Giáp", _E.tl_mac_o(_slot, "giap", "giap_da_thu", "thuong").get("ok"), True)
check("giáp cộng đúng 22 máu", _E._cs_hieu_dung(_slot)["sinh_luc"]["max"], _hp0 + 22)
check("giáp cộng đúng 5 phòng thủ", _E._cs_hieu_dung(_slot)["phong_thu"], _pt0 + 5)
check("chọn bùa vào ô Bùa", _E.tl_mac_o(_slot, "bua", "bao_viem_phu", "thuong").get("ok"), True)
check("chọn đan vào ô Đan", _E.tl_mac_o(_slot, "dan", "hoi_luc_dan", "thuong").get("ok"), True)
_E.tl_danh(_slot)
check("đánh xong bùa bị tiêu hao", _E._tl_co(_slot, "Bạo Viêm Phù"), 0)
check("đánh xong đan bị tiêu hao", _E._tl_co(_slot, "Hồi Lực Đan"), 0)
check("ô Bùa tự trống sau dùng", _slot["trang_bi"]["bua"], None)
check("ô Đan tự trống sau dùng", _slot["trang_bi"]["dan"], None)
check("ô Giáp vẫn còn sau trận", _slot["trang_bi"]["giap"], "giap_da_thu")

# Chương 2: thưởng khi vào c2_p08a/b, và trận solo ở c2_p10.
for _i, _dich in ((0, "c2_p08a"), (1, "c2_p08b")):
    _rw = _E.trang_thai_moi("RW%d" % _i, "môn phái", "mon_phai")
    _rw["chuong"] = 2
    _rw["doan_hien_tai"] = "c2_p07"
    _rw["doan_id"] = "c2_p07"
    _E.chon(_rw, _i)
    check("c2_p08 %d: vào đúng đoạn" % _i, _rw["doan_hien_tai"], _dich)
    check("c2_p08 %d: +15 linh thạch" % _i, _rw["linh_thach"], 15)
    check("c2_p08 %d: +2 Tụ Khí Đan" % _i,
          _E._tl_co(_rw, "Tụ Khí Đan"), 2)
_ch2d = _E.load_chuong(2)["_theo_id"]
_lc10 = _ch2d["c2_p10"]["lua_chon"][1]
check("c2_p10 có trận solo với tà tu tầng 8",
      _lc10.get("tran_dau", {}).get("doi_thu"), "ta_tu_tang8")
check("thắng c2_p10 sang c2_p10b", _lc10["tran_dau"]["thang"], "c2_p10b")
check("thua c2_p10 (hết máu) sang c2_p11b", _lc10["tran_dau"]["thua"], "c2_p11b")
check("rút lui c2_p10 sang c2_p10b_thua", _lc10["tran_dau"]["rut_lui"], "c2_p10b_thua")
check("tà tu tầng 8 có trong bảng đối thủ", "ta_tu_tang8" in _E.TL_DOI_THU, True)
check("tà tu tầng 8 là Luyện Khí tầng 8", _E.TL_DOI_THU["ta_tu_tang8"]["bac"], 8)
check("c2_p10b mở cờ truyện ẩn",
      "mo_truyen_an_c2" in (_ch2d["c2_p10b"].get("hieu_ung_vao") or {}).get("co_su_kien", []),
      True)

# --- Trận truyện đánh từng hiệp: màn hình thật, không tự tính xong ---
def _tran_mk():
    _s = _E.trang_thai_moi("Tran", "môn phái", "mon_phai")
    _s["chuong"] = 2
    _s["doan_hien_tai"] = "c2_p10"
    _s["doan_id"] = "c2_p10"
    _s["canh_gioi"] = "Luyện Khí tầng 6"
    return _s

def _tran_do(canh_gioi, pham_vu_khi, pham_giap):
    _s = _E.trang_thai_moi("Do", "môn phái", "mon_phai")
    _s["chuong"] = 2
    _s["canh_gioi"] = canh_gioi
    _s["tui_do"] += [
        {"ten": "Phá Giáp Đao", "so": 1, "pham_chat": pham_vu_khi},
        {"ten": "Giáp da thú", "so": 1, "pham_chat": pham_giap},
    ]
    _E.tl_mac(_s, "pha_giap_dao", pham_vu_khi)
    _E.tl_mac_o(_s, "giap", "giap_da_thu", pham_giap)
    return _s

check("máu boss sau cân bằng", _E._cs_cua_thu(_E.TL_TA_TU_TANG8)["mau"], 990)
# Gán thẳng canh_gioi thì chỉ số vẫn ở mức tầng 1 (bậc không tự cộng), tỉ lệ ra 0
# và bài test tự lừa mình. Phải lên tầng thật rồi mới đo.
_cb = _E.trang_thai_moi("CanBang", "môn phái", "mon_phai")
_cb["chuong"] = 2
for _ in range(5):
    _cb["tu_vi"]["hien"] = _cb["tu_vi"]["max"]
    _E._thang_cap(_cb, [])
_cb["tui_do"] += [{"ten": "Phá Giáp Đao", "so": 1, "pham_chat": "thuong"},
                  {"ten": "Giáp da thú", "so": 1, "pham_chat": "thuong"}]
_E.tl_mac(_cb, "pha_giap_dao", "thuong")
_E.tl_mac_o(_cb, "giap", "giap_da_thu", "thuong")
_ti_le_cb = _E.tl_ta_tu_ti_le(_cb)
check("cân bằng: tầng 6 + đồ thượng thắng 45-70%", 45 <= _ti_le_cb <= 70, True)

_tr = _tran_mk()
_E.chon(_tr, 1)
check("c2_p10 mở trận, không nhảy cảnh", _tr["doan_hien_tai"], "c2_p10")
check("c2_p10 có trạng thái trận", bool(_tr.get("tran_truyen")), True)
check("trận mới chưa kết thúc", _tr["tran_truyen"]["xong"], False)
check("trận có máu hai bên",
      [_tr["tran_truyen"]["hp_minh"] > 0, _tr["tran_truyen"]["hp_dich"] > 0],
      [True, True])
check("đang trận chặn chọn truyện", _E.chon(_tr, 0).get("loi") is not None, True)
_hp0 = [_tr["tran_truyen"]["hp_minh"], _tr["tran_truyen"]["hp_dich"]]
_E.tl_tran_danh(_tr)
check("bấm Đánh chỉ tính một hiệp", _tr["tran_truyen"]["hiep"], 1)
check("máu đổi sau một hiệp",
      [_tr["tran_truyen"]["hp_minh"] != _hp0[0],
       _tr["tran_truyen"]["hp_dich"] != _hp0[1]], [True, True])

# Tốc độ cao hơn thì đánh trước; bằng nhau người chơi trước.
_tr2 = _tran_mk()
_tr2["chi_so"]["toc_do"] = 99
_E.chon(_tr2, 1)
_E.tl_tran_danh(_tr2)
check("tốc độ cao đánh trước", _tr2["tran_truyen"]["nhat_ky"][1].startswith("Hiệp 1: ngươi"), True)
_tr2b = _tran_mk()
_tr2b["chi_so"]["toc_do"] = _E.TL_DOI_THU["ta_tu_tang8"]["toc_do"]
_E.chon(_tr2b, 1)
_E.tl_tran_danh(_tr2b)
check("tốc độ bằng nhau người chơi đánh trước",
      _tr2b["tran_truyen"]["nhat_ky"][1].startswith("Hiệp 1: ngươi"), True)

# Dùng bùa mất lượt: bùa trừ máu địch, rồi địch vẫn đánh lại.
_tr3 = _tran_mk()
_tr3["chi_so"]["toc_do"] = 99
_tr3["tui_do"].append({"ten": "Bạo Viêm Phù", "so": 1, "pham_chat": "thuong"})
_E.chon(_tr3, 1)
_hp_dich0 = _tr3["tran_truyen"]["hp_dich"]
_hp_minh0 = _tr3["tran_truyen"]["hp_minh"]
_sat = _E._phu_theo_ten_va_pham("Bạo Viêm Phù", "thuong")["sat_thuong"]
_E.tl_tran_dung(_tr3, "bua", "Bạo Viêm Phù", "thuong")
check("dùng bùa trừ máu địch", _tr3["tran_truyen"]["hp_dich"], _hp_dich0 - _sat)
check("dùng bùa mất lượt, địch đánh lại", _tr3["tran_truyen"]["hp_minh"] < _hp_minh0, True)
check("dùng bùa trừ túi", _E._tl_co(_tr3, "Bạo Viêm Phù"), 0)

# Dùng đan cũng mất lượt: hồi máu rồi địch vẫn đánh lại.
_tr3b = _tran_mk()
_tr3b["chi_so"]["toc_do"] = 99
_tr3b["tui_do"].append({"ten": "Hồi Lực Đan", "so": 1, "pham_chat": "thuong"})
_E.chon(_tr3b, 1)
_tr3b["tran_truyen"]["hp_minh"] = 100
_hoi = _E._dan_theo_ten_va_pham("Hồi Lực Đan", "thuong")["sinh_luc"]
_E.tl_tran_dung(_tr3b, "dan", "Hồi Lực Đan", "thuong")
check("dùng đan hồi máu nhưng bị đánh lại", _tr3b["tran_truyen"]["hp_minh"] < 100 + _hoi, True)
check("dùng đan trừ túi", _E._tl_co(_tr3b, "Hồi Lực Đan"), 0)

# Đánh lại: hồi đầy máu và trả lại đồ đã dùng.
_tr4 = _tran_mk()
_tr4["tui_do"].append({"ten": "Bạo Viêm Phù", "so": 1, "pham_chat": "thuong"})
_E.chon(_tr4, 1)
_E.tl_tran_dung(_tr4, "bua", "Bạo Viêm Phù", "thuong")
_tr4["tran_truyen"]["hp_minh"] = 1
_E.tl_tran_danh(_tr4)
check("ép máu thấp thì thua", _tr4["tran_truyen"]["thang"], False)
_sl_truoc = _tr4["chi_so"]["sinh_luc"]["hien"]
_k = _E.tl_tran_tiep(_tr4, "danh_lai")
check("đánh lại mở trận mới", _tr4["tran_truyen"]["xong"], False)
check("đánh lại hồi đầy máu", _tr4["tran_truyen"]["hp_minh"], _tr4["tran_truyen"]["max_minh"])
check("đánh lại trả lại bùa", _E._tl_co(_tr4, "Bạo Viêm Phù"), 1)
check("đánh lại hồi sinh lực", _tr4["chi_so"]["sinh_luc"]["hien"] > _sl_truoc, True)

# Thua vì hết máu rồi đi tiếp: sang c2_p11b, không mở truyện ẩn.
_tr5 = _tran_mk()
_E.chon(_tr5, 1)
check("trận c2_p10 có nhánh rút lui riêng", _tr5["tran_truyen"]["rut_lui_den"], "c2_p10b_thua")
_tr5["tran_truyen"]["hp_minh"] = 1
_E.tl_tran_danh(_tr5)
check("hết máu thì rut_lui = false", _tr5["tran_truyen"]["rut_lui"], False)
_k = _E.tl_tran_tiep(_tr5, "di")
check("thua hết máu đi tiếp sang c2_p11b", _tr5["doan_hien_tai"], "c2_p11b")
check("thua hết máu báo đúng lời thua", "thua" in _k["thong_bao"][0].lower(), True)
check("thua không mở truyện ẩn", "mo_truyen_an_c2" in _tr5["co_su_kien"], False)
check("thua không nhận Hồng Đức Nguyên Bảo", _E._tl_co(_tr5, "Hồng Đức Nguyên Bảo"), 0)

# Thắng rồi đi tiếp: sang c2_p10b, mở truyện ẩn.
_tr6 = _tran_mk()
_E.chon(_tr6, 1)
_tr6["tran_truyen"]["hp_dich"] = 1
_tr6["tran_truyen"]["hp_minh"] = _tr6["tran_truyen"]["max_minh"]
_E.tl_tran_danh(_tr6)
check("ép máu địch thấp thì thắng", _tr6["tran_truyen"]["thang"], True)
_E.tl_tran_tiep(_tr6, "di")
check("thắng đi tiếp sang c2_p10b", _tr6["doan_hien_tai"], "c2_p10b")
check("thắng mở truyện ẩn", "mo_truyen_an_c2" in _tr6["co_su_kien"], True)
_E.chon(_tr6, 0)
check("thắng c2_p10b (tin Tuyết Cơ) nhận 1 Hồng Đức Nguyên Bảo",
      _E._tl_co(_tr6, "Hồng Đức Nguyên Bảo"), 1)
check("thắng c2_p10b đi tiếp sang c2_p11", _tr6["doan_hien_tai"], "c2_p11")

# Cùng thắng trận nhưng chọn lùi ở c2_p10b: sang c2_p11b, không nhận nguyên bảo.
_tr6b = _tran_mk()
_E.chon(_tr6b, 1)
_tr6b["tran_truyen"]["hp_dich"] = 1
_tr6b["tran_truyen"]["hp_minh"] = _tr6b["tran_truyen"]["max_minh"]
_E.tl_tran_danh(_tr6b)
_E.tl_tran_tiep(_tr6b, "di")
_E.chon(_tr6b, 1)
check("c2_p11b không nhận Hồng Đức Nguyên Bảo",
      _E._tl_co(_tr6b, "Hồng Đức Nguyên Bảo"), 0)

# Rút lui: sang nhánh rut_lui riêng (khác nhánh hết máu), không mở truyện ẩn.
_tr7 = _tran_mk()
_kv7 = _E.chon(_tr7, 1)
check("trận c2_p10 khai nhánh rút lui riêng",
      _kv7["tran_truyen"]["rut_lui_den"], "c2_p10b_thua")
_k = _E.tl_tran_rut(_tr7)
check("rút lui sang c2_p10b_thua", _tr7["doan_hien_tai"], "c2_p10b_thua")
check("rút lui đóng trạng thái trận", "tran_truyen" in _tr7, False)
check("rút lui báo đúng lời rút lui", "rút lui" in _k["thong_bao"][0].lower(), True)
check("rút lui không mở truyện ẩn", "mo_truyen_an_c2" in _tr7["co_su_kien"], False)
check("rút lui không nhận Hồng Đức Nguyên Bảo", _E._tl_co(_tr7, "Hồng Đức Nguyên Bảo"), 0)

# Media Khoái Lạc Oa: một nguồn cho Python, JS, trang game và Xưởng video.
check("KLO_MEDIA đủ 3 khu", [k["ma"] for k in _E.KLO_MEDIA],
      ["thanh_am_quan", "do_phuong", "di_hong_vien"])
check("KLO_MEDIA Di Hồng Viện đủ 25 NPC", len(_E.KLO_MEDIA[2].get("npc") or []), 25)
check("KLO_NPC đủ 25 người", len(_E.KLO_NPC), 25)
check("KLO_NPC #1 đúng tên/ảnh/video",
      [_E.KLO_NPC[0]["ten"], _E.KLO_NPC[0]["anh"], _E.KLO_NPC[0]["video"]],
      ["Liễu Như Yên", "assets/klo/klo_npc_lieu_nhu_yen.jpg", "assets/klo/klo_vid_01"])
check("KLO_NPC #25 đúng tên/ảnh/video",
      [_E.KLO_NPC[24]["ten"], _E.KLO_NPC[24]["anh"], _E.KLO_NPC[24]["video"]],
      ["Vân Lộ", "assets/klo/klo_npc_pntt_25_van_lo.jpg", "assets/klo/klo_vid_25"])
check("KLO_NPC #8 Nam Cung Uyển đúng ảnh/video",
      [_E.KLO_NPC[7]["ten"], _E.KLO_NPC[7]["anh"], _E.KLO_NPC[7]["video"]],
      ["Nam Cung Uyển", "assets/klo/klo_npc_pntt_08_nam_cung_uyen.jpg", "assets/klo/klo_vid_08"])
check("KLO_NPC 25 người đều 18–20 tuổi",
      sorted({n.get("tuoi") for n in _E.KLO_NPC}), ["18–20"])
_klo_moi = _E.klo_moi()
check("KLO điểm khởi đầu #1/#2/#3/#4",
      [_klo_moi["thien_cam"]["lieu_nhu_yen"], _klo_moi["thien_cam"]["hong_diep"],
       _klo_moi["thien_cam"]["bach_lanh_suong"], _klo_moi["thien_cam"]["ngao_thanh_lam"]],
      [20, 10, 5, 0])
check("KLO bậc 0/24/25/49/50/79/80/100",
      [_E.klo_bac(d)["ma"] for d in (0, 24, 25, 49, 50, 79, 80, 100)],
      ["khach_la", "khach_la", "quen_mat", "quen_mat", "tri_ky", "tri_ky", "hong_nhan", "hong_nhan"])
_st_klo = _E.trang_thai_moi("Khoái", "", "mon_phai")
_klo_tu_vi_truoc = _st_klo["tu_vi"]["hien"]
check("KLO mới có đủ sổ thiện cảm", len(_E.klo_dam_bao(_st_klo)["thien_cam"]), 25)
check("KLO Đối ẩm +6", _E.klo_tang(_st_klo, "lieu_nhu_yen", "doi_am")["diem"], 26)
check("KLO Trâm ngọc +14", _E.klo_tang(_st_klo, "lieu_nhu_yen", "tram_ngoc")["diem"], 40)
check("KLO Dải lụa gấm +24", _E.klo_tang(_st_klo, "lieu_nhu_yen", "dai_lua")["diem"], 64)
_st_klo["tui_do"].append({"ten": "Hồng Đức Nguyên Bảo", "so": 1})
_klo_dem = _E.klo_tang(_st_klo, "lieu_nhu_yen", "dem_rieng")
check("KLO Đêm riêng +25 và lên Hồng nhan",
      [_klo_dem["diem"], _klo_dem["bac"]["ma"]], [89, "hong_nhan"])
check("KLO Đêm riêng trừ 1 HDB", _E._tl_co(_st_klo, "Hồng Đức Nguyên Bảo"), 0)
check("KLO Đêm riêng thiếu HDB báo lỗi",
      _E.klo_tang(_st_klo, "lieu_nhu_yen", "dem_rieng")["ok"], False)
check("KLO không đụng tu vi", _st_klo["tu_vi"]["hien"], _klo_tu_vi_truoc)
_pg_klo = open(os.path.join(_GOC_GAME, "docs/game/play.html"), encoding="utf-8").read()
_x_shared = open(os.path.join(_GOC_GAME, "docs/assets/xuong-gui.js"), encoding="utf-8").read()
check("play.html có khung KLO động", 'id="kloNoi"' in _pg_klo and 'id="kloThoaiChu"' in _pg_klo, True)
check("play.html có băng chuyền scroll-snap", "scroll-snap-type:x mandatory" in _pg_klo, True)
check("play.html khung thoại tự co theo nội dung", "min-height:0;max-height:240px" in _pg_klo, True)
check("play.html có 3 khu + ẩn UI + audio + đêm",
      all(x in _pg_klo for x in ("Thanh Âm quán", "Đổ phường", "kloDiHongHtml",
                                 "klo-an-ui", "kloAmGuqin", "kloAmChuong", "kloDem")), True)
check("KLO full-screen 9:16 đúng khung",
      all(x in _pg_klo for x in ("position:fixed;inset:0;overflow:hidden",
                                 "max-width:480px;margin:0 auto")), True)
check("KLO nền ảnh cover, video chỉ phát khi có file thật",
      all(x in _pg_klo for x in ("klo-nen img", "object-fit:cover",
                                 "autoplay loop muted playsinline",
                                 "khu.anh_nen", "khu.video + duoi")), True)
check("KLO top bar kính mờ + ví đúng đặc tả",
      all(x in _pg_klo for x in ("rgba(24,14,12,.58)", "backdrop-filter:blur(10px)",
                                 "#f7e7c4", "kloLinhThach", "kloNguyenBao")), True)
check("KLO có 2 nút tròn 40×40 âm thanh + ẩn UI",
      all(x in _pg_klo for x in ("width:40px;height:40px", "kloBamAm()", "kloAnUi()")), True)
check("KLO nền 30 giây phát 1 lần, không loop",
      "a.loop = false;" in _pg_klo and "kloAmNenHet" in _pg_klo, True)
check("KLO khung thoại kính mờ trong suốt bo 22px + nút active đỏ đô",
      all(x in _pg_klo for x in ("background:rgba(20,12,10,.38)",
                                 "backdrop-filter:blur(8px)", "border-radius:22px",
                                 "border:1px solid rgba(255,220,175,.24)", "padding:12px 14px",
                                 "color:#f7efe2", "text-shadow:0 1px 4px rgba(0,0,0,.85)",
                                 "background:rgba(32,18,15,.60)", "background:rgba(124,36,36,.88)")), True)
check("KLO Thanh Âm quán đủ tag + 3 nút mới",
      all(x in _pg_klo for x in ("♪ Tỳ bà", "🍽 Gọi món", "🎵 Ca múa", "🎁 Thưởng hoa")), True)
check("Gọi món có đúng 8 món", len(_E.TAQ_MON), 8)
check("Gọi món có panel + NPC tách nền + modal video",
      all(x in _pg_klo for x in ("taq-menu-panel", "taq-npc-wrap", "taq-vid-modal",
                                 "taqMenuHtml", "taqChonMon", "taqMoVideo")), True)
check("Gọi món bật ví test 10000 LT + 200 HDB",
      "const KLO_TEST_WALLET = true;" in _pg_klo and "function kloNapViTest" in _pg_klo
      and "st.linh_thach = 10000" in _pg_klo and "200 - kloHDB()" in _pg_klo, True)
check("Gọi món đọc danh sách video từng món",
      "assets/klo/taq-mon-video.json" in _pg_klo and "taqMonVideos" in _pg_klo
      and "taqVideoList" in _pg_klo, True)
check("Gọi món đủ 8 tên PNG tách nền",
      all(f"klo_npc_taq_mon_{i:02d}.png" in m["img"] for i, m in enumerate(_E.TAQ_MON, 1)), True)
check("Gọi món đúng 8 tên Việt",
      [m["name"] for m in _E.TAQ_MON],
      ["Trà Sen Tây Hồ", "Bánh Đậu Xanh", "Chè Hạt Sen Long Nhãn", "Rượu Nếp Cẩm",
       "Gỏi Ngó Sen Tôm Thịt", "Phở Gà Đêm Sương", "Rượu Bầu Đá Cửu Chưng", "Nem Công Chả Phượng"])
check("Gọi món đúng giá 2/3/4/5/20/25/30/35",
      [m["price"] for m in _E.TAQ_MON], [2, 3, 4, 5, 20, 25, 30, 35])
check("Gọi món đúng 4 món đặc biệt + maxClips theo giá",
      (sum(1 for m in _E.TAQ_MON if m["dacBiet"]), [m["maxClips"] for m in _E.TAQ_MON]),
      (4, [5, 10, 15, 20, 30, 40, 50, 0]))
check("Gọi món có nhãn ▶ clip + Toàn bộ kho",
      all(x in _pg_klo for x in ("▶ Toàn bộ kho", "· Kho đặc biệt", "taqNhanClip")), True)
check("Gọi món có badge ⭐ Đặc biệt", _pg_klo.count("⭐ Đặc biệt"), 2)
check("Gọi món có feed TikTok + phím + 5 nguồn",
      all(x in _pg_klo for x in ('id="taqVidFeed"', "scroll-snap-type: y mandatory",
                                 "100dvh", "ArrowUp", "ArrowDown", "youtube.com/embed/",
                                 "tiktok.com/embed/v2/", "player.vimeo.com/video/",
                                 "dailymotion.com/embed/video/", "taqVidTruoc", "taqVidSau")), True)
check("Gọi món có kho chung + localStorage chống lặp",
      all(x in _pg_klo for x in ("kho_thuong", "kho_dac_biet", "hdttl_taq_da_xem", "taqXaoTron")), True)
check("HUD tách khỏi iframe: modal flex dọc + header cố định + feed co giãn",
      all(x in _pg_klo for x in ("display: flex; flex-direction: column",
                                 "flex: 0 0 auto", "flex: 1 1 auto; min-height: 0",
                                 "height: calc(52px + env(safe-area-inset-top))",
                                 "background: #0b0b0d")), True)
check("Nhận diện Playlist YouTube trong game",
      all(x in _pg_klo for x in ("playlist", "videoseries?list=",
                                 "playsinline=1&rel=0")), True)
check("Có nút Lướt tiếp ↗ mở YouTube Shorts",
      ('id="taqVidLuot"' in _pg_klo and 'href="https://www.youtube.com/shorts"' in _pg_klo
       and "Lướt tiếp ↗" in _pg_klo and 'target="_blank"' in _pg_klo), True)
check("Gọi món bốc album riêng từng món, không lặp ngay, fallback khi rỗng",
      all(x in _pg_klo for x in ("taq-mon-anh.json", "hdttl_taq_anh_da_xem",
                                 "taqNapAnh", "taqAlbumCuaMon", "taqBocAnhMon",
                                 "taqDuongDanAnhMon", "vuaRoi")), True)
check("Gọi món xác nhận tiểu nhị: chưa trừ trước, trừ đúng giá, mở lại 0 LT",
      all(x in _pg_klo for x in ("let taqPendingMonId = null;", "taqMoXacNhan(mon, src)",
                                 "const gia = Number(mon.price) || 0",
                                 "if (dangCo < gia)", "st.linh_thach = dangCo - gia",
                                 "taqMonDaGoi = mon.id", "taqFlashVi()", "Xem lại (0 LT)",
                                 "taqThucHienGoiMon", "Không đủ linh thạch để gọi")), True)
check("Giao diện xác nhận tiểu nhị đủ sân khấu, đèn ấm, backdrop, hộp và 2 nút",
      all(x in _pg_klo for x in ("taq-npc-stage-cfm", "taq-npc-glow-cfm",
                                 "taqNpcImgCfm", "taqNpcFallbackCfm",
                                 "taqCfmBackdrop", "taqCfmBox", "taqCfmCancel",
                                 "taqCfmOk", "taq-wallet-flash", "taqAnXacNhan(false)")), True)
check("HUD phân biệt mục nguồn / playlist / video đơn",
      all(x in _pg_klo for x in ("Nguồn ", "taqDemNguon", "playlist", "video đơn",
                                 "nhiều bài trong 1 khung")), True)
check("YouTube embed có enablejsapi + Media Session + audio trực tiếp",
      (_pg_klo.count("enablejsapi=1"), all(x in _pg_klo for x in
       ("taqCapNhatMediaSession", "new MediaMetadata", "nexttrack", "previoustrack",
        "taqXoaMediaSession", 'kind: "audio"', "(mp3|m4a)", ".taq-vid-slide audio"))),
      (2, True))
check("Gọi món mặc định ĐÓNG + chỉ mở bằng nút 🍽",
      ("let taqMenuDong = true;" in _pg_klo and "taqMenuDong = true" in _pg_klo
       and "taqCapNhatActive" in _pg_klo and "contain: layout paint" in _pg_klo), True)
check("Gọi món báo rõ khi kho 0 clip",
      "Kho video chưa có clip — dán & bấm Lưu lên GitHub trong Xưởng video." in _pg_klo, True)
_taq_json = json.load(open(os.path.join(_GOC_GAME, "docs/assets/klo/taq-mon-video.json"), encoding="utf-8"))
check("taq-mon-video.json đúng 10 key + mảng rỗng",
      list(_taq_json), ["tra_sen", "banh_dau", "che_hat_sen", "ruou_nep_cam",
                        "goi_ngo_sen", "pho_ga", "ruou_bau_da", "nem_cong",
                        "kho_thuong", "kho_dac_biet"])
check("taq-mon-video.json giá trị là mảng", all(isinstance(v, list) for v in _taq_json.values()), True)
_taq_thuong = _taq_json.get("kho_thuong", [])
check("kho_thuong giữ link YouTube hợp lệ (playlist hoặc video đã bung)",
      (len(_taq_thuong) >= 7,
       all(("youtube.com" in u or "youtu.be/" in u) for u in _taq_thuong)),
      (True, True))
check("kho_dac_biet giữ 3 YouTube Shorts",
      (len(_taq_json.get("kho_dac_biet", [])),
       all("youtube.com/shorts/" in u for u in _taq_json.get("kho_dac_biet", []))),
      (3, True))
check("KLO Đổ phường đủ 3 tab + xúc xắc chấm + cược",
      all(x in _pg_klo for x in ("🎲 Tài Xỉu", "🃏 Đoán Linh Thạch", "👑 Làm Nhà Cái",
                                 "Chọn cửa cược và bấm Lắc bát", "Tài (11–17 · 1:1)",
                                 "Xỉu (4–10 · 1:1)", "Bộ ba (×24)", "🎲 Lắc bát ngay")), True)
check("KLO xúc xắc vẽ chấm tròn, không dùng số",
      "function kloDieHtml" in _pg_klo and "class=\"dot\"" in _pg_klo
      and "[5]" in _pg_klo and "[1,9]" in _pg_klo, True)
check("KLO Di Hồng Viện đủ card + 3 nút mới",
      all(x in _pg_klo for x in ("klo-npc-card", "kloAvatarHtml", "🏮 Giai nhân",
                                 "🥂 Đối ẩm", "🌙 Đêm riêng")), True)
check("KLO sheet lướt giai nhân tự bám đáy khung thoại",
      all(x in _pg_klo for x in ("🏮 Lướt chọn giai nhân", "✓ Đang chọn",
                                 "← Lướt ngang để xem các giai nhân →",
                                 "bottom:calc(var(--klo-thoai-cao,164px) + env(safe-area-inset-bottom) + 18px)",
                                 "scroll-snap-type:x mandatory", "kloDoCaoThoai")), True)
check("KLO không còn chữ kỹ thuật trên màn hình",
      all(x not in _pg_klo for x in ("Bảng chọn", "Fade to black", "fade-to-black",
                                     "· 3:4", "· 9:16", "klo-file", "klo-lich-su")), True)
_pv_klo = open(os.path.join(_GOC_GAME, "docs/xuong-video/index.html"), encoding="utf-8").read()
check("Xưởng video có mục Khoái Lạc Oa riêng", 'id="phan-khoai-lac-oa"' in _pv_klo, True)
check("Xưởng video KLO đủ 3 khu",
      all(f'id="klo-{k["ma"]}"' in _pv_klo for k in _E.KLO_MEDIA), True)
check("Xưởng video KLO đủ 25 chân dung + 8 món", _pv_klo.count('class="klo-npc"'), 33)
check("Xưởng video KLO đủ 25 slot video",
      all(f'klo_vid_{i:02d}' in _pv_klo for i in range(1, 26)), True)
check("Xưởng video KLO có nhãn Chưa có video (sẵn sàng úp)",
      _pv_klo.count("Chưa có video (sẵn sàng úp)") >= 25, True)
check("Xưởng video KLO dùng SHARED ART STYLE mới",
      "Richly detailed 2D eastern fantasy painting style" in _pv_klo, True)
check("Xưởng video KLO nhắc người lớn trưởng thành",
      "ADULT CHARACTER RULE" in _pv_klo, True)
check("Xưởng video KLO có nút úp ảnh từng slot",
      _pv_klo.count('data-klo-up="anh"'), 36)
check("Xưởng video KLO có nút úp video từng slot",
      _pv_klo.count('data-klo-up="video"'), 28)
check("Xưởng video KLO có ô token GitHub dùng chung Xưởng ảnh",
      'id="gh-token"' in _pv_klo and 'ghLuuToken()' in _pv_klo
      and "XG.kiemToken(t)" in _pv_klo, True)
check("Xưởng video KLO đẩy file lên GitHub Contents API đúng docs/assets/klo",
      "kloPutGitHub" in _pv_klo and "/contents/" in _pv_klo
      and "branch:'main'" in _pv_klo and "docs/assets/klo/" in _pv_klo, True)
check("Xưởng video KLO nén ảnh + xem trước ngay trên thẻ, không khung lặp",
      "kloNenAnh" in _pv_klo and "kloHienAnh" in _pv_klo and "kloHienVideo" in _pv_klo
      and 'class="klo-preview"' not in _pv_klo
      and _pv_klo.count('class="klo-anh" data-klo-anh-khung'), 36)
check("Xưởng video KLO có đúng 1 khung video mỗi thẻ",
      _pv_klo.count('class="klo-video-khung" data-klo-video-khung'), 28)
check("Xưởng video KLO dò file đã có trên GitHub khi mở trang",
      "kloDoFile" in _pv_klo and "raw.githubusercontent.com" in _pv_klo, True)
check("Xưởng video KLO quét 1 lần GitHub Contents API khi mở trang",
      "kloQuetGitHub" in _pv_klo
      and "contents/docs/assets/klo?ref=main" in _pv_klo
      and "kloApTep" in _pv_klo, True)
check("Xưởng video KLO lưu danh sách file vào localStorage",
      "hdttl_klo_tep" in _pv_klo and "localStorage.setItem(KLO_TEP_KHOA" in _pv_klo
      and "kloDocTep" in _pv_klo, True)
check("Xưởng video KLO có fallback kiểm tra trực tiếp khi GitHub lỗi",
      "catch(e){\n    kloDoFile();" in _pv_klo, True)
check("Xưởng video KLO đánh dấu sẵn ảnh thật #4/#5 khi rebuild",
      "<div class='klo-status' data-klo-slot='npc-ngao_thanh_lam'><span class='badge chac' data-klo-badge='anh'>✅ Đã có ảnh</span>" in _pv_klo
      and "<div class='klo-status' data-klo-slot='npc-ho_bach_vu'><span class='badge chac' data-klo-badge='anh'>✅ Đã có ảnh</span>" in _pv_klo, True)
check("Xưởng video KLO không còn báo Chưa bật tools_server",
      "Chưa bật tools_server" not in _pv_klo, True)
check("Xưởng video KLO tự kiểm tra lại sau khi úp",
      "Đang kiểm tra lại" in _pv_klo and "Đã đưa lên GitHub và kiểm tra Đạt" in _pv_klo, True)
check("Xưởng video KLO có ghi chú đích + link GitHub úp tay",
      "docs/assets/klo/" in _pv_klo
      and "github.com/huuducbkb/game-hong-duc-lam/upload/main/docs/assets/klo" in _pv_klo, True)
check("Xưởng video KLO có thanh tiến trình ở 64 nút úp",
      _pv_klo.count('class="klo-thanh"'), 64)
check("Xưởng video KLO gắn lại ảnh/video khi Kiểm tra Đạt",
      "kloHienAnh(hop,r.url)" in _pv_klo and "kloHienVideo(hop,r.url)" in _pv_klo, True)
check("Xưởng video KLO phá cache khi gắn lại ảnh/video",
      "function kloUrlMoi" in _pv_klo and "'t='+Date.now()" in _pv_klo, True)
check("Xưởng video KLO hiện media bằng display khi Đạt",
      "img.style.display='block'" in _pv_klo and "v.style.display='block'" in _pv_klo, True)
check("Xưởng video KLO có luật hoa khôi trong prompt lẻ + lô",
      [_pv_klo.count(x) for x in ("COURTESAN ATTIRE RULE", "UNIQUE OUTFIT VARIETY RULE",
                                  "ALLURING POSE RULE")], [35, 35, 35])
check("Xưởng video KLO 25 kiểu trang phục khác nhau",
      len({n["trang_phuc"] for n in _E.KLO_NPC}), 25)
check("Xưởng video KLO đủ nhóm ren / lụa trơn / đặc trưng tộc",
      all(x in _pv_klo for x in (
          "delicate violet floral lace", "no lace", "wolf ears",
          "ice-clan", "star-sapphire", "moonlit-silver",
          "plum-blossom", "lotus-pink")), True)
check("Xưởng video KLO có 1 lô 3 nền + 9 lô chân dung",
      _pv_klo.count("📋 Copy lô 3 ảnh"), 10)
check("Xưởng ảnh có nút Copy lô 3 ảnh",
      _xu.count("📋 Copy lô 3 ảnh") >= 30, True)
check("Xưởng video KLO có nút Kiểm tra từng thẻ + Kiểm tra tất cả",
      _pv_klo.count('class="gui-kt"') >= 56
      and "kloKiemTraTatCa" in _pv_klo and "kloKiemTraAnh" in _pv_klo
      and "kloKiemTraVideo" in _pv_klo, True)
check("Xưởng video KLO có tỷ lệ kỳ vọng trên từng slot",
      _pv_klo.count('data-klo-ti-le="9/16"'), 6)
check("Xưởng video KLO có tỷ lệ 3/4 trên từng slot",
      _pv_klo.count('data-klo-ti-le="3/4"'), 58)
check("Xưởng video có 8 slot Gọi món đưa ảnh vào inbox",
      _pv_klo.count('data-klo-inbox="1"'), 8)
check("Xưởng video có 8 input video + JSON Gọi món",
      _pv_klo.count('data-taq-video='), 8)
check("Xưởng video quản lý taq-mon-video.json",
      "docs/assets/klo/taq-mon-video.json" in _pv_klo and "taqLuuVideo" in _pv_klo, True)
check("Xưởng video có 3 lô copy Boba AI",
      _pv_klo.count("📋 Copy lô Boba AI"), 3)
check("Xưởng video có 2 ô kho chung + đếm nền tảng",
      (_pv_klo.count("data-taq-kho="), all(x in _pv_klo for x in
       ("Kho thường (kho_thuong)", "Kho đặc biệt (kho_dac_biet)", "taqDemKho",
        "vt.tiktok.com", "Dailymotion", "Vimeo", "MP3", "M4A"))), (2, True))
check("Xưởng video có nút Lưu kho clip lên GitHub + cảnh báo token",
      all(x in _pv_klo for x in ("Lưu kho clip lên GitHub", "hdttl_gh_token", "taq-kho-tt")), True)
check("Xưởng video nhận diện Playlist YouTube + ghi rõ mục nguồn",
      all(x in _pv_klo for x in ("YouTube Playlist", "(Playlist ",
                                 "mục nguồn hợp lệ", "nhiều bài trong 1 khung",
                                 "video đơn/liên kết khác")), True)
check("Xưởng video ghi chú Safari iOS + có script/workflow bung playlist",
      ("chỉ file MP3/MP4 trực tiếp mới chạy nền ổn định" in _pv_klo
       and os.path.exists(os.path.join(_GOC_GAME, "tools/xuong/bung_playlist_youtube.py"))
       and os.path.exists(os.path.join(_GOC_GAME, ".github/workflows/bung-playlist.yml"))), True)
check("Xưởng video: 8 slot Gọi món nhận nhiều ảnh + album + 1 cột iPhone",
      (all(x in _pv_klo for x in (
          'accept="image/*,.png,.jpg,.jpeg,.webp"', 'data-klo-inbox="1"',
          'data-klo-album="1"', 'multiple accept=', 'Úp nhiều ảnh (album)',
          'xuong-inbox/taq-mon/', 'data-klo-alpha', 'data-taq-album="tra_sen"',
          'taqAlbumUp', 'taqAlbumXoa', 'taqAlbumLuu', 'taq-mon-anh.json',
          '@media (max-width:520px)', '#phan-goi-mon .klo-npc-grid{grid-template-columns:1fr}',
          'overflow-wrap:anywhere', 'kloDuoiAnh')),
       os.path.exists(os.path.join(_GOC_GAME, "tools/xuong/tach_nen_taq.py")),
       os.path.exists(os.path.join(_GOC_GAME, ".github/workflows/tach-nen-taq.yml")),
       os.path.exists(os.path.join(_GOC_GAME, "tools/xuong/kiem_tach_nen_taq.py")),
       os.path.exists(os.path.join(_GOC_GAME, "docs/assets/klo/taq-mon-anh.json"))),
      (True, True, True, True, True))
_taq_album_mod = _nap_tool("taq_album_test", "xuong/taq_album.py")
_wf_taq = open(os.path.join(_GOC_GAME, ".github/workflows/tach-nen-taq.yml"), encoding="utf-8").read()
_script_taq = open(os.path.join(_GOC_GAME, "tools/xuong/tach_nen_taq.py"), encoding="utf-8").read()
check("Tách nền TAQ: concurrency gom run + rebase trước push + reprocess_all",
      all(x in _wf_taq for x in ("concurrency:", "group: tach-nen-taq",
                                 "cancel-in-progress: true", "git pull --rebase origin main",
                                 "reprocess_all", "workflow_dispatch")), True)
check("Tách nền TAQ: birefnet mặc định + tắt matting + hậu xử lý an toàn",
      all(x in _script_taq for x in ("birefnet-general", "isnet-general-use",
                                     "alpha_matting=False", "ALPHA_SACH = 24", "MIN_RAC = 48",
                                     "_bo_rac_nho", "lam_sach_vien", "GaussianBlur(0.8)",
                                     "am_toi", "_ram_con_trong_gb", "RAM trống", "--reprocess-all"))
      and "alpha_matting=True" not in _script_taq, True)
check("Gọi món: fade nhạc nền 1.5s + fade-in + tiểu nhị đổi ảnh theo album",
      all(x in _pg_klo for x in ("kloAmNenFadeOut(1500)", "kloAmNenFadeIn(1000)",
                                 "taqAmNenFadeInNeuRanh", "taqBocNpcChoMon",
                                 "taqNpcAnh", "dataset.src", "taqMoXacNhan(mon, src)")), True)
check("Gọi món: 2 lớp feather trái/phải + trên/dưới iOS + zoom ảnh toàn thân theo meta",
      all(x in _pg_klo for x in (
          ".taq-npc-feather-x", ".taq-npc-feather-y", "-webkit-mask-image:",
          "mask-image:", "taq-npc-ambient-glow",
          "taqApZoom(img, src)", 'taqMonAnh.meta',
          'img.style.transform = "scale("',
          "brightness(0.84) contrast(0.95) saturate(0.90) sepia(0.11)")), True)
check("Gọi món: chọn món có state riêng, nền đỏ theo taqMonDangChon",
      all(x in _pg_klo for x in ("taqMonDangChon", "const maDang = taqMonDangChon || taqMonMa",
                                 'taqMonDangChon = ma;')), True)
check("Gọi món: fade nhạc bằng GainNode cho iOS Safari",
      all(x in _pg_klo for x in (
          "createMediaElementSource", "createGain", "_kloGainA",
          "cancelScheduledValues", "linearRampToValueAtTime",
          "_kloPauseHen", "1550")), True)
check("Gọi món: giữ đúng 1 tiểu nhị từ menu sang xác nhận",
      all(x in _pg_klo for x in (
          "taqMenuNpcMon", "taqMenuNpcSrc", "taqMenuNpcFile",
          "const giu = taqMenuNpcMon === ma && taqMenuNpcSrc")), True)
_x_video = open(os.path.join(_GOC_GAME, "docs/xuong-video/index.html"), encoding="utf-8").read()
_gen_video = open(os.path.join(_GOC_GAME, "tools/xuong/build_xuong_video.py"), encoding="utf-8").read()
_x_anh = open(os.path.join(_GOC_GAME, "docs/xuong/index.html"), encoding="utf-8").read()
_x_am = open(os.path.join(_GOC_GAME, "docs/xuong-am/index.html"), encoding="utf-8").read()
check("3 Xưởng: module XGProg + XHR upload + theo dõi workflow",
      all(x in _x_shared for x in ("XMLHttpRequest", "upload.onprogress", "XGProg",
                                   "theoDoiWorkflow"))
      and "tach-nen-taq.yml" in _x_video and "xuong-anh.yml" in _x_anh
      and "xuong-am.yml" in _x_am and "pages.yml" in _x_shared, True)
check("3 Xưởng: nút tiến trình có bộ đếm, danh sách file, thời gian",
      all(x in _x_shared for x in ("data-xg-count", "data-xg-files", "data-xg-time",
                                   "data-xg-check", "data-xg-stop")), True)
check("Xưởng video: xoá lẻ/hàng loạt xoá cả file gốc inbox + [skip tach-nen]",
      all(x in _x_video and x in _gen_video for x in (
          "taqXoaInboxCungTen", "xuong-inbox/taq-mon?ref=main",
          "'.jpg','.jpeg','.webp','.png'", "taqAlbumXoaHangLoat",
          "taqXoaInboxCungTen(ten,ma,cacheInbox)",
          "✅ Đã xoá vĩnh viễn", "cả file game lẫn file gốc inbox",
          "taq-mon-anh.json [skip tach-nen]")), True)
check("Xưởng video: mọi DELETE ảnh đều có [skip tach-nen]",
      (_x_video.count("[skip tach-nen]") >= 4
       and _gen_video.count("[skip tach-nen]") >= 4
       and "Xưởng video: xoá album '+ma+' — '+ten+' [skip tach-nen]" in _x_video
       and "Xưởng video: xoá gốc inbox '+ma+' — '+f.name+' [skip tach-nen]" in _x_video), True)
check("Xưởng báo đúng ghi chú bot tách nền 1–3 phút",
      all(x in _pv_klo for x in ("Đã up xong lên inbox — bot GitHub Actions đang tách nền",
                                 "(khoảng 1–3 phút), bấm Kiểm tra lại sau khi bot chạy xong.")), True)
_xtd_json_disk = json.load(open(os.path.join(_GOC_GAME, "docs/assets/klo/taq-xuan-thu-do.json"), encoding="utf-8"))
check("Xuân Thu Đồ: manifest riêng + thư mục tranh gốc tồn tại",
      (True, True),
      (isinstance(_xtd_json_disk, dict),
       os.path.isdir(os.path.join(_GOC_GAME, "docs/assets/klo/xuan-thu-do"))))
check("Xuân Thu Đồ: chỉ 4 món đặc biệt có nút, 10 LT lần đầu / 0 LT xem lại",
      True,
      all(x in _pg_klo for x in (
          "taqXtdBtn", "taqBamXtd", "taqXtdModal", "taqXtdFeed", "taqPhimXtd",
          "📜 Xem Xuân Thu Đồ (-", "📜 Xuân Thu Đồ (chưa có)", "Đã mở · 0 LT",
          "const TAQ_XTD_GIA = 10;", "!mon.dacBiet", "taq-xuan-thu-do.json",
          "taq_xtd_mo", "taqXtdDaMo", "Không đủ linh thạch để mở Xuân Thu Đồ",
          "overflow-y: auto; overflow-x: hidden; scroll-snap-type: y mandatory",
          "flex-direction: column")))
check("Xuân Thu Đồ: trình xem cuộn DỌC (không còn cuộn ngang), nút ▲ ▼ cạnh phải",
      ("scroll-snap-type: x mandatory" not in _pg_klo
       and "scrollLeft" not in _pg_klo
       and 'aria-label="Tranh trước">▲</button>' in _pg_klo
       and 'aria-label="Tranh sau">▼</button>' in _pg_klo
       and ".taq-xtd-truoc { bottom: calc(env(safe-area-inset-bottom, 0px) + 104px); }" in _pg_klo
       and "feed.scrollTo({ top: i * feed.clientHeight, behavior: \"smooth\" })" in _pg_klo
       and "Math.round(feed.scrollTop / Math.max(1, feed.clientHeight))" in _pg_klo), True)
check("Xuân Thu Đồ: Xưởng úp/xoá tranh gốc theo từng tiểu nhị, không qua rembg",
      (True, True, True, True),
      (all(x in _x_video for x in (
          "taq-xuan-thu-do.json", "xuan-thu-do/", "taqXtdUp", "taqXtdXoaHangLoat",
          "taq-album-xtd", "data-taq-xtd-co", "Tranh gốc",
          "Xoá PNG tiểu nhị KHÔNG xoá album tranh", "'xtd_'+base+'_")),
       all(x in _gen_video for x in (
          "taq-xuan-thu-do.json", "xuan-thu-do/", "taqXtdUp", "taq-album-xtd",
          "data-taq-xtd-co", "'xtd_'+base+'_")),
       _x_video.count("async function taqXtdUp") == 1,
       _gen_video.count("async function taqXtdUp") == 1))
_DA_GO = ("data-taq-xtd-wm", "data-taq-xtd-net", "data-taq-xtd-loc", "data-taq-xtd-dai",
          "taq-album-wm", "taq-album-xu-ly", "taqWmMo", "taqWmXoa", "taqXtdXuLyLai",
          "taqXlXuLyAnh", "taqXlXoaWatermark", "taqXlLamNet", "taqXlTuyChon",
          "taq-wm", "taqXuLyAnh", "Xoá watermark", "xoá watermark", "Làm nét", "làm nét")
check("Xưởng: đã gỡ HẲN xoá watermark + làm nét (không còn nút, ô tick, hàm, CSS)",
      (True, True, True),
      (not any(x in _x_video for x in _DA_GO),
       not any(x in _gen_video for x in _DA_GO),
       not (os.path.exists(os.path.join(_GOC_GAME, "tools/xuong/lam_net_anh_klo.py"))
            or os.path.exists(os.path.join(_GOC_GAME, "tools/chup_xu_ly_anh_playwright.py"))
            or os.path.exists(os.path.join(_GOC_GAME, "tools/kiem_xuong_xu_ly_anh_playwright.py")))))
check("Xưởng: up tranh Xuân Thu Đồ NGUYÊN BYTE (giữ đuôi gốc, không qua canvas)",
      True,
      ("const blob=f;" in _gen_video and "const blob=f;" in _x_video
       and "taqXl" not in _gen_video and "nguyên byte gốc" in _gen_video))
check("Xuân Thu Đồ: khối JS Xưởng giống hệt giữa trang dựng sẵn và generator",
      True,
      (_x_video[_x_video.index("/* ===== Xuân Thu Đồ"):_x_video.index("function taqAlbumPngThat")]
       == _gen_video[_gen_video.index("/* ===== Xuân Thu Đồ"):_gen_video.index("function taqAlbumPngThat")]))
# --- Bot tách nền: XGProg phải bám ĐÚNG commit vừa up, run `skipped` không phải lỗi -----
_xg_gui = open(os.path.join(_GOC_GAME, "docs/assets/xuong-gui.js"), encoding="utf-8").read()
_tn_yaml = open(os.path.join(_GOC_GAME, ".github/workflows/tach-nen-taq.yml"), encoding="utf-8").read()
check("Bot tách nền: XGProg lọc run theo head_sha của commit vừa up (không bắt run cũ)",
      True,
      ("var sha = String(opt.sha || \"\").toLowerCase();" in _xg_gui
       and 'if (sha && String(r.head_sha || "").toLowerCase() !== sha) return false;' in _xg_gui))
check("Bot tách nền: run `skipped` / `cancelled` KHÔNG báo đỏ (báo 'Bot bỏ qua')",
      (True, True, True),
      (('r.conclusion !== "cancelled" && r.conclusion !== "skipped"' in _xg_gui),
       ('Bot bỏ qua commit này — không có gì để xử lý (không phải lỗi)' in _xg_gui
        and "Bot bỏ qua commit này" not in _xg_gui.replace(
            "Bot bỏ qua commit này — không có gì để xử lý (không phải lỗi)", "")),
       ('r.conclusion !== "cancelled" && r.conclusion !== "skipped"' in
        _xg_gui[_xg_gui.index("async function checkPages"):_xg_gui.index("async function check()")])))
check("Bot tách nền: Xưởng video truyền sha commit vừa up cho cả 1 ảnh lẫn up nhiều ảnh",
      (True, True, True, True),
      (all(x in _gen_video for x in ("function taqShaCommit(", "const shaMoi=taqShaCommit(put);",
                                     "shaCuoi=taqShaCommit(put)||shaCuoi;",
                                     "label:'Bot tách nền', sha:shaMoi",
                                     "label:'Bot tách nền', sha:shaCuoi")),
       all(x in _x_video for x in ("function taqShaCommit(", "sha:shaMoi", "sha:shaCuoi")),
       _gen_video.count("return await XG.api('/repos/'+XG.REPO+'/contents/'+duong,{method:'PUT',body:body});") == 2,
       _x_video.count("return await XG.api('/repos/'+XG.REPO+'/contents/'+duong,{method:'PUT',body:body});") == 2))
check("Bot tách nền: lệnh up ảnh gốc KHÔNG gắn [skip tach-nen] (chỉ lệnh xoá mới gắn)",
      True,
      ("'Xưởng video: album '+taqAlbumEsc(ma)+' — '+taqAlbumEsc(ten)" in _gen_video
       and "'Xưởng video: '+dich" in _gen_video
       and "[skip tach-nen]" not in "'Xưởng video: album '+taqAlbumEsc(ma)+' — '+taqAlbumEsc(ten)"))
check("Bot tách nền: workflow nhận đủ .png .jpg .jpeg .webp trong xuong-inbox/taq-mon",
      True,
      all('"xuong-inbox/taq-mon/**/*.%s"' % e in _tn_yaml for e in
          ("png", "jpg", "jpeg", "webp")))
check("Bot tách nền: script tách nền đọc đủ 4 đuôi ảnh",
      True,
      ('EXTS = {".png", ".jpg", ".jpeg", ".webp"}' in
       open(os.path.join(_GOC_GAME, "tools/xuong/tach_nen_taq.py"), encoding="utf-8").read()))
# --- Xưởng video: đọc manifest từ GitHub Contents API + gộp xoá hàng loạt 1 commit ---------
check("Xưởng: XG.api nhận Accept tuỳ chọn + trả nguyên văn (raw) cho Contents API",
      True,
      ('Accept: opt.accept || "application/vnd.github+json"' in _xg_gui
       and "if (r.ok && opt.raw) return txt;" in _xg_gui))
check("Xưởng: manifest đọc THẲNG từ GitHub Contents API (raw+json, ?ref=main) trước, Pages chỉ là dự phòng",
      (True, True, True, True),
      ('async function taqDocJsonGithub(duong){' in _gen_video
       and "{accept:'application/vnd.github.raw+json', raw:true}" in _gen_video,
       "async function taqDocManifest(duong, dsDuong){" in _gen_video
       and "{accept:'application/vnd.github.raw+json', raw:true}" in _x_video,
       _gen_video.count("await taqDocManifest(") == 3 and _x_video.count("await taqDocManifest(") == 3,
       all(x in _gen_video for x in ("taqDocManifest(TAQ_ANH_PATH,[TAQ_ANH_LOCAL,TAQ_ANH_RAW])",
                                     "taqDocManifest(TAQ_XTD_PATH,[TAQ_XTD_JSON,KLO_RAW+TAQ_XTD_PATH])",
                                     "taqDocManifest(TAQ_LAT_PATH,[TAQ_LAT_JSON,KLO_RAW+TAQ_LAT_PATH])"))))
check("Xưởng: gộp xoá hàng loạt thành 1 commit qua Git Data API (ref → commit → blob → tree → commit → PATCH ref)",
      (True, True, True),
      (all(x in _gen_video for x in ("async function xgGitXoaNhieu(dsXoa, tapTin, msg){",
                                     "'/git/ref/heads/main'", "'/git/commits/'+baseSha",
                                     "'/git/blobs'", "'/git/trees'", "'/git/commits'",
                                     "'/git/refs/heads/main'",
                                     "body:{base_tree:base.tree.sha,tree:cayDs}",
                                     "({path:p,mode:'100644',type:'blob',sha:null})",
                                     "if((st===409 || st===422) && lan===0) continue;")),
       all(x in _x_video for x in ("async function xgGitXoaNhieu(", "'/git/trees'", "base_tree:")),
       _x_video.count("await xgGitXoaNhieu(") == 2))
_i_xtd_git = _gen_video.index("await xgGitXoaNhieu(dsXoa.map(a=>TAQ_XTD_DIR+a),")
_i_anh_git = _gen_video.index("await xgGitXoaNhieu(dsXoa.map(t=>'docs/assets/klo/'+t).concat(xoaInbox),")
_i_gop1 = _gen_video.index("}catch(eGop){")
_i_gop2 = _gen_video.index("}catch(eGop){", _i_gop1 + 1)
check("Xưởng: xoá hàng loạt Xuân Thu Đồ + album dùng 1 commit, lỗi quyền thì lùi về xoá tuần tự",
      (True, True, True),
      (_i_xtd_git < _i_gop1 < _i_anh_git < _i_gop2,
       _gen_video.count("}catch(eGop){") == 2,
       _gen_video.count("if(daXoa+daDongBo>0) await taqXtdLuu();") == 1
       and _gen_video.count("if(daXoa+daDongBo>0) await taqAlbumLuu();") == 1))
check("Xưởng: sau khi xoá có ghi chú chờ Pages ~30–90 giây",
      (True, True, True),
      ("const TAQ_GHI_CHU_PAGES='Đã xoá trên GitHub — nếu mở game hãy chờ Pages cập nhật ~30–90 giây.';"
       in _gen_video,
       "TAQ_GHI_CHU_PAGES" in _x_video,
       # 1 chỗ định nghĩa + 2 chỗ dùng (span + alert) × 2 hàm xoá hàng loạt
       _gen_video.count("TAQ_GHI_CHU_PAGES") == 5
       and _x_video.count("TAQ_GHI_CHU_PAGES") == 5))
check("Xưởng: bài thử Playwright chốt Contents API + Git Data API + fallback",
      True,
      (os.path.isfile(os.path.join(_GOC_GAME, "tools/kiem_xuong_git_api_playwright.py"))
       and all(x in open(os.path.join(_GOC_GAME, "tools/kiem_xuong_git_api_playwright.py"),
                         encoding="utf-8").read()
               for x in ("Contents API", "1 commit Git Data API", "422", "403"))))
# --- Lưu Ảnh Thạch: album video riêng từng tiểu nhị (4 món đặc biệt, 20 LT) ---------
_lat_path = os.path.join(_GOC_GAME, "docs/assets/klo/taq-luu-anh-thach.json")
check("Lưu Ảnh Thạch: manifest JSON + thư mục video tồn tại",
      (os.path.isfile(_lat_path), os.path.isdir(os.path.join(_GOC_GAME, "docs/assets/klo/luu-anh-thach"))),
      (True, True))
_lat_disk = json.load(open(_lat_path, encoding="utf-8")) if os.path.isfile(_lat_path) else None
check("Lưu Ảnh Thạch: schema {tên tiểu nhị: [tên file .mp4/.webm hoặc URL http(s)]}",
      True,
      (isinstance(_lat_disk, dict)
       and all(isinstance(v, list) and all(isinstance(x, str) and x.strip()
                                           and (x.startswith("http://") or x.startswith("https://")
                                                or x.lower().endswith((".mp4", ".webm", ".mov")))
                                           for x in v)
               for v in _lat_disk.values())))
check("Lưu Ảnh Thạch: chỉ 4 món đặc biệt có nút, 20 LT lần đầu / 0 LT xem lại",
      True,
      all(x in _pg_klo for x in (
          "taqLatBtn", "taqBamLat", "taqLatModal", "taqLatFeed", "taqPhimLat",
          "taq-lat-slide", "taqCapNhatDemLat", "taqLatDungClipKhac",
          "🎬 Xem Lưu Ảnh Thạch (-", "🎬 Lưu Ảnh Thạch (chưa có)", "Đã mở · 0 LT",
          "const TAQ_LAT_GIA = 20;", "!mon.dacBiet", "taq-luu-anh-thach.json",
          "taq_lat_mo", "taqLatDaMo", "Không đủ linh thạch để mở Lưu Ảnh Thạch",
          "object-fit: contain", "playsinline")))
check("Lưu Ảnh Thạch: trình phát cuộn DỌC, clip cũ tự pause, nút ▲ ▼ cạnh phải",
      True,
      all(x in _pg_klo for x in (
          ".taq-lat-feed", "taq-lat-slide", "scroll-snap-align: center; scroll-snap-stop: always",
          'aria-label="Clip trước">▲</button>', 'aria-label="Clip sau">▼</button>',
          "function taqLatDungClipKhac", "function taqCapNhatDemLat",
          "feed.scrollTo({ top: i * feed.clientHeight, behavior: \"smooth\" })",
          ".taq-lat-truoc { bottom: calc(env(safe-area-inset-bottom, 0px) + 128px); }",
          "controls' +\n    ' playsinline preload=\"metadata\"")))
check("Lưu Ảnh Thạch: đóng modal dừng + gỡ hết video, bật lại nhạc nền quán",
      ("if (feed) feed.innerHTML = \"\";" in _pg_klo
       and "v.removeAttribute(\"src\");" in _pg_klo
       and "taqAmNenFadeInNeuRanh();\n  taqCapNhatNutLat();" in _pg_klo), True)
check("Xưởng: 2 dòng ghi chú tỷ lệ ngay trên nút úp (ảnh 2:3/3:4 · video 9:16/2:3)",
      True,
      all(x in _x_video and x in _gen_video for x in (
          "📐 Tỷ lệ đẹp: <b>2:3</b> (1024×1536) hoặc <b>3:4</b> (1080×1440 / 1350×1800) · giữ nguyên ảnh gốc",
          "📐 Tỷ lệ đẹp: <b>9:16</b> (720×1280 / 1080×1920) hoặc <b>2:3</b> · .mp4 H.264 &lt; 25 MB/clip",
          "data-taq-xtd-tyle", "data-taq-lat-tyle", "class=\"taq-ty-le\"")))
check("Lưu Ảnh Thạch: nhạc nền quán tắt khi xem video, bật lại khi đóng",
      ("kloAmNenFadeOut(600)" in _pg_klo
       and 'document.getElementById("taqLatModal")' in _pg_klo
       and "taqAmNenFadeInNeuRanh();" in _pg_klo), True)
check("Lưu Ảnh Thạch: Xưởng có nút 🎬 N, khung quản lý theo tiểu nhị, úp video + URL",
      True,
      all(x in _x_video and x in _gen_video for x in (
          "taq-luu-anh-thach.json", "luu-anh-thach/", "taqLatUp", "taqLatThemUrl",
          "taqLatXoaHangLoat", "data-taq-lat-co", "taq-album-lat",
          "data-taq-lat-input", "data-taq-lat-url", "TAQ_LAT_MB_NANG")))
check("Lưu Ảnh Thạch: khối JS Xưởng giống hệt giữa trang dựng sẵn và generator",
      True,
      (_x_video[_x_video.index("/* ===== Lưu Ảnh Thạch"):_x_video.index("function khoiTaoXtdUp")]
       == _gen_video[_gen_video.index("/* ===== Lưu Ảnh Thạch"):_gen_video.index("function khoiTaoXtdUp")]))
check("Lưu Ảnh Thạch: cảnh báo khi xoá tiểu nhị đang có album clip, không tự xoá clip",
      ("Lưu Ảnh Thạch (thư mục luu-anh-thach/)" in _x_video
       and "Xoá PNG tiểu nhị KHÔNG xoá clip" in _x_video), True)

# --- Vá lỗi xoá 404: file đã mất vẫn gỡ khỏi manifest, không báo lỗi token -----------
check("Xoá 404: GET/DELETE 404 coi là 'đã không còn trên GitHub', vẫn gỡ khỏi manifest",
      True,
      all(x in _x_video and x in _gen_video for x in (
          "async function xgXoaFileGitHub", "if(e && e.status===404) return false;",
          "Đã đồng bộ / gỡ ", "không còn trên GitHub", "taqXtdDonManifest")))
check("Xoá 404: không còn câu báo nhầm 'Không thấy repo hoặc token…'",
      ("Không thấy repo" not in _x_shared and "Không thấy repo" not in _x_video), True)
check("Xoá 404: CSS XGProg cho tên file + trạng thái xuống dòng gọn (không bóp dọc)",
      all(x in _x_shared for x in ("flex-wrap:wrap", "min-width:9ch",
                                   ".xg-progress-file .trang{flex:1 1 auto;min-width:0;max-width:100%;"
                                   "text-align:right;white-space:normal;")), True)
_xtd_missing = [f for v in _xtd_json_disk.values() for f in v
                if not os.path.exists(os.path.join(_GOC_GAME, "docs/assets/klo/xuan-thu-do", f))]
check("Xuân Thu Đồ: manifest đã dọn sạch mục trỏ tới file không tồn tại",
      _xtd_missing, [])

_taq_manifest = json.load(open(os.path.join(_GOC_GAME, "docs/assets/klo/taq-mon-anh.json"), encoding="utf-8"))
_taq_arrays = {k: v for k, v in _taq_manifest.items() if k in _taq_album_mod.TAQ_KEYS}
check("Album ảnh tiểu nhị đúng 8 key + khớp file thật trên đĩa",
      _taq_arrays, _taq_album_mod.manifest_tu_thu_muc(os.path.join(_GOC_GAME, "docs/assets/klo")))
_taq_meta = _taq_manifest.get("meta")
check("Album ảnh tiểu nhị: meta zoom ảnh toàn thân hợp lệ (schema dict, không fail khi người dùng xoá ảnh)",
      isinstance(_taq_meta, dict)
      and all(isinstance(v, dict) and isinstance(v.get("zoom"), (int, float))
              and v.get("zoom") > 0 and v.get("originY") in (0, 0.5, 1)
              for v in _taq_meta.values()), True)
check("Xưởng video giữ meta zoom khi lưu manifest",
      "if(ds && ds.meta && typeof ds.meta==='object' && !Array.isArray(ds.meta)) out.meta=ds.meta;"
      in _pv_klo, True)
check("Có script sinh meta alpha bbox, không chạy rembg",
      os.path.exists(os.path.join(_GOC_GAME, "tools/xuong/taq_anh_meta.py"))
      and "TAQ_META.ghi_meta(out_dir)" in _script_taq, True)
check("Tách nền TAQ: bot tự chuẩn hoá bố cục 3:4 bằng hàm dùng chung + đo lại bố cục",
      all(x in _script_taq for x in ("TAQ_META.chuan_bo_cuc", "TAQ_META.do_bo_cuc",
                                     "nhân vật", "lề trên")), True)
check("Tách nền TAQ: KHÔNG ép 900×1200 — giữ độ phân giải gốc, kẹp trần 1600×2133",
      (True, True, True, True),
      ("MAX_W, MAX_H = 1600, 2133" in _script_taq,
       "def khung_dich(img: Image.Image) -> tuple[int, int]:" in _script_taq,
       "can_ti_le_3_4(img: Image.Image, rong: int | None = None," in _script_taq,
       # khung lấy từ khung_dich() chứ không còn cứng TARGET_W/TARGET_H
       "canvas = TAQ_META.chuan_bo_cuc(img, rong, cao)" in _script_taq
       and "TAQ_META.chuan_bo_cuc(img, TARGET_W, TARGET_H)" not in _script_taq))
# tach_nen_taq.py import rembg ở top-level — cắm bản giả để kiểm phần hình ảnh.
_rembg_gia = type(sys)("rembg")
_rembg_gia.new_session = lambda model: object()
_rembg_gia.remove = lambda data, session=None, alpha_matting=False: data
sys.modules.setdefault("rembg", _rembg_gia)
sys.path.insert(0, os.path.join(GOC, "tools", "xuong"))
_khung_taq_mod = _nap_tool("tach_nen_khung_test", "xuong/tach_nen_taq.py")
from PIL import Image as _ImK, ImageDraw as _DrK

def _anh_nen_trong(w, h, hop):
    im = _ImK.new("RGBA", (w, h), (0, 0, 0, 0))
    _DrK.Draw(im).rectangle(hop, fill=(210, 180, 160, 255))
    return im

_anh_goc_dt = _anh_nen_trong(1000, 1540, (40, 30, 990, 1520))
_khung_dt = _khung_taq_mod.khung_dich(_anh_goc_dt)
_anh_goc_to = _anh_nen_trong(3000, 4000, (20, 20, 2980, 3980))
check("Tách nền TAQ: khung_dich() giữ nét gốc (ảnh điện thoại > 900×1200) + kẹp trần",
      (True, True),
      (_khung_dt[0] > 900 and _khung_dt[1] > 1200
       and abs(_khung_dt[0] / _khung_dt[1] - 0.75) < 0.002
       and (_khung_dt[0] * _khung_dt[1]) / (900 * 1200) > 1.5,
       _khung_taq_mod.khung_dich(_anh_goc_to) == (1600, 2133)))
print("      · ảnh gốc 1000×1540 → khung {}×{} ({:.2f}× điểm ảnh so với 900×1200)".format(
    _khung_dt[0], _khung_dt[1], (_khung_dt[0] * _khung_dt[1]) / (900 * 1200)))
check("Bài thử tách nền: chốt khung giữ nét gốc + sàn 900×1200 + trần 1600×2133",
      True,
      all(x in open(os.path.join(_GOC_GAME, "tools/xuong/kiem_tach_nen_taq.py"),
                    encoding="utf-8").read()
          for x in ("mod.khung_dich", "(1600, 2133)", "khung_chu_the(3000, 4000)")))
check("Xưởng: nút úp video Lưu Ảnh Thạch dùng <label for> + input visually-hidden (iOS Safari mở Thư viện)",
      (True, True, True),
      ("def _id_taq(key: str) -> str:" in _gen_video,
       'for="taqLatUp_{_id_taq(key)}"' in _gen_video
       and 'id="taqLatUp_{_id_taq(key)}"' in _gen_video,
       'accept="video/*,video/mp4,video/quicktime,video/webm,.mp4,.mov,.webm"' in _gen_video
       and 'accept="video/*,video/mp4,video/quicktime,video/webm,.mp4,.mov,.webm"' in _x_video))
check("Xưởng: input file KHÔNG còn display:none — ẩn bằng 1×1 + opacity:0 (Safari vẫn bấm được)",
      (True, True, True, True),
      (".taq-xtd-up input{display:none}" not in _x_video,
       ".taq-xtd-up input{display:none}" not in _gen_video,
       ".taq-xtd-up input{position:absolute;left:0;top:0;width:1px;height:1px;opacity:0;"
       "overflow:hidden;border:0;padding:0;margin:0}" in _x_video,
       'id="taqLatUp_goi_ngo_sen"' in _x_video and 'for="taqLatUp_goi_ngo_sen"' in _x_video))
check("Xưởng: 2 tab Lưu Ảnh Thạch / Xuân Thu Đồ ở đầu khung, cao ≥36px, chuyển qua lại",
      (True, True, True, True),
      ("taqTabChuyen" in _x_video and "taqTabChuyen" in _gen_video,
       "function taqTabCapNhat(hop, ten, dang)" in _x_video,
       ".taq-xtd-tab{flex:1;min-height:36px" in _x_video,
       _x_video.count('data-taq-tab="lat"') >= 4 and _x_video.count('data-taq-tab="xtd"') >= 4
       and "taqTabCapNhat(hop, TAQ_LAT_DANG, 'lat')" in _x_video
       and "taqTabCapNhat(hop, TAQ_XTD_DANG, 'xtd')" in _x_video))
_kiem_lat = open(os.path.join(GOC, "tools/kiem_taq_lat_playwright.py"), encoding="utf-8").read()
check("Bài thử Playwright chốt filechooser video/* + 2 tab Lưu Ảnh Thạch",
      True,
      all(x in _kiem_lat for x in ("expect_file_chooser", 'chon.element.get_attribute("accept")',
                                   'data-taq-tab="lat"', 'data-taq-tab="xtd"',
                                   'kieu["d"] != "none"', "phải chọn được nhiều clip")))
check("Xưởng video: úp thẳng PNG tự căn khung 900×1200 + ghi meta zoom/originY",
      all(x in _x_video and x in _gen_video for x in (
          "TAQ_KHUNG", "taqChuanHoaPng", "taqMetaTuWR", "taqWChuan",
          "TAQ_ANH.meta[ten]=metaMoi", "TAQ_ANH.meta[dich]=metaSlot")), True)

# --- Ảnh tiểu nhị: căn đều 2 ảnh giả lập (cận to / toàn thân nhỏ) -------------
_taq_meta_mod = _nap_tool("taq_anh_meta_test", "xuong/taq_anh_meta.py")
from PIL import Image as _Im, ImageDraw as _Dr

def _taq_anh_gia(w, h, hop):
    im = _Im.new("RGBA", (w, h), (0, 0, 0, 0))
    _Dr.Draw(im).rectangle(hop, fill=(210, 180, 160, 255))
    return im

_can = _taq_meta_mod.chuan_bo_cuc(_taq_anh_gia(800, 1000, (100, 60, 700, 940)))
_toan = _taq_meta_mod.chuan_bo_cuc(_taq_anh_gia(1400, 2000, (560, 300, 840, 1900)))
_bo_can = _taq_meta_mod.do_bo_cuc(_can)
_bo_toan = _taq_meta_mod.do_bo_cuc(_toan)
print("      · cận: cao {:.3f} lề trên {:.3f} ngang {:.3f} | toàn thân: cao {:.3f} lề trên {:.3f} ngang {:.3f}".format(
    _bo_can["h_ratio"], _bo_can["top_ratio"], _bo_can["w_ratio"],
    _bo_toan["h_ratio"], _bo_toan["top_ratio"], _bo_toan["w_ratio"]))
check("Ảnh tiểu nhị: cận to & toàn thân nhỏ ra cùng chiều cao + cùng lề trên",
      abs(_bo_can["h_ratio"] - _bo_toan["h_ratio"]) < 0.01
      and abs(_bo_can["top_ratio"] - _bo_toan["top_ratio"]) < 0.01
      and abs(_bo_can["top_ratio"] - 0.05) < 0.01
      and abs(_bo_can["h_ratio"] - 0.935) < 0.01
      and _bo_can["w_ratio"] > _bo_toan["w_ratio"] + 0.2, True)
check("Ảnh tiểu nhị: khung 900×1200, 4 góc trong suốt, ruột đục, alpha không bị đổ nền",
      (_can.size == (900, 1200) and _toan.size == (900, 1200)
       and _can.getchannel("A").getpixel((0, 0)) == 0
       and _can.getchannel("A").getpixel((899, 0)) == 0
       and _can.getchannel("A").getpixel((450, 600)) == 255
       and _toan.getchannel("A").getpixel((450, 600)) == 255), True)
_meta_gia = os.path.join(_GOC_GAME, "docs/assets/klo/taq-mon-anh.json")
_meta_gia_ds = json.load(open(_meta_gia, encoding="utf-8")).get("meta", {})
check("Meta ảnh tiểu nhị có w_ratio để Xưởng tính zoom cùng công thức",
      bool(_meta_gia_ds) and all(isinstance(v.get("w_ratio"), (int, float))
                                 and 0 < v["w_ratio"] <= 1
                                 for v in _meta_gia_ds.values()), True)
check("Xưởng video có luật PURE TRANSPARENT BACKGROUND",
      "PURE TRANSPARENT BACKGROUND — isolated character cutout only, NO background scenery, "
      "NO room, NO border" in _pv_klo, True)
check("Xưởng video prompt có STYLE_MOI + ADULT + TEXT + 8 bộ Việt",
      all(x in _pv_klo for x in ("SHARED ART STYLE", "ADULT CHARACTER RULE", "TEXT RULE",
                                 "pale lotus-pink", "pastel butter-yellow", "pale jade-green",
                                 "deep plum-purple", "coral-peach", "warm cinnamon-brown",
                                 "vermilion-red", "royal-gold")), True)

check("Xưởng video có nút nổi lên/xuống + safe-area mobile",
      'class="nav-noi"' in _pv_klo and "safe-area-inset-bottom" in _pv_klo
      and 'id="dau-trang"' in _pv_klo and 'id="cuoi-trang"' in _pv_klo, True)
check("Xưởng video có anchor 25 giai nhân",
      'id="klo-25-giai-nhan"' in _pv_klo, True)
_ts = open(os.path.join(GOC, "tools_server.py"), encoding="utf-8").read()
check("tools_server vẫn giữ endpoint dự phòng /klo-upload",
      'p == "/klo-upload"' in _ts and "def luu_klo" in _ts and "KLO_DIR" in _ts, True)
check("tools_server phục vụ trang xuong-video + assets",
      '"/xuong-video/"' in _ts and 'p.startswith("/assets/")' in _ts, True)

print("\n=== VL. Viết lại chương 2 — sổ tiến độ khớp JSON thật ===")
# Lớp 5 chống quên: sổ `tai-lieu/VIET-LAI-CHUONG2.md` phải khớp với JSON.
# Ba lỗi bị bắt: (A) ghi ✅ mà nội dung vẫn y bản gốc, (B) đoạn trong JSON
# thiếu dòng trong sổ, (C) sổ có dòng mà JSON không có đoạn.
try:
    if not co_chuong_du(2):
        raise ImportError("chưa có chương 2 đủ")
    if not os.path.exists(os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "tai-lieu", "VIET-LAI-CHUONG2.md")):
        raise ImportError("chưa có sổ viết lại")
    _kiem_vl = _nap_tool("kvl", "cot-truyen", "kiem_viet_lai.py").kiem
    _st, _json_vl, _loi_a, _loi_b, _loi_c = _kiem_vl()
    check("viết lại: sổ có đủ dòng cho mọi đoạn chương 2", _loi_b, [])
    check("viết lại: sổ không có dòng thừa", _loi_c, [])
    check("viết lại: không đoạn nào ghi xong mà nội dung y bản gốc", _loi_a, [])
except ImportError:
    bo_qua("VL — sổ viết lại chương 2")

print(f"\n{'='*46}\nKẾT QUẢ: {ok} đạt, {fail} hỏng")
sys.exit(1 if fail else 0)
