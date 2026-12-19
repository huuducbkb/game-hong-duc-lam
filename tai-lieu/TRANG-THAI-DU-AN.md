# BẢNG TRẠNG THÁI DỰ ÁN — HỒNG ĐỨC TU TIÊN LỘ

> **Một nơi duy nhất** để **sếp**, **Gemini**, và **OpenHands** nhìn vào là biết ngay việc gì xong, việc gì đang dở, AI nào đang chạy ở đâu.
> Cập nhật lần cuối: `2026-12-19` bởi `OpenHands` (`[GITHUB-MAIN · ĐÃ PUSH 65c5570]`).

| Mã việc | Nội dung công việc | Phụ trách | Trạng thái | Nơi chạy / Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| `SYS-01` | Bỏ hoàn toàn **Hệ Thống** khỏi Chương 1 (`c1_p01` → `c1_p19`) | Gemini → OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã chép bản Gemini vào `game/chapters/chuong1.json` (45/45 đoạn) và đồng bộ `docs/game/du-lieu/chuong1.json`. Quét lại: không còn Hệ Thống; `c1_p01` chỉ còn câu phủ định *"không có bất kỳ bàn tay vàng…"* |
| `C1-01` | Viết lại toàn bộ **Chương 1** văn phong tiên hiệp, khớp Ch.2–3, chuẩn tính cách `nvc` / Tuyết Cơ / Hàn Lập | Gemini → OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã nhận bản viết lại. **Đã giữ lại khối `ket` cuối chương từ bản cũ** vì file bàn giao thiếu khối này (xem ghi chú dưới) |
| `DATA-01` | Đồng bộ dữ liệu chương 1 sang bản web | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` `python3 tools/dong_bo_du_lieu.py` rồi `--check` → "Dữ liệu chương đã đồng bộ" |
| `C2-01` | Rà soát & sửa văn phong dịch máy, bỏ Hệ Thống (nếu còn) trong **Chương 2** (`game/chapters/chuong2.json`) | OpenHands → Gemini | `CHỜ` | Đã quét 28 đoạn: **không còn Hệ Thống**; 3 đoạn nhiều gạch ngang — `c2_p02a` (42 gạch, dài 8.221 ký tự), `c2_p11` (13), `c2_p12` (9). Chờ Gemini biên tập |
| `C3-01` | Sửa 2 lỗi đã xác minh ở `c3_p01` — thiếu cách sau dấu chấm & lệch ngôi kể | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã sửa `lưng.Bước` → `lưng. Bước` và `chờ ngươi bước tiếp` → `chờ ta bước tiếp`; đã đồng bộ sang `docs/game/du-lieu/chuong3.json` |
| `C3-02` | Xác nhận nghi vấn ngôi kể ở `c3_b03` (*"không ai hỏi ngươi từ đâu tới"*) | Gemini | `CHỜ` | Nhiều khả năng là "ngươi" phiếm chỉ (không phải lệch ngôi) — cần Gemini đọc và chốt giữ hay đổi |
| `LORE-01` | Sửa chú thích cũ của Tuyết Cơ trong `docs/game/ai.js` (dòng 223–225: *"dạy bằng sự thật phũ phàng"*) | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã đổi sang hồ sơ 2026-12-06 (*ngọt ngào ma mị có chủ đích, chỉ lạnh và sắc khi dạy hoặc chiến đấu*); sửa luôn docstring tương ứng trong `game/ai.py` |
| `LORE-02` | Bổ sung hồ sơ tính cách chuẩn cho `nvc` vào `game/tinh_cach.json` & xoá nhắc Hệ Thống trong `SPEC.md` / `AGENTS.md` | Gemini / OpenHands | `CHỜ` | Đợi sếp xác nhận nội dung hồ sơ `nvc` nếu muốn tinh chỉnh thêm |
| `DATA-02` | Bổ sung `chuong3.json` vào script đồng bộ dữ liệu | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Trước đây `tools/dong_bo_du_lieu.py` chỉ chép Ch.1–2, nên sửa Ch.3 không lên bản web; đã thêm vào `CAP`, `--check` kiểm luôn Ch.3 |
| `REPO-01` | Xoá trang test cũ `docs/game/thu-chuong2-7k3m9q.html` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã xoá đúng 1 file được duyệt; không đụng 6 link bảo vệ, không xoá file nào khác |
| `REPO-02` | Gộp các file báo cáo/kế hoạch trùng lặp & chia gọn `tools/` | OpenHands | `CHỜ` | Đọc `BAN-DO-DU-AN.md`; file nào chưa duyệt xoá thì **phải hỏi sếp** trước |
| `AI-01` | Gắn quy tắc giao tiếp Gemini ↔ OpenHands vào đầu `AGENTS.md` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã dán khối 6 quy tắc ngay sau phần giới thiệu (dòng 8), trước mục `## 0️⃣` |
| `DOC-01` | Đặt 4 tài liệu bàn giao vào repo | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` `BAN-DO-DU-AN.md` ở gốc; `GIAO-TIEP-GEMINI-OPENHANDS.md`, `TRANG-THAI-DU-AN.md`, `HUONG-DAN-RA-SOAT-CHUONG-2-3.md` trong `tai-lieu/` |
| `VID-01` | *(Mẫu)* Kiểm tra chất lượng video mới xuất từ xưởng | Gemini | `CHỜ` | Khi có video mới, OpenHands đổi trạng thái thành `CHỜ GEMINI XEM VIDEO` và ghi link video ở cột này |

## Ghi chú chốt canon (không tự ý đổi)
- **Đã bỏ hoàn toàn Hệ Thống** khỏi cốt truyện (chốt 2026-12-19).
- **6 link GitHub cấm xoá:** `docs/xuong-am/`, `docs/xuong/`, `docs/xuong-video/`, `docs/game/`, `docs/so-do/`, `docs/game/cac-he-thong-trong-tu-tien-gioi.md`.
- **Âm thanh Ch.1–2 đã khóa (`40fe5f3`):** Không sửa đè 52 file `.mp3` cảnh Ch.1–2 trong `docs/game/play.html`.

## Ghi chú phiên 2026-12-19 (OpenHands)
- File `chuong1.json` Gemini bàn giao **thiếu khối `ket`** (lời kết chương + `chuong_sau`). Engine có phương án dự phòng nên không sập, nhưng màn kết Chương 1 sẽ mất lời kết riêng và mục kiểm "chương đủ" bỏ qua Chương 1. OpenHands đã **giữ lại khối `ket` từ bản cũ** (nội dung khối này không chứa Hệ Thống). Toàn bộ 45 đoạn vẫn là bản viết lại của Gemini.
- Đã sửa `c3_p01`: `lưng.Bước` → `lưng. Bước`, `chờ ngươi bước tiếp` → `chờ ta bước tiếp`; quét lại Ch.3 chỉ còn nghi vấn `c3_b03` (đã tách thành việc `C3-02` cho Gemini).
- Đã sửa chú thích Tuyết Cơ ở `docs/game/ai.js` dòng 223–225 và docstring tương ứng trong `game/ai.py` theo hồ sơ 2026-12-06.
- `tools/dong_bo_du_lieu.py` trước đây **không chép `chuong3.json`**; đã thêm vào danh sách `CAP` để Chương 3 không bị lệch bản web.
- Kiểm: `node game/_test_engine.js` 335/335; `game/_test_api.py` 622 đạt, 2 hỏng là lỗi có sẵn (25 cảnh `bc_c3_*` chưa có thẻ Xưởng ảnh).
- **Đã commit & push `65c5570` lên `main`** — `[GITHUB-MAIN · ĐÃ PUSH 65c5570]`.
