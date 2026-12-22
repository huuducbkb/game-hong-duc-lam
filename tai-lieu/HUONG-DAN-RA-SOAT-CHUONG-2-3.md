# HƯỚNG DẪN RÀ SOÁT CHƯƠNG 2, CHƯƠNG 3 & DỌN HỆ THỐNG

Tài liệu này liệt kê **các lỗi đã xác minh trực tiếp** từ repo và **lệnh kiểm tra tự động** để OpenHands chạy nhanh trên toàn bộ Chương 2, Chương 3, `SPEC.md`, `AGENTS.md`, sau đó gửi kết quả cho Gemini biên tập lại văn phong.

## 1. Các lỗi ĐÃ PHÁT HIỆN (đã kiểm chứng trên GitHub `main`)

1. **`game/chapters/chuong3.json` — đoạn `c3_p01` (lỗi chính tả):**
   - Thiếu khoảng trắng sau dấu chấm: `phía sau lưng.Bước chân` → sửa thành `phía sau lưng. Bước chân`.
2. **`game/chapters/chuong3.json` — đoạn `c3_p01` (lệch ngôi kể):**
   - `c3_p01` đang dùng ngôi thứ hai (`chờ ngươi bước tiếp`), trong khi toàn bộ Chương 1, Chương 2 và đoạn giữa Chương 3 (`c3_a08`) đều dùng **ngôi thứ nhất (`Ta`)** → sửa lại đồng nhất ngôi `ta`.
   - **Đã chốt 2026-12-21:** `c3_b03` **giữ nguyên** câu *"không ai hỏi ngươi từ đâu tới"*; `"ngươi"` ở đây là **phiếm chỉ**, không phải lỗi lệch ngôi. Script bên dưới đã có ngoại lệ cho đúng câu này.
3. **`docs/game/ai.js` — dòng 223–225 (chú thích cũ lệch hồ sơ):**
   - Đang ghi `Tuyết Cơ dạy bằng sự thật phũ phàng` — lệch với hồ sơ chốt 2026-12-06 trong `AGENTS.md` và `game/tinh_cach.json` (Tuyết Cơ là yêu nữ Hợp Hoan Tông ngàn năm, ngọt ngào ma mị có chủ đích, chỉ lạnh/sắc khi dạy hoặc chiến đấu).
4. **`SPEC.md` & `AGENTS.md`:**
   - Vẫn còn nhắc **Hệ Thống** / *"bàn tay vàng"*. Theo chốt mới `2026-12-19`, **bỏ hoàn toàn Hệ Thống khỏi cốt truyện**.

## 2. Lệnh Python cho OpenHands chạy quét toàn bộ repo

Chạy lệnh này tại thư mục gốc repo trên máy chủ OpenHands để gom danh sách **mọi chỗ** còn dính Hệ Thống, lỗi khoảng trắng, gạch ngang quá nhiều hoặc lệch ngôi kể:

```bash
python3 - << 'EOF'
import json, re, pathlib

for name in ["chuong2.json", "chuong3.json"]:
    p = pathlib.Path("game/chapters") / name
    data = json.loads(p.read_text(encoding="utf-8"))
    print(f"=== {name} ({len(data['doan'])} đoạn) ===")
    for d in data["doan"]:
        t = d.get("ke", "")
        issues = []
        if re.search(r"hệ\s*thống|👁‍🗨|bàn tay vàng|【\s*hệ", t, re.I):
            issues.append("CON_HE_THONG")
        if re.search(r"[.!?][A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼẾỀỂỄỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪỬỮỰỲỴỶỸ]", t):
            issues.append("THIEU_CACH_SAU_DAU_CAU")
        if t.count("—") >= 6:
            issues.append(f"NHIEU_GACH_NGANG({t.count('—')})")
        # Kiểm tra nghi vấn lệch ngôi "ngươi" ngoài dấu ngoặc kép thoại.
        # Ngoại lệ đã chốt 2026-12-21: c3_b03 giữ nguyên câu "không ai hỏi ngươi
        # từ đâu tới" — "ngươi" phiếm chỉ, không phải lỗi lệch ngôi.
        no_quotes = re.sub(r"“[^”]*”", "", t)
        mien_ngoi = (d["id"] == "c3_b03"
                     and "không ai hỏi ngươi từ đâu tới" in t)
        if not mien_ngoi and re.search(r"\bngươi\b", no_quotes, re.I):
            issues.append("NGHI_LECH_NGOI_NGUOI")
        if issues:
            print(f"  - {d['id']}: {', '.join(issues)}")
EOF
```

## 3. Quy trình sửa an toàn
1. **Không sửa đè ID đoạn (`id`), ảnh (`anh`), nhánh lựa chọn (`den`), cờ sự kiện (`co_su_kien`)** để không làm hỏng engine hay 52 file `.mp3` Ch.1–2 đã khóa.
2. Sau khi sửa xong bất kỳ file nào trong `game/chapters/`, nhớ chạy script đồng bộ `tools/ban-giao/dong_bo_du_lieu.py` để cập nhật sang `docs/game/du-lieu/`.
3. Báo lại đúng định dạng `[SERVER-OPENHANDS · CHƯA PUSH]` hoặc `[GITHUB-MAIN · ĐÃ PUSH <hash>]` và cập nhật `tai-lieu/TRANG-THAI-DU-AN.md`.
