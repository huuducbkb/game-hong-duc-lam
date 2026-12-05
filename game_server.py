#!/usr/bin/env python3
"""Máy chủ game Hồng Đức Tu Tiên Lộ.

Phục vụ:
  - /game          trang chơi (docs/game/play.html)
  - /api/*         API game (tạo nhân vật, chọn, hành động tự do, lưu/nạp)
  - /              tệp tĩnh trong dự án (demo/, assets/…)
  - /keys /upload  Xưởng ảnh (dùng lại từ tools_server)

Chạy: python3 game_server.py   (mặc định cổng 12001)
"""

import copy
import json
import os
import re
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from game import engine as E  # noqa: E402
from game import ai as AI  # noqa: E402

try:
    import tools_server as TS  # Xưởng ảnh (prompt + upload)
except Exception:
    TS = None

PORT = int(os.environ.get("PORT", "12001"))

_phien: dict[str, dict] = {}  # id phiên -> trạng thái (giữ trong RAM)
_lich_su: dict[str, list] = {}  # id phiên -> ngăn xếp trạng thái để lùi


def _ke_ai(kq: dict, bat: bool) -> dict:
    """Nếu bật AI: nhờ AI kể lại đoạn theo văn phong tiên hiệp (giữ nguyên sự kiện).

    Không đụng tới trạng thái game — chỉ thay chữ hiển thị. Lỗi AI thì giữ
    nguyên văn bản gốc.
    """
    if not bat or not isinstance(kq, dict) or kq.get("ket_thuc"):
        return kq
    van_goc = kq.get("ke") or ""
    if not van_goc:
        return kq
    try:
        moi = AI.ke_lai_tien_hiep(van_goc, kq.get("boi_canh") or "",
                                  kq.get("hanh_dong") or "",
                                  kq.get("npc_trong_canh") or [])
    except Exception:  # noqa: BLE001 - AI lỗi thì dùng văn bản gốc
        moi = ""
    if moi:
        kq = {**kq, "ke": moi, "ke_ai": True}
    return kq


def _phien_id(handler) -> str:
    """Lấy/đặt id phiên qua cookie đơn giản."""
    cookie = handler.headers.get("Cookie", "")
    m = re.search(r"phien=([A-Za-z0-9_-]+)", cookie)
    if m:
        return m.group(1)
    return ""


class Handler(BaseHTTPRequestHandler):
    server_version = "HongDucGame/1.0"

    # ---------------------------------------------------------- tiện ích
    def _send(self, body, code=200, ctype="text/html; charset=utf-8", extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200, extra=None):
        self._send(json.dumps(obj, ensure_ascii=False), code, "application/json; charset=utf-8", extra)

    def _body_json(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        if not n:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            return {}

    def _state(self) -> dict | None:
        return _phien.get(_phien_id(self))

    def _set_state(self, state: dict) -> str:
        sid = _phien_id(self)
        if not sid:
            sid = os.urandom(9).hex()
        _phien[sid] = state
        _lich_su[sid] = []
        return sid

    def _luu_lich_su(self) -> None:
        """Chụp trạng thái TRƯỚC khi người chơi hành động, để lùi lại được."""
        sid = _phien_id(self)
        st = _phien.get(sid)
        if not st:
            return
        ngan = _lich_su.setdefault(sid, [])
        ngan.append(copy.deepcopy(st))
        if len(ngan) > 40:
            ngan.pop(0)

    def _bo_phien(self) -> None:
        """Xoá phiên hiện tại → lần vào sau bắt đầu lại từ màn chọn xuất thân."""
        sid = _phien_id(self)
        _phien.pop(sid, None)
        _lich_su.pop(sid, None)

    # ---------------------------------------------------------- GET
    def do_GET(self):
        try:
            self._xu_ly_get()
        except Exception as ex:  # lỗi bất ngờ → trả JSON thay vì đứt kết nối
            self.log_error("GET lỗi: %r", ex)
            try:
                self._json({"loi": "Máy chủ gặp lỗi"}, 500)
            except Exception:
                pass

    def _xu_ly_get(self):
        path = urllib.parse.urlparse(self.path).path

        if path == "/game":
            # Phải có dấu / cuối, nếu không đường dẫn tương đối "du-lieu/..."
            # sẽ trỏ sai về gốc máy chủ.
            return self._send("", 301, "text/plain; charset=utf-8",
                              {"Location": "/game/"})
        if path == "/game/":
            return self._serve_file("docs/game/play.html")
        if path.startswith("/api/state"):
            st = self._state()
            if not st:
                return self._json({"co_phien": False})
            return self._json({"co_phien": True, "trang_thai": E._trang_thai_gon(st),
                               "so_lui": len(_lich_su.get(_phien_id(self)) or [])})
        if path.startswith("/api/doan"):
            st = self._state()
            if not st:
                return self._json({"loi": "Chưa có phiên chơi"}, 400)
            bat = "ke_ai=0" not in self.path
            return self._json(_ke_ai(E.goi_y_hien_tai(st), bat))
        if path.startswith("/api/ai"):
            force = "thu_lai=1" in self.path
            kq = AI.thu_ket_noi(force=force)
            return self._json({"ai_san_sang": kq["ok"], "ly_do": kq["ly_do"]})
        if path.startswith("/api/xuat_than"):
            return self._json({"nhom": [
                {"ma": n["ma"], "ten": n["ten"], "mo_ta": n.get("mo_ta", ""),
                 "mau": n.get("mau", ""),
                 "chi_so_dau": E.chi_so_dau_cua(n["ma"])}
                for n in E.ds_xuat_than()
            ]})

        # Xưởng ảnh
        if TS and path.startswith("/keys"):
            return self._send(TS.keys_page())
        if TS and path.startswith("/upload"):
            return self._send(TS.page())

        # tệp tĩnh
        return self._serve_file(path.lstrip("/") or "demo/index.html")

    # ---------------------------------------------------------- POST
    def do_POST(self):
        try:
            self._xu_ly_post()
        except Exception as ex:  # lỗi bất ngờ → trả JSON thay vì đứt kết nối
            self.log_error("POST lỗi: %r", ex)
            try:
                self._json({"loi": "Máy chủ gặp lỗi"}, 500)
            except Exception:
                pass

    def _xu_ly_post(self):
        path = urllib.parse.urlparse(self.path).path

        # Xưởng ảnh phải nhận body TRƯỚC khi đọc JSON (đọc rồi thì body cạn, upload 400)
        if TS and path.startswith("/upload"):
            return self._delegate_studio()
        if TS and path.startswith("/doan_anh"):
            r = TS.xu_ly_nhan_dien(self._body_json().get("anh", []), AI.load_env())
            return self._json({"ok": True, **r})
        if TS and path.startswith("/luu_loat"):
            j = self._body_json()
            r = TS.luu_loat_va_ghep(j.get("ds", []), day=bool(j.get("day")))
            return self._json({"ok": True, **r})

        data = self._body_json()

        if path == "/api/new":
            ten = data.get("ten")
            ten = ten.strip() if isinstance(ten, str) else ""
            if not ten:
                return self._json({"loi": "Hãy nhập tên nhân vật"}, 400)
            st = E.trang_thai_moi(ten, data.get("xuat_than") or "", data.get("nhom") or "")
            sid = self._set_state(st)
            kq = E.bat_dau(st)
            return self._json({"phien": sid, **_ke_ai(kq, data.get("ke_ai", True))},
                              extra={"Set-Cookie": f"phien={sid}; Path=/; Max-Age=604800"})

        st = self._state()
        if not st:
            return self._json({"loi": "Chưa có phiên chơi. Hãy tạo nhân vật."}, 400)

        if path == "/api/chon":
            if not st.get("ket_thuc"):
                self._luu_lich_su()
            kq = E.chon(st, data.get("chi_so", -1))
            return self._json(_ke_ai(kq, data.get("ke_ai", True)))
        if path == "/api/sang_chuong":
            if not st.get("ket_thuc"):
                return self._json({"loi": "Chưa hết chương hiện tại"}, 400)
            so = data.get("chuong")
            if so is not None and not isinstance(so, int):
                return self._json({"loi": "Số chương không hợp lệ"}, 400)
            dich = so if so is not None else (
                (E.load_chuong(st["chuong"]).get("ket") or {}).get("chuong_sau")
                or st["chuong"] + 1)
            # Kiểm trước khi chụp lịch sử: chuyển hỏng mà vẫn đẩy ảnh chụp thì
            # nút lùi bị nhiễu, bấm lùi chỉ thấy đúng màn kết cũ.
            if not E.co_chuong(dich):
                return self._json({"loi": f"Chương {dich} chưa mở"}, 400)
            self._luu_lich_su()
            kq = E.sang_chuong(st, dich)
            if kq.get("loi"):
                return self._json(kq, 400)
            return self._json(_ke_ai(kq, data.get("ke_ai", True)))
        if path == "/api/tu_do":
            if not st.get("ket_thuc"):
                self._luu_lich_su()
            return self._json(E.hanh_dong_tu_do(st, data.get("van_ban") or "", AI=AI))
        if path == "/api/tu_luyen":
            # Một đường cho cả phần tu luyện: xem, làm việc, vào/ra động.
            # `st` là bản trong bộ nhớ nên sửa xong là giữ nguyên cho lượt sau.
            hanh = data.get("hanh") or "xem"
            if hanh == "vao":
                return self._json(E.vao_dong(st))
            if hanh == "ra":
                self._luu_lich_su()
                return self._json(E.ra_dong(st))
            if hanh == "xem":
                return self._json({"ok": True, **E.tl_trang_thai(st)})
            VIEC = {
                "da_toa": lambda: E.tl_da_toa(st),
                "san": lambda: E.tl_san(st),
                "dau": lambda: E.tl_dau(st),
                "danh": lambda: E.tl_danh(st),
                "nghi": lambda: E.tl_nghi(st),
                "do_la": lambda: E.tl_do_la(st),
                "cong_thuc": lambda: {"ok": True, "ds": E.tl_cong_thuc(st)},
                "cho": lambda: {"ok": True, "ds": E.tl_cho(st)},
                "luyen_dan": lambda: E.tl_luyen_dan(st, data.get("ma") or ""),
                "mua": lambda: E.tl_mua(st, data.get("ma") or ""),
                "ban": lambda: E.tl_ban(st, data.get("ten") or "", data.get("so") or 1),
            }
            if hanh not in VIEC:
                return self._json({"loi": "Hành động không có trong động phủ"}, 400)
            kq = VIEC[hanh]()
            if kq.get("loi"):
                return self._json(kq, 400)
            return self._json(kq)
        if path == "/api/lui":
            ngan = _lich_su.get(_phien_id(self)) or []
            if not ngan:
                return self._json({"loi": "Không còn gì để lùi"}, 400)
            _phien[_phien_id(self)] = ngan.pop()
            kq = E.goi_y_hien_tai(_phien[_phien_id(self)])
            kq["thong_bao"] = ["↩ Đã lùi lại một hành động"]
            return self._json(_ke_ai(kq, data.get("ke_ai", True)))
        if path == "/api/moi":
            self._bo_phien()
            return self._json({"ok": True},
                              extra={"Set-Cookie": "phien=; Path=/; Max-Age=0"})
        if path == "/api/luu":
            p = E.luu(st, data.get("slot") or st["ten_nhan_vat"])
            return self._json({"ok": True, "tep": os.path.basename(p)})

        return self._json({"loi": "Không rõ đường dẫn"}, 404)

    # ---------------------------------------------------------- phụ trợ
    def _delegate_studio(self):
        """Nhận ảnh upload (JSON base64) và lưu qua tools_server.luu_anh."""
        try:
            n = int(self.headers.get("Content-Length", 0) or 0)
            j = json.loads(self.rfile.read(n).decode("utf-8"))
            ten = TS.luu_anh(j.get("name", "image.png"), j["data"])
            self._json({"ok": True, "saved": ten})
        except Exception as ex:
            self._json({"ok": False, "error": str(ex)}, 500)

    def _serve_file(self, rel: str):
        rel = rel.split("?")[0]
        # Máy chủ phục vụ đúng trang web trong docs/game; trang Python cũ đã bỏ.
        if rel.startswith("game/"):
            rel = "docs/" + rel
        # Chỉ còn một bản tài nguyên trong docs/assets; đường dẫn cũ /assets/...
        if rel.startswith("assets/"):
            rel = "docs/" + rel
        path = os.path.normpath(os.path.join(ROOT, rel))
        if not path.startswith(ROOT) or not os.path.isfile(path):
            return self._send("Không tìm thấy", 404, "text/plain; charset=utf-8")
        ext = os.path.splitext(path)[1].lower()
        ctype = {
            ".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
            ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8",
            ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".svg": "image/svg+xml", ".webp": "image/webp", ".ico": "image/x-icon",
        }.get(ext, "application/octet-stream")
        with open(path, "rb") as f:
            return self._send(f.read(), 200, ctype)

    def log_message(self, *a):
        pass


def main():
    os.makedirs(E.SAVES_DIR, exist_ok=True)
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Máy chủ game chạy ở cổng {PORT} — mở /game để chơi")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    main()
